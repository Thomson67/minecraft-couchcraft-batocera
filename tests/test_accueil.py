"""Parcours de l’accueil hors ligne, sans interface graphique ni copie du jeu."""
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import accueil
import catalogue_port
import legendes
from catalogue_ui import KEYS, PAD, Selection
from guide import Guide
import test_catalogue as fixtures


CLASSIC = {"id": "classic", "status": "classic"}
PHARE = {"id": "phare", "status": "installed"}


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.home = accueil.Navigation()

    def test_five_entries_start_on_classic(self):
        self.assertEqual([text for _, text in self.home.rows], ["JOUER", "MODE DE JEU", "ONLINE", "PARAMÈTRES", "AIDE"])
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
        self.assertEqual(self.home.command("home:2"), "online")
        self.home.command("home:3")
        self.assertEqual(self.home.page, "settings")
        self.assertEqual(self.home.command("activate"), "graphics")
        self.home.command("down")
        self.assertEqual(self.home.command("activate"), "skins")
        self.assertEqual(self.home.command("back"), "refresh")
        self.assertEqual((self.home.page, self.home.active), ("home", "phare"))
        self.assertEqual(self.home.command("home:4"), "guide")
        self.assertEqual(self.home.command("home:0"), "play")

    def test_language_navigation_cancel_and_confirm_preserve_the_mode(self):
        home = accueil.Navigation("de")
        home.choose(PHARE)
        home.command("home:3")
        home.command("home:2")
        self.assertEqual(home.page, "language")
        self.assertEqual(home.rows[home.index], ("de", "Deutsch"))
        home.command("down")
        self.assertEqual(home.command(PAD["a"]), "refresh")
        self.assertEqual((home.page, home.index, home.language), ("settings", 2, "de"))
        home.command(PAD["b"])
        self.assertEqual(home.command("home:4"), "save_language")
        self.assertEqual(home.rows[home.index], ("it", "Italiano"))
        self.assertEqual(home.active, "phare")

    def test_uninstall_returns_to_classic(self):
        self.home.choose(PHARE)
        self.home.sync([CLASSIC, PHARE])
        self.assertEqual(self.home.active, "phare")
        self.home.sync([CLASSIC, dict(PHARE, status="available")])
        self.assertEqual(self.home.active, "classic")
        self.home.choose(PHARE)
        self.home.sync([CLASSIC])
        self.assertEqual(self.home.active, "classic")


class LegendTests(unittest.TestCase):
    def test_controller_detection_and_positions(self):
        self.assertTrue(legendes.sony(SimpleNamespace(name="DualSense Wireless Controller")))
        self.assertTrue(legendes.sony(SimpleNamespace(info=SimpleNamespace(vendor=0x054c))))
        self.assertFalse(legendes.sony(SimpleNamespace(name="8BitDo Ultimate")))
        self.assertEqual([legendes.PS[k] for k in "ABXY"], ["×", "○", "□", "△"])
        self.assertEqual((legendes.LABELS["R1"], legendes.PS["R1"]), ("RB", "R1"))

    def test_face_and_direction_icons_are_self_contained(self):
        for key in (*legendes.DIRECTIONS, *legendes.FACE, "START", "SELECT"):
            for ps in (False, True):
                svg = ET.fromstring(legendes.svg(key, ps))
                self.assertEqual(svg.attrib["viewBox"], "0 0 32 32")
                self.assertTrue(all(node.tag.split("}")[-1] in ("svg", "path", "g", "circle")
                                    for node in svg.iter()))
        for key in (*legendes.FACE, "SELECT"):
            self.assertNotEqual(legendes.svg(key, True), legendes.svg(key, False))


class ThemeTests(unittest.TestCase):
    def test_new_and_existing_port_include_the_offline_theme(self):
        fixture = fixtures.Profiles("runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.addCleanup(fixture.tearDown)
        manager = fixture.c
        guide = Guide(manager, manager.entries(), "menu")
        labels = [title for title, _ in guide.item["sections"]]
        self.assertEqual(labels[:5], [name for _, name in accueil.HOME])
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
