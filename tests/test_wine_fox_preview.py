"""Vignettes synthétiques, sans Minecraft ni JAR de l'auteur."""
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock
from zipfile import ZipFile

import wine_fox_preview as preview


def cube(z, x):
    return {"origin": [-4, 0, z], "size": [8, 8, 1],
            "uv": {"north": {"uv": [x, 0], "uv_size": [1, 1]}}}


def geometry(cubes):
    return {"description": {"texture_width": 3, "texture_height": 1},
            "bones": [{"name": "UpperBody"},
                      {"name": "Head", "parent": "UpperBody", "pivot": [0, 0, 0], "cubes": cubes},
                      {"name": "Expression", "parent": "Head", "cubes": [cube(-4, 0)]}]}


def center(rgba):
    offset = 4 * (preview._SIZE // 2) * (preview._SIZE + 1)
    return rgba[offset:offset+4]


class WineFoxPreview(unittest.TestCase):
    def test_entire_rotated_body_fits_even_with_prop_and_background(self):
        red, green, blue = bytes.fromhex("ff0000ff"), bytes.fromhex("00ff00ff"), bytes.fromhex("0000ffff")
        texture = Mock()
        texture.get_width.return_value = 3
        texture.get_height.return_value = 1
        texture.get_rowstride.return_value = 12
        texture.get_pixels.return_value = red + green + blue
        for height in (18, 30, 48):
            with self.subTest(height=height):
                shape = geometry([dict(cube(-1, 0), origin=[-4, height, -1])])
                head = shape["bones"][1]
                head["pivot"] = [0, height, 0]
                head["rotation"] = [0, 0, 20]
                shape["bones"][0]["parent"] = "AllBody"
                shape["bones"].insert(0, {"name": "AllBody"})
                shape["bones"].extend([
                    {"name": "DownBody", "parent": "AllBody", "cubes": [cube(-1, 1)]},
                    {"name": "RightForeArm", "parent": "UpperBody",
                     "cubes": [dict(cube(-1, 2), origin=[-10, 9, -1])]},
                    {"name": "RightHand", "parent": "RightForeArm"},
                    {"name": "Weapon", "parent": "RightHand",
                     "cubes": [dict(cube(-1, 2), origin=[200, 200, -1])]},
                    {"name": "Background", "cubes": [dict(cube(-1, 0), origin=[-100, 0, -1])]},
                ])
                pixels = preview._paint(shape, texture)
                size = preview._SIZE
                visible = [(i % size, i // size) for i in range(size**2) if pixels[4*i+3]]
                xs, ys = zip(*visible)
                for axis in (xs, ys):
                    self.assertGreaterEqual(min(axis), preview._MARGIN)
                    self.assertLess(max(axis), size-preview._MARGIN)
                    self.assertAlmostEqual(min(axis)+max(axis)+1, size, delta=2)
                self.assertGreaterEqual(max(ys)-min(ys)+1, size-2*preview._MARGIN-2)
                self.assertEqual({pixels[i:i+4] for i in range(0, len(pixels), 4)},
                                 {red, green, blue, bytes(4)})

    def test_depth_and_transparent_overlay(self):
        red, green, clear = bytes.fromhex("ff0000ff"), bytes.fromhex("00ff00ff"), bytes(4)
        texture = Mock()
        texture.get_width.return_value = 3
        texture.get_height.return_value = 1
        texture.get_rowstride.return_value = 12
        texture.get_pixels.return_value = red + green + clear
        for cubes in [[cube(-2, 1), cube(-1, 0), cube(-3, 2)],
                      [cube(-3, 2), cube(-1, 0), cube(-2, 1)]]:
            rgba = preview._paint(geometry(cubes), texture)
            self.assertEqual(center(rgba), green)
            self.assertEqual(rgba[:4], clear)

    def test_mirrored_atlas_and_rotation_around_pivot(self):
        body = {"size": [4, 6, 2], "uv": [5, 1]}
        self.assertEqual(preview._uv(body)["north"], (7, 3, 4, 6))
        mirrored = preview._uv(dict(body, mirror=True))
        self.assertEqual(mirrored["north"], (11, 3, -4, 6))
        self.assertEqual(mirrored["west"], (7, 3, -2, 6))
        move = preview._rotate({"pivot": [2, 0, 0], "rotation": [0, 0, 90]},
                               lambda x, y, z: (x, y+5, z))
        self.assertEqual(move(3, 0, 0), (2, 4, 0))

    def test_portrait_from_ysm_without_display(self):
        try:
            import gi
            gi.require_version("GdkPixbuf", "2.0")
            from gi.repository import GdkPixbuf as Pix
        except (ImportError, ValueError):
            self.skipTest("GdkPixbuf absent")
        atlas = Pix.Pixbuf.new(Pix.Colorspace.RGB, False, 8, 3, 1)
        atlas.fill(0x8855eeff)
        prefix = "example/"
        with TemporaryDirectory() as temp, ZipFile(BytesIO(), "w") as archive:
            target = Path(temp) / "preview.png"
            player = {"model": {"main": "model.json"}, "texture": [{"uv": "portrait.png"}]}
            archive.writestr(prefix+"ysm.json", json.dumps({"files": {"player": player}}))
            model = {"minecraft:geometry": [geometry([cube(-2, 1)])]}
            archive.writestr(prefix+"model.json", json.dumps(model))
            archive.writestr(prefix+"portrait.png", atlas.save_to_bufferv("png", [], [])[1])
            preview.render(archive, prefix, target)
            image = Pix.Pixbuf.new_from_file(str(target))
            self.assertEqual((image.get_width(), image.get_height()), (preview._SIZE,)*2)
            self.assertEqual(center(image.get_pixels()), bytes.fromhex("8855eeff"))
