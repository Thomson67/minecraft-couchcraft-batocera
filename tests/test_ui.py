"""Tests sans écran ni manette physique pour le catalogue."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest

from catalogue_ui import KEYS, PAD, Selection, configure_pad


ENTRIES = [{"id": name, "status": name}
           for name in ("installed", "classic", "available", "blocked")]


class MenuTests(unittest.TestCase):
    def test_classic_is_default_and_has_no_management_actions(self):
        menu = Selection(ENTRIES)
        self.assertEqual(menu.item["id"], "classic")
        for key in ("update", "uninstall", "skins", "faithful"):
            self.assertIsNone(menu.command(key))
        self.assertIsNone(menu.confirm)
        self.assertEqual(menu.command(PAD["start"]), "play")
        self.assertEqual(menu.command(KEYS["Return"]), "play")
        self.assertEqual(menu.command(PAD["a"]), "exit")

    def test_blocked_and_navigation(self):
        menu = Selection(ENTRIES, "blocked")
        for key in ("activate", "play", "update", "uninstall", "skins", "faithful"):
            self.assertIsNone(menu.command(key))
        self.assertFalse(menu.busy)
        self.assertIsNone(menu.confirm)
        menu.command("down")
        self.assertEqual(menu.item["id"], "installed")
        menu.command("up")
        self.assertEqual(menu.item["id"], "blocked")

    def test_start_never_installs_and_no_concurrent_actions(self):
        menu = Selection(ENTRIES, "available")
        self.assertIsNone(menu.command("play"))
        self.assertEqual(menu.command(PAD["b"]), "install")
        for key in ("activate", "up", "exit", "back", "update", "play"):
            self.assertIsNone(menu.command(key))
            self.assertEqual(menu.item["id"], "available")

    def test_maintenance_requires_explicit_confirmation(self):
        menu = Selection(ENTRIES, "installed")
        menu.command(PAD["y"])
        self.assertEqual(menu.confirm, "update")
        menu.command(KEYS["Escape"])
        self.assertIsNone(menu.confirm)
        menu.command(KEYS["Delete"])
        self.assertEqual(menu.confirm, "uninstall")
        for key in ("up", "play", "update"):
            self.assertIsNone(menu.command(key))
        self.assertEqual(menu.item["id"], "installed")
        self.assertEqual(menu.command("activate"), "uninstall")
        self.assertTrue(menu.busy)

    def test_only_available_extras_can_toggle(self):
        for choice, key in (("skins", "F1"), ("faithful", "F2")):
            menu = Selection(ENTRIES, "installed")
            self.assertIsNone(menu.command(choice))
            menu.extras = {choice: False}
            self.assertEqual(menu.command(KEYS[key]), choice)
            self.assertTrue(menu.busy)


class GamepadTests(unittest.TestCase):
    def test_real_v5_decoder_with_synthetic_events(self):
        path = Path(__file__).resolve().parents[1] / "entrees-manette-v5.py"
        spec = importlib.util.spec_from_file_location("helper", path)
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        codes = SimpleNamespace(EV_KEY=1, EV_ABS=3, EV_SYN=0, SYN_DROPPED=3,
                                BTN_EAST=305, BTN_X=307, BTN_Y=308, BTN_TL=310, BTN_TR=311)
        queue = []

        def read():
            if not queue:
                raise BlockingIOError
            return [queue.pop(0)]

        device = SimpleNamespace(read=read, active_keys=lambda: [304])
        mapping = {"b": ("button", 304, 1), "start": ("button", 315, 1),
                   "hotkey": ("button", 316, 1), "down": ("button", 545, 1)}
        pad = helper.Controller(device, mapping, codes, mouse=True)
        configure_pad(pad, codes)

        def actions(*events):
            queue.extend(SimpleNamespace(type=1, code=abs(key), value=int(key > 0)) for key in events)
            return [PAD.get(key, key) for key in pad.poll(1.0)]

        self.assertEqual(actions(304, -304), [])  # bouton déjà enfoncé en entrant
        self.assertEqual(actions(545, -545, 304, -304), ["down", "activate"])
        self.assertEqual(actions(305, -305, 315, -315), ["back", "play"])
        self.assertEqual(actions(307, -307, 308, -308), ["update", "uninstall"])
        self.assertEqual(actions(310, -310, 311, -311), ["skins", "faithful"])
        self.assertEqual(actions(316, 315), ["exit"])
