"""Surveillance de la sortie du monde intégré. Un observateur par lanceur Linux.

Un monde libéré est aussi le cas normal au menu. Il faut en plus une demande
d'arrêt Java qui reste bloquée OU deux piles concordantes dans la déconnexion.
Le seul chemin vers SIGKILL passe par un verrou et une copie de secours vérifiée.
"""
from contextlib import contextmanager
import os
from pathlib import Path
import re
import select
import signal
import subprocess
import sys
import time

import diagnostic_sortie as diag
import secours_monde as secours

INTERVAL = 3
SUSPECT = 60
QUIET = 15
GRACE = 30
REPORT = "diagnostic-sortie.log"
STOP = re.compile(rb"\[Server thread/INFO\][^\n]{0,80}(Stopping (?:singleplayer )?server|Saving worlds)", re.I)
ERROR = re.compile(rb"(?:Failed to|Could not|Couldn't) (?:save|store chunk|serialize|write|flush|close)|"
                   rb"Exception stopping|No space left on device|Save failed|Read-only file system|"
                   rb"Input/output error|OutOfMemoryError|\[Server thread/(ERROR|FATAL)\]|"
                   rb"Error (?:saving|writing) (?:chunk|level|world)", re.I)


def start(base, env, direct=False):
    """Le pipe de confirmation n'est hérité ni par Java ni par les autres helpers."""
    java = base.ROOT / "runtime/java/current"
    if not (java / "lib/server/libjvm.so").is_file():
        return None
    read = write = None
    try:
        if direct:
            read, write = os.pipe()
        command = [sys.executable, "-E", "-s", "-B", "-u", str(Path(__file__).resolve()),
                   str(os.getpid()), str(base.ROOT), str(base.GAME_STORAGE), env["HOME"],
                   str(base.ROOT / base.APP / base.PLAY_APP), str(write if direct else -1)]
        subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, close_fds=True, pass_fds=(write,) if direct else ())
        return read
    except OSError:
        if read is not None:
            os.close(read)
        print("Minecraft · surveillance de sortie indisponible.", file=sys.stderr)
        return None
    finally:
        if write is not None:
            os.close(write)


def recovered(pipe, pid, code):
    """Ne pas masquer un vrai plantage, ni relancer CLauncher après le secours."""
    if pipe is None or code != -signal.SIGKILL:
        return False
    return bool(select.select([pipe], [], [], 2)[0]) and os.read(pipe, 32) == str(pid).encode()


def games(parent, java):
    # Certains noyaux Buildroot n'exposent pas /proc/PID/task/TID/children.
    # Ne lire ni les arguments ni l'environnement des autres applications.
    result = []
    for proc in Path("/proc").glob("[0-9]*"):
        try:
            stat = (proc / "stat").read_bytes().rsplit(b") ", 1)[1].split()
            if int(stat[1]) == parent and stat[0] != b"Z" and (proc / "exe").samefile(java):
                result.append(proc)
        except (FileNotFoundError, ProcessLookupError):
            continue
    return result


def released(sample):
    return not (sample.opened or sample.locks or sample.regions or
                sample.names.intersection({"Server thread", "Server Shutdown"}))


def terminating(sample):
    return "SIGTERM handler" in sample.names


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


class Monitor:
    def __init__(self, parent, root, storage, home):
        self.parent = parent
        self.java = root / "runtime/java/current/bin/java"
        self.log = home / ".clauncher/game.log"
        self.destination = storage / "catalogue/sauvegardes"
        if home == root / "home":
            game = storage
        else:
            check(home.parent == root / "profils", "Profil non reconnu.")
            game = storage / "catalogue/profils" / home.name
        check((self.log.parent / "instances/Couchcraft/.minecraft").resolve() == game.resolve(),
              "Profil déplacé.")
        self.saves = (game / "saves").resolve()
        check(self.saves == game.resolve() / "saves", "Répertoire des mondes indirect.")

    def valid(self):
        return (os.getppid() == self.parent and not self.poll.poll(0)
                and games(self.parent, self.java) == [self.proc]
                and diag.identify(self.proc, self.java, [self.log]) == self.log
                and os.path.samestat(self.inode, self.log.stat()))

    @contextmanager
    def bind(self, proc):
        self.proc = proc
        self.fd = os.pidfd_open(int(proc.name))
        try:
            self.poll = select.poll()
            self.poll.register(self.fd, select.POLLIN)
            self.inode = self.log.stat()
            self.offset = 0
            self.partial = b""
            self.failed = self.stopping = False
            check(self.valid(), "Session non reconnue.")
            yield
        finally:
            os.close(self.fd)

    def read_log(self):
        # Lire uniquement les nouveaux octets. Une erreur de sauvegarde est
        # bloquante pour toute la JVM, une ligne de chat ne peut autoriser un arrêt.
        size = self.log.stat().st_size
        if size == self.offset:
            return
        with self.log.open("rb") as stream:
            check(size >= self.offset and os.path.samestat(self.inode, os.fstat(stream.fileno())),
                  "Journal remplacé.")
            stream.seek(self.offset)
            while stream.tell() < size:
                part = stream.read(min(size - stream.tell(), 256 * 1024))
                check(part, "Journal tronqué.")
                block = self.partial + part
                self.failed |= bool(ERROR.search(block))
                self.stopping |= bool(STOP.search(block))
                self.partial = block[-180:]
            self.offset = stream.tell()

    def observe(self):
        """Armer uniquement à partir d'un verrou observé sur le serveur en cours."""
        world = since = previous = None
        reported = held = False
        attempted = set()
        while os.getppid() == self.parent and not self.poll.poll(0):
            self.read_log()
            sample = diag.sample(self.proc, self.saves)
            now = time.monotonic()
            playing = "Server thread" in sample.names and len(sample.locks) == 1
            if playing:
                path = sample.locks[0]
                if path.parent == self.saves and (not held or path != world):
                    check(path.resolve() == path, "Monde indirect.")
                    world = path
                    self.lock_id = (path / "session.lock").stat()
                    self.stopping = reported = False
                    attempted.clear()
                    since = previous = None
            held = playing
            if len(sample.locks) > 1 or (sample.locks and sample.locks[0] != world):
                world = None
            if world:
                ready = released(sample)
                # Tant que le serveur sauve encore, seul le diagnostic est permis.
                pending = self.stopping or terminating(sample) or "Server thread" not in sample.names
                if ready or pending:
                    state = (ready, terminating(sample))
                    if since is None or state != previous:
                        since, previous, moved = now, state, 0
                        render = sample.render
                        writes = sample.writes
                    if ready and not terminating(sample) and sample.render != render:
                        # Plusieurs intervalles actifs confirment la reprise du
                        # rendu. Oublier le monde, même si le menu se fige plus tard.
                        moved += 1
                        if moved >= 4:
                            world = None
                        since, render, writes = now, sample.render, sample.writes
                    if (now - since >= SUSPECT and terminating(sample) not in attempted
                            and (ready or not reported)):
                        print(time.strftime("%Y-%m-%d %H:%M:%S"), "· sortie prolongée · PID", self.proc.name)
                        diag.summary(self.log)
                        sample.show()
                        print("Variation des écritures de Java ·", sample.writes - writes, "octets")
                        if ready:
                            attempted.add(terminating(sample))
                            try:
                                return self.recover(world, sample)
                            except (OSError, ValueError) as exc:
                                print("Protection · fermeture annulée ·",
                                      str(exc) if type(exc) is ValueError else type(exc).__name__)
                        else:
                            reported = True
                            print("Serveur ou fichiers encore ouverts · diagnostic uniquement.")
                            if self.valid():
                                diag.trace(self.proc, self.java, self.log, self.fd, sample.names)
                else:
                    since = previous = None
            if self.poll.poll(INTERVAL * 1000):
                break
        return False

    def idle(self, world, term):
        check(self.valid(), "Session différente ou jeu déjà fermé.")
        s = diag.sample(self.proc, self.saves)
        self.read_log()
        check(not self.failed, "Erreur de sauvegarde dans le journal.")
        check(released(s) and terminating(s) == term, "Serveur, fichier ou état de Java modifié.")
        check(os.path.samestat(self.lock_id, (world / "session.lock").stat()), "Verrou remplacé.")
        check(s.render or term, "Thread de rendu non identifié.")
        return s.writes, s.render

    def quiet(self, world, term):
        # Les traces de HotSpot écrivent dans game.log. Mesurer après leur réception.
        state = self.idle(world, term)
        before = secours.etat(world)
        until = time.monotonic() + QUIET
        while (remaining := until - time.monotonic()) > 0:
            check(not self.poll.poll(max(1, int(min(remaining, INTERVAL) * 1000))), "Jeu fermé.")
            check(self.idle(world, term) == state, "Activité du jeu détectée.")
        check(secours.etat(world) == before, "Monde encore modifié.")
        return state, before

    def recover(self, world, sample):
        term = terminating(sample)
        self.idle(world, term)
        if not term:
            first = diag.trace(self.proc, self.java, self.log, self.fd, sample.names)
            check(first, "Déconnexion bloquée non confirmée.")
            self.quiet(world, False)
            second = diag.trace(self.proc, self.java, self.log, self.fd, sample.names)
            check(first == second, "Piles de déconnexion différentes.")
        else:
            print("Demande d’arrêt Java déjà en attente.")
        state, original = self.quiet(world, term)

        def unchanged():
            return secours.etat(world) == original and self.idle(world, term) == state

        with secours.verrou(world):
            saved = secours.sauvegarder(world, self.destination, unchanged)
            backup = saved / "saves" / world.name
            verified = secours.etat(backup)
            print("Copie vérifiée · catalogue/sauvegardes/" + saved.name, flush=True)
            check(unchanged(), "Activité pendant la copie.")
            if not term:
                # Ne jamais envoyer une seconde demande si Hotkey + Start a déjà agi.
                print("Demande de fermeture normale à Java.", flush=True)
                signal.pidfd_send_signal(self.fd, signal.SIGTERM)
                if self.poll.poll(GRACE * 1000):
                    print("Java a répondu à la demande de fermeture.")
                    return True
                term = True
                state, after = self.quiet(world, term)
                check(after == original, "Le monde a changé après la demande d’arrêt.")
            check(secours.etat(backup) == verified and unchanged(), "Dernier contrôle refusé.")
            signal.pidfd_send_signal(self.fd, signal.SIGKILL)
            print("Arrêt de secours envoyé à la seule JVM du jeu.", flush=True)
            return True


def watch(parent, root, storage, home, launcher, pipe):
    if not hasattr(os, "pidfd_open") or not hasattr(signal, "pidfd_send_signal"):
        print("Protection passive · pidfd indisponible.")
        return
    monitor = Monitor(parent, root, storage, home)
    while os.getppid() == parent:
        children = games(parent, monitor.java)
        if len(children) != 1 or not diag.identify(children[0], monitor.java, [monitor.log]):
            time.sleep(1)
            continue
        proc = children[0]
        try:
            with monitor.bind(proc):
                if monitor.observe():
                    if pipe >= 0:
                        try:
                            os.write(pipe, proc.name.encode())
                        except BrokenPipeError:
                            pass
                    if (monitor.poll.poll(5000) and os.getppid() == parent
                            and (Path(f"/proc/{parent}/exe")).samefile(launcher)
                            and not games(parent, monitor.java)):
                        import lancement
                        lancement.close_launcher(parent)
                    return
                while os.getppid() == parent and not monitor.poll.poll(1000):
                    pass
        except (FileNotFoundError, ProcessLookupError):
            if proc.exists():
                print("Contrôle indisponible · aucune fermeture.")
                return


if __name__ == "__main__":
    parent, root, storage, home, launcher, pipe = sys.argv[1:]
    # Ne pas recopier game.log, les chemins des mondes ou les arguments de Java.
    report = Path(root) / REPORT
    fd = os.open(report, os.O_APPEND | os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8", buffering=1) as sys.stdout:
        try:
            watch(int(parent), Path(root), Path(storage), Path(home), Path(launcher), int(pipe))
        except (OSError, ValueError, RuntimeError, KeyError, IndexError) as error:
            print("Contrôle de sortie indisponible ·", type(error).__name__)
