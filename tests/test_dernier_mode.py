"""Reprise du dernier mode lancé, hors ligne et sans fenêtre GTK."""
import unittest
from unittest.mock import patch

import catalogue
import catalogue_ui
import lancement
import test_catalogue as fixtures


class DernierMode(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.Profiles("runTest")
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.addCleanup(fixture.tearDown)
        self.manager = fixture.c

    def reopen(self):
        return catalogue.Catalogue(self.manager.base)

    def test_first_start_invalid_or_uninstalled_mode(self):
        self.assertEqual(self.manager.last_mode(), "classic")
        path = self.manager.folder / "dernier-mode"
        for value in (b"", b"\xff", b"../anaglyph", b"survie", b"anaglyph", b"mario"):
            with self.subTest(value=value):
                path.write_bytes(value)
                self.assertEqual(self.manager.last_mode(), "classic")

    def test_campaign_then_classic(self):
        self.manager.install("anaglyph", fixtures.silent)
        for key in ("anaglyph", "classic"):
            lancement.remember_mode(self.manager.folder, key)
            self.assertEqual(self.reopen().last_mode(), key)

    def test_damaged_profile_and_foreign_settings_are_ignored(self):
        self.manager.install("phare", fixtures.silent)
        lancement.remember_mode(self.manager.folder, "phare")
        manifest = self.manager.profile("phare") / ".actif/manifest.json"
        manifest.write_text("[]")
        self.assertEqual(self.reopen().last_mode(), "classic")
        setting = self.manager.folder / "dernier-mode"
        setting.unlink()
        setting.symlink_to(manifest)
        lancement.remember_mode(self.manager.folder, "classic")
        self.assertTrue(setting.is_symlink())
        self.assertEqual(manifest.read_text(), "[]")

    def test_exact_survival_combination_until_uninstalled(self):
        key = self.manager.compose(["ferme", "terralith"], fixtures.silent)
        self.manager.compose(["ferme", "dungeons"], fixtures.silent)
        lancement.remember_mode(self.manager.folder, key)
        self.assertEqual(self.reopen().last_mode(), key)
        self.manager.uninstall(key, fixtures.silent)
        self.manager.install(key, fixtures.silent)
        self.assertEqual(self.reopen().last_mode(), "classic")

    def test_selection_survives_ui_reload_but_not_a_restart_without_playing(self):
        self.manager.install("anaglyph", fixtures.silent)
        lancement.remember_mode(self.manager.folder, "anaglyph")
        seen = []

        def window(manager, helper_path, prepare, nav, player):
            seen.append((nav.active, nav.rows[nav.index][0]))
            if len(seen) == 1:
                nav.command("modes")
                menu = catalogue_ui.Selection(manager.entries(), nav.active)
                self.assertEqual(menu.item["id"], "anaglyph")
                menu.command("up")
                menu.command("up")
                nav.choose(menu.item)
                return catalogue_ui._RELOAD

        with patch("catalogue_ui.musique.Player"), patch("catalogue_ui._window", window):
            catalogue_ui.run(self.manager, "")
            catalogue_ui.run(self.reopen(), "")
        self.assertEqual(seen, [("anaglyph", "play"), ("classic", "play"), ("anaglyph", "play")])
