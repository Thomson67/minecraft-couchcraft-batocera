package fr.couchcraft.online.mixin;

import icu.wuhui.voxlink.network.P2PBridge;
import java.net.ServerSocket;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.LockSupport;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** VoxLink 1.2.4 démarre la tâche d'écoute avant de publier le port et l'état actif. */
@Mixin(value = P2PBridge.class, remap = false)
abstract class HostBridgeStart {
    @Inject(method = "acceptHostConnections(Ljava/net/ServerSocket;I)V", at = @At("HEAD"), cancellable = true)
    private static void couchcraft$awaitHost(ServerSocket socket, int gamePort, CallbackInfo callback) {
        // Seule la tâche d'écoute de VoxLink attend. Ne jamais amorcer une seconde boucle
        // d'acceptation, réactiver un pont fermé ou prendre le verrou de startHostBridge.
        long start = System.nanoTime();
        while (!socket.isClosed() && !Thread.currentThread().isInterrupted()) {
            if (P2PBridge.isRunning() && P2PBridge.getHostPort() == socket.getLocalPort()) {
                System.out.println("Couchcraft Online · Host TCP listener ready");
                return;
            }
            if (System.nanoTime() - start >= TimeUnit.SECONDS.toNanos(2)) {
                System.err.println("Couchcraft Online · Host TCP startup timed out");
                break;
            }
            LockSupport.parkNanos(TimeUnit.MILLISECONDS.toNanos(1));
        }
        callback.cancel();
    }
}
