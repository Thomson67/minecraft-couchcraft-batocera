#!/usr/bin/env python3
"""Diagnostic local de « Sauvegarde du monde » pour le port Minecraft de Batocera.

Lancer dans une session SSH pendant le blocage, avant Hotkey + Start.
Sans argument, le script se limite à l'observation. Avec --trace, il peut
demander UNE trace HotSpot à la JVM du port. Java écrit la trace détaillée
dans son propre game.log. Ne partager que la sortie filtrée de cet outil.
Le script ne modifie aucun monde et ne demande jamais l'arrêt du jeu.
"""

import argparse
import os
from pathlib import Path
import re
import signal
import time
from typing import NamedTuple

ROOT = Path('/userdata/system/minecraft-couchcraft')
MAIN = {b'net.fabricmc.loader.impl.launch.knot.KnotClient',
        b'net.minecraft.client.main.Main', b'fr.couchcraft.session.Launch'}
THREADS = {'Server thread', 'Render thread', 'SIGTERM handler', 'Server Shutdown',
           'Signal Dispatch', 'DestroyJavaVM', 'VM Thread'}
MARKERS = re.compile(
    r'Saving and pausing game|Saving chunks for level|Stopping singleplayer server|'
    r'Stopping server|Saving players|Saving worlds|All (?:dimensions|chunks) are saved|'
    r'Failed to (?:save|write|flush|close)|Exception stopping|No space left on device|'
    r'Input/output error|Read-only file system|OutOfMemoryError|Stopping worker threads|'
    r'Stopping!|Shutting down|Server Shutdown Thread|Found one Java-level deadlock', re.I)


def identify(proc, java, logs):
    try:
        if not (proc / 'exe').samefile(java):
            return None
        argv = (proc / 'cmdline').read_bytes().split(b'\0')
        if not MAIN.intersection(argv[1:]) or b'-Xrs' in argv:
            return None
        return next((f for f in logs if f.is_file() and not f.is_symlink()
                     and f.samefile(proc / 'fd/1') and f.samefile(proc / 'fd/2')), None)
    except OSError:
        return None


def summary(log):
    with log.open('rb') as stream:
        stream.seek(max(0, log.stat().st_size - 2**20))
        lines = stream.read(2**20).decode(errors='replace').splitlines()
    mods = re.findall(r'(?m)^\s*[-+|\\ ]*\b(couchcraft_omega|couchcraft|sodium|iris|lithium|physicsmod|couchcraft_distance)\s+([0-9][\w.+-]{0,40})\b', '\n'.join(lines))
    if mods:
        print('Versions ·', ', '.join(dict.fromkeys(' '.join(pair) for pair in mods)))
    events = [m.group() for line in lines if (m := MARKERS.search(line))]
    print('Étapes du journal ·', ' → '.join(events[-14:]) or 'aucune reconnue')


class Sample(NamedTuple):
    writes: int
    names: set
    locks: tuple
    regions: int
    opened: bool
    render: tuple
    status: list

    def show(self):
        print('Fichiers ouverts · session.lock', len(self.locks), '· régions', self.regions)
        print('Threads repérés ·', ', '.join(sorted(self.status)) or 'aucun')


def sample(proc, saves=None):
    locks, regions, opened = [], 0, False
    prefix = str(saves) + '/' if saves else None
    for f in (proc / 'fd').iterdir():
        try:
            path = os.readlink(f).removesuffix(" (deleted)")
        except FileNotFoundError:
            continue
        if path.endswith('/session.lock'):
            locks.append(Path(path).parent)
        regions += path.endswith(('.mca', '.mcc'))
        if prefix and path.startswith(prefix):
            opened = True
    names, status, render = set(), [], []
    for task in (proc / 'task').iterdir():
        try:
            name = (task / 'comm').read_text(errors='replace').strip()
            if name == 'Render thread':
                stat = (task / 'stat').read_text().rsplit(') ', 1)[1].split()
                render.append((task.name, int(stat[11]) + int(stat[12])))
            names.add(name)
            if name in THREADS:
                status.append(name + ' (' + (task / 'wchan').read_text().strip() + ')')
        except FileNotFoundError:
            continue
    counters = dict(line.split(': ', 1) for line in (proc / 'io').read_text().splitlines())
    return Sample(int(counters['write_bytes']), names, tuple(locks), regions, opened,
                  tuple(sorted(render)), status)


def trace_allowed(proc, names):
    if names.intersection({'SIGTERM handler', 'Server Shutdown', 'DestroyJavaVM'}):
        return False
    if not {'Signal Dispatch', 'VM Thread'}.issubset(names):
        return False
    status = (proc / 'status').read_text()
    match = re.search(r'^SigCgt:\s*([0-9a-fA-F]+)', status, re.M)
    return (match and int(match[1], 16) & (1 << (signal.SIGQUIT - 1))
            and '/lib/server/libjvm.so' in (proc / 'maps').read_text(errors='replace'))


def frames(body):
    if not re.search(r'(?m)^Full thread dump .*Server VM', body):
        print('Aucune trace reçue dans le délai. La cause reste indéterminée.')
        return
    print('Trace HotSpot reçue.')
    found = False
    blocked = []
    for part in re.split(r'(?m)^"', body)[1:]:
        title = part.split('"', 1)[0]
        if title not in THREADS | {'Server Shutdown Thread'}:
            continue
        found = True
        state = re.search(r'java.lang.Thread.State: ([A-Z_]+)', part)
        calls = re.findall(r'(?m)^[ \t]+at (?:[\w.@+-]+//?)?([\w.$<>/]+)\(', part)
        stack = re.sub(r'/0x[0-9a-fA-F]+', '', ' ← '.join(calls[:22]))
        # Une attente dans le menu, un autre thread ou un simple message
        # de journal ne prouvent jamais un blocage de la déconnexion.
        if (title == 'Render thread' and state and state[1] in ('WAITING', 'TIMED_WAITING', 'BLOCKED')
                and any(fn in (
                    'net.minecraft.client.Minecraft.disconnectFromWorld',
                    'net.minecraft.client.Minecraft.disconnect') for fn in calls)):
            blocked.append((state[1], tuple(calls[:22])))
        print(title, state[1] if state else '', '·', stack or 'pile indisponible')
    if not found:
        print('Piles de rendu et de serveur absentes.')
    if re.search(r'Found (?:one|[1-9]\d*) (?:Java-level )?deadlock', body, re.I):
        print('Interblocage détecté par Java.')
    if len(blocked) == 1:
        return blocked[0]


def trace(proc, java, log, fd, names):
    with log.open('rb') as stream:
        stream.seek(0, 2)
        if (identify(proc, java, [log]) != log or not trace_allowed(proc, names)
                or not os.path.samestat(os.fstat(stream.fileno()), (proc / 'fd/1').stat())):
            print('Trace ignorée · arrêt déjà demandé ou état de la JVM incertain.')
            return None
        signal.pidfd_send_signal(fd, signal.SIGQUIT)
        time.sleep(5)
        return frames(stream.read(4 * 2**20).decode(errors='replace'))


def run(want_trace):
    java = ROOT / 'runtime/java/current/bin/java'
    logs = [ROOT / 'home/.clauncher/game.log', *(ROOT / 'profils').glob('*/.clauncher/game.log')]
    jobs = [(p, log) for p in Path('/proc').glob('[0-9]*') if (log := identify(p, java, logs))]
    if len(jobs) != 1:
        print('JVM du port reconnues ·', len(jobs), '· aucune demande de trace.')
        return
    proc, log = jobs[0]
    print('Diagnostic du port · PID', proc.name, flush=True)
    summary(log)
    first = sample(proc)
    first.show()
    time.sleep(5)
    last = sample(proc)
    last.show()
    print('Variation du compteur disque de Java sur 5 s ·', last.writes - first.writes, 'octets', flush=True)
    if not want_trace:
        return
    if not hasattr(os, 'pidfd_open') or not hasattr(signal, 'pidfd_send_signal'):
        print('Trace ignorée · ciblage par pidfd indisponible.')
        return
    fd = os.pidfd_open(int(proc.name))
    try:
        trace(proc, java, log, fd, last.names)
    finally:
        os.close(fd)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trace', action='store_true', help='Demander la trace des threads Java à HotSpot.')
    try:
        run(parser.parse_args().trace)
    except (OSError, KeyError, ValueError) as error:
        print('Diagnostic interrompu ·', type(error).__name__, '· session terminée ou lecture indisponible.')
    except KeyboardInterrupt:
        print('Diagnostic interrompu.')
