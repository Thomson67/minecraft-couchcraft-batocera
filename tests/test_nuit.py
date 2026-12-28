"""Luminosité nocturne, du choix enregistré jusqu’aux fichiers lus par Iris."""
import json
import unittest
from unittest.mock import patch

import captures
import graphismes
import realisme
import rendu_options
import test_realisme
from test_catalogue import silent


class LuminositeNocturne(unittest.TestCase):
    def setUp(self):
        session = test_realisme.Graphics("runTest")
        self.addCleanup(session.doCleanups)
        session.setUp()
        self.session = session
        self.manager = session.c
        self.launch = session.f.launch_env
        self.choose = session.choose
        self.path = self.manager.render_root / "global.json"

    def test_existing_installations_keep_their_rendering(self):
        old = dict(self.manager.graphics(), preset="realistic", fps_limit="60", animations="smooth")
        del old["night"]
        self.path.write_text(json.dumps(old))
        self.assertEqual(self.manager.graphics(), dict(old, night="natural"))
        self.assertEqual(json.loads(self.path.read_text()), old)
        for invalid in ("", "off", "3", 3, None, "bright\nGAMMA=2"):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "night"):
                self.choose("realistic", night=invalid)
        self.assertEqual(json.loads(self.path.read_text()), old)
        self.session.f.download.assert_not_called()

    def test_derivative_normal_and_pro_restore_their_own_settings(self):
        pro = self.session.specs["physicsmod-pro"]["file"]
        (self.manager.imports / pro).write_bytes(self.session.f.mock_data[pro])
        self.session.shaders.mkdir()
        self.session.opts.write_text("version:5023\ngamma:0.65\n")
        for preset, name, manual in (("realistic", realisme.NORMAL, "0.0007"),
                                     ("ultra_realistic", realisme.OCEAN, "0.0015")):
            path = self.session.shaders / (name + ".txt")
            path.write_text(f"NIGHT_BRIGHTNESS={manual}\nBASIC_BRIGHTNESS=0.0003\n")
            for level, value in (("natural", manual), ("soft", "0.001"), ("bright", "0.002"),
                                 ("very_bright", "0.004"), ("natural", manual)):
                with self.subTest(preset=preset, level=level):
                    self.choose(preset, night=level, dof="cinematic")
                    self.launch("classic")
                    self.assertIn("shaderPack=" + name, self.session.iris.read_text().splitlines())
                    lines = path.read_text().splitlines()
                    self.assertEqual([x for x in lines if x.startswith("NIGHT_BRIGHTNESS=")],
                                     ["NIGHT_BRIGHTNESS=" + value])
                    self.assertIn("BASIC_BRIGHTNESS=0.0003", lines)
                    self.assertIn("gamma:0.65", self.session.opts.read_text().splitlines())
                    self.assertIn("NORMAL_MAP=true", lines)
            self.assertNotIn("night", json.loads(self.path.read_text()))

    def test_complementary_styles_and_independent_labpbr_restoration(self):
        self.session.shaders.mkdir()
        path = self.session.shaders / (rendu_options.SHADER_FILE + ".txt")
        original = (b"LIGHT_COLOR_MULTS=false\r\nLIGHT_NIGHT_I=1.10\r\n"
                    b"LIGHT_NOON_I=1.20\r\nRP_MODE=2\r\nCUSTOM=1\r\n")
        path.write_bytes(original)
        for style in ("unbound", "reimagined"):
            for level, value, texture in (("soft", "1.30", "vanilla"), ("bright", "1.60", "modernarch"),
                                          ("very_bright", "2.00", "vanilla"), ("natural", "1.10", "modernarch")):
                with self.subTest(style=style, level=level):
                    self.choose("custom", engine="omega", shader=style, night=level, texture=texture)
                    self.launch("classic")
                    lines = path.read_text().splitlines()
                    self.assertEqual([x for x in lines if x.startswith("LIGHT_NIGHT_I=")],
                                     ["LIGHT_NIGHT_I=" + value])
                    active = "false" if level == "natural" else "true"
                    self.assertEqual([x for x in lines if x.startswith("LIGHT_COLOR_MULTS=")],
                                     ["LIGHT_COLOR_MULTS=" + active])
                    self.assertIn("LIGHT_NOON_I=1.20", lines)
                    self.assertIn("RP_MODE=3" if texture == "modernarch" else "RP_MODE=2", lines)
                    self.assertIn("CUSTOM=1", lines)
        self.choose("custom", shader="off", night="bright")
        self.launch("classic")
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(self.manager.graphics()["night"], "bright")

    def test_no_shader_no_override_and_no_new_download(self):
        self.choose("custom", night="very_bright")
        self.launch("classic")
        self.assertFalse(self.session.shaders.exists())
        self.session.f.download.assert_not_called()
        self.manager.install("phare", silent)
        self.choose("realistic")
        self.launch("phare")
        path = self.manager.profile("phare") / "shaderpacks" / (realisme.FOREGROUND[realisme.NORMAL] + ".txt")
        self.assertIn("NIGHT_BRIGHTNESS=0.004", path.read_text().splitlines())
        self.session.f.download.reset_mock()
        self.choose("realistic", night="natural")
        self.launch("phare")
        self.assertNotIn("NIGHT_BRIGHTNESS", path.read_text())
        self.session.f.download.assert_not_called()
        self.choose("custom", engine="omega", shader="unbound", night="soft")
        self.assertEqual(self.manager.graphics("rulezero")["shader"], "off")
        self.assertEqual(rendu_options.complementary_overrides(self.manager.graphics("rulezero")), {})
        self.assertEqual(self.manager.graphics()["night"], "soft")

    @patch("captures.time.time_ns", return_value=1)
    def test_f2_separate_only_when_night_setting_is_active(self, _clock):
        defaults = self.manager.graphics()
        for start, preset, shader in ((0, "custom", "off"), (4, "custom", "reimagined"), (8, "realistic", "off")):
            saved = []
            values = dict(defaults, preset=preset, engine="omega", shader=shader)
            for i, (level, _) in enumerate(graphismes.NIGHT_LEVELS, 1):
                config = dict(values, night=level)
                view = captures.request("preset", config)
                captures.begin(self.manager, "classic", config)
                self.session.screenshot(start + i)
                captures.collect(self.manager)
                saved.append(view)
            active = preset != "custom" or shader != "off"
            self.assertEqual(len({view.slot for view in saved}), 4 if active else 1)
            for i, view in enumerate(saved, 1):
                path, kind = captures.preview(self.manager, view)
                self.assertEqual(kind, "local")
                self.assertEqual(path.read_bytes(), test_realisme.png(start + (i if active else 4)))
