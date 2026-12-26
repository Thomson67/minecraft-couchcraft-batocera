"""Changement de langue du catalogue et préparation des parties sans démarrer Java."""
import json
import unittest
from unittest.mock import patch

import accueil
import catalogue_ui
import fiches
import langues
import survie
import test_catalogue as fixtures


class Languages(unittest.TestCase):
    def setUp(self):
        self.f = fixtures.Profiles("runTest")
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.addCleanup(self.f.tearDown)
        self.manager = self.f.c
        self.data = self.f.base.data_dir(self.f.base.ROOT)

    def test_preference_and_reinstall_include_every_local_file(self):
        self.assertEqual(langues.preference(self.manager), "fr")
        langues.save(self.manager, "es")
        with patch("builtins.print"):
            for _ in range(2):
                fixtures.port.install(self.f.base)
                installed = self.f.base.ROOT / "bibliotheque"
                for name in langues.FILES:
                    self.assertEqual((installed / name).read_bytes(), (fixtures.port.SOURCE / name).read_bytes())
                self.assertEqual(langues.preference(self.manager), "es")
        self.f.download.assert_not_called()

    def test_unrecognized_or_linked_preference(self):
        path = self.manager.folder / "langue"
        langues.save(self.manager, "de")
        with self.assertRaises(ValueError):
            langues.save(self.manager, "invalid")
        self.assertEqual(langues.preference(self.manager), "de")
        path.write_text("invalid")
        self.assertEqual(langues.preference(self.manager), "fr")
        path.unlink()
        path.symlink_to(self.f.original)
        with self.assertRaises(ValueError):
            langues.save(self.manager, "it")
        self.assertEqual(self.f.original.read_bytes(), b"do not touch")

    def test_only_selected_profile_is_changed_on_launch(self):
        self.manager.install("phare", fixtures.silent)
        survival = self.manager.compose(["ferme", "terralith"], fixtures.silent)
        classic = self.f.classic / "options.txt"
        classic.write_bytes(b"version:5023\nlang:pl_pl\nsoundCategory_music:0.65\n")
        for code, tag in (("en", "en_us"), ("it", "it_it"), ("es", "es_es"),
                          ("de", "de_de"), ("fr", "fr_fr")):
            with self.subTest(code=code):
                before = classic.read_bytes()
                langues.save(self.manager, code)
                for key in ("phare", survival):
                    self.f.launch_env(key)
                    file = self.manager.profile(key) / "options.txt"
                    self.assertEqual([x for x in file.read_text().splitlines() if x.startswith("lang:")],
                                     ["lang:" + tag])
                    self.assertEqual(classic.read_bytes(), before)
                self.f.launch_env("classic")
                self.assertEqual(classic.read_text(), f"version:5023\nlang:{tag}\nsoundCategory_music:0.65\n")
        self.assertEqual(self.f.original.read_bytes(), b"do not touch")

    def test_crlf_duplicates_no_rewrite_and_bad_paths(self):
        path = self.f.classic / "options.txt"
        path.write_bytes(b"lang:it_it\r\nunknown:\xff\r\nlang:en_us\r\nkey_key.jump:key.keyboard.space")
        def apply():
            langues.apply(self.manager, self.f.classic, self.data)
        apply()
        self.assertEqual(path.read_bytes(), b"lang:fr_fr\r\nunknown:\xff\r\nkey_key.jump:key.keyboard.space")
        with patch.object(self.f.base, "write_atomic") as write:
            apply()
            write.assert_not_called()
        path.write_bytes(b"version:5023\r\nfoo:bar")
        apply()
        self.assertEqual(path.read_bytes(), b"version:5023\r\nfoo:bar\r\nlang:fr_fr\r\n")
        path.unlink()
        apply()
        self.assertEqual(path.read_bytes(), b"version:5023\nlang:fr_fr\n")
        path.unlink()
        path.symlink_to(self.f.original)
        with self.assertRaises(ValueError):
            apply()
        self.assertEqual(self.f.original.read_bytes(), b"do not touch")

    def test_intermediate_launcher_falls_back_to_english(self):
        path = self.data / "launcher_settings.json"
        config = json.loads(path.read_text())
        config.update(lang="ru", nickname="Thomson", extra="é")
        path.write_text(json.dumps(config))
        langues.save(self.manager, "it")
        langues.apply(self.manager, self.f.classic, self.data)
        self.assertEqual(json.loads(path.read_text()), dict(config, lang="en"))

    def test_translations_for_menu_help_and_dynamic_messages(self):
        for code, label in zip(langues.LANGUAGES, ("JOUER", "PLAY", "SPIELEN", "JUGAR", "GIOCA")):
            t = langues.Text(code)
            self.assertEqual(t("JOUER"), label)
            self.assertEqual(t("https://example.test/monde"), "https://example.test/monde")
            if code == "fr":
                continue
            for _, text in accueil.HOME + accueil.SETTINGS:
                self.assertIn(text, t.lookup)
            for title in catalogue_ui.SETTINGS.values():
                self.assertIn(title, t.lookup)
            self.assertNotEqual(t(catalogue_ui.DIRECT_HELP), catalogue_ui.DIRECT_HELP)
            for choice in ("Toujours", "Avec F3", "Illimité"):
                self.assertIn(choice, t.lookup)
            for parts in survie.COMBINATIONS.values():
                self.assertIn(survie.title(parts), t.lookup)
            card = fiches.FICHES["classic"]
            self.assertEqual(t(card.validation + "\n" + card.preuve),
                             t.lookup[card.validation] + "\n" + t.lookup[card.preuve])
            message = t("Opération interrompue · Fichier de réglages inattendu · /tmp/abc · def")
            self.assertNotIn("interrompue", message)
            self.assertNotIn("inattendu", message)
            self.assertTrue(message.endswith("/tmp/abc · def"))
            self.assertNotIn("Graphismes", t("Lancement direct activé. · Graphismes enregistrés."))

    def test_consistent_dictionaries(self):
        for name in langues.DICTIONARIES:
            keys = None
            for code in langues.LANGUAGES:
                if code == "fr":
                    continue
                entries = json.loads((langues.ART / f"{name}-{code}.json").read_text())
                self.assertTrue(all(isinstance(v, str) and v.strip() for v in entries.values()))
                if keys is not None:
                    self.assertEqual(keys, entries.keys())
                keys = entries.keys()
        labels = json.loads((langues.ART / "libelles.json").read_text())
        for texts in labels.values():
            self.assertEqual(len(texts), len(langues.LANGUAGES) - 1)
            self.assertTrue(all(v.strip() for v in texts))
