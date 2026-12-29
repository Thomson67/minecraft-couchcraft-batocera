"""Recompiler le complément client avec un JDK 21, sans téléchargement."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bridge.build import compile_sources, STUBS as BASE

DEST = HERE.parents[1] / "couchcraft-models.jar"
PACKAGE = "fr.couchcraft.models"
CONFIG = "couchcraft-models.mixins.json"
MIXINS = ["PerView", "KeepViews", "FirstPerson", "Accessories", "HeldItems"]
UNITS = ["Models", "BodyPass", *("mixin/" + name for name in MIXINS)]
SOURCES = [HERE / (name.split("/")[-1] + ".java") for name in UNITS]
CLASSES = [PACKAGE.replace(".", "/") + "/" + name + ".class" for name in UNITS]
BPM = "com.elfmcys.yesstevemodel."
# Contrats binaires Fabric 26.3, Couchcraft et Better Player Model 1.1.6.
# Les doubles et le programme de contrôle ne sont jamais livrés dans le mod.
STUBS = {
    **{name: code for name, code in BASE.items() if name.startswith(("net.fabricmc.", "org.spongepowered."))},
    "org.spongepowered.asm.mixin.injection.Inject": """@interface Inject {
        String[] method(); At[] at(); boolean cancellable(); boolean remap();
    }""",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable": """class CallbackInfoReturnable<T> {
        public T value;
        public T getReturnValue(){return value;}
        public void setReturnValue(T v){value=v;}
    }""",
    "net.fabricmc.api.EnvType": "enum EnvType {CLIENT, SERVER}",
    "net.minecraft.client.Minecraft": """class Minecraft {
        private static final Minecraft mc = new Minecraft();
        public static Minecraft getInstance(){return mc;}
        public net.minecraft.client.player.LocalPlayer player;
    }""",
    "net.minecraft.client.renderer.entity.state.AvatarRenderState": "class AvatarRenderState {}",
    "dev.tr7zw.firstperson.access.LivingEntityRenderStateAccess": """interface LivingEntityRenderStateAccess {
        boolean isCameraEntity(); boolean hideLeftArm(); boolean hideRightArm();
    }""",
    "net.minecraft.world.entity.LivingEntity": "class LivingEntity extends Entity {}",
    "net.minecraft.world.entity.HumanoidArm": "enum HumanoidArm { LEFT, RIGHT }",
    "net.minecraft.world.item.ItemStack": "class ItemStack {}",
    "net.minecraft.world.item.ItemDisplayContext": "enum ItemDisplayContext {}",
    "com.mojang.blaze3d.vertex.PoseStack": "class PoseStack {}",
    "net.minecraft.client.renderer.SubmitNodeCollector": "interface SubmitNodeCollector {}",
    "rip.ysm.compat.firstperson.fabric.FirstPersonCompatImpl": "class FirstPersonCompatImpl {}",
    "it.unimi.dsi.fastutil.ints.Int2ReferenceMap": "interface Int2ReferenceMap<V> {V get(int key);}",
    **{BPM+"client.renderer.layer."+name: "class "+name+" {}" for name in
       ("CustomPlayerArmorLayer", "CustomPlayerParrotLayer", "CustomPlayerItemInHandLayer")},
    BPM+"client.renderer.ModelPreviewRenderer": """class ModelPreviewRenderer {
        public static boolean preview, extra;
        public static boolean isPreview(){return preview;}
        public static boolean isExtraPlayer(){return extra;}
    }""",
    BPM+"geckolib3.core.molang.util.StringPool": """class StringPool {
        public static int computeIfAbsent(String name){return name.hashCode();}
    }""",
    BPM+"geckolib3.core.processor.IBone": """interface IBone {
        float getScaleX(); float getScaleY(); float getScaleZ();
        void setScaleX(float scale); void setScaleY(float scale); void setScaleZ(float scale);
    }""",
    BPM+"geckolib3.geo.animated.AnimatedGeoModel": """class AnimatedGeoModel {
        public final java.util.Map<Integer, com.elfmcys.yesstevemodel.geckolib3.core.processor.IBone>
            map = new java.util.HashMap<>();
        public it.unimi.dsi.fastutil.ints.Int2ReferenceMap<com.elfmcys.yesstevemodel.geckolib3.core.processor.IBone>
            bones(){return map::get;}
        public com.elfmcys.yesstevemodel.geckolib3.core.processor.IBone allHeadBone(){return map.get("AllHead".hashCode());}
    }""",
    "net.minecraft.network.chat.Component": "interface Component {}",
    "net.minecraft.world.level.Level": "class Level {}",
    "net.minecraft.world.entity.Entity": """class Entity {
        public net.minecraft.world.level.Level level;
        public java.util.UUID uuid; public boolean removed;
        public net.minecraft.world.level.Level level(){return level;}
        public boolean isRemoved(){return removed;}
        public java.util.UUID getUUID(){return uuid;}
    }""",
    "net.minecraft.world.entity.player.Player": "class Player extends net.minecraft.world.entity.LivingEntity {}",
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
    "net.neoforged.neoforge.common.ModConfigSpec": """class ModConfigSpec {
        public static class ConfigValue<T> {
            public boolean loaded;
            public T value;
            public int changes;
            public void set(T selected) {assert loaded; value = selected; changes++;}
        }
        public static class BooleanValue extends ConfigValue<Boolean> {
            public boolean getAsBoolean() {
                if (!loaded) throw new IllegalStateException("Loading");
                return value;
            }
        }
    }""",
    BPM+"config.ExtraPlayerRenderConfig": """class ExtraPlayerRenderConfig {
        public static net.neoforged.neoforge.common.ModConfigSpec.BooleanValue DISABLE_PLAYER_RENDER;
    }""",
    BPM+"client.model.ModelAssembly": "class ModelAssembly {}",
    BPM+"client.ClientModelManager": """class ClientModelManager {
        public static int generation, imports;
        public static final java.util.Set<String> loaded = new java.util.HashSet<>();
        public static int getCurrentSyncSessionId(){return generation;}
        public static com.elfmcys.yesstevemodel.client.model.ModelAssembly getBuiltinDefaultModel(){
            return new com.elfmcys.yesstevemodel.client.model.ModelAssembly();
        }
        public static boolean isLocalOnlyModel(String key){return loaded.contains(key);}
        public static java.util.Optional<?> getModelContext(String key){
            return loaded.contains(key) ? java.util.Optional.of(key) : java.util.Optional.empty();
        }
        public static void importLocalModel(String id, String file, byte[] bytes,
                java.util.function.Consumer<net.minecraft.network.chat.Component> cb){
            assert file.startsWith(id+".") && bytes.length>0;
            imports++; loaded.add(id); cb.accept(null);
        }
    }""",
    BPM+"geckolib3.core.AnimatableEntity": """class AnimatableEntity {
        public final com.elfmcys.yesstevemodel.geckolib3.geo.animated.AnimatedGeoModel model =
            new com.elfmcys.yesstevemodel.geckolib3.geo.animated.AnimatedGeoModel();
        public com.elfmcys.yesstevemodel.geckolib3.geo.animated.AnimatedGeoModel getCurrentModel(){return model;}
    }""",
    BPM+"capability.PlayerCapability": """final class PlayerCapability extends com.elfmcys.yesstevemodel.geckolib3.core.AnimatableEntity {
        private final net.minecraft.world.entity.player.Player player;
        public int loads; public boolean disabled;
        private String id = "default";
        public PlayerCapability(net.minecraft.world.entity.player.Player p){player=p;}
        public net.minecraft.world.entity.Entity getEntity(){return player;}
        public void initModelWithTexture(String name, String texture){id=name; loads++;}
        public void clearModel(){id="default";}
        public String getModelId(){return id;}
        public boolean isForceDisabled(){return disabled;}
        public boolean isModelActive(){return !disabled && loads > 0;}
    }""",
}


def build(dest=DEST):
    meta = {"schemaVersion": 1, "id": "couchcraft_models", "version": "1.1.0+26.3", "environment": "client",
            "name": "Couchcraft 3D", "mixins": [CONFIG], "entrypoints": {"client": [PACKAGE + ".Models"]},
            "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25",
                        "fabric-api": "*", "better_player_model": "=1.1.6"}}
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
