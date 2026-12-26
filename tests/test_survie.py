"""Choix par activité, stabilité des dossiers et retour aux mondes précédents."""
import itertools
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import json

import test_catalogue as fixtures
import catalogue_port
from catalogue_ui import Selection as Menu
from guide import Guide
import survie


class Survie(unittest.TestCase):
    def setUp(self):
        self.f = fixtures.Profiles("runTest")
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.addCleanup(self.f.tearDown)
        self.manager = self.f.c

    def test_controller_and_empty_selection(self):
        menu = Menu(self.manager.entries())
        menu.command("down")
        self.assertEqual(menu.item["id"], "survie")
        self.assertEqual(menu.command("activate"), "compose")
        form = survie.Selection()
        self.assertEqual(form.selected, {"ferme", "dungeons"})
        for key in ("activate", "down", "activate"):
            form.command(key)
        self.assertEqual(form.command("play"), "empty")
        self.assertEqual(form.command("back"), "return")
        form.command("right")
        self.assertEqual(form.command("play"), "apply")
        self.assertEqual(survie.key_for(form.selected), "dungeons")
        for parts in ([], ["../skins"], ["ferme", "invalid"], ["terralith", "qraftyfied"]):
            with self.assertRaises(ValueError):
                self.manager.compose(parts, fixtures.silent)
        self.f.download.assert_not_called()

    def test_15_distinct_combinations(self):
        c = self.manager
        folders = {}
        for n in range(1, 5):
            for parts in itertools.combinations(survie.MODS, n):
                key = c.compose(parts, fixtures.silent)
                with self.subTest(key=key):
                    self.assertEqual(key, survie.key_for(reversed(parts)))
                    self.assertEqual(set(c.plan(key, [])), set.union(*(set(c.plan(part, [])) for part in parts)))
                    home = catalogue_port.profile_home(self.f.base, c, key)
                    folder = c.profile(key)
                    self.assertEqual((home / ".clauncher/instances/Couchcraft/.minecraft").resolve(), folder)
                    self.assertFalse((folder / "saves/world").exists())
                    self.assertNotIn(folder, folders)
                    folders[folder] = parts
                    (folder / "saves/world").write_text(key)
                    mods = folder / ".session/mods"
                    self.assertEqual((mods / "bacap.jar").exists(), "bacap" in parts)
                    if "bacap" in parts:
                        with ZipFile(mods / "bacap.jar") as z:
                            self.assertEqual(json.loads(z.read("fabric.mod.json"))["id"], "batocera_bacap")
                    self.assertTrue((mods / self.f.base.LAN_MOD).exists())
        self.assertEqual(len(folders), 15)
        with patch("catalogue.fetch", side_effect=AssertionError):
            for folder, parts in folders.items():
                key = c.compose(reversed(parts), fixtures.silent)
                self.assertEqual((folder / "saves/world").read_text(), key)
                self.assertEqual(Guide(c, c.entries(), key).item["id"], key)

    def test_existing_world_uninstall_reinstall_and_omega(self):
        self.f.render_fixture()
        c = self.manager
        c.install("ferme", fixtures.silent)
        (c.profile("ferme") / "saves/world").write_text("ferme")
        self.assertEqual(c.compose(["ferme"], fixtures.silent), "ferme")
        parts = ["ferme", "terralith"]
        key = c.compose(parts, fixtures.silent)
        game = c.profile(key)
        (game / "saves/world").write_text("combo")
        c.set_graphics("classic", dict(c.graphics(), engine="omega", shader="unbound"), fixtures.silent)
        self.f.launch_env(key)
        self.assertIn(c.render_files["couchcraft_omega"]["file"], {p.name for p in (game / ".session/mods").iterdir()})
        c.uninstall(key, fixtures.silent)
        c.compose(parts, fixtures.silent)
        self.assertEqual((game / "saves/world").read_text(), "combo")
        self.assertEqual((c.profile("ferme") / "saves/world").read_text(), "ferme")
