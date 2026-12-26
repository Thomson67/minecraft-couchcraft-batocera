"""Entrées et crêtes simulées. Aucun accès aux périphériques audio du poste."""
import ctypes as c
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, patch

import catalogue_port
import voice_mic as mic


class FakeAL:
    def __init__(self):
        self.data = c.create_string_buffer("Casque USB\0Entrée : γ\0Casque USB\0".encode() + b"bad\nname\0bad\xff\0\0")
        self.log = []
        self.error = 0

    def alcGetString(self, device, what):
        return c.addressof(self.data)

    def alcCaptureOpenDevice(self, device, rate, format_id, capacity):
        self.log.append(("open", device, rate, format_id))
        return 37

    def alcCaptureStart(self, device):
        self.log.append("start")

    def alcGetError(self, device):
        return self.error

    def alcGetIntegerv(self, device, what, count, ptr):
        c.cast(ptr, c.POINTER(c.c_int))[0] = 4

    def alcCaptureSamples(self, device, buf, size):
        buf[:size] = [0., -.5, .15, .12]

    def alcCaptureStop(self, device):
        self.log.append("stop")

    def alcCaptureCloseDevice(self, device):
        self.log.append("close")


class Microphone(unittest.TestCase):
    def setUp(self):
        self.device = FakeAL()
        self.cancel = threading.Event()

    def test_device_names_no_open_or_duplicates(self):
        self.assertEqual(mic._names(self.device), ["Casque USB", "Entrée : γ"])
        self.assertEqual(self.device.log, [])
        with self.assertRaisesRegex(mic.MicError, "OPEN"):
            mic._capture(self.device, "missing", self.fail, lambda: True)
        self.assertEqual(self.device.log, [])

    def test_fabric_library_before_system_and_symlinks_skipped(self):
        manager = Mock()
        manager.base = catalogue_port.load_base()
        with tempfile.TemporaryDirectory() as work:
            manager.base.ROOT = Path(work)
            versions = manager.base.data_dir(manager.base.ROOT) / "shared/versions"
            natives = versions / "fabric-loader-0.19.5-26.3/natives"
            natives.mkdir(parents=True)
            lib = natives / "libopenal.so"
            lib.touch()
            (natives / "libopenal64.so").symlink_to(lib)
            self.assertEqual(list(mic._libraries(manager)), [str(lib), "libopenal.so.1", "libopenal.so"])

    def test_unavailable_library_or_launch(self):
        with patch("voice_mic.c.CDLL", side_effect=OSError()):
            with self.assertRaisesRegex(mic.MicError, "UNAVAILABLE"):
                mic._library(["none"])
        with patch("voice_mic._command", side_effect=OSError()):
            self.assertEqual(mic.devices(None), [])
            with self.assertRaisesRegex(mic.MicError, "UNAVAILABLE"):
                mic.test(None, "", self.fail, self.cancel)

    def test_meter_publishes_only_db_and_closes(self):
        values = []
        mic._capture(self.device, "Entrée : γ", values.append, lambda: bool(values))
        self.assertAlmostEqual(values[0], -6.0206, places=4)
        self.assertEqual(self.device.log, [("open", "Entrée : γ".encode(), 48000, 0x10010), "start", "stop", "close"])

    def test_open_error_releases_device(self):
        self.device.error = 1
        with self.assertRaisesRegex(mic.MicError, "OPEN"):
            mic._capture(self.device, "", self.fail, lambda: True)
        self.assertEqual(self.device.log[-2:], ["stop", "close"])

    def test_child_meter_protocol_and_error(self):
        values = []
        with patch("voice_mic._command", return_value=[sys.executable, "-c", "import sys; sys.stdout.buffer.write(bytes([100,26,0]))"]):
            mic.test(None, "", values.append, self.cancel)
        self.assertEqual(values, [-100., -26., 0.])
        with patch("voice_mic._command", return_value=[sys.executable, "-c", "raise SystemExit(11)"]):
            with self.assertRaisesRegex(mic.MicError, "OPEN"):
                mic.test(None, "", self.fail, self.cancel)

    def test_cancel_before_start_and_during_blocked_capture(self):
        self.cancel.set()
        with patch("voice_mic._command") as command:
            mic.test(None, "", self.fail, self.cancel)
            command.assert_not_called()
        self.cancel.clear()
        fake = "import sys,time; sys.stdout.buffer.write(bytes([50])); sys.stdout.flush(); time.sleep(10)"
        with patch("voice_mic._command", return_value=[sys.executable, "-c", fake]):
            start = time.monotonic()
            mic.test(None, "", lambda db: self.cancel.set(), self.cancel)
            self.assertTrue(self.cancel.is_set())
            self.assertLess(time.monotonic() - start, 3)


if __name__ == "__main__":
    unittest.main()
