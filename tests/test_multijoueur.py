"""Navigation à la manette et imports de cartes simulés, sans fichiers de jeu."""
import gzip
import hashlib
from io import BytesIO
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

import catalogue
from catalogue_port import load_base, FILES
from catalogue_ui import KEYS, PAD, Selection
from fiches import FICHES, FILTRES, filter_cards
from guide import Guide


def zip_bytes(entries):
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        for name, body in entries:
            archive.writestr(name, body)
    return data.getvalue()


def level(version=5023):
    return gzip.compress(b"\x0a\x00\x00\x0a\x00\x04Data\x03\x00\x0bDataVersion" +
                         version.to_bytes(4, "big") + b"\x00\x00")


class Library(TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = load_base()
        base.GAME_STORAGE = self.root = Path(temp.name)
        self.manager = catalogue.Catalogue(base)
        self.rows = self.manager.entries()

    def test_every_profile_has_seven_fields_and_evidence(self):
        self.assertEqual(set(catalogue.CARDS), set(FICHES))
        self.assertTrue({"narrations.py", "mondes.py", "fiches.py"} <= set(FILES))
        for key, card in FICHES.items():
            self.assertTrue(1 <= card.minimum <= card.maximum <= 4)
            self.assertEqual(len(card.lignes()), 7)
            self.assertTrue(all(k and v for k, v in card.lignes()))
            if key != "classic":
                self.assertIn(card.preuve, str(Guide(self.manager, self.rows, key).item))

    def test_no_incompatible_content_in_menu_guide_or_filters(self):
        retired = {"mario-world", "mario-deluxe", "creative", "rpg", "cobblemon", "aether",
                   "skins", "faithful", "staytrue", "mario"}
        for mode in FILTRES:
            self.assertTrue(retired.isdisjoint(row["id"] for row in filter_cards(self.rows, mode)))
        guide = Guide(self.manager, self.rows, "classic")
        self.assertTrue(retired.isdisjoint(page["id"] for page in guide.entries))
        self.assertTrue(all("1.21.1" not in row["hint"] for row in self.rows))
        self.assertIn("bacap", {row["id"] for row in self.rows})
        self.manager.files["terralith"]["mod_id"] = "controlify"
        with patch("sys.stderr"):
            self.assertNotIn("terralith", {row["id"] for row in self.manager.entries()})

    def test_player_counts_hide_incompatible_cards(self):
        self.assertEqual(filter_cards(self.rows, "all"), [r for r in self.rows if r["status"] != "waiting"])
        imports = {"rulezero", "end"}
        self.assertEqual({row["id"] for row in filter_cards(self.rows, "imports")}, imports)
        for count in range(1, 5):
            keys = {row["id"] for row in filter_cards(self.rows, str(count))}
            self.assertTrue({"classic", "survie", "last-adventure", "silta", "phare", "town", "city",
                             "twilightforest"} <= keys)
            self.assertTrue(keys <= set(catalogue.CARDS) | {"survie"})
            self.assertTrue(keys.isdisjoint(imports))
            self.assertEqual("anaglyph" in keys, count == 2)
            for name in ("boussole", "minuit"):
                self.assertEqual(name in keys, count == 4)
        stories = set(row["id"] for row in filter_cards(self.rows, "stories"))
        self.assertEqual(stories, {"last-adventure", "moisson", "phare", "boussole", "minuit",
                                   "town", "city"})

    def test_filter_keys_selected_card_and_explicit_install(self):
        menu = Selection(self.rows, "last-adventure")
        self.assertEqual(PAD["toggle"], KEYS["F4"])
        for expected in [*list(FILTRES)[1:], "all"]:
            self.assertEqual(menu.command(PAD["toggle"]), "filtered")
            self.assertEqual(menu.mode, expected)
            self.assertEqual(menu.item["id"], {"imports": "rulezero", "all": "classic"}.get(expected, "last-adventure"))
            self.assertFalse(menu.busy)
        menu.command("filter:4")
        self.assertEqual(menu.command("left"), "guide")
        self.assertEqual(menu.mode, "4")
        menu = Selection(self.rows, "minuit", "stories")
        self.assertEqual(menu.command("activate"), "install")
        self.assertIsNone(menu.command("filter"))
        self.assertEqual(menu.mode, "stories")
        rows = [dict(x, status="installed") if x["id"] == "minuit" else x for x in self.rows]
        menu = Selection(rows, menu.item["id"], menu.mode)
        self.assertEqual(menu.item["id"], "minuit")
        self.assertEqual(menu.mode, "stories")
        menu.command("uninstall")
        self.assertIsNone(menu.command("filter:all"))
        self.assertEqual(menu.mode, "stories")
        menu.command("back")
        menu.command("filter:2")
        self.assertNotEqual(menu.item["id"], "minuit")
        self.assertEqual(menu.mode, "2")

    def test_local_world_installed_once_and_resources_preserved(self):
        for key in ("rulezero", "city"):
            with self.subTest(key=key):
                spec = self.manager.files[key]
                name = spec["world"]
                menu = Selection(self.rows, key, "imports" if key == "rulezero" else "stories")
                if key == "rulezero":
                    self.assertEqual(menu.item["status"], "waiting")
                    self.assertEqual(menu.command("activate"), "watch")
                    self.assertIsNone(menu.command("filter"))
                    self.assertEqual(menu.mode, "imports")
                    menu.command("back")
                    self.assertFalse(self.manager.import_ready(key))
                else:
                    self.assertEqual(menu.item["status"], "available")
                    self.assertEqual(menu.command("activate"), "install")
                src = self.manager.imports / spec["file"]
                entries = [("world/level.dat", level()), ("world/session.lock", b"do not copy"),
                           ("world/region/first.mca", b"region"), ("outside.txt", b"skip")]
                if key == "rulezero":
                    entries.append(("world/resourcepacks/resources.zip", zip_bytes([("pack.mcmeta", b"{}")])))
                src.write_bytes(zip_bytes(entries))
                if key == "city":
                    spec.update(size=src.stat().st_size, sha512=catalogue.checksum(src, "sha512"))
                with patch("mondes.time.time_ns", return_value=src.stat().st_ctime_ns + 2_000_000_000):
                    self.assertTrue(self.manager.import_ready(key))
                with patch("catalogue.fetch", side_effect=AssertionError):
                    self.manager.install(key, lambda *_: None)
                profile = self.manager.profile(key)
                folder = profile / "saves" / name
                self.assertFalse((folder / "session.lock").exists())
                self.assertFalse((folder / "outside.txt").exists())
                self.assertNotIn("faithful", self.manager.extras(key))
                self.assertEqual((folder / "region/first.mca").read_bytes(), b"region")
                src.unlink()
                (folder / "progress.txt").write_text("chapitre 3")
                self.manager.update(key, lambda *_: None)
                self.manager.uninstall(key, lambda *_: None)
                self.manager.install(key, lambda *_: None)
                self.assertEqual((folder / "progress.txt").read_text(), "chapitre 3")
                bundle, state = self.manager.state(key)
                self.assertEqual(bool(state["packs"]), key == "rulezero")
                if key == "rulezero":
                    self.assertTrue((bundle / "resourcepacks" / state["packs"][0]).is_file())

    def test_city_automatic_and_integrity(self):
        spec = self.manager.files["city"]
        self.assertTrue(spec["url"].startswith("https://drive.usercontent.google.com/download?"))
        payload = zip_bytes([("map/level.dat", level())])
        spec.update(size=len(payload), sha512=hashlib.sha512(payload).hexdigest())
        game = self.manager.profile("city")
        world = game / "saves" / spec["world"]
        for bad in (b"<html>", b"!" * len(payload)):
            with patch("catalogue.fetch", side_effect=lambda s, p: p.write_bytes(bad)):
                with self.assertRaises(ValueError):
                    self.manager.install("city", lambda *_: None)
                self.assertFalse(world.exists())
                self.assertFalse((game / ".actif").is_symlink())
        with patch("catalogue.fetch", side_effect=lambda s, p: p.write_bytes(payload)) as get:
            self.manager.install("city", lambda *_: None)
            (world / "progress").write_text("ok")
            self.manager.update("city", lambda *_: None)
            self.manager.uninstall("city", lambda *_: None)
            self.manager.install("city", lambda *_: None)
            get.assert_called_once()
            self.assertEqual((world / "progress").read_text(), "ok")

    def test_city_previous_name(self):
        spec = self.manager.files["city"]
        source = self.manager.imports / spec["previous_file"]
        source.write_bytes(zip_bytes([("map/level.dat", level())]))
        spec.update(size=source.stat().st_size, sha512=catalogue.checksum(source, "sha512"))
        with patch("catalogue.fetch", side_effect=AssertionError):
            self.manager.install("city", lambda *_: None)

    def test_reject_unsafe_or_incompatible_world(self):
        spec = self.manager.files["city"]
        src = self.manager.imports / spec["file"]
        link = ZipInfo("world/link")
        link.external_attr = 0o120777 << 16
        good = ("world/level.dat", level())
        for entries in ([], [("level.dat", level(5000))], [("level.dat", b"bad")],
                        [good, ("world/../target", b"")], [good, (link, b"/etc")],
                        [good, ("world/fake.jar", b"")], [good, ("second/level.dat", level())]):
            src.write_bytes(zip_bytes(entries))
            spec.update(size=src.stat().st_size, sha512=catalogue.checksum(src, "sha512"))
            with self.assertRaises(ValueError):
                self.manager.install("city", lambda *_: None)
            self.assertFalse((self.manager.profile("city") / ".actif").exists())
            self.assertFalse((self.manager.profile("city") / "saves" / spec["world"]).exists())
        src = self.manager.imports / self.manager.files["rulezero"]["file"]
        src.write_bytes(zip_bytes([good]))
        with self.assertRaisesRegex(ValueError, "pack"):
            self.manager.install("rulezero", lambda *_: None)

    def test_datapack_min_format_integer_used_by_new_in_town(self):
        source, target = self.root / "source.zip", self.root / "town.jar"
        source.write_bytes(zip_bytes([("pack.mcmeta", b'{"pack":{"min_format":121,"max_format":129}}'),
                                      ("data/demo/dummy", b"")]))
        catalogue.datapack_mod(source, target, "town", "New in Town")
        with ZipFile(target) as jar:
            self.assertIn("fabric.mod.json", jar.namelist())
