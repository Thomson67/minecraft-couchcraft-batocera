package fr.couchcraft.voice;

import de.maxhenkel.voicechat.api.Group;
import de.maxhenkel.voicechat.api.VoicechatConnection;
import de.maxhenkel.voicechat.api.VoicechatPlugin;
import de.maxhenkel.voicechat.api.VoicechatServerApi;
import de.maxhenkel.voicechat.api.events.EventRegistration;
import de.maxhenkel.voicechat.api.events.PlayerConnectedEvent;
import de.maxhenkel.voicechat.api.events.VoicechatServerStoppedEvent;
import java.util.UUID;

/** Un groupe non persistant du serveur intégré, sans effet sur les serveurs rejoints. */
public final class VoiceGroup implements VoicechatPlugin {
    private UUID groupId;

    @Override public String getPluginId() {
        return "couchcraft_voice";
    }

    @Override public void registerEvents(EventRegistration events) {
        if (!"1".equals(System.getenv("COUCHCRAFT_VOICE_GROUP"))) return;
        events.registerEvent(PlayerConnectedEvent.class, this::join);
        events.registerEvent(VoicechatServerStoppedEvent.class, this::reset);
    }

    private synchronized void reset(VoicechatServerStoppedEvent event) {
        groupId = null;
    }

    private synchronized void join(PlayerConnectedEvent event) {
        VoicechatConnection connection = event.getConnection();
        if (connection.isInGroup()) return;
        VoicechatServerApi server = event.getVoicechat();
        Group group = groupId == null ? null : server.getGroup(groupId);
        if (group == null) {
            group = server.groupBuilder().setName("Couchcraft").setPersistent(false).build();
            groupId = group.getId();
        }
        connection.setGroup(group);
    }
}
