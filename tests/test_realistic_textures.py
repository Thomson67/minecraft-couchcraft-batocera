"""Sélection indépendante des textures des profils réalistes, sans téléchargement réseau."""
import json
import unittest
from zipfile import ZipFile

import graphismes
import realisme
import test_realisme
from test_catalogue import silent


def active_packs(game):
    line, = (s for s in (game / "options.txt").read_text().splitlines() if s.startswith("resourcePacks:"))
    return [p[5:] for p in json.loads(line.partition(":")[2]) if p.startswith("file/")]


class RealisticTextures(unittest.TestCase):
    def setUp(self):
        graphics = test_realisme.Graphics("runTest")
        self.addCleanup(graphics.doCleanups)
        graphics.setUp()
        self.f, self.c, self.choose = graphics.f, graphics.c, graphics.choose
        self.mods = graphics.mods
        self.names = {name: self.c.files[slug]["file"] for name, slug in graphismes.TEXTURES.items()}
        self.names["patrix"] = self.c.render_files["patrix"]["file"]

    def test_only_selected_pack_downloaded_and_enabled_with_both_presets(self):
        for texture in ("rotrblocks3d", "modernarch", "optimum", "rotrblocks", "patrix"):
            for preset in ("realistic", "ultra_realistic"):
                with self.subTest(preset=preset, texture=texture):
                    self.f.download.reset_mock()
                    self.choose(preset, texture="faithful64", patrix_mobs="off", **{preset + "_texture": texture})
                    self.f.launch_env("classic")
                    downloads = [call.args[0]["file"] for call in self.f.download.call_args_list
                                 if call.args[0]["file"] in self.names.values()]
                    filename = self.names[texture]
                    self.assertEqual(downloads, [filename] if preset == "realistic" else [])
                    self.assertEqual(active_packs(self.f.classic), [filename])
                    self.assertTrue((self.f.classic / "resourcepacks" / filename).is_file())
                    name = realisme.FOREGROUND[realisme.NORMAL]
                    self.assertIn("shaderPack=" + name, (self.f.classic / "config/iris.properties").read_text())
                    shader = (self.f.classic / "shaderpacks" / (name + ".txt")).read_text().splitlines()
                    hd = texture != "patrix"
                    self.assertIn("SPECULAR_MAP=false", shader)
                    self.assertEqual("TEXTURE_FORMAT=0" in shader, hd)
                    self.assertIn("PARALLAX=false", shader)
                    self.assertIn("NORMAL_MAP=true", shader)
                    self.assertTrue((self.mods / realisme.DISTANCE_MOD).is_file())
                    for mod in (*graphismes.RENDER_MODS, *realisme.EXTRAS):
                        self.assertTrue((self.mods / self.c.render_files[mod]["file"]).is_file())
                    physics = self.mods / self.c.render_files["physicsmod"]["file"]
                    self.assertEqual(physics.exists(), preset == "ultra_realistic")

    def test_upgrade_and_independent_preferences(self):
        path = self.c.render_root / "global.json"
        old = dict(self.c.graphics(), preset="realistic", texture="faithful", animations="smooth")
        for field in ("realistic_texture", "ultra_realistic_texture", "patrix_mobs"):
            old.pop(field)
        path.write_text(json.dumps(old))
        self.assertEqual(self.c.graphics(), dict(old, realistic_texture="patrix", ultra_realistic_texture="patrix",
                                                patrix_mobs=graphismes.defaults("classic")["patrix_mobs"]))
        self.assertEqual(json.loads(path.read_text()), old)
        self.choose("realistic", realistic_texture="modernarch", patrix_mobs="off")
        self.choose("ultra_realistic", ultra_realistic_texture="rotrblocks3d", patrix_mobs="off")
        self.choose("custom")
        self.f.download.reset_mock()
        for preset, texture in (("custom", "faithful"), ("realistic", "modernarch"),
                                ("ultra_realistic", "rotrblocks3d"), ("custom", "faithful")):
            self.choose(preset)
            self.f.launch_env("classic")
            self.assertEqual(active_packs(self.f.classic), [self.names[texture]])
            self.assertTrue((self.mods / self.c.render_files["spa_packs"]["file"]).is_file())
        self.f.download.assert_not_called()

    def test_ultra_pro_materials_and_recovery_of_personal_shader_options(self):
        pro = self.c.render_files["physicsmod-pro"]["file"]
        (self.c.imports / pro).write_bytes(self.f.mock_data[pro])
        options = self.f.classic / "shaderpacks/Derivative-Pro.zip.txt"
        options.parent.mkdir(exist_ok=True)
        original = ["OTHER=true", "TEXTURE_FORMAT=1", "PARALLAX_SAMPLES=60", "PARALLAX_SHADOW=true"]
        options.write_text("\n".join(original) + "\n")
        self.choose("ultra_realistic", ultra_realistic_texture="rotrblocks3d", patrix_mobs="off", dof="light")
        self.f.launch_env("classic")
        lines = options.read_text().splitlines()
        for setting in ("OTHER=true", "TEXTURE_FORMAT=0", "PARALLAX=false", "SPECULAR_MAP=false"):
            self.assertIn(setting, lines)
        self.choose("ultra_realistic", ultra_realistic_texture="patrix")
        self.f.launch_env("classic")
        self.assertIn("PARALLAX=false", options.read_text().splitlines())
        self.choose("custom")
        self.f.launch_env("classic")
        self.assertCountEqual(options.read_text().splitlines(), original)

    def test_campaign_uses_session_pack_except_for_fixed_resources(self):
        for key in ("phare", "silta"):
            self.c.install(key, silent)
        self.choose("realistic", realistic_texture="rotrblocks", patrix_mobs="off")
        saved = self.c.graphics()
        self.f.download.reset_mock()
        self.f.launch_env("phare")
        game = self.c.profile("phare")
        filename = self.names["rotrblocks"]
        self.assertEqual(active_packs(game), [filename])
        self.assertTrue((game / ".session/resourcepacks" / filename).is_file())
        self.assertFalse((game / ".actif/resourcepacks" / filename).exists())
        for key in graphismes.FIXED_TEXTURES:
            self.assertEqual(self.c.graphics(key)["preset"], "custom")
            self.assertEqual(self.c.graphics(key)["texture"], "default")
        self.f.launch_env("silta")
        fixed = self.c.profile("silta")
        self.assertIn(self.c.files["silta-resources"]["file"], active_packs(fixed))
        self.assertFalse((fixed / ".session/resourcepacks" / filename).exists())
        self.assertEqual(self.c.graphics(), saved)
        self.f.download.assert_not_called()

    def test_patrix_mobs_overlay_is_scoped_ordered_and_reversible(self):
        game = self.f.classic
        self.choose("custom", texture="faithful", patrix_mobs="on")
        self.f.launch_env("classic")
        self.assertFalse((self.c.render_root / "cache" / self.names["patrix"]).exists())
        self.choose("realistic", realistic_texture="rotrblocks3d", ultra_realistic_texture="modernarch")
        self.f.launch_env("classic")
        hd, overlay = active_packs(game)
        self.assertEqual(hd, self.names["rotrblocks3d"])
        self.assertRegex(overlay, r"^Couchcraft-Patrix-Mobs-.+\.zip$")
        self.assertFalse((game / "resourcepacks" / self.names["patrix"]).exists())
        with ZipFile(game / "resourcepacks" / overlay) as pack:
            self.assertCountEqual(pack.namelist(), [
                "pack.mcmeta", "assets/minecraft/textures/entity/cow/cow.png",
                "assets/minecraft/optifine/cem/cow.jem",
                "assets/minecraft/optifine/random/entity/cow/cow.properties",
            ])
            self.assertIn("pack", json.loads(pack.read("pack.mcmeta")))
            self.assertEqual(pack.read("assets/minecraft/textures/entity/cow/cow.png"), b"cow")
        self.choose("ultra_realistic")
        self.f.launch_env("classic")
        self.assertEqual(active_packs(game), [self.names["modernarch"], overlay])
        self.choose("custom")
        self.f.launch_env("classic")
        self.assertEqual(active_packs(game), [self.names["faithful"]])
        self.f.download.reset_mock()
        for enabled, expected in (("off", [hd]), ("on", [hd, overlay])):
            self.choose("realistic", patrix_mobs=enabled)
            self.f.launch_env("classic")
            self.assertEqual(active_packs(game), expected)
        self.choose("realistic", realistic_texture="patrix")
        self.f.launch_env("classic")
        self.assertEqual(active_packs(game), [self.names["patrix"]])
        self.f.download.assert_not_called()

    def test_mobs_enabled_by_default_and_explicit_opt_out_survives_reload(self):
        self.assertEqual(self.c.graphics()["patrix_mobs"], "on")
        self.choose("realistic", realistic_texture="rotrblocks3d", ultra_realistic_texture="modernarch")
        self.f.launch_env("classic")
        self.assertEqual(len(active_packs(self.f.classic)), 2)
        self.choose("realistic", patrix_mobs="off")
        self.assertEqual(json.loads((self.c.render_root / "global.json").read_text())["patrix_mobs"], "off")
        self.choose("ultra_realistic")
        self.assertEqual(self.c.graphics()["patrix_mobs"], "off")
        self.f.launch_env("classic")
        self.assertEqual(active_packs(self.f.classic), [self.names["modernarch"]])

    def test_patrix_mobs_only_in_eligible_campaign_sessions(self):
        for key in ("phare", "silta"):
            self.c.install(key, silent)
        self.choose("realistic", realistic_texture="optimum", patrix_mobs="on")
        self.f.launch_env("phare")
        game = self.c.profile("phare")
        hd, overlay = active_packs(game)
        self.assertEqual(hd, self.names["optimum"])
        self.assertTrue((game / ".session/resourcepacks" / overlay).is_file())
        self.assertFalse((game / ".actif/resourcepacks" / overlay).exists())
        self.f.launch_env("silta")
        fixed = self.c.profile("silta")
        self.assertEqual(active_packs(fixed), [self.c.files["silta-resources"]["file"]])
        self.assertFalse((fixed / ".session/resourcepacks" / overlay).exists())

    def test_rejected_texture_preserves_playable_settings(self):
        self.choose("ultra_realistic", ultra_realistic_texture="optimum", patrix_mobs="off")
        self.f.launch_env("classic")
        saved = self.c.graphics()
        self.f.download.reset_mock()
        with self.assertRaises(ValueError):
            self.choose("realistic", realistic_texture="faithful")
        self.f.download.assert_not_called()
        filename = self.names["modernarch"]
        data = self.f.mock_data[filename]
        self.f.mock_data[filename] = data[:-1] + bytes([data[-1] ^ 1])
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            self.choose("ultra_realistic", ultra_realistic_texture="modernarch")
        self.assertFalse((self.c.render_root / "cache" / filename).exists())
        self.assertEqual(self.c.graphics(), saved)
        self.f.launch_env("classic")
        self.assertEqual(active_packs(self.f.classic), [self.names["optimum"]])
