package fr.couchcraft.online;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import net.minecraft.client.Minecraft;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Observe le premier monde uniquement. Le mod LAN existant reste maître de la publication. */
@Mixin(Minecraft.class)
public abstract class OnlineWorld {
    @Unique private IntegratedServer batoOnline$world;
    @Unique private boolean batoOnline$done;
    @Unique private int batoOnline$ticks;

    @Inject(method = "tick", at = @At("TAIL"))
    private void batoOnline$tick(CallbackInfo ci) {
        if (batoOnline$done) return;
        Minecraft mc = (Minecraft)(Object)this;
        IntegratedServer server = mc.getSingleplayerServer();
        if (batoOnline$world == null && (server == null || mc.player == null)) return;
        String folder = System.getenv("COUCHCRAFT_ONLINE_DIR");
        if (folder == null) {
            batoOnline$done = true;
            return;
        }
        Path base = Path.of(folder);
        try {
            if (batoOnline$world == null) batoOnline$world = server;
            if (server != batoOnline$world || mc.player == null && mc.getConnection() == null) {
                batoOnline$done = true;
                Files.createFile(base.resolve("closed"));
                return;
            }
            if (batoOnline$ticks == 0) {
                if (!server.isPublished() || server.getPort() < 1024) return;
                Path tmp = base.resolve("port.tmp");
                Files.writeString(tmp, Integer.toString(server.getPort()));
                Files.move(tmp, base.resolve("port"), StandardCopyOption.ATOMIC_MOVE);
            }
            if (!server.isPublished()) {
                batoOnline$done = true;
                Files.createFile(base.resolve("closed"));
                return;
            }
            if (batoOnline$ticks++ % 10 == 0 && mc.player != null) {
                Path notice = base.resolve("notice");
                if (Files.isRegularFile(notice)) {
                    String text = Files.readString(notice);
                    Files.deleteIfExists(notice);
                    mc.player.sendSystemMessage(Component.literal(text));
                }
            }
        } catch (IOException error) {
            batoOnline$done = true;
            try { Files.createFile(base.resolve("closed")); } catch (IOException ignored) {}
            if (mc.player != null) mc.player.sendSystemMessage(Component.literal("VoxLink · I/O error"));
        }
    }
}
