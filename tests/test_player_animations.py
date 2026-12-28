"""Animations du joueur avec des JAR de test, sans réseau ni Minecraft."""
import hashlib
import json
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import catalogue_port
import graphismes
import test_realisme
from test_catalogue import archive, silent
from test_vestiaire import skin


def mod_ids(folder):
    ids = []
    for path in folder.glob("*.jar"):
        with ZipFile(path) as jar:
            ids.append(json.loads(jar.read("fabric.mod.json"))["id"])
    return ids


class PlayerAnimations(unittest.TestCase):
    def setUp(self):
        graphics = test_realisme.Graphics("runTest")
        self.addCleanup(graphics.doCleanups)
        graphics.setUp()
        self.f, self.c, self.choose = graphics.f, graphics.c, graphics.choose
        self.mods = graphics.mods
        self.spa = self.c.render_files["spa_packs"]
        self.api = self.c.files["fabric-api"]["file"]

    def test_legacy_settings_keep_classic_without_download(self):
        self.assertEqual(list(dict(graphismes.choices("classic")["animations"])), ["classic", "smooth"])
        self.assertEqual(self.c.graphics()["animations"], "classic")
        legacy = dict(self.c.graphics(), fps_limit="60")
        del legacy["animations"]
        for filename in ("classic.json", "global.json"):
            (self.c.render_root / filename).write_text(json.dumps(legacy))
            self.assertEqual(self.c.graphics(), dict(legacy, animations="classic"))
            self.assertNotIn("fabric.modsFolder", self.f.launch_env("classic")["_JAVA_OPTIONS"])
        self.f.download.assert_not_called()

    def test_classic_isolated_session_deduplicates_manual_jars_and_restores_mods(self):
        personal = self.f.mod.parent
        for mod in ("fabric-api", "spa_packs", "couchcraft_animations", "other_mod"):
            (personal / f"manual-{mod}.jar").write_bytes(archive({"fabric.mod.json": {"id": mod}}))
        originals = {p.name: p.read_bytes() for p in personal.iterdir()}
        self.choose("custom", animations="smooth")
        self.assertIn("fabric.modsFolder", self.f.launch_env("classic")["_JAVA_OPTIONS"])
        ids = mod_ids(self.mods)
        for mod in ("couchcraft", "fabric-api", "spa_packs", "couchcraft_animations", "other_mod"):
            self.assertEqual(ids.count(mod), 1)
        for name in (self.api, self.spa["file"]):
            self.assertEqual((self.mods / name).read_bytes(), self.f.mock_data[name])
        self.assertIsNone(self.c.wardrobe.current("classic"))
        self.f.download.reset_mock()
        self.choose("custom", animations="classic")
        self.assertNotIn("animations", json.loads((self.c.render_root / "global.json").read_text()))
        self.assertNotIn("fabric.modsFolder", self.f.launch_env("classic")["_JAVA_OPTIONS"])
        self.assertFalse(self.mods.exists())
        self.assertEqual({p.name: p.read_bytes() for p in personal.iterdir()}, originals)
        self.choose("custom", animations="smooth")
        self.f.launch_env("classic")
        self.f.download.assert_not_called()

    def test_omega_realistic_and_campaign_share_setting_without_changing_bundle(self):
        self.c.install("phare", silent)
        campaign = self.c.profile("phare")
        for preset in ("custom", "realistic", "ultra_realistic"):
            for animations in ("smooth", "classic"):
                with self.subTest(preset=preset, animations=animations):
                    self.choose(preset, engine="omega" if preset == "custom" else "classic", animations=animations)
                    for key, mods in (("classic", self.mods), ("phare", campaign / ".session/mods")):
                        self.f.launch_env(key)
                        ids = mod_ids(mods)
                        self.assertEqual(ids.count("fabric-api"), 1)
                        self.assertEqual(ids.count("spa_packs"), int(animations == "smooth"))
                        self.assertEqual(ids.count("couchcraft_animations"), int(animations == "smooth"))
                        self.assertIn("couchcraft_omega", ids)
                    self.assertNotIn("spa_packs", mod_ids(campaign / ".actif/mods"))

    def test_fixed_texture_campaign_adds_api_only_for_animated_session(self):
        self.c.install("city", silent)
        mods = self.c.profile("city") / ".session/mods"
        for animations in ("smooth", "classic"):
            self.choose("realistic", animations=animations)
            self.f.launch_env("city")
            ids = mod_ids(mods)
            self.assertIn("couchcraft", ids)
            for mod in ("spa_packs", "couchcraft_animations", "fabric-api"):
                self.assertEqual(ids.count(mod), int(animations == "smooth"))

    def test_split_helper_is_pinned_and_only_used_with_managed_spa(self):
        self.assertIn(graphismes.ANIMATIONS_MOD, catalogue_port.FILES)
        self.choose("custom", animations="smooth")
        self.f.launch_env("classic")
        helper = self.mods / graphismes.ANIMATIONS_MOD
        with ZipFile(helper) as jar:
            meta = json.loads(jar.read("fabric.mod.json"))
            self.assertEqual(meta["depends"]["spa_packs"], "=" + self.spa["version"])
            self.assertEqual(meta["environment"], "client")
            self.assertEqual([x for x in jar.namelist() if x.endswith(".class")],
                             ["fr/couchcraft/animations/mixin/SharedViews.class"])
        previous = helper.resolve()
        with patch.object(graphismes, "ANIMATIONS_HASH", "0" * 64):
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                self.f.launch_env("classic")
            self.assertEqual(previous, helper.resolve())
            self.choose("custom", animations="classic", firstperson="on")
            self.f.launch_env("classic")
            self.assertFalse(helper.exists())

    def test_wardrobe_independent_of_animations(self):
        wardrobe = self.c.wardrobe
        choices = dict.fromkeys(wardrobe.players(), "custom")
        folder = self.f.classic / "skins"
        folder.mkdir(exist_ok=True)
        for name in choices:
            (folder / f"{name}.png").write_bytes(skin(name))
        wardrobe.save("classic", dict(enabled=True, choices=choices), silent)
        loader = self.c.files["customskinloader"]["file"]
        for animations in ("smooth", "classic"):
            self.choose("custom", animations=animations)
            self.f.launch_env("classic")
            self.assertTrue((self.mods / loader).is_file())
            self.assertEqual((self.mods / self.spa["file"]).exists(), animations == "smooth")
            self.assertEqual(wardrobe.current("classic")["choices"], choices)
            for name in choices:
                equipped = self.f.classic / "CustomSkinLoader/LocalSkin/skins" / f"{name}.png"
                self.assertEqual(equipped.read_bytes(), skin(name))

    def test_invalid_sha512_keeps_previous_settings_and_session(self):
        self.choose("custom", engine="omega")
        self.f.launch_env("classic")
        previous = self.c.graphics()
        filename = self.spa["file"]
        original = self.f.mock_data[filename]
        self.assertEqual(self.spa["sha512"], hashlib.sha512(original).hexdigest())
        self.f.mock_data[filename] = original[:-1] + bytes([original[-1] ^ 1])
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            self.choose("custom", animations="smooth")
        self.assertEqual(self.c.graphics(), previous)
        self.assertFalse((self.c.render_root / "cache" / filename).exists())
        self.assertIn("couchcraft_omega", mod_ids(self.mods))
        self.assertNotIn("spa_packs", mod_ids(self.mods))

    def test_conflicting_manual_mod_rejected_only_with_smooth(self):
        manual = self.f.mod.parent / "renamed.jar"
        for mod in ("smoothplayeranimations", "smoothplayeranimations_lv2", "mc_motion_matching"):
            with self.subTest(mod=mod):
                manual.write_bytes(archive({"fabric.mod.json": {"id": mod}}))
                self.choose("custom", engine="omega", animations="classic")
                self.f.launch_env("classic")
                self.assertIn(mod, mod_ids(self.mods))
                self.choose("custom", engine="classic", animations="smooth")
                with self.assertRaisesRegex(ValueError, r"renamed\.jar.*Smooth Player Animations"):
                    self.f.launch_env("classic")
                self.assertEqual(manual.read_bytes(), (self.mods / manual.name).read_bytes())
