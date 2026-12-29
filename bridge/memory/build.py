"""Construire l'utilitaire local avec le JDK 21, hors réseau."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
DEST = HERE.parents[1] / "couchcraft-memory.jar"
ENTRY = "fr.couchcraft.memory.Vault"
CLASS = ENTRY.replace(".", "/") + ".class"


def build(dest=DEST):
    with TemporaryDirectory() as work:
        root = Path(work)
        subprocess.run(["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-source", "21", "-target", "21",
                        "-encoding", "UTF-8", "-proc:none", "-g:none", "-d", root, HERE / "Vault.java"],
                       check=True)
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo(CLASS), (root / CLASS).read_bytes())


if __name__ == "__main__":
    build()
