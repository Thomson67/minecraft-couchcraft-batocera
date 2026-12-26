"""Parcours VoxLink hors ligne avec profil temporaire et port local appartenant au faux jeu."""
import json
import os
from pathlib import Path
import socket
import sys
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile

import catalogue
import catalogue_port
import langues
import lancement
import reseau
import online
import survie
import test_catalogue
import test_lancement
import voxlink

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
        self.session = Mock(room=self.room, port=45321)
        self.client.host.return_value = self.client.join.return_value = self.session
        self.client.info.return_value = self.room

    def backend(self, key):
        item = next(item for item in self.manager.entries() if item["id"] == key)
        rooms = online.Rooms(self.manager, item, langues.Text("fr"))
        rooms.client = Mock(spec=voxlink.Client)
        return rooms

    def test_partial_profile_or_disabled_lan_never_opens_room(self):
        for args in (HOST, JOIN):
            with self.assertRaisesRegex(ValueError, "JOUER"):
                self.rooms.prepare(self.env, args)
        self.s.prepare_files(self.s.data)
        self.f.lan.rename(self.f.lan.with_suffix(".jar.disabled"))
        with self.assertRaisesRegex(ValueError, "LAN"):
            self.rooms.prepare(self.env, HOST)
        self.assertFalse(self.client.mock_calls)

    def test_install_includes_only_our_bridge_and_never_voxlink_binary(self):
        with patch("builtins.print"):
            catalogue_port.install(self.base)
        root = self.base.ROOT / "bibliotheque"
        for name in ("online.py", "online_ui.py", "voxlink.py", "couchcraft-online.jar"):
            self.assertTrue((root / name).is_file())
        self.assertFalse((self.base.ROOT / "voxlink").exists())
        self.assertEqual(catalogue.checksum(root / online.BRIDGE.name), online.BRIDGE_SHA)
        with ZipFile(online.BRIDGE) as jar:
            self.assertEqual([x for x in jar.namelist() if x.endswith(".class")],
                             ["fr/couchcraft/online/OnlineWorld.class"])
            self.assertEqual(json.loads(jar.read("fabric.mod.json"))["depends"]["minecraft"], "26.3")
        self.assertNotIn(online.BRIDGE.name, str(self.f.launch_env("classic")))

    def test_public_backup_before_launch_private_default_no_backup(self):
        self.s.prepare_files(self.s.data)
        backups = self.manager.folder / "sauvegardes"
        game = self.rooms.prepare(self.env, HOST)
        self.assertFalse(game.host[2])
        self.assertFalse(backups.exists())
        with self.assertRaises(ValueError):
            self.rooms.prepare(self.env, dict(HOST, public="no"))
        game = self.rooms.prepare(self.env, dict(HOST, public=True))
        self.assertTrue(game.host[2])
        self.assertEqual([p.read_bytes() for p in backups.glob("online-classic-*/saves/world")],
                         [self.f.original.read_bytes()])
        with patch.object(self.manager, "_snapshot", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.rooms.prepare(self.env, dict(HOST, public=True))
        self.client.host.assert_not_called()

    def test_survival_profiles_and_each_card_have_distinct_tags(self):
        profiles = (*catalogue.CARDS, *survie.COMBINATIONS)
        self.assertEqual(len(profiles), len({online.mode_prefix(k) for k in profiles}))
        for key in ("anaglyph", "minuit", "ferme", "phare", "survie-ferme-dungeons"):
            self.manager.install(key, test_catalogue.silent)
            tag = online.profile_tag(self.manager, key)
            self.f.launch_env(key)
            self.assertNotEqual(tag, self.tag)
            self.assertEqual(tag, online.profile_tag(self.manager, key))
            self.assertIn("Mode de jeu", online.expected_mode(self.rooms.t, dict(name=tag + "A")))
        folder = self.manager.storage / "mods"
        (folder / "test.jar").write_bytes(test_catalogue.archive({"fabric.mod.json": {"id": "iris"}}))
        self.assertEqual(self.tag, online.profile_tag(self.manager, "classic"))
        (folder / "test.jar").write_bytes(test_catalogue.archive({"fabric.mod.json": {"id": "gameplay"}}))
        self.assertNotEqual(self.tag, online.profile_tag(self.manager, "classic"))

    def test_lobby_filters_privacy_and_mismatches(self):
        self.client.lobby.return_value = [self.room, dict(self.room, visible=False),
            dict(self.room, gameVersion="26.2"), dict(self.room, name="unknown"),
            dict(self.room, name=self.tag + "<b>"), dict(self.room, code="1234"),
            dict(self.room, loader="forge"), None]
        rows = self.rooms.query("lobby")
        self.assertEqual([row["name"] for row in rows], ["Mon salon"])
        self.assertEqual(rows[0]["currentPlayers"], 1)
        self.client.lobby.side_effect = voxlink.VoxError("NETWORK")
        with self.assertRaisesRegex(ValueError, "Connexion"):
            self.rooms.query("lobby")

    def test_different_profile_and_changed_room_rejected_before_quick_play(self):
        self.s.prepare_files(self.s.data)
        changed = dict(self.room, name=online.mode_prefix("city") + "12345678 Map")
        self.client.info.return_value = changed
        with self.assertRaisesRegex(ValueError, "City of the Dead"):
            self.rooms.prepare(self.env, JOIN)
        self.client.join.assert_not_called()
        self.client.info.return_value = self.room
        self.session.room = changed
        with self.assertRaisesRegex(ValueError, "Profil"):
            self.rooms.prepare(self.env, JOIN)
        self.session.close.assert_called_once()
        self.assertEqual(self.rooms.saved(), [])

    def test_join_only_local_address_and_no_password_on_disk(self):
        self.s.prepare_files(self.s.data)
        self.client.join.side_effect = voxlink.VoxError("WRONG_PASSWORD")
        with self.assertRaisesRegex(ValueError, "mot de passe") as caught:
            self.rooms.prepare(self.env, JOIN)
        self.assertNotIn(JOIN["password"], str(caught.exception))
        self.assertEqual(self.rooms.saved(), [])
        self.client.join.side_effect = None
        game = self.rooms.prepare(self.env, JOIN)
        self.assertFalse(self.manager.direct_launch())
        with patch.object(self.base, "start_input_helper"):
            game.play()
        self.session.close.assert_called_once()
        self.assertEqual(game.command[-2], "--quickPlayMultiplayer")
        self.assertRegex(game.command[-1], r"^127\.0\.0\.1:[0-9]+$")
        self.assertNotIn("COUCHCRAFT_ONLINE_DIR", game.env)
        history = self.rooms.history.read_text()
        self.assertNotIn(JOIN["password"], history + str(game.command) + str(game.env))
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
        self.assertNotIn(suggestion, self.rooms.history.read_text())
        self.assertNotIn(suggestion, str(self.client.join.call_args))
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
        room = dict(self.room, name=online.profile_tag(self.manager, "phare") + "Aventure")
        rooms.client.info.return_value = room
        rooms.client.join.return_value = Mock(room=room, port=45321)
        game = rooms.prepare(env, dict(JOIN, nickname="ThomsonP2"))
        game.close()
        self.assertEqual(game.command[game.command.index("--username") + 1], "ThomsonP2")
        self.assertEqual(game.command[game.command.index("--uuid") + 1], "1be30ae9-13cc-3678-aedf-77d6ef2c9aa6")
        self.assertEqual(self.manager.wardrobe.nickname("phare"), "Camille")
        self.assertEqual(self.rooms.guest_name(), "ThomsonP2")
        self.s.prepare_files(self.s.data)
        again = self.rooms.prepare(self.env, JOIN)
        again.close()
        self.assertEqual(again.command[again.command.index("--uuid") + 1], "1be30ae9-13cc-3678-aedf-77d6ef2c9aa6")

    def test_guest_validation_and_failed_join_preserve_saved_name(self):
        self.s.prepare_files(self.s.data)
        reseau.save_guest_name(self.manager, "Initial")
        for name in (None, False, "", "a" * 17, "bad name", "../name", "a\n", "Jérôme", "--host"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.rooms.prepare(self.env, dict(JOIN, nickname=name))
        self.client.info.assert_not_called()
        self.client.join.side_effect = voxlink.VoxError("WRONG_PASSWORD")
        with self.assertRaisesRegex(ValueError, "mot de passe"):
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
        self.session.close.assert_called_once()
        self.assertTrue(path.is_symlink())
        self.assertEqual(self.f.original.read_bytes(), b"do not touch")

    def test_no_sharing_other_process_ports(self):
        self.s.prepare_files(self.s.data)
        game = self.rooms.prepare(self.env, HOST)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            sock.listen()
            port = sock.getsockname()[1]
            self.assertTrue(online.owns_listener(os.getpid(), port))
            (self.f.root / "port").write_text(str(port))
            game._host(Mock(pid=99999999, poll=lambda: None), self.f.root)
        self.client.host.assert_not_called()

    def test_host_shares_one_world_then_closes_before_game_exit(self):
        self.s.prepare_files(self.s.data)
        # Le jeu annonce son port, reçoit l'invitation et change de monde.
        self.s.java.write_text(f"#!{sys.executable}\n" + """
import os, socket, time
from pathlib import Path
folder = Path(os.environ["COUCHCRAFT_ONLINE_DIR"])
assert "couchcraft-online.jar" in os.environ["_JAVA_OPTIONS"]
with socket.socket() as sock:
    sock.bind(("127.0.0.1", 0))
    sock.listen()
    (folder / "port").write_text(str(sock.getsockname()[1]))
    for i in range(100):
        if (folder / "notice").exists():
            break
        time.sleep(.04)
    print((folder / "notice").read_text())
    (folder / "closed").touch()
    for i in range(100):
        if Path("stopped").exists():
            break
        time.sleep(.04)
    assert Path("stopped").exists()
    (folder / "closed").unlink()
    time.sleep(.22)
    print("ok")
""")
        self.session.close.side_effect = (self.base.ROOT / "stopped").touch
        env = dict(self.env, _JAVA_OPTIONS='-Dfabric.modsFolder="/some/session/mods" -Dfabric.addMods=')
        game = self.rooms.prepare(env, HOST)
        self.client.host.assert_not_called()
        with patch.object(self.base, "start_input_helper"):
            game.play()
        self.client.host.assert_called_once()
        self.assertEqual(self.client.host.call_args.args[1:], (self.tag + "Mon salon", "test-42", False, 4))
        self.session.close.assert_called_once()
        log = (self.s.data / "game.log").read_text()
        self.assertIn("ABC234", log)
        self.assertIn("ok", log)
        self.assertNotIn("test-42", log)
        self.assertNotIn("COUCHCRAFT_ONLINE_DIR", env)
        self.assertFalse(Path(game.env["COUCHCRAFT_ONLINE_DIR"]).exists())


class GuestRelay(unittest.TestCase):
    def test_quick_play_keeps_one_endpoint_during_relay_switch(self):
        session = Mock()
        with socket.socket() as relay, socket.socket() as direct:
            for server in (relay, direct):
                server.bind(("127.0.0.1", 0))
                server.settimeout(2)
                server.listen()
            session.current_port.side_effect = [relay.getsockname()[1], direct.getsockname()[1]]
            with voxlink.guest_address(session) as address:
                host, port = address.split(":")
                self.assertEqual(host, "127.0.0.1")
                for server in (relay, direct):
                    with socket.create_connection((host, int(port)), timeout=2) as local:
                        local.sendall(b"hello")
                        upstream, _ = server.accept()
                        with upstream:
                            upstream.settimeout(2)
                            self.assertEqual(upstream.recv(5), b"hello")
                            upstream.sendall(b"world")
                            self.assertEqual(local.recv(5), b"world")
            self.assertEqual(session.current_port.call_count, 2)
            with self.assertRaises(OSError):
                socket.create_connection((host, int(port)), timeout=1)


if __name__ == "__main__":
    unittest.main()
