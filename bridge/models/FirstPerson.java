package fr.couchcraft.models.mixin;

import fr.couchcraft.models.BodyPass;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import rip.ysm.compat.firstperson.fabric.FirstPersonCompatImpl;

// L'implémentation Fabric de BPM 1.1.6 renvoie toujours false. Ne déclarer
// le rendu du corps que pendant sa soumission, jamais pour les mains seules.
@Mixin(value = FirstPersonCompatImpl.class, remap = false)
abstract class FirstPerson {
    @Inject(method = "isFirstPersonActive()Z", at = @At("HEAD"), cancellable = true, remap = false)
    private static void couchcraft$firstPerson(CallbackInfoReturnable<Boolean> result) {
        if (BodyPass.active()) result.setReturnValue(true);
    }
}
