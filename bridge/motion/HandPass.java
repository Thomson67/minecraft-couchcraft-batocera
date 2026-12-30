package fr.couchcraft.motion;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.client.renderer.ModelPreviewRenderer;
import com.elfmcys.yesstevemodel.geckolib3.geo.animated.AnimatedGeoModel;
import fr.couchcraft.models.Models;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.HumanoidArm;

/** Modèle distinct des mains seules. Minecraft anime déjà la matrice de la caméra. */
public final class HandPass {
    private static boolean reported, warned;

    public static void apply(float[] copy, AnimatedGeoModel model, LocalPlayer player,
                             PlayerCapability cap, HumanoidArm side, float tick) {
        try {
            if (model == null || cap.getEntity() != player || !Models.retained(cap) || !cap.isModelActive()
                    || cap.isForceDisabled() || cap.isModelSwitching() || ModelPreviewRenderer.isPreview()
                    || ModelPreviewRenderer.isExtraPlayer() || Swing.side(player) != side) return;
            float lift = Swing.lift(player, tick);
            if (!(lift > 0)) return;
            var bones = model.getGeoModel().topLevelBones();
            if (copy.length != bones.size() * 12) return;
            boolean right = side == HumanoidArm.RIGHT;
            String upper = right ? "RightArm" : "LeftArm";
            String lower = right ? "RightForeArm" : "LeftForeArm";
            int shoulder = -1, elbow = -1;
            for (int i = 0; i < bones.size(); i++) {
                var name = bones.get(i).getName();
                if (upper.equals(name)) shoulder = i * 12;
                if (lower.equals(name)) elbow = i * 12;
            }
            if (shoulder < 0) return;
            // Une flexion réduite garde le poignet dans la vue et laisse au jeu
            // le placement de l'objet. Ne modifier ni l'autre côté ni les locators.
            copy[shoulder] += (elbow >= 0 ? .12f : .22f) * lift;
            if (elbow >= 0) copy[elbow] += .22f * lift;
            if (!reported) {
                reported = true;
                System.out.println("[Couchcraft Motion] separate hand swing");
            }
        } catch (RuntimeException | LinkageError failure) {
            if (!warned) System.err.println("[Couchcraft Motion] native hand fallback");
            warned = true;
        }
    }
}
