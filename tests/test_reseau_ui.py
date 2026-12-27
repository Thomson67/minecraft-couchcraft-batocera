"""Parcours LAN hors jeu, à la manette et au clavier."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

import langues
import reseau_ui as ui


def selection(**values):
    return ui.Selection(dict(id="classic"), dict(dict(enabled=True, port=0, nickname="Mia_2"), **values))


def port_text(form, text):
    form.command("net:port")
    for char in text:
        form.keyboard.insert(char)
    form.command("play")


class NetworkSettings(unittest.TestCase):
    def test_controller_save_and_guest_actions(self):
        form = selection()
        self.assertEqual(form.field, "enabled")
        form.command("activate")
        self.assertFalse(form.draft["enabled"])
        form.command("right")
        self.assertTrue(form.draft["enabled"])
        form.command("up")
        self.assertEqual(form.field, "guest")
        self.assertEqual(form.command("play"), "apply")
        self.assertEqual(form.command("activate"), "guest")
        form.command("up")
        self.assertEqual(form.command("activate"), "apply")
        self.assertEqual(form.command("update"), "refresh")
        self.assertEqual(form.command("back"), "return")
        self.assertEqual(form.command("exit"), "exit")

    def test_port_toggle_suggestion_and_cancellation(self):
        form = selection()
        form.command("down")
        self.assertEqual(form.field, "port")
        form.command("right")
        self.assertEqual(form.draft["port"], 25565)
        form.command("activate")
        form.command("update")
        self.assertEqual(form.keyboard.value, "2556")
        form.command("back")
        self.assertEqual(form.draft["port"], 25565)
        port_text(form, "31560")
        self.assertEqual(form.draft["port"], 31560)
        form.command("left")
        self.assertEqual(form.draft["port"], 0)
        form.command("right")
        self.assertEqual(form.draft["port"], 31560)

    def test_port_keyboard_range_digits_auto(self):
        for text, value in (("", 0), ("0", 0), ("1024", 1024), ("65535", 65535), (" -é１２A1Z23/45", 12345)):
            form = selection()
            port_text(form, text)
            self.assertEqual(form.draft["port"], value)
            self.assertIsNone(form.keyboard)
        for text in ("1", "1023", "65536", "99999"):
            form = selection(port=30000)
            port_text(form, text)
            self.assertEqual(form.notice, "range")
            self.assertIsNotNone(form.keyboard)
            self.assertEqual(form.draft["port"], 30000)
            form.command("back")
            self.assertIsNone(form.keyboard)

    def test_numeric_pad_shortcuts_and_navigation(self):
        form = selection()
        form.command("net:port")
        form.command("up")
        form.command("right")
        form.command("right")
        form.command("activate")
        self.assertEqual(form.keyboard.value, "25565")
        form.command("play")
        self.assertEqual(form.draft["port"], 25565)
        form.command("activate")
        form.command("up")
        form.command("activate")
        form.command("play")
        self.assertEqual(form.draft["port"], 0)
        form.command("activate")
        for index in (0, 1, 2, 3):
            form.command(f"letter:{index}")
        form.command("play")
        self.assertEqual(form.draft["port"], 1234)

    def test_nickname_shared_keyboard_and_validation(self):
        form = selection()
        form.command("net:nickname")
        form.command("update")
        form.command("back")
        self.assertEqual(form.draft["nickname"], "Mia_2")
        form.command("activate")
        for _ in range(5):
            form.command("update")
        form.command("play")
        for action in ("net:apply", "net:guest", "play"):
            self.assertIsNone(form.command(action))
            self.assertEqual((form.field, form.notice), ("nickname", "invalid_nickname"))
        form.command("activate")
        for char in "Mia_3 -@!+":
            form.keyboard.insert(char)
        form.command("play")
        self.assertEqual(form.draft["nickname"], "Mia_3")
        self.assertEqual(form.command("net:guest"), "guest")

    def test_panel_refresh_preserves_unsaved_fields_and_keypresses(self):
        panel = ui.Panel.__new__(ui.Panel)
        panel.root, panel.widget, panel.render = Mock(), Mock(), Mock()
        panel.root.get_children.return_value = []
        original = dict(enabled=True, port=0, nickname="Mia_2")
        panel.open(dict(id="classic"), original, [])
        panel.command("net:port")
        panel.dispatch = panel.command
        gdk = SimpleNamespace(EventType=SimpleNamespace(KEY_PRESS=1), keyval_name=lambda k: k,
                              keyval_to_unicode=lambda k: ord(k))
        for key in ("2", "0", "0", "1", "BackSpace", "0", "Return"):
            self.assertTrue(panel.keypress(gdk, SimpleNamespace(type=1, keyval=key)))
        self.assertEqual(panel.command("update"), "refresh")
        panel.refresh_addresses(["192.168.1.15"])
        self.assertEqual(panel.addresses, ["192.168.1.15"])
        self.assertEqual(panel.values["port"], 2000)
        self.assertEqual(original["port"], 0)
        panel.busy("…")
        self.assertIsNone(panel.command("back"))
        panel.error("Erreur")
        self.assertEqual(panel.command("back"), "return")
        self.assertIsNone(panel.form)

    def test_java_name_is_read_only_without_replacing_local_preferences(self):
        panel = ui.Panel.__new__(ui.Panel)
        panel.root, panel.widget, panel.Gtk, panel.pads = Mock(), Mock(), Mock(), Mock()
        panel.root.get_children.return_value = []
        panel._label, panel._row, panel._box = Mock(), Mock(), Mock()
        panel.t = langues.Text("fr")
        panel.microsoft_name = "Java_27"
        item = dict(id="classic", title="Minecraft")
        original = dict(enabled=True, port=0, nickname="Mia_2")
        for panel.locale in range(len(langues.LANGUAGES)):
            panel.open(item, original, [])
            panel._label.reset_mock()
            panel._row.reset_mock()
            for key in ("net:nickname", "activate", "left", "right"):
                panel.command(key)
                self.assertIsNone(panel.form.keyboard)
            panel._row.assert_any_call("net:nickname", True, panel.tr("microsoft_name"), "Java_27", adjustable=False)
            labels = [call.args[0] for call in panel._label.call_args_list]
            self.assertIn(panel.tr("microsoft_tip"), labels)
            self.assertNotIn(panel.tr("help_nickname"), labels)
            self.assertNotIn(panel.tr("nickname_tip"), labels)
            panel.command("net:enabled")
            panel.refresh_addresses(["192.168.1.15"])
            for command, result in (("net:apply", "apply"), ("net:guest", "guest"), ("play", "apply")):
                self.assertEqual(panel.command(command), result)
                self.assertEqual(panel.values, dict(enabled=False, port=0, nickname="Mia_2"))
        panel.microsoft_name = ""
        panel.open(item, original, [])
        panel._input = Mock()
        panel.command("net:nickname")
        panel._input.assert_called_once()
        self.assertEqual(panel.form.keyboard.value, "Mia_2")

    def test_locales(self):
        for key, texts in ui.LABELS.items():
            self.assertEqual(len(texts), len(langues.LANGUAGES), key)
            self.assertTrue(all(text.strip() for text in texts), key)
        panel = ui.Panel.__new__(ui.Panel)
        for panel.locale in range(len(langues.LANGUAGES)):
            for field in ui.FIELDS:
                self.assertTrue(panel.tr(field))
                self.assertTrue(panel.tr("help_" + field))
