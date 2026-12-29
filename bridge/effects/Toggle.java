package fr.couchcraft.effects.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import fr.couchcraft.effects.Effects;

// F6 inverse l'état global conservé par setEnabled(), même si la manette
// active appartient à une place dont le corps est masqué.
@Pseudo
@Mixin(targets = "dev.tr7zw.firstperson.FirstPersonModelCore", remap = false)
abstract class Toggle {
    @Shadow public static boolean enabled;

    @ModifyExpressionValue(method = "onTick()V", remap = false, at = @At(value = "INVOKE",
            target = "Ldev/tr7zw/firstperson/FirstPersonModelCore;isEnabled()Z"))
    private boolean couchcraft$toggle(boolean current) {
        return Effects.suppressBody() ? enabled : current;
    }
}
