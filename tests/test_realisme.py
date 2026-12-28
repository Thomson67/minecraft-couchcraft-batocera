"""Installations de session, transitions, captures et téléchargement sans Minecraft."""
import hashlib
import json
import os
from pathlib import Path
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile

import captures
from catalogue import fetch as download
import catalogue_port
import graphismes
import realisme
import test_catalogue as fixtures


def png(index=0):
    return (catalogue_port.SOURCE / tuple(catalogue_port.INCLUDED_SKINS)[index]).read_bytes()


class Graphics(unittest.TestCase):
    def setUp(self):
        self.f = fixtures.Profiles("runTest")
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.addCleanup(self.f.tearDown)
        self.c = self.f.c
        self.f.render_fixture()
        self.game = self.f.classic
        self.mods = self.c.render_root / ".session/mods"
        self.cfg = self.game / 'config'
        self.iris = self.cfg / 'iris.properties'
        self.opts = self.game / 'options.txt'
        self.shaders = self.game / 'shaderpacks'
        self.specs = self.c.render_files
        for key, entries in {
            'patrix': {
                'pack.mcmeta': {"pack": {"min_format": 97, "max_format": 97}},
                'assets/minecraft/textures/entity/cow/cow.png': b'cow',
                'assets/minecraft/optifine/cem/cow.jem': {},
                'assets/minecraft/optifine/random/entity/cow/cow.properties': b'skins.1=1',
                'assets/minecraft/textures/block/stone.png': b'stone',
                'assets/minecraft/optifine/cem/bell.jem': {},
                'assets/minecraft/textures/entity/chest/normal.png': b'chest',
                'assets/minecraft/textures/entity/equipment/humanoid/iron.png': b'armor',
            },
            'derivative': {
                'shaders/shaders.properties': b'',
                'shaders/program/Post/Temporal.vert': (
                    b'centerDepthSmooth = mix(prevCenterDepth, centerDepth, FOCUSING_SPEED);\r\n'),
                'shaders/program/Post/DoF.glsl': (
                    b'float dist = GetDepthLinear(depth);\n'
                    b'CoC *= screenSize * DOF_INTENSITY * 1e3 * TAU;\n'
                    b'IsDofHandPixel(sampleCoordR) IsDofHandPixel(sampleCoord)\n'
                    b'IsDofHandPixel(sampleCoordB) IsDofHandPixel(sampleCoord)\n'
                    b'sceneData *= rSteps;\n'),
                'shaders/program/Gbuffers/Water.vert': b'viewPos = gl_ModelViewMatrix * gl_Vertex;',
                'shaders/program/Gbuffers/Water.frag': b'if (materialIDs == 17u) normalData = FixWaterNormal(a);',
            },
            'physicsmod-pro': {'fabric.mod.json': {'id': 'physicsmod', 'version': '190b'}},
        }.items():
            data = fixtures.archive(entries)
            spec = self.specs[key]
            spec.update(size=len(data), sha256=hashlib.sha256(data).hexdigest())
            self.f.mock_data[spec["file"]] = data

    def choose(self, preset, **kw):
        values = dict(self.c.graphics(), preset=preset, **kw)
        self.c.set_graphics("classic", values, fixtures.silent)
        self.assertEqual(self.c.graphics(), values)

    def test_from_manual_to_realistic_ultra_then_back(self):
        self.opts.write_text('version:5023\nrenderDistance:23\nsimulationDistance:9\nresourcePacks:["vanilla","file/mine.zip"]\n')
        self.iris.write_text("custom=yes\n")
        self.shaders.mkdir()
        derivative = self.shaders / "Derivative.zip.txt"
        derivative.write_text("NORMAL_MAP=false\nOTHER=true\n")
        self.choose("custom", engine="omega", shader="unbound", texture="faithful64", backend="vulkan",
                    vsync="off", fps_limit="60")
        self.f.launch_env("classic")
        personal = self.shaders / "ComplementaryUnbound_r5.10.1.zip.txt"
        old = personal.read_bytes()
        self.choose("realistic", dof="cinematic")
        env = self.f.launch_env("classic")
        self.assertEqual(env["COUCHCRAFT_RENDER_PRESET"], "realistic")
        self.assertNotIn(self.f.base.JVM_OPTIONS, env["JAVA_TOOL_OPTIONS"])
        self.assertIn("shaderPack=Derivative.zip", self.iris.read_text())
        self.assertFalse(personal.exists())
        self.assertIn("NORMAL_MAP=true", derivative.read_text())
        self.assertIn("OTHER=true", derivative.read_text())
        self.assertIn("PARALLAX=false", derivative.read_text())
        self.assertIn("SPECULAR_MAP=false", derivative.read_text())
        for option in ("renderDistance:16", "simulationDistance:8", 'preferredGraphicsBackend:"opengl"',
                       'maxFps:60', 'enableVsync:false', 'file/Patrix_26.3_32x_basic.zip',
                       'continuity:glass_pane_culling_fix'):
            self.assertIn(option, self.opts.read_text())
        self.assertTrue((self.mods / realisme.DISTANCE_MOD).is_file())
        for key in (*realisme.EXTRAS, *graphismes.RENDER_MODS):
            self.assertTrue((self.mods / self.specs[key]["file"]).is_file())
        self.assertFalse((self.mods / self.specs["physicsmod"]["file"]).exists())
        self.f.download.reset_mock()
        self.choose("ultra_realistic")
        self.assertEqual(self.f.download.call_count, 1)
        self.assertEqual(self.f.launch_env("classic")["COUCHCRAFT_RENDER_PRESET"], "ultra_realistic")
        self.assertIn("renderDistance:32", self.opts.read_text())
        self.assertIn("simulationDistance:12", self.opts.read_text())
        self.assertTrue((self.mods / self.specs["physicsmod"]["file"]).is_file())
        self.f.download.reset_mock()
        self.choose("custom")
        self.assertNotIn("preset", json.loads((self.c.render_root / 'global.json').read_text()))
        self.assertNotIn("COUCHCRAFT_RENDER_PRESET", self.f.launch_env("classic"))
        self.f.download.assert_not_called()
        self.assertEqual(old, personal.read_bytes())
        self.assertIn('preferredGraphicsBackend:"vulkan"', self.opts.read_text())
        self.assertIn("simulationDistance:9", self.opts.read_text())
        self.assertIn('renderDistance:23', self.opts.read_text())
        self.assertIn('NORMAL_MAP=false', derivative.read_text())
        self.assertNotIn('PARALLAX', derivative.read_text())
        self.assertFalse((self.mods / realisme.DISTANCE_MOD).exists())
        self.assertFalse((self.mods / self.specs["physicsmod"]["file"]).exists())
        self.c.set_graphics("classic", graphismes.defaults("classic"), fixtures.silent)
        self.f.launch_env("classic")
        self.assertIn('file/mine.zip', self.opts.read_text())
        self.assertEqual(self.iris.read_text(), "custom=yes\n")

    def test_pro_is_verified_and_only_activated_in_ultra(self):
        local = self.c.imports / self.specs['physicsmod-pro']['file']
        local.write_bytes(b'wrong')
        self.choose("realistic")
        with self.assertRaises(ValueError):
            self.choose("ultra_realistic")
        self.assertEqual(self.c.graphics()["preset"], "realistic")
        local.write_bytes(self.f.mock_data[local.name])
        cfg = self.cfg / 'physicsmod/physics_client_config.json'
        cfg.parent.mkdir()
        cfg.write_text('{"oceanPhysics":false, "shards": 50}')
        self.f.download.reset_mock()
        self.choose("ultra_realistic", dof="cinematic")
        self.f.launch_env("classic")
        self.f.download.assert_not_called()
        self.assertTrue((self.mods / local.name).is_file())
        self.assertFalse((self.mods / self.specs["physicsmod"]["file"]).exists())
        self.assertIn("shaderPack=Derivative-Pro.zip", self.iris.read_text())
        with ZipFile(self.shaders / "Derivative-Pro.zip") as z:
            self.assertIn(b'physics_oceanVertex', z.read('shaders/program/Gbuffers/Water.vert'))
            self.assertIn(b'physics_oceanFragment', z.read('shaders/program/Gbuffers/Water.frag'))
        self.assertEqual((self.shaders / "Derivative.zip").read_bytes(), self.f.mock_data['Derivative.zip'])
        self.assertTrue(json.loads(cfg.read_text())["oceanPhysics"])
        self.f.launch_env("classic")
        self.choose("realistic")
        self.f.launch_env("classic")
        self.assertNotIn("Pro", self.iris.read_text())
        self.assertEqual(json.loads(cfg.read_text()), {"oceanPhysics":False, "shards":50})
        self.assertFalse((self.mods / local.name).exists())
        self.assertTrue(local.exists())

    def test_modes_migration_and_duplicated_mod(self):
        self.c.install("phare", fixtures.silent)
        self.c.install("city", fixtures.silent)
        legacy = graphismes.defaults("classic")
        del legacy["preset"]
        (self.c.render_root / 'global.json').write_text(json.dumps(legacy))
        self.assertEqual(self.c.graphics()['preset'], "custom")
        (self.game / "mods/perso.jar").write_bytes(fixtures.archive({"fabric.mod.json":{"id":"lithium"}}))
        self.choose("realistic")
        self.f.launch_env("classic")
        self.assertFalse((self.mods / "perso.jar").exists())
        self.assertTrue((self.game / "mods/perso.jar").is_file())
        self.f.launch_env("phare")
        self.assertTrue((self.c.profile("phare") / ".session/mods" / realisme.DISTANCE_MOD).is_file())
        self.assertIn('Patrix', (self.c.profile("phare") / "options.txt").read_text())
        for mode in graphismes.FIXED_TEXTURES:
            self.assertEqual(self.c.graphics(mode)['preset'], 'custom')
            self.assertEqual(self.c.graphics(mode)['texture'], 'default')
        self.assertNotIn("COUCHCRAFT_RENDER_PRESET", self.f.launch_env("city"))
        self.assertNotIn("Patrix", (self.c.profile("city") / "options.txt").read_text())
        self.assertEqual(self.c.graphics()['preset'], 'realistic')

    def test_omega_cache_is_upgraded_on_first_launch(self):
        self.choose("custom", engine="omega")
        cache = self.c.render_root / "cache"
        omega = self.specs["couchcraft_omega"]["file"]
        self.assertIn("lab.8", omega)
        (cache / omega).rename(cache / "couchcraft-omega-0.2.0_lab.3.jar")
        self.f.download.reset_mock()
        self.f.launch_env("classic")
        self.assertEqual(self.f.download.call_count, 1)
        self.assertTrue((self.mods / omega).is_file())
        self.assertFalse(any("lab.3" in p.name for p in self.mods.iterdir()))

    def test_broken_download_keeps_previous_profile(self):
        self.choose("realistic")
        self.f.mock_data[self.specs["physicsmod"]["file"]] = b"bad"
        with self.assertRaises(ValueError):
            self.choose("ultra_realistic")
        self.assertEqual(self.c.graphics()["preset"], "realistic")
        self.f.launch_env("classic")

    def screenshot(self, index, game=None):
        shot = (game or self.game) / "screenshots" / f"{index}.png"
        shot.parent.mkdir(exist_ok=True)
        shot.write_bytes(png(index))
        os.utime(shot, (index, index))
        return shot

    @patch("captures.time.time_ns", return_value=1)
    def test_captures_offline_first_local_and_no_overwrite(self, _clock):
        self.screenshot(0)  # Antérieure au lancement
        captures.begin(self.c, "classic", "ultra_realistic")
        captures.collect(self.c)
        self.assertEqual(captures.preview(self.c, "ultra_realistic"), (None, ""))
        self.f.download.assert_not_called()
        with patch.dict(captures._EXAMPLES, {"reference": (6, 3, hashlib.sha256(b"jpg").hexdigest())}):
            self.f.mock_data['darknior-6.jpg'] = b'bad'
            with self.assertRaises(ValueError):
                captures.fetch(self.c, 'ultra_realistic')
            self.f.mock_data['darknior-6.jpg'] = b'jpg'
            self.assertEqual(captures.fetch(self.c, 'ultra_realistic')[1], "reference")
            self.assertEqual(captures.preview(self.c, 'ultra_realistic')[1], "reference")
            self.assertEqual(captures.preview(self.c, 'realistic'), (None, ''))
            self.assertEqual(captures.request("preset", dict(self.c.graphics(), preset="realistic")).example, "derivative")
            captures.begin(self.c, "classic", "ultra_realistic")
            local = self.screenshot(1)
            captures.collect(self.c)
            target, kind = captures.preview(self.c, 'ultra_realistic')
            self.assertEqual(kind, "local")
            self.assertEqual(target.read_bytes(), local.read_bytes())

    @patch("captures.time.time_ns", return_value=1)
    def test_custom_f2_follows_rendering_at_launch(self, _clock):
        first = self.c.graphics()
        self.f.launch_env("classic")
        self.screenshot(1)
        self.choose("custom", texture="faithful")
        second = self.c.graphics()
        captures.collect(self.c)
        self.assertEqual(captures.preview(self.c, captures.request("preset", second)), (None, ""))
        self.f.launch_env("classic")
        self.screenshot(2)
        captures.collect(self.c)
        for i, values in enumerate((first, second), 1):
            view = captures.request("preset", values)
            self.assertEqual(captures.preview(self.c, view)[0].read_bytes(), png(i))
        self.assertEqual(captures.preview(self.c, captures.request("texture", second)), (None, ""))

    def test_only_active_visual_settings_affect_preview(self):
        original = self.c.graphics()
        changed = dict(original, fps="on", vsync="off", fps_limit="60", quality="high")
        self.assertEqual(captures.request("preset", changed), captures.request("preset", original))
        for field in ("fps", "vsync", "fps_limit", "quality", "engine", "backend"):
            self.assertIsNone(captures.request(field, changed))
        active = dict(original, engine="omega", shader="unbound")
        self.assertNotEqual(captures.request("preset", active).slot,
                            captures.request("preset", dict(active, quality="high")).slot)
        for field in ("distance", "quality"):
            self.assertEqual(captures.request(field, active).example, "chart")

    @patch("captures.time.time_ns", return_value=1)
    def test_creatures_affect_captures_only_with_alternative_realistic_textures(self, _clock):
        values = dict(self.c.graphics(), preset="realistic", patrix_mobs="off")
        for preset in ("custom", "realistic", "ultra_realistic"):
            plain = dict(values, preset=preset)
            self.assertEqual(captures.request("preset", plain),
                             captures.request("preset", dict(plain, patrix_mobs="on")))
        values["realistic_texture"] = "rotrblocks3d"
        combined = dict(values, patrix_mobs="on")
        captures.begin(self.c, "classic", combined)
        self.screenshot(3)
        captures.collect(self.c)
        for field in ("texture", "preset"):
            self.assertEqual(captures.preview(self.c, captures.request(field, values)), (None, ""))
            path, kind = captures.preview(self.c, captures.request(field, combined))
            self.assertEqual(kind, "local")
            self.assertEqual(path.read_bytes(), png(3))

    @patch("captures.time.time_ns", return_value=1)
    def test_realistic_f2_matches_pack_preset_and_animation(self, _clock):
        cases = []
        for preset in ("realistic", "ultra_realistic"):
            for pack in ("patrix", "optimum", "rotrblocks", "rotrblocks3d", "modernarch"):
                for animations in ("classic", "smooth"):
                    values = dict(self.c.graphics(), preset=preset, animations=animations,
                                  **{preset + "_texture": pack})
                    view = captures.request("preset", values)
                    if pack == "patrix":
                        legacy = preset + ("-smooth" if animations == "smooth" else "")
                        self.assertEqual(view.slot, legacy + "-dof-foreground")
                    self.assertEqual(captures.preview(self.c, view), (None, ""))
                    captures.begin(self.c, "classic", values)
                    cases.append(values)
                    self.screenshot(len(cases))
                    captures.collect(self.c)
        for n, values in enumerate(cases, 1):
            for field in ("preset", "texture"):
                view = captures.request(field, dict(values, texture="faithful64"))
                path, kind = captures.preview(self.c, view)
                self.assertEqual(kind, "local")
                self.assertEqual(path.read_bytes(), png(n))

    @patch("captures.time.time_ns", return_value=1)
    def test_fixed_textures_never_replace_personal_preview(self, _clock):
        self.c.install("city", fixtures.silent)
        self.f.launch_env("classic")
        self.screenshot(1)
        self.f.launch_env("city")
        self.screenshot(2, self.c.profile("city"))
        captures.collect(self.c)
        view = captures.request("texture", self.c.graphics())
        self.assertEqual(captures.preview(self.c, view), (None, "personal"))

    @patch("captures.time.time_ns", return_value=1)
    def test_only_eight_custom_copies_preserving_originals(self, _clock):
        for i, (texture, _) in enumerate(graphismes.choices("classic")["texture"][:9], 1):
            values = dict(self.c.graphics(), texture=texture)
            captures.begin(self.c, "classic", values)
            self.screenshot(i)
            captures.collect(self.c)
            if i == 1:
                first = captures.preview(self.c, captures.request("preset", values))[0]
                os.utime(first, (1, 1))
        self.assertFalse(first.exists())
        self.assertEqual(len(list(self.c.render_root.glob("custom-*.png"))), 8)
        for i in range(1, 10):
            self.assertEqual((self.game / "screenshots" / f"{i}.png").read_bytes(), png(i))

    @patch.dict(captures._GALLERIES, {"faithful": ("1/2/example.png", len(png()), hashlib.sha256(png()).hexdigest())})
    @patch("catalogue.subprocess.run")
    def test_gallery_cache_survives_bad_response_and_failed_decode(self, curl):
        self.f.download.side_effect = download
        view = captures.request("texture", dict(self.c.graphics(), texture="faithful"))
        responses = iter((png(), b"<html>not an image</html>" * 3, png()))

        def receive(cmd, **kwargs):
            self.assertTrue(cmd[-1].startswith("https://media.forgecdn.net/attachments/"))
            self.assertNotIn("--location", cmd)
            Path(cmd[cmd.index("-o") + 1]).write_bytes(next(responses))
            return curl.return_value

        curl.side_effect = receive
        curl.return_value.returncode = 0
        target, kind = captures.fetch(self.c, view)
        self.assertEqual(kind, "faithful")
        self.assertEqual(captures.preview(self.c, view), (target, kind))
        curl.assert_called_once()
        with self.assertRaises(ValueError):
            captures.fetch(self.c, view)
        with self.assertRaises(OSError):
            captures.fetch(self.c, view, check_image=Mock(side_effect=OSError))
        self.assertEqual(target.read_bytes(), png())
