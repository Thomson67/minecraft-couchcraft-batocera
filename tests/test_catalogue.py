"""Tests hors réseau, sans Minecraft ni interface graphique."""
import gzip
import hashlib
from io import BytesIO
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import catalogue as cat
import catalogue_port as port


def archive(entries):
    data = BytesIO()
    with ZipFile(data, "w") as f:
        for path, content in entries.items():
            f.writestr(path, content if isinstance(content, bytes) else json.dumps(content))
    return data.getvalue()


def silent(message):
    pass


class Profiles(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = root = Path(temp.name)
        self.base = b = port.load_base()
        b.ROOT = root / "system"
        b.PORTS = root / "ports"
        b.GAME_STORAGE = self.classic = root / "classic"
        b.ROOT.mkdir()
        b.PORTS.mkdir()
        self.entry = b.PORTS / b.PORT
        self.entry.write_bytes(port.port_bytes(b, False))
        shutil.copyfile(port.SOURCE / port.CORE, b.ROOT / port.CORE)
        launcher = b.ROOT / b.APP / b.PLAY_APP
        launcher.parent.mkdir(parents=True)
        launcher.touch()
        game = b.seed_instance(b.data_dir(b.ROOT), b.ROOT / "runtime/java/current/bin/java")
        b.relocate_game(game, self.classic)
        self.mod = self.classic / "mods" / b.MOD
        self.mod.write_bytes(archive({"fabric.mod.json": {"id": "couchcraft", "version": "0.2.0",
                            "depends": {"java": ">=25", "minecraft": "~26.3", "fabricloader": ">=0.19.5"}}}))
        self.lan = self.classic / "mods" / b.LAN_MOD
        shutil.copyfile(port.SOURCE / b.LAN_MOD, self.lan)
        self.player = self.classic / "config/couchcraft-profiles.json"
        self.player.write_text('{"profiles":[{"name":"Thomson2"}]}')
        self.original = self.classic / "saves/world"
        self.original.write_bytes(b"do not touch")
        self.c = cat.Catalogue(b)
        self.mock_data = {}
        self.visual_data = archive({"pack.mcmeta": {}, "assets/test/image.png": b"visual"})
        for slug, spec in self.c.files.items():
            kind = spec["kind"]
            if kind == "world":
                data = archive({spec["prefix"]+"level.dat": b"initial"})
                spec.pop("tree_sha256", None)
            elif kind == "world-import" and not spec.get("local"):
                level = gzip.compress(b"\x0a\x00\x00\x0a\x00\x04Data\x03\x00\x0bDataVersion\x00\x00\x13\x9f\x00\x00")
                data = archive({"world/level.dat": level})
            elif kind == "data":
                data = archive({"pack.mcmeta": {"pack":{"min_format":[121,0]}}, "data/test/value": {}})
            elif kind == "fabric":
                data = archive({"fabric.mod.json": {"id":spec["mod_id"]}})
            elif kind == "resources":
                data = archive({"pack.mcmeta": {}})
            else:
                data = slug.encode()
            spec.update(size=len(data), sha512=hashlib.sha512(data).hexdigest())
            if "visual" in spec:
                spec["visual"].update(size=len(self.visual_data), sha256=hashlib.sha256(self.visual_data).hexdigest())
            self.mock_data[spec["file"]] = data
        fake = patch("catalogue.fetch", side_effect=self.fetch)
        self.download = fake.start()
        self.addCleanup(fake.stop)
        visual = patch("catalogue.fetch_visual", side_effect=lambda spec, path: path.write_bytes(self.visual_data))
        self.visual = visual.start()
        self.addCleanup(visual.stop)

    def fetch(self, spec, target):
        self.assertNotIn("local", spec)
        self.assertNotIn("visual", spec)
        target.write_bytes(self.mock_data[spec["file"]])

    def tearDown(self):
        self.assertEqual(self.original.read_bytes(), b"do not touch")
        self.assertEqual(self.base.game_dir(self.base.data_dir(self.base.ROOT)).resolve(), self.classic)

    def test_all_remote_profiles_isolated_and_relaunch(self):
        keys = [e["id"] for e in self.c.entries() if e["status"] == "available"]
        self.assertEqual(len(keys), 20)
        self.assertIn("city", keys)
        self.assertIn("staytrue", keys)
        self.assertIn("silta", keys)
        self.assertIn("mario", keys)
        for key in keys:
            with self.subTest(key=key):
                self.c.install(key, silent)
                home = port.profile_home(self.base, self.c, key)
                instance = home / ".clauncher/instances/Couchcraft"
                self.assertEqual((instance / ".minecraft").resolve(), self.c.profile(key))
                profile = json.loads((instance / "instance.json").read_text())
                self.assertEqual((profile["mc_version"], profile["mod_loader"]), ("26.3","fabric"))
                self.assertTrue((instance / ".minecraft/.session/mods/couchcraft.jar").exists())
                self.assertTrue((instance / ".minecraft/.session/mods" / self.base.LAN_MOD).exists())
                self.assertEqual((home / ".clauncher/shared").resolve(), self.base.data_dir(self.base.ROOT)/"shared")
                with patch("catalogue.fetch", side_effect=AssertionError):
                    self.assertEqual(port.profile_home(self.base, self.c, key), home)

    def test_staytrue_alone_on_all_views(self):
        self.c.install("staytrue", silent)
        self.assertEqual(self.c.extras("staytrue"), {"skins": False})
        profile = self.c.prepare("staytrue", "J1")
        self.assertIn('resourcePacks:["vanilla", "file/Stay_True_26.3_v2.zip"]', (profile / "options.txt").read_text())
        self.assertEqual({p.name for p in (profile/".session/mods").iterdir()}, {self.base.MOD, self.base.LAN_MOD})

    def test_version_gate_and_disabled_lan(self):
        self.base.VERSION = "26.4"
        with self.assertRaises(ValueError):
            cat.Catalogue(self.base)
        self.base.VERSION = "26.3"
        self.lan.rename(self.lan.with_suffix(".jar.disabled"))
        self.c.install("phare", silent)
        game = self.c.prepare("phare", "Test")
        self.assertFalse((game / "mods" / self.base.LAN_MOD).exists())
        self.mod.write_bytes(archive({"fabric.mod.json": {"id":"couchcraft","version":"0.3.0"}}))
        with self.assertRaises(ValueError):
            self.c.prepare("phare", "Test")

    def test_optional_originals_and_disabled_entries(self):
        for key in [*cat.BLOCKED, "classic", "..", "/tmp"]:
            with self.assertRaises(ValueError):
                self.c.install(key, silent)
        for key in ["mario", "end", "silta"]:
            plan = self.c.plan(key, [])
            src = next(a for a in plan.values() if a.get("local") or "visual" in a)
            local = self.c.imports / src["file"]
            local.write_bytes(b"invalid")
            with self.assertRaises(ValueError):
                self.c.install(key, silent)
            self.assertFalse((self.c.profile(key) / ".actif").exists())
            local.write_bytes(self.mock_data[src["file"]])
            self.c.install(key, silent)
            self.c.prepare(key, "Joueur1")
            if key == "mario":
                self.assertNotIn("faithful", self.c.extras(key))
                self.assertIn("Super Mario Mash-Up.zip", (self.c.profile(key)/"options.txt").read_text())
        self.visual.assert_not_called()

    def test_visual_promotion_reuse_and_integrity(self):
        for key in ("mario", "silta"):
            spec = next(a for a in self.c.plan(key, []).values() if "visual" in a)
            self.c.install(key, silent)
            game = self.c.profile(key)
            pack = game / ".actif/resourcepacks" / spec["file"]
            self.assertEqual(pack.read_bytes(), self.visual_data)
            self.visual.reset_mock()
            self.c.update(key, silent)
            self.visual.assert_not_called()
            self.assertEqual(pack.read_bytes(), self.visual_data)
            # Même taille, empreinte incorrecte. Un échec laisse le profil intact.
            previous = pack.resolve()
            local = self.c.imports / spec["file"]
            local.write_bytes(b"0" * spec["size"])
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                self.c.update(key, silent)
            self.assertEqual(previous, pack.resolve())
            local.write_bytes(self.mock_data[spec["file"]])
            self.c.update(key, silent)
            self.assertEqual(pack.read_bytes(), local.read_bytes())
            local.unlink()
            self.c.update(key, silent)
            self.assertEqual(pack.read_bytes(), self.mock_data[spec["file"]])
            self.visual.assert_not_called()

    def test_incorrect_generated_zip_is_never_activated(self):
        self.visual.side_effect = lambda spec, path: path.write_bytes(b"x" * spec["visual"]["size"])
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            self.c.install("mario", silent)
        self.assertFalse((self.c.profile("mario") / ".actif").is_symlink())

    def test_betterend_detection_and_verification(self):
        def status():
            return next(row["status"] for row in self.c.entries() if row["id"] == "end")
        spec = self.c.files["betterend"]
        with self.assertRaisesRegex(ValueError, "JAR"):
            self.c.install("end", silent)
        self.assertEqual(status(), "waiting")
        data = self.mock_data[spec["file"]]
        jar = self.c.imports / "BetterEnd (1).jar"
        jar.write_bytes(data[:-1])
        self.assertFalse(self.c.import_ready("end"))
        jar.write_bytes(b"!" * len(data))
        with self.assertRaisesRegex(ValueError, "JAR"):
            self.c.install("end", silent)
        self.download.assert_not_called()
        jar.unlink()
        external = self.root / spec["file"]
        external.write_bytes(data)
        jar.symlink_to(external)
        self.assertFalse(self.c.import_ready("end"))
        jar.unlink()
        jar.write_bytes(data)
        with patch("catalogue.time.time_ns", return_value=jar.stat().st_ctime_ns + 2_000_000_000):
            self.assertTrue(self.c.import_ready("end"))
        self.assertEqual(status(), "available")
        self.c.install("end", silent)
        self.assertEqual(status(), "installed")
        self.assertEqual(self.download.call_count, 4)
        game = self.c.prepare("end", "Thomson")
        self.assertEqual((game / ".session/mods" / spec["file"]).read_bytes(), data)
        self.c.uninstall("end", silent)
        classic = self.classic / "mods/renamed.JAR"
        jar.rename(classic)
        self.c.install("end", silent)
        self.assertEqual(classic.read_bytes(), data)
        classic.unlink()
        self.c.update("end", silent)
        self.assertEqual(status(), "installed")

    def test_preallocated_jar_is_not_ready_while_writing(self):
        spec = self.c.files["betterend"]
        jar = self.c.imports / spec["file"]
        jar.write_bytes(b"0" * spec["size"])
        with patch("catalogue.time.time_ns", return_value=jar.stat().st_ctime_ns + 250_000_000):
            self.assertFalse(self.c.import_ready("end"))
        with patch("catalogue.time.time_ns", return_value=jar.stat().st_ctime_ns + 2_000_000_000):
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                self.c.import_ready("end")
        jar.write_bytes(self.mock_data[spec["file"]])
        with patch("catalogue.time.time_ns", return_value=jar.stat().st_ctime_ns + 2_000_000_000):
            self.assertTrue(self.c.import_ready("end"))

    def test_update_failure_and_world_kept_after_removal(self):
        self.c.install("anaglyph", silent)
        game = self.c.prepare("anaglyph", "Test")
        world = game / "saves/Anaglyph/level.dat"
        world.write_bytes(b"progress")
        active = (game / ".actif").resolve()
        with patch("catalogue.fetch", side_effect=OSError("interruption")):
            with self.assertRaises(OSError):
                self.c.update("anaglyph", silent)
        self.assertEqual((game / ".actif").resolve(), active)
        self.c.update("anaglyph", silent)
        backup = next((self.c.folder / "sauvegardes").iterdir())
        self.assertEqual((backup / "saves/Anaglyph/level.dat").read_bytes(), b"progress")
        self.c.uninstall("anaglyph", silent)
        self.assertFalse((game / ".session/mods").exists())
        self.c.install("anaglyph", silent)
        self.assertEqual(world.read_bytes(), b"progress")

    def test_appearance_changes_never_overwrite_existing_skins(self):
        skins = cat.directory(self.classic / "skins")
        (skins / "Thomson.png").write_bytes(b"mine")
        self.c.install("terralith", silent)
        self.c.toggle("terralith", "skins", silent)
        self.c.toggle("terralith", "faithful", silent)
        game = self.c.prepare("terralith", "Thomson")
        self.assertEqual((skins / "Thomson.png").read_bytes(), b"mine")
        self.assertEqual((skins / "Thomson2.png").read_bytes(), b"ingenieur")
        self.assertIn("Faithful", (game/"options.txt").read_text())
        self.assertIn("lithostitched", " ".join(p.name for p in (game/".session/mods").iterdir()))
        self.c.toggle("terralith", "faithful", silent)
        self.c.prepare("terralith", "Thomson")
        self.assertNotIn("Faithful", (game/"options.txt").read_text())
        self.assertTrue(self.c.extras("terralith")["skins"])

    def test_repair_and_runtime_changes(self):
        self.c.install("ferme", silent)
        game = self.c.prepare("ferme", "J1")
        junk = game / "mods/sodium.jar"
        junk.write_bytes(b"unexpected launcher cache")
        self.c.prepare("ferme", "J1")
        self.assertTrue(junk.exists())
        self.assertFalse((game / ".session/mods/sodium.jar").exists())
        env = {"_JAVA_OPTIONS": "-Xmx1G"}
        port.isolate_mods(env, game)
        self.assertIn(f'-Dfabric.modsFolder="{game}/.session/mods"', env["_JAVA_OPTIONS"])
        self.assertTrue(env["_JAVA_OPTIONS"].endswith("-Dfabric.addMods="))
        next((game / ".actif/mods").iterdir()).write_bytes(b"broken")
        with self.assertRaises(ValueError):
            self.c.prepare("ferme", "J1")
        self.c.update("ferme", silent)
        self.c.prepare("ferme", "J1")

    def test_install_upgrade_and_rollback(self):
        with patch("builtins.print"):
            port.install(self.base)
            port.install(self.base)
            self.assertEqual(self.entry.read_bytes(), port.port_bytes(self.base, True))
            self.assertTrue((self.base.ROOT / "bibliotheque" / port.SCRIPT).is_file())
            self.assertTrue((self.base.ROOT / "bibliotheque/packs_visuels.py").is_file())
            port.install(self.base, remove=True)
            self.assertEqual(self.entry.read_bytes(), port.port_bytes(self.base, False))
            self.entry.write_bytes(b"custom")
            with self.assertRaises(ValueError):
                port.install(self.base)
            self.assertEqual(self.entry.read_bytes(), b"custom")

    def test_archive_path_and_bad_tree(self):
        for n, filename in enumerate(("../bad", "/bad", "level.dat")):
            with self.assertRaises(ValueError):
                cat.extract_world(BytesIO(archive({"map/"+filename:b"anything"})), self.root / str(n),
                                  {"prefix":"map/", "tree_sha256":"0000"})
        self.assertFalse((self.root / "bad").exists())

    def test_no_profile_adoption_or_symlink_deletion(self):
        for name in ("ferme", "nether"):
            game = self.c.profiles / name
            if name == "ferme":
                game.symlink_to(self.classic)
            else:
                game.mkdir()
            with self.assertRaises(ValueError):
                self.c.install(name, silent)
        self.c.install("phare", silent)
        game = self.c.profile("phare")
        (game / ".actif").unlink()
        (game / ".actif").symlink_to(self.classic)
        with self.assertRaises(ValueError):
            self.c.uninstall("phare", silent)

    def test_java_paths_only_for_catalogue(self):
        self.c.install("dungeons", silent)
        with patch.object(self.base, "launcher_env", return_value={"JAVA_TOOL_OPTIONS": self.base.JVM_OPTIONS}), \
                patch.object(self.base, "check_java25"), patch.object(self.base, "check_updates"):
            _, env = port.prepare_launch(self.base, self.c, "dungeons")
        self.assertIn("disableModIds=sodium,iris", env["JAVA_TOOL_OPTIONS"])
        self.assertIn(".session/mods", env["_JAVA_OPTIONS"])
        self.assertEqual(Path(env["HOME"]), self.base.ROOT / "profils/dungeons")
        with patch.object(self.base, "launcher_env", return_value={"HOME": "classic"}), \
                patch.object(self.base, "check_java25"), patch.object(self.base, "check_updates"):
            _, classic_env = port.prepare_launch(self.base, self.c, "classic")
        self.assertEqual(classic_env, {"HOME": "classic"})

    def test_lock_versions_and_urls(self):
        specs = json.loads(cat.LOCK.read_text())["artifacts"]
        for key, spec in specs.items():
            with self.subTest(artifact=key):
                if spec.get("local") or "visual" in spec:
                    self.assertNotIn("url", spec)
                elif "project" in spec:
                    self.assertTrue(spec["url"].startswith(
                        f"https://cdn.modrinth.com/data/{spec['project']}/versions/{spec['version_id']}/"))
                if spec["kind"] == "fabric":
                    self.assertNotIn(spec["mod_id"], ("sodium", "iris", "controlify"))
                if spec["kind"] == "world-import" and spec.get("local"):
                    self.assertTrue(spec["local"])
                    self.assertNotIn("url", spec)
                    continue
                self.assertEqual(len([s for s in ("sha256","tree_sha256","sha512") if s in spec]), 1)

    def test_session_copy_free_of_untracked_files(self):
        self.c.install("phare", silent)
        bundle, _ = self.c.state("phare")
        (bundle / "mods/other.jar").write_bytes(b"bad")
        with self.assertRaises(ValueError):
            self.c.prepare("phare", "Test")
        self.assertFalse((self.c.profile("phare") / ".session").exists())

    def test_lock_and_dependencies(self):
        with self.base.session_lock(self.base.ROOT), self.assertRaises(ValueError):
            with self.base.session_lock(self.base.ROOT):
                self.fail("double session")
        self.assertEqual(set(self.c.plan("nether", [])),
                         {"fabric-api","wunderlib","worldweaver","bclib","betternether"})
        self.assertIn("fabric-api", self.c.plan("dungeons", []))
        self.c.files["fabric-api"]["requires"] = ["betternether"]
        with self.assertRaises(ValueError):
            self.c.plan("nether", [])
