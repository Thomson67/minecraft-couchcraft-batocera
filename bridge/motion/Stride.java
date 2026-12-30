package fr.couchcraft.motion;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.geckolib3.core.molang.util.StringPool;
import com.elfmcys.yesstevemodel.geckolib3.core.processor.IBone;
import com.elfmcys.yesstevemodel.geckolib3.geo.animated.AnimatedGeoModel;
import com.huaxiaosheng.spapacks.animation.external.ExternalPose;
import com.huaxiaosheng.spapacks.client.PlayerAnimations;
import com.huaxiaosheng.spapacks.platform.Game;
import com.huaxiaosheng.spapacks.rig.Skeleton;
import fr.couchcraft.motion.mixin.SpaDecisions;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.HumanoidArm;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Transfert de la flexion locale. Les pivots et proportions restent ceux de YSM. */
final class Stride {
    private static final String[] JOINTS = {"LeftLeg", "RightLeg", "LeftArm", "RightArm",
                                           "LeftLowerLeg", "RightLowerLeg", "LeftForeArm", "RightForeArm"};
    private static final String[] SPA = {"left_leg", "right_leg", "left_arm", "right_arm",
                                        "left_leg_lower", "right_leg_lower", "left_arm_lower", "right_arm_lower"};
    private static final Skeleton RIG = Skeleton.ALEX;
    private final int[] parent = new int[8], child = new int[8];
    private final IBone[] bones;
    private final float[] saved = new float[8], target = new float[8];
    private final float[][] palette = new float[RIG.boneCount()][12];
    private final Quaternionf[] hands = {new Quaternionf(), new Quaternionf()};
    private final Vector3f[] offsets = {new Vector3f(), new Vector3f()};
    private final ExternalPose external = new ExternalPose();
    private double sampled = Double.NaN;
    private int written;

    static Stride bind(AnimatedGeoModel model) {
        var map = model.bones();
        if (map.get(StringPool.computeIfAbsent("Head")) == null) return null;
        IBone[] bones = new IBone[JOINTS.length];
        for (int i = 0; i < bones.length; i++) {
            IBone bone = map.get(StringPool.computeIfAbsent(JOINTS[i]));
            if (bone == null) {
                if (i < 4) return null;
                continue;
            }
            for (int j = 0; j < i; j++) if (bones[j] == bone) return null;
            bones[i] = bone;
        }
        // Écarter les quadrupèdes et les géométries sans épaules distinctes.
        if (!(Math.min(bones[2].getPivotY(), bones[3].getPivotY())
                > Math.max(bones[0].getPivotY(), bones[1].getPivotY()))) return null;
        for (int i = 4; i < 8; i += 2)
            if (bones[i] == null || bones[i + 1] == null) bones[i] = bones[i + 1] = null;
        return new Stride(bones);
    }

    private Stride(IBone[] bones) {
        this.bones = bones;
        for (int i = 0; i < 8; i++) {
            child[i] = RIG.boneIndex(SPA[i]);
            parent[i] = i >= 4 ? child[i - 4] : RIG.boneIndex(i < 2 ? "torso" : "torso_upper");
        }
    }

    private static double dot(float[] a, int i, float[] b, int j) {
        return a[i] * b[j] + a[i+4] * b[j+4] + a[i+8] * b[j+8];
    }

    // Matrices 3 × 4 par lignes. Rlocale = Rparentᵀ × Renfant. Pour l'axe X en
    // ordre ZYX, seuls R21 et R22 interviennent. La norme commune du parent
    // s'annule dans atan2. Les repères BPM et SPA inversent la flexion X.
    static float bend(float[] parent, float[] child) {
        double y = dot(parent, 2, child, 1) / Math.sqrt(dot(child, 1, child, 1));
        double z = dot(parent, 2, child, 2) / Math.sqrt(dot(child, 2, child, 2));
        if (!(y*y + z*z > 1e-8) || !Double.isFinite(y*y + z*z)) return Float.NaN;
        return (float) -Math.atan2(y, z);
    }

    static float flexion(float[] parent, float[] child, float[] rigidKnee) {
        float angle = bend(parent, child);
        // Une jambe en un seul segment suit la direction hanche-cheville,
        // approximée par la bissectrice entre la cuisse et le tibia de SPA.
        if (rigidKnee != null) angle += 0.5f * bend(child, rigidKnee);
        return angle;
    }

    void pose(AbstractClientPlayer player, PlayerCapability cap, float weight) {
        // Même horloge que RigPlayerModel.pose. Les ombres et le corps en FPS
        // peuvent redemander les matrices au même instant.
        double time = (player.tickCount + Game.partialTick()) / 20.0;
        if (!Double.isFinite(time) || time <= 0) return;
        if (time != sampled) {
            SpaDecisions.couchcraft$decide(player, time, cap.getRenderStateNetHeadYaw(),
                                          cap.getRenderStateHeadPitch());
            external.clear();
            PlayerAnimations.sample(player, time, null, external, palette, hands, offsets);
            sampled = time;
        }
        // Un bras qui porte un objet conserve la pose de prise de BPM.
        boolean mainRight = player.getMainArm() == HumanoidArm.RIGHT;
        boolean mainFree = player.getMainHandItem().isEmpty(), offFree = player.getOffhandItem().isEmpty();
        // Valider l'ensemble avant de toucher un os. La rotation de repos du
        // modèle est conservée et les angles interpolés par le chemin court.
        for (int i = 0; i < bones.length; i++) {
            IBone bone = bones[i];
            if (bone == null) continue;
            float angle = flexion(palette[parent[i]], palette[child[i]],
                    i < 2 && bones[i + 4] == null ? palette[child[i + 4]] : null);
            if (!Float.isFinite(angle)) return;
            float limit = i < 4 ? 2.1f : 2.45f;
            angle = Math.max(-limit, Math.min(limit, angle));
            saved[i] = bone.getRotationX();
            double delta = bone.getInitialRotation().x + angle - saved[i];
            target[i] = saved[i] + weight * (float) Math.atan2(Math.sin(delta), Math.cos(delta));
            if (!Float.isFinite(target[i])) return;
        }
        for (int i = 0; i < bones.length; i++) {
            if (bones[i] == null) continue;
            if ((i == 2 || i == 6) && !(mainRight ? offFree : mainFree)) continue;
            if ((i == 3 || i == 7) && !(mainRight ? mainFree : offFree)) continue;
            written = i + 1;
            bones[i].setRotationX(target[i]);
        }
    }

    void restore() {
        while (written > 0) {
            int i = --written;
            if (bones[i] != null) bones[i].setRotationX(saved[i]);
        }
    }
}
