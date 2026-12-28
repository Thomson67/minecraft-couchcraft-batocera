"""Reconstruire le complément 3D Skin Layers + Smooth Player Animations avec un JDK 21."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bridge.build import compile_sources

DEST = HERE.parents[1] / "couchcraft-relief.jar"
CONFIG = "couchcraft-relief.mixins.json"
PACKAGE = "fr.couchcraft.relief.mixin"
MIXINS = ("BendAccess", "AnimatedLayers")
DEPS = {"spa_packs": "2.1.0+26.3", "skinlayers3d": "1.12.0"}

# Seuls les deux mixins seront distribués. Les doubles servent aussi au test hors ligne.
STUBS = {
    "org.spongepowered.asm.mixin.Mixin": "@interface Mixin { Class<?>[] value(); boolean remap(); }",
    "org.spongepowered.asm.mixin.Final": "@interface Final {}",
    "org.spongepowered.asm.mixin.Shadow": "@interface Shadow {}",
    "org.spongepowered.asm.mixin.Unique": "@interface Unique {}",
    "org.spongepowered.asm.mixin.gen.Invoker": "@interface Invoker { String value(); boolean remap(); }",
    "org.spongepowered.asm.mixin.injection.At": "@interface At { String value(); String target(); int ordinal(); }",
    "org.spongepowered.asm.mixin.injection.Inject": "@interface Inject { String[] method(); At[] at(); boolean remap(); }",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable": "class CallbackInfoReturnable<T> {}",
    "com.huaxiaosheng.spapacks.client.RigPlayerModel": "class RigPlayerModel {}",
    "com.huaxiaosheng.spapacks.client.RigBend": "class RigBend {}",
    "com.mojang.blaze3d.vertex.VertexConsumer": "interface VertexConsumer {}",
    "com.mojang.blaze3d.vertex.PoseStack": """class PoseStack {
        public static class Pose {}
        public float x, y, z;
        public void setIdentity() {x = y = z = 0;}
        public void translate(float a, float b, float c) {x += a; y += b; z += c;}
        private final Pose pose = new Pose();
        public Pose last() {return pose;}
    }""",
    "net.minecraft.client.model.geom.PartPose": "record PartPose(float x, float y, float z) {}",
    "net.minecraft.client.model.geom.ModelPart": """class ModelPart {
        public boolean visible = true;
        public PartPose origin;
        public PartPose getInitialPose() {return origin;}
    }""",
    "dev.tr7zw.skinlayers.api.Mesh": """interface Mesh {
        Mesh EMPTY = (part, pose, output, light, overlay, color) -> {};
        void render(net.minecraft.client.model.geom.ModelPart part, com.mojang.blaze3d.vertex.PoseStack pose,
                    com.mojang.blaze3d.vertex.VertexConsumer output, int light, int overlay, int color);
    }""",
    "dev.tr7zw.skinlayers.api.OffsetProvider": """interface OffsetProvider {
        void applyOffset(com.mojang.blaze3d.vertex.PoseStack pose, Mesh mesh);
    }""",
    "dev.tr7zw.skinlayers.accessor.ModelPartInjector": """interface ModelPartInjector {
        dev.tr7zw.skinlayers.api.Mesh getInjectedMesh();
        dev.tr7zw.skinlayers.api.OffsetProvider getOffsetProvider();
        void prepareTranslateAndRotate(com.mojang.blaze3d.vertex.PoseStack pose);
    }""",
}


def build(dest=DEST):
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_sources(root, STUBS, [HERE / (name + ".java") for name in MIXINS])
        meta = {"schemaVersion": 1, "id": "couchcraft_relief", "version": "1.0.0+26.3",
                "name": "Couchcraft Relief", "environment": "client", "mixins": [CONFIG],
                "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25",
                            **{key: "=" + version for key, version in DEPS.items()}}}
        mixin = {"required": False, "package": PACKAGE, "compatibilityLevel": "JAVA_21",
                 "client": MIXINS, "injectors": {"defaultRequire": 1}}
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
            archive.writestr(ZipInfo(CONFIG), json.dumps(mixin))
            for name in MIXINS:
                path = PACKAGE.replace(".", "/") + "/" + name + ".class"
                archive.writestr(ZipInfo(path), (root / path).read_bytes())


if __name__ == "__main__":
    build()
