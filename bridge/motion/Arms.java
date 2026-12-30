package fr.couchcraft.motion;

import com.elfmcys.yesstevemodel.geckolib3.core.molang.util.StringPool;
import com.elfmcys.yesstevemodel.geckolib3.core.processor.IBone;
import com.elfmcys.yesstevemodel.geckolib3.geo.animated.AnimatedGeoModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.HumanoidArm;

/** Bras du corps entier, y compris le corps visible en vue subjective. */
final class Arms {
    private final IBone left, right, leftElbow, rightElbow;
    private IBone shoulder, elbow;
    private float x, y, z, flex;
    private boolean reported;
    private final boolean compact;

    private Arms(IBone left, IBone right, IBone leftElbow, IBone rightElbow, boolean compact) {
        this.compact = compact;
        this.left = left;
        this.right = right;
        this.leftElbow = leftElbow;
        this.rightElbow = rightElbow;
    }

    static Arms bind(AnimatedGeoModel model) {
        var map = model.bones();
        var left = map.get(StringPool.computeIfAbsent("LeftArm"));
        var right = map.get(StringPool.computeIfAbsent("RightArm"));
        if (left == null || right == null || left == right) return null;
        var l = map.get(StringPool.computeIfAbsent("LeftLeg"));
        var r = map.get(StringPool.computeIfAbsent("RightLeg"));
        boolean compact = map.get(StringPool.computeIfAbsent("Head")) == null || l == null || r == null
                || Math.min(left.getPivotY(), right.getPivotY()) <= Math.max(l.getPivotY(), r.getPivotY());
        return new Arms(left, right, map.get(StringPool.computeIfAbsent("LeftForeArm")),
                        map.get(StringPool.computeIfAbsent("RightForeArm")), compact);
    }

    void apply(AbstractClientPlayer player, float partialTick) {
        var side = Swing.side(player);
        if (side == null) return;
        float lift = Swing.lift(player, partialTick);
        if (!(lift > 0)) return;
        boolean mainRight = side == HumanoidArm.RIGHT;
        IBone upper = mainRight ? right : left, lower = mainRight ? rightElbow : leftElbow;
        if (upper == lower) return;
        x = upper.getRotationX();
        y = upper.getRotationY();
        z = upper.getRotationZ();
        flex = lower == null ? 0 : lower.getRotationX();
        float pitch = player.getXRot(partialTick);
        if (!Float.isFinite(x+y+z+flex+pitch)) return;
        // Lever le coude au début du coup puis tendre l'outil vers la cible.
        // Mélanger la pose native évite d'additionner deux frappes complètes.
        float aim = Math.clamp(pitch, -65f, 80f) * .0105f;
        float sign = mainRight ? 1f : -1f;
        shoulder = upper;
        elbow = lower;
        if (compact) {
            // Les ailes, pattes et accessoires des modèles atypiques conservent
            // leur orientation. Ne leur imposer ni posture ni foulée humaine.
            shoulder.setRotationX(x + (.33f - aim * .18f) * lift);
            if (elbow != null) elbow.setRotationX(flex + .16f * lift);
        } else {
            shoulder.setRotationX(Swing.blend(x, 1.53f - aim + (lower == null ? .18f : 0f), lift));
            shoulder.setRotationY(Swing.blend(y, sign * .24f, lift));
            shoulder.setRotationZ(Swing.blend(z, sign * .12f, lift));
            if (elbow != null) elbow.setRotationX(Swing.blend(flex, .12f + .38f * lift, lift));
        }
        if (!reported) {
            reported = true;
            System.out.println("[Couchcraft Motion] body swing " + (Swing.hasClip() ? "SPA" : "local"));
        }
    }

    void restore() {
        if (shoulder == null) return;
        shoulder.setRotationX(x);
        shoulder.setRotationY(y);
        shoulder.setRotationZ(z);
        if (elbow != null) elbow.setRotationX(flex);
        shoulder = elbow = null;
    }
}
