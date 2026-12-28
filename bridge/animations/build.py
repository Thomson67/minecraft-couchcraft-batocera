"""Reconstruction hors ligne du petit complément de Smooth Player Animations."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bridge.build import compile_sources

DEST = HERE.parents[1] / "couchcraft-animations.jar"
CONFIG = "couchcraft-animations.mixins.json"
PACKAGE = "fr.couchcraft.animations.mixin"
CLASS = PACKAGE.replace(".", "/") + "/SharedViews.class"

# Signatures de compilation et doubles pour check.py, jamais copiés dans le JAR.
STUBS = {
    "org.spongepowered.asm.mixin.Mixin": "@interface Mixin { Class<?>[] value(); boolean remap(); }",
    "org.spongepowered.asm.mixin.injection.At": "@interface At { String value(); }",
    "org.spongepowered.asm.mixin.injection.Inject": """@interface Inject {
        String[] method(); At[] at(); boolean cancellable(); boolean remap();
    }""",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfo": """class CallbackInfo {
        public boolean cancelled;
        public void cancel() {cancelled = true;}
    }""",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable": """class CallbackInfoReturnable<T>
        extends CallbackInfo { public T result; public void setReturnValue(T x) {result=x; cancel();} }""",
    "com.huaxiaosheng.spapacks.client.PlayerAnimations": "class PlayerAnimations {}",
    "net.minecraft.client.Minecraft": "class Minecraft {public net.minecraft.client.multiplayer.ClientLevel level;}",
    "net.minecraft.world.level.Level": "class Level {}",
    "net.minecraft.client.multiplayer.ClientLevel": "class ClientLevel extends net.minecraft.world.level.Level {}",
    "net.minecraft.client.player.AbstractClientPlayer": """class AbstractClientPlayer {
        public net.minecraft.world.level.Level world;
        public boolean removed;
        public boolean isRemoved() {return removed;}
        public net.minecraft.world.level.Level level() {return world;}
    }""",
    "net.minecraft.client.player.LocalPlayer": "class LocalPlayer extends AbstractClientPlayer {}",
    "dev.couchcraft.context.PlayerContext": """record PlayerContext(net.minecraft.client.player.LocalPlayer player) {}""",
    "dev.couchcraft.context.Couch": """class Couch {
        public static final java.util.List<PlayerContext> views = new java.util.ArrayList<>();
        public static boolean isSplit() {return views.size() > 1;}
        public static java.util.List<PlayerContext> contexts() {return views;}
    }""",
}


def build(dest=DEST):
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_sources(root, STUBS, [HERE / "SharedViews.java"])
        meta = {"schemaVersion": 1, "id": "couchcraft_animations", "version": "1.0.0+26.3",
                "name": "Couchcraft Animations", "environment": "client", "mixins": [CONFIG],
                "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25",
                            "spa_packs": "=2.1.0+26.3"}}
        mixin = {"required": True, "package": PACKAGE, "compatibilityLevel": "JAVA_21",
                 "client": ["SharedViews"], "injectors": {"defaultRequire": 1}}
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
            archive.writestr(ZipInfo(CONFIG), json.dumps(mixin))
            archive.writestr(ZipInfo(CLASS), (root / CLASS).read_bytes())


if __name__ == "__main__":
    build()
