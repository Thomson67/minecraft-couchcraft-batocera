"""Reconnexion après arrêt complet, avec services simulés et le vrai pont Java."""
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from uuid import uuid4

import compte_memoire as cache
import comptes
import microsoft_auth as auth
from test_comptes import example


# Le processus de test n'a pas CAP_SYS_ADMIN. Utiliser uniquement des données
# jetables pour tester les mêmes opérations sous user.* dans le dossier du test.
TEST_ATTR = "user.couchcraft.test"


class Memory(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.runtime = self.root / "run"
        self.path = self.root / cache.DEVICE_DIR / cache.DEVICE_FILE
        self.user = example()
        (self.root / comptes.CONFIG).write_text(self.user.client_id)
        self.cancel = threading.Event()
        self.enterContext(patch.object(auth, "_request", side_effect=AssertionError))
        self.assertTrue(cache.KEY_ATTR.startswith("trusted."))
        self.enterContext(patch.object(cache, "KEY_ATTR", TEST_ATTR))
        if not shutil.which("java"):
            self.skipTest("JDK ou JRE 21+ nécessaire pour vérifier le stockage durable")
        java = self.root / "runtime/java/current/bin/java"
        java.parent.mkdir(parents=True)
        java.symlink_to(shutil.which("java"))

    def open(self):
        return comptes.Accounts(self.root, self.runtime)

    def login(self, remember):
        account = self.open()
        with patch.object(auth, "login", return_value=self.user):
            account.login(None, self.cancel, remember)
        return account

    def test_device_across_processes_without_run_or_new_qr(self):
        # Chaque ouverture crée un interpréteur Python, sans la mémoire précédente.
        self.runtime.mkdir(mode=0o700)
        self.open().check_device()
        self.assertFalse(self.path.exists())
        self.login("device")
        self.assertFalse((self.runtime / comptes.CACHE).exists())
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(self.path.parent.stat().st_mode), 0o700)
        data = self.path.read_bytes()
        for value in (self.user.name, self.user.uuid, self.user.token, self.user.refresh_token):
            self.assertNotIn(value.encode(), data)
        self.assertNotIn(os.getxattr(self.path, TEST_ATTR), data)
        shutil.rmtree(self.runtime)
        code = """
import sys, threading
from pathlib import Path
from unittest.mock import patch
import compte_memoire as cache, comptes, microsoft_auth as auth
cache.KEY_ATTR = 'user.couchcraft.test'
root = Path(sys.argv[1])
a = comptes.Accounts(root, root / 'run')
cancel = threading.Event()
with patch.object(auth, '_request', side_effect=AssertionError), patch.object(auth, 'login', side_effect=AssertionError):
    if sys.argv[2] == 'second':
        assert a.status()['remembered'] == 'device' and a.active_name() == 'ProfilJava'
        user = auth.Session('Revenu', a._profile['uuid'], '1234', 'test', 'renewed', a.client)
        with patch.object(auth, 'refresh', return_value=user) as renew:
            assert a.session(cancel) == a.session(cancel) == user
            renew.assert_called_once_with(a.client, 'fake-refresh', cancel)
        a.select(False)
    elif sys.argv[2] == 'third':
        assert not a.active_name() and a.status()['name'] == 'Revenu'
        assert a.session(cancel) is None
        a.select(True)
        with patch.object(auth, 'refresh', side_effect=auth.AuthError('network')) as renew:
            try: a.session(cancel)
            except auth.AuthError as error: assert error.code == 'network'
            else: raise AssertionError
            renew.assert_called_once_with(a.client, 'renewed', cancel)
"""
        for step in ("second", "third"):
            subprocess.run([sys.executable, "-B", "-c", code, self.root, step],
                           cwd=cache.JAR.parent, check=True, timeout=25)
        self.assertNotEqual(data, self.path.read_bytes())
        a = self.open()
        self.assertEqual(a.active_name(), "Revenu")
        saved = json.loads(a._device.read())
        self.assertEqual(saved["refresh"], "renewed")
        self.assertEqual(set(saved), {"client", "name", "uuid", "refresh", "active", "remembered"})
        a.forget()
        self.assertFalse(self.path.exists())
        self.assertFalse(self.open().status()["name"])

    def test_no_promotion_without_consent_change_duration_after_login(self):
        self.login(True)
        a = self.open()
        self.assertIs(a.status()["remembered"], True)
        self.assertFalse(self.path.exists())
        a.select(False)
        a.set_remember("device")
        self.assertFalse((self.runtime / comptes.CACHE).exists())
        b = self.open()
        self.assertFalse(b.active_name())
        self.assertEqual(b.status()["remembered"], "device")
        b.select(True)
        b.set_remember(True)
        self.assertFalse(self.path.exists())
        self.assertEqual(self.open().active_name(), self.user.name)
        b.set_remember(False)
        self.assertEqual(b.active_name(), self.user.name)
        self.assertFalse(self.open().active_name())
        self.assertFalse((self.runtime / comptes.CACHE).exists())

    def test_no_plaintext_fallback_on_unsupported_drive_or_missing_helper(self):
        a = self.login(True)
        for failure in (patch.object(os, "setxattr", side_effect=PermissionError),
                        patch.object(cache, "JAR_SHA", "invalid")):
            with failure:
                with self.assertRaisesRegex(auth.AuthError, "^device_storage$"):
                    a.check_device()
                with self.assertRaisesRegex(auth.AuthError, "^device_storage$"):
                    a.set_remember("device")
            self.assertIs(a.status()["remembered"], True)
            self.assertEqual(list(self.path.parent.iterdir()), [])
            self.assertEqual(self.open().active_name(), self.user.name)

    def test_invalid_or_incomplete_storage_cannot_silently_change_identity(self):
        self.login("device")
        other = self.root / "other"
        shutil.copyfile(self.path, other)
        for change in ("wrong app", "bad config", "missing key", "invalid tag", "permissions", "symlink"):
            with self.subTest(change=change):
                key = os.getxattr(self.path, TEST_ATTR)
                original = self.path.read_bytes()
                if change == "wrong app":
                    (self.root / comptes.CONFIG).write_text(str(uuid4()))
                elif change == "bad config":
                    (self.root / comptes.CONFIG).write_text("wrong")
                elif change == "missing key":
                    os.removexattr(self.path, TEST_ATTR)
                elif change == "invalid tag":
                    self.path.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
                elif change == "permissions":
                    self.path.chmod(0o644)
                else:
                    self.path.unlink()
                    self.path.symlink_to(other)
                a = self.open()
                self.assertTrue(a.status()["storage_error"])
                self.assertTrue(a.requires_selection())
                with self.assertRaisesRegex(auth.AuthError, "^device_storage$"):
                    a.session(self.cancel)
                a.select(False)
                self.assertFalse(a.requires_selection())
                self.assertIsNone(a.session(self.cancel))
                a.forget()
                self.assertEqual(other.read_bytes(), original)
                (self.root / comptes.CONFIG).write_text(self.user.client_id)
                self.path.write_bytes(original)
                self.path.chmod(0o600)
                os.setxattr(self.path, TEST_ATTR, key)

    def test_incompatible_empty_folder_does_not_block_temporary_login(self):
        self.path.parent.mkdir(mode=0o755)
        self.path.parent.chmod(0o755)
        a = self.open()
        with self.assertRaisesRegex(auth.AuthError, "^device_storage$"):
            a.check_device()
        self.assertFalse(a.requires_selection())
        self.assertEqual(self.login(False).active_name(), self.user.name)
        self.assertFalse(self.open().active_name())
        self.login(True)
        self.assertEqual(self.open().active_name(), self.user.name)
        self.open().forget()
        self.assertFalse(self.open().active_name())

    def test_cancelled_device_refresh_cannot_resurrect_forgotten_profile(self):
        self.login("device")
        a = self.open()
        def late(*args):
            a.forget()
            return replace(self.user, refresh_token="replacement")
        with patch.object(auth, "refresh", side_effect=late):
            with self.assertRaisesRegex(auth.AuthError, "cancelled"):
                a.session(self.cancel)
        self.assertFalse(self.path.exists())
        self.assertFalse(self.open().active_name())


if __name__ == "__main__":
    unittest.main()
