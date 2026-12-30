"""Lecture des vignettes dans la grille, sans site distant ni écran."""
import base64
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import catalogue_port
import vestiaire_ui as ui
import ysm_collection
import ysm_portraits as portraits


class Portraits(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))

    def test_four_legacy_fallbacks_and_no_download_for_installed_portraits(self):
        self.assertIn("ysm_portraits.py", catalogue_port.FILES)
        grid = ui.ModelGrid(dict(items=list(ysm_collection.panel()), portrait_root=self.root,
                                 selected=["bonus-wukong", "", "", ""]))
        self.assertTrue(set(portraits.FRONTS) <= set(grid.items))
        panel = ui.Panel.__new__(ui.Panel)
        with patch.object(ui.threading, "Thread") as thread:
            for model in ysm_collection.MODELS:
                self.assertTrue(grid.items[model]["preview"].is_file())
                panel._request_portrait(grid, model)
            thread.assert_not_called()
        self.assertFalse(grid.requested)
        self.assertEqual(set(portraits.FRONTS), set(ui._EMBLEMS))
        with patch.object(portraits, "HTTPSConnection") as https:
            conn = https.return_value
            response = conn.getresponse.return_value.__enter__.return_value
            response.status = 200
            response.headers.get_content_type.return_value = "image/webp"
            response.read.return_value = b"content"
            response.length = 0
            for key, model in portraits.FRONTS.items():
                with self.subTest(key=key):
                    self.assertRegex(model, "^m[a-f0-9]{8}$")
                    self.assertEqual(portraits._download(model), b"content")
                    self.assertEqual(https.call_args.args[0], "ysm.9minecraft.net")
                    self.assertEqual(conn.request.call_args.args, ("GET", f"/img/m/{model}/front.webp"))
                    response.read.assert_called_with(portraits.LIMIT + 1)
            for status, mime, body in [(302, "image/webp", b"x"), (200, "text/html", b"page"),
                                       (200, "image/webp", b"x" * (portraits.LIMIT + 1))]:
                response.status = status
                response.headers.get_content_type.return_value = mime
                response.read.return_value = body
                with self.assertRaises(ValueError):
                    portraits._download("m54df33fa")
            self.assertEqual(conn.close.call_count, 7)

    def test_on_demand_once_and_stale_callbacks(self):
        panel = ui.Panel.__new__(ui.Panel)
        panel.widget = Mock()
        panel._refresh_models = Mock()
        callbacks = []
        panel.idle_add = lambda *args: callbacks.append(args)
        def new_grid():
            items = list(ysm_collection.panel())
            for item in items:
                if item["id"] in portraits.FRONTS:
                    item["preview"] = None  # Installation ancienne ou incomplète.
            return ui.ModelGrid(dict(items=items, portrait_root=self.root,
                                     selected=["bonus-wukong", "", "", ""]))
        grid = new_grid()
        panel.form = Mock(avatars=grid, on_avatars=True)
        grid.toggle_ysm()
        original = grid.selected.copy()
        path = self.root / "wukong.png"
        with patch.object(ui.threading, "Thread") as thread, patch.object(portraits, "load", return_value=path):
            panel._request_portrait(grid, "bonus-mame")
            thread.assert_not_called()
            for _ in range(3):
                panel._request_portrait(grid, "bonus-wukong")
            thread.assert_called_once()
            thread.call_args.kwargs["target"]()
            grid.move("page_up")
            done, result = callbacks.pop()
            self.assertFalse(done(result))
            panel._refresh_models.assert_not_called()
            self.assertEqual(grid.items["bonus-wukong"]["preview"], path)
            self.assertEqual(grid.selected, original)
            panel._request_portrait(grid, "bonus-escanor")
            thread.call_args.kwargs["target"]()
            done, result = callbacks.pop()
            self.assertFalse(done(result))
            panel._refresh_models.assert_called_once()
            panel.form.avatars = new_grid()
            self.assertFalse(done(result))
            self.assertIsNone(panel.form.avatars.items["bonus-escanor"]["preview"])
            panel._refresh_models.assert_called_once()

    def test_webp_to_cache_offline_repair_and_fallback(self):
        try:
            import gi
            gi.require_version("GdkPixbuf", "2.0")
        except (ValueError, ImportError):
            self.skipTest("GdkPixbuf absent")
        # Rectangle rouge 6 × 8 WebP sans perte.
        data = base64.b64decode("UklGRhwAAABXRUJQVlA4TA8AAAAvBcABAAcQ9Y/+ByKi/wEA")
        key = "bonus-teio"
        with patch.object(portraits, "_download", return_value=data) as get:
            result = portraits.load(self.root, key)
            self.assertTrue(result.is_file())
            self.assertEqual(result.name, "mad9bbb74.png")
            for size in (96, 192):
                pix = ui._read_model(result, size)
                self.assertEqual((pix.get_width(), pix.get_height()), (size * 3 // 4, size))
            self.assertEqual(portraits.load(self.root, key), result)
            get.assert_called_once()
            png = result.read_bytes()
            result.write_bytes(b"partial")
            self.assertEqual(portraits.load(self.root, key), result)
            self.assertEqual(get.call_count, 2)
            result.unlink()
            get.return_value = png
            self.assertEqual(portraits.load(self.root, key), result)
            result.unlink()
            get.side_effect = [OSError(), b"html", data[:16], b"\x89PNG\r\n\x1a\n"]
            for _ in range(4):
                self.assertIsNone(portraits.load(self.root, key))
                self.assertFalse(result.exists())
            result.symlink_to(self.root / "outside")
            get.reset_mock()
            self.assertIsNone(portraits.load(self.root, key))
            get.assert_not_called()
            self.assertFalse(result.exists())
