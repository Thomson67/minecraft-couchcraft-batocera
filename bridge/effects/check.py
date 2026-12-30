"""Simulation des quatre caméras et des seize représentations des avatars."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from build import CLASSES, DEST, HERE, MIXINS, PACKAGE, SOURCES, STUBS, build, compile_sources


def check():
    with TemporaryDirectory() as work:
        root = Path(work)
        staged = root / DEST.name
        build(staged)
        if staged.read_bytes() != DEST.read_bytes():
            raise ValueError("Recompiler couchcraft-effects.jar.")
        for name in MIXINS:
            compiled = subprocess.check_output(["java", "-m", "jdk.jdeps/com.sun.tools.javap.Main",
                                                 "-p", "-v", "-classpath", str(DEST), PACKAGE + ".mixin." + name],
                                                text=True)
            invisible = compiled.rpartition("RuntimeInvisibleAnnotations:")[2]
            if not all("org.spongepowered.asm.mixin." + key in invisible for key in ("Mixin", "Pseudo")):
                raise ValueError(f"{name} doit rester facultatif")
        compile_sources(root, STUBS, [*SOURCES, HERE / "EffectsProbe.java"])
        for name in CLASSES:
            (root / name).unlink()
        cmd = ["java", "-ea", "-cp", os.pathsep.join(map(str, [root, DEST])), PACKAGE + ".mixin.EffectsProbe"]
        settings = root / "dev/tr7zw/skinlayers/accessor/PlayerSettings.class"
        for body, layers in (("1010", "0110"), ("0101", "1001"), ("1111", "0010"), ("0100", "1111"),
                             ("bad", "000"), (None, "1011"), ("0110", None)):
            env = dict(os.environ)
            for variable, value in (("COUCHCRAFT_BODY_MASK", body), ("COUCHCRAFT_LAYERS_MASK", layers)):
                if value is None:
                    env.pop(variable, None)
                else:
                    env[variable] = value
            if layers is None:
                settings.unlink()  # La classe facultative ne doit pas être résolue pour une session sans relief.
            expected = lambda v: "-" if v is None else v if len(v) == 4 else "1111"
            subprocess.run([*cmd, expected(body), expected(layers)], env=env, check=True)
        print("OK — quatre vues, seize avatars, F6, départ et retour, mods facultatifs et masques incomplets.")


if __name__ == "__main__":
    check()
