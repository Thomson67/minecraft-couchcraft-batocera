"""Animations, préférences et durée de vie du lecteur sans serveur graphique."""
import struct
import unittest
from unittest.mock import Mock, patch

import accueil
import catalogue_ui
import paysage
import test_catalogue as fixtures


class Decor(unittest.TestCase):
    def test_sun_and_weights_loop(self):
        for season in range(4):
            dusk, night, weights = paysage.cycle(season * paysage.DAY)
            self.assertAlmostEqual(dusk + night, 0)
            self.assertEqual(weights[season], 1)
            self.assertEqual(sum(weights), 1)
            self.assertAlmostEqual(paysage.cycle((season + .25) * paysage.DAY)[1], 1)
            self.assertAlmostEqual(paysage.cycle((season + .75) * paysage.DAY)[0], 1)
        for t in (0, 12, 21, 33.25):
            for a, b in zip(paysage.cycle(t), paysage.cycle(t+4*paysage.DAY)):
                if isinstance(a, tuple):
                    for left, right in zip(a, b):
                        self.assertAlmostEqual(left, right)
                else:
                    self.assertAlmostEqual(a, b)

    def test_center_and_cover_for_tv_monitor_and_handheld(self):
        for w, h in ((1280,720), (1920,1080), (1280,800), (3440,1440), (1024,768)):
            scale, dx, dy = paysage.frame(w, h)
            self.assertAlmostEqual(dx + paysage.WIDTH*scale/2, w/2)
            self.assertAlmostEqual(dy + paysage.HEIGHT*scale/2, h/2)
            self.assertLessEqual(max(dx, dy), .001)

    def setUp(self):
        f = fixtures.Profiles()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.manager = f.c

    def test_disable_stops_rendering_and_persists(self):
        widget, glib = Mock(), Mock()
        widget.get_allocated_width.return_value = 1280
        glib.timeout_add.return_value = 42
        def create():
            return paysage.Scene(self.manager, widget, Mock(), Mock(), glib)
        scene = create()
        self.assertTrue(scene.enabled)
        scene.start()
        scene.start()
        glib.timeout_add.assert_called_once()
        scene.set_enabled(False)
        scene.stop()
        glib.source_remove.assert_called_once_with(42)
        again = create()
        self.assertFalse(again.enabled)
        again.start()
        glib.timeout_add.assert_called_once()
        again.set_enabled(True)
        self.assertTrue(create().enabled)
        again.stop()

    def test_shipped_layers_cover_every_season_without_svg(self):
        # Le PNG est aussi nécessaire aux utilisateurs qui mettent leur port à jour.
        self.assertIn("interface/" + paysage.ATLAS.name, accueil.FILES)
        png = paysage.ATLAS.read_bytes()
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        width, height, bits, color = struct.unpack(">IIBB", png[16:26])
        self.assertEqual((bits, color), (8, 6))  # RGBA
        self.assertGreaterEqual(width, len(paysage.SPRITES) * paysage.TILE)
        pix = Mock()
        pix.PixbufLoader.new_with_type.side_effect = AssertionError("Aucun lecteur SVG")
        sheet = pix.Pixbuf.new_from_file.return_value
        sheet.get_width.return_value, sheet.get_height.return_value = width, height
        sheet.get_has_alpha.return_value = True
        parts = [Mock() for _ in range(4 + len(paysage.SPRITES))]
        sheet.new_subpixbuf.side_effect = parts
        lake = paysage.Lake(pix, 1280, 720)
        for season in range(4):
            for phase in (.25, .75):
                lake.render((season + phase) * paysage.DAY)
        pix.Pixbuf.new_from_file.assert_called_once_with(str(paysage.ATLAS))
        for part in parts:
            self.assertTrue(part.composite.called)
        self.assertEqual(lake.base.copy.call_count, 8)

    def test_render_error_reported_and_toggle_retries(self):
        widget, gtk, glib = Mock(), Mock(), Mock()
        widget.get_allocated_width.return_value = 1280
        widget.get_allocated_height.return_value = 720
        glib.Error = RuntimeError
        glib.timeout_add.side_effect = [42, 43]
        scene = paysage.Scene(self.manager, widget, gtk, Mock(), glib)
        panel = Mock(t=lambda value: value)
        panel.toggles = {"music": Mock(), "animation": Mock()}
        scene.on_failure = lambda: accueil.Panel.set_toggles(panel, False, None if scene.failed else scene.enabled)
        scene.set_enabled(True)
        with patch("paysage.Lake", side_effect=RuntimeError("PNG")), patch("sys.stderr") as stderr:
            self.assertFalse(scene._tick())
            self.assertIn("Fond animé", str(stderr.write.call_args_list))
        self.assertTrue(scene.failed)
        self.assertIsNone(scene.timer)
        panel.toggles["animation"].set_text.assert_called_once_with("Indisponible")
        self.assertEqual(scene.path.read_bytes(), b"1\n")
        scene.start()
        self.assertIsNone(scene.timer)
        scene.set_enabled(False)
        scene.set_enabled(True)
        self.assertFalse(scene.failed)
        self.assertEqual(scene.timer, 43)
        with patch("paysage.Lake") as lake:
            self.assertTrue(scene._tick())
            scene.image.set_from_pixbuf.assert_called_once_with(lake.return_value.render.return_value)
        scene.stop()
        glib.source_remove.assert_called_once_with(43)

    def test_music_scope_language_change_play_and_failure(self):
        for failure in (False, True):
            with patch("catalogue_ui.musique.Player") as cls, patch("catalogue_ui._window") as window:
                window.side_effect = [catalogue_ui._RELOAD, RuntimeError() if failure else "classic"]
                if failure:
                    with self.assertRaises(RuntimeError):
                        catalogue_ui.run(self.manager, "")
                else:
                    self.assertEqual(catalogue_ui.run(self.manager, ""), "classic")
                cls.return_value.start.assert_called_once()
                cls.return_value.stop.assert_called_once()

    def test_toggles_preserve_selected_mode(self):
        nav = accueil.Navigation()
        nav.choose({"id":"phare", "status":"installed"})
        nav.command("settings")
        for key in ("animation", "music", "updates"):
            nav.command("up")
            for button in ("left", "right", "activate"):
                self.assertEqual(nav.command(button), key)
                self.assertEqual((nav.page, nav.active), ("settings", "phare"))

    def test_terms_cancel_change_or_accept(self):
        for pack in ("rotrblocks","rotrblocks3d"):
            form = catalogue_ui.GraphicsEdit(self.manager)
            before = self.manager.graphics()
            form.values["texture"] = pack
            self.assertIsNone(form.command("activate"))
            self.assertTrue(form.terms)
            self.assertIsNone(form.command("back"))
            self.assertFalse(form.terms)
            self.assertEqual(form.field, "texture")
            self.assertEqual(self.manager.graphics(), before)
            form.command("activate")
            self.assertEqual(form.command("activate"), "activate")
            form.apply(self.manager, fixtures.silent)
            self.assertEqual(self.manager.graphics()["texture"], pack)
            self.assertEqual(catalogue_ui.GraphicsEdit(self.manager).command("activate"), "activate")
