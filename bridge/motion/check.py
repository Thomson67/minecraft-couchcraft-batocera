"""Tester le JAR installé, avec en option le JDK 25 et les dépendances locales."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import (BPM, CLASSES, DEST, HERE, MIXINS, PACKAGE, SOURCES, SPA,
                   STUBS, build, compile_sources)
import graphismes

INVOKER = PACKAGE + ".mixin.SpaDecisions"
DECISIONS = """interface SpaDecisions {
    static void couchcraft$decide(net.minecraft.client.player.AbstractClientPlayer p,
                                   double time, float yaw, float pitch) {
        assert yaw == 17f && pitch == 21f;
        p.decisions++;
    }
}"""
# Les deux entrées du jeu (décision et capture du joueur) sont remplacées.
# Les clips, le changement de squelette et les palettes viennent du vrai JAR.
CLIPS = """class PlayerAnimations {
    public static com.huaxiaosheng.spapacks.animation.Clip clip;
    public static double phase;
    static final com.huaxiaosheng.spapacks.rig.LiveRig chain =
        new com.huaxiaosheng.spapacks.rig.LiveRig(com.huaxiaosheng.spapacks.rig.Skeleton.CHAIN);
    static final com.huaxiaosheng.spapacks.rig.LiveRig bind =
        new com.huaxiaosheng.spapacks.rig.LiveRig(com.huaxiaosheng.spapacks.rig.Skeleton.ALEX);
    static final float[][] input = com.huaxiaosheng.spapacks.animation.Pose.create();
    static final float[][] output = com.huaxiaosheng.spapacks.animation.Pose.create();
    public static boolean supported(net.minecraft.client.player.AbstractClientPlayer p){return true;}
    public static void sample(net.minecraft.client.player.AbstractClientPlayer p, double seconds,
            float[][] vanilla, com.huaxiaosheng.spapacks.animation.external.ExternalPose external,
            float[][] palette, org.joml.Quaternionf[] items, org.joml.Vector3f[] offsets) {
        assert ++p.calls == p.decisions;
        clip.sample(phase, input);
        chain.rebasePose(input, bind, output);
        bind.solve(output, palette);
    }
}"""


def probe(java="java", classpath=()):
    stubs = {**STUBS, INVOKER: DECISIONS}
    sources = [HERE / "MotionProbe.java", HERE / "SwingProbe.java"]
    compiler = ["java", "-m", "jdk.compiler/com.sun.tools.javac.Main"]
    main = "MotionProbe"
    if classpath:
        stubs = {k:v for k,v in stubs.items() if not k.startswith(("org.joml.", SPA+"rig.", SPA+"animation."))}
        stubs[SPA+"client.PlayerAnimations"] = CLIPS
        sources.append(HERE / "ClipProbe.java")
        compiler = [str(Path(java).with_name("javac")), "-Xlint:-options"]
        main = "ClipProbe"
    # Tester les classes de production chargées depuis le JAR et non une recompilation.
    with TemporaryDirectory() as work:
        paths = os.pathsep.join(map(str, (work, DEST, *classpath)))
        compile_sources(Path(work), stubs, sources, [*compiler, "-classpath", paths])
        subprocess.run([java, "-ea", "-cp", paths, PACKAGE + "." + main], check=True)


def check_api(jdk, bpm, spa, joml, gson):
    classpath = os.pathsep.join(map(str, (bpm, spa, joml, gson, DEST.with_name("couchcraft-models.jar"))))
    javap = [jdk / "bin/javap", "-p", "-classpath"]
    stubs = {k:v for k,v in STUBS.items()
             if not k.startswith((SPA, BPM, "rip.ysm.", "org.joml.", "fr.couchcraft."))}
    with TemporaryDirectory() as work:
        compile_sources(Path(work), stubs, SOURCES,
                        [jdk / "bin/javac", "-Xlint:-options", "-cp", classpath])
    # Les noms et les descripteurs des injections ne sont pas vérifiés par javac.
    for mixin in MIXINS:
        info = subprocess.check_output([*javap, DEST, "-v", PACKAGE+".mixin."+mixin], text=True)
        [target] = re.findall(r"class L([\w/$]+);", info.partition("RuntimeInvisibleAnnotations:")[2])
        methods = re.findall(r'method=\["(\w+)(\(.*?)"\]', info)
        if mixin == "SpaDecisions":
            [name] = re.findall(r'value="(\w+)"', info)
            [desc] = re.findall(r'couchcraft\$decide\(.*?\).*?\n\s*descriptor: (\S+)', info)
            methods.append((name, desc))
        if mixin == "FirstPersonArms":
            code = subprocess.check_output([*javap, classpath, "-c", target.replace("/", ".")], text=True)
            copies = code.split("java/util/Arrays.copyOf:([FI)[F")
            if (len(copies) != 3 or "getMatrixData:()[F" not in copies[0]
                    or "getAbsPivotData:()[F" not in copies[1] or "PlayerGeoEntity geoModel;" not in code):
                raise ValueError("Ordre des copies de rendu incompatible avec la vue subjective.")
        if not methods:
            raise ValueError(f"Mixin incomplet · {mixin}")
        api = subprocess.check_output([*javap, classpath, "-s", target.replace("/", ".")], text=True)
        for name, descriptor in methods:
            if not re.search(r"\b" + name + r"\(.*\).*\n\s*descriptor: " + re.escape(descriptor) + r"\s", api):
                raise ValueError(f"Méthode absente · {target}.{name}{descriptor}")
    print("OK — compilation et signatures BPM et SPA.")
    probe(jdk / "bin/java", (spa, joml, gson))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", type=Path, nargs=5, metavar=("JDK25", "BPM", "SPA", "JOML", "GSON"))
    args = parser.parse_args()
    with TemporaryDirectory() as work:
        staged = Path(work) / DEST.name
        build(staged)
        if (staged.read_bytes() != DEST.read_bytes() or
                hashlib.sha256(DEST.read_bytes()).hexdigest() != graphismes.MOTION_HASH):
            raise ValueError("Recompiler le complément puis vérifier MOTION_HASH.")
        with ZipFile(DEST) as jar:
            if sorted(p for p in jar.namelist() if p.endswith(".class")) != sorted(CLASSES):
                raise ValueError("Classes inattendues.")
    probe()
    if args.api:
        check_api(*args.api)
