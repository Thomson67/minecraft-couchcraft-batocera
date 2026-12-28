"""Reconstruire le JAR et contrôler les six couches sans GPU ni connexion réseau."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from build import DEPS, DEST, PACKAGE, STUBS, build, compile_sources


# L'accesseur statique est normalement réécrit par Fabric au chargement.
ACCESS = """interface BendAccess {
    record Slot(com.mojang.blaze3d.vertex.VertexConsumer target,
                com.mojang.blaze3d.vertex.PoseStack.Pose pose, int index)
                implements com.mojang.blaze3d.vertex.VertexConsumer {}
    static com.mojang.blaze3d.vertex.VertexConsumer callSkinnedAtRest(com.mojang.blaze3d.vertex.VertexConsumer out,
            com.mojang.blaze3d.vertex.PoseStack.Pose pose, int index) {return new Slot(out, pose, index);}
}"""

PROBE = """
import com.mojang.blaze3d.vertex.*;
import dev.tr7zw.skinlayers.accessor.ModelPartInjector;
import dev.tr7zw.skinlayers.api.*;
import net.minecraft.client.model.geom.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

class Probe extends AnimatedLayers {
    static class Layer extends ModelPart implements ModelPartInjector {
        Mesh mesh;
        public Mesh getInjectedMesh() {return mesh;}
        public OffsetProvider getOffsetProvider() {return (p, m) -> p.translate(0, 0, 3);}
        public void prepareTranslateAndRotate(PoseStack p) {p.translate(0, 2, 0);}
    }

    public static void main(String[] args) throws Exception {
        var rig = new Probe();
        var parts = new ModelPart[6];
        var layers = new Layer[6];
        for (String name : new String[]{"parts", "layers"}) {
            var field = AnimatedLayers.class.getDeclaredField(name);
            field.setAccessible(true);
            field.set(rig, name.equals("parts") ? parts : layers);
        }
        var draw = AnimatedLayers.class.getDeclaredMethod("couchcraft$drawLayers", PoseStack.class,
            VertexConsumer.class, int.class, int.class, int.class, CallbackInfoReturnable.class);
        draw.setAccessible(true);
        for (int view = 0; view < 4; view++) {
            var pose = new PoseStack();
            var vertices = new VertexConsumer() {};
            int[] calls = new int[6];
            for (int j = 0; j < 6; j++) {
                final int i = j;
                parts[i] = new ModelPart();
                parts[i].origin = new PartPose(16 * i, 0, 0);
                var layer = layers[i] = new Layer();
                layer.mesh = (part, rest, out, light, overlay, color) -> {
                    var slot = (BendAccess.Slot) out;
                    assert part == layer && slot.index() == i && slot.pose() == pose.last();
                    assert slot.target() == vertices && light == 5 && overlay == 6 && color == 7;
                    assert rest.x == i && rest.y == 2 && rest.z == 3;
                    calls[i]++;
                };
            }
            if (view == 1) layers[0].visible = false;
            if (view == 2) layers[2].mesh = null;
            if (view == 3) layers[5].mesh = Mesh.EMPTY;
            draw.invoke(rig, pose, vertices, 5, 6, 7, null);
            for (int i = 0; i < 6; i++) {
                boolean flat = (view == 2 && i == 2) || (view == 3 && i == 5);
                assert calls[i] == (flat || (view == 1 && i == 0) ? 0 : 1);
                assert layers[i].visible == flat;
            }
            assert pose.x == 0 && pose.y == 0 && pose.z == 0;
        }
    }
}
"""


def check():
    specs = json.loads(DEST.with_name("catalogue.lock.json").read_text())["graphics"]
    for key, version in DEPS.items():
        if specs[key]["version"] != version:
            raise ValueError(f"Vérifie les injections du pont avec la nouvelle version de {key}.")
    if len(sys.argv) > 1:
        spa = Path(sys.argv[1])
        if hashlib.sha512(spa.read_bytes()).hexdigest() != specs["spa_packs"]["sha512"]:
            raise ValueError("JAR de Smooth Player Animations différent de celui du catalogue.")
        javap = ["java", "-m", "jdk.jdeps/com.sun.tools.javap.Main", "-p"]
        info = subprocess.check_output([*javap, "-v", "-cp", DEST, PACKAGE + ".AnimatedLayers"], text=True)
        code = subprocess.check_output([*javap, "-c", "-cp", spa,
                                        "com.huaxiaosheng.spapacks.client.RigPlayerModel"], text=True)
        targets = re.findall(r'// Method ([^ ]+/AlexRenderer)\.draw:(\(\S+\)V)', code)
        if len(targets) != 2 or targets[0] != targets[1] or "ordinal=1" not in info:
            raise ValueError("Le passage de rendu de la seconde couche a changé.")
        owner, descriptor = targets[1]
        if f'target="L{owner};draw{descriptor}"' not in info:
            raise ValueError("La signature de la méthode de rendu est incorrecte.")
    with TemporaryDirectory() as work:
        root = Path(work)
        staged = root / DEST.name
        build(staged)
        if staged.read_bytes() != DEST.read_bytes():
            raise ValueError("Le JAR livré ne correspond pas aux sources.")
        compile_sources(root, {**STUBS, PACKAGE + ".BendAccess": ACCESS}, [])
        probe = root / "Probe.java"
        probe.write_text(f"package {PACKAGE};\n" + PROBE)
        cp = os.pathsep.join(map(str, (root, DEST)))
        subprocess.run(["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-proc:none",
                        "-cp", cp, "-d", root, probe], check=True)
        subprocess.run(["java", "-ea", "-cp", cp, PACKAGE + ".Probe"], check=True)
    print("Couchcraft Relief · six couches et quatre vues simulées OK")


if __name__ == "__main__":
    check()
