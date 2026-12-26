package fr.couchcraft.lan;

import net.minecraft.client.Minecraft;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer.MultiplayerScope;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Publication LAN à port fixe, une seule tentative par monde chargé. */
@Mixin(Minecraft.class)
public abstract class FixedLan {
    @Unique private IntegratedServer couchcraftLan$handled;

    @Inject(method = "tick", at = @At("TAIL"))
    private void couchcraftLan$open(CallbackInfo ci) {
        Minecraft client = (Minecraft)(Object)this;
        IntegratedServer world = client.getSingleplayerServer();
        if (world == null) {
            couchcraftLan$handled = null;
            return;
        }
        if (world == couchcraftLan$handled || client.player == null || client.level == null
                || client.getConnection() == null) return;
        couchcraftLan$handled = world;
        if (world.isPublished()) return;

        String value = System.getenv("COUCHCRAFT_LAN_PORT");
        int port = value != null && value.matches("[1-9][0-9]{3,4}") ? Integer.parseInt(value) : 0;
        boolean opened = false;
        if (port >= 1024 && port <= 65535) {
            try {
                opened = world.publishServer(MultiplayerScope.LAN, port);
            } catch (Exception problem) {
                System.err.println("Couchcraft LAN " + port + " · " + problem);
            }
        }
        client.player.sendSystemMessage(opened
                ? Component.translatable("commands.publish.started.lan", port)
                : Component.translatable("commands.publish.failed"));
    }
}
