"""Tests sans écran ni manette physique pour le catalogue."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from catalogue_ui import KEYS, PAD, Selection, configure_pad, watch_import


ENTRIES = [{"id": name, "status": name}
           for name in ("installed", "classic", "available", "blocked")]


class MenuTests(unittest.TestCase):
    def test_import_wait_is_opt_in_and_cancellable(self):
        menu = Selection([{"id": "end", "status": "waiting"}, *ENTRIES], "end")
        self.assertIsNone(menu.command("play"))
        self.assertIsNone(menu.waiting)
        self.assertEqual(menu.command(PAD["b"]), "watch")
        first = menu.waiting
        self.assertFalse(first.is_set())
        for key in ("activate", "play", "up", "down", "update", "uninstall"):
            self.assertIsNone(menu.command(key))
            self.assertIs(menu.waiting, first)
            self.assertEqual(menu.item["id"], "end")
        self.assertIsNone(menu.command(PAD["a"]))
        self.assertTrue(first.is_set())
        self.assertIsNone(menu.waiting)
        self.assertEqual(menu.command(KEYS["Return"]), "watch")
        second = menu.waiting
        self.assertIsNot(first, second)
        self.assertEqual(menu.command("exit"), "exit")
        self.assertTrue(second.is_set())

    def test_import_polls_for_completion_then_signals_once(self):
        cancel = Mock()
        cancel.is_set.return_value = False
        manager, done = Mock(), Mock()
        manager.import_ready.side_effect = [False, True]
        watch_import(manager, "end", cancel, done)
        cancel.wait.assert_called_once_with(1)
        self.assertEqual(manager.import_ready.call_count, 2)
        manager.import_ready.assert_called_with("end")
        done.assert_called_once_with(cancel, "")

    def test_import_cancel_during_check_never_signals_install(self):
        menu = Selection([{"id": "end", "status": "waiting"}])
        menu.command("activate")
        manager, done = Mock(), Mock()
        manager.import_ready.side_effect = lambda _: menu.command(KEYS["Escape"]) or True
        watch_import(manager, "end", menu.waiting, done)
        done.assert_not_called()
        self.assertIsNone(menu.waiting)
        self.assertFalse(menu.busy)

    def test_import_failure_is_reported(self):
        menu = Selection([{"id": "end", "status": "waiting"}])
        menu.command("activate")
        manager, done = Mock(), Mock()
        manager.import_ready.side_effect = OSError("disque absent")
        watch_import(manager, "end", menu.waiting, done)
        done.assert_called_once_with(menu.waiting, "Vérification impossible · disque absent")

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
                                BTN_EAST=305, BTN_X=307, BTN_Y=308, BTN_TL=310, BTN_TR=311, BTN_SELECT=314)
        queue = []

        def read():
            if not queue:
                raise BlockingIOError
            return [queue.pop(0)]

        device = SimpleNamespace(read=read, active_keys=lambda: [304])
        mapping = {"b": ("button", 304, 1), "start": ("button", 315, 1), "select": ("button", 314, 1),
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
        self.assertEqual(actions(316, 314, -314, -316), ["filter"])
        pad.mapping["select"] = pad.mapping["hotkey"]
        configure_pad(pad, codes)
        self.assertEqual(pad.shortcut, "pagedown")
        self.assertEqual(actions(316, 311, -311, -316), ["filter"])
        self.assertEqual(actions(316, 315), ["exit"])
