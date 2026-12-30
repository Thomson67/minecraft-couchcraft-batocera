"""Campagnes installées mais jamais lancées. Seul Minecraft classique est prêt."""
import hashlib
import json
from pathlib import Path
import threading
import unittest
from unittest.mock import patch

import comptes
import langues
import lancement
import microsoft_auth
import online
import preparation_jeu
import test_catalogue
import test_comptes
import test_lancement
import test_voxlink_fabric
import voxlink_fabric


class FirstCampaign(unittest.TestCase):
    def setUp(self):
        self.s = s = test_lancement.Sessions()
        s.setUp()
        self.addCleanup(s.doCleanups)
        self.f, self.manager = s.fixture, s.manager
        s.prepare_files(s.data)
        self.f.render_fixture()
        self.backups = self.manager.folder / "sauvegardes"
        self.originals = {p: p.read_bytes() for p in (
            self.f.original, s.data / "launcher_settings.json", s.argfile, s.argfile.parent / "instance.json")}
        self.user = test_comptes.example()
        (s.root / comptes.CONFIG).write_text(self.user.client_id)
        self.accounts = self.manager._accounts = comptes.Accounts(s.root, s.root / "run")
        self.enterContext(patch.object(microsoft_auth, "_request", side_effect=AssertionError))
        self.read = self.enterContext(patch("telechargements_jeu.Cache.read", side_effect=AssertionError))
        self.enterContext(patch("telechargements_jeu.Cache._download", side_effect=AssertionError))
        # Le vrai préparateur vérifie les métadonnées et l'empreinte du JAR simulé.
        spec = voxlink_fabric.SPEC
        jar = test_voxlink_fabric.mod(spec["mod_id"], spec["version"])
        self.f.mock_data[spec["file"]] = jar
        self.enterContext(patch.dict(spec, size=len(jar), sha512=hashlib.sha512(jar).hexdigest()))

    def tearDown(self):
        self.read.assert_not_called()
        for path, before in self.originals.items():
            self.assertEqual(path.read_bytes(), before)
        self.assertFalse((self.s.data / "game.log").exists())
        self.assertFalse((self.manager.storage / "config/voxlink.json").exists())

    def campaign(self, key):
        self.manager.install(key, test_catalogue.silent)
        item = next(entry for entry in self.manager.entries() if entry["id"] == key)
        env = self.f.launch_env(key)
        data = Path(env["HOME"]) / ".clauncher"
        instance = data / "instances" / self.s.base.INSTANCE
        self.assertFalse((instance / "java-args.argfile").exists())
        # Distinguer les choix de l'instance des paramètres du classique déjà prêt.
        for path in (data / "launcher_settings.json", instance / "instance.json"):
            path.write_text(json.dumps(dict(json.loads(path.read_text()), nickname="Camille")))
        profile = self.manager.profile(key)
        level = profile / "saves" / self.manager.files[key]["world"] / "level.dat"
        self.originals[level] = level.read_bytes()
        preparation_jeu.ensure(self.manager, key, env)
        return online.Rooms(self.manager, item, langues.Text("fr")), env, level

    def simulate(self, game, username):
        # L'exécutable Java factice de Sessions restitue les paramètres réellement reçus.
        with patch.object(self.s.base, "start_input_helper"), patch("sortie.start"):
            game.play()
        key = game.rooms.key
        data = Path(game.env["HOME"]) / ".clauncher"
        args, options = json.loads((data / "game.log").read_text())
        profile = self.manager.profile(key)
        self.assertEqual(Path(args[args.index("--gameDir") + 1]).resolve(), profile)
        self.assertIn(str(profile / ".session/mods"), options)
        self.assertIn("-Xmx4096M", args)  # La fixture classique utilise 3072 Mio.
        self.assertEqual(args[args.index("--username") + 1], username)
        self.assertEqual(args[args.index("--version") + 1], test_lancement.VERSION)
        self.assertEqual(self.manager.wardrobe.nickname(key), "Camille")
        self.assertEqual(self.manager.last_mode(), key)
        return args, options

    def test_public_host_on_first_launch_with_campaign_limits_and_backup(self):
        for key, limit in (("anaglyph", 2), ("last-adventure", 4)):
            with self.subTest(key=key):
                rooms, env, level = self.campaign(key)
                host = dict(role="host", name="Couchcraft", public=True, password="", limit=limit)
                with self.assertRaisesRegex(ValueError, "champs du salon"):
                    rooms.prepare(env, dict(host, limit=limit + 1))
                self.assertFalse(list(self.backups.glob(f"online-{key}-*")))
                game = rooms.prepare(env, host)
                self.addCleanup(game.close)
                tag = online.profile_tag(self.manager, key)
                self.assertEqual(game.request[:6], ("host", tag + "Couchcraft", str(limit), "1", "", tag))
                # La copie doit déjà exister avant tout démarrage du jeu.
                backup, = self.backups.glob(f"online-{key}-*")
                copy = backup / level.relative_to(self.manager.profile(key))
                self.assertEqual(copy.read_bytes(), self.originals[level])
                self.assertFalse(copy.samefile(level))
                self.assertFalse((backup / "saves/world").exists())
                _, options = self.simulate(game, "Camille")
                self.assertIn(voxlink_fabric.SPEC["file"], options)
                self.assertIn(online.BRIDGE.name, options)

    def test_guest_on_first_launch_keeps_local_identity(self):
        rooms, env, _ = self.campaign("anaglyph")
        game = rooms.prepare(env, dict(role="join", code="ABC234", nickname="Invite"))
        self.assertEqual(game.request[:2], ("join", "ABC234"))
        self.simulate(game, "Invite")
        self.assertFalse(self.backups.exists())

    def test_solo_microsoft_on_first_launch_without_voxlink(self):
        with patch.object(microsoft_auth, "login", return_value=self.user):
            self.accounts.login(None, threading.Event())
        rooms, env, _ = self.campaign("last-adventure")
        game = rooms.prepare(env, dict(role="play"))
        self.assertIsNone(game.request)
        args, options = self.simulate(game, self.user.name)
        self.assertIn(lancement.SESSION_MAIN, args)
        self.assertEqual(args[args.index("--uuid") + 1], self.user.uuid)
        self.assertNotIn(self.user.token, repr(args) + repr(game.env))
        self.assertNotIn(voxlink_fabric.SPEC["file"], options)
        self.assertNotIn(online.BRIDGE.name, options)
        self.assertFalse(self.backups.exists())
