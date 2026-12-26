package fr.couchcraft.voice.mixin;

import de.maxhenkel.voicechat.Voicechat;
import de.maxhenkel.voicechat.voice.client.ClientManager;
import de.maxhenkel.voicechat.voice.client.MicrophoneProcessor;
import fr.couchcraft.voice.VoiceControls;
import java.nio.file.Path;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(value = Voicechat.class, remap = false)
abstract class VoiceConfig {
    @Inject(method = "getVoicechatConfigFolder()Ljava/nio/file/Path;", at = @At("HEAD"), cancellable = true)
    private static void batoVoice$config(CallbackInfoReturnable<Path> result) {
        if (VoiceControls.CONFIG != null) result.setReturnValue(VoiceControls.CONFIG);
    }
}

@Mixin(value = ClientManager.class, remap = false)
abstract class VoicePort {
    // Seul le paramètre de notification vocale change. Minecraft conserve son port LAN.
    @ModifyVariable(method = "onPublishServer(I)V", at = @At("HEAD"), argsOnly = true, index = 1)
    private int batoVoice$choosePort(int lan) {
        return VoiceControls.publishedPort(lan);
    }

    @Inject(method = "onPublishServer(I)V", at = @At("RETURN"))
    private void batoVoice$checkPort(int port, CallbackInfo callback) {
        VoiceControls.checkPort();
    }
}

@Mixin(value = Minecraft.class, remap = false)
abstract class VoicePad {
    @Inject(method = "tick()V", at = @At("TAIL"))
    private void batoVoice$readPad(CallbackInfo callback) {
        VoiceControls.tick();
    }
}

@Mixin(value = MicrophoneProcessor.class, remap = false)
abstract class VoiceMic {
    @Shadow public abstract boolean isMuted();

    @Inject(method = {"isPttButtonDown()Z", "isAnyTalkButtonDown()Z"}, at = @At("HEAD"), cancellable = true)
    private void batoVoice$hold(CallbackInfoReturnable<Boolean> result) {
        if (VoiceControls.held()) result.setReturnValue(!isMuted());
    }

    // Sur la 2.6.28, le mode PTT d'origine ignore le réglage de sourdine.
    @Inject(method = "shouldTransmitAudio()Z", at = @At("HEAD"), cancellable = true)
    private void batoVoice$mute(CallbackInfoReturnable<Boolean> result) {
        if (isMuted()) result.setReturnValue(false);
    }
}
