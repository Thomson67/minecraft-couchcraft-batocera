"""Reconstruction hors ligne du filtre des vues et des vêtements par joueur."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bridge.build import compile_sources

DEST = HERE.parents[1] / "couchcraft-effects.jar"
PACKAGE = "fr.couchcraft.effects"
CONFIG = "couchcraft-effects.mixins.json"
MIXINS = ["Body", "Toggle", "Layers"]
SOURCES = [HERE / (name + ".java") for name in ["Effects", *MIXINS]]
CLASSES = [PACKAGE.replace(".", "/") + "/" + name + ".class"
           for name in ["Effects", *("mixin/" + name for name in MIXINS)]]

# Contrats binaires 26.3. Les doubles et le contrôle ne sont jamais livrés.
STUBS = {
    "org.spongepowered.asm.mixin.Mixin": "@interface Mixin { String[] targets(); boolean remap(); }",
    # L’espace empêche compile_sources d’ajouter RUNTIME. Mixin lit @Pseudo dans RuntimeInvisibleAnnotations.
    "org.spongepowered.asm.mixin.Pseudo": "@ interface Pseudo {}",
    "org.spongepowered.asm.mixin.Shadow": "@interface Shadow {}",
    "org.spongepowered.asm.mixin.injection.At": '@interface At { String value(); String target() default ""; }',
    "org.spongepowered.asm.mixin.injection.Inject": """@interface Inject {
        String[] method(); At[] at(); boolean cancellable(); boolean remap();
    }""",
    "com.llamalad7.mixinextras.injector.ModifyExpressionValue": """@interface ModifyExpressionValue {
        String[] method(); org.spongepowered.asm.mixin.injection.At[] at(); boolean remap();
    }""",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable": """class CallbackInfoReturnable<T> {
        public T value;
        public void setReturnValue(T v){value=v;}
    }""",
    "dev.tr7zw.skinlayers.accessor.PlayerSettings": "interface PlayerSettings {}",
    "net.minecraft.client.Minecraft": """class Minecraft {
        public static final Minecraft client = new Minecraft();
        public net.minecraft.world.entity.Entity camera;
        public static Minecraft getInstance(){return client;}
        public net.minecraft.world.entity.Entity getCameraEntity(){return camera;}
    }""",
    "net.minecraft.world.level.Level": "class Level {}",
    "net.minecraft.world.entity.Entity": """class Entity {
        public net.minecraft.world.level.Level level;
        public java.util.UUID uuid; public boolean removed;
        public net.minecraft.world.level.Level level(){return level;}
        public boolean isRemoved(){return removed;}
        public java.util.UUID getUUID(){return uuid;}
    }""",
    "net.minecraft.world.entity.Avatar": "class Avatar extends Entity {}",
    "net.minecraft.world.entity.player.Player": "class Player extends net.minecraft.world.entity.Avatar {}",
    "net.minecraft.client.player.AbstractClientPlayer": "class AbstractClientPlayer extends net.minecraft.world.entity.player.Player {}",
    "net.minecraft.client.player.LocalPlayer": "class LocalPlayer extends AbstractClientPlayer {}",
    "dev.couchcraft.context.PlayerContext": """class PlayerContext {
        public final int slot;
        public boolean removed;
        public net.minecraft.client.player.LocalPlayer local;
        public PlayerContext(int slot){this.slot = slot;}
        public net.minecraft.client.player.LocalPlayer player(){return local;}
        public boolean isRemoved(){return removed;}
    }""",
    "dev.couchcraft.context.Couch": """class Couch {
        public static final java.util.List<PlayerContext> views = new java.util.ArrayList<>();
        public static java.util.List<PlayerContext> contexts(){return views;}
    }""",
}


def build(dest=DEST):
    meta = {"schemaVersion": 1, "id": "couchcraft_effects", "version": "1.0.0+26.3", "environment": "client",
            "name": "Couchcraft Player Effects", "mixins": [CONFIG],
            "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25"}}
    mixin = {"required": True, "package": PACKAGE + ".mixin", "compatibilityLevel": "JAVA_21",
             "client": MIXINS, "injectors": {"defaultRequire": 1}}
    with TemporaryDirectory() as work, ZipFile(dest, "w") as jar:
        root = Path(work)
        compile_sources(root, STUBS, SOURCES)
        jar.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
        jar.writestr(ZipInfo(CONFIG), json.dumps(mixin))
        for name in CLASSES:
            jar.writestr(ZipInfo(name), (root / name).read_bytes())


if __name__ == "__main__":
    build()
