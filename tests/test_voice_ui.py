"""Parcours à la manette et résultats audio simulés sans ouvrir de microphone."""
import unittest
from unittest.mock import Mock, patch

import langues
import voice_ui as ui


DEFAULTS = dict(enabled=False, activation="PTT", shortcut="l3", microphone="",
                sensitivity=60, volume=100, communication="proximity")


class VoiceSettings(unittest.TestCase):
    def test_shortcut_icons_follow_the_selected_physical_button(self):
        panel = ui.Panel.__new__(ui.Panel)
        panel.locale = 0
        panel.pads, panel.Gtk, panel.box, panel.label = Mock(), Mock(), Mock(), Mock()
        stack = panel._shortcuts()
        self.assertEqual([c.args[1] for c in stack.add_named.call_args_list], list(ui.OPTIONS["shortcut"]))
        self.assertEqual([c.args[0] for c in panel.pads.icon.call_args_list],
                         ["HK", "L3", "HK", "R3", "HK", "L2", "HK", "R2"])

    def test_controller_changes_are_local_and_cancel_does_not_save(self):
        initial = dict(DEFAULTS)
        menu = ui.Selection(initial)
        self.assertEqual(menu.field, "enabled")
        menu.command("activate")
        menu.command("down")
        menu.command("right")
        menu.command("down")
        menu.command("left")
        menu.command("voice:communication:activate")
        self.assertEqual(menu.values, dict(DEFAULTS, enabled=True, activation="VOICE",
                                           shortcut="off", communication="group"))
        self.assertEqual(menu.command("back"), "return")
        self.assertEqual(initial, DEFAULTS)
        self.assertEqual(menu.command("play"), "apply")
        self.assertEqual(menu.command("exit"), "exit")

    def test_percentage_steps_and_bounds(self):
        form = ui.Selection(DEFAULTS)
        for key in ("volume", "sensitivity"):
            form.index = ui.FIELDS.index(key)
            for _ in range(25):
                form.command("right")
            self.assertEqual(form.values[key], 100)
            form.command("activate")
            form.command("left")
            self.assertEqual(form.values[key], 0)
            form.command("right")
            self.assertEqual(form.values[key], 5)

    def test_microphone_does_not_change_until_user_selects_a_device(self):
        menu = ui.Selection(dict(DEFAULTS, microphone="Absent"))
        menu.command("voice:microphone:activate")
        self.assertEqual(menu.values["microphone"], "Absent")
        menu.devices = ["USB", "Casque"]
        self.assertEqual(menu.command("update"), "refresh")
        self.assertEqual(menu.values["microphone"], "Absent")
        for expected in ("", "USB", "Casque", ""):
            menu.command("right")
            self.assertEqual(menu.values["microphone"], expected)
        menu.command("left")
        self.assertEqual(menu.values["microphone"], "Casque")
        menu.command("down")
        self.assertIsNone(menu.command("right"))
        self.assertEqual(menu.command("activate"), "test")

    def panel(self):
        panel = ui.Panel.__new__(ui.Panel)
        panel.locale = 0
        panel.testing = panel.manager = None
        panel.reset()
        panel.form = ui.Selection(dict(DEFAULTS, microphone="Casque"))
        panel.render, panel.show_level, panel.GLib = Mock(), Mock(), Mock()
        panel.GLib.idle_add.side_effect = lambda function, *args: function(*args)
        return panel

    def test_no_capture_on_open_test_or_cancel_never_alters_settings(self):
        panel = self.panel()
        with patch("voice_ui.threading.Thread") as thread, patch("voice_mic.test") as test, \
                patch("voice_mic.devices", return_value=["Casque"]):
            panel.scan()
            thread.call_args.kwargs["target"]()
            self.assertEqual(panel.form.devices, ["Casque"])
            test.assert_not_called()
            panel.command("voice:test:activate")
            token = panel.testing
            self.assertFalse(token.is_set())
            self.assertIsNone(panel.command("play"))
            self.assertIsNone(panel.command("back"))
            self.assertTrue(token.is_set())
            self.assertIsNone(panel.testing)
            panel.render.reset_mock()
            thread.call_args.kwargs["target"]()
            panel.render.assert_not_called()
            self.assertEqual(panel.values, dict(DEFAULTS, microphone="Casque"))

    def test_late_device_discovery_after_reset_is_ignored(self):
        panel = self.panel()
        with patch("voice_ui.threading.Thread") as thread, patch("voice_mic.devices", return_value=["New"]):
            panel.scan()
            panel.reset()
            panel.render.reset_mock()
            thread.call_args.kwargs["target"]()
            panel.render.assert_not_called()

    def test_local_test_levels_stop_and_hardware_failure(self):
        panel = self.panel()

        def audio(manager, device, on_level, cancel):
            self.assertEqual(device, "Casque")
            for db in (-60, -8, -39):
                on_level(db)
        with patch("voice_ui.threading.Thread") as thread, patch("voice_mic.test", side_effect=audio) as test:
            panel.command("voice:test:activate")
            thread.call_args.kwargs["target"]()
            self.assertEqual(panel.peak, -8)
            self.assertEqual(panel.show_level.call_count, 3)
            self.assertIsNone(panel.testing)
            test.side_effect = ui.voice_mic.MicError("OPEN")
            panel.command("activate")
            thread.call_args.kwargs["target"]()
            self.assertIsNone(panel.peak)
            panel.render.assert_called_with(panel.tr("unavailable"))
            panel.command("activate")
            token = panel.testing
            self.assertEqual(panel.command("exit"), "exit")
            self.assertTrue(token.is_set())

    def test_translations(self):
        for key, texts in ui.LABELS.items():
            self.assertEqual(len(texts), len(langues.LANGUAGES), key)
            self.assertTrue(all(text.strip() for text in texts), key)
