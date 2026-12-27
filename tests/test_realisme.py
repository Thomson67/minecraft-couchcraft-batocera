"""Installations de session, transitions, captures et téléchargement sans Minecraft."""
import hashlib
import json
import shutil
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import captures
import catalogue_port
import graphismes
import realisme
import test_catalogue as fixtures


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
            'patrix': {'pack.mcmeta': {}},
            'derivative': {
                'shaders/shaders.properties': b'',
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
        self.choose("realistic")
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
        self.choose("ultra_realistic")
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

    def test_captures_offline_first_local_and_no_overwrite(self):
        shots = self.game / 'screenshots'
        shots.mkdir(exist_ok=True)
        local = shots / "test.png"
        png = catalogue_port.SOURCE / next(iter(catalogue_port.INCLUDED_SKINS))
        shutil.copyfile(png, local)
        captures.begin(self.c, "classic", "custom")
        captures.collect(self.c)
        self.assertEqual(captures.preview(self.c, 'custom'), (None, ''))
        captures.begin(self.c, "classic", "ultra_realistic")
        shutil.copyfile(png, local)
        local.touch()
        captures.collect(self.c)
        target, kind = captures.preview(self.c, 'ultra_realistic')
        self.assertEqual(kind, "local")
        self.assertEqual(target.read_bytes(), local.read_bytes())
        self.f.download.assert_not_called()
        self.assertEqual(captures.preview(self.c, 'realistic'), (None, ''))
        with patch.dict(captures._EXAMPLES, {"reference":(6,3,hashlib.sha256(b"jpg").hexdigest())}):
            self.f.mock_data['darknior-6.jpg'] = b'bad'
            with self.assertRaises(ValueError):
                captures.fetch(self.c, 'realistic')
            self.f.mock_data['darknior-6.jpg'] = b'jpg'
            self.assertEqual(captures.fetch(self.c, 'realistic')[1], "reference")
            self.assertEqual(captures.preview(self.c, 'realistic')[1], "reference")
            self.assertEqual(captures.preview(self.c, 'ultra_realistic')[1], "local")
