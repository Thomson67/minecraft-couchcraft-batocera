"""Navigation du vestiaire 3D, sans Minecraft ni manette physique."""
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock, patch

import langues
import vestiaire_ui as ui
from catalogue_ui import KEYS, PAD


def wardrobe(count=4, selected=None):
    return dict(names=["Alex", "Guest"], enabled=False, choices={"Alex": "first", "Guest": "second"},
                skins=[dict(id=key, pack="Pack", label=key, path=Path(key + ".png"))
                       for key in ("first", "second")],
                java=dict(name="Alex", choice="second"),
                modeles_3d=dict(items=[dict(id=f"m{i}", name=f"Modèle {i}", preview=None)
                                       for i in range(1, count + 1)],
                                selected=selected or [""] * 4))


class ModelWardrobe(unittest.TestCase):
    def test_controller_four_slots_preserve_png_and_account(self):
        data = wardrobe()
        unchanged = deepcopy(data)
        form = ui.Selection(data)
        form.command("down")
        self.assertTrue(form.can_upload)
        form.command(PAD["x"])  # Y / triangle
        self.assertTrue(form.on_avatars)
        self.assertFalse(form.can_upload)
        for player in range(4):
            self.assertEqual(form.avatars.player, player)
            for _ in range(player + 1):
                form.command("right")
            self.assertEqual(form.values["modeles_3d"][player], "")
            form.command(PAD["b"])
            form.command(PAD["pagedown"])
        self.assertEqual(form.avatars.player, 0)
        self.assertEqual(form.avatars.cursor, 1)
        self.assertEqual(form.values["modeles_3d"], ["m1", "m2", "m3", "m4"])
        self.assertEqual(form.command(PAD["start"]), "apply")
        self.assertFalse(form.values["enabled"])
        self.assertEqual(form.values["choices"], data["choices"])
        self.assertEqual(form.values["java"], data["java"])
        self.assertEqual(unchanged, data)

    def test_keyboard_cancel_and_reset_never_trigger_upload(self):
        data = wardrobe(selected=["m1", "m2", "m3", "m1"])
        form = ui.Selection(data)
        form.command("down")
        self.assertTrue(form.can_upload)
        form.command(KEYS["F7"])
        form.command(KEYS["F1"])
        form.command("left")
        self.assertEqual(form.values["modeles_3d"][-1], "m1")
        self.assertIsNone(form.command("back"))
        self.assertTrue(form.can_upload)
        form.command(KEYS["F7"])
        self.assertEqual(form.avatars.player, 3)
        self.assertEqual(form.avatars.cursor, 1)
        form.command("left")
        form.command(KEYS["Return"])
        self.assertEqual(form.values["modeles_3d"], ["m1", "m2", "m3", ""])
        self.assertIsNone(form.command(KEYS["F5"]))
        self.assertEqual(form.values["modeles_3d"], [""] * 4)
        form.command("back")
        self.assertEqual(form.command("back"), "return")
        self.assertEqual(data["modeles_3d"]["selected"], ["m1", "m2", "m3", "m1"])

    def test_personal_import_paging_through_last_partial_row(self):
        form = ui.Selection(wardrobe(14, ["missing", "m14", "m6", "m1"]))
        form.command("avatars")
        grid = form.avatars
        self.assertEqual(form.values["modeles_3d"][0], "")
        form.command("player:1")
        self.assertEqual((grid.pages, grid.page, grid.cursor), (3, 2, 14))
        form.command("tile:3")
        self.assertEqual(grid.selected[1], "m14")
        form.command("tile:1")
        self.assertEqual(grid.selected[1], "m13")
        form.command("player:3")
        form.command("page_down")
        self.assertEqual(grid.cursor, 7)
        form.command("tile:2")
        self.assertEqual(grid.selected[3], "m8")
        form.command("page_up")
        form.command("tile:0")
        self.assertEqual(grid.selected, ["", "m13", "m6", ""])
        form.command("avatars")
        form.command("skin:1:activate")
        form.command("avatars")  # La grille de PNG reste au premier plan.
        self.assertFalse(form.on_avatars)
        form.command("tile:0")
        self.assertIsNone(form.values["java"]["choice"])
        self.assertEqual(grid.selected, ["", "m13", "m6", ""])

    def test_preview_cache_and_icon_when_missing(self):
        panel = ui.Panel.__new__(ui.Panel)
        panel.icon_size = Mock()
        panel.cache = {}
        image = Mock()
        panel._model_picture(image, dict(id="", preview=None), 40)
        image.set_from_icon_name.assert_called_with("avatar-default", panel.icon_size.DIALOG)
        with patch.object(ui, "_read_model", side_effect=[None, "picture"]) as load:
            model = dict(id="import", preview=Path("import.png"))
            panel._model_picture(image, model, 40)
            image.set_from_icon_name.assert_called_with("package-x-generic", panel.icon_size.DIALOG)
            panel._model_picture(image, model, 40)
            panel._model_picture(image, model, 120)
            self.assertEqual(load.call_count, 2)
            image.set_from_pixbuf.assert_called_once_with("picture")

    def test_localization(self):
        for code in langues.LANGUAGES:
            if code != "fr":
                t = langues.Text(code)
                for label in ("Personnages 3D", "Skin classique", "Désactiver la 3D pour tous",
                              "Chevalier", "Rôdeuse", "Mage", "Explorateur", "Joueur précédent",
                              "Joueur suivant", "Joueur", "J", "modèles 3D", "3D expérimentale · Locale"):
                    self.assertIn(label, t.lookup)
