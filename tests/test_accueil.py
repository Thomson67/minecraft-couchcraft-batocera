"""Parcours de l’accueil hors ligne, sans interface graphique ni copie du jeu."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import accueil
import catalogue_port
from catalogue_ui import KEYS, PAD, Selection
from guide import Guide
import test_catalogue as fixtures


CLASSIC = {"id": "classic", "status": "classic"}
PHARE = {"id": "phare", "status": "installed"}


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.home = accueil.Navigation()

    def test_four_entries_start_on_classic(self):
        self.assertEqual([text for _, text in self.home.rows], ["JOUER", "MODE DE JEU", "PARAMÈTRES", "AIDE"])
        self.assertEqual(self.home.active, "classic")
        for key in (PAD["b"], KEYS["Return"], PAD["start"]):
            self.assertEqual(self.home.command(key), "play")
        self.assertEqual(self.home.command(KEYS["Escape"]), "exit")
        self.home.command("up")
        self.assertEqual(self.home.command("activate"), "guide")
        self.home.command("down")
        self.assertEqual(self.home.command("activate"), "play")

    def test_mode_is_only_changed_on_confirmation(self):
        self.home.command("down")
        self.home.command("activate")
        self.assertEqual(self.home.page, "modes")
        entries = [CLASSIC, PHARE, {"id": "end", "status": "waiting"}]
        browser = Selection(entries)
        browser.command("down")
        self.assertEqual(browser.item, PHARE)
        self.home.command("back")
        self.assertEqual(self.home.active, "classic")
        self.home.command("activate")
        self.home.choose(browser.item)
        self.assertEqual((self.home.page, self.home.active, self.home.index), ("home", "phare", 0))
        self.assertEqual(self.home.command("activate"), "play")
        for status in ("compose", "available", "waiting", "blocked"):
            self.home.choose({"id": "other", "status": status})
            self.assertEqual(self.home.active, "phare")
        self.assertEqual(accueil.Navigation().active, "classic")

    def test_settings_and_shortcuts_preserve_active_mode(self):
        self.home.choose(PHARE)
        for key, command in (("F1", "skins"), ("F3", "guide"), ("F6", "graphics")):
            self.assertEqual(self.home.command(KEYS[key]), command)
        self.home.command("home:2")
        self.assertEqual(self.home.page, "settings")
        self.assertEqual(self.home.command("activate"), "graphics")
        self.home.command("down")
        self.assertEqual(self.home.command("activate"), "skins")
        self.assertEqual(self.home.command("back"), "refresh")
        self.assertEqual((self.home.page, self.home.active), ("home", "phare"))
        self.assertEqual(self.home.command("home:3"), "guide")
        self.assertEqual(self.home.command("home:0"), "play")

    def test_uninstall_returns_to_classic(self):
        self.home.choose(PHARE)
        self.home.sync([CLASSIC, PHARE])
        self.assertEqual(self.home.active, "phare")
        self.home.sync([CLASSIC, dict(PHARE, status="available")])
        self.assertEqual(self.home.active, "classic")
        self.home.choose(PHARE)
        self.home.sync([CLASSIC])
        self.assertEqual(self.home.active, "classic")


class ThemeTests(unittest.TestCase):
    def test_new_and_existing_port_include_the_offline_theme(self):
        fixture = fixtures.Profiles("runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.addCleanup(fixture.tearDown)
        manager = fixture.c
        guide = Guide(manager, manager.entries(), "menu")
        labels = [title for title, _ in guide.item["sections"]]
        self.assertEqual(labels[:4], [name for _, name in accueil.HOME])
        with patch("builtins.print"):
            for _ in range(2):
                catalogue_port.install(fixture.base)
                installed = fixture.base.ROOT / "bibliotheque"
                for name in accueil.FILES:
                    self.assertEqual((installed / name).read_bytes(), (catalogue_port.SOURCE / name).read_bytes())
                self.assertFalse((installed / "interface/accueil.jpg").exists())
        self.assertEqual(fixture.download.call_count, 0)

    def test_logo_is_optional_and_read_only_from_the_expected_version(self):
        base = catalogue_port.load_base()
        with tempfile.TemporaryDirectory() as temp:
            base.ROOT = Path(temp)
            self.assertIsNone(accueil.logo_bytes(base))
            directory = base.data_dir(base.ROOT) / "shared/versions" / base.VERSION
            directory.mkdir(parents=True)
            jar = directory / (base.VERSION + ".jar")
            jar.write_bytes(b"partial")
            self.assertIsNone(accueil.logo_bytes(base))
            logo = "assets/minecraft/textures/gui/title/minecraft.png"
            for name, value in (("unknown.png", b"elsewhere"), (logo, b"local"), (logo, b"x" * 1048577)):
                with ZipFile(jar, "w") as archive:
                    archive.writestr(name, value)
                before = jar.read_bytes()
                self.assertEqual(accueil.logo_bytes(base), b"local" if value == b"local" else None)
                self.assertEqual(jar.read_bytes(), before)
                self.assertEqual(list(directory.iterdir()), [jar])


if __name__ == "__main__":
    unittest.main()
