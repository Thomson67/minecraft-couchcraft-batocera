"""Simulations HTTPS hors réseau. Tests du cache, du profil vierge et des reprises."""
import errno
import hashlib
import json
from pathlib import Path
import threading
import unittest
from unittest.mock import patch

import catalogue_port as port
import comptes
import langues
import lancement
import online
import preparation_jeu as jeu
import test_catalogue
import test_comptes
import test_lancement


def sha1(data):
    return hashlib.sha1(data).hexdigest()


class Install(unittest.TestCase):
    def setUp(self):
        s = self.s = test_lancement.Sessions()
        s.setUp()
        self.addCleanup(s.doCleanups)
        self.m = s.manager
        self.shared = s.data / "shared"
        self.calls = []
        self.version = f"fabric-loader-{jeu.LOADER}-26.3"
        self.urls = {}

        def add(url, data):
            if isinstance(data, dict):
                data = json.dumps(data).encode()
            self.urls[url] = data
            return dict(size=len(data), sha1=sha1(data), url=url)

        self.resource = b"traduction"
        digest = sha1(self.resource)
        self.asset = f"https://resources.download.minecraft.net/{digest[:2]}/{digest}"
        add(self.asset, self.resource)
        index = add("https://piston-meta.mojang.com/index.json", dict(objects={
            "minecraft/lang/fr_fr.json": dict(hash=digest, size=len(self.resource)),
            "minecraft/sounds/music/menu.ogg": dict(hash="1"*40, size=6),
            "minecraft/sounds/records/intro.ogg": dict(hash="2"*40, size=6),
        }))
        self.client = f"https://piston-data.mojang.com/v1/objects/{sha1(b'client')}/client.jar"
        lib = "org.lwjgl:lwjgl:3.4:natives-linux"
        rel = jeu._maven(lib)
        self.native = "https://libraries.minecraft.net/" + rel
        artifact = dict(add(self.native, b"native"), path=rel)
        record = add("https://piston-meta.mojang.com/version.json", {
            "id": "26.3", "javaVersion": {"majorVersion": 25},
            "downloads": {"client": add(self.client, b"client")},
            "assetIndex": dict(index, id="34"),
            "libraries": [
                {"rules": [{"action": "allow", "os": {"name": "osx"}}]},
                {"name": lib, "downloads": {"artifact": artifact},
                 "rules": [{"action": "allow", "os": {"name": "linux"}}]},
            ]})
        add(jeu.MANIFEST, {"versions": [dict(record, id="26.3", type="release")]})
        name = "net.fabricmc:fabric-loader:" + jeu.LOADER
        url = jeu.MAVEN + jeu._maven(name)
        add(url, b"loader")
        add(url + ".sha256", hashlib.sha256(b"loader").hexdigest().encode())
        add(f"https://meta.fabricmc.net/v2/versions/loader/26.3/{jeu.LOADER}/profile/json",
            dict(id=self.version, inheritsFrom="26.3", mainClass=lancement.CLIENT,
                 libraries=[dict(name=name, url=jeu.MAVEN)]))

        def download(cache, source, output, limit, size=None):
            cache._check()
            url = "https://" + "".join(source)
            self.calls.append(url)
            data = self.urls[url]
            self.assertLessEqual(len(data), limit)
            output.write(data)

        self.enterContext(patch.object(jeu.Cache, "_download", download))

    def campaign(self, key):
        if key == "twilightforest":
            jar = self.m.files[key]["file"]
            (self.m.imports / jar).write_bytes(self.s.fixture.mock_data[jar])
        self.m.install(key, test_catalogue.silent)
        return self.s.fixture.launch_env(key)

    def test_campaign_first_then_classic_then_lan_without_network(self):
        env = self.campaign("anaglyph")
        messages = []
        jeu.ensure(self.m, "anaglyph", env, messages.append)
        self.assertCountEqual(self.calls, self.urls)
        self.assertTrue(messages[-1].endswith("100 %"))
        data = Path(env["HOME"]) / ".clauncher"
        command = lancement.direct_command(self.s.base, data)
        self.assertEqual(command[command.index("--version")+1], self.version)
        self.assertEqual(command[command.index("--assetIndex")+1], "34")
        self.assertIn("natives-linux.jar", command[command.index("-cp")+1])
        self.assertEqual(Path(command[command.index("--gameDir")+1]).resolve(), self.m.profile("anaglyph"))
        self.calls.clear()
        jeu.ensure(self.m, "classic", self.s.env)
        jeu.ensure(self.m, "anaglyph", env)
        guest = self.campaign("last-adventure")
        jeu.ensure(self.m, "last-adventure", guest)
        game = online.Rooms(self.m, {"id":"last-adventure"}, langues.Text("fr")).prepare(
            guest, dict(role="lan", nickname="AutrePC"))
        self.addCleanup(game.close)
        self.assertIn("AutrePC", game.command)
        self.assertFalse(self.calls)

    def test_failed_checksum_keeps_profile_and_retries_missing_only(self):
        instance = self.s.data / "instances" / self.s.base.INSTANCE
        original = (instance / "instance.json").read_bytes()
        self.urls[self.asset] = b"x"*len(self.resource)
        with self.assertRaisesRegex(ValueError, "Minecraft et Fabric"):
            jeu.ensure(self.m, "classic", self.s.env)
        self.assertEqual((instance / "instance.json").read_bytes(), original)
        self.assertFalse((instance / "java-args.argfile").exists())
        self.assertFalse(list(self.shared.rglob(".jeu-*")))
        self.calls.clear()
        self.urls[self.asset] = self.resource
        jeu.ensure(self.m, "classic", self.s.env)
        self.assertIn(self.asset, self.calls)
        self.assertNotIn(self.client, self.calls)
        self.assertNotIn(self.native, self.calls)
        (self.shared / "versions/26.3/26.3.jar").unlink()
        (self.shared / "versions" / self.version / "natives").rmdir()
        jeu.ensure(self.m, "classic", self.s.env)
        self.assertIn(self.client, self.calls)
        lancement.direct_command(self.s.base, self.s.data)

    def test_existing_campaign_repairs_one_missing_resource_without_new_install(self):
        jeu.ensure(self.m, "classic", self.s.env)
        digest = sha1(self.resource)
        file = self.shared / "assets/objects" / digest[:2] / digest
        file.unlink()
        self.calls.clear()
        env = self.campaign("last-adventure")
        jeu.ensure(self.m, "last-adventure", env)
        self.assertEqual(self.calls, [self.asset])
        self.assertEqual(file.read_bytes(), self.resource)
        file.write_bytes(b"partial")
        jeu.ensure(self.m, "last-adventure", env)
        self.assertEqual(self.calls, [self.asset, self.asset])
        self.assertEqual(file.read_bytes(), self.resource)

    def test_fresh_microsoft_servers_from_main_menu_never_starts_local_launcher(self):
        self.m.install("anaglyph", test_catalogue.silent)
        user = test_comptes.example()
        account = comptes.backend(self.m)
        messages = []

        def ui(manager, helper, prepare):
            item = next(row for row in manager.entries() if row["id"] == "anaglyph")
            rooms = online.Rooms(manager, item, langues.Text("fr"))
            return prepare("anaglyph", rooms, {"role":"servers"}, progress=messages.append)

        self.enterContext(patch.object(port, "load_base", return_value=self.s.base))
        self.enterContext(patch.object(port, "Catalogue", return_value=self.m))
        self.enterContext(patch.object(port.shutil, "which", return_value="batocera-version"))
        self.enterContext(patch.object(port.mise_a_jour, "check", return_value=False))
        self.enterContext(patch.object(self.s.base, "graphical_env", return_value={}))
        self.enterContext(patch.object(self.s.base, "check_java25"))
        self.enterContext(patch.object(self.s.base, "check_updates"))
        self.enterContext(patch.object(account, "session", return_value=user))
        self.enterContext(patch("catalogue_ui.run", side_effect=ui))
        self.enterContext(patch("sys.argv", ["catalogue_port.py", "jouer"]))
        local = self.enterContext(patch.object(port, "start"))
        play = self.enterContext(patch.object(online.Game, "play", autospec=True))
        port.main()
        local.assert_not_called()
        game = play.call_args.args[0]
        self.addCleanup(game.close)
        self.assertIn(user.name, game.command)
        self.assertIn(lancement.SESSION_MAIN, game.command)
        self.assertNotIn(user.token, repr(game.command) + repr(game.env) + repr(messages))
        self.assertIn(online.SERVERS.name, game.env["_JAVA_OPTIONS"])
        self.assertEqual(game.rooms.key, "anaglyph")
        self.assertTrue(messages)

    def test_offline_donor_does_not_transfer_arbitrary_arguments(self):
        self.s.prepare_files(self.s.data)
        args = self.s.argfile
        args.write_text("-javaagent:/foreign.jar -Dprivate=example -XX:+UseG1GC " + args.read_text())
        env = self.campaign("anaglyph")
        jeu.ensure(self.m, "anaglyph", env)
        new = (Path(env["HOME"]) / ".clauncher/instances" / self.s.base.INSTANCE / args.name).read_text()
        self.assertIn("-XX:+UseG1GC", new)
        for part in ("foreign", "private", "username", "-Xmx"):
            self.assertNotIn(part, new)
        self.assertFalse(self.calls)

    def test_twilight_requires_modern_loader_without_changing_classic(self):
        self.s.prepare_files(self.s.data)
        before = self.s.argfile.read_bytes()
        env = self.campaign("twilightforest")
        jeu.ensure(self.m, "twilightforest", env)
        command = lancement.direct_command(self.s.base, Path(env["HOME"]) / ".clauncher")
        self.assertIn(self.version, command)
        self.assertEqual(command[command.index("--assetIndex")+1], "34")
        self.assertEqual(self.s.argfile.read_bytes(), before)
        classic = lancement.direct_command(self.s.base, self.s.data)
        self.assertIn(test_lancement.VERSION, classic)
        self.assertEqual(classic[classic.index("--assetIndex")+1], "28")

    def test_cancel_and_errors_preserve_selected_profile(self):
        cancel = threading.Event()
        cancel.set()
        with self.assertRaisesRegex(ValueError, "annulée"):
            jeu.ensure(self.m, "classic", self.s.env, cancel=cancel)
        with patch.object(jeu.Cache, "read", side_effect=OSError(errno.ENOSPC, "private")):
            with self.assertRaisesRegex(ValueError, "Espace insuffisant"):
                jeu.ensure(self.m, "classic", self.s.env)
        for code in langues.LANGUAGES:
            t = langues.Text(code)
            self.assertEqual(online.launch_error(t, RuntimeError("private")), online.message(t, "failed"))
            for key in ("snapshot", "files", "space", "cancelled", "profile"):
                reason = online.message(t, key)
                self.assertEqual(online.launch_error(t, ValueError(reason)), reason)
        self.assertFalse(self.calls)
