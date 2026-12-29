package fr.couchcraft.reconnect.mixin;

import dev.couchcraft.input.Gamepad;
import dev.couchcraft.input.Gamepads;
import fr.couchcraft.reconnect.Reconnect;
import java.util.List;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Ordre commun à Couchcraft 0.2.0 et Omega lab.8, sur le fil de rendu. */
@Mixin(value = Gamepads.class, remap = false)
public abstract class PadRefresh {
    @Unique private static List<Gamepad> couchcraftReconnect$before;
    @Unique private static boolean couchcraftReconnect$disabled;

    @Inject(method = "refresh()V", at = @At("HEAD"), require = 0, remap = false)
    private static void couchcraftReconnect$snapshot(CallbackInfo ci) {
        if (couchcraftReconnect$disabled) return;
        try {
            couchcraftReconnect$before = Gamepads.connected();
        } catch (RuntimeException | LinkageError error) {
            couchcraftReconnect$disabled = true;
        }
    }

    // Après update() pour que attachPad() consomme aussi Start maintenu au réveil.
    // Avant handleControllerJoins() pour conserver le joueur même à quatre vues.
    @Inject(method = "poll()V", at = @At("TAIL"), require = 0, remap = false)
    private static void couchcraftReconnect$restore(CallbackInfo ci) {
        List<Gamepad> before = couchcraftReconnect$before;
        if (before == null) return;
        couchcraftReconnect$before = null;
        try {
            Reconnect.restore(before, Gamepads.connected());
        } catch (RuntimeException | LinkageError error) {
            couchcraftReconnect$disabled = true;
            System.err.println("Couchcraft Reconnect · Manual assignment required");
        }
    }
}
