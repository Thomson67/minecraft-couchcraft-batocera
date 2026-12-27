#!/usr/bin/env python3
"""Essai manuel de sortie.Monitor sur un processus Java isolé, sans Minecraft.

Depuis le dépôt, exécuter python3 tools/test_sortie_java.py sous Linux avec
un JDK HotSpot 17 ou plus récent et au moins 1 Gio libre dans /tmp.
"""
import gzip
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MAIN = """
package net.minecraft.client.main;
import java.nio.channels.FileChannel;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;

public class Main {
    public static void main(String[] args) throws Exception {
        Thread.currentThread().setName("Render thread");
        Thread server = new Thread(() -> {
            try (var file = FileChannel.open(Path.of(args[0]), StandardOpenOption.WRITE);
                 var lock = file.lock()) {
                Files.writeString(Path.of("ready"), "ok");
                while (!Files.exists(Path.of("quit"))) Thread.sleep(50);
                System.out.println("[Server thread/INFO]: Stopping server");
            } catch (Exception e) {
                throw new RuntimeException(e);
            }
        }, "Server thread");
        server.start();
        server.join();
        net.minecraft.client.Minecraft.disconnectFromWorld();
    }
}
"""
CLIENT = """
package net.minecraft.client;
public class Minecraft {
    public static void disconnectFromWorld() throws InterruptedException {
        new java.util.concurrent.CountDownLatch(1).await();
    }
}
"""
# Cet observateur est un frère du processus Java, comme sur Batocera. Il se lie
# à l'unique enfant de simulation désigné, sans recherche de jeu sur la machine.
OBSERVER = """
import os, sys, time
from pathlib import Path
import sortie
sortie.INTERVAL, sortie.SUSPECT, sortie.QUIET, sortie.GRACE = 1, 2, 1, 1
base = Path(sys.argv[1])
proc = Path('/proc') / sys.argv[2]
monitor = sortie.Monitor(os.getppid(), base, base / 'stockage', base / 'home')
deadline = time.monotonic() + 8
while not (base / 'ready').exists():
    if time.monotonic() > deadline:
        raise TimeoutError('Le serveur de test ne démarre pas.')
    time.sleep(.05)
with monitor.bind(proc):
    sample = sortie.diag.sample
    def read(*args):
        data = sample(*args)
        if 'Server thread' in data.names and len(data.locks) == 1:
            (base / 'quit').touch()
        return data
    sortie.diag.sample = read
    if not monitor.observe():
        raise RuntimeError('Le jeu de test ne s’est pas fermé via Monitor.')
"""


def run(base):
    java = shutil.which("java")
    if not java:
        raise RuntimeError("JDK absent.")
    (base / "Main.java").write_text(MAIN)
    (base / "Minecraft.java").write_text(CLIENT)
    # Ignorer les options de JVM locales et ne laisser aucune trace hors du test.
    env = {"PATH": os.environ["PATH"], "HOME": str(base), "LANG": "C.UTF-8"}
    jvm = [java, "-XX:-UsePerfData", f"-Djava.io.tmpdir={base}"]
    subprocess.run([*jvm, "-m", "jdk.compiler/com.sun.tools.javac.Main", "-d", ".",
                    "Main.java", "Minecraft.java"], cwd=base, env=env, check=True, timeout=20)
    binary = base / "runtime/java/current/bin/java"
    binary.parent.mkdir(parents=True)
    binary.symlink_to(java)
    storage = base / "stockage"
    world = storage / "saves/simulation"
    world.mkdir(parents=True)
    level = gzip.compress(b"\x0a\x00\x00\x0a\x00\x04Data\x03\x00\x0bDataVersion\x00\x00\x13\x9f\x00\x00")
    (world / "level.dat").write_bytes(level)
    lock = world / "session.lock"
    lock.touch()
    data = base / "home/.clauncher"
    game = data / "instances/Couchcraft/.minecraft"
    game.parent.mkdir(parents=True)
    game.symlink_to(storage)
    log = data / "game.log"
    with log.open("wb") as stream, subprocess.Popen(
            [*jvm, "-cp", ".", "net.minecraft.client.main.Main", str(lock)],
            cwd=base, env=env, stdout=stream, stderr=stream) as child:
        try:
            subprocess.run([sys.executable, "-B", "-u", "-c", OBSERVER, str(base), str(child.pid)],
                           cwd=ROOT, env=env, timeout=40, check=True)
            result = child.wait(timeout=3)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
    if result not in (-signal.SIGTERM, 128 + signal.SIGTERM):
        raise RuntimeError(f"Code de sortie Java inattendu {result}.")
    if log.read_bytes().count(b"Full thread dump") != 2:
        raise RuntimeError("Deux piles HotSpot sont attendues.")
    backups = list(storage.glob("catalogue/sauvegardes/secours-*/saves/simulation"))
    if (len(backups) != 1 or (backups[0] / "level.dat").read_bytes() != level
            or (backups[0] / "session.lock").exists() or not lock.exists()):
        raise RuntimeError("Copie de secours incorrecte.")
    print("OK · 2 traces HotSpot, copie vérifiée, sortie Java", result)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        run(Path(tmp))
