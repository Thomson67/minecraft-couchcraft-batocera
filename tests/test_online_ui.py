"""Navigation Online à la manette sans GTK ni serveur distant."""
import unittest
from unittest.mock import Mock, patch

import fiches
import langues
import online_ui as ui


def selection(key="classic", guest_name="Invite_42"):
    return ui.Selection(dict(id=key, fiche=fiches.FICHES[key]), guest_name)


def enter(form, text):
    form.command("activate")
    for char in text:
        form.keyboard.insert(char)
    form.command("play")


class OnlineUI(unittest.TestCase):
    def rendered_panel(self, language="fr", service=1):
        panel = ui.Panel.__new__(ui.Panel)
        panel.Gtk, panel.GLib, panel.root, panel.widget = Mock(), Mock(), Mock(), Mock()
        panel.pads, panel.icon, panel._label = Mock(), Mock(), Mock()
        panel.unit, panel.t = 20, langues.Text(language)
        panel.locale = list(langues.LANGUAGES).index(language)
        panel.root.get_children.return_value = []
        panel.microsoft_name = "Java_27"
        panel.open(dict(id="phare", fiche=fiches.FICHES["phare"], title="Phare"), service=service)
        return panel

    def test_public_failure_stays_visible_during_navigation_and_requires_fresh_consent(self):
        for language in langues.LANGUAGES:
            with self.subTest(language=language):
                p = self.rendered_panel(language)
                for key in ("activate", "activate", "online:1", "online:3", "play", "down"):
                    p.command(key)
                self.assertEqual(p.command("activate"), "launch")
                self.assertTrue(p.values["local_confirmed"])
                draft = p.form.draft.copy()
                p.busy("…")
                failure = p.tr("failure")
                p.error(failure)
                self.assertEqual(p.form.page, "host")
                self.assertNotIn("local_confirmed", p.values)
                for key in ("down", "left", "right", "up"):
                    p._label.reset_mock()
                    p.pads.button.reset_mock()
                    p.command(key)
                    self.assertEqual(p.values, draft)
                    labels = [call.args[0] for call in p._label.call_args_list]
                    self.assertLess(labels.index(p.tr("launch_failed")), labels.index(failure))
                    self.assertLess(labels.index(failure), labels.index(p.tr("invite")))
                    p.pads.button.assert_any_call("START", p.tr("host"), "play", "primary")
                self.assertIsNone(p.command("play"))
                self.assertFalse(p.form.launch_error)
                self.assertEqual((p.form.page, p.form.field), ("confirm", "cancel"))
                self.assertIsNone(p.command("activate"))
                self.assertEqual(p.form.page, "host")
                p.command("play")
                p.command("down")
                self.assertEqual(p.command("activate"), "launch")
                self.assertTrue(p.values["local_confirmed"])

    def test_join_failure_clears_after_an_edit_or_leaving_but_not_keyboard_cancel(self):
        p = self.rendered_panel()
        p.command("activate")
        p.command("online:1")
        enter(p.form, "abc234")
        p.command("down")
        enter(p.form, "secret")
        self.assertEqual(p.command("play"), "launch")
        p.busy("…")
        p._label.reset_mock()
        p.error(p.tr("failure"))
        p.command("activate")
        p.command("back")
        self.assertEqual(p.values["password"], "secret")
        self.assertEqual(p.form.launch_error, p.tr("failure"))
        self.assertNotIn("secret", str(p._label.call_args_list))
        p.pads.button.assert_any_call("START", p.tr("connect"), "play", "primary")
        p.command("activate")
        p.command("update")
        p.command("play")
        self.assertFalse(p.form.launch_error)
        self.assertEqual(p.values["password"], "secre")
        self.assertEqual(p.command("play"), "launch")
        p.error(p.tr("failure"))
        p.command("back")
        self.assertEqual(p.form.page, "menu")
        self.assertFalse(p.form.launch_error)

    def test_service_failure_is_not_carried_over_to_voxlink(self):
        p = self.rendered_panel(service=0)
        self.assertEqual(p.command("activate"), "launch")
        p.busy("…")
        p._label.reset_mock()
        p.error("Erreur Java")
        self.assertEqual(p.form.page, "services")
        p._label.assert_any_call("Erreur Java", "warning", 3)
        p._label.reset_mock()
        p.command("right")
        p.command("activate")
        p.command("activate")
        self.assertEqual(p.form.page, "host")
        self.assertNotIn("Erreur Java", str(p._label.call_args_list))

    def test_keyboard_legends_match_available_actions(self):
        panel = ui.Panel.__new__(ui.Panel)
        panel.t = langues.Text("fr")
        panel.locale = 0
        panel._box, panel.root = Mock(), Mock()
        for change_case in (False, True):
            panel.pads = Mock()
            panel._keyboard_hints(change_case)
            self.assertEqual([c.args[0] for c in panel.pads.hint.call_args_list], ["ALL", "A"])
            actions = {c.args[0]: c.args[2] for c in panel.pads.button.call_args_list}
            expected = {"X": "update", "B": "back", "START": "play"}
            if change_case:
                expected["Y"] = "uninstall"
            self.assertEqual(actions, expected)

    def test_guest_form_is_local_until_submit(self):
        form = selection()
        form.command("down")
        self.assertIsNone(form.command("activate"))
        self.assertEqual(form.page, "join")
        self.assertIsNone(form.command("play"))
        self.assertEqual(form.notice, "invalid")
        enter(form, "I O01abc23456")
        self.assertEqual(form.draft["code"], "ABC234")
        form.command("down")
        enter(form, "My p@ss!")
        self.assertEqual(form.command("play"), "launch")
        self.assertEqual(form.draft, dict(role="join", code="ABC234", password="My p@ss!", nickname="Invite_42"))
        self.assertEqual(ui.display("password", form.draft["password"]), "•" * 8)
        form.command("up")
        form.command("activate")
        form.command("update")
        form.keyboard.insert("5")
        form.command("play")
        self.assertEqual(form.draft["password"], "")
        self.assertEqual(form.draft["nickname"], "Invite_42")
        form.command("back")
        self.assertEqual(form.draft, {})
        self.assertEqual(form.command("back"), "return")

    def test_guest_keyboard_edit_cancel_and_restore(self):
        form = selection(guest_name="Mia_1")
        form.command("online:1")
        enter(form, "abc234")
        form.command("down")
        form.command("down")
        self.assertEqual(form.field, "nickname")
        form.command("activate")
        self.assertEqual(form.keyboard.value, "Mia_1")
        self.assertNotIn(" ", form.keyboard.keys)
        self.assertNotIn("-", form.keyboard.keys)
        form.command("update")
        form.command("back")
        self.assertEqual(form.draft["nickname"], "Mia_1")
        form.command("activate")
        form.command("update")
        form.command("uninstall")
        form.command("activate")
        form.command("play")
        self.assertEqual(form.draft["nickname"], "Mia_A")
        self.assertEqual(form.command("play"), "launch")
        form.command("back")
        form.command("activate")
        self.assertEqual(form.draft["nickname"], "Mia_1")

    def test_guest_nickname_required_and_restricted(self):
        form = selection(guest_name="")
        form.command("online:1")
        enter(form, "abc234")
        self.assertIsNone(form.command("play"))
        self.assertEqual((form.notice, form.field), ("invalid_nickname", "nickname"))
        enter(form, "Thöm @/-_2Zabcdefghijklmnopqrstuvwxyz")
        self.assertEqual(form.draft["nickname"], "Thm_2Zabcdefghij")
        self.assertEqual(form.command("play"), "launch")
        for invalid in ("", "T" * 17, "Marie!", "ø"):
            form.draft["nickname"] = invalid
            self.assertIsNone(form.command("online:3"))
            self.assertEqual((form.notice, form.field), ("invalid_nickname", "nickname"))

    def test_java_name_locked_for_join_code_public_and_history(self):
        panel = self.immediate_panel()
        panel.root, panel.widget = Mock(), Mock()
        panel.root.get_children.return_value = []
        panel.Gtk, panel._label = Mock(), Mock()
        panel.query.return_value = [dict(name="Monde", code="ABC234")]
        item = panel.form.item
        panel.microsoft_name = "Java_27"
        for index in (1, 2, 3):
            with self.subTest(index=index):
                panel.open(item, "Invite_42")
                panel.command(f"online:{index}")
                if index == 1:
                    enter(panel.form, "abc234")
                else:
                    panel.command("activate")
                for key in ("online:2", "activate", "left", "right"):
                    panel.command(key)
                    self.assertIsNone(panel.form.keyboard)
                self.assertEqual(list(panel._rows())[2], (2, panel.tr("microsoft_name"), "Java_27"))
                panel._label.reset_mock()
                panel._details(Mock())
                labels = [call.args[0] for call in panel._label.call_args_list]
                self.assertIn(panel.tr("microsoft_tip"), labels)
                self.assertNotIn(panel.tr("nickname_tip"), labels)
                self.assertNotIn(panel.tr("nickname_edit"), labels)
                self.assertEqual(panel.command("play"), "launch")
                self.assertEqual(panel.values["nickname"], "Java_27")
        panel.microsoft_name = ""
        panel.open(item, "Invite_42")
        panel.command("online:1")
        panel.command("online:2")
        self.assertEqual(panel.form.keyboard.value, "Invite_42")

    def test_microsoft_host_still_chooses_local_access_per_room(self):
        panel = self.lobby_panel()
        panel.root, panel.widget = Mock(), Mock()
        panel.root.get_children.return_value = []
        panel.Gtk, panel._label = Mock(), Mock()
        panel.microsoft_name = "Java_27"
        panel.open(panel.form.item, "Invite_42")
        panel.command("online:0")
        panel._details(Mock())
        self.assertTrue(any("Java_27" in call.args[0] for call in panel._label.call_args_list))
        self.assertFalse(panel.values["local_profiles"])
        self.assertNotIn("nickname", panel.values)
        panel.command("online:3")
        self.assertIsNone(panel.command("play"))
        self.assertEqual(panel.form.page, "confirm")
        self.assertNotIn("local_confirmed", panel.values)
        self.assertEqual(panel.command("online:1"), "launch")
        self.assertTrue(panel.values["local_confirmed"])

    def test_new_host_is_private_and_public_requires_second_action(self):
        form = selection()
        form.command("activate")
        self.assertEqual(form.command("play"), "launch")
        self.assertEqual(form.draft, dict(role="host", name="Couchcraft", public=False, password="",
                                         local_profiles=False, limit=4))
        enter(form, "Camille")
        form.command("down")
        form.command("right")
        self.assertIsNone(form.command("play"))
        self.assertEqual(form.page, "confirm")
        self.assertEqual(form.field, "cancel")
        self.assertIsNone(form.command("play"))
        self.assertIsNone(form.command("activate"))
        self.assertEqual(form.page, "host")
        self.assertIsNone(form.command("play"))
        form.command("down")
        self.assertEqual(form.command("activate"), "launch")
        self.assertTrue(form.draft["public"])
        self.assertEqual(form.draft["name"], "Camille")
        form.command("back")
        form.command("back")
        form.command("activate")
        self.assertFalse(form.draft["public"])

    def test_local_profiles_require_confirmation_for_each_room(self):
        for public in (False, True):
            with self.subTest(public=public):
                panel = self.lobby_panel()
                panel.widget = Mock()
                form = panel.form
                panel.command("activate")
                self.assertFalse(panel.values["local_profiles"])
                self.assertNotIn("local_confirmed", panel.values)
                if public:
                    panel.command("online:1")
                else:
                    panel.command("online:2")
                    form.keyboard.insert("A")
                    panel.command("play")
                panel.command("online:3")
                self.assertTrue(panel.values["local_profiles"])
                self.assertIsNone(panel.command("play"))
                self.assertEqual((form.page, form.field), ("confirm", "cancel"))
                self.assertIsNone(panel.command("play"))
                self.assertNotIn("local_confirmed", panel.values)
                self.assertIsNone(panel.command("activate"))
                self.assertEqual(form.page, "host")
                self.assertIsNone(panel.command("activate"))
                panel.command("down")
                self.assertIsNone(panel.command("play"))
                self.assertNotIn("local_confirmed", panel.values)
                self.assertEqual(panel.command("activate"), "launch")
                panel.busy("Préparation")
                self.assertTrue(panel.values["local_confirmed"])
                self.assertEqual(panel.values["public"], public)
                self.assertNotIn("local_confirmed", form.draft)
                panel.error("Erreur")
                self.assertNotIn("local_confirmed", panel.values)
                self.assertIsNone(panel.command("play"))
                self.assertEqual((form.page, form.field), ("confirm", "cancel"))
                panel.command("back")
                panel.command("back")
                panel.command("activate")
                self.assertFalse(panel.values["local_profiles"])
                self.assertNotIn("local_confirmed", panel.values)

    def test_local_profiles_manette_toggle_off_preserves_normal_launch(self):
        panel = self.lobby_panel()
        for key in ("activate", "down", "down", "down", "right"):
            panel.command(key)
        self.assertTrue(panel.values["local_profiles"])
        panel.command("left")
        self.assertFalse(panel.values["local_profiles"])
        self.assertEqual(panel.command("play"), "launch")
        panel.command("online:1")
        self.assertIsNone(panel.command("play"))
        self.assertEqual(panel.form.page, "confirm")
        self.assertEqual(panel.command("online:1"), "launch")
        self.assertNotIn("local_confirmed", panel.values)

    def test_local_profiles_warning_and_button_in_all_languages(self):
        for code in langues.LANGUAGES:
            for public in (False, True):
                with self.subTest(code=code, public=public):
                    panel = self.lobby_panel()
                    panel.t = langues.Text(code)
                    panel.Gtk, panel._label = Mock(), Mock()
                    panel.locale = list(langues.LANGUAGES).index(code)
                    panel.command("online:0")
                    if public:
                        panel.command("online:1")
                    panel.command("online:3")
                    self.assertEqual(list(panel._rows())[3][2], panel.t("Oui"))
                    self.assertIsNone(panel.command("play"))
                    panel._details(Mock())
                    warnings = [call.args[0] for call in panel._label.call_args_list if call.args[1] == "warning"]
                    self.assertIn(panel.tr("local_risk"), warnings)
                    self.assertIn(panel.tr("public_tip" if public else "local_lan"), warnings)
                    self.assertEqual(list(panel._rows())[1][1], panel.tr("publish" if public else "allow"))

    def test_password_makes_room_private_and_cannot_be_lost_by_toggling_visibility(self):
        form = selection()
        form.command("online:0")
        form.command("online:1")
        self.assertTrue(form.draft["public"])
        form.command("down")
        enter(form, "  Tea & coffee  ")
        self.assertEqual(form.draft["password"], "Tea & coffee")
        self.assertFalse(form.draft["public"])
        self.assertEqual(form.notice, "password_private")
        form.command("up")
        for key in ("right", "left", "activate", "online:1"):
            form.command(key)
            self.assertEqual(form.notice, "password_private")
            self.assertEqual(form.draft["password"], "Tea & coffee")
            self.assertFalse(form.draft["public"])
        self.assertEqual(form.command("play"), "launch")
        self.assertEqual(form.page, "host")
        form.command("online:2")
        for _ in form.keyboard.value:
            form.command("update")
        form.command("play")
        self.assertFalse(form.draft["public"])
        self.assertEqual(form.draft["password"], "")
        form.command("online:1")
        self.assertIsNone(form.command("play"))
        self.assertEqual((form.page, form.field), ("confirm", "cancel"))

    def test_cancelled_or_blank_password_does_not_change_visibility(self):
        form = selection()
        form.command("online:0")
        form.command("online:1")
        form.command("online:2")
        form.keyboard.insert("A")
        form.command("back")
        self.assertEqual(form.draft["password"], "")
        self.assertTrue(form.draft["public"])
        enter(form, "   ")
        self.assertEqual(form.draft["password"], "")
        self.assertTrue(form.draft["public"])
        self.assertIsNone(form.command("play"))
        self.assertEqual((form.page, form.field), ("confirm", "cancel"))

    def test_host_and_guest_trim_the_same_password_only_on_save(self):
        for item in ("online:0", "online:1"):
            form = selection()
            form.command(item)
            if form.page == "join":
                enter(form, "abc234")
            form.index = ui.FIELDS[form.page].index("password")
            enter(form, "  abc def  ")
            self.assertEqual(form.draft["password"], "abc def")
            form.command("activate")
            form.command("update")
            form.command("back")
            self.assertEqual(form.draft["password"], "abc def")

    def test_pc_limit_is_independent_of_split_players(self):
        story = next(key for key, card in fiches.FICHES.items() if card.minimum == 4)
        for key, upper in (("classic", 8), ("rulezero", 8), ("anaglyph", 2), (story, 4), ("city", 4)):
            form = selection(key)
            form.command("activate")
            form.command("up")
            form.command("up")
            self.assertEqual(form.field, "limit")
            limits = set()
            for _ in range(10):
                form.command("right")
                limits.add(form.draft["limit"])
            self.assertEqual(limits, set(range(2, upper + 1)))

    def test_virtual_keyboard_and_text_restrictions(self):
        form = selection()
        form.command("activate")
        form.command("activate")
        form.command("play")
        self.assertIsNone(form.command("play"))
        self.assertEqual(form.notice, "unnamed")
        enter(form, "A/+B_-12345678901234567")
        self.assertEqual(form.draft["name"], "AB_-1234567")
        form.command("down")
        form.command("down")
        form.command("activate")
        form.command("uninstall")
        form.command("activate")
        form.command("right")
        form.command("activate")
        form.command("update")
        form.command("play")
        self.assertEqual(form.draft["password"], "A")
        form.command("activate")
        form.command("update")
        form.command("back")
        self.assertEqual(form.draft["password"], "A")
        keyboard = ui.Keyboard("password", "")
        for char in "@!fG%> " * 8:
            keyboard.insert(char)
        self.assertEqual(len(keyboard.value), 32)

    def test_lobby_history_return_and_reload(self):
        for index, page in ((2, "lobby"), (3, "history")):
            form = selection()
            self.assertEqual(form.command(f"online:{index}"), page)
            self.assertEqual(form.command("activate"), page)
            form.rooms = [dict(code="ABC23" + str(i), hasPassword=i == 7) for i in range(2, 8)]
            form.command("right")
            self.assertEqual(form.index, 5)
            self.assertEqual(form.command("update"), "favorite" if page == "history" else page)
            form.command("activate")
            self.assertEqual((form.page, form.field), ("join", "password"))
            self.assertEqual(form.draft["nickname"], "Invite_42")
            enter(form, "private")
            self.assertEqual(form.draft["code"], "ABC237")
            form.command("back")
            self.assertEqual((form.page, form.index, form.draft), (page, 5, {}))
            form.command("left")
            form.command("activate")
            self.assertEqual(form.field, "connect")
            self.assertEqual(form.draft["password"], "")
            form.command("up")
            self.assertEqual(form.field, "nickname")
            enter(form, "_J2")
            self.assertEqual(form.draft["nickname"], "Invite_42_J2")
            form.command("down")
            self.assertEqual(form.command("activate"), "launch")

    def lobby_panel(self):
        panel = ui.Panel.__new__(ui.Panel)
        panel.form = selection()
        panel.locked, panel.request, panel.locale = False, None, 0
        panel.refresh_timer = None
        panel.render, panel.GLib = Mock(), Mock()
        panel.query = Mock(return_value=[])
        return panel

    def test_late_reply_after_back_is_ignored(self):
        panel = self.lobby_panel()
        panel.query = Mock(return_value=[dict(name="Old", code="ABC234")])
        with patch("online_ui.threading.Thread") as thread:
            panel.command("online:2")
            panel.command("back")
            thread.call_args.kwargs["target"]()
        callback, *args = panel.GLib.idle_add.call_args.args
        callback(*args)
        self.assertEqual(panel.form.page, "menu")
        self.assertEqual(panel.form.rooms, [])
        panel.GLib.timeout_add.assert_not_called()

    def immediate_panel(self):
        panel = self.lobby_panel()
        panel.GLib.idle_add.side_effect = lambda callback, *args: callback(*args)
        worker = patch("online_ui.threading.Thread", side_effect=lambda target, daemon: Mock(start=target))
        worker.start()
        self.addCleanup(worker.stop)
        return panel

    def test_lobby_finds_late_room_and_stops_before_selection(self):
        panel = self.immediate_panel()
        panel.query.side_effect = [[], [dict(name="Test", code="ABC234")]]
        panel.command("online:2")
        delay, tick = panel.GLib.timeout_add.call_args.args
        self.assertEqual(delay, 10000)
        self.assertFalse(tick())
        self.assertEqual(panel.form.room["code"], "ABC234")
        self.assertIsNone(panel.refresh_timer)
        panel.GLib.timeout_add.assert_called_once()
        panel.command("activate")
        self.assertEqual(panel.form.draft["code"], "ABC234")

    def test_manual_refresh_replaces_timer_and_back_cancels(self):
        panel = self.immediate_panel()
        panel.GLib.timeout_add.side_effect = [31, 32]
        panel.command("online:2")
        panel.command("update")
        panel.GLib.source_remove.assert_called_once_with(31)
        self.assertEqual(panel.refresh_timer, 32)
        panel.command("back")
        panel.GLib.source_remove.assert_called_with(32)
        self.assertIsNone(panel.refresh_timer)
        panel.command("online:3")
        self.assertEqual(panel.form.page, "history")
        self.assertIsNone(panel.refresh_timer)
        self.assertEqual(panel.GLib.timeout_add.call_count, 2)

    def test_lobby_limits_retries_and_stops_on_network_error(self):
        panel = self.immediate_panel()
        panel.command("online:2")
        for _ in range(6):
            self.assertFalse(panel.GLib.timeout_add.call_args.args[1]())
        self.assertEqual(panel.query.call_count, 7)
        self.assertIsNone(panel.refresh_timer)
        panel.query.side_effect = ValueError("Offline")
        panel.command("update")
        self.assertEqual(panel.query.call_count, 8)
        panel.render.assert_called_with("Offline")
        self.assertIsNone(panel.refresh_timer)

    def test_all_languages(self):
        for key, strings in ui.LABELS.items():
            self.assertEqual(len(strings), len(langues.LANGUAGES), key)
            self.assertTrue(all(text.strip() for text in strings), key)
