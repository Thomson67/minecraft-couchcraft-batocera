"""Installation de Re26 avec des archives simulées, sans requête réseau."""
import hashlib
import json
import unittest
from unittest.mock import patch

import catalogue
import online
from catalogue_ui import KEYS, PAD, Selection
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
        self.light = self.f.mock_data[self.spec["file"]]
        self.jar = test_catalogue.archive({"fabric.mod.json": {"id": KEY}, "original.txt": b"original"})
        # La fixture générique utilise SHA-512. Re26 est publié avec un SHA-256.
        del self.spec["sha512"]
        self.spec.update(size=len(self.jar), sha256=hashlib.sha256(self.jar).hexdigest())
        self.spec["sans_musique"].update(size=len(self.light), sha256=hashlib.sha256(self.light).hexdigest())
        self.automatic = self.enterContext(patch(
            "catalogue.fetch_twilight", side_effect=lambda spec, target: target.write_bytes(self.light)))
        self.path = self.manager.imports / "Twilight Forest (1).jar"

    def installed_jar(self):
        bundle, manifest = self.manager.state(KEY)
        name = "mods/" + self.spec["file"]
        path = bundle / name
        self.assertEqual(manifest["files"][name], catalogue.checksum(path))
        return path.read_bytes()

    def test_two_pinned_variants_and_only_fabric_api(self):
        spec = json.loads(catalogue.LOCK.read_text())["artifacts"][KEY]
        self.assertNotIn("local", spec)
        self.assertNotIn("url", spec)
        self.assertEqual(spec["mod_id"], KEY)
        self.assertEqual(spec["file"], "twilightforest.re26-26.3-4.8.4219-fabric.jar")
        self.assertEqual(spec["size"], 24055874)
        self.assertEqual(spec["sha256"], "e29ff075fd66dc6b9a1dfe4e7db91691dda02832eada026183b89d9ded460f1d")
        variant = spec["sans_musique"]
        self.assertGreater(variant["size"], 0)
        self.assertRegex(variant["sha256"], "^[0-9a-f]{64}$")
        self.assertNotEqual(variant["sha256"], spec["sha256"])
        self.assertTrue(variant["portions"])
        self.assertEqual(list(self.manager.plan(KEY)), ["fabric-api", KEY])
        self.assertEqual(catalogue.CARDS[KEY][3],
                         f"https://github.com/{spec['project']}/releases/tag/{spec['version_id']}")

    def test_install_from_all_without_local_jar_then_reuse_offline(self):
        menu = Selection(self.manager.entries(), KEY)
        self.assertEqual(menu.item["id"], KEY)
        self.assertEqual(menu.item["status"], "available")
        self.assertEqual(menu.item["reason"], "")
        self.assertEqual(menu.command(PAD["b"]), "install")
        self.assertIsNone(menu.waiting)
        self.manager.install(KEY, test_catalogue.silent)
        self.automatic.assert_called_once()
        self.assertEqual(self.automatic.call_args.args[0], self.spec)
        self.f.download.assert_called_once()
        self.assertEqual(self.f.download.call_args.args[0]["mod_id"], "fabric-api")
        self.assertEqual(self.installed_jar(), self.light)
        self.assertEqual(Selection(self.manager.entries(), KEY).command(PAD["start"]), "play")
        self.manager.update(KEY, test_catalogue.silent)
        self.assertEqual(self.installed_jar(), self.light)
        self.automatic.assert_called_once()
        self.f.download.assert_called_once()

    def test_broken_explicit_import_never_falls_back_to_download(self):
        path = self.manager.imports / self.spec["file"]
        for data in (self.jar[:-1], b"!" * len(self.jar)):
            path.write_bytes(data)
            with self.assertRaisesRegex(ValueError, r"(?i)jar"):
                self.manager.install(KEY, test_catalogue.silent)
        self.automatic.assert_not_called()
        self.f.download.assert_not_called()
        self.assertFalse((self.manager.profile(KEY) / ".actif").is_symlink())

    def test_existing_mod_is_reused_and_not_moved(self):
        source = self.f.classic / "mods/foret.jar"
        source.write_bytes(self.jar)
        self.manager.install(KEY, test_catalogue.silent)
        self.automatic.assert_not_called()
        self.assertEqual(self.installed_jar(), self.jar)
        self.assertEqual(source.read_bytes(), self.jar)

    def test_failed_automatic_install_never_publishes_or_requests_full_jar(self):
        self.automatic.side_effect = ValueError("Portion refusée")
        with self.assertRaisesRegex(ValueError, "Portion refusée"):
            self.manager.install(KEY, test_catalogue.silent)
        self.automatic.assert_called_once()
        self.f.download.assert_not_called()
        self.assertFalse((self.manager.profile(KEY) / ".actif").is_symlink())

    def test_bad_optional_import_keeps_installed_version(self):
        self.manager.install(KEY, test_catalogue.silent)
        before = self.manager.state(KEY)
        (self.manager.imports / self.spec["file"]).write_bytes(b"partial")
        with self.assertRaisesRegex(ValueError, "(?i)jar"):
            self.manager.update(KEY, test_catalogue.silent)
        self.assertEqual(self.manager.state(KEY), before)
        self.assertEqual(self.installed_jar(), self.light)
        self.automatic.assert_called_once()

    def test_update_to_full_jar_preserves_world_and_voxlink_identity(self):
        self.manager.install(KEY, test_catalogue.silent)
        self.assertEqual(self.installed_jar(), self.light)
        tag = online.profile_tag(self.manager, KEY)
        level = self.manager.profile(KEY) / "saves/foret/level.dat"
        level.parent.mkdir()
        level.write_bytes(b"monde")
        self.path.write_bytes(self.jar)
        menu = Selection(self.manager.entries(), KEY)
        self.assertEqual(KEYS["F5"], PAD["y"])
        self.assertIsNone(menu.command(KEYS["F5"]))
        self.assertEqual(menu.command(PAD["b"]), "update")
        self.manager.update(KEY, test_catalogue.silent)
        self.assertEqual(self.installed_jar(), self.jar)
        self.assertEqual(online.profile_tag(self.manager, KEY), tag)
        self.assertEqual(level.read_bytes(), b"monde")
        self.automatic.assert_called_once()
        self.f.download.assert_called_once()

    def test_import_verified_then_reused_in_separate_survival_world(self):
        self.path.write_bytes(self.jar)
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
        self.assertEqual(self.installed_jar(), self.jar)
        self.f.download.assert_not_called()
        self.automatic.assert_not_called()
        self.manager.uninstall(KEY, test_catalogue.silent)
        self.assertEqual((world / "level.dat").read_bytes(), b"monde")

    def test_guide_and_translations(self):
        rows = self.manager.entries()
        item = next(row for row in rows if row["id"] == KEY)
        card = item["fiche"]
        guide = str(Guide(self.manager, rows, KEY).item)
        for part in (self.spec["file"], "2 × 2", "diamant", "Nâga", "0.20.0", "non officiel",
                     "JAR original facultatif"):
            self.assertIn(part, guide)
        for language in LANGUAGES.keys() - {"fr"}:
            tr = Text(language)
            for label in (item["description"], item["hint"], "JAR original facultatif", card.langues,
                          card.validation, card.preuve, *DETAILS[KEY]):
                with self.subTest(language=language, label=label):
                    self.assertNotEqual(tr(label), label)
