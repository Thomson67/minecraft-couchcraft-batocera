"""Les bonus font partie du port et n'exigent ni ZIP personnel ni serveur."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import catalogue_port
import catalogue_ui
import modeles_3d as models
import test_modeles_3d
from test_vestiaire_3d_ui import wardrobe
import vestiaire_ui as ui
import wine_fox
import ysm_collection as ysm


class Collection(unittest.TestCase):
    def test_installed_files_credits_previews_and_content(self):
        self.assertTrue(set(ysm.FILES) <= set(catalogue_port.FILES))
        self.assertEqual(len(ysm.MODELS), 30)
        self.assertTrue(set(ysm.RETIRED).isdisjoint(ysm.MODELS))
        self.assertEqual(len({m.digest for m in ysm.MODELS.values()}), len(ysm.MODELS))
        credits = (ysm.ROOT / "CREDITS.md").read_text()
        self.assertEqual({p.name for p in ysm.ROOT.iterdir()}, {Path(f).name for f in ysm.FILES[1:]})
        for item in ysm.panel():
            key = item["id"]
            spec = ysm.MODELS[key]
            self.assertIn(spec.file, credits)
            suffix, data = ysm.pack(key)
            self.assertLessEqual(len(data), models.LIMIT)
            self.assertEqual(sha256(data).hexdigest(), spec.digest)
            self.assertEqual(item["preview"], (ysm.ROOT / spec.file).with_suffix(".png"))
            self.assertTrue(item["preview"].read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
            if suffix == ".ysm":
                self.assertTrue(data.startswith(b"\xef\xbb\xbfYSGP"))
                license_name = "CC4.0 BY-NC-SA" if key == "bonus-mubai" else spec.license.replace("CC0", "CC 0")
                self.assertIn(b"<license> " + license_name.encode(), data[:2048])
                self.assertIn(b"<arm-model>", data[:8192])
                continue
            self.assertEqual(suffix, ".zip")
            with ZipFile(BytesIO(data)) as archive:
                self.assertIsNone(archive.testzip())
                doc = json.loads(archive.read("ysm.json"))
                self.assertEqual(doc["spec"], 2)
                player = doc["files"]["player"]
                paths = list(player["model"].values()) + list(player["animation"].values())
                textures = [t if isinstance(t, str) else t["uv"] for t in player["texture"]]
                self.assertIn(doc["properties"]["default_texture"], {Path(t).stem for t in textures})
                self.assertTrue(set(paths + textures) <= set(archive.namelist()))
                notices = {"ATTRIBUTION.md", "CREDITS.md", "RESOURCE_NOTES.md", "NOTICE.txt",
                           "LICENSE", "LICENSE-CC-BY-NC-SA-4.0.txt", "licenses/THIRD-PARTY.txt",
                           "licenses/YSM-Utils-Plugins/LICENSE"}
                self.assertTrue(all((Path(n).suffix in (".json", ".png", ".jpg", ".molang") or n in notices)
                                    and not n.startswith("/") and ".." not in n.split("/") and "\\" not in n
                                    for n in archive.namelist()))
                self.assertNotIn("sounds", doc["files"])
                self.assertIn("arm", player["model"])
                if key == "bonus-anan":
                    self.assertIn("licenses/THIRD-PARTY.txt", archive.namelist())
                    self.assertIn("licenses/YSM-Utils-Plugins/LICENSE", archive.namelist())
                if key in ("bonus-fox-white", "bonus-fox-black"):
                    self.assertIn("TAISHO_FLIGHT_CREDITS.json", archive.namelist())
                    self.assertIn("CREDITS.md", archive.namelist())

    def test_full_body_images_are_centered_with_transparent_margins(self):
        try:
            import gi
            gi.require_version("GdkPixbuf", "2.0")
        except (ValueError, ImportError):
            self.skipTest("GdkPixbuf absent")
        images = [item["preview"] for item in ysm.panel()]
        images += [ysm.ROOT.parent / (key + ".png") for key in models.BUILTINS]
        self.assertEqual(len(set(sha256(p.read_bytes()).digest() for p in images)), len(images))
        for path in images:
            with self.subTest(path=path.name):
                pix = ui._read_model(path, 320)
                self.assertEqual((pix.get_width(), pix.get_height()), (320, 320))
                self.assertTrue(pix.get_has_alpha())
                alpha = pix.get_pixels()[3::4]
                indexes = [i for i, a in enumerate(alpha) if a > 128]
                self.assertGreater(len(indexes), 1000)
                axes = ([i % 320 for i in indexes], [i // 320 for i in indexes])
                for coords in axes:
                    self.assertGreaterEqual(min(coords), 8)
                    self.assertLess(max(coords), 312)
                    self.assertLess(abs(min(coords) + max(coords) - 319), 12)
                self.assertGreater(max(max(c)-min(c) for c in axes), 280)

    def test_images_without_a_display(self):
        try:
            import gi
            gi.require_version("GdkPixbuf", "2.0")
        except (ValueError, ImportError):
            self.skipTest("GdkPixbuf absent")
        for item in ysm.panel():
            pix = ui._read_model(item["preview"], 96) if item["preview"] else ui._emblem(item["id"], 96)
            self.assertIsNotNone(pix, item["name"])
            self.assertEqual((pix.get_width(), pix.get_height()), (96, 96))

    def test_gamepad_filter_and_return_with_and_without_wine_fox(self):
        for cached in (True, False):
            data = wardrobe()
            panel = data["modeles_3d"]
            panel["selected"] = ["m1", "bonus-wukong", "", "bonus-reme"]
            panel["items"].append(dict(id=wine_fox.ACTION, name="Wine Fox", preview=None))
            if cached:
                panel["items"].extend(wine_fox._items())
            panel["items"].extend(ysm.panel())
            form = ui.Selection(data)
            grid = form.avatars
            form.command("avatars")
            count = grid.count
            form.command(catalogue_ui.PAD["r3"])
            self.assertEqual((grid.keys, grid.pages, grid.count), (tuple(ysm.MODELS), 5, 30))
            for _ in range(grid.pages - 1):
                grid.move("page_down")
            self.assertEqual(grid.visible, tuple(ysm.MODELS)[-6:])
            form.command("tile:6")  # Hors de la grille de six cases.
            self.assertEqual(grid.selected, panel["selected"])
            grid.move("page_down")
            self.assertEqual(grid.cursor, 0)
            self.assertEqual(grid.selected[0], "m1")
            form.command("activate")
            form.command("pack")
            self.assertEqual(grid.keys[grid.cursor], "bonus-wukong")
            self.assertEqual(grid.page, 1)
            self.assertEqual(grid.selected[1], "bonus-wukong")
            form.command("tile:2")
            form.command("pack")
            self.assertEqual(grid.cursor, 0)
            form.command("tile:2")
            form.command("back")
            self.assertTrue(form.on_avatars)
            self.assertEqual(grid.count, count)
            self.assertEqual(grid.keys[grid.cursor], "bonus-reme")
            self.assertEqual(grid.selected, ["bonus-knight", "bonus-teio", "bonus-reme", "bonus-reme"])
            form.command(catalogue_ui.KEYS["F6"])
            self.assertEqual(form.command("play"), "apply")
            form.command("update")
            self.assertFalse(grid.ysm_only)
            self.assertEqual(grid.selected, [""] * 4)
            self.assertEqual(grid.cursor, 0)


class Sessions(unittest.TestCase):
    def setUp(self):
        self.base = test_modeles_3d.ModelSessions("runTest")
        self.base.setUp()
        self.addCleanup(self.base.doCleanups)

    def test_retired_models_in_existing_wardrobe_only_reset_affected_slots(self):
        base = self.base
        base.c.install("anaglyph", lambda msg: None)
        base.save(["mage", "bonus-silver", "", ""])
        path = base.wardrobe.common / ".actif/manifest.json"
        previous = json.loads(path.read_text())
        previous["modeles_3d"] = ["bonus-water", "bonus-silver", "bonus-catdad", "mage"]
        path.write_text(json.dumps(previous))
        expected = ["", "bonus-silver", "", "mage"]
        for mode in ("classic", "anaglyph"):
            panel = models.panel(base.c, base.wardrobe.current(mode))
            self.assertEqual(panel["selected"], expected)
            session = Path(base.f.launch_env(mode)["COUCHCRAFT_MODELS_ROOT"])
            slots = (session / "slots.txt").read_text().splitlines()
            self.assertEqual(slots[::2], ["", ""])
            self.assertEqual(slots[1], "cc_" + ysm.MODELS["bonus-silver"].digest + ".zip")
            self.assertTrue(slots[3])
        self.assertEqual(json.loads(path.read_text()), previous)
        base.wardrobe.save("classic", dict(enabled=False, choices={}), lambda msg: None)
        self.assertEqual(base.wardrobe.current("classic")["modeles_3d"], expected)

    def test_only_retired_models_need_no_3d_mod(self):
        base = self.base
        base.save(["bonus-catdad", "", "", "bonus-water"])
        self.assertNotIn("modeles_3d", base.wardrobe.current("classic"))
        self.assertNotIn("COUCHCRAFT_MODELS_ROOT", base.f.launch_env("classic"))
        base.prepare.assert_not_called()

    def test_all_models_four_views_classic_and_campaign(self):
        base = self.base
        base.c.install("anaglyph", lambda msg: None)
        keys = list(ysm.MODELS)
        rows = [(keys + keys[:3])[i:i+4] for i in range(0, len(keys), 4)]
        rows.append([keys[-1], keys[0], keys[-1], keys[3]])
        for slots in rows:
            base.save(slots)
            for mode in ("classic", "anaglyph"):
                folder = Path(base.f.launch_env(mode)["COUCHCRAFT_MODELS_ROOT"])
                names = (folder / "slots.txt").read_text().splitlines()
                self.assertEqual(len(names), 4)
                self.assertEqual(set(p.name for p in folder.iterdir()), set(names) | {"slots.txt"})
                for key, name in zip(slots, names):
                    suffix, data = ysm.pack(key)
                    self.assertEqual(name, "cc_" + ysm.MODELS[key].digest + suffix)
                    self.assertEqual((folder / name).read_bytes(), data)
                self.assertEqual(base.wardrobe.current(mode)["modeles_3d"], slots)

    def test_invalid_bonus_does_not_replace_previous_choices(self):
        base = self.base
        base.save(["mage", "", "", ""])
        previous = base.wardrobe.current("classic")
        with TemporaryDirectory() as work, patch.object(ysm, "ROOT", Path(work)):
            broken = Path(work) / "nayto.zip"
            for bad in ("absent", "altered", "link"):
                if bad == "altered":
                    broken.write_bytes(b"corrupted")
                elif bad == "link":
                    broken.unlink()
                    broken.symlink_to(base.jar)
                with self.assertRaisesRegex(ValueError, "NaytoTime"):
                    base.save(["bonus-nayto", "", "", ""])
                self.assertEqual(previous, base.wardrobe.current("classic"))
        with self.assertRaises(ValueError):
            base.save(["bonus-../missing", "", "", ""])
