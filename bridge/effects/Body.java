package fr.couchcraft.effects.mixin;

import fr.couchcraft.effects.Effects;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

// Le handler d'activation de First-person Model ne suffit pas. Le rendu des
// objets et des bras consulte directement ce getter, indépendamment du corps.
@Pseudo
@Mixin(targets = "dev.tr7zw.firstperson.versionless.FirstPersonBase", remap = false)
abstract class Body {
    @Inject(method = "isEnabled()Z", at = @At("HEAD"), cancellable = true, remap = false)
    private void couchcraft$body(CallbackInfoReturnable<Boolean> result) {
        if (Effects.suppressBody()) result.setReturnValue(false);
    }
}
