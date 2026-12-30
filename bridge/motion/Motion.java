package fr.couchcraft.motion;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.client.renderer.ModelPreviewRenderer;
import com.elfmcys.yesstevemodel.geckolib3.core.event.predicate.AnimationEvent;
import com.elfmcys.yesstevemodel.geckolib3.geo.animated.AnimatedGeoModel;
import com.huaxiaosheng.spapacks.client.PlayerAnimations;
import com.huaxiaosheng.spapacks.platform.Game;
import fr.couchcraft.models.Models;
import net.minecraft.client.player.AbstractClientPlayer;

/** État attaché à une représentation BPM dans une vue, jamais à un UUID partagé. */
public final class Motion {
    private static final ThreadLocal<Motion> CURRENT = new ThreadLocal<>();
    private final PlayerCapability owner;
    private Motion previous;
    private boolean open, strideDisabled, drawn, striking;
    private int nested;
    private AnimatedGeoModel model;
    private Stride stride;
    private Arms arms;

    public Motion(PlayerCapability owner) {
        this.owner = owner;
    }

    public void begin() {
        if (open) {
            nested++;
            return;
        }
        previous = CURRENT.get();
        CURRENT.set(this);
        open = true;
        drawn = striking = false;
    }

    // BPM appelle endRenderState dans son finally, après copie des matrices.
    public void end() {
        if (!open) return;
        if (nested > 0) {
            nested--;
            return;
        }
        try {
            if (arms != null) arms.restore();
            if (stride != null) stride.restore();
        } finally {
            if (previous == null) CURRENT.remove();
            else CURRENT.set(previous);
            previous = null;
            open = false;
        }
    }

    public static void apply(Object animated, AnimationEvent<?> event) {
        Motion pass = CURRENT.get();
        if (pass == null || pass.owner != animated || pass.drawn || pass.nested != 0) return;
        try {
            if (ModelPreviewRenderer.isPreview() || ModelPreviewRenderer.isExtraPlayer()) return;
            pass.drawn = true;
            pass.animate(event);
        } catch (RuntimeException | LinkageError failure) {
            if (pass.arms != null) pass.arms.restore();
            if (pass.striking) pass.arms = null;
            else pass.strideDisabled = true;
            if (pass.stride != null) pass.stride.restore();
            System.err.println("[Couchcraft Motion] Repli sur les animations BPM de cette vue ("
                    + failure.getClass().getSimpleName() + ")");
        }
    }

    private void animate(AnimationEvent<?> event) {
        if (!owner.hasRenderState() || !Models.retained(owner) || !owner.isModelActive()
                || owner.isForceDisabled() || owner.isModelSwitching()
                || !(owner.getEntity() instanceof AbstractClientPlayer player)) return;
        if (model != owner.getCurrentModel()) {
            model = owner.getCurrentModel();
            arms = model == null ? null : Arms.bind(model);
            stride = null;
            strideDisabled = false;
            if (model != null) stride = Stride.bind(model);
        }
        // La frappe est indépendante de la marche et du niveau actif de SPA.
        // Appliquer la pose avant que BPM ne calcule la position des objets.
        if (Game.swinging(player)) {
            striking = true;
            if (arms != null) arms.apply(player, event.getPartialTick());
            return;
        }
        if (stride == null || strideDisabled || !event.isMoving() || !player.onGround() || player.isPassenger()
                || player.isCrouching() || player.isVisuallySwimming() || player.isInWater()
                || player.isFallFlying() || player.onClimbable() || player.isUsingItem()
                || player.hurtTime > 0 || !PlayerAnimations.supported(player)) return;
        float speed = Math.abs(event.getLimbSwingAmount());
        if (!Float.isFinite(speed) || speed <= 0.02f) return;
        // Transition douce aux petits pas, puis remplacement franc de la flexion
        // pour éviter que deux cycles de phases opposées ne s'annulent.
        float t = Math.min(1f, (speed - 0.02f) / 0.43f);
        stride.pose(player, owner, t * t * (3f - 2f * t));
    }
}
