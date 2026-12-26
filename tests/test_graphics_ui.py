"""Édition des réglages et raccourcis du catalogue sans écran ni manette."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from catalogue_ui import GraphicsEdit, KEYS, PAD, Selection, configure_pad, pad_actions
import accueil
import graphismes


class GraphicsMenuTests(unittest.TestCase):
    def setUp(self):
        self.manager = Mock(graphics_choices=graphismes.choices, default_graphics=graphismes.defaults)
        self.manager.graphics.side_effect = graphismes.defaults
        self.manager.direct_launch.return_value = False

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

    def test_special_modes_do_not_change_the_global_form(self):
        form = GraphicsEdit(self.manager)
        for field in form.choices:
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
