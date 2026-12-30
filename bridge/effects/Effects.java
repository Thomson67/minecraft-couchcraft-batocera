package fr.couchcraft.effects;

import dev.couchcraft.context.Couch;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.Avatar;

/** J1 à J4 de gauche à droite. Une valeur inconnue laisse le mod décider. */
public final class Effects {
    private static final String BODY = mask(System.getenv("COUCHCRAFT_BODY_MASK"));
    private static final String LAYERS = mask(System.getenv("COUCHCRAFT_LAYERS_MASK"));

    private Effects() {}

    static String mask(String value) {
        return value != null && value.matches("[01]{4}") ? value : "1111";
    }

    // Aucun objet ni numéro de joueur mémorisé entre deux vues ou reconnexions.
    public static boolean suppressBody() {
        if (BODY.equals("1111")) return false;
        Minecraft mc = Minecraft.getInstance();
        if (mc == null || !(mc.getCameraEntity() instanceof LocalPlayer camera) || camera.isRemoved())
            return false;
        for (var context : Couch.contexts()) {
            int slot = context.slot;
            if (slot >= 0 && slot < 4 && !context.isRemoved() && context.player() == camera)
                return BODY.charAt(slot) == '0';
        }
        return false;
    }

    // Chaque ClientLevel représente aussi les joueurs des trois autres places.
    // Les objets et les identifiants numériques ne suffisent pas entre mondes.
    public static boolean suppressLayers(Avatar avatar) {
        if (LAYERS.equals("1111") || !(avatar instanceof AbstractClientPlayer player) || player.isRemoved())
            return false;
        boolean inLocalWorld = false;
        int found = -1;
        for (var context : Couch.contexts()) {
            int slot = context.slot;
            if (slot < 0 || slot >= 4 || context.isRemoved()) continue;
            var local = context.player();
            if (local == null || local.isRemoved()) continue;
            if (player.level() == local.level()) inLocalWorld = true;
            if (local.getUUID().equals(player.getUUID())) {
                if (found >= 0 && found != slot) return false;
                found = slot;
            }
        }
        return inLocalWorld && found >= 0 && LAYERS.charAt(found) == '0';
    }
}
