"""Contrôle hors jeu du format dossier YSM et du squelette attendu par BPM."""
import json
from pathlib import Path
import struct
import unittest


ROOT = Path(__file__).resolve().parents[1] / "modeles-3d"
SLUGS = ("chevalier", "rodeuse", "mage", "explorateur")


class Assets3DTests(unittest.TestCase):
    def assert_png(self, path, width, height):
        data = path.read_bytes()
        self.assertEqual(data[:16], b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
        self.assertEqual(struct.unpack(">IIBB", data[16:26]), (width, height, 8, 6))

    def test_manifests_and_previews(self):
        names = set()
        for slug in SLUGS:
            with self.subTest(slug=slug):
                folder = ROOT / slug
                meta = json.loads((folder / "ysm.json").read_text(encoding="utf-8"))
                self.assertEqual(meta["spec"], 2)
                names.add(meta["metadata"]["name"])
                player = meta["files"]["player"]
                self.assertEqual(player["model"], {"main": "models/main.json", "arm": "models/arm.json"})
                self.assertEqual(player["texture"], ["textures/default.png"])
                self.assertEqual(meta["properties"]["default_texture"], "default")
                self.assertEqual({p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()},
                                 {"ysm.json", *player["model"].values(), *player["texture"]})
                self.assert_png(folder / "textures/default.png", 128, 128)
                self.assert_png(ROOT / (slug+".png"), 320, 320)
        self.assertEqual(len(names), 4)

    def test_rig_animation_targets_and_uv_bounds(self):
        for slug in SLUGS:
            for name in ("main", "arm"):
                with self.subTest(slug=slug, name=name):
                    path = ROOT / slug / "models" / (name+".json")
                    geometry, = json.loads(path.read_text(encoding="utf-8"))["minecraft:geometry"]
                    desc = geometry["description"]
                    size = (desc["texture_width"], desc["texture_height"])
                    self.assertEqual(size, (128, 128))
                    bones = {}
                    for bone in geometry["bones"]:
                        self.assertNotIn(bone["name"], bones)
                        if "parent" in bone:
                            self.assertIn(bone["parent"], bones)
                        self.assertEqual(len(bone["pivot"]), 3)
                        bones[bone["name"]] = bone
                        for cube in bone.get("cubes", []):
                            self.assertTrue(all(d > 0 for d in cube["size"]))
                            self.assertEqual(set(cube["uv"]), {"north", "south", "west", "east", "up", "down"})
                            for face in cube["uv"].values():
                                for start, length, limit in zip(face["uv"], face["uv_size"], size):
                                    self.assertTrue(0 <= start < start+length <= limit)
                    if name == "main":
                        self.assertTrue({"Root", "Head", "AllBody", "UpBody", "DownBody", "AllHead"} <= bones.keys())
                    for side in ("Left", "Right"):
                        self.assertEqual(bones[side+"ForeArm"]["parent"], side+"Arm")
                        self.assertEqual(bones[side+"HandLocator"]["parent"], side+"Hand")
                        parts = ["Arm", "ForeArm", "Hand"]
                        if name == "main":
                            self.assertEqual(bones[side+"LowerLeg"]["parent"], side+"Leg")
                            parts.extend(["Leg", "LowerLeg", "Foot"])
                        for limb in parts:
                            self.assertTrue(bones[side+limb]["cubes"])
