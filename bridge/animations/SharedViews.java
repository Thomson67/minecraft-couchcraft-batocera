package fr.couchcraft.animations.mixin;

import com.huaxiaosheng.spapacks.client.PlayerAnimations;
import dev.couchcraft.context.Couch;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Smooth Player Animations 2.1.0 garde un seul historique pour toutes les vues. */
@Mixin(value = PlayerAnimations.class, remap = false)
abstract class SharedViews {
    // L'arrivée d'un invité sans niveau ne doit pas vider l'historique de J1.
    @Inject(method = "lambda$install$0(Lnet/minecraft/client/Minecraft;)V",
            at = @At("HEAD"), cancellable = true, remap = false)
    private static void couchcraft$joining(Minecraft mc, CallbackInfo callback) {
        if (mc.level == null && Couch.isSplit()) {
            for (var view : Couch.contexts()) {
                if (view.player() != null) {
                    callback.cancel();
                    return;
                }
            }
        }
    }

    // Le prédicat de removeIf s'exécute à chaque tick de chaque ClientLevel.
    // Conserver aussi les représentations des autres joueurs dans chaque vue.
    @Inject(method = "lambda$install$1(Lnet/minecraft/client/Minecraft;Lnet/minecraft/client/player/AbstractClientPlayer;)Z",
            at = @At("HEAD"), cancellable = true, remap = false)
    private static void couchcraft$keepView(Minecraft mc, AbstractClientPlayer player,
                                           CallbackInfoReturnable<Boolean> callback) {
        if (!Couch.isSplit() || player.isRemoved() || player.level() == mc.level) return;
        for (var view : Couch.contexts()) {
            var local = view.player();
            if (local != null && local.level() == player.level()) {
                callback.setReturnValue(false);
                return;
            }
        }
    }
}
