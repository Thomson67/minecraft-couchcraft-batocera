"""Re26 miniature sans audio réel, entrée locale et variante automatique."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

import catalogue
from tools.prepare_twilight import reference
import twilightforest as tf


class Assemblage(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.path = self.root / "source.jar"
        self.cible = self.root / "auto.jar"
        self.sons = {tf.AMBIANCE: {"sounds": []}, "bruit": {"sounds": ["exemple"], "subtitle": "texte"}}
        with ZipFile(self.path, "w", compression=ZIP_DEFLATED) as z:
            z.writestr("fabric.mod.json", '{"id":"twilightforest"}')
            z.writestr("exemple.class", b"code")
            z.writestr("assets/twilightforest/sounds/mob/exemple.ogg", b"test")
            for i, nom in enumerate(sorted(tf.PISTES)):
                son = {"name": tf.PREFIXE + nom, "stream": True}
                self.sons[tf.AMBIANCE]["sounds"].append(son)
                self.sons[tf.DISQUE + nom] = {"sounds":[son]}
                z.writestr(tf.REPERTOIRE + nom + ".ogg", b"zone exclue")
                if i == 3:
                    z.writestr("data/autre.json", b"{}")
            z.writestr(tf.SONS, json.dumps(self.sons))
            z.writestr("META-INF/jars/config.jar", b"jar")
        self.spec = dict(kind="fabric", mod_id="twilightforest", file="source.jar",
                         size=self.path.stat().st_size, sha256=hashlib.sha256(self.path.read_bytes()).hexdigest())

    def portions(self, spec, sortie):
        with self.path.open("rb") as source:
            for a, b, attendu in spec["sans_musique"]["portions"]:
                source.seek(a)
                data = source.read(b-a)
                self.assertEqual(hashlib.sha256(data).hexdigest(), attendu)
                sortie.seek(a)
                sortie.write(data)

    def test_only_sound_bindings_and_music_entries_change(self):
        var = self.spec["sans_musique"] = reference(self.path, self.spec)
        self.assertEqual(len(var["portions"]), 3)
        with patch("plages_github.lire_portions", side_effect=self.portions):
            tf.fetch_twilight(self.spec, self.cible)
        catalogue.validate_file(self.cible, self.spec)
        with ZipFile(self.cible) as auto, ZipFile(self.path) as original:
            self.assertIsNone(auto.testzip())
            self.assertEqual(set(auto.namelist()), set(original.namelist()) - tf.OMIS)
            for name in auto.namelist():
                if name != tf.SONS:
                    self.assertEqual(auto.read(name), original.read(name))
            sons = json.loads(auto.read(tf.SONS))
            self.assertEqual(sons.keys(), self.sons.keys())
            self.assertEqual(sons.pop("bruit"), self.sons["bruit"])
            self.assertTrue(all(not info["sounds"] for info in sons.values()))

    def test_wrong_local_reference_and_wrong_output_rejected(self):
        with self.assertRaises(ValueError):
            reference(self.path, dict(self.spec, sha256="0"*64))
        var = self.spec["sans_musique"] = reference(self.path, self.spec)
        var["sha256"] = "0"*64
        with patch("plages_github.lire_portions", side_effect=self.portions), self.assertRaises(ValueError):
            tf.fetch_twilight(self.spec, self.cible)
        with self.assertRaises(ValueError):
            catalogue.validate_file(self.cible, self.spec)

    def test_unexpected_music_or_signature_stops_assembly(self):
        for name in (tf.REPERTOIRE + "other.ogg", "META-INF/MOD.SF"):
            copy = self.root / Path(name).name
            copy.write_bytes(self.path.read_bytes())
            with ZipFile(copy, "a") as z:
                z.writestr(name, b"test")
            with ZipFile(copy) as z, self.assertRaises(ValueError):
                tf.intervalles(z, copy.stat().st_size)

    def test_no_full_request_for_automatic_variant(self):
        spec = json.loads(catalogue.LOCK.read_text())["artifacts"]["twilightforest"]
        with patch("catalogue.subprocess.run") as curl, self.assertRaises(ValueError):
            catalogue.fetch(spec, self.cible)
        curl.assert_not_called()
        ranges = [(a, b) for a, b, _ in spec["sans_musique"]["portions"]]
        self.assertEqual(ranges, [(0, 8306431), (18556354, 24055874)])
