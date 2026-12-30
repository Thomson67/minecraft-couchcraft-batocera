package fr.couchcraft.models.mixin;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import fr.couchcraft.models.BodyPass;
import fr.couchcraft.models.Models;
import java.util.Optional;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = PlayerCapability.class, remap = false)
abstract class PerView {
    @Inject(method = "get(Lnet/minecraft/world/entity/player/Player;)Ljava/util/Optional;",
            at = @At("HEAD"), cancellable = true, remap = false)
    private static void couchcraft$local(Player player, CallbackInfoReturnable<Optional<PlayerCapability>> result) {
        var local = Models.lookup(player);
        if (local != null) result.setReturnValue(local);
    }

    @Inject(method = "beginRenderState(Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;)V",
            at = @At("TAIL"), cancellable = false, remap = false)
    private void couchcraft$begin(AvatarRenderState state, CallbackInfo info) {
        BodyPass.begin((PlayerCapability) (Object) this, state);
    }

    @Inject(method = "endRenderState()V", at = @At("HEAD"), cancellable = false, remap = false)
    private void couchcraft$end(CallbackInfo info) {
        BodyPass.end((PlayerCapability) (Object) this);
    }
}
