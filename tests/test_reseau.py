"""Lancement des profils LAN sans réseau externe ni fichiers d'un joueur."""
import json
import socket
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import accueil
import catalogue_port
import catalogue
import langues
import reseau
import test_catalogue
import test_online
import voice_channel


class Network(unittest.TestCase):
    def setUp(self):
        f = self.fixture = test_online.Online()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.manager, self.base, self.profile = f.manager, f.base, f.f
        self.original = self.profile.lan.read_bytes()
        self.path = self.manager.folder / "reseau.json"
        self.values = dict(enabled=True, port=25565, nickname="Canape_2")

    def test_nav_and_update_keep_settings(self):
        for language in langues.LANGUAGES:
            nav = accueil.Navigation(language)
            nav.command("home:3")
            self.assertEqual(nav.command("home:4"), "network")
            if language != "fr":
                self.assertNotEqual(langues.Text(language)("Réseau"), "Réseau")
        self.assertEqual(reseau.settings(self.manager), dict(enabled=True, port=0, nickname=None))
        reseau.save(self.manager, self.values)
        with patch("builtins.print"):
            catalogue_port.install(self.base)
            catalogue_port.install(self.base)
        folder = self.base.ROOT / "bibliotheque"
        for name in ("reseau.py", "reseau_ui.py", "couchcraft-lan-fixed.jar"):
            self.assertTrue((folder / name).is_file())
        self.assertEqual(reseau.settings(catalogue.Catalogue(self.base)), self.values)
        self.assertEqual(catalogue.checksum(folder / reseau.FIXED.name), reseau.FIXED_SHA)
        with ZipFile(folder / reseau.FIXED.name) as jar:
            self.assertEqual(json.loads(jar.read("fabric.mod.json"))["id"], "couchcraft_lan_auto")
            self.assertEqual([p for p in jar.namelist() if p.endswith(".class")],
                             ["fr/couchcraft/lan/FixedLan.class"])

    def test_fixed_disabled_and_auto_across_profiles_leave_original_intact(self):
        self.manager.install("phare", test_catalogue.silent)
        for enabled, port in ((True, 25565), (False, 25565), (True, 0)):
            reseau.save(self.manager, dict(self.values, enabled=enabled, port=port))
            for key in ("classic", "phare"):
                env = self.profile.launch_env(key)
                self.assertEqual(env.get("COUCHCRAFT_LAN_PORT"), str(port) if enabled and port else None)
                if key == "classic" and enabled and port == 0:
                    self.assertNotIn("fabric.modsFolder", env["_JAVA_OPTIONS"])
                    self.assertFalse((self.manager.render_root / ".session").exists())
                    continue
                game = self.manager.render_root if key == "classic" else self.manager.profile(key)
                mods = game / ".session/mods"
                self.assertIn(str(mods), env["_JAVA_OPTIONS"])
                lan = mods / self.base.LAN_MOD
                self.assertTrue((mods / self.base.MOD).exists())
                self.assertEqual(lan.exists(), enabled)
                if enabled:
                    self.assertEqual(lan.read_bytes(), reseau.FIXED.read_bytes() if port else self.original)
            self.assertEqual(self.profile.lan.read_bytes(), self.original)
            self.assertEqual(self.profile.original.read_bytes(), b"do not touch")

    def test_manual_disable_then_explicit_enable_uses_only_temporary_copy(self):
        disabled = self.profile.lan.with_suffix(".jar.disabled")
        self.profile.lan.rename(disabled)
        self.assertFalse(reseau.settings(self.manager)["enabled"])
        reseau.save(self.manager, dict(self.values, port=0))
        env = self.profile.launch_env("classic")
        self.assertIn("fabric.modsFolder", env["_JAVA_OPTIONS"])
        self.assertEqual((self.manager.render_root / ".session/mods" / self.base.LAN_MOD).read_bytes(), self.original)
        self.assertFalse(self.profile.lan.exists())
        self.assertEqual(disabled.read_bytes(), self.original)

    def test_private_host_blocked_but_both_guest_paths_remain_available(self):
        f = self.fixture
        f.s.prepare_files(f.s.data)
        reseau.save(self.manager, dict(self.values, enabled=False))
        with self.assertRaisesRegex(ValueError, "Réseau"):
            f.rooms.prepare(f.env, test_online.HOST)
        game = f.rooms.prepare(f.env, dict(role="lan", nickname=self.values["nickname"]))
        with patch.object(f.base, "start_input_helper"):
            game.play()
        self.assertNotIn("--quickPlayMultiplayer", game.command)
        self.assertNotIn("COUCHCRAFT_ONLINE_DIR", game.env)
        self.assertEqual(game.command[game.command.index("--username") + 1], "Canape_2")
        self.assertEqual(f.client.mock_calls, [])
        self.assertFalse(f.rooms.history.exists())
        joined = f.rooms.prepare(f.env, dict(test_online.JOIN, nickname="MonInvite"))
        joined.close()
        self.assertEqual(reseau.settings(self.manager), dict(self.values, nickname="MonInvite", enabled=False))
        self.assertEqual(self.manager.wardrobe.nickname("classic"), "Joueur1")

    def test_changed_name_preserves_lan_and_vocal_settings(self):
        f = self.fixture
        f.s.prepare_files(f.s.data)
        reseau.save(self.manager, self.values)
        reseau.save_guest_name(self.manager, "Autre")
        env = dict(f.env, COUCHCRAFT_VOICE_MODS="svc.jar:voice.jar")
        reseau.configure(self.manager, env)
        with patch("voice_channel.open_guest"):
            game = f.rooms.prepare(env, test_online.HOST)
        game._bridge(f.f.root)
        self.assertEqual(game.env["COUCHCRAFT_VOICE_PORT"], str(voice_channel.PORT))
        self.assertEqual(game.env["COUCHCRAFT_LAN_PORT"], "25565")
        self.assertEqual(game.command[game.command.index("--username") + 1], "Joueur1")
        self.assertEqual(reseau.settings(self.manager), dict(self.values, nickname="Autre"))

    def test_bad_values_and_damaged_config_never_open_a_world(self):
        reseau.save(self.manager, self.values)
        for change in (dict(enabled=1), dict(port=None), dict(port=True), dict(port=-1), dict(port=1023),
                       dict(port=65536), dict(port="25565"), dict(nickname=" ../"), dict(password="secret")):
            with self.assertRaises(ValueError):
                reseau.save(self.manager, dict(self.values, **change))
        self.assertEqual(reseau.settings(self.manager), self.values)
        self.path.write_text("invalid")
        self.assertFalse(reseau.settings(self.manager)["enabled"])
        self.profile.launch_env("classic")
        self.assertFalse((self.manager.render_root / ".session/mods" / self.base.LAN_MOD).exists())
        reseau.save(self.manager, dict(self.values, port=1024))
        reseau.save(self.manager, dict(self.values, port=65535))
        self.assertEqual(reseau.settings(self.manager)["port"], 65535)
        with patch.object(reseau, "FIXED_SHA", "bad"), self.assertRaises(ValueError):
            self.profile.launch_env("classic")

    def test_display_addresses_only_no_remote_probe(self):
        with patch("socket.if_nameindex", side_effect=OSError), patch("socket.socket.connect") as dial, \
                patch("subprocess.check_output", return_value="127.0.0.1 192.168.1.20 ::1 0.0.0.0 192.168.1.20 10.1.2.3"):
            self.assertEqual(reseau.local_addresses(), ["192.168.1.20", "10.1.2.3"])
            dial.assert_not_called()
        def info(_, op, data):
            if op == 0x8913:
                return bytes(16) + (1).to_bytes(2, "little")
            return bytes(20) + socket.inet_aton("192.168.1.5")
        with patch("socket.if_nameindex", return_value=[(1, "eth0")]), patch("fcntl.ioctl", side_effect=info):
            self.assertEqual(reseau.local_addresses(), ["192.168.1.5"])
