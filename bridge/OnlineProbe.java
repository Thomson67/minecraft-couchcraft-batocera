import fr.couchcraft.online.OnlineWorld;
import icu.wuhui.voxlink.VoxLinkMod;
import icu.wuhui.voxlink.room.RoomInfo;
import icu.wuhui.voxlink.room.RoomManager;
import icu.wuhui.voxlink.ui.AttemptingJoinScreen;
import java.nio.file.Files;
import java.nio.file.Path;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.*;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.server.IntegratedServer;

/** Exercices hors jeu du JAR livré. Les classes de simulation sont dans check.py. */
public class OnlineProbe {
    static Minecraft mc = new Minecraft();
    static RoomManager rooms = VoxLinkMod.getRoomManager();
    static void tick() { ClientTickEvents.registered.onEndTick(mc); }

    public static void main(String[] args) throws Exception {
        String mode = args[0];
        AttemptingJoinScreen.mc = mc;
        new OnlineWorld().onInitializeClient();
        if (mode.equals("invalid")) {
            assert ClientTickEvents.registered == null;
            return;
        }
        tick();
        assert mc.gui.screen() == null && rooms.calls == 0;
        TitleScreen title = new TitleScreen();
        mc.gui.setScreen(title);
        tick();
        if (mode.startsWith("guest")) {
            Path joined = Path.of(System.getenv("COUCHCRAFT_ONLINE_DIR"), "joined");
            assert mc.gui.screen() instanceof AttemptingJoinScreen;
            AttemptingJoinScreen screen = (AttemptingJoinScreen)mc.gui.screen();
            assert screen.parent == title && screen.code.equals("ABCD23") && screen.password.equals("One time");
            tick();
            assert mc.gui.screen() == screen && rooms.calls == 0 && !Files.exists(joined);
            if (mode.equals("guest-cancel")) {
                screen.onClose();
                tick();
                tick();
                assert mc.gui.screen() == title && !Files.exists(joined);
                return;
            }
            rooms.room = new RoomInfo();
            if (mode.equals("guest-mismatch")) {
                rooms.room.name = "FBCDEFGH Demo";
                tick();
                assert screen.closed && mc.gui.screen() instanceof DisconnectedScreen && !Files.exists(joined);
                return;
            }
            rooms.room.name = "VABCDEFG Demo";
            tick();
            assert !Files.exists(joined);
            mc.gui.setScreen(null);
            mc.player = new LocalPlayer();
            tick();
            assert Files.readString(joined).equals("ABCD23\nVABCDEFG Demo\n1");
            assert rooms.calls == 0;
            return;
        }
        assert mc.gui.screen() == title;
        mc.server = new IntegratedServer();
        mc.player = new LocalPlayer();
        mc.gui.setScreen(null);
        tick();
        assert rooms.calls == 0;
        mc.server.published = true;
        mc.server.port = 25565;
        tick();
        tick();
        assert rooms.calls == 1 && rooms.port == 25565 && rooms.name.equals("FABCDEFG Demo");
        assert rooms.limit == 4 && rooms.policy.equals("ONLINE");
        assert mode.equals("public") ? (rooms.visible && rooms.password == null)
                                    : (!rooms.visible && rooms.password.equals("One time"));
        assert mc.player.messages.isEmpty();
        if (mode.equals("error")) {
            rooms.result.completeExceptionally(new RuntimeException("secret"));
            tick();
            assert mc.player.messages.toString().equals("[failure]");
            return;
        }
        if (mode.equals("late")) {
            mc.server = null;
            tick();
            mc.server = new IntegratedServer();
        }
        rooms.room = new RoomInfo();
        rooms.result.complete(rooms.room);
        tick();
        tick();
        if (mode.equals("late")) {
            assert rooms.leaves == 1 && mc.player.messages.isEmpty();
        } else {
            assert rooms.leaves == 0 && mc.player.messages.toString().equals("[Code · ABCD23]");
            if (mode.equals("replaced")) rooms.room = new RoomInfo();
            mc.server = null;
            tick();
            tick();
            assert rooms.leaves == (mode.equals("replaced") ? 0 : 1);
        }
        mc.server = new IntegratedServer();
        mc.server.published = true;
        mc.server.port = 25565;
        tick();
        assert rooms.calls == 1;
    }
}
