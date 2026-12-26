"""VoxLink Fabric, sans connexion réseau ni lancement de Java."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import voxlink_config


DISABLED = ("autoUPnP", "relayEnabled", "logUploadEnabled", "updateCheckEnabled",
            "hostModSyncPublish", "joinRequiredModsCheck")


class VoxLinkConfig(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.game = Path(root.name) / "jeu"
        self.game.mkdir()
        self.folder = self.game / "config"
        self.path = self.folder / "voxlink.json"

    def test_initial_settings_are_private_and_scoped_to_the_profile(self):
        self.assertEqual(voxlink_config.prepare(self.game), self.path)
        self.assertEqual(json.loads(self.path.read_text()),
                         {"configVersion": 1, **dict.fromkeys(DISABLED, False)})
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(list(self.folder.iterdir()), [self.path])
        self.assertFalse((self.game / "settings.json").exists())

    def test_preserves_other_choices_and_skips_rewriting(self):
        self.folder.mkdir()
        personal = {"serverUrl": "https://example.org", "offlineMode": False, "parallelP2P": False,
                    "useWebSocket": True, "autoCollapseCreateUi": True, "heartbeatInterval": 12,
                    "maxReconnectAttempts": 8, "unknown": {"note": "Déjà réglé"}}
        before = {**personal, **dict.fromkeys(DISABLED, True)}
        self.path.write_text(json.dumps(before))
        voxlink_config.prepare(self.game)
        after = json.loads(self.path.read_text())
        self.assertEqual(after, {**personal, "configVersion": 1, **dict.fromkeys(DISABLED, False)})
        self.path.write_text(json.dumps(after, separators=(",", ":")))
        original = self.path.read_bytes()
        with patch.object(Path, "replace", side_effect=AssertionError):
            voxlink_config.prepare(self.game)
        self.assertEqual(self.path.read_bytes(), original)

    def test_invalid_configuration_stops_without_overwriting(self):
        self.folder.mkdir()
        for raw in (b"", b"\xff", b"{", b"[]", b"null", b'{"logUploadEnabled":"false"}',
                    b'{"relayEnabled":true,"relayEnabled":false}', b'{"autoUPnP":0}',
                    b'{"configVersion":2}', b'{"serverUrl":[]}', b'{"connectionTimeout":null}',
                    b'{"heartbeatInterval":false}', b'{"unknown":NaN}'):
            with self.subTest(raw=raw):
                self.path.write_bytes(raw)
                with self.assertRaisesRegex(ValueError, "voxlink.json"):
                    voxlink_config.prepare(self.game)
                self.assertEqual(self.path.read_bytes(), raw)
                self.assertEqual(list(self.folder.iterdir()), [self.path])

    def test_replace_failure_preserves_current_file_and_cleans_up(self):
        self.folder.mkdir()
        previous = b'{"autoUPnP":true}'
        self.path.write_bytes(previous)
        with patch.object(Path, "replace", side_effect=OSError("disque plein")), self.assertRaises(OSError):
            voxlink_config.prepare(self.game)
        self.assertEqual(self.path.read_bytes(), previous)
        self.assertEqual(list(self.folder.iterdir()), [self.path])

    def test_refuses_links_including_the_mods_own_save_files(self):
        outside = self.game.parent / "autre"
        outside.mkdir()
        self.folder.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError):
            voxlink_config.prepare(self.game)
        self.assertFalse(list(outside.iterdir()))
        self.folder.unlink()
        self.folder.mkdir()
        for name in ("voxlink.json", "voxlink.json.tmp", "voxlink.json.bak"):
            with self.subTest(name=name):
                link = self.folder / name
                link.symlink_to(outside / name)
                with self.assertRaises(ValueError):
                    voxlink_config.prepare(self.game)
                self.assertTrue(link.is_symlink())
                link.unlink()
        self.assertFalse(list(outside.iterdir()))
        shared = outside / "autre.json"
        shared.write_bytes(b"{}")
        (self.folder / "voxlink.json.tmp").hardlink_to(shared)
        with self.assertRaises(ValueError):
            voxlink_config.prepare(self.game)
        self.assertEqual(shared.read_bytes(), b"{}")
        self.assertFalse(self.path.exists())
