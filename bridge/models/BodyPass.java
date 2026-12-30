package fr.couchcraft.models;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.client.renderer.ModelPreviewRenderer;
import com.elfmcys.yesstevemodel.geckolib3.core.molang.util.StringPool;
import com.elfmcys.yesstevemodel.geckolib3.core.processor.IBone;
import com.elfmcys.yesstevemodel.geckolib3.geo.animated.AnimatedGeoModel;
import dev.tr7zw.firstperson.access.LivingEntityRenderStateAccess;
import java.util.IdentityHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;

/** Une soumission du corps de la caméra, entre beginRenderState et son finally. */
public final class BodyPass {
    private static final String MASK = System.getenv("COUCHCRAFT_BODY_MASK");
    private static final boolean ENABLED = MASK != null && MASK.matches("[01]{4}") && MASK.contains("1");
    private static final ThreadLocal<BodyPass> CURRENT = new ThreadLocal<>();
    private final BodyPass previous;
    private final PlayerCapability owner;
    private final boolean camera, left, right;
    private final IdentityHashMap<IBone, float[]> saved = new IdentityHashMap<>(5);

    private BodyPass(BodyPass previous, PlayerCapability owner, boolean camera, boolean left, boolean right) {
        this.previous = previous;
        this.owner = owner;
        this.camera = camera;
        this.left = left;
        this.right = right;
    }

    public static void begin(PlayerCapability owner, AvatarRenderState state) {
        if (!ENABLED) return;
        var previous = CURRENT.get();
        var player = Minecraft.getInstance().player;
        // L'état a été extrait par First-person Model pour cette caméra. Une
        // simple vérification du mode de caméra masquerait aussi la tête en GUI.
        if (player != null && owner.getEntity() == player && Models.retained(owner)
                && owner.isModelActive() && !owner.isForceDisabled()
                && MASK.charAt(Models.slot(player)) == '1'
                && !ModelPreviewRenderer.isPreview() && !ModelPreviewRenderer.isExtraPlayer()
                && (Object) state instanceof LivingEntityRenderStateAccess view && view.isCameraEntity()) {
            CURRENT.set(new BodyPass(previous, owner, true, view.hideLeftArm(), view.hideRightArm()));
        } else if (previous != null) {
            // Un dessin imbriqué, par exemple un aperçu, a ses propres couches.
            CURRENT.set(new BodyPass(previous, owner, false, false, false));
        }
    }

    public static boolean active() {
        var pass = CURRENT.get();
        return pass != null && pass.camera;
    }

    public static boolean hideItem(LivingEntity player, HumanoidArm arm) {
        var pass = CURRENT.get();
        return pass != null && pass.camera && pass.owner.getEntity() == player
                && (arm == HumanoidArm.LEFT ? pass.left : pass.right);
    }

    // BPM Java produit les matrices depuis les échelles et les parents des
    // os. Le seul attribut « hidden » ne suffit pas pour ce moteur.
    private void hide(IBone bone) {
        if (bone == null) return;
        saved.computeIfAbsent(bone, b -> new float[]{b.getScaleX(), b.getScaleY(), b.getScaleZ()});
        bone.setScaleX(0);
        bone.setScaleY(0);
        bone.setScaleZ(0);
    }

    private void hide(AnimatedGeoModel model, String name) {
        hide(model.bones().get(StringPool.computeIfAbsent(name)));
    }

    public static void mask(Object animated) {
        var pass = CURRENT.get();
        if (pass == null || !pass.camera || pass.owner != animated) return;
        var model = pass.owner.getCurrentModel();
        if (model == null) return;
        pass.hide(model.allHeadBone());
        if (model.allHeadBone() == null) {
            pass.hide(model, "Head");
            pass.hide(model, "head");
        }
        pass.hide(model, "Hat");
        pass.hide(model, "Hood");
        if (pass.left) pass.hide(model, "LeftArm");
        if (pass.right) pass.hide(model, "RightArm");
    }

    public static void end(PlayerCapability owner) {
        var pass = CURRENT.get();
        if (pass == null || pass.owner != owner) return;
        try {
            pass.saved.forEach((bone, scale) -> {
                bone.setScaleX(scale[0]);
                bone.setScaleY(scale[1]);
                bone.setScaleZ(scale[2]);
            });
        } finally {
            if (pass.previous == null) CURRENT.remove();
            else CURRENT.set(pass.previous);
        }
    }
}
