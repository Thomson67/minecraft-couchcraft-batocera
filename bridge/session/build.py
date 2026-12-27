"""Recompiler avec python3 bridge/session/build.py et un JDK 21. Aucun téléchargement."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
DEST = HERE.parents[1] / "couchcraft-session.jar"
CLASS = "fr/couchcraft/session/Launch.class"
JAVAC = ("java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-encoding", "UTF-8",
         "-proc:none", "-source", "21", "-target", "21", "-g:none")


def build(dest=DEST):
    with TemporaryDirectory() as work:
        root = Path(work)
        # Le classpath de jeu fournira la vraie classe Fabric à l'exécution.
        stub = root / "KnotClient.java"
        stub.write_text("package net.fabricmc.loader.impl.launch.knot; "
                        "public class KnotClient { public static void main(String[] args) {} }")
        subprocess.run([*JAVAC, "-d", root, HERE / "Launch.java", stub], check=True)
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo(CLASS), (root / CLASS).read_bytes())


if __name__ == "__main__":
    build()
