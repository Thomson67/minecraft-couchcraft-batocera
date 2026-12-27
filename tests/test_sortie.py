"""Les tests n'envoient aucun signal. Voir tools/test_sortie_java.py pour HotSpot."""
from contextlib import redirect_stdout
from io import StringIO
import os
from pathlib import Path
import signal
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import catalogue_port
import diagnostic_sortie as diag
import guide
import langues
import sortie
import test_online
import test_catalogue
from test_secours_monde import NIVEAU


def sample(*names, world=None, ticks=1, **fields):
    data = diag.Sample(100, set(names) | {"Render thread"}, (world,) if world else (),
                       0, bool(world), (("123", ticks),), [])
    return data._replace(**fields)


class Surveillance(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name).resolve()
        self.home = root / "home"
        self.storage = root / "minecraft"
        self.world = self.storage / "saves/monde secret"
        self.world.mkdir(parents=True)
        self.level = self.world / "level.dat"
        self.level.write_bytes(NIVEAU)
        self.lock = self.world / "session.lock"
        self.lock.write_bytes(b"lock")
        data = self.home / ".clauncher"
        game = data / "instances/Couchcraft/.minecraft"
        game.parent.mkdir(parents=True)
        game.symlink_to(self.storage)
        self.log = data / "game.log"
        self.log.write_text("[Server thread/INFO]: Saving chunks for level 'monde secret'\n")
        self.m = m = sortie.Monitor(os.getppid(), root, self.storage, self.home)
        m.lock_id = self.lock.stat()
        m.inode = self.log.stat()
        m.offset, m.partial = 0, b""
        m.stopping = m.failed = False
        m.proc, m.fd = Path("/proc/9999"), 9999
        m.valid = Mock(return_value=True)
        m.poll = Mock()
        self.now = 0
        self.end = 300
        self.playing = sample("Server thread", world=self.world)
        self.shut = sample("SIGTERM handler")
        self.current = sample()
        self.stream = StringIO()
        out = redirect_stdout(self.stream)
        out.__enter__()
        self.addCleanup(out.__exit__, None, None, None)
        def poll(ms):
            self.now += ms / 1000
            return self.now >= self.end
        m.poll.poll.side_effect = poll
        self.mock("sortie.time").monotonic.side_effect = lambda: self.now
        self.mock("secours_monde.shutil.disk_usage").return_value.free = 5 * 1024**3
        self.samples = self.mock("sortie.diag.sample")
        self.samples.side_effect = lambda *_: self.current
        self.trace = self.mock("sortie.diag.trace")
        self.trace.return_value = ("WAITING", ("net.minecraft.client.Minecraft.disconnect",))
        self.send = self.mock("sortie.signal.pidfd_send_signal")

    def mock(self, name):
        p = patch(name)
        self.addCleanup(p.stop)
        return p.start()

    def backups(self):
        return list(self.m.destination.glob("secours-*/saves/*"))

    def test_return_to_menu_never_terminates_even_if_window_later_sleeps(self):
        self.samples.side_effect = lambda *_: (self.playing if self.now < 6 else
                                                 sample(ticks=min(self.now, 25)))
        self.assertFalse(self.m.observe())
        self.trace.assert_not_called()
        self.send.assert_not_called()
        self.assertEqual(self.backups(), [])

    def test_no_local_world_or_ambiguous_world_never_armed(self):
        self.samples.side_effect = lambda *_: (self.playing._replace(locks=(self.world, self.root))
                                                if self.now < 6 else self.shut)
        self.assertFalse(self.m.observe())
        self.send.assert_not_called()

    def test_pending_save_diagnosed_only_once_without_closing(self):
        def slow(*_):
            if self.now == 0:
                with self.log.open("a") as out:
                    out.write("[Server thread/INFO]: Stopping server\n")
            return self.playing
        self.samples.side_effect = slow
        self.assertFalse(self.m.observe())
        self.trace.assert_called_once()
        self.send.assert_not_called()
        self.assertEqual(self.backups(), [])

    def test_open_files_server_or_uncertain_state_refuse_before_backup(self):
        for state in (self.playing, sample("Server thread"), sample("Server Shutdown"),
                      sample(world=self.world), sample(opened=True), sample(regions=1),
                      sample(render=()), self.shut):
            with self.subTest(state=state):
                self.current = state
                with self.assertRaises(ValueError):
                    self.m.recover(self.world, sample())
        self.send.assert_not_called()
        self.trace.assert_not_called()

    def test_trace_missing_or_different_never_exits(self):
        for results in ([None], ["disconnect", None], ["one stack", "another stack"]):
            self.trace.side_effect = results
            with self.assertRaises(ValueError):
                self.m.recover(self.world, sample())
        self.assertEqual(self.backups(), [])
        self.send.assert_not_called()

    def test_declined_trace_then_explicit_exit_still_protected(self):
        self.trace.return_value = None
        self.samples.side_effect = lambda *_: (self.playing if self.now < 6 else
                                                sample() if self.now < 80 else self.shut)
        self.assertTrue(self.m.observe())
        self.assertGreaterEqual(self.now, 80 + sortie.SUSPECT + sortie.QUIET)
        self.send.assert_called_once_with(self.m.fd, signal.SIGKILL)
        self.assertEqual(len(self.backups()), 1)
        self.assertNotIn("monde secret", self.stream.getvalue())

    def test_same_world_reopened_after_menu(self):
        self.samples.side_effect = lambda *_: (self.playing if self.now < 6 or 40 < self.now < 50
                                                else sample(ticks=self.now) if self.now < 50 else self.shut)
        self.assertTrue(self.m.observe())
        self.assertGreaterEqual(self.now, 50 + sortie.SUSPECT + sortie.QUIET)
        self.send.assert_called_once_with(self.m.fd, signal.SIGKILL)

    def test_graceful_exit_is_preferred_and_backup_precedes_term(self):
        self.samples.side_effect = lambda *_: self.playing if self.now < 8 else self.current
        def graceful(*_):
            self.assertEqual((self.backups()[0] / "level.dat").read_bytes(), NIVEAU)
            self.end = self.now + 1
        self.send.side_effect = graceful
        self.assertTrue(self.m.observe())
        self.assertEqual(self.trace.call_count, 2)
        self.send.assert_called_once_with(self.m.fd, signal.SIGTERM)
        self.assertGreaterEqual(self.now, 8 + sortie.SUSPECT + 2 * sortie.QUIET)

    def test_escalation_only_after_grace_and_stuck_shutdown_handler(self):
        def stuck(*_):
            self.current = self.shut
        self.send.side_effect = stuck
        self.assertTrue(self.m.recover(self.world, sample()))
        self.assertEqual([x.args[1] for x in self.send.call_args_list], [signal.SIGTERM, signal.SIGKILL])
        self.assertGreaterEqual(self.now, sortie.GRACE + 3 * sortie.QUIET)

    def test_no_kill_if_java_did_not_enter_shutdown(self):
        with self.assertRaises(ValueError):
            self.m.recover(self.world, sample())
        self.send.assert_called_once_with(self.m.fd, signal.SIGTERM)

    def test_changes_during_grace_cancel_escalation(self):
        def changed(*_):
            self.current = self.shut
            (self.backups()[0] / "level.dat").write_bytes(b"corrupt")
        self.send.side_effect = changed
        with self.assertRaises(ValueError):
            self.m.recover(self.world, sample())
        self.send.assert_called_once_with(self.m.fd, signal.SIGTERM)

    def test_disk_activity_or_render_recovery_blocks_kill(self):
        for change in (self.shut._replace(writes=101), sample("SIGTERM handler", ticks=5),
                       sample("SIGTERM handler", regions=1)):
            self.samples.side_effect = [self.shut, self.shut, change]
            with self.assertRaises(ValueError):
                self.m.recover(self.world, self.shut)
        self.send.assert_not_called()

    def test_errors_in_session_log_prevent_stop_and_do_not_leak(self):
        self.log.write_text("[Server thread/ERROR]: Couldn't save player data SECRET\n")
        self.current = self.shut
        with self.assertRaises(ValueError):
            self.m.recover(self.world, self.shut)
        self.assertNotIn("SECRET", self.stream.getvalue())
        self.send.assert_not_called()

    def test_wrong_pid_lock_or_failed_backup_no_signal(self):
        self.current = self.shut
        self.m.valid.return_value = False
        with self.assertRaises(ValueError):
            self.m.recover(self.world, self.shut)
        self.m.valid.return_value = True
        self.lock.rename(self.lock.with_suffix(".old"))
        self.lock.touch()
        with self.assertRaises(ValueError):
            self.m.recover(self.world, self.shut)
        self.m.lock_id = self.lock.stat()
        with patch("sortie.secours.sauvegarder", side_effect=OSError):
            with self.assertRaises(OSError):
                self.m.recover(self.world, self.shut)
        self.send.assert_not_called()

    def test_jvm_trace_crash_messages_and_private_arguments_never_authorize(self):
        body = ('Full thread dump OpenJDK 64-Bit Server VM (25):\n"Render thread" #7\n'
                '   java.lang.Thread.State: WAITING (parking)\n\tat java.base@25/java.lang.Thread.join(Unknown Source)\n'
                '\tat knot//net.minecraft.client.Minecraft.disconnectFromWorld(Minecraft.java:33)\n'
                '"Non public" #8\n\tat priv.Secret.hasToken(key=SECRET)\n')
        self.assertTrue(diag.frames(body))
        for bad in (body.replace('Render thread', 'Server thread'), body.replace("WAITING", "RUNNABLE"),
                    body.replace("disconnectFromWorld", "runTick"), body[20:], 'Saving chunks for level'):
            self.assertIsNone(diag.frames(bad))
        self.assertNotIn("SECRET", self.stream.getvalue())

    def test_non_game_parent_never_closed_and_no_other_child_is_targeted(self):
        self.m.valid = sortie.Monitor.valid.__get__(self.m)
        with patch("sortie.games", return_value=[self.m.proc, Path("/proc/9998")]), \
                patch("sortie.diag.identify", return_value=self.log):
            self.assertFalse(self.m.valid())
        self.send.assert_not_called()


class Wiring(unittest.TestCase):
    def test_in_game_help_shows_only_latest_local_result_in_five_languages(self):
        manager = test_catalogue.Profiles()
        manager.setUp()
        self.addCleanup(manager.doCleanups)
        self.addCleanup(manager.tearDown)
        report = manager.base.ROOT / sortie.REPORT
        self.assertIsNone(guide.last_exit(manager.base))
        report.write_text("2026-12-01 05:00:00 · sortie prolongée · PID 1\n"
                          "Arrêt de secours envoyé à la seule JVM du jeu.\n"
                          "2026-12-27 21:00:02 · sortie prolongée · PID 30\n"
                          "SECRET\nCopie vérifiée · catalogue/sauvegardes/secours-20261227-210017-fj_oronm\n"
                          "Java a répondu à la demande de fermeture.\n")
        heading, body = guide.Guide(manager.c, [], "help").item["sections"][0]
        self.assertIn("21:00:02", body)
        self.assertIn("Java a répondu", body)
        self.assertIn("fj_oronm/saves/", body)
        self.assertNotIn("SECRET", body)
        for code in langues.LANGUAGES.keys() - {"fr"}:
            t = langues.Text(code)
            self.assertNotEqual(t(heading), heading)
            self.assertNotIn("Java a répondu", t(body))
            self.assertNotIn("Copie vérifiée", t(body))

    def test_only_voxlink_host_gets_the_observer(self):
        fixture = test_online.Online()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.s.prepare_files(fixture.s.data)
        with patch.object(fixture.base, "start_input_helper"), patch.object(sortie, "start") as start:
            fixture.rooms.prepare(fixture.env, test_online.JOIN).play()
            start.assert_not_called()
            fixture.rooms.prepare(fixture.env, test_online.HOST).play()
            start.assert_called_once()
            self.assertNotIn(test_online.HOST["password"], repr(start.call_args))

    def test_only_distributed_launcher_is_closed_after_jvm_exit(self):
        parent = os.getppid()
        exe = Path(f"/proc/{parent}/exe")
        for launcher, dead, expected in ((exe, True, 1), (exe, False, 0), (Path(__file__), True, 0)):
            with patch.object(sortie, "Monitor") as mock, patch.object(sortie, "games",
                    side_effect=[[Path("/proc/9999")], []]), patch.object(diag, "identify", return_value=True), \
                    patch("lancement.close_launcher") as close:
                mock.return_value.observe.return_value = True
                mock.return_value.poll.poll.return_value = dead
                sortie.watch(parent, None, None, None, launcher, -1)
                self.assertEqual(close.call_count, expected)

    def test_pipe_confirms_exact_pid_and_signal(self):
        for pid, code, expected in ((827, -9, True), (828, -9, False), (827, 1, False)):
            r, w = os.pipe()
            try:
                os.write(w, b"827")
                self.assertEqual(sortie.recovered(r, pid, code), expected)
            finally:
                os.close(r)
                os.close(w)
        self.assertFalse(sortie.recovered(None, 827, -9))

    def test_distributed_port_includes_all_dependencies(self):
        self.assertTrue({"diagnostic_sortie.py", "sortie.py", "secours_monde.py"} <= set(catalogue_port.FILES))
