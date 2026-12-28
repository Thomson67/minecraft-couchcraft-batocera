"""Profondeur de champ de Derivative, de la préférence commune à la passe Iris."""
from io import BytesIO
import json
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import captures
import graphismes
import realisme
import test_realisme
from test_catalogue import archive

DOF = "shaders/program/Post/DoF.glsl"


class ProfondeurDeChamp(unittest.TestCase):
    def setUp(self):
        session = test_realisme.Graphics("runTest")
        self.addCleanup(session.doCleanups)
        session.setUp()
        self.s = session
        self.manager = session.c
        self.path = self.manager.render_root / "global.json"
        self.launch = session.f.launch_env

    def test_existing_settings_and_validation(self):
        old = dict(self.manager.graphics(), preset="realistic", firstperson="on", animations="smooth", night="bright")
        del old["dof"]
        self.path.write_text(json.dumps(old))
        self.assertEqual(self.manager.graphics("phare"), dict(old, dof="foreground", texture="vanilla"))
        self.assertEqual(self.manager.graphics(), dict(old, dof="foreground"))
        self.assertEqual(json.loads(self.path.read_text()), old)
        for invalid in ("", "auto", None, 1, "light\nFOCUS_MODE=1"):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "dof"):
                self.s.choose("realistic", dof=invalid)
        self.s.f.download.assert_not_called()
        self.s.choose("realistic")
        self.assertNotIn("dof", json.loads(self.path.read_text()))
        self.s.choose("realistic", dof="light")
        self.assertEqual(self.manager.graphics("phare")["dof"], "light")
        self.assertEqual(json.loads(self.path.read_text())["dof"], "light")

    def test_four_settings_with_and_without_ocean_and_personal_options(self):
        pro = self.s.specs["physicsmod-pro"]["file"]
        (self.manager.imports / pro).write_bytes(self.s.f.mock_data[pro])
        self.s.shaders.mkdir()
        original = ["DOF_IGNORE_HAND=false", "FOCUS_MODE=1", "DOF_INTENSITY=0.01", "DOF_ENABLED=false",
                    "MANUAL_FOCUS=5.5", "NIGHT_BRIGHTNESS=0.0007", "OTHER=1"]
        for preset, base in (("realistic", realisme.NORMAL), ("ultra_realistic", realisme.OCEAN)):
            variant = realisme.FOREGROUND[base]
            manual = self.s.shaders / (base + ".txt")
            manual.write_text("\n".join(original) + "\n")
            self.s.choose(preset, dof="cinematic", night="bright", animations="smooth", firstperson="on")
            self.s.f.download.reset_mock()
            for mode in ("cinematic", "foreground", "foreground", "light", "off", "foreground"):
                with self.subTest(preset=preset, mode=mode):
                    self.s.choose(preset, dof=mode)
                    self.launch("classic")
                    name = variant if mode == "foreground" else base
                    self.assertIn("shaderPack=" + name, self.s.iris.read_text().splitlines())
                    lines = (self.s.shaders / (name + ".txt")).read_text().splitlines()
                    self.assertIn("OTHER=1", lines)
                    self.assertIn("MANUAL_FOCUS=5.5", lines)
                    self.assertIn("NIGHT_BRIGHTNESS=0.002", lines)
                    self.assertTrue((self.s.mods / self.s.specs["firstperson"]["file"]).is_file())
                    self.assertTrue((self.s.mods / graphismes.ANIMATIONS_MOD).is_file())
                    expected = {"DOF_ENABLED": "false" if mode == "off" else "true"}
                    if mode == "off":
                        expected.update(FOCUS_MODE="1", DOF_IGNORE_HAND="false", DOF_INTENSITY="0.01")
                    else:
                        expected.update(FOCUS_MODE="0", DOF_IGNORE_HAND="true",
                                        DOF_INTENSITY="0.001" if mode == "light" else "0.005")
                    for key, value in expected.items():
                        self.assertEqual([x for x in lines if x.startswith(key + "=")], [key + "=" + value])
                    with ZipFile(self.s.shaders / name) as pack:
                        code = pack.read(DOF)
                        self.assertEqual(b"max(2.0, focusDist)" in code, mode == "foreground")
                        self.assertEqual(code.count(b"<= ccSharpDepth"), 5 if mode == "foreground" else 0)
                        water = pack.read("shaders/program/Gbuffers/Water.vert")
                        self.assertEqual(b"physics_oceanVertex" in water, base == realisme.OCEAN)
                    self.assertEqual((self.s.shaders / realisme.NORMAL).read_bytes(), self.s.f.mock_data[realisme.NORMAL])
            self.s.f.download.assert_not_called()
            self.s.choose("custom")
            self.launch("classic")
            self.assertCountEqual(manual.read_text().splitlines(), original)
            self.assertCountEqual((self.s.shaders / (variant + ".txt")).read_text().splitlines(), original)

    def test_unknown_shader_or_symlink_never_replaced(self):
        self.s.choose("realistic", dof="off")
        self.launch("classic")
        before = self.s.iris.read_bytes()
        target = self.s.shaders / realisme.FOREGROUND[realisme.NORMAL]
        target.write_bytes(b"personal")
        self.s.choose("realistic", dof="foreground")
        with self.assertRaisesRegex(ValueError, "Shader personnel"):
            self.launch("classic")
        self.assertEqual(target.read_bytes(), b"personal")
        target.unlink()
        target.symlink_to(self.s.shaders / realisme.NORMAL)
        with self.assertRaisesRegex(ValueError, "Shader personnel"):
            self.launch("classic")
        self.assertTrue(target.is_symlink())
        self.assertEqual(self.s.iris.read_bytes(), before)

    def test_unrecognized_shader_cannot_silently_leave_foreground_blurred(self):
        for entries in ({}, {DOF: b"old"}, {DOF: b"float dist = GetDepthLinear(depth);"}):
            with self.assertRaisesRegex(ValueError, "Derivative 26.5"):
                realisme.shader_zip(BytesIO(archive(entries)), pro=False, foreground=True)

    @patch("captures.time.time_ns", return_value=1)
    def test_f2_keeps_old_cinematic_previews_and_ignores_dof_on_complementary(self, _clock):
        values = dict(self.manager.graphics(), preset="realistic", firstperson="on", night="bright")
        views = []
        for i, (mode, _) in enumerate(graphismes.DOF_LEVELS, 1):
            settings = dict(values, dof=mode)
            view = captures.request("preset", settings)
            if mode == "cinematic":
                self.assertEqual(view.slot, "realistic-body-night-bright")
            views.append(view)
            captures.begin(self.manager, "classic", settings)
            self.s.screenshot(i)
            captures.collect(self.manager)
        for i, view in enumerate(views, 1):
            path, kind = captures.preview(self.manager, view)
            self.assertEqual(kind, "local")
            self.assertEqual(path.read_bytes(), test_realisme.png(i))
        manual = dict(values, preset="custom", engine="omega", shader="unbound")
        self.assertEqual(len({captures.request("preset", dict(manual, dof=k)).slot
                              for k, _ in graphismes.DOF_LEVELS}), 1)
