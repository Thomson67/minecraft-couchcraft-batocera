"""Sélecteur de skins, sans GTK, réseau ni fichiers de jeu."""
import unittest

from catalogue_ui import KEYS, PAD
from vestiaire_ui import Selection, SkinGrid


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

    def grid_form(self, count=137):
        self.data.update(skins=[{"id": str(i), "pack": str(i // 10)} for i in range(count)],
                         choices={}, custom={})
        form = Selection(self.data)
        form.command("down")
        form.command(PAD["b"])
        return form

    def test_grid_opens_on_equipped_skin_cancel_and_validate_are_separate(self):
        form = self.grid_form()
        other = form.values["choices"].copy()
        self.assertEqual(form.grid.pages, 6)
        self.assertEqual(form.grid.cursor, 0)
        for key in ("right", "down", PAD["pagedown"]):
            self.assertIsNone(form.command(key))
        self.assertEqual(form.grid.cursor, 33)
        self.assertIsNone(form.command(PAD["a"]))
        self.assertIsNone(form.grid)
        self.assertFalse(form.values["enabled"])
        self.assertEqual(form.values["choices"], other)
        for key in ("activate", KEYS["F2"], "right", KEYS["Return"]):
            self.assertIsNone(form.command(key))
        self.assertIsNone(form.grid)
        self.assertEqual(form.index, 1)
        self.assertTrue(form.values["enabled"])
        self.assertEqual(form.values["choices"], dict(other, J1="25"))
        form.command("activate")
        self.assertEqual(form.grid.cursor, 25)
        self.assertEqual(form.grid.page, 1)
        form.command("back")
        self.assertEqual(form.command(PAD["start"]), "apply")
        self.assertEqual(self.data["choices"], {})

    def test_six_pages_are_reachable_in_both_directions(self):
        form = self.grid_form()
        grid = form.grid
        self.assertEqual(SkinGrid.PAGE, 24)
        self.assertEqual(SkinGrid.COLUMNS, 8)
        seen = []
        for page in range(6):
            self.assertEqual(grid.page, page)
            seen.extend(grid.visible)
            form.command(PAD["pagedown"])
        self.assertEqual(seen, list(grid.keys))
        self.assertEqual(grid.cursor, 0)
        form.command(PAD["pageup"])
        self.assertEqual((grid.page, len(grid.visible)), (5, 17))
        form.command(KEYS["Page_Up"])
        form.command(KEYS["F1"])
        self.assertEqual(grid.page, 3)
        form.command(KEYS["Page_Down"])
        self.assertEqual(grid.page, 4)
        self.assertIsNone(form.command("back"))
        self.assertEqual(form.command(PAD["pageup"]), "return")

    def test_seventh_page_with_three_skins(self):
        form = self.grid_form(147)
        self.assertEqual(form.grid.pages, 7)
        form.command(PAD["pageup"])
        self.assertEqual(tuple(form.grid.visible), ("144", "145", "146"))
        form.command("tile:3")
        self.assertIsNotNone(form.grid)
        form.command("tile:2")
        self.assertEqual(form.values["choices"]["J1"], "146")
        form.command("activate")
        self.assertEqual(form.grid.page, 6)
        form.command("right")
        self.assertEqual(form.grid.cursor, 0)

    def test_grid_skips_empty_tiles_and_wraps(self):
        form = self.grid_form()
        grid = form.grid
        for key, index in [("left", 136), ("right", 0), ("up", 136), ("down", 0),
                           ("right", 1), ("up", 136), ("up", 128), ("right", 129), ("down", 136)]:
            form.command(key)
            self.assertEqual(grid.cursor, index)
        form.command("tile:17")
        self.assertIs(form.grid, grid)
        form.command("tile:16")
        self.assertIsNone(form.grid)
        self.assertEqual(form.values["choices"]["J1"], "136")
        for count in (1, 7, 8, 24, 25, 119, 129, 137, 138, 147, 241):
            form = self.grid_form(count)
            for key in ("right", "left", "up", "down", "pack", "skins", "update"):
                for _ in range(count + 1):
                    form.command(key)
                    self.assertIn(form.grid.keys[form.grid.cursor], form.grid.visible)
            self.assertFalse(form.values["enabled"])

    def test_grid_pack_jump_and_mouse_on_guest_page(self):
        self.data["names"].extend(("J5", "J6"))
        form = self.grid_form(31)
        form.command("back")
        form.command("skin:page:right")
        form.command("skin:2:activate")
        self.assertEqual(form.grid.cursor, 5)
        for key, index in [(PAD["y"], 10), (KEYS["F5"], 20), ("update", 30), ("update", 0)]:
            form.command(key)
            self.assertEqual(form.grid.cursor, index)
        form.command("pack")
        form.command("tile:4")
        self.assertEqual(form.values["choices"]["J6"], "28")
        self.assertEqual(form.values["choices"]["J2"], "1")
        self.assertEqual((form.index, form.page), (6, 1))

    def test_grid_preserves_personal_and_restored_skins(self):
        self.data["restored"] = {"J4": "previous.png"}
        self.data["choices"]["J4"] = "previous"
        form = Selection(self.data)
        for row, expected in ((3, "custom"), (4, "previous")):
            form.command(f"skin:{row}:activate")
            self.assertEqual(form.grid.keys[form.grid.cursor], expected)
            self.assertEqual(form.command("exit"), "exit")
            form.command("back")
        form.command("skin:1:activate")
        self.assertEqual(form.grid.keys, ("a", "b"))

    def test_empty_wardrobe_does_not_open_an_empty_grid(self):
        form = self.grid_form(0)
        self.assertIsNone(form.grid)
        self.assertEqual(form.command("back"), "return")
