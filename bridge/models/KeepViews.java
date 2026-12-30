package fr.couchcraft.models.mixin;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.geckolib3.core.AnimatableEntity;
import fr.couchcraft.models.BodyPass;
import fr.couchcraft.models.Models;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

// BPM retire de la liste d'animation les entités hors du niveau courant.
// À quatre, les trois autres niveaux sont pourtant toujours affichés.
@Mixin(value = AnimatableEntity.class, remap = false)
abstract class KeepViews {
    @Inject(method = "isDebugMode()Z", at = @At("RETURN"), cancellable = true, remap = false)
    private void couchcraft$keep(CallbackInfoReturnable<Boolean> result) {
        if (!result.getReturnValue() && (Object) this instanceof PlayerCapability cap && Models.retained(cap))
            result.setReturnValue(true);
    }

    @Inject(method = "processAnimation(F)Lcom/elfmcys/yesstevemodel/geckolib3/core/event/predicate/AnimationEvent;",
            at = @At("RETURN"), cancellable = false, remap = false)
    private void couchcraft$mask(float partialTick, CallbackInfoReturnable<?> result) {
        if (result.getReturnValue() != null) BodyPass.mask(this);
    }
}
