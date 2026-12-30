package fr.couchcraft.models.mixin;

import com.elfmcys.yesstevemodel.client.renderer.layer.CustomPlayerArmorLayer;
import com.elfmcys.yesstevemodel.client.renderer.layer.CustomPlayerParrotLayer;
import fr.couchcraft.models.BodyPass;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Ces deux couches de BPM dessinent les accessoires de tête et d'épaule.
@Mixin(value = {CustomPlayerArmorLayer.class, CustomPlayerParrotLayer.class}, remap = false)
abstract class Accessories {
    @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/SubmitNodeCollector;" +
            "ILcom/elfmcys/yesstevemodel/client/entity/CustomPlayerEntity;FFFFFF)V",
            at = @At("HEAD"), cancellable = true, remap = false)
    private void couchcraft$accessories(CallbackInfo result) {
        if (BodyPass.active()) result.cancel();
    }
}
