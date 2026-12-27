"""Parcours à la manette et callbacks Microsoft, sans réseau ni fenêtre GTK."""
import threading
import unittest
from unittest.mock import Mock, patch

import accueil
import comptes_ui as ui
import langues


def status(**changes):
    return dict(dict(microsoft=False, name="", configured=True, remembered=False), **changes)


class ComptesUI(unittest.TestCase):
    def setUp(self):
        panel = self.panel = ui.Panel.__new__(ui.Panel)
        panel.t = langues.Text("fr")
        panel.locale = 0
        panel.backend = Mock()
        panel.backend.status.return_value = status()
        panel.form = ui.Selection(panel.backend.status())
        panel.GLib = Mock()
        panel.root, panel.widget = Mock(), Mock()
        panel.root.get_children.return_value = []
        panel.render = Mock()

    def step(self, *keys):
        for key in keys:
            self.assertIsNone(self.panel.command(key))

    def test_settings_controller_and_click_keep_active_mode(self):
        nav = accueil.Navigation()
        nav.choose({"id": "phare", "status": "installed"})
        nav.command("settings")
        for _ in range(5):
            nav.command("down")
        self.assertEqual(nav.command("activate"), "accounts")
        self.assertEqual(nav.command("home:5"), "accounts")
        self.assertEqual(nav.active, "phare")
        self.assertEqual(self.panel.form.field, "local")
        self.assertEqual(self.panel.command("back"), "return")
        self.assertIsNone(self.panel.form)

    def test_every_language_has_labels(self):
        self.assertTrue(all(len(text) == len(langues.LANGUAGES) and all(text) for text in ui.LABELS.values()))
        for code in ("en", "de", "es", "it"):
            t = langues.Text(code)
            for label in ("Comptes", "Annuler", "Retour", "Oui", "Non", "Choisir", "Valider"):
                self.assertIn(label, t.lookup)

    def test_unconfigured_never_requests_a_code(self):
        self.panel.form = ui.Selection(status(configured=False))
        self.step("down", "activate")
        self.assertEqual(self.panel.form.page, "choose")
        self.panel.backend.login.assert_not_called()
        self.assertIsNone(self.panel.pending)
        self.panel.render.assert_called_with(ui.comptes.message(self.panel.t, "unconfigured"))

    def test_switch_without_forgetting_then_confirm_removal(self):
        panel = self.panel
        panel.backend.status.return_value = status(name="Joueur", remembered=True, microsoft=True)
        panel.open()
        self.assertEqual(panel.form.field, "microsoft")
        panel.backend.status.return_value = status(name="Joueur", remembered=True)
        self.step("up", "activate")
        panel.backend.select.assert_called_once_with(False)
        self.assertEqual(panel.form.field, "local")
        panel.backend.forget.assert_not_called()
        panel.backend.status.return_value = status(name="Joueur", remembered=True, microsoft=True)
        self.step("account:microsoft")
        panel.backend.select.assert_called_with(True)
        panel.backend.login.assert_not_called()
        self.step("down", "activate")
        self.assertEqual(panel.form.field, "cancel")
        self.step("activate")
        panel.backend.forget.assert_not_called()
        self.step("activate", "back")
        panel.backend.forget.assert_not_called()
        panel.backend.status.return_value = status()
        self.step("activate", "down", "activate")
        panel.backend.forget.assert_called_once_with()
        self.assertEqual(panel.form.rows, ("local", "microsoft"))
        self.assertEqual(panel.form.field, "local")

    def test_login_without_remembering_by_default_and_explicit_consent(self):
        panel = self.panel
        for remember in (False, True):
            with self.subTest(remember=remember):
                panel.backend.status.return_value = status()
                panel.open()
                self.step("down", "activate")
                self.assertEqual(panel.form.field, "login")
                self.assertFalse(panel.form.remember)
                self.step("down", "right", "back", "activate")
                self.assertFalse(panel.form.remember)
                if remember:
                    self.step("down", "left", "up")
                panel.backend.status.return_value = status(name="Joueur", remembered=remember, microsoft=True)
                panel.GLib.idle_add.side_effect = lambda fn, *args: fn(*args)
                with patch.object(ui.threading, "Thread", lambda target, daemon: Mock(start=target)):
                    self.step("activate")
                self.assertIs(panel.backend.login.call_args.args[2], remember)
                self.assertEqual(panel.form.field, "microsoft")
                self.assertIsNone(panel.pending)

    def test_back_and_exit_invalidate_late_challenges_and_callbacks(self):
        panel = self.panel
        self.step("account:microsoft")
        with patch.object(ui.threading, "Thread") as thread:
            self.step("account:login")
            cancel = panel.pending
            self.step("activate", "down", "account:login")
            thread.assert_called_once()
            self.step("back")
            self.assertTrue(cancel.is_set())
            self.step("account:login")
        second = panel.pending
        panel.render.reset_mock()
        panel._challenge(cancel, "", "EXPIRED", 0)
        panel._complete(cancel, "network")
        panel.render.assert_not_called()
        self.assertIs(panel.pending, second)
        self.assertEqual(panel.command("exit"), "exit")
        self.assertTrue(second.is_set())

    def test_only_safe_message_is_shown_after_a_failure(self):
        panel = self.panel
        panel.GLib.idle_add.side_effect = lambda fn, *args: fn(*args)
        error = RuntimeError("sensitive response")
        error.code = "denied"
        panel.backend.login.side_effect = error
        with patch.object(ui.threading, "Thread", lambda target, daemon: Mock(start=target)):
            self.step("account:microsoft", "activate")
        panel.render.assert_called_with(ui.comptes.message(panel.t, "denied"))
        self.assertNotIn("sensitive", str(panel.render.call_args_list))
        self.assertFalse(panel.form.status["microsoft"])
        self.assertIsNone(panel.pending)

    def test_completed_login_is_visible_even_when_back_precedes_callback(self):
        panel = self.panel
        self.step("account:microsoft")
        cancel = panel.pending = threading.Event()
        panel.backend.status.return_value = status(name="Joueur", microsoft=True)
        self.step("back")
        self.assertEqual(panel.form.page, "choose")
        self.assertEqual(panel.form.field, "microsoft")
        panel.render.reset_mock()
        panel._complete(cancel, None)
        panel.render.assert_not_called()

    def test_countdown_expiry_clears_challenge(self):
        panel = self.panel
        self.step("account:microsoft")
        cancel = panel.pending = threading.Event()
        panel._clear, panel._qr, panel._label, panel._footer = Mock(), Mock(), Mock(), Mock()
        panel._panes = Mock(return_value=(Mock(), Mock()))
        panel.Gtk, panel.Pango = Mock(), Mock()
        panel.unit, panel.Pango.SCALE = 17, 1024
        with patch.object(ui.time, "monotonic", side_effect=[100.0, 166.0]):
            panel._challenge(cancel, "https://www.microsoft.com/link", "EXAMPLE", 166)
            panel.counter.set_text.assert_called_once_with("Temps restant   01:06")
            interval, tick = panel.GLib.timeout_add.call_args.args
            self.assertEqual(interval, 1000)
            self.assertFalse(tick())
        self.assertTrue(cancel.is_set())
        self.assertIsNone(panel.pending)
        self.assertIsNone(panel.counter)
        self.assertIsNone(panel.timer)
        panel.render.assert_called_with(ui.comptes.message(panel.t, "expired"))


if __name__ == "__main__":
    unittest.main()
