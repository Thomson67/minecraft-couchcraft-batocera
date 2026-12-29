"""Vérification du mod sur des doubles locaux, sans SDL ni Minecraft."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import CLASSES, CONFIG, DEST, HERE, SOURCES, STUBS, build, compile_sources


def check():
    with ZipFile(DEST) as jar:
        assert set(jar.namelist()) == {"fabric.mod.json", CONFIG, *CLASSES}
        assert json.loads(jar.read(CONFIG))["required"] is False
        assert json.loads(jar.read("fabric.mod.json"))["environment"] == "client"
    with TemporaryDirectory() as work:
        root = Path(work)
        staged = root / DEST.name
        build(staged)
        if staged.read_bytes() != DEST.read_bytes():
            raise ValueError("Le JAR livré ne correspond pas aux sources.")
        compile_sources(root, STUBS, [*SOURCES, HERE / "ReconnectProbe.java"])
        for name in CLASSES:
            (root / name).unlink()
        cp = os.pathsep.join((str(DEST), work))
        subprocess.run(["java", "-ea", "-cp", cp, "ReconnectProbe"], check=True)
    print("Couchcraft Reconnect · JAR identique, J1 à J4, coupures, doublons et départs volontaires OK")


if __name__ == "__main__":
    check()
