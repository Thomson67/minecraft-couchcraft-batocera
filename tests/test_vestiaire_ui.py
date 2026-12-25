"""Sélecteur de skins, sans GTK, réseau ni fichiers de jeu."""
import unittest

from vestiaire_ui import Selection


class Vestiaire(unittest.TestCase):
    def setUp(self):
        self.data = {"names": ["J1", "J2", "J3", "J4"],
                     "enabled": False, "choices": {"J1": "a", "J2": "b"},
                     "skins": [{"id": "a"}, {"id": "b"}], "custom": {"J3": "J3.png"}}

    def test_activation_and_cancel_leave_settings_intact(self):
        form = Selection(self.data)
        form.command("right")
        self.assertTrue(form.values["enabled"])
        form.command("down")
        form.command("right")
        self.assertEqual(form.values["choices"]["J1"], "b")
        self.assertEqual(form.command("back"), "return")
        self.assertEqual(form.command("skins"), "return")
        self.assertFalse(self.data["enabled"])
        self.assertEqual(self.data["choices"]["J1"], "a")

    def test_custom_model_only_available_for_corresponding_player(self):
        form = Selection(self.data)
        self.assertEqual(form.values["choices"]["J3"], "custom")
        form.command("skin:2:right")
        self.assertTrue(form.values["enabled"])
        self.assertEqual(form.values["choices"]["J2"], "a")
        form.command("skin:3:right")
        self.assertEqual(form.values["choices"]["J3"], "a")
        form.command("left")
        self.assertEqual(form.values["choices"]["J3"], "custom")
        form.command("skin:0:left")
        self.assertFalse(form.values["enabled"])
        self.assertEqual(form.command("activate"), "apply")
        self.assertEqual(form.command("play"), "apply")
        self.assertEqual(form.command("exit"), "exit")

    def test_paged_mouse_and_controller(self):
        self.data["names"].extend(("J5", "J6", "J7"))
        form = Selection(self.data)
        form.command("up")
        self.assertEqual((form.index, form.page), (7, 1))
        form.command("down")
        self.assertEqual((form.index, form.page), (0, 0))
        form.command("skin:page:right")
        form.command("skin:2:left")
        self.assertEqual((form.index, form.page), (6, 1))
        self.assertEqual(form.values["choices"]["J6"], "a")
        self.assertEqual(form.values["choices"]["J2"], "b")
        form.command("skin:page:left")
        self.assertEqual((form.index, form.page), (1, 0))

    def test_unavailable_model_is_replaced_on_draft_only(self):
        self.data["choices"]["J1"] = "missing"
        form = Selection(self.data)
        self.assertEqual(form.values["choices"]["J1"], "a")
        self.assertEqual(self.data["choices"]["J1"], "missing")
