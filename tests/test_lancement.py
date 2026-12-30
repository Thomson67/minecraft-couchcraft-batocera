"""Lancement de profils temporaires. Aucun téléchargement ni fenêtre Minecraft."""
from contextlib import redirect_stderr
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import catalogue_port as port
import lancement
import test_catalogue as fixtures
from guide import Guide


VERSION = "fabric-loader-0.19.5-26.3"


class Sessions(unittest.TestCase):
    def setUp(self):
        f = self.fixture = fixtures.Profiles()
        f.setUp()
        self.addCleanup(f.doCleanups)
        self.addCleanup(f.tearDown)
        self.manager = f.c
        self.base = f.base
        self.root = self.base.ROOT
        self.data = self.base.data_dir(self.root)
        self.app = self.root / self.base.APP / self.base.PLAY_APP
        self.env = {"HOME": str(self.data.parent), "PATH": os.defpath}
        self.java = self.root / "runtime/java/current/bin/java"
        self.java.parent.mkdir(parents=True)
        self.java.write_text(f'#!{sys.executable}\nimport json, os, sys\n'
                             'print(json.dumps([sys.argv, os.getenv("_JAVA_OPTIONS")]))\n'
                             'sys.exit(int(os.getenv("EXIT_STATUS", "0")))\n')
        self.java.chmod(0o755)

    def prepare_files(self, data):
        instance = data / "instances" / self.base.INSTANCE
        manifest = instance / "instance.json"
        config = json.loads(manifest.read_text())
        config.update(version_id=VERSION, memory_mb=3072)
        manifest.write_text(json.dumps(config))
        shared = data / "shared"
        vanilla = shared / "versions/26.3"
        fabric = shared / "versions" / VERSION
        natives = fabric / "natives"
        indexes = shared / "assets/indexes"
        for folder in (vanilla, natives, indexes):
            folder.mkdir(parents=True, exist_ok=True)
        (indexes / "28.json").write_text("{}")
        (vanilla / "26.3.json").write_text('{"id":"26.3","assetIndex":{"id":"28"}}')
        (fabric / (VERSION + ".json")).write_text('{"inheritsFrom":"26.3"}')
        loader = shared / "libraries/net/fabricmc/fabric-loader/0.19.5/fabric-loader-0.19.5.jar"
        loader.parent.mkdir(parents=True, exist_ok=True)
        loader.touch()
        game = vanilla / "26.3.jar"
        game.touch()
        self.argfile = instance / "java-args.argfile"
        self.argfile.write_text(f'-Xmx3072M\n-Xms512M\n"-Djava.library.path={natives}"\n'
                                f'"-Dfile.encoding=UTF-8"\n-cp "{loader}:{game}"\n')
        return loader

    def test_preference_and_guide_survive_update_without_graphics(self):
        self.assertFalse(self.manager.direct_launch())
        self.manager.set_direct_launch(True)
        with patch("builtins.print"):
            port.install(self.base)
            port.install(self.base)
        for module in ("lancement", "preparation_jeu", "telechargements_jeu"):
            self.assertTrue((self.root / "bibliotheque" / (module + ".py")).is_file())
        manager = port.Catalogue(self.base)
        self.assertTrue(manager.direct_launch())
        self.assertEqual(list(manager.render_root.iterdir()), [])
        guide = Guide(manager, manager.entries(), "launch")
        for label in ("Lancement direct", "Quitter le jeu", "F6", "CLauncher", "Non"):
            self.assertIn(label, str(guide.item))
        manager.set_direct_launch(False)
        self.assertFalse(self.manager.direct_launch())
        setting = manager.folder / "lancement-direct"
        setting.write_bytes(b"corrompu")
        self.assertFalse(manager.direct_launch())
        setting.unlink()
        setting.symlink_to(self.fixture.original)
        self.assertFalse(manager.direct_launch())
        with self.assertRaises(ValueError):
            manager.set_direct_launch(True)

    def test_classic_reuses_identity_and_only_the_expected_java(self):
        self.prepare_files(self.data)
        self.argfile.write_text('-javaagent:/tmp/extra.jar\n-XX:+UseG1GC\n-XX:ParallelGCThreads=4\n'
                                '-XX:OnError=bad\n' + self.argfile.read_text())
        self.assertTrue(lancement.play_direct(self.base, self.env))
        args, _ = json.loads((self.data / "game.log").read_text())
        self.assertIn(lancement.CLIENT, args)
        self.assertIn("-Xmx3072M", args)
        self.assertIn("-XX:+UseG1GC", args)
        self.assertIn("-XX:ParallelGCThreads=4", args)
        self.assertNotIn("-javaagent:/tmp/extra.jar", args)
        self.assertNotIn("-XX:OnError=bad", args)
        for flag, value in [("--username", "Joueur1"), ("--uuid", "995f51dc-7c84-392a-9b03-f040c9208a08"),
                            ("--version", VERSION), ("--assetIndex", "28"),
                            ("--gameDir", str(self.base.game_dir(self.data)))]:
            self.assertEqual(args[args.index(flag) + 1], value)

    def test_prepared_campaign_keeps_fabric_and_its_own_world_and_mods(self):
        self.manager.install("phare", fixtures.silent)
        env = self.fixture.launch_env("phare")
        data = Path(env["HOME"]) / ".clauncher"
        self.prepare_files(data)
        env = self.fixture.launch_env("phare")
        self.manager.set_direct_launch(True)
        with self.base.session_lock(self.root) as lock, patch("os.chdir"), \
                patch.object(self.base, "start_input_helper"), patch("os.execve") as execute:
            port.start(self.manager, "phare", self.app, env, lock)
            execute.assert_not_called()
        self.assertEqual(port.Catalogue(self.base).last_mode(), "phare")
        args, options = json.loads((data / "game.log").read_text())
        self.assertIn(VERSION, args)
        game = Path(args[args.index("--gameDir") + 1])
        self.assertEqual(game.resolve(), self.manager.profile("phare"))
        self.assertIn(str(game.resolve() / ".session/mods"), options)
        self.assertFalse((self.data / "game.log").exists())

    def test_missing_damaged_or_foreign_files_reopen_launcher(self):
        with redirect_stderr(StringIO()):
            self.assertFalse(lancement.play_direct(self.base, self.env))
            loader = self.prepare_files(self.data)
            loader.unlink()
            self.assertFalse(lancement.play_direct(self.base, self.env))
            outside = self.root / "foreign.jar"
            outside.touch()
            loader.symlink_to(outside)
            self.assertFalse(lancement.play_direct(self.base, self.env))
            loader.unlink()
            loader.touch()
            self.argfile.write_text('"-cp')
            self.assertFalse(lancement.play_direct(self.base, self.env))
            self.prepare_files(self.data)
            other = self.data / "instances/other/instance.json"
            other.parent.mkdir()
            other.write_text("{}")
            self.assertFalse(lancement.play_direct(self.base, self.env))
            other.unlink()
            settings = self.data / "launcher_settings.json"
            settings.write_text(settings.read_text().replace("Joueur1", "Autre"))
            self.assertFalse(lancement.play_direct(self.base, self.env))
        self.assertFalse((self.data / "game.log").exists())
        for version in ("fabric-loader-0.19.4-26.3", "fabric-loader-0.19.5-26.4", "26.3", None):
            self.assertIsNone(lancement.fabric_version(version, "26.3"))

    def test_start_keeps_helpers_and_only_reopens_for_setup_or_failure(self):
        self.manager.install("phare", fixtures.silent)
        self.prepare_files(self.data)
        for direct, code, reopen in ((False, 0, True), (True, 0, False), (True, 1, True), (True, 143, False)):
            with self.subTest(direct=direct, code=code), self.base.session_lock(self.root) as lock, \
                    patch.object(self.base, "start_input_helper") as helper, patch("os.chdir"), \
                    patch("os.execve") as execute, patch.object(lancement, "watch_launcher") as watch, \
                    redirect_stderr(StringIO()):
                env = dict(self.env, EXIT_STATUS=str(code))
                self.manager.set_direct_launch(direct)
                lancement.remember_mode(self.manager.folder, "phare")
                port.start(self.manager, "classic", self.app, env, lock)
                self.assertEqual([x.args[2] for x in helper.call_args_list], ["souris", "clavier"])
                if reopen:
                    self.assertEqual(self.manager.last_mode(), "phare")
                    watch.assert_called_once_with(self.app, env, self.root, self.manager.folder, "classic")
                    execute.assert_called_once_with(self.app, [self.app], env)
                else:
                    self.assertEqual(self.manager.last_mode(), "classic")
                    execute.assert_not_called()
                    watch.assert_not_called()


class Watcher(unittest.TestCase):
    def test_only_a_fresh_game_and_normal_exit_close_the_parent(self):
        # CLauncher vide son tampon après chaque ligne. Ignorer une installation,
        # une erreur et un morceau de ligne en attendant une sortie normale.
        class Stream:
            parts = iter([lancement.SUCCESS + b"\n", b"Java version: 25\n", lancement.START + b"test\n",
                          b"[ERROR] failure\n", lancement.START + b"new\n", lancement.SUCCESS[:10],
                          lancement.SUCCESS[10:] + b"\n"])
            def read(self, size):
                return next(self.parts)

        with patch("os.getppid", return_value=123), patch.object(lancement, "close_launcher") as close, \
                patch.object(lancement, "remember_mode") as save:
            stream = Stream()
            lancement.watch(123, stream, Path("catalogue"), "phare")
            save.assert_called_once_with(Path("catalogue"), "phare")
            self.assertIsNone(next(stream.parts, None))
            close.assert_called_once_with(123)
        with patch("os.getppid", return_value=124), patch("os.kill") as kill:
            lancement.watch(123, BytesIO(), Path("catalogue"), "phare")
            lancement.close_launcher(123)
            kill.assert_not_called()

    def test_real_watcher_ignores_previous_sessions_and_waits_for_save(self):
        with TemporaryDirectory() as temp:
            log = Path(temp) / "clauncher.log"
            log.write_bytes(lancement.START + b"old\n" + lancement.SUCCESS + b"\n")
            launcher = """
import os, signal, sys, time
from pathlib import Path
import lancement
root = Path(sys.argv[1])
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0 if (root / "saved").exists() else 1))
folder = root / "catalogue"
folder.mkdir()
lancement.watch_launcher(root / "CLauncher-start", dict(os.environ, DISPLAY=""), root, folder, "phare")
time.sleep(.35)
assert not (folder / "dernier-mode").exists()
with (root / "clauncher.log").open("ab", buffering=0) as log:
    log.write(lancement.START + b"new\\n[ERROR] Failed\\n")
    time.sleep(.35)
    (root / "saved").touch()
    log.write(lancement.START + b"retry\\n" + lancement.SUCCESS + b"\\n")
    time.sleep(4)
sys.exit(2)
"""
            result = subprocess.run([sys.executable, "-c", launcher, temp], timeout=6, cwd=port.SOURCE)
            self.assertEqual(result.returncode, 0)
            self.assertEqual((Path(temp) / "catalogue/dernier-mode").read_text(), "phare\n")


if __name__ == "__main__":
    unittest.main()
