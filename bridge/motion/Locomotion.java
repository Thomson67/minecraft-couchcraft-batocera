package fr.couchcraft.motion.mixin;

import com.elfmcys.yesstevemodel.geckolib3.core.AnimatableEntity;
import com.elfmcys.yesstevemodel.geckolib3.core.event.predicate.AnimationEvent;
import fr.couchcraft.motion.Motion;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = AnimatableEntity.class, remap = false)
abstract class Locomotion {
    @Inject(method = "processAnimation(F)Lcom/elfmcys/yesstevemodel/geckolib3/core/event/predicate/AnimationEvent;",
            at = @At("RETURN"), cancellable = false, remap = false)
    private void couchcraft$walk(float partialTick, CallbackInfoReturnable<?> result) {
        if (result.getReturnValue() instanceof AnimationEvent<?> event) Motion.apply(this, event);
    }
}
