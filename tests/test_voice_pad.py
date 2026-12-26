"""Entrées synthétiques lues par le vrai décodeur du port, sans fenêtre ni manette."""
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import Mock, patch

import voice_pad as vp

HELPER = vp._helper(Path(__file__).resolve().parents[1] / "entrees-manette-v5.py")
CODES = SimpleNamespace(EV_KEY=1, EV_ABS=3, EV_SYN=0, SYN_DROPPED=3, ABS_Z=2, ABS_RZ=5,
                        BTN_SELECT=314, BTN_START=315, BTN_MODE=316, BTN_TR=311,
                        BTN_THUMBL=317, BTN_THUMBR=318, BTN_TL2=312, BTN_TR2=313)


class PadTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="couchcraft-voice-")
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.focus = Mock()
        active = patch("voice_pad._game_focused", return_value=True)
        self.active = active.start()
        self.addCleanup(active.stop)
        self.queue = []
        self.ptt = self.folder / "ptt"
        self.toggle = self.folder / "toggle"

    def setup_pad(self, shortcut="l3", activation="PTT", mapping=None, digital=False):
        def read():
            if not self.queue:
                raise BlockingIOError
            return [self.queue.pop(0)]

        device = Mock(read=read)
        device.active_keys.return_value = []
        device.absinfo.return_value = SimpleNamespace(value=0, min=0, max=255)
        keys = [304, 311, 314, 315, 316, 317, 318]
        if digital:
            keys.extend([312, 313])
        device.capabilities.return_value = {1: keys, 3: [2, 5]}
        source = HELPER.Controller(device, mapping or {}, CODES, mouse=True)
        self.pad = vp._configure(HELPER, source, shortcut)
        self.pads = {"event1": self.pad}
        self.control = vp.Shortcut(self.folder, shortcut, activation)

    def send(self, *buttons, now=4.):
        self.queue.extend(SimpleNamespace(type=1, code=abs(key), value=int(key > 0)) for key in buttons)
        self.control.tick(self.pads, self.focus, now)

    def test_ptt_release_heartbeat_and_no_grab(self):
        self.setup_pad()
        self.send(317)
        self.assertFalse(self.ptt.exists())
        self.send(316)
        self.assertTrue(self.ptt.exists())
        with patch("voice_pad.os.utime") as update:
            self.send(now=4.02)
            update.assert_not_called()
            self.send(now=4.1)
            update.assert_called_once()
        self.send(-317)
        self.assertFalse(self.ptt.exists())
        self.pad.device.grab.assert_not_called()

    def test_auto_toggle_rearms_only_after_release(self):
        self.setup_pad("r3", "VOICE")
        self.send(316, 318)
        self.assertEqual(self.toggle.read_bytes(), b"")
        self.toggle.unlink()  # commande lue par Java
        self.send(now=4.35)
        self.assertFalse(self.toggle.exists())
        self.send(-318)
        self.send(318)
        self.assertTrue(self.toggle.exists())
        self.active.return_value = False
        self.send()
        self.assertFalse(self.toggle.exists())

    def test_focus_loss_and_disconnect(self):
        self.setup_pad()
        self.send(316, 317)
        self.active.return_value = False
        self.send()
        self.assertFalse(self.ptt.exists())
        self.active.return_value = True
        self.send()
        self.assertFalse(self.ptt.exists())
        self.send(-316)
        self.send(316)
        self.assertTrue(self.ptt.exists())
        self.pad.device.read = Mock(side_effect=OSError("unplug"))
        self.send()
        self.assertFalse(self.ptt.exists())
        self.assertFalse(self.pads)
        self.pad.device.close.assert_called_once()

    def test_keyboard_quit_and_explicit_mapping(self):
        self.setup_pad(mapping={"hotkey": ("button", 314, 1), "l3": ("button", 318, 1)})
        self.send(316, 317)
        self.assertFalse(self.ptt.exists())
        self.send(-316, -317, 314, 318)
        self.assertTrue(self.ptt.exists())
        self.send(311)  # R1 sert de clavier si Select est la Hotkey
        self.assertFalse(self.ptt.exists())
        self.send(-311)
        self.assertFalse(self.ptt.exists())
        self.send(-318)
        self.send(318, 315)
        self.assertFalse(self.ptt.exists())

    def test_analog_and_digital_trigger(self):
        self.setup_pad("r2")
        self.queue.append(SimpleNamespace(type=3, code=5, value=245))
        self.send(316)
        self.assertTrue(self.ptt.exists())
        self.queue.append(SimpleNamespace(type=3, code=5, value=0))
        self.send()
        self.assertFalse(self.ptt.exists())
        self.setup_pad("l2", digital=True)
        self.send(316, 312)
        self.assertTrue(self.ptt.exists())
        self.send(-312)
        self.assertFalse(self.ptt.exists())

    def test_no_alias_for_hotkey(self):
        self.setup_pad(mapping={"hotkey": ("button", 317, 1)})
        self.send(317)
        self.assertFalse(self.ptt.exists())

    def test_private_directory_cleanup(self):
        identity = vp._private(self.folder)
        self.assertTrue(identity)
        self.folder.chmod(0o755)
        self.assertIsNone(vp._private(self.folder))
        self.folder.chmod(0o700)
        self.ptt.touch()
        (self.folder / "port-ready").touch()
        vp._cleanup(self.folder, (-1, -1))
        self.assertTrue(self.ptt.exists())
        vp._cleanup(self.folder, identity)
        self.assertFalse(self.folder.exists())


class FocusTests(unittest.TestCase):
    def test_only_the_launchers_game_window(self):
        focus = Mock()
        focus.focused.return_value = 456, 123
        focus.has_launcher_ancestor.return_value = False
        with patch("voice_pad.Path.read_bytes") as read:
            self.assertFalse(vp._game_focused(focus))
            read.assert_not_called()
            focus.has_launcher_ancestor.return_value = True
            read.return_value = b"java\0net.fabricmc.loader.impl.launch.knot.KnotClient\0"
            self.assertTrue(vp._game_focused(focus))
            read.return_value = b"CLauncher-start\0"
            self.assertFalse(vp._game_focused(focus))
