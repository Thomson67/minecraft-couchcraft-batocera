"""Compteur FPS et synchronisation de Java 26.3 avant le démarrage du jeu."""
import json
import unittest
from unittest.mock import patch

import catalogue_ui
import graphismes
import test_catalogue as fixtures


class Affichage(unittest.TestCase):
    def setUp(self):
        self.f = fixtures.Profiles("runTest")
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.addCleanup(self.f.tearDown)
        self.c = self.f.c
        self.options = self.f.classic / "options.txt"
        self.debug = self.f.classic / "debug-profile.json"
        self.journal = self.c.render_root / "classic.origine.json"

    def choose(self, **values):
        self.c.set_graphics("classic", dict(self.c.graphics(), **values), fixtures.silent)

    def test_existing_graphics_files_do_not_require_reset(self):
        for file in ("classic.json", "global.json"):
            path = self.c.render_root / file
            old = dict(self.c.graphics(), distance="24", engine="omega", shader="unbound")
            del old["fps"], old["vsync"]
            path.write_text(json.dumps(old))
            self.assertEqual(self.c.graphics(), dict(old, fps="default", vsync="default"))
            self.assertEqual(json.loads(path.read_text()), old)
        for key in ("fps", "vsync"):
            with self.assertRaises(ValueError):
                self.choose(**{key: "yes"})
        with self.assertRaises(ValueError):
            graphismes.for_mode("classic", {"distance": "24"})

    def test_no_override_until_enabled_and_idempotent(self):
        self.f.launch_env("classic")
        self.assertNotIn("enableVsync:", self.options.read_text())
        self.assertFalse(self.debug.exists())
        self.choose(fps="on", vsync="off")
        self.f.launch_env("classic")
        data = json.loads(self.debug.read_text())
        self.assertEqual(data["DataVersion"], 5023)
        self.assertNotIn("profile", data)
        self.assertEqual(data["custom"].pop("minecraft:fps"), "alwaysOn")
        self.assertEqual(len(data["custom"]), 8)
        self.assertEqual(set(data["custom"].values()), {"inOverlay"})
        self.assertIn("enableVsync:false", self.options.read_text().splitlines())
        with patch.object(self.f.base, "write_atomic") as write:
            self.f.launch_env("classic")
            write.assert_not_called()
        self.choose(vsync="on", fps="overlay")
        self.f.launch_env("classic")
        self.assertEqual(json.loads(self.debug.read_text())["custom"]["minecraft:fps"], "inOverlay")
        self.assertIn("enableVsync:true", self.options.read_text().splitlines())
        self.choose(fps="default", vsync="default")
        self.f.launch_env("classic")
        self.assertFalse(self.debug.exists())
        self.assertFalse(self.journal.exists())
        self.assertNotIn("enableVsync:", self.options.read_text())
        self.f.download.assert_not_called()

    def test_presets_restored_exactly_and_unrelated_options_preserved(self):
        for preset, choice, status in (("default", "on", "alwaysOn"), ("performance", "overlay", "inOverlay")):
            original = json.dumps({"profile": preset, "DataVersion": 5023}, indent=2).encode() + b"\r\n"
            self.debug.write_bytes(original)
            self.choose(fps=choice)
            self.f.launch_env("classic")
            data = json.loads(self.debug.read_bytes())
            self.assertEqual(data["custom"]["minecraft:fps"], status)
            self.assertEqual("minecraft:gpu_utilization" in data["custom"], preset == "performance")
            self.assertNotIn("profile", data)
            self.choose(fps="default")
            self.f.launch_env("classic")
            self.assertEqual(self.debug.read_bytes(), original)

    def test_restore_custom_profile_preserves_manual_changes(self):
        for original in ({}, {"minecraft:fps": "never"}, {"minecraft:fps": "inOverlay"}):
            self.debug.write_text(json.dumps({"DataVersion": 5023, "custom": original, "other": 12}))
            self.choose(fps="on")
            self.f.launch_env("classic")
            data = json.loads(self.debug.read_text())
            self.assertEqual(data["custom"]["minecraft:fps"], "alwaysOn")
            data["custom"]["minecraft:player_position"] = "alwaysOn"
            self.debug.write_text(json.dumps(data))
            self.choose(fps="default")
            self.f.launch_env("classic")
            data = json.loads(self.debug.read_text())
            self.assertEqual(data["other"], 12)
            self.assertEqual(data["custom"], {**original, "minecraft:player_position": "alwaysOn"})

    def test_independent_profiles_with_and_without_shaders(self):
        self.f.render_fixture()
        self.c.install("phare", fixtures.silent)
        survival = self.c.compose(["ferme", "terralith"], fixtures.silent)
        games = {"classic": self.f.classic, "phare": self.c.profile("phare"), survival: self.c.profile(survival)}
        for key, game in games.items():
            (game / "options.txt").write_text("version:5023\nenableVsync:false\nmaxFps:90\n")
            (game / "debug-profile.json").write_text(json.dumps({"custom": {"example:" + key: "never"}}))
        for engine, shader, backend in (("classic", "off", "opengl"), ("omega", "reimagined", "vulkan")):
            self.choose(fps="on", vsync="on", engine=engine, shader=shader, backend=backend)
            for key, game in games.items():
                self.f.launch_env(key)
                options = (game / "options.txt").read_text()
                self.assertEqual(options.count("enableVsync:"), 1)
                self.assertIn("enableVsync:true", options)
                self.assertIn("maxFps:90", options)
                self.assertIn(f'preferredGraphicsBackend:"{backend}"', options)
                self.assertEqual(json.loads((game / "debug-profile.json").read_text())["custom"],
                                 {"example:" + key: "never", "minecraft:fps": "alwaysOn"})
        self.choose(fps="default", vsync="default")
        self.f.launch_env("classic")
        self.assertIn("enableVsync:true", (games["phare"] / "options.txt").read_text())
        for key, game in games.items():
            self.f.launch_env(key)
            self.assertIn("enableVsync:false", (game / "options.txt").read_text())
            self.assertEqual(json.loads((game / "debug-profile.json").read_text())["custom"],
                             {"example:" + key: "never"})

    def test_cancel_reset_and_uninstall(self):
        self.c.set_direct_launch(True)
        self.options.write_text("version:5023\nenableVsync:true\n")
        editor = catalogue_ui.GraphicsEdit(self.c)
        editor.command("up")
        editor.command("left")
        editor.command("up")
        editor.command("right")
        self.assertEqual(editor.field, "fps")
        self.assertEqual(editor.command("back"), "return")
        self.assertEqual(self.c.graphics(), graphismes.defaults("classic"))
        editor.apply(self.c, fixtures.silent)
        self.f.launch_env("classic")
        self.assertTrue(self.debug.is_file())
        self.assertIn("enableVsync:false", self.options.read_text())
        editor = catalogue_ui.GraphicsEdit(self.c)
        editor.command("update")
        self.assertEqual(editor.values, graphismes.defaults("classic"))
        self.assertTrue(editor.direct)
        with patch("builtins.print"):
            fixtures.port.install(self.f.base, remove=True)
        self.assertFalse(self.debug.exists())
        self.assertIn("enableVsync:true", self.options.read_text())
        self.assertFalse(self.journal.exists())

    def test_bad_profile_is_not_overwritten(self):
        self.options.write_text("version:5023\nkey_key.jump:key.keyboard.space\n")
        self.choose(fps="on", vsync="off")
        for raw in (b"{", b'{"profile":"unknown"}', b'{"custom":[]}', b'{"custom":{},"profile":"default"}'):
            self.debug.write_bytes(raw)
            before = self.options.read_bytes()
            with self.assertRaisesRegex(ValueError, "debug-profile.json"):
                self.f.launch_env("classic")
            self.assertEqual(self.options.read_bytes(), before)
            self.assertEqual(self.debug.read_bytes(), raw)
            self.assertFalse(self.journal.exists())
        self.debug.unlink()
        self.debug.symlink_to(self.f.original)
        with self.assertRaisesRegex(ValueError, "debug-profile.json"):
            self.f.launch_env("classic")
        self.choose(fps="default")
        self.f.launch_env("classic")
        self.assertTrue(self.debug.is_symlink())

    def test_recover_after_missing_or_damaged_debug_file(self):
        old = b'{"custom":{"minecraft:memory":"never"},"DataVersion":5023}'
        self.debug.write_bytes(old)
        self.choose(fps="on")
        self.f.launch_env("classic")
        self.debug.unlink()
        self.choose(fps="default")
        self.f.launch_env("classic")
        self.assertEqual(self.debug.read_bytes(), old)
        self.choose(fps="on")
        self.f.launch_env("classic")
        self.debug.write_bytes(b"incomplete")
        self.choose(fps="default")
        self.f.launch_env("classic")
        self.assertEqual(self.debug.read_bytes(), b"incomplete")

    def test_rollback_on_write_error(self):
        self.options.write_text("version:5023\nmaxFps:80\n")
        before = self.options.read_bytes()
        self.choose(fps="on", vsync="on")
        atomic = self.f.base.write_atomic

        def fail(target, content):
            if target == self.debug:
                raise OSError("Disque plein")
            atomic(target, content)

        with patch.object(self.f.base, "write_atomic", side_effect=fail), self.assertRaises(OSError):
            self.f.launch_env("classic")
        self.assertFalse(self.journal.exists())
        self.assertFalse(self.debug.exists())
        self.assertEqual(self.options.read_bytes(), before)
