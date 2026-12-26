package fr.couchcraft.voice.mixin;

import de.maxhenkel.voicechat.Voicechat;
import de.maxhenkel.voicechat.api.Group;
import de.maxhenkel.voicechat.api.VoicechatConnection;
import de.maxhenkel.voicechat.api.VoicechatServerApi;
import de.maxhenkel.voicechat.api.events.*;
import de.maxhenkel.voicechat.voice.client.ClientManager;
import fr.couchcraft.voice.VoiceControls;
import fr.couchcraft.voice.VoiceGroup;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.FileTime;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Vérifie les classes publiées avec des doubles hors jeu. Ne charge aucun client Minecraft. */
public final class VoiceProbe {
    static final class FakeServer implements VoicechatServerApi, EventRegistration, Group.Builder {
        final Map<UUID, Group> active = new HashMap<>();
        final Map<Class<?>, Consumer<?>> listeners = new HashMap<>();
        @Override public <T> void registerEvent(Class<T> event, Consumer<T> listener) {
            listeners.put(event, listener);
        }
        @SuppressWarnings("unchecked")
        <T> void emit(Class<T> type, T event) {
            ((Consumer<T>)listeners.get(type)).accept(event);
        }
        @Override public Group getGroup(UUID id) { return active.get(id); }
        @Override public Group.Builder groupBuilder() { return this; }
        @Override public Group.Builder setPersistent(boolean value) { assert !value; return this; }
        @Override public Group.Builder setName(String name) { assert "Couchcraft".equals(name); return this; }
        @Override public Group build() {
            UUID id = UUID.randomUUID();
            return () -> id;
        }
    }

    static final class Join implements PlayerConnectedEvent, VoicechatConnection {
        final FakeServer server;
        Group result;
        Join(FakeServer server) {
            this.server = server;
            server.emit(PlayerConnectedEvent.class, this);
        }
        @Override public VoicechatServerApi getVoicechat() { return server; }
        @Override public VoicechatConnection getConnection() { return this; }
        @Override public boolean isInGroup() { return result != null; }
        @Override public void setGroup(Group group) {
            result = group;
            server.active.put(group.getId(), group);
        }
    }

    static final class Capture extends VoiceMic {
        @Override public boolean isMuted() { return ClientManager.getPlayerStateManager().isMuted(); }
        Boolean setting(String name) throws Exception {
            var method = VoiceMic.class.getDeclaredMethod("batoVoice$" + name, CallbackInfoReturnable.class);
            method.setAccessible(true);
            var result = new CallbackInfoReturnable<Boolean>();
            method.invoke(this, result);
            return result.value;
        }
    }

    public static void main(String[] args) throws Exception {
        Path input = Path.of(System.getenv("COUCHCRAFT_VOICE_DIR"));
        var config = VoiceConfig.class.getDeclaredMethod("batoVoice$config", CallbackInfoReturnable.class);
        config.setAccessible(true);
        var path = new CallbackInfoReturnable<Path>();
        config.invoke(null, path);
        assert path.value.equals(input.resolve("config"));
        var mic = new Capture();
        Path ptt = input.resolve("ptt");
        Path toggle = input.resolve("toggle");
        assert mic.setting("hold") == null;
        Files.createFile(ptt);
        assert Boolean.TRUE.equals(mic.setting("hold"));
        Files.setLastModifiedTime(ptt, FileTime.fromMillis(System.currentTimeMillis() - 1500));
        assert mic.setting("hold") == null;
        Files.setLastModifiedTime(ptt, FileTime.fromMillis(System.currentTimeMillis()));
        Files.createFile(toggle);
        VoiceControls.tick();
        VoiceControls.tick();
        assert !Files.exists(toggle) && "Micro coupé".equals(Minecraft.getInstance().player.message);
        assert Boolean.FALSE.equals(mic.setting("mute"));
        assert Boolean.FALSE.equals(mic.setting("hold"));
        Files.createFile(toggle);
        VoiceControls.tick();
        assert mic.setting("mute") == null && Boolean.TRUE.equals(mic.setting("hold"));
        Files.delete(ptt);
        assert mic.setting("hold") == null;

        var server = new FakeServer();
        new VoiceGroup().registerEvents(server);
        boolean lan = args[0].equals("lan");
        if (lan) {
            assert server.listeners.isEmpty();
        } else {
            var first = new Join(server).result;
            assert first != null && new Join(server).result == first;
            server.emit(VoicechatServerStoppedEvent.class, new VoicechatServerStoppedEvent(){});
            assert new Join(server).result != first;
        }
        boolean failed = args[0].equals("conflict");
        assert VoiceControls.publishedPort(45678) == (lan ? 45678 : 24454);
        Voicechat.SERVER.getServer().port = failed ? 0 : lan ? 45678 : 24454;
        Minecraft.getInstance().player.message = null;
        VoiceControls.checkPort();
        if (failed) assert Minecraft.getInstance().player.message.contains("24454");
        else assert Minecraft.getInstance().player.message == null;
        assert VoiceControls.publishedPort(45679) == (lan ? 45679 : 24454);
        System.out.println("OK · " + args[0]);
    }
}
