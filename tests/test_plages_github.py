"""Requêtes bornées sur des données factices, sans aucun accès réseau."""
from hashlib import sha256
from http.client import HTTPException
from io import BytesIO
from tempfile import TemporaryFile
import unittest
from unittest.mock import Mock, patch

import plages_github as plages


TAILLE = 24055874
FICHIER = "twilightforest.re26-26.3-4.8.4219-fabric.jar"
PROJET = "Lonmo0208/Twilightforest-Re26"
VERSION = "Fabric-26.3-4.8.4219"
CHEMIN = f"/{PROJET}/releases/download/{VERSION}/{FICHIER}"
CDN = "release-assets.githubusercontent.com"
LIEN = f"https://{CDN}/objet?signature=privee"


def plan():
    return {"size": TAILLE, "project": PROJET, "file": FICHIER, "version_id": VERSION,
            "sans_musique": {"portions": [[0, 3, sha256(b"abc").hexdigest()],
                                          [TAILLE - 2, TAILLE, sha256(b"xy").hexdigest()]]}}


class Reponse(BytesIO):
    def __init__(self, statut=206, corps=b"abc", debut=0, **entetes):
        super().__init__(corps)
        self.status = statut
        self.entetes = {"Content-Length": str(len(corps)),
                        "Content-Range": f"bytes {debut}-{debut+len(corps)-1}/{TAILLE}", **entetes}
        self.read = Mock(wraps=super().read)

    def getheader(self, nom, defaut=None):
        return self.entetes.get(nom, defaut)


class Plages(unittest.TestCase):
    def setUp(self):
        self.https = self.enterContext(patch.object(plages, "HTTPSConnection"))
        self.connexion = self.https.return_value
        self.sortie = self.enterContext(TemporaryFile())

    def test_plages_exactes_a_chaque_redirection_et_fichier_creux(self):
        autres = "objects.githubusercontent.com"
        redir = Reponse(302, Location=LIEN)
        redir2 = Reponse(307, Location=f"https://{autres}/autre")
        res = [redir, redir2, Reponse(), Reponse(308, Location=LIEN),
               Reponse(206, b"xy", TAILLE - 2, **{"Content-Encoding": "identity"})]
        self.connexion.getresponse.side_effect = res
        plages.lire_portions(plan(), self.sortie)
        self.assertEqual(self.sortie.read(5), b"abc\0\0")
        self.sortie.seek(-4, 2)
        self.assertEqual(self.sortie.read(), b"\0\0xy")
        self.assertEqual([x.args[0] for x in self.https.call_args_list],
                         ["github.com", CDN, autres, "github.com", CDN])
        self.assertEqual(self.connexion.close.call_count, len(res))
        chemins = [CHEMIN, "/objet?signature=privee", "/autre", CHEMIN, "/objet?signature=privee"]
        for i, appel in enumerate(self.connexion.request.call_args_list):
            self.assertEqual(appel.args, ("GET", chemins[i]))
            entetes = appel.kwargs["headers"]
            attendu = "bytes=0-2" if i < 3 else f"bytes={TAILLE-2}-{TAILLE-1}"
            self.assertEqual(entetes["Range"], attendu)
            self.assertEqual(entetes["Accept-Encoding"], "identity")
            self.assertNotIn("Authorization", entetes)
            self.assertTrue(res[i].closed)
            if res[i].status != 206:
                res[i].read.assert_not_called()
        res[2].read.assert_called_once_with(3)
        res[4].read.assert_called_once_with(2)

    def test_dix_portions_et_lecture_par_blocs(self):
        debut = b"a" * (256 * 1024 + 19)
        blocs = [(0, debut), *((300000 + 2*i, b"x") for i in range(8)), (TAILLE - 1, b"z")]
        spec = plan()
        spec["sans_musique"]["portions"] = [[a, a + len(b), sha256(b).hexdigest()] for a, b in blocs]
        reponses = [Reponse(206, b, a) for a, b in blocs]
        self.connexion.getresponse.side_effect = reponses
        plages.lire_portions(spec, self.sortie)
        self.assertEqual(self.connexion.request.call_count, 10)
        self.assertEqual([x.args[0] for x in reponses[0].read.call_args_list], [256 * 1024, 19])
        for a, b in blocs:
            self.sortie.seek(a)
            self.assertEqual(self.sortie.read(len(b)), b)

    def test_interdit_tout_chevauchement_avec_la_zone_musicale(self):
        for fin, debut in ((8306432, 18556354), (8306431, 18556353)):
            spec = plan()
            spec["sans_musique"]["portions"][0][1] = fin
            spec["sans_musique"]["portions"][1][0] = debut
            with self.assertRaises(ValueError):
                plages.lire_portions(spec, self.sortie)
        self.https.assert_not_called()

    def test_aucun_corps_lu_si_la_reponse_ne_correspond_pas(self):
        reponses = [Reponse(code) for code in (200, 201, 204, 403, 404, 416, 503)]
        for nom, valeur in (("Content-Range", "bytes 0-2/*"), ("Content-Range", "bytes 0-3/24055874"),
                            ("Content-Range", "bytes 0-2/42"), ("Content-Range", None),
                            ("Content-Length", "4"), ("Content-Length", None),
                            ("Transfer-Encoding", "chunked"), ("Content-Encoding", "gzip"),
                            ("Content-Type", "multipart/byteranges")):
            reponses.append(Reponse(**{nom: valeur}))
        for rep in reponses:
            with self.subTest(statut=rep.status, entetes=rep.entetes):
                self.connexion.getresponse.side_effect = [rep]
                with self.assertRaisesRegex(ValueError, "portion"):
                    plages.lire_portions(plan(), self.sortie)
                rep.read.assert_not_called()
                self.assertEqual(self.sortie.seek(0, 2), 0)

    def test_redirections_bornees_et_hotes_fermes(self):
        for lien in (None, "/local", "http://" + CDN + "/a", "https://github.com/x", LIEN + "#x",
                     "https://user@" + CDN + "/x", "https://" + CDN + ".example.org/",
                     "https://" + CDN + ":8443/x", LIEN + "\n", "https://" + CDN + "//autre"):
            with self.subTest(lien=lien):
                rep = Reponse(302, Location=lien)
                self.connexion.getresponse.side_effect = [rep]
                with self.assertRaisesRegex(ValueError, "refusée"):
                    plages.lire_portions(plan(), self.sortie)
                rep.read.assert_not_called()
        boucle = [Reponse(302, Location=LIEN) for _ in range(4)]
        self.connexion.getresponse.side_effect = boucle
        with self.assertRaisesRegex(ValueError, "Trop de redirections"):
            plages.lire_portions(plan(), self.sortie)
        for rep in boucle:
            rep.read.assert_not_called()

    def test_interruption_et_empreinte_incorrecte_annulent_et_masquent_url(self):
        for fin in (Reponse(206, b"zz", TAILLE - 2), TimeoutError(LIEN), HTTPException(LIEN),
                    ValueError(LIEN), Reponse(200), Reponse(206, b"x", TAILLE - 2, **{
                        "Content-Length": "2", "Content-Range": f"bytes {TAILLE-2}-{TAILLE-1}/{TAILLE}"})):
            self.connexion.getresponse.side_effect = [Reponse(), Reponse(302, Location=LIEN), fin]
            with self.assertRaises(ValueError) as err:
                plages.lire_portions(plan(), self.sortie)
            self.assertNotIn("privee", str(err.exception))
            self.assertEqual(self.sortie.seek(0, 2), 0)

    def test_plan_invalide_refuse_avant_toute_requete(self):
        spec = plan()
        premier, dernier = spec["sans_musique"]["portions"]
        sha = premier[2]
        for valeurs in ([], [premier], [[0, TAILLE, sha]], [premier, [3, TAILLE, sha]],
                        [premier, [2, TAILLE, sha]], [dernier, premier], [premier, dernier, dernier],
                        [premier, [5, TAILLE + 1, sha]], [premier, [5, TAILLE - 1, sha]],
                        [[1, 3, sha], dernier], [[False, 3, sha], dernier], [premier, [6, TAILLE, "x" * 64]],
                        [premier, [6, TAILLE]], [premier, None], [premier] * 11):
            with self.assertRaises(ValueError):
                plages.lire_portions(dict(spec, sans_musique={"portions": valeurs}), self.sortie)
        for invalide in ({}, dict(spec, size=1), dict(spec, project="x"), dict(spec, file="../a"),
                         dict(spec, version_id="test"), dict(spec, sans_musique=None)):
            with self.assertRaises(ValueError):
                plages.lire_portions(invalide, self.sortie)
        self.sortie.write(b"existant")
        with self.assertRaises(ValueError):
            plages.lire_portions(spec, self.sortie)
        self.sortie.seek(0)
        self.assertEqual(self.sortie.read(), b"existant")
        self.https.assert_not_called()
