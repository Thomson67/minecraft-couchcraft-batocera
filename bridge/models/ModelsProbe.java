package fr.couchcraft.models;

import com.elfmcys.yesstevemodel.capability.PlayerCapability;
import com.elfmcys.yesstevemodel.client.ClientModelManager;
import com.elfmcys.yesstevemodel.config.ExtraPlayerRenderConfig;
import dev.couchcraft.context.*;
import java.nio.file.*;
import java.util.*;
import net.minecraft.client.player.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.common.ModConfigSpec;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

class ModelsProbe {
    static final UUID[] ids = {UUID.randomUUID(), UUID.randomUUID(), UUID.randomUUID(), UUID.randomUUID()};
    static final Player[][] copies = new Player[4][4];
    static final String[] names = new String[4];

    static PlayerContext add(int view) {
        var ctx = new PlayerContext(view);
        Couch.views.add(ctx);
        assert Models.lookup(new AbstractClientPlayer()) == null;
        Level world = new Level();
        for (int j = 0; j < 4; j++) {
            var player = j == view ? new LocalPlayer() : new AbstractClientPlayer();
            player.uuid = ids[j];
            player.level = world;
            copies[view][j] = player;
        }
        ctx.local = (LocalPlayer) copies[view][view];
        return ctx;
    }

    static void waitFor(int count) throws Exception {
        for (int i = 0; i < 500 && ClientModelManager.imports < count; i++) {
            Models.tick();
            Thread.sleep(2);
        }
        assert ClientModelManager.imports == count;
    }

    public static void main(String[] args) throws Exception {
        var root = Path.of(System.getenv("COUCHCRAFT_MODELS_ROOT"));
        String[] files = new String[4];
        for (int j = 0; j < 4; j++) {
            byte[] data = {(byte) j};
            names[j] = "cc_" + HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(data));
            files[j] = names[j] + (j % 2 == 0 ? ".zip" : ".ysm");
            Files.write(root.resolve(files[j]), data);
        }
        Files.writeString(root.resolve("slots.txt"), "../wrong\n\n\n\n");
        new Models().onInitializeClient();
        assert Models.folder == null;
        Files.writeString(root.resolve("slots.txt"), String.join("\n", files)+"\n");
        net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents.END_CLIENT_TICK =
            new net.fabricmc.fabric.api.event.Event<>() {
                public void register(net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents.EndTick listener) {}
            };
        new Models().onInitializeClient();
        assert Models.lookup(new Player()) == null;
        // D'abord sans définition, puis sans valeurs chargées.
        Models.tick();
        var disabled = new ModConfigSpec.BooleanValue();
        ExtraPlayerRenderConfig.DISABLE_PLAYER_RENDER = disabled;
        Models.tick();
        assert disabled.changes == 0;
        String hud = System.getenv("COUCHCRAFT_MODEL_HUD");
        boolean controlled = "off".equals(hud) || "on".equals(hud);
        disabled.value = !"off".equals(hud);
        disabled.loaded = true;
        Models.tick();
        assert disabled.changes == (controlled ? 1 : 0);
        assert disabled.value == !"on".equals(hud);
        // Le choix fait dans le menu du mod reste ensuite prioritaire.
        disabled.set(!disabled.value);
        Models.tick();
        assert disabled.value == "on".equals(hud);
        if (args.length > 0) return;
        var mix = Class.forName("fr.couchcraft.models.mixin.PerView").getDeclaredMethod(
                "couchcraft$local", Player.class, CallbackInfoReturnable.class);
        mix.setAccessible(true);
        var previous = new IdentityHashMap<Player, PlayerCapability>();
        for (int n = 1; n <= 4; n++) {
            add(n - 1);
            assert Models.lookup(copies[0][n-1]).isEmpty();
            waitFor(n);
            Collections.reverse(Couch.views); // L'ordre de parcours ne définit pas la place.
            for (int t = 0; t < 120; t++) {
                Models.tick();
                Set<PlayerCapability> states = Collections.newSetFromMap(new IdentityHashMap<>());
                for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
                    var p = copies[i][j];
                    var callback = new CallbackInfoReturnable<Optional<PlayerCapability>>();
                    mix.invoke(null, p, callback);
                    PlayerCapability cap = callback.value.orElseThrow();
                    assert states.add(cap) && Models.retained(cap);
                    assert cap.getEntity() == p && cap.getModelId().equals(names[j]) && cap.loads == 1;
                    assert previous.computeIfAbsent(p, unused -> cap) == cap;
                }
                assert states.size() == n * n;
            }
        }
        if ("0000".equals(System.getenv("COUCHCRAFT_BODY_MASK"))) {
            // JAR First-person Model absent de ce chemin de classes.
            var cap = Models.lookup(copies[0][0]).orElseThrow();
            net.minecraft.client.Minecraft.getInstance().player = (LocalPlayer) copies[0][0];
            BodyPass.begin(cap, new net.minecraft.client.renderer.entity.state.AvatarRenderState());
            BodyPass.mask(cap);
            assert !BodyPass.active();
            BodyPass.end(cap);
        } else {
            BodyProbe.run(copies);
        }
        var remote = new AbstractClientPlayer();
        remote.uuid = UUID.randomUUID();
        remote.level = copies[0][0].level;
        assert Models.lookup(remote) == null;
        remote.uuid = ids[3]; remote.level = new Level();
        assert Models.lookup(remote) == null;
        var guest = Couch.views.stream().filter(v -> v.slot == 1).findFirst().orElseThrow();
        var old = guest.local;
        guest.removed = true;
        Models.tick();
        assert !Models.retained(previous.get(old));
        assert Models.lookup(copies[0][1]) == null;
        Couch.views.remove(guest);
        add(1);
        Models.tick();
        assert Models.lookup(copies[1][1]).orElseThrow().getModelId().equals(names[1]);
        assert Models.lookup(copies[0][3]).orElseThrow() == previous.get(copies[0][3]);
        ClientModelManager.generation++;
        ClientModelManager.loaded.clear();
        Models.files[2] = "";
        Models.files[3] = Models.files[0];
        waitFor(6);
        for (var view : copies) {
            assert Models.lookup(view[2]).isEmpty();
            assert Models.lookup(view[3]).orElseThrow().getModelId().equals(names[0]);
            assert Models.lookup(view[3]).orElseThrow() != Models.lookup(view[0]).orElseThrow();
        }
        var oldCap = Models.lookup(copies[0][0]).orElseThrow();
        oldCap.disabled = true;
        assert !Models.lookup(copies[0][0]).orElseThrow().isModelActive();
        Couch.views.clear(); Models.tick();
        assert !Models.retained(oldCap);
        assert disabled.value == "on".equals(hud);
        System.out.println("OK — 1 à 4 vues, 16 copies, départ et retour, rechargement, PNG et modèles communs.");
    }
}
