package fr.couchcraft.distance;

import dev.couchcraft.context.Couch;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;

/** Une distance commune aux vues locales, indépendante du nombre de joueurs réseau. */
public final class RenderDistance implements ClientModInitializer {
    private int solo, split, previous;
    private boolean disabled;

    @Override public void onInitializeClient() {
        String preset = System.getenv("COUCHCRAFT_RENDER_PRESET");
        if ("realistic".equals(preset)) {
            solo = 16;
            split = 12;
        } else if ("ultra_realistic".equals(preset)) {
            solo = 32;
            split = 16;
        } else {
            return;
        }
        try {
            ClientTickEvents.END_CLIENT_TICK.register(this::tick);
        } catch (LinkageError | RuntimeException error) {
            disable(error);
        }
    }

    private void tick(Minecraft client) {
        if (disabled) return;
        try {
            // Omega exécute un tick par vue, avec les mêmes Options. Seul J1 les change.
            if (client.level == null || client.player == null || !Couch.ready() || Couch.isGuestActive()) return;
            int target = Couch.isSplit() ? split : solo;
            if (target == previous) return;
            previous = target;
            var distance = client.options.renderDistance();
            if (distance.get() != target) {
                distance.set(target);
                // Prévenir le serveur sans enregistrer la distance temporaire dans options.txt.
                client.options.broadcastOptions();
            }
        } catch (LinkageError | RuntimeException error) {
            disable(error);
        }
    }

    private void disable(Throwable error) {
        disabled = true;
        System.err.println("Couchcraft Distance · Auto adjustment disabled (" + error.getClass().getSimpleName() + ")");
    }
}
