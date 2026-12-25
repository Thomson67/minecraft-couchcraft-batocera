"""Vérification des skins de la fiche et de la session, sans réseau ni Minecraft."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import apparence


class Skins(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.storage = Path(temp.name)
        self.game = self.storage / "profil"
        self.bundle = self.storage / "lot"
        self.skins = self.storage / "skins"
        self.local = self.game / "CustomSkinLoader"
        for folder in (self.game / "config", self.storage / "config", self.bundle / "skins"):
            folder.mkdir(parents=True)
        self.files = {}
        for key in ("armure", "ingenieur"):
            data = key.encode()
            self.files[key] = {"sha256": hashlib.sha256(data).hexdigest()}
            (self.bundle / "skins" / (key + ".png")).write_bytes(data)
            (self.bundle / "skins" / (key + "-LICENSE.txt")).write_text(key)

    def apply(self):
        apparence.apply(self.game, self.bundle, "Alex", self.storage, Path.write_bytes)

    def test_preview_and_first_launch_use_same_players(self):
        names = apparence.players(self.game, "Alex")
        self.assertEqual(names, ["Alex", "Player2", "Player3", "Player4"])
        self.assertEqual(apparence.examples(names + ["Extra"]), [
            ("Alex", "armure"), ("Player2", "ingenieur"), ("Player3", "armure"), ("Player4", "ingenieur")])
        text = apparence.details(self.game, "Alex", self.storage, self.files)
        self.assertEqual(len(text.splitlines()), 2)
        self.assertFalse(self.skins.exists())
        self.apply()
        self.assertEqual(text, apparence.details(self.game, "Alex", self.storage, self.files))
        for name, model in apparence.examples(names):
            self.assertEqual((self.skins / (name + ".png")).read_bytes(), model.encode())
            self.assertTrue((self.skins / (model + "-LICENSE.txt")).is_file())
        config = json.loads((self.local / "CustomSkinLoader.json").read_text())
        self.assertEqual(config["loadlist"][0]["skin"], "LocalSkin/skins/{USERNAME}.png")
        self.assertEqual((self.local / "LocalSkin/skins").resolve(), self.skins)

    def test_saved_names_and_safe_fallback(self):
        (self.storage / "config/couchcraft.json").write_text('{"guestNames":["Amy","Eli","Luc"]}')
        self.assertEqual(apparence.players(self.game, "Alex", self.storage), ["Alex", "Amy", "Eli", "Luc"])
        base = self.storage / "config/couchcraft-profiles.json"
        base.write_text('{"profiles":[{"name":"Zoey"}]}')
        self.assertEqual(apparence.players(self.game, "Alex", self.storage), ["Alex", "Zoey"])
        local = self.game / "config/couchcraft-profiles.json"
        local.write_text(json.dumps({"profiles": [None, {}, {"name": "../x"}, {"name": "aLeX"},
                                                  {"name": "Sam_3"}, {"name": "SAM_3"}, {"name": "X" * 17}]}))
        self.assertEqual(apparence.players(self.game, "Alex", self.storage), ["Alex", "Sam_3"])
        self.apply()
        self.assertFalse((self.storage / "x.png").exists())
        self.assertEqual((self.skins / "Sam_3.png").read_bytes(), b"ingenieur")
        local.write_text('{"profiles":[]}')
        self.assertEqual(apparence.players(self.game, "Alex", self.storage), ["Alex"])
        local.write_text("illisible")
        self.assertEqual(apparence.players(self.game, "Alex", self.storage), ["Alex", "Amy", "Eli", "Luc"])

    def test_existing_settings_and_png_are_never_replaced(self):
        self.apply()
        config = self.local / "CustomSkinLoader.json"
        config.write_bytes(b"custom")
        (self.skins / "Alex.png").write_bytes(b"mine")
        (self.skins / "Player2.png").write_bytes(b"armure")
        (self.skins / "armure-LICENSE.txt").write_text("licence")
        self.apply()
        self.assertEqual(config.read_bytes(), b"custom")
        self.assertEqual((self.skins / "armure-LICENSE.txt").read_text(), "licence")
        self.assertEqual((self.skins / "Alex.png").read_bytes(), b"mine")
        preview = apparence.details(self.game, "Alex", self.storage, self.files)
        self.assertIn("Alex · PNG perso", preview)
        self.assertIn("Player2 · Armure", preview)

    def test_large_files_and_links(self):
        self.skins.mkdir()
        (self.skins / "Alex.png").write_bytes(b"x" * 65536)
        (self.skins / "Player2.png").symlink_to(self.storage / "absent")
        with patch.object(Path, "open", side_effect=AssertionError):
            self.assertEqual(apparence.details(self.game, "Alex", self.storage, self.files).count("PNG perso"), 2)
        self.apply()
        self.assertTrue((self.skins / "Player2.png").is_symlink())
        self.assertFalse((self.storage / "absent").exists())
        link = self.local / "LocalSkin/skins"
        link.unlink()
        link.mkdir()
        (link / "mine.png").write_bytes(b"mine")
        with self.assertRaises(ValueError):
            self.apply()
        self.assertEqual((link / "mine.png").read_bytes(), b"mine")
