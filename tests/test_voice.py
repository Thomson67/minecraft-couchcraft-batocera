"""Contrôles du vocal sans connexion externe ni capture audio."""
import hashlib
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import catalogue
import catalogue_port
import test_catalogue as fixtures
import voice


class Voice(unittest.TestCase):
    def setUp(self):
        self.f = f = fixtures.Profiles()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.addCleanup(f.tearDown)
        self.manager = f.c
        self.settings = f.c.folder / "vocal.json"
        self.root = f.base.ROOT / "vocal"
        self.served = fixtures.archive({"fabric.mod.json": {"id": "voicechat"}})
        f.mock_data[voice.SPEC["file"]] = self.served
        test_spec = patch.dict(voice.SPEC, size=len(self.served), sha512=hashlib.sha512(self.served).hexdigest())
        test_spec.start()
        self.addCleanup(test_spec.stop)
        self.values = dict(voice.DEFAULTS, enabled=True)

    def test_install_off_by_default_no_extra_mod_or_capture(self):
        with patch("builtins.print"):
            catalogue_port.install(self.f.base)
        root = self.f.base.ROOT / "bibliotheque"
        for name in ("voice.py", "voice_mic.py", "voice_pad.py", "voice_ui.py"):
            self.assertTrue((root / name).is_file())
        self.assertEqual(catalogue.checksum(root / voice.BRIDGE.name), voice.BRIDGE_SHA)
        with ZipFile(voice.BRIDGE) as jar:
            self.assertTrue(all(p.startswith("fr/couchcraft/voice/") for p in jar.namelist() if p.endswith(".class")))
            self.assertEqual(json.loads(jar.read("fabric.mod.json"))["id"], "couchcraft_voice")
        self.assertFalse(voice.settings(self.manager)["enabled"])
        with patch("voice_mic.devices") as capture, patch("voice.subprocess.Popen") as popen:
            env = self.f.launch_env("classic")
            voice.start_pad(self.f.base, env)
            capture.assert_not_called()
            popen.assert_not_called()
        self.assertNotIn("COUCHCRAFT_VOICE", str(env))
        self.assertFalse(self.root.exists())
        self.f.download.assert_not_called()

    def test_single_verified_download_all_modes_and_return_to_off(self):
        voice.save(self.manager, self.values)
        self.assertEqual(voice.settings(self.manager), self.values)
        env = self.f.launch_env("classic")
        self.assertEqual(env["COUCHCRAFT_VOICE_ACTIVATION"], "PTT")
        self.assertEqual(env["COUCHCRAFT_VOICE_SHORTCUT"], "l3")
        cfg = Path(env["COUCHCRAFT_VOICE_CONFIG"]) / "voicechat-client.properties"
        self.assertIn("microphone_activation_type=PTT", cfg.read_text())
        self.assertIn("voice_activation_threshold=-50.0", cfg.read_text())
        self.assertIn("force_voice_chat=false", (cfg.parent / "voicechat-server.properties").read_text())
        voice.save(self.manager, self.values)
        self.assertEqual(1, self.f.download.call_count)
        self.f.c.install("phare", fixtures.silent)
        for key in ("classic", "phare"):
            env = self.f.launch_env(key)
            self.assertIn("-Dother=2", env["_JAVA_OPTIONS"])
            self.assertIn(voice.SPEC["file"], env["_JAVA_OPTIONS"])
            self.assertIn(voice.BRIDGE.name, env["_JAVA_OPTIONS"])
            self.assertNotIn("COUCHCRAFT_VOICE_VOXLINK", env)
            extra = [self.root / "VoxLink mod.jar", self.root / "fabric-api.jar"]
            voice.add_mods(env, extra)
            voice.add_mods(env, extra)
            self.assertEqual(env["_JAVA_OPTIONS"].count("-Dfabric.addMods="), 1)
            final = env["_JAVA_OPTIONS"].rsplit("-Dfabric.addMods=", 1)[1].strip('"')
            self.assertEqual(final.split(os.pathsep), [str(catalogue_port.RECONNECT),
                                                       str(self.root / voice.SPEC["file"]),
                                                       str(voice.BRIDGE), *map(str, extra)])
        self.assertFalse((self.f.classic / "mods" / voice.SPEC["file"]).exists())
        voice.save(self.manager, voice.DEFAULTS)
        self.assertNotIn(voice.BRIDGE.name, str(self.f.launch_env("phare")))

    def test_optional_mod_arguments_without_voice(self):
        prefix = '-Xms512M -Dother=2 -Dfabric.modsFolder="/game a/mods"'
        one = Path("/extra mods/voxlink.jar")
        for extra in (one, [one, one]):
            env = {"_JAVA_OPTIONS": prefix + " -Dfabric.addMods="}
            voice.add_mods(env, extra)
            self.assertEqual(env, {"_JAVA_OPTIONS": prefix + f' -Dfabric.addMods="{one}"'})
        env = {}
        voice.add_mods(env, [])
        self.assertEqual(env, {})

    def test_local_launch_clears_previous_online_voice_mode(self):
        voice.save(self.manager, self.values)
        env = {"COUCHCRAFT_VOICE_VOXLINK": "1"}
        voice.prepare(self.manager, "classic", env)
        self.assertNotIn("COUCHCRAFT_VOICE_VOXLINK", env)
        self.assertIn("COUCHCRAFT_VOICE_MODS", env)

    def test_microphone_and_advanced_options(self):
        voice.save(self.manager, self.values)
        self.f.launch_env("classic")
        cfg = self.root / "config/voicechat-client.properties"
        with cfg.open("a") as out:
            out.write("speaker=Headset\n")
        values = dict(self.values, activation="VOICE", sensitivity=80, volume=55, microphone="USB micro",
                      communication="group", shortcut="r3")
        voice.save(self.manager, values)
        with patch("voice_mic.devices", return_value=["USB micro"]):
            env = self.f.launch_env("classic")
        self.assertEqual(env["COUCHCRAFT_VOICE_GROUP"], "1")
        self.assertEqual(env["COUCHCRAFT_VOICE_SHORTCUT"], "r3")
        content = cfg.read_text().splitlines()
        for prop in ("microphone=USB\\ micro", "microphone_activation_type=VOICE", "speaker=Headset",
                     "voice_chat_volume=0.55", "voice_activation_threshold=-65.0"):
            self.assertIn(prop, content)
        self.assertNotIn("microphone_activation_type=PTT", content)
        with patch("voice_mic.devices", return_value=[]), self.assertRaisesRegex(ValueError, "Micro introuvable"):
            self.f.launch_env("classic")

    def test_failure_does_not_activate_or_overwrite(self):
        voice.save(self.manager, voice.DEFAULTS)
        self.f.mock_data[voice.SPEC["file"]] = b"!" * len(self.served)
        with self.assertRaisesRegex(ValueError, "Simple Voice Chat"):
            voice.save(self.manager, self.values)
        self.assertEqual(voice.settings(self.manager), voice.DEFAULTS)
        self.assertFalse((self.root / voice.SPEC["file"]).exists())
        for wrong in ({"enabled": 1}, {"volume": -1}, {"activation": "voice"}, {"microphone": "USB\nmuted=false"}):
            with self.assertRaises(ValueError):
                voice.save(self.manager, dict(self.values, **wrong))
        self.settings.write_text('{"enabled":true}')
        self.assertFalse(voice.settings(self.manager)["enabled"])
        self.settings.unlink()
        self.settings.symlink_to(self.f.original)
        with self.assertRaises(ValueError):
            voice.save(self.manager, voice.DEFAULTS)
        self.assertFalse(voice.settings(self.manager)["enabled"])

    def test_never_replace_personal_mod(self):
        voice.save(self.manager, self.values)
        extra = self.f.classic / "mods/personal.jar"
        extra.write_bytes(self.served)
        with self.assertRaisesRegex(ValueError, "doublon"):
            self.f.launch_env("classic")
        self.assertEqual(extra.read_bytes(), self.served)

    def test_repair_only_verified_cache(self):
        voice.save(self.manager, self.values)
        jar = self.root / voice.SPEC["file"]
        jar.write_bytes(b"corrupted")
        self.f.launch_env("classic")
        self.assertEqual(jar.read_bytes(), self.served)
        self.assertEqual(self.f.download.call_count, 2)
        jar.unlink()
        jar.symlink_to(self.f.original)
        with self.assertRaisesRegex(ValueError, "Simple Voice Chat"):
            self.f.launch_env("classic")
