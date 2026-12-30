"""Assemblage des profils avec le vestiaire, sans Minecraft ni connexion."""
from pathlib import Path
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import bpm_install
import captures
import graphismes
import catalogue_port
import catalogue
import modeles_3d as m
import wine_fox
import ysm_collection
import test_realisme
from test_catalogue import archive, silent
from test_player_animations import mod_ids


class ModelSessions(unittest.TestCase):
    def setUp(self):
        graphics = test_realisme.Graphics("runTest")
        graphics.setUp()
        self.addCleanup(graphics.doCleanups)
        self.c, self.f = graphics.c, graphics.f
        self.choose = graphics.choose
        self.wardrobe = self.c.wardrobe
        self.jar = self.f.root / bpm_install.FILENAME
        self.jar.write_bytes(archive({"fabric.mod.json":{"id":"better_player_model", "version":"1.1.6"}}))
        self.prepare = self.enterContext(patch("bpm_install.prepare", return_value=self.jar))
        self.rows = list(m.BUILTINS)

    def save(self, rows):
        self.wardrobe.save("classic", dict(enabled=False, choices={}, modeles_3d=rows), silent)

    def test_preview_preference_survives_relaunch_and_only_affects_3d_sessions(self):
        self.choose("custom", fps="on")
        # Le réglage par défaut est absent des anciens fichiers global.json.
        path = self.c.render_root / "global.json"
        self.assertNotIn("model_hud", path.read_text())
        self.assertNotIn("COUCHCRAFT_MODEL_HUD", self.f.launch_env("classic"))
        self.save(["", "bonus-wukong", "", ""])
        self.assertEqual(self.f.launch_env("classic")["COUCHCRAFT_MODEL_HUD"], "off")
        self.c.install("anaglyph", silent)
        for value in ("on", "off"):
            self.choose("custom", model_hud=value)
            for mode in ("classic", "anaglyph"):
                env = self.f.launch_env(mode)
                self.assertEqual(env["COUCHCRAFT_MODEL_HUD"], value)
                self.assertEqual(self.c.graphics(mode)["fps"], "on")
        self.choose("custom", model_hud="on")
        self.save(list(m.EMPTY))
        self.assertNotIn("COUCHCRAFT_MODEL_HUD", self.f.launch_env("classic"))
        self.assertEqual(self.c.graphics()["model_hud"], "on")

    def test_four_for_classic_and_campaign(self):
        self.assertNotIn("COUCHCRAFT_MODELS_ROOT", self.f.launch_env("classic"))
        self.save(self.rows)
        self.f.download.assert_called_once()
        existing = self.wardrobe.current("classic")
        self.assertFalse(existing['enabled'])
        self.assertEqual(existing["modeles_3d"], self.rows)
        self.assertEqual(m.panel(self.c, existing)["selected"], self.rows)
        for key in ["classic", "anaglyph", "last-adventure", "twilightforest"]:
            with self.subTest(key=key):
                if key != "classic":
                    self.c.install(key, silent)
                env = self.f.launch_env(key)
                folder = Path(env["COUCHCRAFT_MODELS_ROOT"])
                mods = mod_ids(folder.parent / "mods")
                self.assertEqual(mods.count("fabric-api"), 1)
                self.assertEqual(mods.count("couchcraft_models"), 1)
                self.assertEqual(mods.count("better_player_model"), 1)
                self.assertNotIn("customskinloader", mods)
                self.assertIn(str(folder.parent / "mods"), env["_JAVA_OPTIONS"])
                slots = (folder / "slots.txt").read_text().splitlines()
                self.assertEqual(len(set(slots)), 4)
                for key3d, name in zip(self.rows, slots):
                    with ZipFile(folder / name) as pack:
                        self.assertEqual(set(pack.namelist()), set(m.MEMBERS))
                        self.assertIn(m.BUILTINS[key3d], pack.read("ysm.json").decode())
                self.assertFalse((self.c.storage / "config/better_player_model/custom").exists())
        self.save(list(m.EMPTY))
        self.assertNotIn("COUCHCRAFT_MODELS_ROOT", self.f.launch_env("classic"))
        self.assertNotIn("modeles_3d", self.wardrobe.current("classic"))
        self.assertNotIn("better_player_model", mod_ids(self.c.storage / "mods"))

    def test_session_effects_restore_and_omega(self):
        self.choose("realistic", firstperson="on", animations="smooth", skinlayers3d="on")
        original = self.c.graphics()
        self.save(["mage", "", "mage", ""])
        personal = ("firstperson", "skinlayers3d", "spa_packs", "better_player_model",
                    "couchcraft_motion", "couchcraft_animations", "couchcraft_relief")
        for mod in personal:
            (self.f.mod.parent / (mod + ".jar")).write_bytes(archive({"fabric.mod.json": {"id": mod}}))
        env = self.f.launch_env("classic")
        models = Path(env["COUCHCRAFT_MODELS_ROOT"])
        self.assertEqual(len(list(models.glob("*.zip"))), 1)
        slots = (models / "slots.txt").read_text().splitlines()
        self.assertEqual(slots[1::2], ["", ""])
        mods = mod_ids(models.parent / "mods")
        self.assertTrue({"couchcraft_omega","sodium","iris","fabric-api"} <= set(mods))
        for name in (*personal, "notenoughanimations"):
            self.assertEqual(mods.count(name), 1)
        self.assertNotIn("couchcraft_effects", mods)
        self.assertEqual((models.parent / "mods" / graphismes.MOTION_MOD).read_bytes(),
                         (catalogue_port.SOURCE / graphismes.MOTION_MOD).read_bytes())
        self.assertEqual((env["COUCHCRAFT_BODY_MASK"], env["COUCHCRAFT_LAYERS_MASK"]), ("1111","1111"))
        self.assertEqual(original, self.c.graphics())
        for mod in personal:
            path = self.f.mod.parent / (mod + ".jar")
            self.assertTrue(path.is_file())
            if mod != "couchcraft_motion":
                path.unlink()
        self.save(list(m.EMPTY))
        env = self.f.launch_env("classic")
        self.assertNotIn("COUCHCRAFT_MODELS_ROOT", env)
        mods = mod_ids(self.c.render_root / ".session/mods")
        self.assertTrue({"firstperson", "skinlayers3d", "spa_packs", "couchcraft_animations",
                         "couchcraft_relief"} <= set(mods))
        self.assertNotIn("couchcraft_motion", mods)
        self.assertEqual(original, self.c.graphics())

    def test_motion_for_four_models_only_with_smooth_and_atomic_switch(self):
        self.assertIn(graphismes.MOTION_MOD, catalogue_port.FILES)
        self.save(self.rows)
        self.c.install("city", silent)
        for animations in ("classic", "smooth", "classic"):
            self.choose("custom", animations=animations)
            for key in ("classic", "city"):
                with self.subTest(key=key, animations=animations):
                    env = self.f.launch_env(key)
                    folder = Path(env["COUCHCRAFT_MODELS_ROOT"]).parent / "mods"
                    ids = mod_ids(folder)
                    for mod in ("better_player_model", "couchcraft_models", "fabric-api"):
                        self.assertEqual(ids.count(mod), 1)
                    for mod in ("spa_packs", "couchcraft_animations", "couchcraft_motion"):
                        self.assertEqual(ids.count(mod), int(animations == "smooth"))
                    self.assertNotIn("couchcraft_relief", ids)
                    if animations == "smooth":
                        previous = folder.resolve()
                        with patch.object(graphismes, "MOTION_HASH", "0" * 64), self.assertRaisesRegex(ValueError, "Empreinte"):
                            self.f.launch_env(key)
                        self.assertEqual(folder.resolve(), previous)
        self.assertNotIn("couchcraft_motion", mod_ids(self.c.profile("city") / ".actif/mods"))

    def test_conflicting_animation_mod_leaves_native_model_session_intact(self):
        self.save(["", "", "", "mage"])
        manual = self.f.mod.parent / "custom.jar"
        data = archive({"fabric.mod.json": {"id": "smoothplayeranimations"}})
        manual.write_bytes(data)
        folder = Path(self.f.launch_env("classic")["COUCHCRAFT_MODELS_ROOT"]).parent / "mods"
        previous = folder.resolve()
        self.assertIn("couchcraft_models", mod_ids(folder))
        self.assertNotIn("smoothplayeranimations", mod_ids(folder))
        self.choose("custom", animations="smooth")
        with self.assertRaisesRegex(ValueError, "custom.jar incompatible avec Smooth Player Animations"):
            self.f.launch_env("classic")
        self.assertEqual(folder.resolve(), previous)
        self.assertEqual(manual.read_bytes(), data)

    def test_individual_effects_follow_slots_across_modes_and_model_removal(self):
        self.choose("custom", firstperson="1100", skinlayers3d="0101", animations="smooth")
        self.save(["bonus-wukong", "", "mage", ""])
        self.c.install("anaglyph", silent)
        for key in ("classic", "anaglyph"):
            env = self.f.launch_env(key)
            self.assertEqual((env["COUCHCRAFT_BODY_MASK"], env["COUCHCRAFT_LAYERS_MASK"]), ("1100","0101"))
            root = Path(env["COUCHCRAFT_MODELS_ROOT"])
            self.assertEqual([bool(x) for x in (root / "slots.txt").read_text().splitlines()],
                             [True, False, True, False])
            mods = mod_ids(root.parent / "mods")
            for name in ("couchcraft_models", "better_player_model", "couchcraft_effects", "firstperson",
                         "notenoughanimations", "skinlayers3d", "couchcraft_motion", "spa_packs",
                         "couchcraft_animations", "couchcraft_relief"):
                self.assertEqual(mods.count(name), 1)
        self.save(list(m.EMPTY))
        env = self.f.launch_env("classic")
        self.assertNotIn("COUCHCRAFT_MODELS_ROOT", env)
        self.assertEqual(env["COUCHCRAFT_LAYERS_MASK"], "0101")
        mods = mod_ids(self.c.render_root / ".session/mods")
        self.assertNotIn("couchcraft_motion", mods)
        self.assertTrue({"couchcraft_effects", "couchcraft_relief", "spa_packs", "couchcraft_animations",
                         "skinlayers3d", "firstperson"} <= set(mods))

    def test_individual_effects_optional_and_installation_atomic(self):
        self.save(["mage", "", "", ""])
        self.assertIn(graphismes.EFFECTS_MOD, catalogue_port.FILES)
        custom = self.f.mod.parent / "duplicate.jar"
        custom.write_bytes(archive({"fabric.mod.json":{"id":"couchcraft_effects"}}))
        for body, layers in (("1000", "off"), ("off", "0010"), ("off", "off")):
            self.choose("custom", firstperson=body, skinlayers3d=layers)
            env = self.f.launch_env("classic")
            folder = Path(env["COUCHCRAFT_MODELS_ROOT"]).parent / "mods"
            ids = mod_ids(folder)
            self.assertEqual("firstperson" in ids, body != "off")
            self.assertEqual("skinlayers3d" in ids, layers != "off")
            self.assertEqual(ids.count("couchcraft_effects"), int("1" in body + layers))
            self.assertTrue(custom.is_file())
            if "1" in body + layers:
                previous = folder.resolve()
                with patch.object(graphismes, "EFFECTS_HASH", "0" * 64), self.assertRaisesRegex(ValueError, "Empreinte"):
                    self.f.launch_env("classic")
                self.assertEqual(folder.resolve(), previous)

    def test_partial_values_and_capture_separation(self):
        for preset in ("custom", "realistic", "ultra_realistic"):
            slots = set()
            for i in range(256):
                bits = f"{i:08b}"
                values = dict(graphismes.defaults("classic"), preset=preset, night="very_bright",
                              firstperson=graphismes.effect_value(bits[:4]),
                              skinlayers3d=graphismes.effect_value(bits[4:]))
                graphismes.validate("classic", values)
                slot = captures._slot(values)
                self.assertTrue(captures._valid_slot(slot), slot)
                slots.add(slot)
            self.assertEqual(len(slots), 256)
        for field in graphismes.PLAYER_EFFECTS:
            for bad in (None, {}, False, "0000", "1111", "111", "10_1", "1020", "0101\n"):
                with self.assertRaises(ValueError):
                    graphismes.validate("classic", {**graphismes.defaults("classic"), field:bad})

    def test_imports_are_local_and_verified_before_switch(self):
        folder = self.c.storage / "skins/mes-modeles-3d"
        m.panel(self.c, {})
        source = folder / "Ma tenue.ysm"
        source.write_bytes(b"local user model")
        (folder / "alias.ysm").symlink_to(source)
        (folder / "grand.ysm").touch()
        with (folder / "grand.ysm").open("wb") as f:
            f.truncate(m.LIMIT + 1)
        items = m.panel(self.c, {})["items"]
        self.assertEqual([item["id"] for item in items[:-1]], [*m.BUILTINS, wine_fox.ACTION, *ysm_collection.MODELS])
        self.assertIsNone(items[-1]["preview"])
        name = items[-1]["id"]
        self.save(["",name,"",""])
        source.unlink()
        env = self.f.launch_env("classic")
        folder = Path(env["COUCHCRAFT_MODELS_ROOT"])
        self.assertEqual(next(folder.glob("*.ysm")).read_bytes(), b"local user model")
        before = self.wardrobe.current("classic")
        for bad in (["mage"], None, ["../evil","","",""], ["",name,"",""], [False]*4):
            with self.assertRaises(ValueError):
                self.save(bad)
            self.assertEqual(self.wardrobe.current("classic"), before)
        self.prepare.side_effect = ValueError("Échec du téléchargement")
        with self.assertRaises(ValueError):
            self.save(self.rows)
        self.assertEqual(self.wardrobe.current("classic"), before)
        self.save(list(m.EMPTY))

    def test_fox_mixed_with_skin_and_original_and_repeated_in_a_campaign(self):
        fox = self.f.root / wine_fox.CACHE
        fox.write_bytes(archive({wine_fox.PREFIX + key + "/ysm.json": dict(name=key)
                                 for key in wine_fox.MODELS}))
        rows = ["14_momo", "", "chevalier", "14_momo"]
        with patch("wine_fox.prepare", return_value=fox) as prepare:
            self.save(rows)
            self.c.install("anaglyph", silent)
            for game in ["classic", "anaglyph"]:
                folder = Path(self.f.launch_env(game)["COUCHCRAFT_MODELS_ROOT"])
                self.assertEqual(prepare.call_args.args[1:], (None, self.jar))
                slots = (folder / "slots.txt").read_text().splitlines()
                self.assertEqual(len(slots), 4)
                self.assertEqual(slots[0], slots[-1])
                self.assertEqual(slots[1], "")
                self.assertEqual(len(list(folder.glob("*.zip"))), 2)
                with ZipFile(folder / slots[0]) as z:
                    self.assertIn(b"14_momo", z.read("ysm.json"))
                with ZipFile(folder / slots[2]) as z:
                    self.assertIn(b"Chevalier", z.read("ysm.json"))
            prepare.side_effect = ValueError("indisponible")
            with self.assertRaisesRegex(ValueError, "indisponible"):
                self.save(["22_elf"] * 4)
            self.assertEqual(self.wardrobe.current("classic")["modeles_3d"], rows)
            self.save(list(m.EMPTY))
            self.assertNotIn("COUCHCRAFT_MODELS_ROOT", self.f.launch_env("classic"))

    def test_manifest_and_bridge(self):
        self.assertTrue(set(m.FILES) <= set(catalogue_port.FILES))
        catalogue.validate_file(m.ROOT / m.BRIDGE, {"file":m.BRIDGE,"sha256":m.BRIDGE_SHA})
        with ZipFile(m.ROOT / m.BRIDGE) as f:
            self.assertTrue(all(not p.endswith(".class") or p.startswith("fr/couchcraft/models/") for p in f.namelist()))
        self.assertNotIn(bpm_install.SOURCE_NAME, catalogue_port.FILES)
        self.assertNotIn(bpm_install.FILENAME, catalogue_port.FILES)


class AccountWithModels(unittest.TestCase):
    def test_java_wardrobe_offline_roundtrip(self):
        import test_vestiaire_java
        import vestiaire_ui

        base = test_vestiaire_java.JavaSkins("runTest")
        base.setUp()
        self.addCleanup(base.doCleanups)
        source = base.f.root / bpm_install.FILENAME
        source.write_bytes(archive({"fabric.mod.json": {"id": "better_player_model", "version": "1.1.6"}}))
        self.enterContext(patch("bpm_install.prepare", return_value=source))
        base.save("panda")
        initial = base.v.current("classic")
        ui = vestiaire_ui.Selection(base.v.open("classic", silent))
        ui.command("avatars")
        ui.command("tile:2")
        base.v.save("classic", ui.values, silent)
        game = base.play()
        self.assertIn("COUCHCRAFT_MODELS_ROOT", game.env)
        self.assertEqual((base.link / "Joueur1.png").read_bytes(), base.f.mock_data["panda.png"])
        game.close()
        self.assertEqual((base.link / "Joueur1.png").read_bytes(), base.f.mock_data["mage.png"])
        again = vestiaire_ui.Selection(base.v.open("classic", silent))
        self.assertEqual(again.avatars.selected, ["rodeuse", "", "", ""])
        again.command("avatars")
        again.command("update")
        base.v.save("classic", again.values, silent)
        self.assertEqual(base.v.current("classic"), initial)
