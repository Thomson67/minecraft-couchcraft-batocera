"""Contrôles structurels des commandes et des rôles des campagnes à quatre."""
from io import BytesIO
from itertools import product
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import narrations


def archive(key):
    data = BytesIO()
    narrations.build(key, data)
    return data.getvalue()


def functions(key):
    prefix = f"data/batocera_{key}/function/"
    with ZipFile(BytesIO(archive(key))) as pack:
        return {name[len(prefix):-len(".mcfunction")]: pack.read(name).decode().splitlines()
                for name in pack.namelist() if name.startswith(prefix)}


class NarrationsTests(unittest.TestCase):
    def test_profile_metadata_and_unknown_id(self):
        rows = narrations.campaigns()
        self.assertEqual({row["id"] for row in rows}, {"minuit", "boussole"})
        for row in rows:
            self.assertTrue(all(isinstance(value, str) and value for value in row.values()))
            self.assertIn("exactement quatre", row["limits"])
            self.assertIn("estimation", row["duration"])
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "existing.zip"
            dest.write_bytes(b"untouched")
            with self.assertRaises(ValueError):
                narrations.build("../minuit", dest)
            self.assertEqual(dest.read_bytes(), b"untouched")

    def test_stable_archives_references_and_messages(self):
        for key, story in narrations.STORIES.items():
            ns = f"batocera_{key}"
            data = archive(key)
            self.assertEqual(data, archive(key))
            with ZipFile(BytesIO(data)) as pack:
                self.assertIsNone(pack.testzip())
                meta = json.loads(pack.read("pack.mcmeta"))["pack"]
                self.assertEqual(meta["description"], story.title)
                self.assertEqual(meta["min_format"], [121, 0])
                self.assertEqual(meta["max_format"], [121, 0])
                tag = json.loads(pack.read("data/minecraft/tags/function/load.json"))
                self.assertEqual(tag, {"values": [ns + ":load"]})
                self.assertFalse(any("tick.json" in name for name in pack.namelist()))
            scripts = functions(key)
            for commands in scripts.values():
                for line in commands:
                    self.assertNotRegex(line, r"\b(clear|give|kill|summon|tp|replaceitem|playsound)\b")
                    if "function " in line:
                        name = line.split("function ")[1].split()[0]
                        self.assertTrue(name.startswith(ns + ":"))
                        self.assertIn(name.split(":")[1], scripts)
                    if "tellraw @a " in line:
                        self.assertIn("text", json.loads(line.split("tellraw @a ")[1]))
                    if "actionbar " in line:
                        json.loads(line.split("actionbar ")[1])
            self.assertIn(story.ending, "\n".join(scripts["announce"]))

    def test_world_state_pause_resume_and_single_advance(self):
        for key, story in narrations.STORIES.items():
            scripts = functions(key)
            score, ns = "bt4_" + key, "batocera_" + key
            # Recharger le monde conserve son chapitre. La boucle ne se duplique pas.
            init = [line for line in scripts["load"] if "set #chapter" in line]
            self.assertEqual(len(init), 1)
            self.assertIn(f"unless score #chapter {score} matches 1..7", init[0])
            schedule = f"schedule function {ns}:pulse 1s replace"
            self.assertIn(schedule, scripts["load"])
            self.assertTrue(scripts["pulse"][-1].endswith(schedule))
            self.assertIn(f"unless score #chapter {score} matches 7", scripts["pulse"][-1])
            self.assertIn(f"execute store result score #count {score} if entity @a[gamemode=!spectator]",
                          scripts["pulse"])
            self.assertIn(f"execute if score #count {score} matches 4 if score #chapter {score} "
                          f"matches 1..6 run function {ns}:play", scripts["pulse"])
            self.assertIn("distance=..8", scripts["play"][1])
            self.assertEqual(len(story.chapters), 6)
            order = [int(line.split("/")[1]) for line in scripts["play"] if "/check" in line]
            self.assertEqual(order, [6, 5, 4, 3, 2, 1])
            self.assertEqual(scripts["next"][0], f"scoreboard players add #chapter {score} 1")

    def test_four_distinct_roles_must_be_present_together(self):
        for key, story in narrations.STORIES.items():
            scripts = functions(key)
            score = "bt4_" + key
            for index, chapter in enumerate(story.chapters, 1):
                with self.subTest(key=key, chapter=index):
                    lines = scripts[f"chapter/{index}/check"]
                    self.assertIn(f"scoreboard players set #ready {score} 0", lines)
                    self.assertEqual(lines.count(f"scoreboard players set #found {score} 0"), 4)
                    self.assertEqual(lines.count(f"scoreboard players operation #ready {score} += #found {score}"), 4)
                    self.assertIn(f"if score #ready {score} matches 4 run function batocera_{key}:next", lines[-1])
                    goals = [line for line in lines if "if items entity" in line]
                    roles = []
                    for line in goals:
                        self.assertIn(f"if score #near {score} matches 4 as @a[gamemode=!spectator] at @s", line)
                        self.assertIn(chapter.location, line)
                        self.assertTrue(line.endswith(f"run scoreboard players set #found {score} 1"))
                        match = re.search(r"weapon.mainhand minecraft:(\w+)(?: if block ~ ~-1 ~ minecraft:(\w+))?", line)
                        roles.append(match.groups())
                    expected = list(zip(chapter.items, chapter.ground or (None,) * 4))
                    self.assertEqual(roles, expected)
                    # Vérifie les 256 répartitions possibles. Un doublon ne doit jamais
                    # remplacer une pièce manquante, même avec quatre bâtons identiques.
                    for hands in product(roles, repeat=4):
                        ready = sum(any(item == held and (floor is None or block == floor)
                                        for held, block in hands) for item, floor in roles)
                        self.assertEqual(ready == 4, len(set(hands)) == 4)
