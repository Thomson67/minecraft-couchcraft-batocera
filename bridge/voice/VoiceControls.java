package fr.couchcraft.voice;

import de.maxhenkel.voicechat.Voicechat;
import de.maxhenkel.voicechat.voice.client.ClientManager;
import de.maxhenkel.voicechat.voice.client.ClientPlayerStateManager;
import de.maxhenkel.voicechat.voice.server.Server;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;

/** État de la session locale, partagé entre le jeu et les mixins de Simple Voice Chat. */
public final class VoiceControls {
    private VoiceControls() {}

    private static Path directory(String key) {
        String value = System.getenv(key);
        if (value == null || value.isBlank()) return null;
        Path path = Path.of(value);
        return path.isAbsolute() && Files.isDirectory(path, LinkOption.NOFOLLOW_LINKS) ? path : null;
    }

    private static final Path INPUT = directory("COUCHCRAFT_VOICE_DIR");
    public static final Path CONFIG = directory("COUCHCRAFT_VOICE_CONFIG");
    private static final Path PTT = INPUT == null ? null : INPUT.resolve("ptt");
    private static final Path TOGGLE = INPUT == null ? null : INPUT.resolve("toggle");
    private static final String LANG = System.getenv().getOrDefault("COUCHCRAFT_VOICE_LANG", "fr");
    private static boolean published;
    private static int pending;

    /** Ne jamais laisser le micro ouvert après débranchement ou arrêt du lecteur de manette. */
    public static boolean held() {
        if (PTT == null || !Files.isRegularFile(PTT, LinkOption.NOFOLLOW_LINKS)) return false;
        try {
            long age = System.currentTimeMillis() - Files.getLastModifiedTime(PTT, LinkOption.NOFOLLOW_LINKS).toMillis();
            return age >= 0 && age < 500;
        } catch (IOException ignored) {
            return false;
        }
    }

    public static void tick() {
        if (TOGGLE == null || !Files.isRegularFile(TOGGLE, LinkOption.NOFOLLOW_LINKS)) return;
        try {
            if (!Files.deleteIfExists(TOGGLE) || Minecraft.getInstance().player == null) return;
        } catch (IOException ignored) {
            return;
        }
        ClientPlayerStateManager state = ClientManager.getPlayerStateManager();
        boolean mute = !state.isMuted();
        state.setMuted(mute);
        String label = switch (LANG) {
            case "en" -> mute ? "Microphone muted" : "Microphone unmuted";
            case "de" -> mute ? "Mikrofon stumm" : "Mikrofon aktiv";
            case "es" -> mute ? "Micrófono silenciado" : "Micrófono activado";
            case "it" -> mute ? "Microfono disattivato" : "Microfono attivato";
            default -> mute ? "Micro coupé" : "Micro activé";
        };
        message(label);
    }

    /** Seul le premier monde ouvert en Online peut demander le port vocal réservé. */
    public static synchronized int claimPort(int lan) {
        if (published || INPUT == null || directory("COUCHCRAFT_ONLINE_DIR") == null) return lan;
        published = true;
        pending = "24456".equals(System.getenv("COUCHCRAFT_VOICE_PORT")) ? 24456 : 0;
        return pending == 0 ? lan : pending;
    }

    public static synchronized void checkPort() {
        if (pending == 0) return;
        int target = pending;
        pending = 0;
        Server server = Voicechat.SERVER.getServer();
        boolean ready = server != null && server.getPort() == target;
        if (!ready) {
            String label = switch (LANG) {
                case "en" -> "Voice chat unavailable";
                case "de" -> "Sprachchat nicht verfügbar";
                case "es" -> "Chat de voz no disponible";
                case "it" -> "Chat vocale non disponibile";
                default -> "Chat vocal indisponible";
            };
            message(label + " · UDP " + target);
        }
        try {
            Files.createFile(INPUT.resolve(ready ? "port-ready" : "port-error"));
        } catch (IOException ignored) {
            System.err.println("Couchcraft · Voice status unavailable");
        }
    }

    private static void message(String text) {
        Minecraft mc = Minecraft.getInstance();
        mc.execute(() -> {
            if (mc.player != null) mc.player.sendSystemMessage(Component.literal(text));
        });
    }
}
