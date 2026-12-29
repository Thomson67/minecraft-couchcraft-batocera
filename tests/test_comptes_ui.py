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
        self.step("down", "down", "activate")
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
        for remember in (False, True, "device"):
            with self.subTest(remember=remember):
                panel.backend.reset_mock()
                panel.backend.status.return_value = status()
                panel.open()
                self.step("down", "activate")
                self.assertEqual(panel.form.field, "login")
                self.assertFalse(panel.form.remember)
                self.step("down", "right", "back")
                self.assertFalse(panel.form.remember)
                self.step("activate")
                self.assertEqual(panel.form.rows, ("once", "restart", "device"))
                if remember == "device":
                    self.step("up", "activate")
                    self.assertEqual(panel.form.field, "cancel")
                    self.assertFalse(panel.form.remember)
                    panel.backend.check_device.assert_not_called()
                    self.step("down", "activate")
                    panel.backend.check_device.assert_called_once_with()
                elif remember:
                    self.step("down", "activate")
                else:
                    self.step("activate")
                self.assertEqual(panel.form.field, "login")
                self.assertEqual(panel.form.remember, remember)
                panel.backend.login.assert_not_called()
                panel.backend.set_remember.assert_not_called()
                panel.backend.status.return_value = status(name="Joueur", remembered=remember, microsoft=True)
                panel.GLib.idle_add.side_effect = lambda fn, *args: fn(*args)
                with patch.object(ui.threading, "Thread", lambda target, daemon: Mock(start=target)):
                    self.step("activate")
                self.assertEqual(panel.backend.login.call_args.args[2], remember)
                self.assertEqual(panel.form.page, "success")
                self.assertEqual(panel.form.field, "continue")
                self.assertEqual(panel.form.remember, remember)
                self.step("down", "activate")
                self.assertEqual(panel.form.field, "microsoft")
                self.assertIsNone(panel.pending)

    def test_device_consent_can_be_cancelled_before_qr(self):
        panel = self.panel
        panel.open(sign_in=True)
        self.step("account:remember", "account:device", "activate")
        self.assertEqual(panel.form.page, "duration")
        self.step("activate", "down", "back", "back")
        self.assertEqual(panel.form.page, "login")
        self.assertFalse(panel.form.remember)
        self.assertEqual(panel.command("back"), "return")
        panel.backend.check_device.assert_not_called()
        panel.backend.login.assert_not_called()
        panel.backend.set_remember.assert_not_called()

    def test_change_duration_on_existing_account_including_local_without_switch(self):
        panel = self.panel
        for active in (True, False):
            with self.subTest(microsoft=active):
                caller = Mock()
                panel.backend.reset_mock()
                current = status(name="Joueur", microsoft=active)
                panel.backend.status.return_value = current
                panel.open(on_selected=caller)
                self.step("account:remember", "left")
                self.assertEqual(panel.form.field, "device")
                self.step("account:device", "account:cancel")
                panel.backend.set_remember.assert_not_called()
                self.assertFalse(panel.form.remember)
                panel.backend.status.return_value = dict(current, remembered="device")
                self.step("account:device", "account:save_device")
                panel.backend.set_remember.assert_called_once_with("device")
                self.assertEqual(panel.form.remember, "device")
                self.assertEqual(panel.form.field, "remember")
                panel.backend.status.return_value = dict(current, remembered=True)
                self.step("left", "activate")
                panel.backend.set_remember.assert_called_with(True)
                self.assertIs(panel.form.remember, True)
                panel.backend.status.return_value = current
                self.step("account:remember", "account:once")
                panel.backend.set_remember.assert_called_with(False)
                self.assertIs(panel.form.remember, False)
                self.assertIs(panel.form.status["microsoft"], active)
                caller.assert_not_called()
                panel.backend.login.assert_not_called()
                panel.backend.select.assert_not_called()
                panel.backend.check_device.assert_not_called()

    def test_storage_check_or_save_failure_keeps_previous_duration(self):
        panel = self.panel
        error = ui.comptes.auth.AuthError("device_storage")
        message = ui.comptes.message(panel.t, "device_storage")
        panel.backend.check_device.side_effect = error
        panel.open(sign_in=True)
        self.step("account:remember", "account:restart", "account:remember",
                  "account:device", "account:save_device")
        panel.backend.check_device.assert_called_once_with()
        panel.backend.login.assert_not_called()
        self.assertIs(panel.form.remember, True)
        self.assertEqual(panel.form.field, "remember")
        panel.render.assert_called_with(message)
        panel.backend.status.return_value = status(name="Joueur", microsoft=True)
        panel.backend.set_remember.side_effect = error
        panel.open()
        self.step("account:remember", "account:device", "account:save_device")
        panel.backend.set_remember.assert_called_once_with("device")
        self.assertIs(panel.form.remember, False)
        self.assertEqual(panel.form.field, "remember")
        panel.render.assert_called_with(message)

    def test_unreadable_storage_can_be_forgotten_without_a_name_or_login(self):
        panel = self.panel
        panel.backend.status.return_value = status(storage_error=True)
        panel.open(sign_in=True)
        self.assertEqual(panel.form.page, "choose")
        self.step("account:microsoft")
        self.assertEqual(panel.form.field, "forget")
        self.step("activate", "back")
        self.assertEqual(panel.form.field, "forget")
        panel.backend.forget.assert_not_called()
        panel.backend.status.return_value = status()
        self.step("activate", "down", "activate")
        panel.backend.forget.assert_called_once_with()
        self.assertEqual(panel.form.rows, ("local", "microsoft"))
        self.step("account:microsoft")
        self.assertEqual(panel.form.field, "login")
        panel.backend.login.assert_not_called()

    def test_rendered_device_warning_and_storage_recovery_are_localized(self):
        panel = self.panel
        panel._clear, panel._panes, panel._footer = Mock(), Mock(return_value=(Mock(), Mock())), Mock()
        panel._row, panel._label = Mock(), Mock()
        panel.render = ui.Panel.render.__get__(panel)
        for locale, language in enumerate(langues.LANGUAGES):
            with self.subTest(language=language):
                panel.locale, panel.t = locale, langues.Text(language)
                panel.backend.status.return_value = status(storage_error=True)
                panel._label.reset_mock()
                panel.open()
                panel._label.assert_any_call(ui.comptes.message(panel.t, "device_storage"), "warning", 5)
                panel.backend.status.return_value = status(name="Joueur", remembered=True)
                panel.open()
                panel._row.assert_any_call("account:remember", False, panel.tr("remember"), panel.tr("restart"), True)
                self.step("account:remember")
                panel._label.reset_mock()
                self.step("account:device")
                panel._label.assert_any_call(panel.tr("device_help"), "warning", 4)
                panel._row.assert_any_call("account:cancel", True, panel.tr("cancel"), "", False)
                panel._row.assert_any_call("account:save_device", False, panel.tr("save_device"), "", False)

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
        self.assertEqual(panel.form.page, "failure")
        self.assertEqual(panel.failure, ui.comptes.message(panel.t, "service"))
        self.assertNotIn("sensitive", str(panel.render.call_args_list))
        self.assertFalse(panel.form.status["microsoft"])
        self.assertIsNone(panel.pending)

    def test_failure_after_consent_survives_start_and_navigation_until_retry(self):
        panel = self.panel
        panel.GLib.idle_add.side_effect = lambda fn, *args: fn(*args)
        def refuse(show, cancel, remember, progress):
            progress("xbox")
            progress("xsts")
            progress("minecraft")
            progress("rights")
            raise ui.comptes.auth.AuthError("service", 503)
        panel.backend.login.side_effect = refuse
        panel._clear, panel._panes, panel._footer = Mock(), Mock(return_value=(Mock(), Mock())), Mock()
        panel._row, panel._label = Mock(), Mock()
        panel.render = ui.Panel.render.__get__(panel)
        with patch.object(ui.threading, "Thread", lambda target, daemon: Mock(start=target)):
            self.step("account:microsoft", "play")
        self.assertEqual(panel.form.page, "failure")
        self.assertEqual(panel.stage, "rights")
        text = ui.comptes.message(panel.t, "service") + "  (HTTP 503)"
        panel._label.reset_mock()
        self.step("play", "down", "left", "up")
        panel._label.assert_any_call(panel.tr("approved"), "accent", 2)
        panel._label.assert_any_call(panel.tr("rights"), "name", 2)
        panel._label.assert_any_call(text, "warning", 7)
        self.assertEqual(panel.backend.login.call_count, 1)
        with patch.object(ui.threading, "Thread"):
            self.step("activate")
        self.assertEqual(panel.failure, "")
        self.assertEqual(panel.stage, "microsoft")
        self.assertIsNotNone(panel.pending)

    def test_account_summary_distinguishes_verified_from_saved_in_every_language(self):
        panel = self.panel
        panel._clear, panel._panes, panel._footer = Mock(), Mock(return_value=(Mock(), Mock())), Mock()
        panel._row, panel._label, panel.Gtk = Mock(), Mock(), Mock()
        panel.render = ui.Panel.render.__get__(panel)
        for locale, language in enumerate(langues.LANGUAGES):
            for verified in (True, False):
                with self.subTest(language=language, verified=verified):
                    panel.locale, panel.t = locale, langues.Text(language)
                    panel.backend.status.return_value = status(name="Joueur", microsoft=True,
                                                               verified=verified, remembered="device")
                    panel.open()
                    panel._label.reset_mock()
                    self.step("activate")
                    self.assertEqual(panel.form.page, "success")
                    panel._label.assert_any_call("Joueur", "title", 1)
                    panel._label.assert_any_call(panel.tr("connected" if verified else "saved"), "accent", 2)
                    panel._label.assert_any_call(panel.tr("valid" if verified else "next_launch"), "name", 3)
                    panel._label.assert_any_call(panel.tr("remember") + "   ·   " + panel.tr("device"), "", 2)
                    self.assertEqual(panel.command("play"), "return")
                    panel.backend.login.assert_not_called()

    def test_session_without_renewal_never_appears_saved(self):
        panel = self.panel
        panel._label, panel.Gtk = Mock(), Mock()
        for verified in (True, False):
            panel._label.reset_mock()
            panel.form = ui.Selection(status(name="Joueur", microsoft=True, renewable=False, verified=verified))
            panel._summary(Mock(), "")
            labels = [call.args[0] for call in panel._label.call_args_list]
            self.assertNotIn(panel.tr("saved"), labels)
            self.assertNotIn(panel.tr("next_launch"), labels)
            self.assertIn(panel.tr("connected" if verified else "expired"), labels)
            self.assertIn(ui.comptes.message(panel.t, "no_refresh" if verified else "reauth"), labels)

    def test_consent_retires_qr_and_ignores_stale_progress(self):
        panel = self.panel
        self.step("account:microsoft")
        cancel = panel.pending = threading.Event()
        panel.timer, panel.counter = 72, Mock()
        panel._advance(cancel, "xbox")
        panel.GLib.source_remove.assert_called_once_with(72)
        self.assertIsNone(panel.counter)
        panel._clear = Mock()
        panel._challenge(cancel, "", "EXPIRED", 0)
        panel._clear.assert_not_called()
        panel._advance(threading.Event(), "profile")
        self.assertEqual(panel.stage, "xbox")
        panel._complete(cancel, "denied", 400)
        self.assertEqual(panel.failure, ui.comptes.message(panel.t, "denied") + "  (HTTP 400)")
        self.step("back")
        self.assertEqual(panel.form.page, "login")

    def test_completed_login_is_visible_even_when_back_precedes_callback(self):
        panel = self.panel
        self.step("account:microsoft")
        cancel = panel.pending = threading.Event()
        panel.backend.status.return_value = status(name="Joueur", microsoft=True)
        self.step("back")
        self.assertEqual(panel.form.page, "success")
        self.assertEqual(panel.form.field, "continue")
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
        self.assertFalse(cancel.is_set())
        self.assertIs(panel.pending, cancel)
        self.assertIsNone(panel.counter)
        self.assertIsNone(panel.timer)
        panel._complete(cancel, "expired")
        self.assertIsNone(panel.pending)
        self.assertEqual(panel.form.page, "failure")
        self.assertEqual(panel.failure, ui.comptes.message(panel.t, "expired"))


if __name__ == "__main__":
    unittest.main()
