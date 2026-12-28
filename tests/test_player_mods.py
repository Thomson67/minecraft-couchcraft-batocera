"""Corps en vue subjective et skins 3D, sans réseau ni Minecraft."""
import json
from itertools import product
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import catalogue_port
import captures
import graphismes
import test_realisme
import online
from test_catalogue import archive, silent
from test_player_animations import mod_ids
from test_vestiaire import skin


class PlayerMods(unittest.TestCase):
    def setUp(self):
        graphics = test_realisme.Graphics("runTest")
        self.addCleanup(graphics.doCleanups)
        graphics.setUp()
        self.f, self.c, self.choose = graphics.f, graphics.c, graphics.choose
        self.mods = graphics.mods
        self.screenshot = graphics.screenshot

    def test_legacy_defaults_and_independent_switches(self):
        legacy = dict(self.c.graphics(), fps_limit="60")
        del legacy["firstperson"], legacy["skinlayers3d"]
        (self.c.render_root / "global.json").write_text(json.dumps(legacy))
        self.assertEqual(self.c.graphics(), dict(legacy, firstperson="off", skinlayers3d="off"))
        self.assertNotIn("fabric.modsFolder", self.f.launch_env("classic")["_JAVA_OPTIONS"])
        self.f.download.assert_not_called()
        for body, layers in (("on", "off"), ("on", "on"), ("off", "on"), ("off", "off")):
            with self.subTest(body=body, layers=layers):
                self.choose("custom", firstperson=body, skinlayers3d=layers)
                self.f.download.reset_mock()
                env = self.f.launch_env("classic")
                self.f.download.assert_not_called()
                active = "on" in (body, layers)
                self.assertEqual("fabric.modsFolder" in env["_JAVA_OPTIONS"], active)
                ids = mod_ids(self.mods)
                self.assertEqual(ids.count("fabric-api"), int(active))
                for mod in ("firstperson", "notenoughanimations"):
                    self.assertEqual(ids.count(mod), int(body == "on"))
                self.assertEqual(ids.count("skinlayers3d"), int(layers == "on"))
                self.assertNotIn("couchcraft_relief", ids)
                self.assertNotIn("couchcraft_omega", ids)
        self.assertFalse(self.mods.exists())

    @patch("captures.time.time_ns", return_value=1)
    def test_f2_preserves_existing_slots_and_distinguishes_player_combinations(self, _clock):
        cases = []
        for preset, animations in product(("custom", "realistic", "ultra_realistic"), ("classic", "smooth")):
            values = dict(self.c.graphics(), preset=preset, animations=animations, dof="cinematic")
            if preset == "custom":
                legacy = "custom-a928fee2ce4cb207" if animations == "classic" else "custom-fa415d5f05ed14f4"
            else:
                legacy = preset + ("-smooth" if animations == "smooth" else "")
            self.assertEqual(captures.request("preset", values).slot, legacy)
            del values["firstperson"], values["skinlayers3d"]
            self.assertEqual(captures.request("preset", values).slot, legacy)
            for body, layers in product(("off", "on"), repeat=2):
                settings = dict(values, firstperson=body, skinlayers3d=layers)
                cases.append(settings)
                captures.begin(self.c, "classic", settings)
                self.screenshot(len(cases))
                captures.collect(self.c)
        for i, settings in enumerate(cases, 1):
            with self.subTest(settings=settings):
                view = captures.request("preset", settings)
                path, kind = captures.preview(self.c, view)
                self.assertEqual(kind, "local")
                self.assertEqual(path.read_bytes(), test_realisme.png(i))

    def test_realistic_campaign_and_classic_share_animations_and_keep_personal_jars(self):
        self.c.install("phare", silent)
        campaign = self.c.profile("phare")
        mods = ("firstperson", "notenoughanimations", "skinlayers3d")
        personal = self.f.mod.parent
        for mod in (*mods, "fabric-api", "other_mod", "couchcraft_relief"):
            (personal / f"manual-{mod}.jar").write_bytes(archive({"fabric.mod.json": {"id": mod}}))
        originals = {p.name: p.read_bytes() for p in personal.iterdir()}
        self.choose("realistic", firstperson="on", skinlayers3d="on", animations="smooth")
        for key, folder in (("classic", self.mods), ("phare", campaign / ".session/mods")):
            self.f.launch_env(key)
            ids = mod_ids(folder)
            for mod in (*mods, "fabric-api", "couchcraft_omega", "spa_packs", "couchcraft_relief"):
                self.assertEqual(ids.count(mod), 1, (key, mod))
            self.assertEqual((folder / graphismes.RELIEF_MOD).read_bytes(),
                             (catalogue_port.SOURCE / graphismes.RELIEF_MOD).read_bytes())
            for mod in mods:
                name = self.c.render_files[mod]["file"]
                self.assertEqual((folder / name).read_bytes(), self.f.mock_data[name])
        self.assertIn("other_mod", mod_ids(self.mods))
        self.assertTrue({*mods, "couchcraft_relief"}.isdisjoint(mod_ids(campaign / ".actif/mods")))
        self.assertEqual({p.name: p.read_bytes() for p in personal.iterdir()}, originals)

    def test_wardrobe_independent_of_skin_layers(self):
        wardrobe = self.c.wardrobe
        choices = dict.fromkeys(wardrobe.players(), "custom")
        folder = self.f.classic / "skins"
        folder.mkdir(exist_ok=True)
        for name in choices:
            (folder / f"{name}.png").write_bytes(skin(name))
        wardrobe.save("classic", dict(enabled=True, choices=choices), silent)
        for layers, animations in product(("on", "off"), ("classic", "smooth")):
            self.choose("custom", skinlayers3d=layers, animations=animations)
            self.f.launch_env("classic")
            self.assertTrue((self.mods / self.c.files["customskinloader"]["file"]).is_file())
            self.assertEqual("skinlayers3d" in mod_ids(self.mods), layers == "on")
            self.assertEqual("couchcraft_relief" in mod_ids(self.mods), layers == "on" and animations == "smooth")
            self.assertEqual("couchcraft_animations" in mod_ids(self.mods), animations == "smooth")
            self.assertEqual(wardrobe.current("classic")["choices"], choices)
            for name in choices:
                equipped = self.f.classic / "CustomSkinLoader/LocalSkin/skins" / f"{name}.png"
                self.assertEqual(equipped.read_bytes(), skin(name))

    def test_relief_bridge_is_client_only_and_pinned_to_both_mods(self):
        self.assertIn(graphismes.RELIEF_MOD, catalogue_port.FILES)
        with ZipFile(catalogue_port.SOURCE / graphismes.RELIEF_MOD) as jar:
            meta = json.loads(jar.read("fabric.mod.json"))
            self.assertEqual(meta["environment"], "client")
            for mod in ("spa_packs", "skinlayers3d"):
                self.assertEqual(meta["depends"][mod], "=" + self.c.render_files[mod]["version"])
            self.assertEqual({name for name in jar.namelist() if name.endswith(".class")},
                             {"fr/couchcraft/relief/mixin/BendAccess.class",
                              "fr/couchcraft/relief/mixin/AnimatedLayers.class"})
        self.choose("custom", animations="smooth", skinlayers3d="on")
        self.f.launch_env("classic")
        previous = self.mods.resolve()
        with patch.object(graphismes, "RELIEF_HASH", "0" * 64):
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                self.f.launch_env("classic")
            self.assertEqual(self.mods.resolve(), previous)
            self.choose("custom", animations="classic", skinlayers3d="on")
            self.f.launch_env("classic")
            self.assertNotIn("couchcraft_relief", mod_ids(self.mods))

    def test_conflicts_detected_by_mod_id(self):
        manual = self.f.mod.parent / "renamed.jar"
        for mod, body, layers in (("tlskincape", "on", "off"), ("tlskincape", "off", "on"),
                                  ("fastanim", "on", "off"), ("FastAnim", "on", "on")):
            with self.subTest(mod=mod, firstperson=body, skinlayers3d=layers):
                data = archive({"fabric.mod.json": {"id": mod}})
                manual.write_bytes(data)
                self.choose("custom", firstperson=body, skinlayers3d=layers)
                with self.assertRaisesRegex(ValueError, "renamed.jar incompatible avec First-person Model"):
                    self.f.launch_env("classic")
                self.assertEqual(manual.read_bytes(), data)

    def test_client_effects_leave_room_tag_unchanged_and_survive_fixed_textures(self):
        before = online.profile_tag(self.c, "classic")
        self.choose("custom", firstperson="on", skinlayers3d="on")
        self.f.launch_env("classic")
        self.assertEqual(online.profile_tag(self.c, "classic"), before)
        for key in ("rulezero", "silta", "anaglyph", "city"):
            settings = self.c.graphics(key)
            self.assertEqual(settings["texture"], "default")
            for name in ("firstperson", "skinlayers3d"):
                self.assertEqual(settings[name], "on")

    def test_bad_dependency_hash_keeps_previous_session(self):
        self.choose("custom", skinlayers3d="on")
        self.f.launch_env("classic")
        previous = self.c.graphics()
        filename = self.c.render_files["notenoughanimations"]["file"]
        data = self.f.mock_data[filename]
        self.f.mock_data[filename] = data[:-1] + bytes([data[-1] ^ 1])
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            self.choose("custom", firstperson="on")
        self.assertEqual(self.c.graphics(), previous)
        self.assertFalse((self.c.render_root / "cache" / filename).exists())
        self.assertIn("skinlayers3d", mod_ids(self.mods))
        self.assertNotIn("firstperson", mod_ids(self.mods))
