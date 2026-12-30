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
from rendu_options import SHADER_FILE

PRESET = Path("shaderpacks") / (SHADER_FILE + ".txt")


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
        twilight = patch("catalogue.fetch_twilight", side_effect=lambda spec, path: path.write_bytes(self.mock_data[spec["file"]]))
        self.twilight = twilight.start()
        self.addCleanup(twilight.stop)

    def fetch(self, spec, target):
        self.assertNotIn("local", spec)
        self.assertNotIn("visual", spec)
        self.assertNotIn("sans_musique", spec)
        target.write_bytes(self.mock_data[spec["file"]])

    def tearDown(self):
        self.assertEqual(self.original.read_bytes(), b"do not touch")
        self.assertEqual(self.base.game_dir(self.base.data_dir(self.base.ROOT)).resolve(), self.classic)

    def test_all_remote_profiles_isolated_and_relaunch(self):
        keys = [e["id"] for e in self.c.entries() if e["status"] == "available"]
        self.assertEqual(len(keys), 17)
        self.assertIn("twilightforest", keys)
        self.assertIn("city", keys)
        self.assertTrue({"skins", "faithful", "staytrue", "mario"}.isdisjoint(keys))
        self.assertIn("silta", keys)
        self.assertNotIn("mario", self.c.files)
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

    def test_classic_texture_choices_without_separate_profiles(self):
        self.render_fixture()
        expected = {
            "staytrue": ("stay-true-updated", "Stay True Updated"),
            "faithful": ("faithful-32x", "Faithful 32x"),
            "faithful64": ("faithful-64x", "Faithful 64x"),
            "optimum": ("optimum-realism", "Optimum Realism 64x"),
            "rotrblocks": ("rotrblocks", "rotrBLOCKS 128x · 2D"),
            "rotrblocks3d": ("rotrblocks-3d", "rotrBLOCKS 128x · 3D"),
            "modernarch": ("modernarch", "ModernArch 128x"),
        }
        choices = dict(self.c.graphics_choices("classic")["texture"])
        options = self.classic / "options.txt"
        personal = 'resourcePacks:["vanilla","file/mine.zip"]'
        options.write_text(f"version:5023\n{personal}\n")
        for texture, (slug, label) in expected.items():
            with self.subTest(texture=texture):
                self.assertEqual(choices[texture], label)
                filename = self.c.files[slug]["file"]
                values = dict(self.c.graphics(), texture=texture)
                self.download.reset_mock()
                self.c.set_graphics("classic", values, silent)
                self.c.set_graphics("classic", values, silent)
                self.launch_env("classic")
                self.download.assert_called_once()
                self.assertEqual(self.download.call_args.args[0]["file"], filename)
                cached = self.c.render_root / "cache" / filename
                installed = self.classic / "resourcepacks" / filename
                self.assertEqual(installed.read_bytes(), self.mock_data[filename])
                self.assertFalse(installed.samefile(cached))
                self.assertIn(f'resourcePacks:["vanilla", "file/{filename}"]', options.read_text())
                self.assertFalse((self.classic / "config/iris.properties").exists())
        self.c.set_graphics("classic", self.c.default_graphics("classic"), silent)
        self.launch_env("classic")
        self.assertIn(personal, options.read_text())
        self.assertFalse(list(self.c.profiles.iterdir()))

    def test_texture_failed_download_preserves_settings_and_existing_pack(self):
        prior = dict(self.c.graphics(), texture="faithful64")
        self.c.set_graphics("classic", prior, silent)
        self.launch_env("classic")
        options = self.classic / "options.txt"
        before = options.read_bytes()
        filename = self.c.files["modernarch"]["file"]
        cache = self.c.render_root / "cache" / filename
        installed = self.classic / "resourcepacks" / filename
        new = dict(prior, texture="modernarch")

        def partial(source, target):
            target.write_bytes(b"partial")
            raise OSError("interruption")

        with patch("catalogue.fetch", side_effect=partial), self.assertRaises(OSError):
            self.c.set_graphics("classic", new, silent)
        self.assertEqual(self.c.graphics(), prior)
        self.assertFalse(cache.exists())
        self.assertFalse(installed.exists())
        self.assertEqual(options.read_bytes(), before)
        self.c.set_graphics("classic", new, silent)
        # Une copie interrompue entre le cache et le jeu ne doit pas laisser un ZIP tronqué.
        with patch("catalogue.shutil.copyfile", side_effect=partial), self.assertRaises(OSError):
            self.launch_env("classic")
        self.assertFalse(installed.exists())
        self.assertEqual(options.read_bytes(), before)
        installed.write_bytes(b"x" * cache.stat().st_size)
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            self.launch_env("classic")
        self.assertEqual(installed.read_bytes(), b"x" * cache.stat().st_size)
        self.assertEqual(cache.read_bytes(), self.mock_data[filename])
        self.assertEqual(options.read_bytes(), before)

    def test_labpbr_quality_changes_restore_materials_while_shader_stays_active(self):
        self.render_fixture()
        preset = self.classic / PRESET
        preset.parent.mkdir()
        original = b"RP_MODE=2\r\nPOM=true\r\nPOM_DEPTH=0.65\r\n"
        preset.write_bytes(original)
        for texture, quality, shader, rp, pom in (
                ("optimum", "low", "reimagined", "3", "false"),
                ("rotrblocks", "medium", "unbound", "3", "false"),
                ("rotrblocks3d", "medium", "unbound", "3", "false"),
                ("modernarch", "high", "unbound", "3", "true"),
                ("optimum", "ultra", "reimagined", "3", "true"),
                ("modernarch", "medium", "reimagined", "3", "false"),
                ("faithful64", "medium", "reimagined", "2", "true")):
            with self.subTest(texture=texture, quality=quality):
                values = dict(self.c.graphics(), engine="omega", shader=shader, texture=texture, quality=quality)
                self.c.set_graphics("classic", values, silent)
                self.launch_env("classic")
                lines = preset.read_text().splitlines()
                self.assertEqual([s for s in lines if s.startswith("RP_MODE=")], ["RP_MODE=" + rp])
                self.assertEqual([s for s in lines if s.startswith("POM=")], ["POM=" + pom])
                self.assertIn("POM_DEPTH=0.65", lines)
                self.assertIn("SHADER_STYLE=" + ("1" if shader == "reimagined" else "4"), lines)
        self.c.set_graphics("classic", dict(values, texture="optimum"), silent)
        self.launch_env("classic")
        self.c.set_graphics("classic", self.c.default_graphics("classic"), silent)
        self.launch_env("classic")
        self.assertEqual(preset.read_bytes(), original)
        self.assertFalse((self.c.render_root / "classic.origine.json").exists())

    def test_labpbr_absent_keys_are_released_in_shared_profile(self):
        self.render_fixture()
        self.c.install("phare", silent)
        game = self.c.profile("phare")
        preset = game / PRESET
        values = dict(self.c.graphics(), engine="omega", shader="unbound")
        for texture, quality, material in (("rotrblocks", "low", ["RP_MODE=3", "POM=false"]),
                                           ("rotrblocks", "high", ["RP_MODE=3"]),
                                           ("vanilla", "high", [])):
            self.c.set_graphics("classic", dict(values, texture=texture, quality=quality), silent)
            with patch("catalogue.fetch", side_effect=AssertionError):
                self.launch_env("phare")
            lines = preset.read_text().splitlines()
            self.assertCountEqual([s for s in lines if s.startswith(("RP_MODE=", "POM="))], material)

    def test_labpbr_preserves_continued_java_properties(self):
        self.render_fixture()
        preset = self.classic / PRESET
        preset.parent.mkdir()
        # La première occurrence de POM appartient à la valeur de OTHER.
        other = "OTHER=one\\\n  POM=second\n"
        mode = "RP_MODE=\\\n  2\n"
        preset.write_text(other + mode)
        settings = dict(self.c.graphics(), engine="omega", shader="unbound", quality="low")
        for texture in ("modernarch", "vanilla"):
            self.c.set_graphics("classic", dict(settings, texture=texture), silent)
            self.launch_env("classic")
            text = preset.read_text()
            self.assertIn(other, text)
            if texture == "modernarch":
                self.assertIn("RP_MODE=3\n", text)
                self.assertIn("POM=false\n", text)
                self.assertNotIn("  2\n", text)
            else:
                self.assertIn(mode, text)
                self.assertNotIn("POM=false", text)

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
        for key in ["mario-deluxe", "mario-world", "creative", "rpg", "aether", "cobblemon", "classic", "..", "/tmp",
                    "skins", "faithful", "staytrue", "mario"]:
            with self.assertRaises(ValueError):
                self.c.install(key, silent)
        for key in ["end", "silta"]:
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
            if key == "silta":
                self.assertNotIn("faithful", self.c.extras(key))
                self.assertIn(src["file"], (self.c.profile(key)/"options.txt").read_text())
        self.visual.assert_not_called()

    def test_visual_promotion_reuse_and_integrity(self):
        key = "silta"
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
            self.c.install("silta", silent)
        self.assertFalse((self.c.profile("silta") / ".actif").is_symlink())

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
        self.c.set_graphics("classic", dict(self.c.graphics(), texture="faithful"), silent)
        game = self.c.prepare("terralith", "Thomson")
        self.assertEqual((skins / "Thomson.png").read_bytes(), b"mine")
        self.assertFalse((skins / "Thomson2.png").exists())
        self.assertIn("Faithful", (game/"options.txt").read_text())
        self.assertIn("lithostitched", " ".join(p.name for p in (game/".session/mods").iterdir()))
        self.c.set_graphics("classic", self.c.default_graphics("classic"), silent)
        self.c.prepare("terralith", "Thomson")
        self.assertNotIn("Faithful", (game/"options.txt").read_text())
        self.assertEqual((skins / "Thomson.png").read_bytes(), b"mine")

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

    def render_fixture(self):
        for name, spec in {"fabric-api": self.c.files["fabric-api"], **self.c.render_files}.items():
            if name == "complementary-unbound":
                data = archive({"shaders/shaders.properties": b"profile.LOW=TEST"})
            else:
                data = archive({"fabric.mod.json": {"id": name, "version": spec["version"]}})
            algorithm = "sha512" if "sha512" in spec else "sha256"
            spec.update(size=len(data))
            spec[algorithm] = hashlib.new(algorithm, data).hexdigest()
            self.mock_data[spec["file"]] = data

    def launch_env(self, key):
        env = {"HOME": "classic", "JAVA_TOOL_OPTIONS": "-Dkeep=1 " + self.base.JVM_OPTIONS,
               "_JAVA_OPTIONS": "-Dother=2"}
        with patch.object(self.base, "launcher_env", return_value=env), \
                patch.object(self.base, "check_java25"), patch.object(self.base, "check_updates"):
            return port.prepare_launch(self.base, self.c, key)[1]

    def test_graphics_omega_and_restore_classic(self):
        self.render_fixture()
        options = self.classic / "options.txt"
        options.write_text('version:5023\nrenderDistance:23\nresourcePacks:["vanilla","file/mine.zip"]\n')
        iris = self.classic / "config/iris.properties"
        iris.write_text("shaderPack=mine.zip\nenableShaders=false\n")
        preset = self.classic / PRESET
        preset.parent.mkdir()
        preset.write_bytes(b"MY_OPTION=2\r\n")
        for mod in ("mine", "sodium", "iris", "fabric-api", "couchcraft_omega"):
            (self.mod.parent / (mod + ".jar")).write_bytes(archive({"fabric.mod.json": {"id": mod}}))
        originals = {p.name: p.read_bytes() for p in self.mod.parent.iterdir()}
        settings = dict(self.c.graphics("classic"), engine="omega", shader="reimagined",
                        texture="staytrue", backend="vulkan", distance="12")
        self.c.set_graphics("classic", settings, silent)
        self.assertIn("renderDistance:23", options.read_text())
        env = self.launch_env("classic")
        session = self.c.render_root / ".session/mods"
        expected = {"mine.jar", self.lan.name, self.c.files["fabric-api"]["file"]}
        expected.update(self.c.render_files[k]["file"] for k in ("iris", "sodium", "couchcraft_omega"))
        self.assertEqual({p.name for p in session.iterdir()}, expected)
        self.assertEqual(env["HOME"], "classic")
        self.assertEqual(env["JAVA_TOOL_OPTIONS"], "-Dkeep=1")
        self.assertIn(f'-Dother=2 -Dfabric.modsFolder="{session}" -Dfabric.addMods=', env["_JAVA_OPTIONS"])
        self.assertIn('preferredGraphicsBackend:"vulkan"', options.read_text())
        self.assertIn('renderDistance:12', options.read_text())
        self.assertIn("Stay_True_", options.read_text())
        self.assertIn("enableShaders=true", iris.read_text())
        self.assertIn("SHADER_STYLE=1", preset.read_text())
        self.assertIn("MY_OPTION=2", preset.read_text())
        options.write_text(options.read_text() + "key_key.jump:key.keyboard.k\n")
        iris.write_text(iris.read_text() + "custom=true\n")
        with patch("catalogue.fetch", side_effect=AssertionError):
            self.c.set_graphics("classic", dict(settings, shader="unbound", quality="ultra"), silent)
            self.launch_env("classic")
            self.assertIn("SHADER_STYLE=4", preset.read_text())
            self.c.set_graphics("classic", self.c.default_graphics("classic"), silent)
            env = self.launch_env("classic")
        self.assertIn(self.base.JVM_OPTIONS, env["JAVA_TOOL_OPTIONS"])
        self.assertEqual(env["_JAVA_OPTIONS"], f'-Dother=2 -Dfabric.addMods="{port.RECONNECT}"')
        self.assertFalse(session.exists())
        self.assertIn("renderDistance:23", options.read_text())
        self.assertIn("file/mine.zip", options.read_text())
        self.assertNotIn("preferredGraphicsBackend", options.read_text())
        self.assertIn("key_key.jump:key.keyboard.k", options.read_text())
        self.assertIn("shaderPack=mine.zip", iris.read_text())
        self.assertIn("custom=true", iris.read_text())
        self.assertEqual(preset.read_bytes(), b"MY_OPTION=2\r\n")
        self.assertFalse((self.c.render_root / "classic.origine.json").exists())
        self.assertEqual(originals, {p.name: p.read_bytes() for p in self.mod.parent.iterdir()})

    def test_graphics_all_automatic_profiles_and_lan_opt_out(self):
        self.render_fixture()
        self.lan.rename(self.lan.with_suffix(".jar.disabled"))
        keys = [e["id"] for e in self.c.entries() if e["status"] == "available"]
        values = dict(self.c.graphics(), engine="omega", shader="unbound", texture="staytrue")
        self.c.set_graphics("classic", values, silent)
        for key in keys:
            with self.subTest(key=key):
                self.c.install(key, silent)
                with patch("catalogue.fetch", side_effect=AssertionError):
                    env = self.launch_env(key)
                game = self.c.profile(key)
                self.assertEqual(Path(env["HOME"]), self.base.ROOT / "profils" / key)
                self.assertIn(str(game / ".session/mods"), env["_JAVA_OPTIONS"])
                mods = {p.name for p in (game / ".session/mods").iterdir()}
                self.assertIn(self.c.files["fabric-api"]["file"], mods)
                self.assertNotIn(self.base.MOD, mods)
                self.assertNotIn(self.base.LAN_MOD, mods)
                for mod in ("couchcraft_omega", "sodium", "iris"):
                    self.assertIn(self.c.render_files[mod]["file"], mods)
                self.assertEqual(self.c.graphics(), values)
                self.assertEqual("Stay_True_" in (game / "options.txt").read_text(),
                                 key not in {"anaglyph", "silta", "city"})
        self.c.set_graphics("classic", self.c.default_graphics("classic"), silent)
        for key in keys:
            with self.subTest(reset=key):
                game = self.c.profile(key)
                self.launch_env(key)
                self.assertTrue((game / ".session/mods" / self.base.MOD).exists())
                self.assertNotIn("Stay_True_", (game / "options.txt").read_text())
                self.assertFalse((game / "config/iris.properties").exists())
                self.assertFalse((self.c.render_root / (key + ".origine.json")).exists())

    def test_graphics_respects_campaigns_without_changing_shared_preferences(self):
        self.render_fixture()
        values = dict(self.c.graphics(), engine="omega", shader="unbound", texture="modernarch", distance="8")
        filename = self.c.files["modernarch"]["file"]
        self.c.set_graphics("classic", values, silent)
        for key in ("anaglyph", "silta", "rulezero", "city"):
            self.assertEqual(list(dict(self.c.graphics_choices(key)["texture"])), ["default"])
            self.assertEqual(self.c.graphics(key)["texture"], "default")
        self.assertEqual(list(dict(self.c.graphics_choices("rulezero")["shader"])), ["off"])
        spec = self.c.files["rulezero"]
        level = gzip.compress(b"\x0a\x00\x00\x0a\x00\x04Data\x03\x00\x0bDataVersion\x00\x00\x13\x9f\x00\x00")
        (self.c.imports / spec["file"]).write_bytes(archive({
            "map/level.dat": level, "map/resourcepacks/resources.zip": archive({"pack.mcmeta": {}})}))
        self.c.install("rulezero", silent)
        game = self.c.prepare("rulezero", "J1")
        self.assertIn("enableShaders=false", (game / "config/iris.properties").read_text())
        self.assertIn("-ressources.zip", (game / "options.txt").read_text())
        self.assertNotIn(filename, (game / "options.txt").read_text())
        self.assertFalse((game / ".session/resourcepacks" / filename).exists())
        self.assertFalse((game / PRESET).exists())
        self.assertIn("renderDistance:8", (game / "options.txt").read_text())
        for key in ("anaglyph", "silta", "city"):
            self.c.install(key, silent)
            game = self.c.prepare(key, "J1")
            self.assertNotIn(filename, (game / "options.txt").read_text())
            self.assertFalse((game / ".session/resourcepacks" / filename).exists())
            preset = game / PRESET
            self.assertNotIn("RP_MODE=", preset.read_text())
            self.assertNotIn("POM=", preset.read_text())
        with self.assertRaises(ValueError):
            self.c.set_graphics("silta", self.c.graphics("silta"), silent)
        self.assertIn(self.c.files["silta-resources"]["file"], (self.c.prepare("silta", "J1") / "options.txt").read_text())
        self.c.install("phare", silent)
        self.assertEqual(self.c.graphics("phare"), values)
        self.assertIn(filename, (self.c.prepare("phare", "J1") / "options.txt").read_text())
        self.assertEqual(self.c.graphics("silta")["shader"], "unbound")
        self.assertEqual(self.c.graphics(), values)

    def test_old_profile_extras_never_override_shared_appearance_or_download_again(self):
        self.c.install("phare", silent)
        bundle, state = self.c.state("phare")
        manifest = bundle / "manifest.json"
        state["extras"] = ["skins", "faithful"]
        pack = self.c.files["faithful-32x"]["file"]
        loader = self.c.files["customskinloader"]["file"]
        state["packs"] = [pack]
        for filename in ("resourcepacks/" + pack, "mods/" + loader, "skins/armure.png"):
            (bundle / filename).write_bytes(b"anciennes options")
            state["files"][filename] = cat.checksum(bundle / filename)
        manifest.write_bytes(cat.json_bytes(state))
        self.assertEqual(self.c.extras("phare"), {"skins": False})
        with patch("catalogue.fetch", side_effect=AssertionError):
            game = self.c.prepare("phare", "J1")
            self.assertNotIn("Faithful", (game / "options.txt").read_text())
            self.assertFalse((game / ".session/resourcepacks" / pack).exists())
            self.assertFalse((game / ".session/mods" / loader).exists())
            self.assertEqual(json.loads(manifest.read_text()), state)
            self.c.update("phare", silent)
            self.assertEqual(self.c.state("phare")[1]["extras"], [])

    def test_migration_uses_classic_once_and_preserves_old_graphics_files(self):
        self.c.install("phare", silent)
        self.download.reset_mock()
        folder = self.c.render_root
        previous = {"classic.json": dict(self.c.graphics(), distance="12"),
                    "phare.json": dict(self.c.graphics("phare"), distance="32", texture="faithful")}
        for name, old in previous.items():
            (folder / name).write_bytes(cat.json_bytes(old))
        self.assertEqual(self.c.graphics("phare")["distance"], "12")
        self.assertEqual(self.c.graphics("phare")["texture"], "vanilla")
        self.assertFalse((folder / "global.json").exists())
        self.c.set_graphics("classic", dict(self.c.graphics(), distance="24"), silent)
        self.assertEqual(json.loads((folder / "global.json").read_text())["distance"], "24")
        self.assertEqual(self.c.graphics("phare")["distance"], "24")
        for name, old in previous.items():
            self.assertEqual((folder / name).read_bytes(), cat.json_bytes(old))
        self.c.set_graphics("classic", self.c.default_graphics("classic"), silent)
        self.assertEqual(self.c.graphics("phare")["distance"], "default")
        self.download.assert_not_called()

    def test_unexpected_graphics_symlinks_are_never_followed(self):
        path = self.c.render_root / "global.json"
        path.symlink_to(self.original)
        with self.assertRaises(ValueError):
            self.c.graphics("phare")
        with self.assertRaises(ValueError):
            self.c.set_graphics("classic", self.c.default_graphics("classic"), silent)

    def test_graphics_recovery_ssh(self):
        (self.c.render_root / "classic.json").write_text("illisible")
        for args in (["--defaut"], ["classic", "--defaut"]):
            with patch("sys.argv", ["catalogue_port.py", "graphismes", *args]), \
                    patch.object(port, "load_base", return_value=self.base), patch("builtins.print"), \
                    patch("platform.machine", return_value="x86_64"), patch("shutil.which", return_value="ok"):
                port.main()
            self.assertEqual(self.c.graphics("classic"), self.c.default_graphics("classic"))
            self.assertEqual(self.c.graphics("phare"), self.c.default_graphics("phare"))
        self.download.assert_not_called()

    def test_graphics_cache_failure_and_repair(self):
        self.render_fixture()
        prior = dict(self.c.graphics("classic"), distance="8")
        self.c.set_graphics("classic", prior, silent)
        new = dict(prior, engine="omega", shader="unbound")
        filename = self.c.render_files["iris"]["file"]
        cache = self.c.render_root / "cache" / filename
        correct = self.mock_data[filename]
        self.mock_data[filename] = b"0" * len(correct)
        with self.assertRaisesRegex(ValueError, "Empreinte"):
            self.c.set_graphics("classic", new, silent)
        self.assertEqual(self.c.graphics("classic"), prior)
        self.assertFalse(cache.exists())
        self.mock_data[filename] = correct
        self.c.set_graphics("classic", new, silent)
        cache.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "réparer"):
            self.launch_env("classic")
        self.c.set_graphics("classic", new, silent)
        self.assertEqual(cache.read_bytes(), correct)
        cache.unlink()
        cache.symlink_to(self.original)
        with self.assertRaisesRegex(ValueError, "lien"):
            self.c.set_graphics("classic", new, silent)

    def test_graphics_rollback_and_uninstall(self):
        self.render_fixture()
        old = self.classic / "options.txt"
        old.write_text("version:5023\nrenderDistance:18\n")
        new = dict(self.c.graphics("classic"), engine="omega", shader="unbound", distance="8")
        self.c.set_graphics("classic", new, silent)
        write = self.base.write_atomic

        def fail_iris(path, content):
            if path.name == "iris.properties":
                raise OSError("Disque plein")
            write(path, content)

        with patch.object(self.base, "write_atomic", side_effect=fail_iris), self.assertRaises(OSError):
            self.launch_env("classic")
        self.assertEqual(old.read_text(), "version:5023\nrenderDistance:18\n")
        self.assertFalse((self.c.render_root / "classic.origine.json").exists())
        self.launch_env("classic")
        self.assertIn("renderDistance:8", old.read_text())
        with patch("builtins.print"):
            port.install(self.base, remove=True)
        self.assertIn("renderDistance:18", old.read_text())
        self.assertFalse((self.classic / "config/iris.properties").exists())
        self.assertFalse((self.c.render_root / ".session").exists())

    def test_java_isolation_only_for_catalogue_with_shared_controller_support(self):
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
        self.assertEqual(classic_env, {"HOME": "classic", "COUCHCRAFT_INPUT_MOD": str(port.RECONNECT),
                                      "_JAVA_OPTIONS": f'-Dfabric.addMods="{port.RECONNECT}"'})

    def test_lock_versions_and_urls(self):
        specs = json.loads(cat.LOCK.read_text())["artifacts"]
        for key, spec in specs.items():
            with self.subTest(artifact=key):
                if spec.get("local") or "visual" in spec or "sans_musique" in spec:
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
