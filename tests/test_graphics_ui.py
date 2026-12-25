"""Édition des réglages et raccourcis du catalogue sans écran ni manette."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from catalogue_ui import GraphicsEdit, KEYS, PAD, Selection, configure_pad, graphics_summary, pad_actions
import graphismes


class GraphicsMenuTests(unittest.TestCase):
    def setUp(self):
        self.manager = Mock(graphics_choices=graphismes.choices, default_graphics=graphismes.defaults)
        self.manager.graphics.side_effect = graphismes.defaults

    def test_graphics_only_on_playable_entries_outside_pending_actions(self):
        for status in ("classic", "installed", "available", "waiting", "compose"):
            menu = (Selection([{"id": "end", "status": "waiting"}], "end", "imports")
                    if status == "waiting" else Selection([{"id": status, "status": status}]))
            expected = "graphics" if status in ("classic", "installed") else None
            for key in (KEYS["F6"], PAD["r3"], PAD["l3"]):
                self.assertEqual(menu.command(key), expected)
            self.assertEqual(menu.command("left"), "guide")
            menu.command("update")
            if status == "installed":
                self.assertIsNone(menu.command("graphics"))
            menu.busy = True
            self.assertIsNone(menu.command("graphics"))

    def test_graphics_summary_stays_on_the_selected_card(self):
        self.assertEqual(graphics_summary(self.manager, "classic"), "")
        self.manager.graphics.side_effect = lambda key: dict(graphismes.defaults(key), engine="omega",
            shader="reimagined", quality="medium", texture="staytrue", backend="opengl", distance="12")
        for label in ("Omega", "Reimagined", "Moyenne", "Stay True", "OpenGL", "12 chunks", "Expérimental"):
            self.assertIn(label, graphics_summary(self.manager, "classic"))

    def test_cancel_reset_and_confirm_do_not_edit_persisted_settings(self):
        saved = dict(graphismes.defaults("classic"), engine="omega", shader="unbound")
        self.manager.graphics.side_effect = lambda _: saved
        form = GraphicsEdit(self.manager, "classic")
        form.command("right")
        self.assertEqual(form.values["engine"], "classic")
        self.assertEqual(form.command(PAD["a"]), "return")
        self.assertEqual(saved["shader"], "unbound")
        form = GraphicsEdit(self.manager, "classic")
        for key in (PAD["y"], KEYS["F5"]):
            form.command(key)
            self.assertEqual(form.values, graphismes.defaults("classic"))
            form.command("left")
        self.assertEqual(form.command(PAD["b"]), "activate")
        self.assertEqual(saved["shader"], "unbound")
        self.assertEqual(form.defaults, graphismes.defaults("classic"))
        self.manager.set_graphics.assert_not_called()

    def test_keyboard_navigation_and_engine_dependencies(self):
        form = GraphicsEdit(self.manager, "classic")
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
        self.assertEqual(form.field, "backend")
        form.command(KEYS["Left"])
        self.assertEqual(form.values["backend"], "vulkan")
        self.assertEqual(form.values["engine"], "omega")
        form.change("shader", 1)
        form.command(KEYS["Down"])
        form.command(KEYS["Left"])
        self.assertEqual(form.values, dict(graphismes.defaults("classic"), backend="opengl"))
        graphismes.validate("classic", form.values)

    def test_profile_choices_and_locked_options(self):
        for profile in ("classic", "phare", "city", "rulezero"):
            form = GraphicsEdit(self.manager, profile)
            for field in form.choices:
                form.change(field, 1)
                graphismes.validate(profile, form.values)
            self.assertEqual(form.values["quality"], "high")
            self.assertEqual(form.values["distance"], "8")
            self.assertEqual(form.values["shader"], "off" if profile == "rulezero" else "reimagined")
            textures = {"classic": "vanilla", "phare": "faithful"}
            self.assertEqual(form.values["texture"], textures.get(profile, "default"))

    def test_unreadable_or_stale_settings_can_be_reset(self):
        for state in (ValueError("illisible"), OSError("disque"), None, {"engine": "inconnu"}):
            self.manager.graphics.side_effect = [state]
            form = GraphicsEdit(self.manager, "classic")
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
        self.assertEqual(events(-318, 311, -311), ["faithful"])
        self.assertEqual(events(316, 317), [])
        self.assertEqual(events(-317, -316), [])
        pad.mapping["hotkey"] = pad.mapping["l3"]
        configure_pad(pad, codes)
        self.assertEqual(events(317), [])
        self.assertEqual(events(-317), [])
        self.assertEqual(events(318), ["graphics"])
