import gzip
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import secours_monde as secours


NIVEAU = gzip.compress(b"\x0a\x00\x00\x0a\x00\x04Data\x03\x00\x0bDataVersion\x00\x00\x13\x9f\x00\x00")
EXCLUSIF = """
import fcntl, sys
with open(sys.argv[1], 'rb+') as f:
    try:
        fcntl.lockf(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit(3)
    print('ok', flush=True)
    sys.stdin.read()
"""


class Secours(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        racine = Path(tmp.name).resolve()
        self.destination = racine / "catalogue/sauvegardes"
        self.monde = racine / "saves/Ma forêt"
        self.region = self.monde / "region/r.0.0.mca"
        self.region.parent.mkdir(parents=True)
        self.region.write_bytes(b"a" * (secours._BLOC + 1))
        (self.monde / "vide").mkdir()
        self.level = self.monde / "level.dat"
        self.level.write_bytes(NIVEAU)
        self.lock = self.monde / "session.lock"
        self.lock.write_bytes(b"lock")
        # Garder le test indépendant de la place disponible sur la machine.
        disque = patch("secours_monde.shutil.disk_usage")
        self.disque = disque.start()
        self.addCleanup(disque.stop)
        self.disque.return_value.free = 2 * secours._MARGE

    def copier(self, verifier=lambda: True):
        return secours.sauvegarder(self.monde, self.destination, verifier)

    def test_seul_monde_vise_sans_verrou_ni_remplacement(self):
        (self.monde.parent / "autre").mkdir()
        avant = secours.etat(self.monde)
        with secours.verrou(self.monde):
            premier = self.copier()
            second = self.copier()
        self.assertNotEqual(premier, second)
        self.assertEqual(avant, secours.etat(self.monde))
        for copie in (premier, second):
            self.assertTrue(copie.name.startswith("secours-"))
            dossier = copie / "saves" / self.monde.name
            self.assertEqual(list(dossier.parent.iterdir()), [dossier])
            self.assertFalse((dossier / "session.lock").exists())
            self.assertTrue((dossier / "vide").is_dir())
            self.assertEqual((dossier / "level.dat").read_bytes(), NIVEAU)
            self.assertEqual((dossier / "region/r.0.0.mca").read_bytes(), self.region.read_bytes())

    def test_verrou_exclusif_autre_processus_et_fichier_absent(self):
        commande = [sys.executable, "-c", EXCLUSIF, str(self.lock)]
        with subprocess.Popen(commande, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as enfant:
            self.assertEqual(enfant.stdout.readline(), b"ok\n")
            with self.assertRaises(BlockingIOError), secours.verrou(self.monde):
                self.fail("Le monde en cours d'utilisation doit rester protégé.")
        with secours.verrou(self.monde):
            self.copier()
            self.assertEqual(subprocess.run(commande, input=b"", timeout=5).returncode, 3)
        self.assertEqual(subprocess.run(commande, input=b"", capture_output=True, timeout=5).returncode, 0)
        self.assertEqual(self.lock.read_bytes(), b"lock")
        self.lock.unlink()
        with self.assertRaises(FileNotFoundError), secours.verrou(self.monde):
            self.fail("Ne pas recréer le verrou.")
        self.assertFalse(self.lock.exists())

    def test_refus_au_debut_et_a_la_fin(self):
        with self.assertRaises(ValueError):
            self.copier(lambda: False)
        self.assertFalse(self.destination.exists())
        with self.assertRaises(ValueError):
            self.copier(Mock(side_effect=[True, False]))
        self.assertEqual(list(self.destination.iterdir()), [])

    def test_gzip_incomplet_crc_incorrect_et_faux_nbt(self):
        for valeur in (b"", NIVEAU[:-1], NIVEAU[:-8] + bytes(8), gzip.compress(b"abc")):
            self.level.write_bytes(valeur)
            with self.assertRaises(ValueError):
                self.copier()
        self.assertEqual(list(self.destination.iterdir()), [])

    def test_mutation_meme_taille_avant_publication(self):
        def modifier():
            nouvelle = self.region.with_suffix(".nouvelle")
            nouvelle.write_bytes(b"b" * self.region.stat().st_size)
            nouvelle.replace(self.region)
            return True
        with self.assertRaises(ValueError):
            self.copier(lambda: modifier() if self.destination.exists() else True)
        self.assertEqual(list(self.destination.iterdir()), [])

    def test_copie_alteree_sur_le_dernier_octet(self):
        copier = secours._copier

        def corrompre(source, cible, info):
            copier(source, cible, info)
            if source == self.region:
                with cible.open("r+b") as f:
                    f.seek(-1, os.SEEK_END)
                    f.write(b"b")
        with patch.object(secours, "_copier", corrompre), self.assertRaisesRegex(ValueError, "Contenu"):
            self.copier()
        self.assertEqual(list(self.destination.iterdir()), [])

    def test_liens_tube_et_destination_interdite(self):
        lien = self.monde / "lien"
        for creer in (lambda: lien.symlink_to(self.monde), lambda: os.link(self.level, lien),
                      lambda: os.mkfifo(lien)):
            creer()
            with self.assertRaises(ValueError):
                self.copier()
            lien.unlink()
        with self.assertRaises(ValueError):
            secours.sauvegarder(self.monde, self.monde / "backup", lambda: True)
        self.destination.parent.mkdir()
        self.destination.symlink_to(self.monde)
        with self.assertRaises(ValueError):
            self.copier()
        self.assertFalse((self.monde / "backup").exists())

    def test_espace_et_synchronisation_indispensables(self):
        self.disque.return_value.free = secours._MARGE
        with self.assertRaisesRegex(ValueError, "Espace"):
            self.copier()
        self.disque.return_value.free *= 2
        with patch.object(os, "fsync", side_effect=OSError), self.assertRaises(OSError):
            self.copier()
        self.assertEqual(list(self.destination.iterdir()), [])
        self.assertEqual(self.level.read_bytes(), NIVEAU)
