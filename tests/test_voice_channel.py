"""Simule le transport du jeu en boucle locale. Aucun micro ni service VoxLink."""
from contextlib import ExitStack
import os
import socket
import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import online
import test_online as fixtures
import voice_channel as channel
import voxlink


class LocalSockets(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.svc = self.bound(socket.SOCK_DGRAM)
        self.game = self.bound(socket.SOCK_STREAM)
        self.game.listen()
        self.stack.enter_context(patch.object(channel, "PORT", self.svc.getsockname()[1]))

    def bound(self, kind):
        sock = self.stack.enter_context(socket.socket(socket.AF_INET, kind))
        sock.bind((channel.LOCAL, 0))
        sock.settimeout(3)
        return sock

    def connect(self, port):
        return self.stack.enter_context(socket.create_connection((channel.LOCAL, port), timeout=3))

    def host(self):
        self.endpoint = self.stack.enter_context(channel.host_address(self.game.getsockname()[1]))

    def guest(self, vocal=True):
        session = Mock()
        session.current_port.return_value = self.endpoint
        udp = self.bound(socket.SOCK_DGRAM) if vocal else None
        target = self.stack.enter_context(voxlink.guest_address(session, udp))
        client = self.connect(int(target.split(":")[-1]))
        hello = b"\x10\x00" + bytes(range(256)) * 300
        client.sendall(hello)
        server = self.stack.enter_context(self.game.accept()[0])
        server.settimeout(3)
        self.assertEqual(channel._receive(server, len(hello)), hello)
        server.sendall(hello[::-1])
        self.assertEqual(channel._receive(client, len(hello)), hello[::-1])
        return client, server, udp

    def test_two_voice_players_and_plain_player_same_world(self):
        self.host()
        self.connect(self.endpoint).close()  # sonde du CLI
        peers = []
        for n in (1, 2):
            client, server, udp = self.guest()
            mic = self.bound(socket.SOCK_DGRAM)
            # Un paquet tronqué ne doit jamais être livré au jeu.
            mic.sendto(b"x" * (channel.DATAGRAM + 1), udp.getsockname())
            mic.sendto(bytes([n]), udp.getsockname())
            data, source = self.svc.recvfrom(8192)
            self.assertEqual(data, bytes([n]))
            peers.append((mic, source, client, server))
        self.assertNotEqual(peers[0][1], peers[1][1])
        plain, world, _ = self.guest(vocal=False)
        for n in (1, 0):
            mic, source, client, server = peers[n]
            self.svc.sendto(b"voice" + bytes([n]), source)
            self.assertEqual(mic.recv(512), b"voice" + bytes([n]))
            client.sendall(b"play")
            self.assertEqual(channel._receive(server, 4), b"play")
        world.sendall(b"play")
        self.assertEqual(channel._receive(plain, 4), b"play")

    def test_malformed_frames_disconnect_only_their_peer(self):
        self.host()
        for kind, size in ((3, 10), (channel.GAME, 0), (channel.VOICE, channel.DATAGRAM + 1),
                           (channel.GAME, channel.CHUNK + 1)):
            stream = self.connect(self.endpoint)
            stream.sendall(channel.MAGIC + channel.HEADER.pack(kind, size))
            with self.game.accept()[0] as upstream:
                upstream.settimeout(2)
                self.assertEqual(upstream.recv(1), b"")
            self.assertEqual(stream.recv(1), b"")
        self.guest()

    def test_udp_restart_does_not_close_minecraft(self):
        self.host()
        client, server, udp = self.guest()
        mic = self.bound(socket.SOCK_DGRAM)
        mic.sendto(b"connected", udp.getsockname())
        self.assertEqual(self.svc.recv(100), b"connected")
        self.svc.close()
        for _ in range(3):
            mic.sendto(b"voice", udp.getsockname())
            client.sendall(b"play")
            self.assertEqual(channel._receive(server, 4), b"play")

    def test_room_advertising_fallback_and_cleanup(self):
        f = fixtures.Online()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.s.prepare_files(f.s.data)
        env = dict(f.env, COUCHCRAFT_VOICE_MODS="svc.jar:bridge.jar")
        with self.assertRaisesRegex(ValueError, "Port vocal"):
            f.rooms.prepare(env, fixtures.HOST)
        f.client.prepare.assert_not_called()
        self.svc.close()
        host = f.rooms.prepare(env, fixtures.HOST)
        f.room["name"] = host.host[0]
        self.assertTrue(online.has_voice(f.room))
        self.assertTrue(online.matching_room(f.room, f.tag))
        self.assertFalse(online.matching_room(f.room, f.tag[:-2]+"X "))
        f.client.lobby.return_value = [f.room]
        self.assertTrue(f.rooms.query("lobby")[0]["voice"])
        mute = f.rooms.prepare(f.env, fixtures.JOIN)
        self.assertIsNone(mute.audio)
        mute.close()
        guest = f.rooms.prepare(env, fixtures.JOIN)
        self.addCleanup(guest.close)
        self.assertTrue(f.rooms.saved()[0]["voice"])
        sock = guest.audio
        self.assertEqual(sock.getsockname(), (channel.LOCAL, channel.PORT))
        guest.close()
        self.assertEqual(sock.fileno(), -1)
        f.room["name"] = f.tag + "Mon salon"
        classic = f.rooms.prepare(env, fixtures.JOIN)
        self.assertIsNone(classic.audio)
        classic.close()

    def test_share_only_after_both_ports_belong_to_game_and_bridge_is_ready(self):
        f = fixtures.Online()
        f.setUp()
        self.addCleanup(f.doCleanups)
        folder = Path(self.stack.enter_context(tempfile.TemporaryDirectory()))
        player = Mock(pid=os.getpid())
        player.poll.return_value = None
        port = self.game.getsockname()[1]
        (folder / "port").write_text(str(port))
        self.assertTrue(online.owns_listener(player.pid, channel.PORT, udp=True))
        self.assertFalse(online.owns_listener(-1, channel.PORT, udp=True))
        env = dict(f.env, COUCHCRAFT_VOICE_DIR=str(folder), COUCHCRAFT_VOICE_MODS="svc.jar:bridge.jar")
        host = online.Game(f.rooms, env, [], host=("Salon", "", False, 4))
        host._bridge(folder)
        self.assertEqual(host.env["COUCHCRAFT_VOICE_PORT"], str(channel.PORT))
        (folder / "port-error").touch()
        host._host(player, folder)
        f.client.host.assert_not_called()
        self.assertIn("Port vocal", (folder / "notice").read_text())
        (folder / "port-error").unlink()
        (folder / "port-ready").touch()

        def create_room(endpoint, *_):
            self.assertNotEqual(port, endpoint)
            self.connect(endpoint).close()
            (folder / "closed").touch()
            return f.session

        f.client.host.side_effect = create_room
        host._host(player, folder)
        f.client.host.assert_called_once()
        f.session.close.assert_called_once()
