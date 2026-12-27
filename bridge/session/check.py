"""Vérifier le pont Microsoft sur Linux sans Minecraft, réseau ni compte réel."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import CLASS, DEST, HERE, JAVAC, build

FAKE = b"TEST.A_b-C~+/XYZ.123=="
ARGS = ["--username", "Example_1", "--uuid", "87654321-4321-4321-8321-123456789abc",
        "--userType", "msa", "--clientId", "a6024680-1234-4343-9343-123412341234",
        "--xuid", "1234567890123456", "--gameDir", "/tmp/nom avec espaces", "--fullScreen"]


def check(java="java"):
    with TemporaryDirectory() as work:
        root = Path(work)
        build(root / "rebuilt.jar")
        assert (root / "rebuilt.jar").read_bytes() == DEST.read_bytes(), "Recompiler avec un JDK 21"
        with ZipFile(DEST) as jar:
            assert jar.namelist() == [CLASS]
        subprocess.run([*JAVAC, "-d", root, HERE / "KnotClient.java"], check=True)
        command = [java, "-ea", "-Xverify:all", "-cp", os.pathsep.join(map(str, (DEST, root))),
                   "fr.couchcraft.session.Launch"]

        def verify(token=FAKE, args=ARGS, *, entered=False, success=False):
            run = subprocess.run([*command, *args], input=token, capture_output=True, timeout=10)
            assert (run.returncode == 0) == success
            assert run.stdout.strip() == (b"KnotClient OK" if entered else b"")
            if success:
                assert not run.stderr
            else:
                assert b"Couchcraft" in run.stderr
            assert FAKE not in run.stdout + run.stderr
            if len(token) >= 8:
                assert token not in run.stdout + run.stderr

        verify(entered=True, success=True)
        verify(b"Q" * 16384, [*ARGS, "--version", "limit"], entered=True, success=True)
        verify(args=[*ARGS, "--version", "throw"], entered=True)
        for token in (b"", b"null", FAKE + b"\n", b"test public", b"\x00", b"\xff", b"Q" * 16385):
            verify(token)
        for index in range(0, 10, 2):
            verify(args=ARGS[:index] + ARGS[index + 2:])
            verify(args=ARGS + ARGS[index:index + 2])
            verify(args=ARGS[:index + 1] + [""] + ARGS[index + 2:])
        for extra in (["--accessToken", "null"], ["--accessToken=test"], ["-accessToken"], ["--"]):
            verify(args=ARGS + extra)
        verify(args=["mojang" if arg == "msa" else arg for arg in ARGS])
        print("OK · JAR reproductible, arguments Fabric, tube borné et erreurs sans jeton")


if __name__ == "__main__":
    check(*sys.argv[1:])
