"""Tester le JAR installé avec des doubles et, si fourni, compiler aussi contre le vrai BPM."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from build import BPM, CLASSES, DEST, HERE, PACKAGE, SOURCES, STUBS, build, compile_sources


def check(real=None):
    with TemporaryDirectory() as work:
        root = Path(work)
        staged = root / DEST.name
        build(staged)
        if staged.read_bytes() != DEST.read_bytes():
            raise ValueError("Bridge à recompiler.")
        compile_sources(root, STUBS, [*SOURCES, HERE / "ModelsProbe.java"])
        for name in CLASSES:
            (root / name).unlink()
        subprocess.run(["java", "-ea", "-cp", os.pathsep.join(map(str, [root, DEST])), PACKAGE + ".ModelsProbe"],
                       env=dict(os.environ, COUCHCRAFT_MODELS_ROOT=work), check=True)
    if real:
        with TemporaryDirectory() as work:
            compile_sources(Path(work), {k:v for k,v in STUBS.items() if not k.startswith(BPM)}, SOURCES,
                            ("java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-classpath", str(real)))
            print("Compilation contre Better Player Model réussie.")


if __name__ == "__main__":
    check(*sys.argv[1:])
