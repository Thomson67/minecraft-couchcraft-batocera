"""Vestiaire commun avec imports personnels et ressources simulées hors réseau."""
import hashlib
import struct
import unittest
from unittest.mock import patch

import test_catalogue as fixtures
import reseau
import vestiaire_ui


def skin(name, height=64):
    return b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", 64, height) + name.encode()


class Dressing(unittest.TestCase):
    def setUp(self):
        self.f = fixtures.Profiles("runTest")
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.addCleanup(self.f.tearDown)
        self.f.render_fixture()
        self.c = self.f.c
        self.v = self.c.wardrobe
        self.f.player.unlink()
        for i, (key, spec) in enumerate(self.v.models.items()):
            data = skin(key, 32 if i % 2 else 64)
            spec.update(size=len(data), sha256=hashlib.sha256(data).hexdigest(),
                        sha512=hashlib.sha512(data).hexdigest())
            self.f.mock_data[spec["file"]] = data
            if key in self.c.files:
                self.c.files[key].update(spec)

    def open(self, key="classic"):
        return vestiaire_ui.Selection(self.v.open(key, fixtures.silent))

    def test_guest_skin_is_separate_from_local_players(self):
        form = self.open()
        form.command("right")
        self.v.save("classic", form.values, fixtures.silent)
        previous = form.values["choices"].copy()
        reseau.save_guest_name(self.c, "Invite_ABC123")
        form = self.open()
        self.assertEqual(form.names, [*previous, "Invite_ABC123"])
        form.command("up")
        self.assertEqual(form.page, 1)
        form.command("right")
        self.v.save("classic", form.values, fixtures.silent)
        self.f.launch_env("classic")
        skins = self.c.storage / "CustomSkinLoader/LocalSkin/skins"
        self.assertTrue((skins / "Invite_ABC123.png").is_file())
        self.assertEqual({name: form.values["choices"][name] for name in previous}, previous)
        reseau.save_guest_name(self.c, "Joueur1")
        self.assertEqual(self.v.players().count("Joueur1"), 1)

    def test_video_games_installed_for_four_players_without_import(self):
        with patch("builtins.print"):
            fixtures.port.install(self.f.base)
        installed = self.f.base.ROOT / "bibliotheque/skins-jeux"
        self.assertEqual(len(list(installed.glob("*.png"))), 48)
        self.v._loader(True)
        with patch("catalogue.fetch", side_effect=ValueError("hors ligne")):
            form = self.open()
            self.assertFalse(form.values["enabled"])
            self.assertEqual(len(form.models["Joueur1"]), 48)
            form.command("right")
            self.v.save("classic", form.values, fixtures.silent)
            self.f.launch_env("classic")
            dest = self.c.storage / "CustomSkinLoader/LocalSkin/skins"
            for name, avatar in zip(form.names, ("mario", "bowser", "link", "yoshi")):
                self.assertEqual((dest / (name + ".png")).read_bytes(),
                                 (installed / (avatar + ".png")).read_bytes())

    def test_pack_navigation_and_reopening(self):
        form = self.open()
        packs = ["Jeux vidéo", "Comics", "Mangas et jeux", "Dessins animés", "Aventure",
                 "Animaux et fêtes", "Styles", "Classiques", "Fantastique", "Agents", "SkinStash · Animaux", "SkinStash · Ville"]
        first = form.values["choices"]["Joueur1"]
        for expected in packs:
            model = form.models["Joueur1"][form.values["choices"]["Joueur1"]]
            self.assertEqual(model["pack"], expected)
            form.command("pack")
        self.assertEqual(form.values["choices"]["Joueur1"], first)
        for name, pack, label in zip(form.names, packs[1:5], ("Spider-Man", "Goku Super Saiyan",
                                                              "Homer Simpson", "Stormtrooper")):
            for _ in range(packs.index(pack)):
                form.command("pack")
            model = form.models[name][form.values["choices"][name]]
            self.assertEqual(model["label"], label)
            form.command("down")
        self.v.save("classic", form.values, fixtures.silent)
        self.assertEqual(self.open().values, form.values)
        self.f.launch_env("classic")
        dest = self.c.storage / "CustomSkinLoader/LocalSkin/skins"
        for name in form.names:
            selected = form.models[name][form.values["choices"][name]]
            self.assertEqual((dest / (name + ".png")).read_bytes(), selected["path"].read_bytes())

    def test_personal_zip_does_not_duplicate_included_skins(self):
        mario = fixtures.port.SOURCE / "skins-jeux/mario.png"
        luffy = fixtures.port.SOURCE / "skins-jeux/luffy.png"
        (self.c.storage / "skins.zip").write_bytes(fixtures.archive({
            "Mario-142.png": mario.read_bytes(), "ancien.png": luffy.read_bytes(), "ami.png": skin("ami")}))
        models = self.open().models["Joueur1"]
        self.assertEqual(len(models), 67)
        self.assertEqual(sum(m["pack"] == "Jeux vidéo" for m in models.values()), 12)
        key = "zip:" + hashlib.sha256(luffy.read_bytes()).hexdigest()
        self.assertEqual(models[key]["pack"], "Mangas et jeux")
        self.assertEqual([m["label"] for m in models.values() if m["pack"] == "Mon pack"], ["Ami"])

    def test_classic_on_off_and_omega(self):
        self.assertFalse(self.c.extras("classic")["skins"])
        existing = self.f.mod.parent / "perso.jar"
        existing.write_bytes(fixtures.archive({"fabric.mod.json": {"id": "perso"}}))
        contents = {p.name: p.read_bytes() for p in self.f.mod.parent.iterdir()}
        form = self.open()
        self.assertEqual(form.names, ["Joueur1", "Player2", "Player3", "Player4"])
        self.assertEqual(len(form.models["Joueur1"]), 66)
        form.command("pack")
        self.assertEqual(form.models["Joueur1"][form.values["choices"]["Joueur1"]]["label"], "Spider-Man")
        form.values["choices"].update(Joueur1="ingenieur", Player2="mage", Player3="renard", Player4="panda")
        self.v.save("classic", form.values, fixtures.silent)
        self.assertTrue(self.c.extras("classic")["skins"])
        env = self.f.launch_env("classic")
        self.assertIn("fabric.modsFolder", env["_JAVA_OPTIONS"])
        mods = self.c.render_root / ".session/mods"
        for name in (existing.name, self.f.base.LAN_MOD, self.f.base.MOD, self.c.files["customskinloader"]["file"]):
            self.assertTrue((mods / name).is_file())
        skins = self.f.classic / "CustomSkinLoader/LocalSkin/skins"
        for name, key in form.values["choices"].items():
            self.assertEqual((skins / (name+".png")).read_bytes(), self.f.mock_data[self.v.models[key]["file"]])
        self.c.set_graphics("classic", dict(self.c.graphics("classic"), engine="omega"), fixtures.silent)
        with patch("catalogue.fetch", side_effect=AssertionError):
            self.f.launch_env("classic")
            self.assertFalse((mods / self.f.base.MOD).exists())
            self.assertTrue((mods / self.c.files["customskinloader"]["file"]).exists())
            self.assertEqual(self.open().values, form.values)
            form.values["enabled"] = False
            self.v.save("classic", form.values, fixtures.silent)
            self.f.launch_env("classic")
            self.assertFalse((mods / self.c.files["customskinloader"]["file"]).exists())
            self.c.set_graphics("classic", self.c.default_graphics("classic"), fixtures.silent)
            self.assertNotIn("fabric.modsFolder", self.f.launch_env("classic")["_JAVA_OPTIONS"])
        self.assertEqual(contents, {p.name: p.read_bytes() for p in self.f.mod.parent.iterdir()})

    def test_local_png_zip_and_personal_skin_intact(self):
        root = self.c.storage / "skins"
        folder = root / "mes-skins"
        folder.mkdir(parents=True)
        (folder / "plage.png").write_bytes(skin("bleu"))
        (root / "Joueur1.png").write_bytes(skin("perso"))
        (root / "skins.zip").write_bytes(fixtures.archive({
            "skins/tenue-42.png": skin("pack", 32), "autre.json": b"unrelated",
            "skins/invalide.png": b"invalid", "../../escape.png": skin("escape")}))
        form = self.open()
        self.assertEqual(form.values["choices"]["Joueur1"], "custom")
        models = form.models["Player2"]
        self.assertEqual(sum(m["pack"] == "Mon pack" for m in models.values()), 1)
        imported = next(k for k, v in models.items() if v["label"] == "Tenue")
        form.values.update(enabled=True)
        form.values["choices"].update(Joueur1="local:plage.png", Player2=imported)
        self.v.save("classic", form.values, fixtures.silent)
        self.f.launch_env("classic")
        dest = self.c.storage / "CustomSkinLoader/LocalSkin/skins"
        self.assertEqual((dest / "Joueur1.png").read_bytes(), skin("bleu"))
        self.assertEqual((dest / "Player2.png").read_bytes(), skin("pack", 32))
        self.assertFalse((self.f.root / "escape.png").exists())
        self.assertEqual((root / "Joueur1.png").read_bytes(), skin("perso"))
        prior = self.v.current("classic")
        form.values["choices"]["../evil"] = "armure"
        with self.assertRaises(ValueError):
            self.v.save("classic", form.values, fixtures.silent)
        self.assertEqual(self.v.current("classic"), prior)

    def test_shared_activation_and_guests_from_installed_modes(self):
        key = self.c.compose(["ferme", "terralith"], fixtures.silent)
        game = self.c.prepare(key, "Joueur1")
        (game / "config/couchcraft-profiles.json").write_text('{"profiles":[{"name":"Thomson2"}]}')
        form = self.open()
        self.assertIn("Thomson2", form.names)
        form.values["enabled"] = True
        form.values["choices"].update(Joueur1="panda", Thomson2="mage")
        self.v.save("classic", form.values, fixtures.silent)
        self.assertEqual(self.open(key).values, form.values)
        self.f.launch_env("classic")
        self.c.prepare(key, "Joueur1")
        for root in (game, self.f.classic):
            skins = root / "CustomSkinLoader/LocalSkin/skins"
            self.assertEqual(skins.resolve(), (self.v.common / ".actif/skins").resolve())
            self.assertEqual((skins / "Joueur1.png").read_bytes(), self.f.mock_data["panda.png"])
            self.assertEqual((skins / "Thomson2.png").read_bytes(), self.f.mock_data["mage.png"])
        form.values["enabled"] = False
        self.v.save(key, form.values, fixtures.silent)
        self.assertFalse(self.c.extras(key)["skins"])
        self.assertFalse(self.c.extras("classic")["skins"])
        self.c.prepare(key, "Joueur1")
        self.assertFalse((game / ".session/mods" / self.c.files["customskinloader"]["file"]).exists())
        self.assertNotIn("fabric.modsFolder", self.f.launch_env("classic")["_JAVA_OPTIONS"])

    def test_legacy_skin_links_and_missing_personal_file(self):
        key = self.c.compose(["ferme", "terralith"], fixtures.silent)
        personal = self.c.storage / "skins/Joueur1.png"
        personal.parent.mkdir(exist_ok=True)
        personal.write_bytes(skin("personnel"))
        form = self.open()
        form.values["enabled"] = True
        self.v.save(key, form.values, fixtures.silent)
        legacy = self.v.folder / key
        self.v.common.rename(legacy)
        game = self.c.prepare(key, "Joueur1")
        skins = game / "CustomSkinLoader/LocalSkin/skins"
        self.assertEqual(skins.resolve(), (legacy / ".actif/skins").resolve())
        personal.unlink()
        self.assertEqual(self.open().values, form.values)
        form.values["enabled"] = False
        self.v.save("classic", form.values, fixtures.silent)
        form = self.open()
        form.values["enabled"] = True
        self.v.save("classic", form.values, fixtures.silent)
        self.c.prepare(key, "Joueur1")
        self.assertEqual(skins.resolve(), (self.v.common / ".actif/skins").resolve())
        for path in (skins, legacy / ".actif/skins"):
            self.assertEqual((path / "Joueur1.png").read_bytes(), skin("personnel"))

    def test_legacy_classic_precedes_other_installed_profiles(self):
        key = self.c.compose(["ferme"], fixtures.silent)
        for slug, model in (("classic", "mage"), (key, "panda")):
            form = self.open()
            form.values["enabled"] = True
            form.values["choices"]["Joueur1"] = model
            self.v.save(slug, form.values, fixtures.silent)
            self.v.common.rename(self.v.folder / slug)
        self.assertEqual(self.open(key).values["choices"]["Joueur1"], "mage")

    def test_broken_download_keeps_previous_selection(self):
        form = self.open()
        form.command("right")
        self.v.save("classic", form.values, fixtures.silent)
        name = self.c.files["customskinloader"]["file"]
        (self.v.folder / "cache" / name).unlink()
        self.f.mock_data[name] = b"corrupt"
        prior = self.v.current("classic")
        with self.assertRaises(ValueError):
            self.v.save("classic", form.values, fixtures.silent)
        self.assertEqual(self.v.current("classic"), prior)
