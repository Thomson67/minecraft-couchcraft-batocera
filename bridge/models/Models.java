package fr.couchcraft.models;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.client.ClientModelManager;
import com.elfmcys.yesstevemodel.config.ExtraPlayerRenderConfig;
import dev.couchcraft.context.Couch;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.world.entity.player.Player;

/** Les modèles locaux sont importés en mémoire. Aucun envoi de modèle au serveur. */
public final class Models implements ClientModInitializer {
    static final String[] files = new String[4];
    static Path folder;
    static int generation = -1;
    private static Boolean pendingHidePreview;
    private static final Map<String, CompletableFuture<byte[]>> reading = new HashMap<>();
    private static final Set<String> attempted = new HashSet<>();

    // Les copies d'un avatar dans les quatre ClientLevel ont le même UUID et
    // peuvent même avoir le même entityId. L'identité de l'objet les distingue.
    private static final Map<Player, PlayerCapability> active = new IdentityHashMap<>();
    private static final Set<Player> failed = Collections.newSetFromMap(new IdentityHashMap<>());

    @Override public void onInitializeClient() {
        String path = System.getenv("COUCHCRAFT_MODELS_ROOT");
        if (path == null || path.isBlank()) return;
        try {
            Path root = Path.of(path);
            List<String> rows = Files.readAllLines(root.resolve("slots.txt"));
            if (rows.size() != 4 || rows.stream().anyMatch(row -> !row.isEmpty() &&
                    !row.matches("cc_[a-f0-9]{64}\\.(zip|ysm)"))) throw new IOException();
            rows.toArray(files);
            folder = root;
            String hud = System.getenv("COUCHCRAFT_MODEL_HUD");
            if ("off".equals(hud) || "on".equals(hud)) pendingHidePreview = "off".equals(hud);
            ClientTickEvents.END_CLIENT_TICK.register(mc -> tick());
        } catch (IOException | RuntimeException error) {
            System.err.println("[Couchcraft 3D] Invalid selection, keeping skins");
        }
    }

    private static String id(String file) { return file.substring(0, file.length() - 4); }

    static int slot(Player player) {
        if (!(player instanceof AbstractClientPlayer) || player.isRemoved()) return -1;
        boolean inView = false;
        int found = -1;
        for (var context : Couch.contexts()) {
            if (context.isRemoved() || context.slot < 0 || context.slot >= 4) continue;
            var local = context.player();
            if (local == null || local.isRemoved()) continue;
            if (local.level() == player.level()) inView = true;
            if (local.getUUID().equals(player.getUUID())) found = context.slot;
        }
        return inView ? found : -1;
    }

    static byte[] read(Path path) {
        try (var input = Files.newInputStream(path, LinkOption.NOFOLLOW_LINKS)) {
            int limit = 16 * 1024 * 1024;
            byte[] data = input.readNBytes(limit + 1);
            if (data.length == 0 || data.length > limit) throw new IOException();
            String digest = HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(data));
            if (!path.getFileName().toString().startsWith("cc_" + digest + ".")) throw new IOException();
            return data;
        } catch (IOException | java.security.NoSuchAlgorithmException e) {
            throw new CompletionException(e);
        }
    }

    // ExtraPlayerOverlay lit cette valeur à chaque image. Laisser le menu
    // du mod la changer en jeu, sans imposer de sauvegarde TOML au démarrage.
    private static void applyPreview() {
        try {
            var disabled = ExtraPlayerRenderConfig.DISABLE_PLAYER_RENDER;
            if (disabled == null) return;
            if (disabled.getAsBoolean() != pendingHidePreview) disabled.set(pendingHidePreview);
        } catch (IllegalStateException loading) {
            // Forge Config API Port peut avoir construit la définition sans charger le fichier.
            return;
        } catch (RuntimeException | LinkageError error) {
            System.err.println("[Couchcraft 3D] Preview setting unavailable, keeping mod default");
        }
        pendingHidePreview = null;
    }

    static void tick() {
        if (pendingHidePreview != null) applyPreview();
        int now = ClientModelManager.getCurrentSyncSessionId();
        if (now != generation) {
            generation = now;
            reading.clear();
            attempted.clear();
            failed.clear();
            active.values().forEach(PlayerCapability::clearModel);
            active.clear();
        }
        failed.removeIf(p -> slot(p) < 0);
        active.entrySet().removeIf(entry -> {
            int index = slot(entry.getKey());
            if (index >= 0 && !files[index].isEmpty() && id(files[index]).equals(entry.getValue().getModelId())) return false;
            entry.getValue().clearModel();
            return true;
        });
        if (ClientModelManager.getBuiltinDefaultModel() == null) return;
        for (var view : Couch.contexts()) {
            if (view.isRemoved() || view.player() == null || view.slot < 0 || view.slot >= 4) continue;
            String name = files[view.slot];
            if (name.isEmpty() || attempted.contains(name)) continue;
            var future = reading.computeIfAbsent(name, n -> CompletableFuture.supplyAsync(() -> read(folder.resolve(n))));
            if (!future.isDone()) continue;
            attempted.add(name);
            reading.remove(name);
            try {
                ClientModelManager.importLocalModel(id(name), name, future.join(), error -> {
                    if (error != null) System.err.println("[Couchcraft 3D] Local import failed, keeping skin");
                });
            } catch (RuntimeException error) {
                System.err.println("[Couchcraft 3D] Unreadable model, keeping skin");
            }
        }
    }

    public static boolean retained(PlayerCapability cap) {
        return cap.getEntity() instanceof Player p && active.get(p) == cap && slot(p) >= 0;
    }

    // null laisse Better Player Model gérer les joueurs distants. Un Optional
    // vide conserve le PNG pour une place classique ou un modèle encore en lecture.
    public static Optional<PlayerCapability> lookup(Player player) {
        if (folder == null || !(player instanceof AbstractClientPlayer)) return null;
        int index = slot(player);
        if (index < 0) return null;
        String name = files[index];
        if (name.isEmpty() || failed.contains(player) || generation != ClientModelManager.getCurrentSyncSessionId())
            return Optional.empty();
        String key = id(name);
        if (!ClientModelManager.isLocalOnlyModel(key) || ClientModelManager.getModelContext(key).isEmpty())
            return Optional.empty();
        PlayerCapability cap = active.get(player);
        try {
            if (cap == null) {
                cap = new PlayerCapability(player);
                active.put(player, cap);
            }
            if (!cap.isForceDisabled() && (!key.equals(cap.getModelId()) || !cap.isModelActive())) {
                cap.initModelWithTexture(key, "");
                System.out.println("[Couchcraft 3D] J" + (index + 1) + " linked, views=" + active.size());
            }
            return Optional.of(cap);
        } catch (RuntimeException error) {
            active.remove(player);
            failed.add(player);
            System.err.println("[Couchcraft 3D] J" + (index + 1) + " failed, keeping skin");
            return Optional.empty();
        }
    }
}
