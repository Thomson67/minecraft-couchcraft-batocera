"""Tester le JAR installé avec des doubles et, si fourni, compiler aussi contre le vrai BPM."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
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
        cmd = ["java", "-ea", "-cp", os.pathsep.join(map(str, [root, DEST])), PACKAGE + ".ModelsProbe"]
        env = dict(os.environ, COUCHCRAFT_MODELS_ROOT=work)
        env.pop("COUCHCRAFT_MODEL_HUD", None)
        for choice in (None, "invalid", "on", "off"):
            if choice:
                env["COUCHCRAFT_MODEL_HUD"] = choice
            subprocess.run(cmd if choice == "off" else [*cmd, "hud"], env=env, check=True)
        print("OK — aperçu du joueur activé, masqué, non défini ou inconnu, puis modifié en jeu.")
    if real:
        with TemporaryDirectory() as work:
            config = Path(work) / "config.jar"
            with ZipFile(real) as jar:
                [nested] = [p for p in jar.namelist() if p.startswith("META-INF/jars/forge-config-api-port-")
                            and p.endswith(".jar")]
                config.write_bytes(jar.read(nested))
            # La dépendance Forge cible Java 25. Vérifier ses signatures sans
            # exécuter son code ni imposer le JDK du jeu pour compiler le pont.
            cls = "net.neoforged.neoforge.common.ModConfigSpec$"
            api = subprocess.check_output(["java", "-m", "jdk.jdeps/com.sun.tools.javap.Main",
                                           "-classpath", str(config), "-public", "-s",
                                           cls + "BooleanValue", cls + "ConfigValue"], text=True)
            for signature in ("extends " + cls + "ConfigValue<java.lang.Boolean>",
                              "public boolean getAsBoolean();", "public void set(T);",
                              "descriptor: (Ljava/lang/Object;)V"):
                if signature not in api:
                    raise ValueError("API de configuration incompatible · " + signature)
            stubs = {k:v for k,v in STUBS.items() if not k.startswith(BPM)}
            compile_sources(Path(work), stubs, SOURCES,
                            ("java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-classpath", str(real)))
            print("Compilation contre Better Player Model réussie et API Forge Config vérifiée.")


if __name__ == "__main__":
    check(*sys.argv[1:])
