"""VoxLink Fabric, assemblage des sessions hors réseau et sans exécution des JAR."""
import hashlib
import json
import os
import unittest
from unittest.mock import patch

import catalogue_port
import test_catalogue as fixtures
import voice
import voxlink_config
import voxlink_fabric as fabric


def mod(identifier, version="1", **fields):
    return fixtures.archive({"fabric.mod.json": dict(id=identifier, version=version, **fields)})


class VoxLinkFabric(unittest.TestCase):
    def setUp(self):
        self.f = f = fixtures.Profiles()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.addCleanup(f.tearDown)
        f.render_fixture()
        self.c = f.c
        self.game = self.c.storage
        self.mods = self.game / "mods"
        self.config = self.game / "config/voxlink.json"
        self.api = self.c.files["fabric-api"]
        self.vox = f.base.ROOT / "voxlink" / fabric.SPEC["file"]
        self.serve(fabric.SPEC, mod("voxlink", "1.2.4-26.3"))

    @property
    def cache(self):
        return self.c.render_root / "cache" / self.api["file"]

    def serve(self, spec, data):
        self.f.mock_data[spec["file"]] = data
        changed = patch.dict(spec, size=len(data), sha512=hashlib.sha512(data).hexdigest())
        changed.start()
        self.addCleanup(changed.stop)

    def test_classic_cache_and_voice_never_install_into_personal_mods(self):
        self.serve(voice.SPEC, mod("voicechat", "2.6.28+26.3"))
        voice.save(self.c, dict(voice.DEFAULTS, enabled=True))
        env = self.f.launch_env("classic")
        previous = env.copy()
        before = set(self.mods.iterdir())
        self.f.download.reset_mock()
        paths = fabric.mods(self.c, "classic", env)
        self.assertEqual(paths, [self.vox, self.cache])
        self.assertEqual(env, previous)
        self.assertEqual(self.f.download.call_count, 2)
        with patch("catalogue.fetch", side_effect=AssertionError):
            self.assertEqual(fabric.mods(self.c, "classic", env), paths)
        self.assertEqual(set(self.mods.iterdir()), before)
        self.assertFalse(json.loads(self.config.read_text())["logUploadEnabled"])
        voice.add_mods(env, paths)
        final = env["_JAVA_OPTIONS"]
        self.assertEqual(final.count("-Dfabric.addMods="), 1)
        self.assertIn("-Dother=2", final)
        self.assertIn(os.pathsep.join([env["COUCHCRAFT_VOICE_MODS"], *map(str, paths)]), final)

    def test_omega_and_profile_use_api_in_active_session_only(self):
        self.c.set_graphics("classic", dict(self.c.graphics(), engine="omega", shader="unbound"), fixtures.silent)
        self.c.install("phare", fixtures.silent)
        for key in ("classic", "phare"):
            with self.subTest(key=key):
                env = self.f.launch_env(key)
                root = self.c.render_root if key == "classic" else self.c.profile(key)
                game = self.game if key == "classic" else self.c.profile(key)
                inactive = game / "mods/other.jar"
                inactive.write_bytes(mod("voxlink"))
                self.assertTrue((root / ".session/mods" / self.api["file"]).is_file())
                self.assertEqual(fabric.mods(self.c, key, env), [self.vox])
                self.assertTrue((game / "config/voxlink.json").is_file())
                self.assertTrue(inactive.exists())
                inactive.unlink()

    def test_local_host_option_respects_voxlink_preferences_and_does_not_persist(self):
        for preference in (None, True, False):
            with self.subTest(preference=preference):
                data = {} if preference is None else {"offlineMode": preference}
                self.config.write_text(json.dumps(data))
                if preference is False:
                    before = self.config.read_bytes()
                    with self.assertRaises(voxlink_config.LocalProfilesDisabled):
                        fabric.mods(self.c, "classic", {}, local_profiles=True)
                    self.assertEqual(self.config.read_bytes(), before)
                else:
                    fabric.mods(self.c, "classic", {}, local_profiles=True)
                fabric.mods(self.c, "classic", {})
                self.assertIs(json.loads(self.config.read_text()).get("offlineMode"), preference)

    def test_isolated_skin_loader_and_api_components_are_not_the_full_api(self):
        self.c.render_root = self.c.render_root / "avec espace"
        session = self.c.render_root / ".session/mods"
        session.mkdir(parents=True)
        (session / "skin.jar").write_bytes(mod("customskinloader-bootstrap"))
        (session / "base.jar").write_bytes(mod("fabric-api-base"))
        (self.mods / "personal.jar").write_bytes(mod("fabric-api"))
        env = {}
        catalogue_port.isolate_mods(env, self.c.render_root)
        self.assertEqual(fabric.mods(self.c, "classic", env), [self.vox, self.cache])
        self.assertEqual(fabric.mods(self.c, "classic", {}), [self.vox])
        (session / "another.jar").write_bytes(mod("couchcraft_online"))
        with self.assertRaises(fabric.Conflict):
            fabric.mods(self.c, "classic", env)

    def test_conflicts_before_download_even_after_finding_api(self):
        (self.mods / "a.jar").write_bytes(mod("fabric-api"))
        for payload in (mod("voxlink"), mod("couchcraft_online"), mod("other", provides=["voxlink"])):
            (self.mods / "b.jar").write_bytes(payload)
            with self.assertRaises(fabric.Conflict):
                fabric.mods(self.c, "classic", {})
        self.f.download.assert_not_called()
        self.assertFalse(self.config.exists())
        (self.mods / "b.jar").rename(self.mods / "b.jar.disabled")
        (self.mods / ".hidden.jar").write_bytes(mod("voxlink"))
        self.assertEqual(fabric.mods(self.c, "classic", {}), [self.vox])

    def test_incomplete_or_corrupt_download_is_never_published(self):
        data = self.f.mock_data[self.vox.name]
        for wrong in (data[:-1], b"x" * len(data)):
            self.f.mock_data[self.vox.name] = wrong
            with self.assertRaises(ValueError):
                fabric.mods(self.c, "classic", {})
            self.assertFalse(self.vox.exists())
            self.assertFalse(self.config.exists())
        self.f.mock_data[self.vox.name] = data
        fabric.mods(self.c, "classic", {})
        self.cache.write_bytes(b"corrompu")
        with patch("catalogue.fetch", side_effect=OSError("interruption")), self.assertRaises(OSError):
            fabric.mods(self.c, "classic", {})
        self.assertEqual(self.cache.read_bytes(), b"corrompu")
        self.assertEqual(fabric.mods(self.c, "classic", {}), [self.vox, self.cache])
        self.assertEqual(self.cache.read_bytes(), self.f.mock_data[self.cache.name])

    def test_valid_hash_is_not_enough_for_either_mod(self):
        for spec, dest in ((fabric.SPEC, self.vox), (self.api, self.cache)):
            for data in (mod("other", spec["version"]), mod(spec["mod_id"], "wrong"), b"broken zip"):
                with self.subTest(file=dest.name), patch.dict(
                        spec, size=len(data), sha512=hashlib.sha512(data).hexdigest()), patch.dict(
                        self.f.mock_data, {dest.name: data}):
                    with self.assertRaises(ValueError):
                        fabric.mods(self.c, "classic", {})
                    self.assertFalse(dest.exists())
                    self.assertFalse(self.config.exists())

    def test_cache_link_is_not_replaced_or_followed(self):
        self.vox.parent.mkdir()
        self.vox.symlink_to(self.f.original)
        with self.assertRaises(ValueError):
            fabric.mods(self.c, "classic", {})
        self.f.download.assert_not_called()
        self.assertTrue(self.vox.is_symlink())
