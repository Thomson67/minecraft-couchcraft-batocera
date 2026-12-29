package fr.couchcraft.reconnect;

import dev.couchcraft.context.Couch;
import dev.couchcraft.context.PlayerContext;
import dev.couchcraft.input.Gamepad;
import java.lang.ref.WeakReference;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;

/** Une réservation existe seulement si une manette attribuée a réellement disparu de SDL. */
public final class Reconnect {
    private static final Map<PlayerContext, Gamepad> missing = new IdentityHashMap<>();
    private static WeakReference<Object> world = new WeakReference<>(null);

    public static void restore(List<Gamepad> before, List<Gamepad> after) {
        var level = Minecraft.getInstance().level;
        if (level != world.get() || level == null) {
            missing.clear();
            world = new WeakReference<>(level);
        }
        if (level == null) return;

        List<PlayerContext> players = Couch.contexts();
        missing.keySet().removeIf(p -> p.isRemoved() || !players.contains(p)
                || (p.pad != null && p.pad.isConnected()));
        for (PlayerContext p : players) {
            if (!p.isRemoved() && p.pad != null && !p.pad.isConnected() && before.contains(p.pad)) {
                missing.put(p, p.pad);
            }
        }
        if (missing.isEmpty()) return;
        // Aucune affectation par ordre de retour. Un contrôleur déjà libre le reste.
        var entries = missing.entrySet().iterator();
        while (entries.hasNext()) {
            var e = entries.next();
            Gamepad old = e.getValue();
            if (countMatches(old, missing.values()) != 1) continue;
            Gamepad replacement = null;
            for (Gamepad pad : after) {
                if (before.contains(pad) || !pad.isConnected() || pad.owner() != null || !matches(old, pad)) continue;
                if (replacement != null) {
                    replacement = null;
                    break;
                }
                replacement = pad;
            }
            if (replacement != null) {
                Couch.attachPad(e.getKey(), replacement);
                entries.remove();
            }
        }
    }

    private static int countMatches(Gamepad pad, Iterable<Gamepad> group) {
        int count = 0;
        for (Gamepad other : group) if (matches(pad, other)) count++;
        return count;
    }

    private static boolean matches(Gamepad a, Gamepad b) {
        String key = a.deviceKey(), other = b.deviceKey();
        if (key == null || other == null || key.isBlank()) return false;
        if (key.startsWith("serial:")) return key.length() > 7 && key.equals(other);
        // Sans numéro, SDL peut renuméroter le chemin USB de l'adaptateur.
        // Si deux manettes du même modèle disparaissent ensemble, leurs chemins
        // peuvent même être intervertis. Ne pas s'en servir pour les distinguer.
        if (a.name() == null || a.name().isBlank() || !a.name().equals(b.name())
                || !key.matches("usb:[0-9a-f]{4}:[0-9a-f]{4}:.+")) return false;
        if (key.equals(other)) return true;
        return !key.startsWith("usb:0000:") && !key.startsWith("0000:", 9)
                && other.length() > 14 && key.regionMatches(0, other, 0, 14);
    }
}
