"""Tester le JAR installé avec des doubles et, si fourni, compiler aussi contre le vrai BPM."""
import os
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from build import BPM, CLASSES, DEST, HERE, MIXINS, PACKAGE, SOURCES, STUBS, build, compile_sources


def check_targets(real):
    """Les descripteurs dans les annotations ne sont pas vérifiés par javac."""
    javap = ["java", "-m", "jdk.jdeps/com.sun.tools.javap.Main", "-p", "-classpath"]
    for mixin in MIXINS:
        info = subprocess.check_output([*javap, str(DEST), "-v", PACKAGE + ".mixin." + mixin], text=True)
        targets = re.findall(r"class L([\w/$]+);", info.partition("RuntimeInvisibleAnnotations:")[2])
        methods = re.findall(r'method=\["(\w+)(\(.*?)"\]', info)
        if not targets or not methods:
            raise ValueError(f"Mixin incomplet · {mixin}")
        for cls in targets:
            target = subprocess.check_output([*javap, str(real), "-s", cls.replace("/", ".")], text=True)
            for name, descriptor in methods:
                if not re.search(r"\b" + name + r"\(.*\).*\n\s*descriptor: " + re.escape(descriptor) + r"\s", target):
                    raise ValueError(f"Point de rendu absent · {cls}.{name}{descriptor}")


def check(real=None):
    with TemporaryDirectory() as work:
        root = Path(work)
        staged = root / DEST.name
        build(staged)
        if staged.read_bytes() != DEST.read_bytes():
            raise ValueError("Bridge à recompiler.")
        compile_sources(root, STUBS, [*SOURCES, HERE / "ModelsProbe.java", HERE / "BodyProbe.java"])
        for name in CLASSES:
            (root / name).unlink()
        cmd = ["java", "-ea", "-cp", os.pathsep.join(map(str, [root, DEST])), PACKAGE + ".ModelsProbe"]
        env = dict(os.environ, COUCHCRAFT_MODELS_ROOT=work, COUCHCRAFT_BODY_MASK="1010")
        env.pop("COUCHCRAFT_MODEL_HUD", None)
        for choice in (None, "invalid", "on", "off"):
            if choice:
                env["COUCHCRAFT_MODEL_HUD"] = choice
            subprocess.run(cmd if choice == "off" else [*cmd, "hud"], env=env, check=True)
        for mask in ("0101", "1111", "0000"):
            if mask == "0000":
                (root / "dev/tr7zw/firstperson/access/LivingEntityRenderStateAccess.class").unlink()
            subprocess.run(cmd, env=dict(env, COUCHCRAFT_BODY_MASK=mask), check=True)
        print("OK — aperçu du joueur activé, masqué, non défini ou inconnu, puis modifié en jeu.")
    if real:
        check_targets(real)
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
            stubs = {k:v for k,v in STUBS.items() if not k.startswith((BPM, "rip.ysm."))}
            compile_sources(Path(work), stubs, SOURCES,
                            ("java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-classpath", str(real)))
            print("Compilation contre Better Player Model réussie et API Forge Config vérifiée.")


if __name__ == "__main__":
    check(*sys.argv[1:])
