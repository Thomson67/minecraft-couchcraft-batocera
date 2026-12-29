package fr.couchcraft.effects.mixin;

import fr.couchcraft.effects.Effects;
import net.minecraft.world.entity.Avatar;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import dev.tr7zw.skinlayers.accessor.PlayerSettings;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Pseudo
@Mixin(targets = "dev.tr7zw.skinlayers.SkinUtil", remap = false)
abstract class Layers {
    // Les deux appels (corps et manche en vue subjective) ont déjà détaché les
    // maillages précédents. false laisse alors le vêtement PNG classique.
    @Inject(method = "setup3dLayers(Lnet/minecraft/world/entity/Avatar;Ldev/tr7zw/skinlayers/accessor/PlayerSettings;Z)Z",
            at = @At("HEAD"), cancellable = true, remap = false)
    private static void couchcraft$layers(Avatar avatar, PlayerSettings settings, boolean slim,
                                         CallbackInfoReturnable<Boolean> result) {
        if (Effects.suppressLayers(avatar)) result.setReturnValue(false);
    }
}
