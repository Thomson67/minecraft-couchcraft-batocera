"""Import local de Re26 avec des archives simulées, sans requête réseau."""
import hashlib
import json
import unittest
from unittest.mock import patch

import catalogue
from catalogue_ui import PAD, Selection
from fiches import filter_cards
from guide import Guide
from guide_contenus import DETAILS
from langues import LANGUAGES, Text
import test_catalogue


KEY = "twilightforest"


class TwilightForest(unittest.TestCase):
    def setUp(self):
        self.f = test_catalogue.Profiles("runTest")
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.addCleanup(self.f.tearDown)
        self.manager = self.f.c
        self.spec = self.manager.files[KEY]
        self.jar = self.f.mock_data[self.spec["file"]]
        # La fixture générique utilise SHA-512. Re26 est publié avec un SHA-256.
        del self.spec["sha512"]
        self.spec["sha256"] = hashlib.sha256(self.jar).hexdigest()
        self.path = self.manager.imports / "Twilight Forest (1).jar"

    def test_pinned_local_file_and_only_fabric_api(self):
        spec = json.loads(catalogue.LOCK.read_text())["artifacts"][KEY]
        self.assertTrue(spec["local"])
        self.assertNotIn("url", spec)
        self.assertEqual(spec["mod_id"], KEY)
        self.assertEqual(spec["file"], "twilightforest.re26-26.3-4.8.4219-fabric.jar")
        self.assertEqual(spec["size"], 24055874)
        self.assertEqual(spec["sha256"], "e29ff075fd66dc6b9a1dfe4e7db91691dda02832eada026183b89d9ded460f1d")
        self.assertEqual(list(self.manager.plan(KEY)), ["fabric-api", KEY])
        self.assertEqual(catalogue.CARDS[KEY][3],
                         f"https://github.com/{spec['project']}/releases/tag/{spec['version_id']}")

    def test_missing_incomplete_or_corrupt_file_never_triggers_download(self):
        menu = Selection(self.manager.entries(), KEY, "imports")
        self.assertEqual(menu.item["status"], "waiting")
        self.assertIsNone(menu.command(PAD["start"]))
        self.assertEqual(menu.command(PAD["b"]), "watch")
        menu.command(PAD["a"])
        self.assertIsNone(menu.waiting)
        for data in (None, self.jar[:-1], b"!" * len(self.jar)):
            if data is not None:
                self.path.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "JAR"):
                self.manager.install(KEY, test_catalogue.silent)
        self.f.download.assert_not_called()
        self.assertFalse((self.manager.profile(KEY) / ".actif").is_symlink())

    def test_import_verified_then_reused_in_separate_survival_world(self):
        self.path.write_bytes(self.jar)
        with patch("catalogue.time.time_ns", return_value=self.path.stat().st_ctime_ns + 2_000_000_000):
            self.assertTrue(self.manager.import_ready(KEY))
        self.manager.install(KEY, test_catalogue.silent)
        self.f.download.assert_called_once()
        self.assertEqual(self.f.download.call_args.args[0]["mod_id"], "fabric-api")
        rows = self.manager.entries()
        self.assertIn(KEY, {r["id"] for r in filter_cards(rows, "all")})
        self.assertNotIn(KEY, {r["id"] for r in filter_cards(rows, "stories")})
        self.path.unlink()
        game = self.manager.prepare(KEY, "Joueur1")
        self.assertEqual((game / ".session/mods" / self.spec["file"]).read_bytes(), self.jar)
        pack = game / ".session/resourcepacks/Couchcraft-Twilight-FR"
        self.assertTrue((pack / "pack.mcmeta").is_file())
        translations = json.loads((pack / "assets/twilightforest/lang/fr_fr.json").read_text())
        self.assertIn("advancement.twilightforest.kill_naga.desc", translations)
        self.assertIn("file/Couchcraft-Twilight-FR", (game / "options.txt").read_text())
        self.assertEqual(list((game / "saves").iterdir()), [])
        world = game / "saves/foret"
        world.mkdir()
        (world / "level.dat").write_bytes(b"monde")
        self.f.download.reset_mock()
        self.manager.update(KEY, test_catalogue.silent)
        self.f.download.assert_not_called()
        self.manager.uninstall(KEY, test_catalogue.silent)
        self.assertEqual((world / "level.dat").read_bytes(), b"monde")

    def test_guide_and_translations(self):
        rows = self.manager.entries()
        item = next(row for row in rows if row["id"] == KEY)
        card = item["fiche"]
        guide = str(Guide(self.manager, rows, KEY).item)
        for part in (self.spec["file"], "2 × 2", "diamant", "Nâga", "0.20.0", "non officiel"):
            self.assertIn(part, guide)
        for language in LANGUAGES.keys() - {"fr"}:
            tr = Text(language)
            for label in (item["description"], item["hint"], item["reason"], card.langues,
                          card.validation, card.preuve, *DETAILS[KEY]):
                with self.subTest(language=language, label=label):
                    self.assertNotEqual(tr(label), label)
            self.assertIn(self.spec["file"], tr(item["reason"]))
