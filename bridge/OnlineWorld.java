package fr.couchcraft.online;

import icu.wuhui.voxlink.VoxLinkMod;
import icu.wuhui.voxlink.room.RoomInfo;
import icu.wuhui.voxlink.room.RoomManager;
import icu.wuhui.voxlink.ui.AttemptingJoinScreen;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.DisconnectedScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.network.chat.Component;

/** Une demande par démarrage. VoxLink gère le réseau et les écrans de connexion. */
public final class OnlineWorld implements ClientModInitializer {
    private boolean host, visible, done, abandoned;
    private boolean localProfiles, protectedRoom, restoreAuthentication;
    private String localBlocked, localActive;
    private String target, password, tag, codeLabel, closed, failure, mismatch;
    private int limit, port;
    private Screen parent;
    private IntegratedServer world;
    private CompletableFuture<RoomInfo> creation;
    private RoomInfo mine;

    @Override public void onInitializeClient() {
        String fd = System.getenv("COUCHCRAFT_ONLINE_FD");
        if (fd == null || !fd.matches("[0-9]{1,9}")) return;
        try {
            // Le lanceur a fermé l'extrémité écriture avant de démarrer la JVM.
            List<String> fields = Files.readAllLines(Path.of("/proc/self/fd", fd));
            if (fields.size() != 10 && fields.size() != 13) throw new IOException();
            host = "host".equals(fields.get(0));
            target = fields.get(1);
            limit = Integer.parseInt(fields.get(2));
            visible = "1".equals(fields.get(3));
            password = fields.get(4).isEmpty() ? null : fields.get(4);
            tag = fields.get(5);
            codeLabel = fields.get(6);
            closed = fields.get(7);
            failure = fields.get(8);
            mismatch = fields.get(9);
            protectedRoom = password != null;
            if (fields.size() == 13) {
                if (!host || !fields.get(10).equals(visible ? "local-public" : "local-private"))
                    throw new IOException();
                localProfiles = true;
                localBlocked = fields.get(11);
                localActive = fields.get(12);
            }
            if (!tag.matches("F[A-Z2-7]{7} ") || (password != null && !password.matches("[ -~]{1,32}"))
                    || !(visible || "0".equals(fields.get(3)))) throw new IOException();
            if (host) {
                if (!compatible(target) || limit < 2 || limit > 8 || (visible && password != null))
                    throw new IOException();
            } else if (!"join".equals(fields.get(0)) || !target.matches("[A-HJ-NP-Z2-9]{6}") || visible)
                throw new IOException();
            ClientTickEvents.END_CLIENT_TICK.register(this::tick);
        } catch (IOException | RuntimeException error) {
            password = null;
            System.err.println("Couchcraft Online · Invalid launcher request");
        }
    }

    private boolean compatible(String name) {
        return name != null && (name.startsWith(tag) || name.startsWith("V" + tag.substring(1)))
                && name.substring(tag.length()).matches("[A-Za-z0-9 _-]{1,11}");
    }

    private void tick(Minecraft mc) {
        if (done) return;
        try {
            RoomManager rooms = VoxLinkMod.getRoomManager();
            if (rooms == null) {
                if (host && creation != null) done = true;
                return;
            }
            if (host) hostTick(mc, rooms);
            else guestTick(mc, rooms);
        } catch (RuntimeException error) {
            done = true;
            password = null;
            System.err.println("Couchcraft Online · " + error.getClass().getSimpleName());
            if (mc.player != null) tell(mc, failure);
        } finally {
            if (done && restoreAuthentication) {
                // Ne restaurer que le monde auquel cette demande a appliqué le réglage.
                world.setUsesAuthentication(true);
                restoreAuthentication = false;
                System.out.println("Couchcraft Online · World account setting restored");
            }
        }
    }

    private static void tell(Minecraft mc, String text) {
        if (mc.player != null) mc.player.sendSystemMessage(Component.literal(text));
    }

    private void hostTick(Minecraft mc, RoomManager rooms) {
        IntegratedServer server = mc.getSingleplayerServer();
        if (world == null) {
            if (server == null || mc.player == null) return;
            world = server;
        }
        // Un retour au titre pendant l'enregistrement doit aussi fermer un salon tardif.
        if (world != server || (mc.player == null && mc.getConnection() == null)
                || (port != 0 && (!world.isPublished() || world.getPort() != port))) abandoned = true;
        if (creation == null) {
            if (abandoned || rooms.getCurrentRoom() != null) {
                done = true;
                password = null;
                return;
            }
            if (!world.isPublished() || mc.player == null) return;
            int published = world.getPort();
            if (published < 1024 || published > 65535) return;
            port = published;
            if (localProfiles && !VoxLinkMod.getConfig().isOfflineMode()) {
                done = true;
                password = null;
                tell(mc, localBlocked);
                return;
            }
            String policy = localProfiles || !world.usesAuthentication() ? "OFFLINE" : "ONLINE";
            creation = rooms.createRoom(target, password, limit, port, visible, policy, "other");
            password = null;
        }
        if (!creation.isDone()) return;
        boolean opening = mine == null;
        if (opening) {
            if (!creation.isCompletedExceptionally()) mine = creation.getNow(null);
            if (mine == null) {
                done = true;
                if (!abandoned) tell(mc, failure);
                return;
            }
        }
        if (rooms.getCurrentRoom() != mine) {
            done = true;
            if (!abandoned) tell(mc, closed);
        } else if (abandoned) {
            done = true;
            rooms.leaveRoom("Couchcraft: shared world closed");
        } else {
            if (localProfiles && !localSessionAllowed(opening)) {
                done = true;
                if (mine.isHost()) rooms.leaveRoom("Couchcraft: room settings changed");
                tell(mc, localBlocked);
                return;
            }
            if (opening && mine.getCode() != null && mine.getCode().matches("[A-HJ-NP-Z2-9]{6}")) {
                if (localProfiles) tell(mc, localActive);
                tell(mc, codeLabel + " · " + mine.getCode());
            }
        }
    }

    private boolean localSessionAllowed(boolean opening) {
        if (!mine.isHost() || mine.isVisible() != visible || mine.hasPassword() != protectedRoom
                || mine.getHostPort() != port || !VoxLinkMod.getConfig().isOfflineMode()) return false;
        if (opening) {
            if (mine.getCode() == null || !mine.getCode().matches("[A-HJ-NP-Z2-9]{6}")) return false;
            // Notre extension LAN a déjà publié ce monde. Appliquer le choix natif
            // de VoxLink seulement après confirmation ET création effective du salon.
            if (world.usesAuthentication()) {
                restoreAuthentication = true;
                world.setUsesAuthentication(false);
            }
            System.out.println("Couchcraft Online · Local profiles requested for this room");
        }
        // Si une autre extension rétablit la vérification, respecter son choix.
        return !world.usesAuthentication();
    }

    private void guestTick(Minecraft mc, RoomManager rooms) {
        Screen screen = mc.gui.screen();
        if (parent == null) {
            if (!(screen instanceof TitleScreen) || mc.player != null || rooms.getCurrentRoom() != null) return;
            parent = screen;
            mc.gui.setScreen(new AttemptingJoinScreen(parent, target, password));
            password = null;
            return;
        }
        if (screen instanceof TitleScreen || screen instanceof DisconnectedScreen || mc.getSingleplayerServer() != null) {
            done = true; // Pas de reconnexion automatique après un échec ou une annulation.
            return;
        }
        RoomInfo room = rooms.getCurrentRoom();
        if (room == null || room.isHost() || !target.equals(room.getCode())) return;
        String name = room.getName();
        if (!compatible(name)) {
            done = true;
            if (screen instanceof AttemptingJoinScreen joining) {
                joining.onClose();
                showMismatch(mc);
            }
            return;
        }
        if (mc.player == null || mc.getConnection() == null) return;
        done = true;
        String folder = System.getenv("COUCHCRAFT_ONLINE_DIR");
        if (folder == null) return;
        try {
            Files.writeString(Path.of(folder, "joined"), target + "\n" + name + "\n" + (room.hasPassword() ? "1" : "0"));
        } catch (IOException ignored) {
            System.err.println("Couchcraft Online · History unavailable");
        }
    }

    private void showMismatch(Minecraft mc) {
        System.err.println("Couchcraft Online · " + mismatch);
        // Une autre version de l'écran d'erreur ne doit pas faire planter la partie.
        try {
            mc.gui.setScreen(DisconnectedScreen.class.getConstructor(Screen.class, Component.class, Component.class)
                    .newInstance(parent, Component.literal("VoxLink"), Component.literal(mismatch)));
        } catch (ReflectiveOperationException ignored) {
            mc.gui.setScreen(parent);
        }
    }
}
