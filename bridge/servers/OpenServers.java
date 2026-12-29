package fr.couchcraft.servers.mixin;

import java.lang.reflect.Method;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Gui;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Raccourci du premier écran titre vers le bouton Internet du jeu ou d'Omega. */
@Mixin(value = Minecraft.class, remap = false)
public abstract class OpenServers {
    @Unique private boolean couchcraftServers$done;
    @Unique private boolean couchcraftServers$ready;

    @Inject(method = "tick()V", at = @At("TAIL"), remap = false, require = 0)
    private void couchcraftServers$open(CallbackInfo ci) {
        if (couchcraftServers$done) return;
        try {
            Minecraft mc = (Minecraft)(Object)this;
            if (mc.level != null || mc.gui == null || !(mc.gui.screen() instanceof TitleScreen title)) {
                // Ne pas rouvrir le menu si le joueur a navigué entre deux ticks.
                couchcraftServers$done = couchcraftServers$ready || mc.level != null;
                return;
            }
            if (Gui.class.getMethod("overlay").invoke(mc.gui) != null) return;
            if (!couchcraftServers$ready) {
                couchcraftServers$ready = true;
                return;
            }
            couchcraftServers$done = true;
            if (!mc.allowsMultiplayer()) return;

            // Une clé de traduction, jamais la position du bouton ni son libellé traduit.
            Method contents = Component.class.getMethod("getContents");
            Button selected = null;
            for (Object child : title.children()) {
                if (!(child instanceof Button b)
                        || !(contents.invoke(b.getMessage()) instanceof TranslatableContents text)) continue;
                String key = text.getKey();
                if (!"couchcraft.network.internet".equals(key) && !"menu.multiplayer".equals(key)) continue;
                if (selected != null) return;
                selected = b;
            }
            if (selected == null || !selected.visible || !selected.active) return;

            // Comme NetworkTitleMixin, laisser le bouton afficher l'avertissement de Minecraft.
            selected.onPress(null);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError error) {
            couchcraftServers$done = true;
            System.err.println("Couchcraft Servers · Manual selection required · " + error.getClass().getSimpleName());
        }
    }
}
