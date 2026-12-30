package fr.couchcraft.motion;

import com.huaxiaosheng.spapacks.animation.Clip;
import com.huaxiaosheng.spapacks.animation.Pose;
import com.huaxiaosheng.spapacks.platform.Game;
import com.huaxiaosheng.spapacks.rig.LiveRig;
import com.huaxiaosheng.spapacks.rig.Skeleton;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;

/** Enveloppe du coup. Seules les données de la courbe sont partagées entre les vues. */
final class Swing {
    private static final float[] LIFT = load();

    private static float[] load() {
        try {
            var stream = Clip.class.getResourceAsStream("/assets/spa_packs/spa/bent/interact.json");
            if (stream == null) throw new IOException();
            Clip clip;
            try (var reader = new InputStreamReader(stream, StandardCharsets.UTF_8)) {
                clip = Clip.parse("interact", reader);
            }
            if (clip.end() < 2 || clip.end() > 240) throw new IOException();
            var rig = Skeleton.ALEX;
            int shoulder = rig.boneIndex("right_arm"), torso = rig.boneIndex("torso_upper");
            var chain = new LiveRig(Skeleton.CHAIN);
            var bind = new LiveRig(rig);
            float[][] controls = Pose.create(), pose = Pose.create(), palette = new float[rig.boneCount()][12];
            float[] lift = new float[clip.end() * 4 + 1];
            float peak = 0;
            for (int i = 0; i < lift.length; i++) {
                clip.sample(i / 4.0, controls);
                chain.rebasePose(controls, bind, pose);
                bind.solve(pose, palette);
                lift[i] = Stride.bend(palette[torso], palette[shoulder]);
                peak = Math.max(peak, lift[i]);
            }
            if (!Float.isFinite(peak) || peak < .1f) throw new IOException();
            for (int i = 0; i < lift.length; i++) lift[i] = Math.clamp(lift[i] / peak, 0f, 1f);
            return lift;
        } catch (IOException | RuntimeException | LinkageError failure) {
            System.err.println("[Couchcraft Motion] interact unavailable, using local swing");
            return null;
        }
    }

    static boolean hasClip() { return LIFT != null; }

    static HumanoidArm side(AbstractClientPlayer player) {
        if (!Game.swinging(player)) return null;
        InteractionHand hand = Game.swingHand(player);
        if (hand == null) hand = InteractionHand.MAIN_HAND;
        if (player.isUsingItem() && player.getUsedItemHand() == hand) return null;
        boolean right = (player.getMainArm() == HumanoidArm.RIGHT) != (hand == InteractionHand.OFF_HAND);
        return right ? HumanoidArm.RIGHT : HumanoidArm.LEFT;
    }

    static float lift(AbstractClientPlayer player, float partialTick) {
        // La durée appartient au jeu (minage continu, efficacité, effets de vitesse).
        float progress = player.getSwingAnimation(partialTick);
        if (!Float.isFinite(progress) || progress < 0) return 0;
        progress -= (float) Math.floor(progress);
        if (LIFT == null) return (float) Math.sin(Math.PI * Math.sqrt(progress));
        float frame = progress * (LIFT.length - 1);
        int start = Math.min((int) frame, LIFT.length - 2);
        return LIFT[start] + (frame - start) * (LIFT[start + 1] - LIFT[start]);
    }

    static float blend(float from, float to, float weight) {
        double delta = to - from;
        return from + weight * (float) Math.atan2(Math.sin(delta), Math.cos(delta));
    }
}
