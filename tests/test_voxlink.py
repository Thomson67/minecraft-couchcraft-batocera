"""Contrat du binaire 1.0.4 simulé sur 127.0.0.1. Aucun salon en ligne."""
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import sys
import time
import unittest
from unittest.mock import patch

import voxlink


# Le faux CLI ne connaît que les API utilisées par le port. Le journal de test
# enregistre les noms de méthodes, jamais leur contenu ou le jeton local.
FAKE = (f"#!{sys.executable}\n" + r"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, os, sys, time
from pathlib import Path

assert sys.argv[1:4] == ["ui", "serve", "--portfile"] and len(sys.argv) == 5
assert Path.cwd() == Path(os.environ["VOXLINK_HOME"])
assert "VOXLINK_MODS_DIR" not in os.environ
folder = Path(sys.argv[0]).parent
token = "0" * 32
mode = "idle"
upload = True
room = dict(code="ABC234", name="Test", gameVersion="26.3", loader="fabric",
            hostIp="203.0.113.1", hostToken="secret", hasPassword=True)
attempt = 0

class API(BaseHTTPRequestHandler):
    def do_POST(self):
        global mode, room, attempt, upload
        assert self.headers["X-VoxLink-Token"] == token
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        method = self.path.split("/")[-1]
        with (folder / "test.log").open("a") as out:
            print(method, file=out)
        error = None
        if method == "LogUploadSetEnabled":
            upload = body["enabled"] or (folder / "logs").exists()
            data = dict(enabled=upload)
        elif method == "LogUploadStatus":
            data = dict(enabled=upload)
        elif method == "GetSettings":
            data = json.loads(Path("settings.json").read_text())
            data["autoUPnP"] = data.pop("autoUpnp") or (folder / "unsafe").exists()
            data["version"] = "1.0.4"
        elif method == "GetModSyncSettings":
            data = dict(json.loads(Path("modsync.json").read_text()), configured=False)
        elif method == "CreateRoom":
            assert body["loader"] == "fabric" and body["gameVersion"] == "26.3"
            assert body["maxPlayers"] == 4 and type(body["visible"]) is bool
            assert body["hostPort"] == 42000
            if (folder / "delay").exists():
                time.sleep(8)
            mode = "hosting"
            room.update(visible=body["visible"], maxPlayers=20, hasPassword=bool(body["password"]))
            data = dict(code=room["code"], hostToken="secret")
        elif method == "GetSessionState":
            data = dict(state=mode, room=room)
        elif method == "JoinRoom":
            if body["password"] != "local-only":
                error = dict(ok=False, error="WRONG_PASSWORD", message=body["password"])
            mode = "in_room"
            data = dict(room=room, clientToken="secret")
        elif method == "GetConnState":
            attempt += 1
            address = "203.0.113.3" if (folder / "unsafe-addr").exists() else "127.0.0.1"
            data = dict(status="failed" if attempt == 1 else "success", address=address + ":39123")
        elif method == "ListRooms":
            assert body["loader"] == "fabric" and body["source"] == "voxlink"
            data = dict(rooms=[room, dict(room, loader="forge"), dict(room, visible=False),
                               dict(room, gameVersion="1.20"), "invalid", dict(room, code="bad")])
        elif method == "RoomInfo":
            assert body["code"] == room["code"]
            data = room
        elif method == "LeaveRoom":
            data = {"left": mode != "idle"}
        else:
            raise AssertionError(method)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(error or dict(ok=True, data=data)).encode())

server = ThreadingHTTPServer(("127.0.0.1", 0), API)
portfile = Path(sys.argv[4])
temp = portfile.with_suffix(".tmp")
temp.write_text(json.dumps(dict(port=server.server_port, token=token)))
temp.replace(portfile)
server.serve_forever()
""").encode()


class VoxLinkTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.client = voxlink.Client(Path(temp.name))
        self.log = self.client.folder / "test.log"
        self.spec = patch.dict(voxlink.SPEC, size=len(FAKE), sha256=hashlib.sha256(FAKE).hexdigest())
        self.spec.start()
        self.addCleanup(self.spec.stop)
        fake = patch.object(self.client, "_download", side_effect=lambda path: path.write_bytes(FAKE))
        self.fetch = fake.start()
        self.addCleanup(fake.stop)

    def test_lazy_install_prepare_private_and_public(self):
        self.fetch.assert_not_called()
        self.client.prepare()
        self.assertNotIn("CreateRoom", self.log.read_text())
        for public, password in ((False, "local-only"), (True, "")):
            session = self.client.host(42000, "Test", password, public, 4)
            try:
                self.assertTrue(session.alive())
                self.assertEqual(session.room["maxPlayers"], 4)
                self.assertIs(session.room["visible"], public)
                self.assertNotIn("hostToken", session.room)
                self.assertNotIn("hostIp", session.room)
                self.assertNotIn("local-only", str(session._process.args))
            finally:
                session.close()
            session.close()
            self.assertFalse(session.alive())
            self.assertTrue(self.log.read_text().endswith("LeaveRoom\n"))
        self.fetch.assert_called_once()

    def test_room_listing_info_and_join_retry(self):
        self.assertEqual(self.client.lobby(), [self.client.info("abc234")])
        session = self.client.join("abc234", "local-only")
        try:
            self.assertEqual(session.port, 39123)
            self.assertTrue(session.alive())
            self.assertNotIn("secret", str(session.room))
            self.assertEqual(self.log.read_text().count("GetConnState"), 2)
        finally:
            session.close()

    def test_failures_are_redacted_and_process_stops(self):
        with self.assertRaises(voxlink.VoxError) as error:
            self.client.join("ABC234", "secret123")
        self.assertEqual(str(error.exception), "WRONG_PASSWORD")
        self.assertTrue(self.log.read_text().endswith("LeaveRoom\n"))
        (self.client.folder / "unsafe-addr").touch()
        with self.assertRaisesRegex(voxlink.VoxError, "CONNECTION"):
            self.client.join("ABC234", "local-only")
        self.assertTrue(self.log.read_text().endswith("LeaveRoom\n"))

    def test_reject_unsafe_settings_before_creation(self):
        self.client.folder.mkdir()
        for marker in ("unsafe", "logs"):
            path = self.client.folder / marker
            path.touch()
            with self.assertRaisesRegex(voxlink.VoxError, "PRIVACY"):
                self.client.host(42000, "Test", "", False, 4)
            path.unlink()
        self.assertNotIn("CreateRoom", self.log.read_text())

    def test_bad_parameters_and_corrupt_binary_never_launch(self):
        for code in ("", "ABC123", "102030", "-XYZ29"):
            with self.assertRaisesRegex(voxlink.VoxError, "INVALID_PARAMS"):
                self.client.join(code, "")
        with self.assertRaisesRegex(voxlink.VoxError, "INVALID_PARAMS"):
            self.client.host(42000, "Test", "", "false", 4)
        self.fetch.assert_not_called()
        self.fetch.side_effect = lambda path: path.write_bytes(b"X" * len(FAKE))
        with self.assertRaisesRegex(voxlink.VoxError, "CHECKSUM"):
            self.client.prepare()
        self.assertFalse((self.client.folder / voxlink.BINARY).exists())
        self.assertFalse(self.log.exists())

    def test_cancel_pending_creation_leaves_even_before_response(self):
        self.client.folder.mkdir()
        (self.client.folder / "delay").touch()
        with ThreadPoolExecutor(1) as pool:
            job = pool.submit(self.client.host, 42000, "Test", "", False, 4)
            limit = time.monotonic() + 4
            while not self.log.exists() or "CreateRoom" not in self.log.read_text():
                self.assertLess(time.monotonic(), limit)
                time.sleep(.02)
            self.client.cancel()
            with self.assertRaisesRegex(voxlink.VoxError, "CANCELLED"):
                job.result(timeout=5)
        self.assertTrue(self.log.read_text().endswith("LeaveRoom\n"))
        with self.assertRaisesRegex(voxlink.VoxError, "CANCELLED"):
            self.client.prepare()
