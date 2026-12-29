"""Édition des réglages et raccourcis du catalogue sans écran ni manette."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from catalogue_ui import GraphicsEdit, KEYS, PAD, PLAYER_HELP, SETTINGS, Selection, configure_pad, pad_actions
import accueil
import aide_graphismes
import apercus
import captures
import graphismes
import langues


class GraphicsMenuTests(unittest.TestCase):
    def setUp(self):
        self.manager = Mock(graphics_choices=graphismes.choices, default_graphics=graphismes.defaults)
        self.manager.graphics.side_effect = graphismes.defaults
        self.manager.direct_launch.return_value = False

    def navigate(self, form, field, direction="down"):
        for _ in SETTINGS:
            if form.field == field:
                return
            form.command(direction)
        self.fail(f"Réglage inaccessible · {field}")

    def test_graphics_shortcuts_are_global_only(self):
        for key in (KEYS["F6"], PAD["r3"], PAD["l3"]):
            home = accueil.Navigation()
            self.assertEqual(home.command(key), "graphics")
            home.command("settings")
            self.assertEqual(home.command(key), "graphics")
            for status in ("classic", "installed", "available", "waiting", "compose"):
                menu = (Selection([{"id": "end", "status": "waiting"}], "end", "imports")
                        if status == "waiting" else Selection([{"id": status, "status": status}]))
                self.assertIsNone(menu.command(key))
                self.assertFalse(menu.busy)
                self.assertEqual(menu.command("left"), "guide")

    def test_cancel_reset_and_confirm_do_not_edit_persisted_settings(self):
        saved = dict(graphismes.defaults("classic"), engine="omega", shader="unbound")
        self.manager.graphics.side_effect = lambda _: saved
        form = GraphicsEdit(self.manager)
        form.command("down")
        form.command("down")
        form.command("right")
        self.assertEqual(form.values["engine"], "classic")
        self.assertEqual(form.command(PAD["a"]), "return")
        self.assertEqual(saved["shader"], "unbound")
        form = GraphicsEdit(self.manager)
        for key in (PAD["y"], KEYS["F5"]):
            form.command(key)
            self.assertEqual(form.values, graphismes.defaults("classic"))
            form.command("left")
        self.assertEqual(form.command(PAD["b"]), "activate")
        self.assertEqual(saved["shader"], "unbound")
        self.assertEqual(form.defaults, graphismes.defaults("classic"))
        self.manager.set_graphics.assert_not_called()

    def test_direct_is_global_and_can_be_cancelled_by_pad_or_keyboard(self):
        for cancel in (PAD["a"], KEYS["Escape"], KEYS["F6"]):
            form = GraphicsEdit(self.manager)
            self.assertEqual(form.field, "direct")
            self.assertFalse(form.direct)
            form.command(KEYS["Right"])
            self.assertTrue(form.direct)
            self.assertEqual(form.command(cancel), "return")
        self.manager.set_graphics.assert_not_called()
        self.manager.set_direct_launch.assert_not_called()

    def test_direct_only_never_downloads_or_overwrites_graphics(self):
        for current in (False, True):
            self.manager.direct_launch.return_value = current
            for existing in (dict(graphismes.defaults("phare"), engine="omega"), ValueError("illisible")):
                self.manager.graphics.side_effect = [existing]
                form = GraphicsEdit(self.manager)
                form.command(KEYS["Left"])
                self.assertEqual(form.command(PAD["b"]), "activate")
                form.apply(self.manager, None)
                self.manager.set_direct_launch.assert_called_once_with(not current)
                self.manager.set_direct_launch.reset_mock()
        self.manager.set_graphics.assert_not_called()

    def test_combined_changes_and_graphics_reset_are_separate(self):
        form = GraphicsEdit(self.manager)
        form.command("right")
        form.command("down")
        form.command("down")
        form.command("right")
        graphics = dict(graphismes.defaults("classic"), engine="omega")
        form.apply(self.manager, None)
        self.manager.set_graphics.assert_called_once_with("classic", graphics, None)
        self.manager.set_direct_launch.assert_called_once_with(True)
        self.manager.set_direct_launch.reset_mock()
        self.manager.direct_launch.return_value = True
        self.manager.graphics.side_effect = [graphics]
        form = GraphicsEdit(self.manager)
        form.command(KEYS["F5"])
        self.assertTrue(form.direct)
        form.apply(self.manager, None)
        self.manager.set_graphics.assert_called_with("classic", graphismes.defaults("classic"), None)
        self.manager.set_direct_launch.assert_not_called()

    def test_explicit_reset_repairs_unreadable_graphics_with_direct_launch(self):
        self.manager.graphics.side_effect = ValueError("illisible")
        form = GraphicsEdit(self.manager)
        form.command(KEYS["F5"])
        form.command("right")
        form.apply(self.manager, None)
        self.manager.set_graphics.assert_called_once_with("classic", graphismes.defaults("classic"), None)
        self.manager.set_direct_launch.assert_called_once_with(True)

    def test_failed_graphics_do_not_silently_change_launch_mode(self):
        form = GraphicsEdit(self.manager)
        form.command("right")
        form.change("shader", 1)
        self.manager.set_graphics.side_effect = OSError("téléchargement interrompu")
        with self.assertRaises(OSError):
            form.apply(self.manager, None)
        self.manager.set_direct_launch.assert_not_called()

    def test_keyboard_navigation_and_engine_dependencies(self):
        form = GraphicsEdit(self.manager)
        form.command(KEYS["Down"])
        self.assertEqual(form.field, "preset")
        form.command(KEYS["Down"])
        self.assertEqual(form.field, "engine")
        form.command(KEYS["Down"])
        self.assertEqual(form.field, "shader")
        for style in ("reimagined", "unbound", "off"):
            form.command(KEYS["Right"])
            self.assertEqual(form.values["shader"], style)
            self.assertEqual(form.values["engine"], "omega")
        form.command(KEYS["Up"])
        form.command(KEYS["Right"])
        self.assertEqual(form.values["engine"], "classic")
        form.command(KEYS["Up"])
        self.assertEqual(form.field, "preset")
        form.command(KEYS["Up"])
        self.assertEqual(form.field, "direct")
        form.command(KEYS["Up"])
        self.assertEqual(form.field, "fps_limit")
        form.command(KEYS["Up"])
        self.assertEqual(form.field, "vsync")
        form.command(KEYS["Up"])
        self.assertEqual(form.field, "fps")
        form.command(KEYS["Up"])
        self.assertEqual(form.field, "backend")
        form.command(KEYS["Left"])
        self.assertEqual(form.values["backend"], "vulkan")
        self.assertEqual(form.values["engine"], "omega")
        form.change("shader", 1)
        for _ in range(len(form.choices)):
            if form.field == "engine":
                break
            form.command(KEYS["Down"])
        self.assertEqual(form.field, "engine")
        form.command(KEYS["Left"])
        self.assertEqual(form.values, dict(graphismes.defaults("classic"), backend="opengl"))
        graphismes.validate("classic", form.values)

    def test_night_brightness_follows_the_shader_and_survives_preset_changes(self):
        form = GraphicsEdit(self.manager)
        form.index = tuple(SETTINGS).index("quality")
        for shader in ("off", "reimagined", "unbound"):
            self.assertEqual(form.value("shader"), shader)
            form.command("down")
            self.assertEqual(form.field, "texture" if shader == "off" else "night")
            form.command("up")
            form.change("shader", 1)
        form.change("night", 1)
        self.assertEqual(form.value("night"), "natural")
        form.command("up")
        form.command("right")
        form.command("down")
        form.command("down")
        self.assertEqual(form.field, "night")
        before = form.values.copy()
        for level in ("soft", "bright", "very_bright", "natural"):
            form.command("right")
            self.assertEqual(form.values, dict(before, night=level))
        form.command("left")
        form.change("engine", 1)
        self.assertFalse(form.visible("night"))
        for preset in ("realistic", "ultra_realistic"):
            form.change("preset", 1)
            self.assertEqual(form.value("preset"), preset)
            self.assertTrue(form.visible("night"))
            self.assertEqual(form.value("night"), "very_bright")
        form.command(KEYS["F5"])
        self.assertTrue(form.visible(form.field))
        self.assertFalse(form.visible("night"))
        self.assertEqual(form.value("night"), "natural")
        self.manager.set_graphics.assert_not_called()

    def test_depth_of_field_is_shared_by_the_two_realistic_presets_only(self):
        form = GraphicsEdit(self.manager)
        self.assertEqual(form.value("dof"), "foreground")
        for shader in ("off", "reimagined", "unbound"):
            self.assertEqual(form.value("shader"), shader)
            self.assertFalse(form.visible("dof"))
            form.change("dof", 1)
            self.assertEqual(form.value("dof"), "foreground")
            form.change("shader", 1)
        form.command("down")
        form.command("right")
        self.navigate(form, "dof")
        self.assertIsNone(form.preview_request())
        before = form.values.copy()
        for mode in ("cinematic", "off", "light", "foreground"):
            form.command("right")
            self.assertEqual(form.values, dict(before, dof=mode))
        form.command("left")
        self.navigate(form, "preset", "up")
        form.command("right")
        self.navigate(form, "dof")
        self.assertEqual(form.value("preset"), "ultra_realistic")
        self.assertEqual(form.value("dof"), "light")
        form.command(PAD["y"])
        self.assertTrue(form.visible(form.field))
        self.assertFalse(form.visible("dof"))
        self.assertEqual(form.value("dof"), "foreground")
        self.manager.set_graphics.assert_not_called()

    def test_fps_limit_navigation_leaves_counter_and_vsync_alone(self):
        form = GraphicsEdit(self.manager)
        form.command("up")
        for value in ("30", "60", "90", "120", "unlimited", "default"):
            form.command("right")
            self.assertEqual(form.values, dict(form.defaults, fps_limit=value))
        form.command("left")
        self.assertEqual(form.values["fps_limit"], "unlimited")
        self.assertEqual(form.command(PAD["a"]), "return")
        self.manager.set_graphics.assert_not_called()

    def test_player_effects_draft_cancel_and_confirm(self):
        form = GraphicsEdit(self.manager)
        form.change("direct", 1)
        form.change("preset", 1)
        form.change("fps", 1)
        before = form.values.copy()
        self.navigate(form, "firstperson")
        for open_key in (PAD["x"], KEYS["F2"]):
            form.command(open_key)
            self.assertEqual(form.effect_player, 0)
            form.command("right")
            form.command("up")
            self.assertEqual(form.effect_player, 3)
            form.command("left")
            self.assertEqual(form.value("firstperson"), "1001")
            self.assertEqual(form.option_label("firstperson", langues.Text("fr")), "J1 · J4")
            form.command(KEYS["F5"])
            self.assertEqual(form.field, "firstperson")
            self.assertIsNone(form.command(PAD["a"]))
            self.assertIsNone(form.effect_player)
            self.assertEqual(form.values, before)
            self.assertTrue(form.direct)
        form.command(PAD["x"])
        form.command("down")
        form.command("right")
        form.command(KEYS["F2"])
        self.assertIsNone(form.effect_player)
        self.assertEqual(form.value("firstperson"), "0100")
        form.command("down")
        self.assertEqual(form.field, "skinlayers3d")
        form.command(KEYS["F2"])
        form.command("left")
        self.assertEqual(form.command(PAD["b"]), "activate")
        self.assertIsNone(form.effect_player)
        expected = dict(before, firstperson="0100", skinlayers3d="1000")
        self.assertEqual(form.values, expected)
        self.manager.set_graphics.assert_not_called()
        form.apply(self.manager, None)
        self.manager.set_graphics.assert_called_once_with("classic", expected, None)
        self.manager.set_direct_launch.assert_called_once_with(True)

    def test_effect_mouse_controls_and_uniform_values(self):
        form = GraphicsEdit(self.manager)
        for field in graphismes.PLAYER_EFFECTS:
            i = tuple(SETTINGS).index(field)
            form.command(f"option:{i}:pack")
            self.assertEqual(form.effect_player, 0)
            for slot in range(4):
                form.command(f"effect:{slot}")
            self.assertEqual(form.value(field), "on")
            form.command("pack")
            form.command("effect:1")
            self.assertEqual(form.value(field), "1011")
            form.command("back")
            self.assertEqual(form.value(field), "on")
            for key, result in (("left", "off"), ("right", "on")):
                form.command("effect:3")
                form.command(PAD["x"])
                form.command(f"option:{i}:{key}")
                self.assertEqual(form.value(field), result)
            form.command("effect:2")
            self.assertEqual(form.value(field), "1101")
            form.command("pack")
        form.command(KEYS["F5"])
        self.assertEqual(form.values, form.defaults)

    def test_player_effects_reload_all_combinations_and_labels(self):
        for number in range(16):
            mask = f"{number:04b}"
            value = ("off" if not number else "on" if number == 15 else mask)
            settings = dict(graphismes.defaults("classic"), firstperson=value, skinlayers3d=value)
            self.manager.graphics.side_effect = [settings]
            form = GraphicsEdit(self.manager)
            self.assertEqual(form.saved, settings)
            for code in langues.LANGUAGES:
                t = langues.Text(code)
                if code != "fr":
                    self.assertIn("Par joueur", t.lookup)
                    self.assertIn(PLAYER_HELP, t.lookup)
                for field in graphismes.PLAYER_EFFECTS:
                    summary = form.option_label(field, t)
                    if number in (0, 15):
                        self.assertEqual(summary, t("Oui" if number else "Non"))
                    else:
                        self.assertEqual(summary.split(" · "),
                                         [t("J") + str(i+1) for i in range(4) if mask[i] == "1"])
                    self.assertTrue(aide_graphismes.explication(field, form.values, code))

    def test_special_modes_do_not_change_the_global_form(self):
        form = GraphicsEdit(self.manager)
        for field in form.choices:
            if field == "preset":
                continue
            form.change(field, 1)
            graphismes.validate("classic", form.values)
        self.assertEqual(form.values["quality"], "high")
        self.assertEqual(form.values["distance"], "8")
        form.change("texture", 1)
        self.assertEqual(graphismes.for_mode("rulezero", form.values)["shader"], "off")
        self.assertEqual(graphismes.for_mode("city", form.values)["texture"], "default")
        self.assertEqual(graphismes.for_mode("phare", form.values), form.values)
        self.assertEqual(form.values["texture"], "faithful")
        self.assertEqual(form.values["shader"], "reimagined")

    def test_presets_keep_custom_options_and_skip_inactive_rows(self):
        form = GraphicsEdit(self.manager)
        form.values.update(engine="omega", shader="unbound", texture="rotrblocks3d", backend="vulkan")
        custom = form.values.copy()
        form.command("down")
        for preset in ("realistic", "ultra_realistic"):
            form.command("right")
            self.assertEqual(form.values, dict(custom, preset=preset))
            self.assertEqual(form.command("activate"), "activate")
            self.assertFalse(form.terms)
            form.command("down")
            self.assertEqual(form.field, "night")
            form.command("down")
            self.assertEqual(form.field, "dof")
            form.command("down")
            self.assertEqual(form.field, "texture")
            self.assertEqual(form.value("texture"), "patrix")
            form.command("down")
            self.assertEqual(form.field, "animations")
            form.command("right")
            self.assertEqual(form.values["animations"], "smooth")
            form.command("left")
            for field in ("firstperson", "skinlayers3d", "model_hud"):
                form.command("down")
                self.assertEqual(form.field, field)
                self.assertEqual(form.value(field), "off")
                form.command("right")
                self.assertEqual(form.value(field), "on")
                self.assertIsNone(form.preview_request())
                form.command("left")
            form.command("down")
            self.assertEqual(form.field, "fps")
            for field in ("model_hud", "skinlayers3d", "firstperson", "animations", "texture", "dof", "night"):
                form.command("up")
                self.assertEqual(form.field, field)
            form.command("up")
            self.assertEqual(form.field, "preset")
            form.change("texture", 1)
            self.assertEqual(form.values["texture"], "rotrblocks3d")
            self.assertEqual(form.value("texture"), "optimum")
            form.change("texture", -1)
        form.command("right")
        self.assertEqual(form.values, custom)
        self.assertIsNone(form.command("activate"))
        self.assertTrue(form.terms)

    def test_texture_row_and_terms_follow_the_active_preset(self):
        form = GraphicsEdit(self.manager)
        form.command("down")
        form.command("right")
        self.navigate(form, "texture")
        self.assertEqual(list(form.choices["texture"]),
                         ["patrix", "optimum", "rotrblocks", "rotrblocks3d", "modernarch"])
        form.command("left")
        self.assertEqual(form.value("texture"), "modernarch")
        self.navigate(form, "preset", "up")
        form.command("right")
        self.navigate(form, "texture")
        form.command("left")
        form.command("left")
        self.navigate(form, "animations")
        self.assertIsNone(form.command("activate"))
        self.assertTrue(form.terms)
        self.assertEqual(form.field, "texture")
        self.assertIsNone(form.preview_request())
        form.command("back")
        self.assertFalse(form.terms)
        self.manager.set_graphics.assert_not_called()
        self.assertIsNone(form.command("activate"))
        self.assertEqual(form.command("activate"), "activate")
        self.assertEqual(form.values, dict(form.defaults, preset="ultra_realistic",
                                           realistic_texture="modernarch", ultra_realistic_texture="rotrblocks3d"))
        form.command("back")
        self.navigate(form, "preset", "up")
        form.command("left")
        self.navigate(form, "texture")
        self.assertEqual(form.value("texture"), "modernarch")
        self.assertEqual(form.command("activate"), "activate")
        form.command("update")
        self.assertEqual(form.values, form.defaults)
        self.assertEqual(form.value("texture"), "default")

    def test_realistic_previews_use_the_pack_without_changing_the_form(self):
        form = GraphicsEdit(self.manager)
        form.values.update(preset="realistic", texture="faithful", ultra_realistic_texture="modernarch")
        form.index = tuple(SETTINGS).index("texture")
        original = form.values.copy()
        form.command(KEYS["F2"])
        for value in form.choices["texture"]:
            request = form.preview_request()
            self.assertEqual(request.value, value)
            self.assertEqual(request.example, "patrix_blocks" if value == "patrix" else value)
            self.assertIn(request.example, captures._GALLERIES)
            form.command("right")
        self.assertEqual(form.preview, "patrix")
        form.command("back")
        self.navigate(form, "preset", "up")
        form.command("pack")
        form.command("right")
        self.assertEqual(form.preview_request().example, "reference")
        self.assertIn("modernarch", form.preview_request().slot)
        form.command("back")
        self.assertEqual(form.values, original)
        self.assertFalse(form.terms)
        self.manager.set_graphics.assert_not_called()

    def test_mob_switch_appears_only_with_alternative_realistic_textures(self):
        form = GraphicsEdit(self.manager)
        self.assertFalse(form.visible("patrix_mobs"))
        form.command("down")
        form.command("right")
        self.navigate(form, "texture")
        self.assertFalse(form.visible("patrix_mobs"))
        form.command("right")
        self.assertTrue(form.visible("patrix_mobs"))
        self.assertEqual(form.preview_request().example, "optimum")
        form.command("down")
        self.assertEqual(form.field, "patrix_mobs")
        form.values["patrix_mobs"] = "off"
        form.command("right")
        self.assertEqual(form.preview_request().example, "patrix")
        form.command("pack")
        form.command("right")
        self.assertEqual(form.preview_request().example, "optimum")
        form.command("back")
        self.assertEqual(form.value("patrix_mobs"), "on")
        form.command("update")
        self.assertTrue(form.visible(form.field))
        self.assertEqual(form.values, form.defaults)
        self.assertFalse(form.visible("patrix_mobs"))

    def test_preview_controls_never_change_or_apply_the_form(self):
        form = GraphicsEdit(self.manager)
        form.command("down")
        form.command("right")
        edited = form.values.copy()
        for open_key, close_key in ((PAD["x"], PAD["a"]), (KEYS["F2"], KEYS["Escape"]),
                                    (PAD["x"], KEYS["Return"])):
            form.command(open_key)
            self.assertEqual(form.preview, "realistic")
            form.command("right")
            self.assertEqual(form.preview, "ultra_realistic")
            form.command("right")
            self.assertEqual(form.preview, "custom")
            form.command("left")
            form.command("update")
            self.assertEqual(form.preview, "ultra_realistic")
            self.assertIsNone(form.command(close_key))
            self.assertIsNone(form.preview)
            self.assertEqual(form.values, edited)
            self.assertEqual(form.field, "preset")
        self.manager.set_graphics.assert_not_called()

    def test_preview_steps_through_current_field_and_preserves_pending_choices(self):
        form = GraphicsEdit(self.manager)
        form.values.update(engine="omega", shader="unbound", texture="staytrue")
        for field in SETTINGS:
            form.index = tuple(SETTINGS).index(field)
            saved = form.values.copy()
            form.command(KEYS["F2"])
            if field in graphismes.PLAYER_EFFECTS:
                self.assertEqual(form.effect_player, 0)
                self.assertIsNone(form.preview_request())
                form.command("back")
                self.assertEqual(form.values, saved)
                continue
            if field not in ("shader", "texture", "quality", "distance", "preset"):
                self.assertIsNone(form.preview)
                self.assertIsNone(form.preview_request())
                continue
            seen = set()
            for _ in form.choices[field]:
                view = form.preview_request()
                self.assertEqual(view.field, field)
                self.assertEqual(view.value, form.preview)
                if field in ("quality", "distance"):
                    self.assertEqual(view.example, "chart")
                    selected = [n for _, n, active in apercus.chart_rows(view) if active]
                    self.assertEqual(len(selected), int(view.value != "default"))
                else:
                    self.assertNotIn(view.example, seen)
                    seen.add(view.example)
                form.command("right")
            self.assertEqual(form.preview, saved[field])
            form.command("back")
            self.assertEqual(form.values, saved)
            self.assertFalse(form.terms)
        self.manager.set_graphics.assert_not_called()

    def test_field_sources_and_quality_chart_follow_real_options(self):
        form = GraphicsEdit(self.manager)
        form.index = tuple(SETTINGS).index("quality")
        form.command("pack")
        self.assertIsNone(form.preview)
        form.change("shader", 1)
        self.assertEqual([row[1] for row in apercus.chart_rows(form.preview_request())], [96, 128, 192, 224])
        self.assertEqual(captures.request("preset", form.values).example, "reimagined")
        form.change("shader", -1)
        form.change("texture", -1)
        self.assertEqual(captures.request("preset", form.values).example, "modernarch")
        self.assertEqual(len({entry[0] for entry in captures._GALLERIES.values()}), len(captures._GALLERIES))
        self.assertEqual(set(captures._GALLERIES), set(apercus.NAMES) | {"derivative", "patrix", "rotrblocks", "rotrblocks3d"})

    def test_preview_fetch_stale_result_and_retry(self):
        view = apercus.Gallery.__new__(apercus.Gallery)
        view.source = view.preset = None
        view.charts = []
        view.busy = view.closed = False
        view.manager, view._display, view.title = self.manager, Mock(), Mock()
        view.glib = SimpleNamespace(idle_add=lambda callback, *args: callback(*args))
        view.pix = Mock()
        view.screen = SimpleNamespace(width=1280, height=720)
        with patch("apercus.threading.Thread") as thread, patch("captures.fetch") as download, \
                patch("captures.preview", return_value=(None, "")) as local:
            view.select("custom", "Personnalisé")
            view.select("realistic", "Réaliste")
            view.select("ultra_realistic", "Ultra réaliste")
            self.assertEqual(thread.call_count, 1)
            download.side_effect = OSError("offline")
            view._load("custom")
            download.assert_not_called()
            self.assertEqual(thread.call_count, 2)
            self.assertEqual(thread.call_args.kwargs["args"], ("ultra_realistic",))
            view._load("ultra_realistic")
            view._display.assert_called_with(None, "Aperçu indisponible")
            view.select("ultra_realistic", "Ultra réaliste", retry=True)
            self.assertEqual(thread.call_count, 3)
            local.return_value = (Path("capture.png"), "local")
            view._load("ultra_realistic")
            view._display.assert_called_with(view.pix.Pixbuf.new_from_file_at_scale.return_value,
                                             apercus.CAPTIONS["local"])
            self.assertEqual(download.call_count, 1)
            latest = captures.View("texture", "modernarch", "modernarch")
            view.select(latest, "ModernArch")
            view.select(None, "")
            view._ready(latest, Mock(), "ModernArch")
            view._display.assert_called_with(None, "")
            self.assertFalse(view.busy)
            self.assertEqual(thread.call_count, 4)

    def test_preset_and_preview_translation_coverage(self):
        for lang in ("en", "de", "es", "it"):
            t = langues.Text(lang)
            for label in (*apercus.CAPTIONS.values(), "Aperçu", "Chargement de l’aperçu…",
                          "Aperçu indisponible", *dict(graphismes.choices("classic")["preset"]).values(),
                          *dict(graphismes.choices("classic")["night"]).values(),
                          *dict(graphismes.choices("classic")["dof"]).values()):
                self.assertIn(label, t.lookup)

    def test_unreadable_or_stale_settings_can_be_reset(self):
        for state in (ValueError("illisible"), OSError("disque"), None, {"engine": "inconnu"}):
            self.manager.graphics.side_effect = [state]
            form = GraphicsEdit(self.manager)
            self.assertIsNone(form.saved)
            form.change("texture", -1)
            form.command("update")
            self.assertEqual(form.values, graphismes.defaults("classic"))
            self.assertEqual(form.command(KEYS["Return"]), "activate")

    def test_stick_clicks_with_real_v5_decoder_held_keys_and_hotkey(self):
        path = Path(__file__).resolve().parents[1] / "entrees-manette-v5.py"
        spec = importlib.util.spec_from_file_location("helper", path)
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        codes = SimpleNamespace(EV_KEY=1, EV_ABS=3, EV_SYN=0, SYN_DROPPED=3, BTN_EAST=305,
                                BTN_X=307, BTN_Y=308, BTN_TL=310, BTN_TR=311, BTN_SELECT=314,
                                BTN_THUMBL=317, BTN_THUMBR=318)
        device = Mock()
        device.active_keys.return_value = [317]
        pad = helper.Controller(device, {"hotkey": ("button", 316, 1)}, codes, mouse=True)
        configure_pad(pad, codes)

        def events(*keys):
            device.read.side_effect = [[SimpleNamespace(type=1, code=abs(k), value=int(k > 0)) for k in keys],
                                       BlockingIOError]
            return pad_actions(pad, 1.0)

        self.assertEqual(events(317, -317), [])
        self.assertEqual(events(317), ["graphics"])
        self.assertEqual(events(317), [])
        self.assertEqual(events(-317, 318), ["graphics"])
        self.assertEqual(events(-318, 311, -311), ["pack"])
        self.assertEqual(events(316, 317), [])
        self.assertEqual(events(-317, -316), [])
        pad.mapping["hotkey"] = pad.mapping["l3"]
        configure_pad(pad, codes)
        self.assertEqual(events(317), [])
        self.assertEqual(events(-317), [])
        self.assertEqual(events(318), ["graphics"])
