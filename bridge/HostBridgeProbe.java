import icu.wuhui.voxlink.network.P2PBridge;
import java.lang.reflect.Method;
import java.net.ServerSocket;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Force les deux ordres de démarrage de VoxLink sans ouvrir de port réseau. */
public final class HostBridgeProbe {
    private static boolean ready(Method hook, ServerSocket socket) throws Exception {
        CallbackInfo info = new CallbackInfo();
        hook.invoke(null, socket, 25565, info);
        return !info.cancelled;
    }

    public static void main(String[] args) throws Exception {
        Method hook = Class.forName("fr.couchcraft.online.mixin.HostBridgeStart")
                .getDeclaredMethod("couchcraft$awaitHost", ServerSocket.class, int.class, CallbackInfo.class);
        hook.setAccessible(true);
        Inject target = hook.getAnnotation(Inject.class);
        assert target.cancellable() && target.at()[0].value().equals("HEAD");
        assert target.method()[0].equals("acceptHostConnections(Ljava/net/ServerSocket;I)V");

        ServerSocket socket = new ServerSocket() {
            @Override public int getLocalPort() { return 40001; }
        };
        try (socket) {
            FutureTask<Boolean> early = new FutureTask<>(() -> ready(hook, socket));
            new Thread(early).start();
            assert P2PBridge.checked.await(1, TimeUnit.SECONDS);
            assert !early.isDone();
            P2PBridge.running = true;
            assert P2PBridge.portRead.await(1, TimeUnit.SECONDS);
            assert !early.isDone();
            P2PBridge.port = socket.getLocalPort();
            assert early.get(1, TimeUnit.SECONDS);
            assert ready(hook, socket);

            P2PBridge.port = -1;
            Thread.currentThread().interrupt();
            assert !ready(hook, socket);
            assert Thread.interrupted();
            long start = System.nanoTime();
            assert !ready(hook, socket);
            assert System.nanoTime() - start >= TimeUnit.SECONDS.toNanos(2);
            assert !socket.isClosed();
        }
        P2PBridge.port = socket.getLocalPort();
        assert !ready(hook, socket);
        System.out.println("OK host TCP startup, cancellation and timeout");
    }
}
