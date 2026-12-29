"""Le guide reste contextuel, hors ligne et sans action d'installation."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import catalogue
from catalogue_port import FILES, load_base
from catalogue_ui import KEYS, Selection
from guide import Guide, INSTALL, basics
from guide_contenus import DETAILS
from langues import LANGUAGES, Text


class GuideTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = load_base()
        base.GAME_STORAGE = Path(temp.name)
        self.manager = catalogue.Catalogue(base)
        self.entries = self.manager.entries()

    def open(self, selected):
        return Guide(self.manager, self.entries, selected)

    def test_user_has_help_for_every_card_offline(self):
        self.assertEqual(set(DETAILS), set(catalogue.CARDS) - {"classic"})
        self.assertTrue({"guide.py", "guide_contenus.py", "packs_visuels.py"} <= set(FILES))
        with patch("catalogue.fetch", side_effect=AssertionError), patch("catalogue.fetch_visual", side_effect=AssertionError):
            for row in self.entries:
                guide = self.open(row["id"])
                self.assertEqual(guide.item["id"], row["id"])
                self.assertTrue(all(title and text for title, text in guide.item["sections"]))
                self.assertNotEqual(row["status"], "blocked")
                if row["id"] in DETAILS:
                    for spec in self.manager.plan(row["id"], []).values():
                        if spec["kind"] not in ("license", "skin"):
                            self.assertIn(spec["file"], str(guide.item))
        self.assertEqual(list(self.manager.profiles.iterdir()), [])

    def test_starts_on_install_and_keeps_context(self):
        menu = Selection(self.entries)
        self.assertEqual(menu.command(KEYS["F3"]), "guide")
        self.assertEqual(self.open("classic").item["title"], "Installer Minecraft")
        menu = Selection(self.entries, "silta")
        self.assertEqual(menu.command("left"), "guide")
        guide = self.open(menu.item["id"])
        self.assertIn("Tales of Silta", guide.item["title"])
        self.assertNotIn("Faithful", str(guide.item))
        self.assertEqual(guide.command("up"), "select")
        self.assertEqual(guide.item["id"], "end")
        self.assertIn("better-end-26.303.0-fabric.jar", str(guide.item))
        self.assertEqual(guide.command("left"), "previous")
        self.assertEqual(guide.command("right"), "next")
        self.assertEqual(guide.command("back"), "return")
        self.assertEqual(menu.item["id"], "silta")
        self.assertFalse(menu.busy)

    def test_guide_cannot_install_or_change_a_profile(self):
        guide = self.open("end")
        for key in ("play", "update", "uninstall", "faithful", "skins"):
            self.assertIsNone(guide.command(key))
        self.assertEqual(guide.command("activate"), "next")
        self.assertEqual(guide.command("guide"), "return")
        self.assertEqual(guide.command("exit"), "exit")
        menu = Selection(self.entries, "end", "imports")
        menu.command("activate")
        self.assertIsNone(menu.command("guide"))
        menu.command("back")
        self.assertEqual(menu.command("guide"), "guide")
        menu.busy = True
        self.assertIsNone(menu.command("guide"))
        menu.busy = False
        menu.confirm = "update"
        self.assertIsNone(menu.command("guide"))

    def test_graphics_guide_and_files_installed(self):
        self.assertTrue({"rendu_options.py", "graphismes.py", "aide_graphismes.py"} <= set(FILES))
        guide = self.open("graphics")
        for name in ("Reimagined", "Unbound", "Omega", "OpenGL", "Vulkan", "F6", "F5", "Rule Zero", "Afficher les FPS", "VSync",
                     "Limite de FPS", "30, 60, 90 ou 120 FPS", "Illimité",
                     "tous les modes", "Tales of Silta", "Anaglyph", "City of the Dead"):
            self.assertIn(name, str(guide.item))
        self.assertIsNone(guide.command("graphics"))

    def test_graphics_and_skins_help_only_in_global_settings(self):
        look = str(self.open("look").item)
        for name in ("Paramètres → Skins", "tous les modes", "R1 ou F2 passe au pack suivant",
                     "Lancement et graphismes → Textures", "Faithful 32x", "Stay True Updated"):
            self.assertIn(name, look)
        for row in self.entries:
            if row["id"] in DETAILS:
                page = str(self.open(row["id"]).item)
                for shortcut in ("L3", "F6", "L1 / F1", "R1 / F2"):
                    self.assertNotIn(shortcut, page, row["id"])

    def test_general_guide_translations_cover_every_section(self):
        labels = set()
        for page in basics(self.manager.base):
            labels.update((page["title"], page["category"]))
            for heading, body in page["sections"]:
                labels.update((heading, body))
        for code in LANGUAGES.keys() - {"fr"}:
            with self.subTest(language=code):
                path = Path(catalogue.__file__).with_name("interface") / f"guide-{code}.json"
                translations = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(set(translations), labels)
                self.assertTrue(all(isinstance(value, str) and value.strip() for value in translations.values()))
                self.assertEqual(translations[INSTALL], INSTALL)

    def test_online_help_separates_java_servers_and_voxlink_rooms(self):
        menu = dict(self.open("menu").item["sections"])["ONLINE"]
        servers = self.open("servers").item
        rooms = self.open("online").item
        self.assertIn("Seul J1", str(servers))
        self.assertIn("Profils locaux VoxLink", str(rooms))
        self.assertNotIn("sans identifiant d’application", str(self.open("accounts").item))
        for language, button in zip(LANGUAGES, ("Jouer online", "Play online", "Online spielen",
                                               "Jugar online", "Gioca online"), strict=True):
            with self.subTest(language=language):
                t = Text(language)
                for page in servers, rooms:
                    name = t(page["title"])
                    self.assertIn(name, t(menu))
                    self.assertIn("ONLINE → " + name, " ".join(t(body) for _, body in page["sections"]))
                self.assertIn(button, " ".join(t(body) for _, body in servers["sections"]))

    def test_navigation_wraps_and_install_command_matches_readme(self):
        guide = self.open("classic")
        ids = [row["id"] for row in guide.entries]
        self.assertEqual(len(ids), len(set(ids)))
        guide.command("up")
        self.assertEqual(guide.item, guide.entries[-1])
        guide.command("down")
        self.assertEqual(guide.item, guide.entries[0])
        self.assertIn(INSTALL, str(guide.entries))
        self.assertIn(INSTALL, Path(catalogue.__file__).with_name("README.md").read_text())
