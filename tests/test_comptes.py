"""Comptes et lancement sans authentification externe ni données de joueurs."""
from dataclasses import replace
import json
from pathlib import Path
import stat
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from uuid import uuid4

import catalogue_port
import comptes
import langues
import lancement
import microsoft_auth as auth
import online
import reseau
import test_online


def example():
    return auth.Session("ProfilJava", str(uuid4()), "1234567891234567", "fake.game.only", "fake-refresh", str(uuid4()))


class Accounts(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.runtime = self.root / "run"
        self.path = self.runtime / comptes.CACHE
        self.config = self.root / comptes.CONFIG
        self.user = example()
        self.config.write_text(self.user.client_id + "\n")
        self.cancel = threading.Event()

    def open(self):
        return comptes.Accounts(self.root, self.runtime)

    def login(self, remember=False):
        a = self.open()
        with patch.object(auth, "login", return_value=self.user):
            a.login(None, self.cancel, remember)
        return a

    def test_bundled_client_never_signs_in_implicitly(self):
        self.config.unlink()
        with patch.object(auth, "_request") as network:
            a = self.open()
            self.assertEqual(a.client, "716322cf-f4e7-48ec-809d-b7557c9d3c71")
            self.assertEqual(a.status(), dict(configured=True, microsoft=False, name="", remembered=False))
            self.assertIsNone(a.session(self.cancel))
            network.assert_not_called()
        user = replace(self.user, client_id=a.client)
        with patch.object(auth, "login", return_value=user) as login:
            a.login(None, self.cancel)
            login.assert_called_once_with(a.client, None, self.cancel, progress=None)
        self.assertEqual(a.session(self.cancel), user)
        self.assertFalse(self.config.exists())
        self.assertFalse(self.open().active_name())

    def test_custom_registration_takes_priority_even_when_invalid(self):
        self.assertEqual(self.open().client, self.user.client_id)
        self.config.write_text("invalid")
        with patch.object(auth, "_request") as network:
            a = self.open()
            self.assertFalse(a.status()["configured"])
            self.assertIsNone(a.session(self.cancel))
            with self.assertRaisesRegex(auth.AuthError, "unconfigured"):
                a.login(self.fail, self.cancel)
            network.assert_not_called()
        self.config.unlink()
        self.config.symlink_to(self.root / "missing")
        self.assertFalse(self.open().status()["configured"])

    def test_no_registration_no_network_or_qr(self):
        self.config.unlink()
        for value in (None, " ", "0" * 36, "0" * 8 + "-0000-0000-0000-" + "0" * 12,
                      "http://example.org", "x" * 800, self.user.client_id + "\nsecret"):
            if value is not None:
                self.config.write_text(value)
            with patch.object(comptes, "CLIENT_ID", ""), patch.object(auth, "_request") as network:
                a = self.open()
                self.assertFalse(a.status()["configured"])
                self.assertIsNone(a.session(self.cancel))
                with self.assertRaisesRegex(auth.AuthError, "unconfigured"):
                    a.login(self.fail, self.cancel)
                network.assert_not_called()
        self.config.unlink()
        self.config.symlink_to(self.root / "public")
        (self.root / "public").write_text(self.user.client_id)
        self.assertFalse(self.open().status()["configured"])

    def test_default_only_in_memory_and_safe_status(self):
        a = self.login()
        self.assertEqual(a.status(), dict(configured=True, microsoft=True, name=self.user.name,
                                          remembered=False, verified=True, renewable=True))
        self.assertEqual(a.session(self.cancel), self.user)
        self.assertFalse(self.runtime.exists())
        self.assertFalse(self.open().active_name())
        a.select(False)
        self.assertEqual(a.active_name(), "")
        self.assertIsNone(a.session(self.cancel))
        a.select(True)
        self.assertEqual(a.active_name(), self.user.name)
        a.forget()
        with self.assertRaisesRegex(auth.AuthError, "reauth"):
            a.select(True)

    def test_without_renewal_never_promises_a_saved_account(self):
        self.user = replace(self.user, refresh_token=None)
        a = self.login("device")
        self.assertTrue(a.status()["verified"])
        self.assertFalse(a.status()["renewable"])
        self.assertFalse(a.status()["remembered"])
        self.assertEqual(a.session(self.cancel), self.user)
        for duration in (True, "device"):
            with self.assertRaisesRegex(auth.AuthError, "no_refresh"):
                a.set_remember(duration)
        self.assertFalse(self.path.exists())
        self.assertFalse(self.open().active_name())
        a._created -= 901
        self.assertFalse(a.status()["verified"])
        with patch.object(auth, "refresh") as refresh:
            with self.assertRaisesRegex(auth.AuthError, "reauth"):
                a.session(self.cancel)
            refresh.assert_not_called()

    def test_opt_in_and_rotation_and_forget(self):
        a = self.login(True)
        self.assertEqual(stat.S_IMODE(self.runtime.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)
        self.assertNotIn(self.user.token, self.path.read_text())
        self.assertNotIn(self.user.xuid, self.path.read_text())
        a.select(False)
        a = self.open()
        self.assertTrue(a.status()["remembered"])
        self.assertIsNone(a.session(self.cancel))
        a.select(True)
        a = self.open()
        self.assertEqual(a.active_name(), self.user.name)
        self.assertFalse(a.status()["verified"])
        new = replace(self.user, name="NouveauNom", refresh_token="replacement")
        with patch.object(auth, "refresh", return_value=new) as refresh:
            self.assertEqual(a.session(self.cancel), new)
            self.assertTrue(a.status()["verified"])
            self.assertEqual(a.session(self.cancel), new)
            refresh.assert_called_once_with(self.user.client_id, self.user.refresh_token, self.cancel)
        self.assertEqual(json.loads(self.path.read_text())["refresh"], new.refresh_token)
        self.assertEqual(self.open().active_name(), new.name)
        a.forget()
        self.assertFalse(self.path.exists())
        self.assertFalse(self.open().status()["name"])

    def test_reject_unsafe_storage(self):
        destination = self.root / "wrong"
        destination.mkdir()
        self.runtime.symlink_to(destination)
        with self.assertRaisesRegex(auth.AuthError, "storage"):
            self.login(True)
        self.assertEqual(list(destination.iterdir()), [])
        self.runtime.unlink()
        self.login(True)
        self.path.chmod(0o644)
        self.assertFalse(self.open().active_name())
        self.path.chmod(0o600)
        self.path.rename(destination / "file")
        self.path.symlink_to(destination / "file")
        self.assertFalse(self.open().active_name())
        self.open().forget()
        self.assertTrue((destination / "file").exists())

    def test_other_client_or_changed_uuid(self):
        self.login(True)
        a = self.open()
        with patch.object(auth, "refresh", return_value=replace(self.user, uuid=str(uuid4()))):
            with self.assertRaisesRegex(auth.AuthError, "reauth"):
                a.session(self.cancel)
        self.assertEqual(json.loads(self.path.read_text())["uuid"], self.user.uuid)
        self.config.write_text(str(uuid4()))
        self.assertFalse(self.open().active_name())

    def test_do_not_switch_account_after_cancellation_or_forget(self):
        a = self.open()
        def late_login(*args, **kwargs):
            self.cancel.set()
            return self.user
        with patch.object(auth, "login", side_effect=late_login):
            with self.assertRaisesRegex(auth.AuthError, "cancelled"):
                a.login(None, self.cancel, True)
        self.assertFalse(a.active_name())
        self.assertFalse(self.path.exists())
        self.cancel.clear()
        self.login(True)
        a = self.open()
        def late_refresh(*args):
            a.forget()
            return self.user
        with patch.object(auth, "refresh", side_effect=late_refresh):
            with self.assertRaisesRegex(auth.AuthError, "cancelled"):
                a.session(self.cancel)
        self.assertFalse(a.active_name())
        self.assertFalse(self.path.exists())

    def test_error_messages_are_localized(self):
        for key in comptes.ERRORS:
            for language in langues.LANGUAGES:
                self.assertTrue(comptes.message(langues.Text(language), key))
        stages = ("unconfigured", "client", "registration", "minecraft_denied", "license")
        for language in langues.LANGUAGES:
            t = langues.Text(language)
            self.assertEqual(len({comptes.message(t, code) for code in stages}), len(stages))


class Launch(unittest.TestCase):
    def setUp(self):
        f = test_online.Online()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.f = f
        self.manager = f.manager
        self.user = example()
        (f.base.ROOT / comptes.CONFIG).write_text(self.user.client_id)
        accounts = self.manager._accounts = comptes.Accounts(f.base.ROOT, f.base.ROOT / "run")
        with patch.object(auth, "login", return_value=self.user):
            accounts.login(None, threading.Event())
        self.accounts = accounts

    def test_setup_and_failed_refresh_cannot_fallback(self):
        with self.assertRaisesRegex(ValueError, "profil local"):
            self.f.rooms.prepare(self.f.env, {"role": "play"})
        self.f.s.prepare_files(self.f.s.data)
        self.accounts._created -= 901
        with patch.object(auth, "refresh", side_effect=auth.AuthError("reauth")):
            for args in (test_online.JOIN, test_online.HOST, {"role": "lan"}, {"role": "play"}):
                with self.assertRaisesRegex(ValueError, "Comptes"):
                    self.f.rooms.prepare(self.f.env, args)
        self.assertEqual(self.accounts.active_name(), self.user.name)
        self.f.install.assert_not_called()

    def test_all_modes_use_signed_identity_without_changing_local_files(self):
        f = self.f
        f.s.prepare_files(f.s.data)
        local = lancement.direct_command(f.base, f.s.data)
        reseau.save_guest_name(self.manager, "InviteLocal")
        settings = [f.s.data / "launcher_settings.json", f.s.data / "instances" / f.base.INSTANCE / "instance.json",
                    self.manager.folder / "reseau.json"]
        before = [p.read_bytes() for p in settings]
        for values in (dict(role="play"), dict(role="lan"), test_online.JOIN, test_online.HOST):
            game = f.rooms.prepare(f.env, dict(values, nickname="AutreNom"))
            self.assertEqual(game.request is None, values["role"] in ("lan", "play"))
            command = game.command
            self.assertIn(lancement.SESSION_MAIN, command)
            self.assertNotIn("--accessToken", command)
            for flag, value in (("--username", self.user.name), ("--uuid", self.user.uuid),
                                ("--userType", "msa"), ("--xuid", self.user.xuid), ("--clientId", self.user.client_id)):
                self.assertEqual(command[command.index(flag)+1], value)
            for value in ("AutreNom", "InviteLocal", self.user.refresh_token, self.user.token):
                self.assertNotIn(value, repr((command, game.env, game.request)))
            game.close()
        self.assertEqual(f.install.call_count, 2)
        self.assertEqual(before, [p.read_bytes() for p in settings])
        self.accounts.select(False)
        self.assertEqual(lancement.direct_command(f.base, f.s.data), local)
        self.assertIn("InviteLocal", f.rooms.prepare(f.env, test_online.JOIN).command)

    def test_local_nickname_checks_do_not_apply_to_microsoft(self):
        f = self.f
        f.s.prepare_files(f.s.data)
        settings = f.s.data / "launcher_settings.json"
        settings.write_text(json.dumps(dict(json.loads(settings.read_text()), nickname="AncienNom")))
        with self.assertRaises(ValueError):
            lancement.direct_command(f.base, f.s.data)
        command = lancement.direct_command(f.base, f.s.data, account=self.user)
        self.assertIn(self.user.name, command)
        self.assertNotIn("AncienNom", command)

    def test_game_token_pipe_is_separate_from_voxlink_room(self):
        f = self.f
        f.s.prepare_files(f.s.data)
        f.s.java.write_text(f"""#!{sys.executable}
import sys, os
assert sys.stdin.buffer.read() == b"fake.game.only"
room = os.read(int(os.environ["COUCHCRAFT_ONLINE_FD"]), 4096)
assert room.startswith(b"join") and b"test-42" in room
assert b"fake" not in room and "fake" not in repr(os.environ) + repr(sys.argv)
print("OK")
""")
        game = f.rooms.prepare(f.env, test_online.JOIN)
        with patch.object(f.base, "start_input_helper"):
            game.play()
        self.assertEqual((f.s.data / "game.log").read_text().strip(), "OK")
        self.assertIsNone(game._token)

    def test_plain_play_through_catalogue_uses_session_and_no_voxlink(self):
        f = self.f
        f.s.prepare_files(f.s.data)
        f.s.java.write_text(f"""#!{sys.executable}
import sys, os
assert sys.stdin.buffer.read() == b"fake.game.only"
assert "COUCHCRAFT_ONLINE_FD" not in os.environ
assert "ProfilJava" in sys.argv
print("OK")
""")
        with patch.object(catalogue_port, "load_base", return_value=f.base), \
                patch.object(catalogue_port, "Catalogue", return_value=self.manager), \
                patch.object(catalogue_port.shutil, "which", return_value="batocera-version"), \
                patch.object(catalogue_port, "prepare_launch", return_value=(f.s.app, f.env)), \
                patch.object(f.base, "start_input_helper"), patch.object(catalogue_port, "start") as local, \
                patch.object(sys, "argv", ["catalogue_port.py", "jouer", "classic"]):
            catalogue_port.main()
            local.assert_not_called()
        self.assertEqual((f.s.data / "game.log").read_text().strip(), "OK")
        f.install.assert_not_called()

    def test_install_preserves_config_and_checks_jar(self):
        f = self.f
        with patch("builtins.print"):
            catalogue_port.install(f.base)
        dest = f.base.ROOT / "bibliotheque"
        for name in ("comptes.py", "comptes_ui.py", "microsoft_auth.py", "qr_connexion.py",
                     "entrees-manette-v5.py", "couchcraft-session.jar"):
            self.assertEqual((dest / name).read_bytes(), (catalogue_port.SOURCE / name).read_bytes())
        self.assertEqual(comptes.client_id(f.base.ROOT), self.user.client_id)
        f.s.prepare_files(f.s.data)
        with patch.object(lancement, "SESSION", dest / "couchcraft-session.jar"):
            lancement.SESSION.write_bytes(b"modified")
            with self.assertRaises(ValueError):
                lancement.direct_command(f.base, f.s.data, account=self.user)


if __name__ == "__main__":
    unittest.main()
