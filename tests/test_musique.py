"""Bibliothèque factice et lecteur simulé, sans réseau ni contenu audio."""
import json
import subprocess
import unittest
from unittest.mock import patch

import musique
import test_catalogue as fixtures


class Music(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.Profiles()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.addCleanup(fixture.tearDown)
        self.manager = fixture.c
        base = fixture.base
        self.shared = base.data_dir(base.ROOT) / "shared"
        self.version = self.shared / "versions/26.3/26.3.json"
        self.index = self.shared / "assets/indexes/28.json"
        self.personal = self.manager.folder / "musique"
        for path in (self.index.parent, self.version.parent, self.personal):
            path.mkdir(parents=True, exist_ok=True)
        self.version.write_text('{"id":"26.3","assetIndex":{"id":"28"}}')
        player = patch("musique.shutil.which", return_value="/usr/bin/mpv")
        self.reader = player.start()
        self.addCleanup(player.stop)
        process = patch("musique.subprocess.Popen")
        self.popen = process.start()
        self.popen.return_value.poll.return_value = None
        self.addCleanup(process.stop)
        self.player = musique.Player(self.manager)
        self.addCleanup(self.player.stop)

    def install(self):
        digest = "bc" * 20
        path = self.shared / "assets/objects/bc" / digest
        path.parent.mkdir(parents=True)
        path.write_bytes(b"mock")
        entry = {"hash": digest, "size": 4}
        other = "ab" * 20
        ignored = self.shared / "assets/objects/ab" / other
        ignored.parent.mkdir()
        ignored.write_bytes(b"mock")
        ignored_entry = {"hash": other, "size": 4}
        self.index.write_text(json.dumps({"objects": {
            "minecraft/sounds/music/menu/mock.ogg": entry,
            "minecraft/sounds/music/menu/duplicate.ogg": entry,
            "minecraft/sounds/music/game/elsewhere.ogg": ignored_entry,
            "minecraft/sounds/music/menu/not-a-song.txt": ignored_entry,
            "minecraft/sounds/music/menu/corrupt.ogg": {"hash": other, "size": 100},
            "minecraft/sounds/music/menu/missing.ogg": {"hash": "c" * 40, "size": 4},
            "minecraft/sounds/music/menu/invalid.ogg": {"hash": "../../unexpected", "size": 4},
        }}))
        return path

    def test_only_local_menu_once_and_stop_on_pipe_close(self):
        track = self.install()
        self.player.start()
        self.player.start()
        self.assertTrue(self.player.available)
        self.assertEqual(self.popen.call_count, 1)
        args = self.popen.call_args.args[0]
        self.assertEqual(args[args.index("--") + 1:], [str(track)])
        self.assertIn("--demuxer-lavf-format=ogg", args)
        self.assertIn("--input-ipc-client=fd://0", args)
        self.assertEqual(self.popen.call_args.kwargs["stdin"], subprocess.PIPE)
        self.player.stop()
        self.player.stop()
        self.assertFalse(self.player.available)
        self.popen.return_value.stdin.close.assert_called_once()
        self.popen.return_value.wait.assert_called_once()

    def test_personal_ogg_wins_without_following_links(self):
        installed = self.install()
        selected = self.personal / "-mon menu.OGG"
        selected.write_bytes(b"mock")
        (self.personal / "lien.ogg").symlink_to(installed)
        (self.personal / "empty.ogg").touch()
        (self.personal / "liste.m3u").write_bytes(b"mock")
        self.player.start()
        args = self.popen.call_args.args[0]
        self.assertEqual(args[args.index("--") + 1:], [str(selected)])

    def test_silent_without_game_or_reader_and_with_invalid_metadata(self):
        self.player.start()
        self.index.write_text("invalid")
        self.player.start()
        self.version.write_text('{"id":"26.3","assetIndex":{"id":"../other"}}')
        self.player.start()
        (self.personal / "user.ogg").write_bytes(b"mock")
        self.reader.return_value = None
        self.player.start()
        self.popen.assert_not_called()
        self.reader.return_value = "/usr/bin/mpv"
        self.popen.side_effect = OSError("missing")
        self.player.start()
        self.assertFalse(self.player.available)

    def test_toggle_persists_and_kills_a_stalled_reader(self):
        self.install()
        self.player.set_enabled(False)
        other = musique.Player(self.manager)
        self.assertFalse(other.enabled)
        other.start()
        self.popen.assert_not_called()
        other.set_enabled(True)
        self.assertTrue(musique.Player(self.manager).enabled)
        self.popen.return_value.wait.side_effect = [subprocess.TimeoutExpired("mpv", 1), 0]
        other.set_enabled(False)
        self.popen.return_value.kill.assert_called_once()
        self.assertFalse(other.available)

    def test_invalid_or_linked_setting(self):
        self.player.setting.write_bytes(b"bad")
        self.assertFalse(musique.Player(self.manager).enabled)
        self.player.setting.unlink()
        self.player.setting.symlink_to(self.version)
        with self.assertRaises(ValueError):
            self.player.set_enabled(True)
        self.assertTrue(self.version.read_text().startswith("{"))
