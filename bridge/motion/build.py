"""Compilation hors ligne avec le JDK 21, sans inclure les API des mods."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bridge.models.build import BPM, STUBS as MODELS, compile_sources

DEST = HERE.parents[1] / "couchcraft-motion.jar"
PACKAGE = "fr.couchcraft.motion"
CONFIG = "couchcraft-motion.mixins.json"
MIXINS = ["SpaDecisions", "View", "Locomotion", "FirstPersonArms"]
UNITS = ["Motion", "Stride", "Arms", "Swing", "HandPass", *("mixin/" + name for name in MIXINS)]
SOURCES = [HERE / (name.split("/")[-1] + ".java") for name in UNITS]
CLASSES = [PACKAGE.replace(".", "/") + "/" + name + ".class" for name in UNITS]
SPA = "com.huaxiaosheng.spapacks."
CAP = BPM + "capability.PlayerCapability"
BONE = BPM + "geckolib3.core.processor.IBone"
PLAYER = "net.minecraft.client.player.AbstractClientPlayer"
STUBS = {
    **MODELS,
    "org.spongepowered.asm.mixin.Shadow": "@interface Shadow {boolean remap();}",
    "org.spongepowered.asm.mixin.injection.Redirect": "@interface Redirect {String[] method(); At at(); boolean remap();}",
    "org.spongepowered.asm.mixin.injection.At": """@interface At {
        String value(); String target() default ""; int ordinal() default -1;
    }""",
    "org.spongepowered.asm.mixin.Unique": "@interface Unique {}",
    "org.spongepowered.asm.mixin.gen.Invoker": "@interface Invoker {String value(); boolean remap();}",
    "org.joml.Quaternionf": "class Quaternionf {}",
    "org.joml.Vector3f": "class Vector3f { public float x; }",
    "fr.couchcraft.models.Models": """class Models {
        public static boolean retained(com.elfmcys.yesstevemodel.capability.PlayerCapability cap) {
            return cap.retained;
        }
    }""",
    CAP: MODELS[CAP].rstrip()[:-1] + """
        public boolean retained = true, state = true, switching;
        public boolean hasRenderState(){return state;}
        public boolean isModelSwitching(){return switching;}
        public float getRenderStateNetHeadYaw(){return 17f;}
        public float getRenderStateHeadPitch(){return 21f;}
    }""",
    BPM+"client.entity.PlayerGeoEntity": "class PlayerGeoEntity extends com.elfmcys.yesstevemodel.geckolib3.core.AnimatableEntity {}",
    BPM+"client.renderer.HandItemRenderer": "class HandItemRenderer {}",
    BPM+"geckolib3.geo.render.built.GeoBone": """class GeoBone {
        public final String name;
        public GeoBone(String n){name=n;}
        public String getName(){return name;}
    }""",
    BPM+"geckolib3.geo.render.built.GeoModel": """class GeoModel {
        public final java.util.List<GeoBone> bones = new java.util.ArrayList<>();
        public java.util.List<GeoBone> topLevelBones(){return bones;}
    }""",
    BPM+"geckolib3.geo.animated.AnimatedGeoModel":
        MODELS[BPM+"geckolib3.geo.animated.AnimatedGeoModel"].rstrip()[:-1] + """
        private final com.elfmcys.yesstevemodel.geckolib3.geo.render.built.GeoModel geo =
                new com.elfmcys.yesstevemodel.geckolib3.geo.render.built.GeoModel();
        public com.elfmcys.yesstevemodel.geckolib3.geo.render.built.GeoModel getGeoModel(){return geo;}
    }""",
    BONE: """interface IBone {
        float getPivotY(); float getRotationX(); void setRotationX(float angle);
        float getRotationY(); void setRotationY(float angle);
        float getRotationZ(); void setRotationZ(float angle);
        org.joml.Vector3f getInitialRotation();
    }""",
    BPM+"geckolib3.core.event.predicate.AnimationEvent": """class AnimationEvent<T> {
        public float speed = 0.8f;
        public float getPartialTick(){return .5f;}
        public boolean isMoving(){return speed > 1e-4f;}
        public float getLimbSwingAmount(){return speed;}
    }""",
    "net.minecraft.world.InteractionHand": "enum InteractionHand {MAIN_HAND, OFF_HAND}",
    "net.minecraft.world.item.ItemStack": "class ItemStack {public boolean empty=true; public boolean isEmpty(){return empty;}}",
    PLAYER: """class AbstractClientPlayer extends net.minecraft.world.entity.player.Player {
        public int tickCount = 100, hurtTime, calls, decisions;
        public boolean offGround, passenger, crouch, swim, water, flight, climb, use, swinging, unsupported;
        public boolean onGround(){return !offGround;}
        public boolean isPassenger(){return passenger;}
        public boolean isCrouching(){return crouch;}
        public boolean isVisuallySwimming(){return swim;}
        public boolean isInWater(){return water;}
        public boolean isFallFlying(){return flight;}
        public boolean onClimbable(){return climb;}
        public boolean isUsingItem(){return use;}
        public float angle, progress, pitch;
        public net.minecraft.world.InteractionHand hand = net.minecraft.world.InteractionHand.MAIN_HAND;
        public net.minecraft.world.InteractionHand used = net.minecraft.world.InteractionHand.MAIN_HAND;
        public net.minecraft.world.entity.HumanoidArm main = net.minecraft.world.entity.HumanoidArm.RIGHT;
        public net.minecraft.world.entity.HumanoidArm getMainArm(){return main;}
        public net.minecraft.world.InteractionHand getUsedItemHand(){return used;}
        public float getSwingAnimation(float partial){return progress;}
        public float getXRot(float partial){return pitch;}
        public final net.minecraft.world.item.ItemStack primary=new net.minecraft.world.item.ItemStack();
        public final net.minecraft.world.item.ItemStack other=new net.minecraft.world.item.ItemStack();
        public net.minecraft.world.item.ItemStack getMainHandItem(){return primary;}
        public net.minecraft.world.item.ItemStack getOffhandItem(){return other;}
    }""",
    SPA+"animation.external.ExternalPose": "class ExternalPose {public void clear(){}}",
    SPA+"platform.Game": """class Game {
        public static float partialTick(){return .5f;}
        public static net.minecraft.world.InteractionHand swingHand(net.minecraft.world.entity.LivingEntity p) {
            return ((net.minecraft.client.player.AbstractClientPlayer)p).hand;
        }
        public static boolean swinging(net.minecraft.world.entity.LivingEntity p) {
            return ((net.minecraft.client.player.AbstractClientPlayer)p).swinging;
        }
    }""",
    SPA+"rig.Skeleton": """class Skeleton {
        public static final Skeleton ALEX = new Skeleton(), CHAIN = new Skeleton();
        public final java.util.List<String> names = java.util.List.of("torso", "torso_upper",
            "left_leg", "right_leg", "left_arm", "right_arm", "left_leg_lower",
            "right_leg_lower", "left_arm_lower", "right_arm_lower");
        public int boneCount(){return names.size();}
        public int boneIndex(String name){return names.indexOf(name);}
    }""",
    SPA+"animation.Pose": "class Pose {public static float[][] create(){throw new AssertionError();}}",
    SPA+"animation.Clip": """class Clip {
        public int end(){return 0;}
        public void sample(double f, float[][] p){throw new AssertionError();}
        public static Clip parse(String id, java.io.Reader r){throw new AssertionError();}
    }""",
    SPA+"rig.LiveRig": """class LiveRig {
        public LiveRig(Skeleton rig){}
        public void rebasePose(float[][] input, LiveRig other, float[][] output){throw new AssertionError();}
        public void solve(float[][] data, float[][] palette){throw new AssertionError();}
    }""",
    SPA+"client.PlayerAnimations": """class PlayerAnimations {
        public static boolean supported(net.minecraft.client.player.AbstractClientPlayer p){return !p.unsupported;}
        public static void sample(net.minecraft.client.player.AbstractClientPlayer p, double seconds,
                float[][] vanilla, com.huaxiaosheng.spapacks.animation.external.ExternalPose external,
                float[][] palette, org.joml.Quaternionf[] items, org.joml.Vector3f[] offsets) {
            assert ++p.calls == p.decisions && vanilla == null && items.length == 2 && offsets.length == 2;
            assert seconds == (p.tickCount + .5) / 20;
            for (int i=0; i<palette.length; i++) {
                double angle = .31;
                if (i>=2) angle += (i%2 == 0 ? -1 : 1) * p.angle;
                if (i>=6) angle -= .17;
                float[] m = palette[i];
                float c = (float)Math.cos(angle), s = (float)Math.sin(angle);
                m[0]=1; m[5]=c; m[6]=-s; m[9]=s; m[10]=c;
            }
        }
    }""",
}


def build(dest=DEST):
    meta = {"schemaVersion": 1, "id": "couchcraft_motion", "version": "1.1.0+26.3",
            "environment": "client", "name": "Couchcraft Motion", "mixins": [CONFIG],
            "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25",
                        "couchcraft_models": "=1.1.0+26.3", "better_player_model": "=1.1.6",
                        "couchcraft_animations": "=1.0.0+26.3", "spa_packs": "=2.1.0+26.3"}}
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
