"""Parcours VoxLink Fabric hors ligne, avec profils et processus temporaires."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import catalogue
import catalogue_port
import langues
import lancement
import reseau
import online
import test_catalogue
import test_lancement
import voxlink
import voxlink_config
import voxlink_fabric

HOST = dict(role="host", name="Mon salon", password="test-42", public=False, limit=4)
JOIN = dict(role="join", code="abc234", password="test-42")


class Online(unittest.TestCase):
    def setUp(self):
        session = test_lancement.Sessions()
        session.setUp()
        self.addCleanup(session.doCleanups)
        self.s = session
        self.f = session.fixture
        self.manager = session.manager
        self.base = session.base
        self.env = session.env
        self.rooms = self.backend("classic")
        self.tag = online.profile_tag(self.manager, "classic")
        self.room = dict(code="ABC234", name=self.tag + "Mon salon", hasPassword=True,
                         gameVersion="26.3", loader="fabric", currentPlayers=1, maxPlayers=4)
        self.client = self.rooms.client
        fake = patch("voxlink_fabric.mods", return_value=[Path("VoxLink Fabric.jar"), Path("fabric-api.jar")])
        self.install = fake.start()
        self.addCleanup(fake.stop)

    def backend(self, key):
        item = next(item for item in self.manager.entries() if item["id"] == key)
        rooms = online.Rooms(self.manager, item, langues.Text("fr"))
        return rooms

    def test_partial_profile_or_disabled_lan_never_opens_room(self):
        for args in (HOST, JOIN):
            with self.assertRaisesRegex(ValueError, "JOUER"):
                self.rooms.prepare(self.env, args)
        self.s.prepare_files(self.s.data)
        self.f.lan.rename(self.f.lan.with_suffix(".jar.disabled"))
        with self.assertRaisesRegex(ValueError, "LAN"):
            self.rooms.prepare(self.env, HOST)
        self.install.assert_not_called()

    def test_install_includes_only_our_bridge_and_never_voxlink_binary(self):
        with patch("builtins.print"):
            catalogue_port.install(self.base)
        root = self.base.ROOT / "bibliotheque"
        for name in ("online.py", "online_ui.py", "voxlink.py", "voxlink_fabric.py", "voxlink_config.py", "couchcraft-online.jar"):
            self.assertTrue((root / name).is_file())
        self.assertFalse((self.base.ROOT / "voxlink").exists())
        self.assertFalse((root / "voice_channel.py").exists())
        self.assertEqual(catalogue.checksum(root / online.BRIDGE.name), online.BRIDGE_SHA)
        with ZipFile(online.BRIDGE) as jar:
            self.assertEqual([x for x in jar.namelist() if x.endswith(".class")],
                             ["fr/couchcraft/online/OnlineWorld.class",
                              "fr/couchcraft/online/mixin/HostBridgeStart.class"])
            meta = json.loads(jar.read("fabric.mod.json"))
            self.assertEqual(meta["mixins"], ["couchcraft-online.mixins.json"])
            config = json.loads(jar.read(meta["mixins"][0]))
            self.assertEqual(config["package"], "fr.couchcraft.online.mixin")
            self.assertEqual(config["client"], ["HostBridgeStart"])
            self.assertEqual(config["injectors"]["defaultRequire"], 1)
            self.assertTrue(config["required"])
            self.assertEqual(meta["depends"]["minecraft"], "26.3")
            self.assertEqual(meta["depends"]["voxlink"], "=" + voxlink_fabric.SPEC["version"])
            self.assertEqual(meta["entrypoints"]["client"], ["fr.couchcraft.online.OnlineWorld"])
        self.assertNotIn(online.BRIDGE.name, str(self.f.launch_env("classic")))

    def test_public_backup_before_launch_private_default_no_backup(self):
        self.s.prepare_files(self.s.data)
        backups = self.manager.folder / "sauvegardes"
        game = self.rooms.prepare(self.env, HOST)
        self.assertEqual(game.request[:4], ("host", self.tag + "Mon salon", "4", "0"))
        self.assertFalse(backups.exists())
        with self.assertRaises(ValueError):
            self.rooms.prepare(self.env, dict(HOST, public="no"))
        with self.assertRaises(ValueError):
            self.rooms.prepare(self.env, dict(HOST, public=True))
        game = self.rooms.prepare(self.env, dict(HOST, public=True, password=""))
        self.assertEqual(game.request[3:5], ("1", ""))
        self.assertEqual([p.read_bytes() for p in backups.glob("online-classic-*/saves/world")],
                         [self.f.original.read_bytes()])
        with patch.object(self.manager, "_snapshot", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.rooms.prepare(self.env, dict(HOST, public=True, password=""))

    def test_local_profiles_require_explicit_host_consent_each_time(self):
        self.s.prepare_files(self.s.data)
        options = dict(local_profiles=True, local_confirmed=True)
        for invalid in (dict(HOST, local_profiles=True), dict(HOST, local_confirmed=True),
                        dict(HOST, local_profiles=1, local_confirmed=True),
                        dict(HOST, local_profiles=True, local_confirmed="1"),
                        dict(JOIN, **options), dict(role="lan", **options)):
            with self.assertRaises(ValueError):
                self.rooms.prepare(self.env, invalid)
        self.install.assert_not_called()
        for public in (False, True):
            values = dict(HOST, public=public, password="" if public else "test-42")
            with patch.object(self.manager, "_snapshot") as backup:
                game = self.rooms.prepare(self.env, dict(values, **options))
                self.assertEqual(backup.call_count, int(public))
                self.assertEqual(game.request[10], "local-public" if public else "local-private")
                self.assertEqual(game.request[3], "1" if public else "0")
                self.assertTrue(self.install.call_args.kwargs["local_profiles"])
                self.assertNotIn(game.request[10], repr(game.env) + repr(game.command))
                game.close()
                self.assertIsNone(game.request)
                self.assertEqual(len(self.rooms.prepare(self.env, values).request), 10)
                self.assertFalse(self.install.call_args.kwargs["local_profiles"])
        self.install.side_effect = voxlink_config.LocalProfilesDisabled
        with self.assertRaisesRegex(ValueError, "profils locaux"):
            self.rooms.prepare(self.env, dict(HOST, **options))

    def test_survival_profiles_and_each_card_have_distinct_tags(self):
        tags = {self.tag}
        for key in ("anaglyph", "minuit", "ferme", "phare", "survie-ferme-dungeons"):
            self.manager.install(key, test_catalogue.silent)
            tag = online.profile_tag(self.manager, key)
            self.f.launch_env(key)
            self.assertNotEqual(tag, self.tag)
            self.assertEqual(tag, online.profile_tag(self.manager, key))
            self.assertNotIn(tag, tags)
            tags.add(tag)
            self.assertEqual(len(tag), 9)
        folder = self.manager.storage / "mods"
        (folder / "test.jar").write_bytes(test_catalogue.archive({"fabric.mod.json": {"id": "iris"}}))
        self.assertEqual(self.tag, online.profile_tag(self.manager, "classic"))
        (folder / "test.jar").write_bytes(test_catalogue.archive({"fabric.mod.json": {"id": "gameplay"}}))
        self.assertNotEqual(self.tag, online.profile_tag(self.manager, "classic"))

    def test_lobby_filters_privacy_and_mismatches(self):
        public = dict(self.room, hasPassword=False)
        response = [public, self.room, dict(public, visible=False),
            dict(public, gameVersion="26.2"), dict(public, name="unknown"),
            dict(public, name=self.tag + "<b>"), dict(public, code="1234"),
            dict(public, loader="forge"), dict(public, name="BC123412345678 Mon salon"), None]
        with patch.object(self.client, "lobby", return_value=response):
            rows = self.rooms.query("lobby")
        self.assertEqual([row["name"] for row in rows], ["Mon salon"])
        self.assertEqual(rows[0]["currentPlayers"], 1)
        with patch.object(self.client, "lobby", side_effect=voxlink.DirectoryError):
            with self.assertRaisesRegex(ValueError, "Connexion"):
                self.rooms.query("lobby")

    def test_password_only_in_anonymous_pipe_and_history_only_on_success(self):
        self.s.prepare_files(self.s.data)
        game = self.rooms.prepare(self.env, JOIN)
        self.assertEqual(game.request[:5], ("join", "ABC234", "0", "0", "test-42"))
        self.assertNotIn("--quickPlayMultiplayer", game.command)
        self.assertNotIn("ABC234", repr(game.command))
        self.assertNotIn(JOIN["password"], repr(game.env))
        self.assertNotIn(JOIN["password"], repr(game.command))
        self.assertFalse(self.rooms.history.exists())
        self.s.java.write_text(f"""#!{sys.executable}
from pathlib import Path
import os, sys
fields = Path("/proc/self/fd", os.environ["COUCHCRAFT_ONLINE_FD"]).read_text().splitlines()
assert len(fields) == 10 and fields[0] == "join" and fields[1] == "ABC234"
assert fields[4] == "test-42" and fields[4] not in repr(os.environ) + repr(sys.argv)
folder = Path(os.environ["COUCHCRAFT_ONLINE_DIR"])
assert list(folder.iterdir()) == [] and folder.stat().st_mode & 0o777 == 0o700
(folder / "joined").write_text(fields[1] + chr(10) + "V" + fields[5][1:] + "Mon salon" + chr(10) + "1")
""")
        with patch.object(self.base, "start_input_helper"):
            game.play()
        self.assertIsNone(game.request)
        self.assertFalse(Path(game.env["COUCHCRAFT_ONLINE_DIR"]).exists())
        self.assertNotIn(JOIN["password"], self.rooms.history.read_text())
        self.assertTrue(self.rooms.saved()[0]["voice"])
        self.assertTrue(self.rooms.saved()[0]["hasPassword"])
        self.assertEqual(self.rooms.saved()[0]["name"], "Mon salon")
        self.assertFalse(self.rooms.query("history")[0]["favorite"])
        self.assertTrue(self.rooms.query("favorite", "ABC234")[0]["favorite"])
        self.assertFalse(self.rooms.query("favorite", "ABC234")[0]["favorite"])
        self.assertEqual(self.backend("phare").query("history"), [])

    def test_two_default_installations_have_distinct_stable_guest_identity(self):
        self.s.prepare_files(self.s.data)
        settings = self.s.data / "launcher_settings.json"
        profile = self.s.data / "instances" / self.base.INSTANCE / "instance.json"
        before = [f.read_bytes() for f in (settings, profile, self.f.original)]
        local = lancement.direct_command(self.base, self.s.data)
        with patch("reseau.secrets.token_hex", return_value="abc123"):
            suggestion = self.rooms.guest_name()
        self.assertEqual(suggestion, "Invite_ABC123")
        self.assertIsNone(reseau.settings(self.manager)["nickname"])
        guest = self.rooms.prepare(self.env, dict(JOIN, nickname=suggestion))
        with patch.object(self.base, "start_input_helper"):
            guest.play()
        args, _ = json.loads((self.s.data / "game.log").read_text())
        self.assertEqual(args[args.index("--username") + 1], suggestion)
        self.assertEqual(args[args.index("--uuid") + 1], "158fefa9-ce6a-3f43-900d-71910e15d639")
        self.assertIn(suggestion, self.manager.wardrobe.players())
        self.assertEqual(self.backend("classic").guest_name(), suggestion)
        self.assertEqual(self.backend("phare").guest_name(), suggestion)
        self.assertFalse(self.rooms.history.exists())
        # Même sur le PC qui vient de rejoindre, héberger ou jouer en local conserve Joueur1.
        host = self.rooms.prepare(self.env, dict(HOST, nickname=suggestion))
        self.assertEqual(host.command, local)
        self.assertEqual(local[local.index("--username") + 1], "Joueur1")
        self.assertEqual(local[local.index("--uuid") + 1], "995f51dc-7c84-392a-9b03-f040c9208a08")
        self.assertEqual([f.read_bytes() for f in (settings, profile, self.f.original)], before)

    def test_custom_name_kept_until_guest_chooses_another_in_a_campaign(self):
        self.manager.install("phare", test_catalogue.silent)
        env = self.f.launch_env("phare")
        data = Path(env["HOME"]) / ".clauncher"
        self.s.prepare_files(data)
        for path in (data / "launcher_settings.json", data / "instances" / self.base.INSTANCE / "instance.json"):
            path.write_text(json.dumps(dict(json.loads(path.read_text()), nickname="Camille")))
        rooms = self.backend("phare")
        self.assertEqual(rooms.guest_name(), "Camille")
        game = rooms.prepare(env, dict(JOIN, nickname="ThomsonP2"))
        self.assertEqual(self.manager.last_mode(), "classic")
        with patch.object(self.base, "start_input_helper"):
            game.play()
        self.assertEqual(self.manager.last_mode(), "phare")
        self.assertEqual(game.command[game.command.index("--username") + 1], "ThomsonP2")
        self.assertEqual(game.command[game.command.index("--uuid") + 1], "1be30ae9-13cc-3678-aedf-77d6ef2c9aa6")
        self.assertEqual(self.manager.wardrobe.nickname("phare"), "Camille")
        self.assertEqual(self.rooms.guest_name(), "ThomsonP2")
        self.s.prepare_files(self.s.data)
        again = self.rooms.prepare(self.env, JOIN)
        again.close()
        self.assertEqual(self.manager.last_mode(), "phare")
        self.assertEqual(again.command[again.command.index("--uuid") + 1], "1be30ae9-13cc-3678-aedf-77d6ef2c9aa6")

    def test_guest_validation_and_failed_join_preserve_saved_name(self):
        self.s.prepare_files(self.s.data)
        reseau.save_guest_name(self.manager, "Initial")
        for name in (None, False, "", "a" * 17, "bad name", "../name", "a\n", "Jérôme", "--host"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.rooms.prepare(self.env, dict(JOIN, nickname=name))
        self.install.assert_not_called()
        self.install.side_effect = voxlink_fabric.Conflict()
        with self.assertRaisesRegex(ValueError, "copie de VoxLink"):
            self.rooms.prepare(self.env, dict(JOIN, nickname="Nouveau"))
        self.assertEqual(self.rooms.guest_name(), "Initial")
        self.assertEqual(self.rooms.saved(), [])

    def test_guest_preference_survives_update_and_never_follows_links(self):
        self.s.prepare_files(self.s.data)
        reseau.save_guest_name(self.manager, "JoueurDeux")
        with patch("builtins.print"):
            catalogue_port.install(self.base)
        self.assertEqual(reseau.settings(catalogue.Catalogue(self.base))["nickname"], "JoueurDeux")
        path = self.manager.folder / "reseau.json"
        path.write_bytes(b"\xff")
        self.assertIsNone(reseau.settings(self.manager)["nickname"])
        path.unlink()
        path.symlink_to(self.f.original)
        with self.assertRaisesRegex(ValueError, "mémoriser"):
            self.rooms.prepare(self.env, dict(JOIN, nickname="ThomsonP2"))
        self.assertTrue(path.is_symlink())
        self.assertEqual(self.f.original.read_bytes(), b"do not touch")

    def test_voice_and_fabric_use_one_list_and_only_host_has_server_flag(self):
        self.s.prepare_files(self.s.data)
        env = dict(self.env, COUCHCRAFT_VOICE_MODS="svc.jar:voice.jar",
                   _JAVA_OPTIONS='-Xms512m -Dfabric.modsFolder="/some path" -Dfabric.addMods="svc.jar:voice.jar"')
        for action in (HOST, JOIN):
            game = self.rooms.prepare(env, action)
            options = game.env["_JAVA_OPTIONS"]
            self.assertEqual(options.count("-Dfabric.addMods="), 1)
            self.assertIn('svc.jar:voice.jar:VoxLink Fabric.jar:fabric-api.jar:', options)
            self.assertIn('couchcraft-online.jar"', options)
            self.assertIn('-Dfabric.modsFolder="/some path"', options)
            self.assertEqual("COUCHCRAFT_VOICE_VOXLINK" in game.env, action == HOST)
            if action == HOST:
                self.assertTrue(game.request[1].startswith(online.voice_tag(self.tag)))
            game.close()
            self.assertIsNone(game.request)
        self.assertNotIn("VoxLink", env["_JAVA_OPTIONS"])

    def test_inputs_before_download_and_redacted_failures(self):
        self.s.prepare_files(self.s.data)
        for args in (dict(HOST, name="x"*12), dict(HOST, name=1), dict(HOST, limit=True),
                     dict(HOST, limit=9), dict(HOST, password="a\nb"), dict(JOIN, code="ABC01O"),
                     dict(JOIN, code="ABCDE"), dict(JOIN, password="a"*33), dict(role="relay")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.rooms.prepare(self.env, args)
        self.install.assert_not_called()
        for error, text in ((voxlink_fabric.ConfigError, "config/voxlink.json"), (ValueError, "fichier")):
            self.install.side_effect = error("private message")
            with self.assertRaisesRegex(ValueError, text) as result:
                self.rooms.prepare(self.env, JOIN)
            self.assertNotIn("private message", str(result.exception))

    def test_cancellation_before_room_and_untrusted_history(self):
        self.s.prepare_files(self.s.data)
        self.client.cancel()
        with self.assertRaises(ValueError):
            self.rooms.prepare(self.env, JOIN)
        self.assertFalse(self.rooms.history.exists())
        game = online.Game(self.rooms, self.env, [])
        path = self.f.root / "joined"
        for text in ("ABC234\nOther room\n1", "XYZ234\n" + self.tag + "Mon salon\n0", "ABC234\n" + self.tag + "<b>\n1"):
            path.write_text(text)
            game._remember(path, "ABC234", self.tag)
            self.assertFalse(self.rooms.history.exists())
