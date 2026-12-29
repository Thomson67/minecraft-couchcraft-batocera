"""Présence du correctif dans le profil réellement lancé, hors des mods personnels."""
import json
import shlex
import threading
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import catalogue
import catalogue_port as port
import comptes
import microsoft_auth as auth
import test_catalogue
import test_comptes
import test_online


class Reconnect(unittest.TestCase):
    def setUp(self):
        f = self.fixture = test_online.Online()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.c = f.manager
        self.f = f.f
        self.f.render_fixture()

    def check_options(self, env):
        args = shlex.split(env["_JAVA_OPTIONS"])
        extras = [v for v in args if v.startswith("-Dfabric.addMods=")]
        self.assertEqual(len(extras), 1)
        self.assertEqual(extras[0].count(str(port.RECONNECT)), 1)
        self.assertNotIn("couchcraft-memory.jar", str(args))
        return extras[0]

    def test_controller_loaded_alone_in_classic_and_with_omega_or_campaign(self):
        with patch("builtins.print"):
            port.install(self.f.base)
        jar = self.f.base.ROOT / "bibliotheque" / port.RECONNECT.name
        self.assertEqual(catalogue.checksum(jar), port.RECONNECT_SHA)
        with ZipFile(jar) as archive:
            meta = json.loads(archive.read("fabric.mod.json"))
            self.assertEqual(meta["environment"], "client")
            self.assertFalse(any(x.startswith(("net/", "dev/", "org/")) for x in archive.namelist()))
        self.c.install("phare", test_catalogue.silent)
        player = self.f.player.read_bytes()
        for engine in ("classic", "omega"):
            self.c.set_graphics("classic", dict(self.c.graphics(), engine=engine), test_catalogue.silent)
            for key in ("classic", "phare"):
                env = self.f.launch_env(key)
                extras = self.check_options(env)
                self.assertEqual(extras, "-Dfabric.addMods=" + str(port.RECONNECT))
                self.assertEqual("fabric.modsFolder" in env["_JAVA_OPTIONS"], engine == "omega" or key != "classic")
        self.assertEqual(player, self.f.player.read_bytes())
        self.assertFalse(list(self.c.storage.rglob(port.RECONNECT.name)))
        with patch.object(port, "RECONNECT", jar):
            jar.write_bytes(b"corrupted")
            with self.assertRaisesRegex(ValueError, "couchcraft-reconnect.jar"):
                self.f.launch_env("classic")

    def test_lan_microsoft_and_voxlink_keep_exactly_one_bridge(self):
        f = self.fixture
        f.s.prepare_files(f.s.data)
        env = self.f.launch_env("classic")
        env["HOME"] = str(f.s.data.parent)
        original = env.copy()
        user = test_comptes.example()
        (f.base.ROOT / comptes.CONFIG).write_text(user.client_id)
        a = self.c._accounts = comptes.Accounts(f.base.ROOT, f.base.ROOT / "run")
        with patch.object(auth, "login", return_value=user):
            a.login(None, threading.Event())
        for request in ({"role": "lan"}, {"role": "play"}, {"role": "servers"},
                        test_online.JOIN, test_online.HOST):
            game = f.rooms.prepare(env, request)
            args = self.check_options(game.env)
            self.assertEqual("couchcraft-servers.jar" in args, request["role"] == "servers")
            self.assertEqual("couchcraft-online.jar" in args, request["role"] in ("join", "host"))
            self.assertEqual(env, original)
            game.close()


if __name__ == "__main__":
    unittest.main()
