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
MIXINS = ["SpaDecisions", "View", "Locomotion"]
UNITS = ["Motion", "Stride", *("mixin/" + name for name in MIXINS)]
SOURCES = [HERE / (name.split("/")[-1] + ".java") for name in UNITS]
CLASSES = [PACKAGE.replace(".", "/") + "/" + name + ".class" for name in UNITS]
SPA = "com.huaxiaosheng.spapacks."
CAP = BPM + "capability.PlayerCapability"
BONE = BPM + "geckolib3.core.processor.IBone"
PLAYER = "net.minecraft.client.player.AbstractClientPlayer"
STUBS = {
    **MODELS,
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
    BONE: """interface IBone {
        float getPivotY(); float getRotationX(); void setRotationX(float angle);
        org.joml.Vector3f getInitialRotation();
    }""",
    BPM+"geckolib3.core.event.predicate.AnimationEvent": """class AnimationEvent<T> {
        public float speed = 0.8f;
        public boolean isMoving(){return speed > 1e-4f;}
        public float getLimbSwingAmount(){return speed;}
    }""",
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
        public float angle;
    }""",
    SPA+"animation.external.ExternalPose": "class ExternalPose {public void clear(){}}",
    SPA+"platform.Game": """class Game {
        public static float partialTick(){return .5f;}
        public static boolean swinging(net.minecraft.world.entity.LivingEntity p) {
            return ((net.minecraft.client.player.AbstractClientPlayer)p).swinging;
        }
    }""",
    SPA+"rig.Skeleton": """class Skeleton {
        public static final Skeleton ALEX = new Skeleton();
        public final java.util.List<String> names = java.util.List.of("torso", "torso_upper",
            "left_leg", "right_leg", "left_arm", "right_arm", "left_leg_lower",
            "right_leg_lower", "left_arm_lower", "right_arm_lower");
        public int boneCount(){return names.size();}
        public int boneIndex(String name){return names.indexOf(name);}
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
    meta = {"schemaVersion": 1, "id": "couchcraft_motion", "version": "1.0.0+26.3",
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
