import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import aventures


class AventuresTests(unittest.TestCase):
    def test_bad_identifier_never_truncates(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "existing.zip"
            dest.write_bytes(b"untouched")
            with self.assertRaises(ValueError):
                aventures.build("../phare", dest)
            self.assertEqual(dest.read_bytes(), b"untouched")

    def test_stable_archives_and_separate_namespaces(self):
        stories = aventures.campaigns()
        self.assertEqual({story["id"] for story in stories}, {"phare", "moisson"})
        seen = set()
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "story.zip"
            for story in stories:
                with self.subTest(story=story["id"]):
                    aventures.build(story["id"], dest)
                    original = dest.read_bytes()
                    aventures.build(story["id"], dest)
                    self.assertEqual(dest.read_bytes(), original)
                    with ZipFile(dest) as pack:
                        self.assertIsNone(pack.testzip())
                        manifest = json.loads(pack.read("pack.mcmeta"))["pack"]
                        self.assertEqual(manifest["min_format"], [121, 0])
                        self.assertEqual(manifest["max_format"], [121, 0])
                        self.assertEqual(manifest["description"], story["title"])
                        content = set(pack.namelist()) - {"pack.mcmeta"}
                        self.assertEqual(len(content), 14)
                        self.assertFalse(seen & content)
                        seen.update(content)

    def test_order_and_private_rewards(self):
        with TemporaryDirectory() as folder:
            for story in aventures.campaigns():
                identifier = story["id"]
                dest = Path(folder) / (identifier + ".zip")
                aventures.build(identifier, dest)
                namespace = "batocera_" + identifier
                prev = None
                xp = 0
                with self.subTest(story=identifier), ZipFile(dest) as pack:
                    for i in range(7):
                        path = f"data/{namespace}/advancement/etape_{i}.json"
                        node = json.loads(pack.read(path))
                        goal = node["criteria"]["objectif"]
                        self.assertEqual(node.get("parent"), prev)
                        self.assertEqual("background" in node["display"], i == 0)
                        self.assertFalse(node["display"]["announce_to_chat"])
                        if not i:
                            self.assertEqual(goal["trigger"], "minecraft:tick")
                        else:
                            conditions = goal["conditions"]
                            player = conditions["player"]
                            self.assertEqual(player["type"], "minecraft:entity_properties")
                            self.assertEqual(player["entity"], "this")
                            checks = player["predicate"]["minecraft:type_specific/player"]
                            self.assertEqual(checks["advancements"], {prev: True})
                            self.assertIn(node["display"]["description"]["text"], messages)
                            xp += node["rewards"]["experience"]
                            if goal["trigger"] == "minecraft:placed_block":
                                self.assertEqual(conditions["location"]["type"], "minecraft:match_block")
                                self.assertIn(conditions["location"]["blocks"],
                                              ("minecraft:wheat", "minecraft:lantern", "minecraft:cake"))
                            else:
                                self.assertEqual(goal["trigger"], "minecraft:inventory_changed")
                                self.assertEqual(conditions["items"], [{"items": node["display"]["icon"]["id"]}])
                        prev = f"{namespace}:etape_{i}"
                        self.assertEqual(node["rewards"]["function"], prev)
                        source = pack.read(f"data/{namespace}/function/etape_{i}.mcfunction").decode()
                        messages = ""
                        for line in source.splitlines():
                            self.assertTrue(line.startswith("tellraw @s "))
                            messages += json.loads(line.removeprefix("tellraw @s "))["text"]
                    self.assertIn("Aventure terminée", messages)
                    self.assertEqual(xp, 150)
