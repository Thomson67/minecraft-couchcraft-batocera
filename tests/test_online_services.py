"""Parcours Microsoft et VoxLink hors ligne avec le vrai pilote de comptes."""
import sys
import threading
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile

import catalogue
import catalogue_port
import comptes
import comptes_ui
import langues
import microsoft_auth
import online
import online_ui
import test_comptes
import test_microsoft_auth
import test_online
import test_voxlink_fabric
import voice


class OnlineModes(unittest.TestCase):
    def setUp(self):
        f = self.fixture = test_online.Online()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.user = test_comptes.example()
        (f.base.ROOT / comptes.CONFIG).write_text(self.user.client_id)
        self.accounts = f.manager._accounts = comptes.Accounts(f.base.ROOT, f.base.ROOT / "run")
        self.item = f.rooms.item
        self.login_flow = microsoft_auth.login
        self.login = self.enterContext(patch.object(microsoft_auth, "login", return_value=self.user))
        self.enterContext(patch.object(microsoft_auth, "_request", side_effect=AssertionError))
        self.enterContext(patch.object(online.voxlink.Client, "lobby", side_effect=AssertionError))

    def panel(self, kind=online_ui.Panel, language="fr"):
        panel = kind.__new__(kind)
        panel.Gtk, panel.GLib, panel.Pango = Mock(), Mock(), Mock()
        panel.pads, panel.root, panel.widget = Mock(), Mock(), Mock()
        panel.icon, panel.dispatch = Mock(), Mock()
        panel.root.get_children.return_value = []
        panel.t = langues.Text(language)
        panel.locale = list(langues.LANGUAGES).index(language)
        panel.backend, panel.unit = self.accounts, 18
        panel.GLib.idle_add.side_effect = lambda fn, *args: fn(*args)
        return panel

    def sign_in(self):
        self.accounts.login(None, threading.Event())

    def test_two_choices_render_in_each_language_without_network(self):
        for language in langues.LANGUAGES:
            p = self.panel(language=language)
            p.open(self.item, "Local", service=0)
            p.icon.assert_any_call("online", 2.2)
            p.icon.assert_any_call("network", 2.2)
            p.pads.button.assert_any_call("X", p.t("Comptes"), "update", shortcut="F5")
            self.assertEqual(p.command("activate"), "sign_in")
            self.assertEqual(p.command("play"), "sign_in")
            self.assertEqual(p.command("update"), "accounts")
            p.command("right")
            self.assertEqual(p.form.field, "Online VoxLink")
            p.command("activate")
            self.assertEqual(p.form.field, "host")
            p.command("back")
            self.assertEqual(p.form.field, "Online VoxLink")
            self.assertEqual(p.command("back"), "return")
            self.assertIsNone(p.form)
        self.login.assert_not_called()
        self.fixture.install.assert_not_called()

    def test_qr_callback_returns_for_confirmation_then_switches_to_local(self):
        p = self.panel()
        a = self.panel(comptes_ui.Panel)
        def services():
            p.microsoft_name = self.accounts.active_name()
            p.open(self.item, "Guest", service=0)
        services()
        self.assertEqual(p.command("online:0"), "sign_in")
        a.open(sign_in=True, on_selected=services)
        self.assertEqual(a.form.field, "login")
        self.assertFalse(a.form.remember)
        self.login.assert_not_called()
        with patch("comptes_ui.threading.Thread", side_effect=lambda target, daemon: Mock(start=target)):
            a.command("activate")
        self.assertEqual(a.form.page, "success")
        self.assertEqual(a.form.status["name"], self.user.name)
        self.assertTrue(a.form.status["verified"])
        self.assertFalse(p.form.microsoft_name)
        a.command("activate")
        self.assertIsNone(a.form)
        self.assertIsNone(a.on_selected)
        self.assertEqual(p.form.microsoft_name, self.user.name)
        self.assertEqual(p.command("activate"), "launch")
        self.assertEqual(p.values, {"role": "servers"})
        self.assertEqual(p.command("update"), "accounts")
        a.open(on_selected=services)
        a.command("account:local")
        self.assertFalse(self.accounts.active_name())
        self.assertEqual(p.command("activate"), "sign_in")
        a.open(sign_in=True, on_selected=services)
        self.assertEqual(a.form.field, "microsoft")
        self.assertEqual(a.command("back"), "return")
        self.assertFalse(self.accounts.active_name())
        p.command("online:1")
        p.command("online:1")
        self.assertEqual(p.values["nickname"], "Guest")
        self.assertEqual(p.values["role"], "join")
        self.assertEqual(self.login.call_count, 1)

    def test_device_code_to_server_list_with_late_approval_and_license_check(self):
        a = self.panel(comptes_ui.Panel)
        p = self.panel()
        def services():
            p.microsoft_name = self.accounts.active_name()
            p.open(self.item, "Guest", service=0)
        services()
        self.assertEqual(p.command("activate"), "sign_in")
        a.open(sign_in=True, on_selected=services)
        a._qr = Mock(return_value=Mock())
        a.Pango.SCALE = 1024
        self.login.side_effect = self.login_flow
        replies = test_microsoft_auth.success()
        replies[0] = dict(replies[0], expires_in=6)
        replies.insert(5, {"items": [{"name": "game_dungeons"}]})
        def request(cancel, host, path, *args, **kwargs):
            if path.endswith("/token"):
                # L'accord est obtenu par une requête démarrée avant la fin du QR.
                self.assertIsNotNone(a.timer)
                tick = a.GLib.timeout_add.call_args.args[1]
                now = comptes_ui.time.monotonic()
                with patch.object(comptes_ui, "time") as clock:
                    clock.monotonic.return_value = now + 7
                    self.assertFalse(tick())
                self.assertFalse(cancel.is_set())
            return 200, replies.pop(0)
        microsoft_auth._request.side_effect = request
        with patch("comptes_ui.threading.Thread", side_effect=lambda target, daemon: Mock(start=target)), \
                patch.object(threading.Event, "wait", return_value=False), \
                patch.object(a, "_advance", wraps=a._advance) as advance:
            a.command("activate")
        self.assertFalse(replies)
        self.assertEqual([call.args[1] for call in advance.call_args_list], list(comptes_ui.STAGES[1:]))
        self.assertEqual(a.form.page, "success")
        self.assertEqual(a.form.status["name"], test_microsoft_auth.PROFILE["name"])
        self.assertTrue(a.form.status["verified"])
        self.assertIsNone(a.timer)
        a.command("play")
        self.assertEqual(p.form.microsoft_name, test_microsoft_auth.PROFILE["name"])
        self.assertEqual(p.command("activate"), "launch")
        self.assertEqual(p.values, {"role": "servers"})
        self.assertEqual(self.login.call_count, 1)

    def test_back_before_login_and_late_reply(self):
        a = self.panel(comptes_ui.Panel)
        callback = Mock()
        a.open(sign_in=True, on_selected=callback)
        self.assertEqual(a.command("back"), "return")
        self.login.assert_not_called()
        a.open(sign_in=True, on_selected=callback)
        with patch("comptes_ui.threading.Thread"):
            a.command("activate")
        cancel = a.pending
        a.command("back")
        self.assertTrue(cancel.is_set())
        self.assertEqual(a.command("back"), "return")
        a._complete(cancel, None)
        callback.assert_not_called()
        self.assertFalse(self.accounts.active_name())

    def test_server_browser_is_a_separate_session(self):
        f = self.fixture
        f.s.prepare_files(f.s.data)
        self.sign_in()
        f.s.java.write_text(f"""#!{sys.executable}
import sys, os
assert sys.stdin.buffer.read() == b"fake.game.only"
assert "COUCHCRAFT_ONLINE_FD" not in os.environ
assert "COUCHCRAFT_ONLINE_DIR" not in os.environ
assert "COUCHCRAFT_VOICE_VOXLINK" not in os.environ
assert "couchcraft-servers.jar" in os.environ["_JAVA_OPTIONS"]
assert "fake" not in repr(os.environ) + repr(sys.argv)
print("OK")
""")
        env = dict(f.env, COUCHCRAFT_ONLINE_FD="12", COUCHCRAFT_ONLINE_DIR="/tmp/ignored",
                   COUCHCRAFT_VOICE_VOXLINK="1")
        game = f.rooms.prepare(env, {"role": "servers"})
        self.assertIsNone(game.request)
        self.assertIn(self.user.name, game.command)
        self.assertNotIn("--quickPlayMultiplayer", game.command)
        self.assertNotIn("voxlink", repr(game.env).lower())
        self.assertNotIn("couchcraft-online.jar", repr(game.env))
        with patch.object(f.base, "start_input_helper"), patch("sortie.start"):
            game.play()
        self.assertIsNone(game._token)
        self.assertEqual((f.s.data / "game.log").read_text().strip(), "OK")
        self.assertFalse(f.rooms.history.exists())
        self.assertFalse((f.manager.storage / "config/voxlink.json").exists())
        f.install.assert_not_called()
        for request in ({"role": "play"}, {"role": "lan"}, test_online.JOIN, test_online.HOST):
            other = f.rooms.prepare(f.env, request)
            self.assertNotIn("couchcraft-servers.jar", repr(other.env))
            other.close()

    def test_jar_installation_integrity_and_isolated_voice(self):
        f = self.fixture
        self.sign_in()
        f.s.prepare_files(f.s.data)
        with patch("builtins.print"):
            catalogue_port.install(f.base)
        jar = f.base.ROOT / "bibliotheque" / "couchcraft-servers.jar"
        self.assertEqual(catalogue.checksum(jar), online.SERVERS_SHA)
        with ZipFile(jar) as z:
            self.assertFalse(any(name.startswith("net/") for name in z.namelist()))
        active = f.manager.render_root / ".session/mods"
        active.mkdir(parents=True, exist_ok=True)
        env = dict(f.env, COUCHCRAFT_VOICE_MODS="/tmp/voice.jar")
        catalogue_port.isolate_mods(env, f.manager.render_root)
        voice.add_mods(env)
        before = env.copy()
        game = f.rooms.prepare(env, {"role": "servers"})
        options = game.env["_JAVA_OPTIONS"]
        self.assertEqual(options.count("-Dfabric.addMods="), 1)
        self.assertIn(str(active), options)
        self.assertIn("/tmp/voice.jar:", options)
        self.assertIn(str(online.SERVERS), options)
        self.assertEqual(env, before)
        game.close()
        with patch.object(online, "SERVERS", jar):
            jar.write_bytes(b"corrupted")
            with self.assertRaisesRegex(ValueError, "couchcraft-servers.jar"):
                f.rooms.prepare(env, {"role": "servers"})
        for mod in ("voxlink", "couchcraft_online", "couchcraft_servers"):
            (active / "custom.jar").write_bytes(test_voxlink_fabric.mod(mod))
            with self.assertRaisesRegex(ValueError, "VoxLink"):
                f.rooms.prepare(env, {"role": "servers"})
        f.install.assert_not_called()

    def test_servers_require_microsoft_without_local_fallback(self):
        f = self.fixture
        f.s.prepare_files(f.s.data)
        with self.assertRaisesRegex(ValueError, "Comptes"):
            f.rooms.prepare(f.env, {"role": "servers"})
        self.sign_in()
        with self.assertRaises(ValueError):
            f.rooms.prepare(f.env, dict(role="servers", local_profiles=True, local_confirmed=True))
        self.accounts._created -= 901
        with patch.object(microsoft_auth, "refresh", side_effect=microsoft_auth.AuthError("reauth")):
            with self.assertRaisesRegex(ValueError, "Comptes"):
                f.rooms.prepare(f.env, {"role": "servers"})
        self.assertTrue(self.accounts.active_name())
        self.accounts.select(False)
        with self.assertRaisesRegex(ValueError, "Comptes"):
            f.rooms.prepare(f.env, {"role": "servers"})
        f.install.assert_not_called()
