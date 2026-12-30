package fr.couchcraft.motion.mixin;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import fr.couchcraft.motion.Motion;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = PlayerCapability.class, remap = false)
abstract class View {
    @Unique private Motion couchcraft$stride;

    @Inject(method = "beginRenderState(Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;)V",
            at = @At("TAIL"), cancellable = false, remap = false)
    private void couchcraft$enter(AvatarRenderState state, CallbackInfo info) {
        if (couchcraft$stride == null) couchcraft$stride = new Motion((PlayerCapability) (Object) this);
        couchcraft$stride.begin();
    }

    @Inject(method = "endRenderState()V", at = @At("HEAD"), cancellable = false, remap = false)
    private void couchcraft$leave(CallbackInfo info) {
        if (couchcraft$stride != null) couchcraft$stride.end();
    }
}
