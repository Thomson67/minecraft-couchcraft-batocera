package fr.couchcraft.effects.mixin;

import dev.couchcraft.context.Couch;
import dev.couchcraft.context.PlayerContext;
import fr.couchcraft.effects.Effects;
import java.lang.reflect.Method;
import java.util.Collections;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Exercices hors jeu des décisions réelles du JAR, sans modèles ni mods tiers. */
final class EffectsProbe {
    static final Minecraft mc = Minecraft.getInstance();
    static final PlayerContext[] views = new PlayerContext[4];
    static final AbstractClientPlayer[][] copies = new AbstractClientPlayer[4][4];

    static void prepare() {
        for (int i = 0; i < 4; i++) {
            views[i] = new PlayerContext(i);
            views[i].local = new LocalPlayer();
            views[i].local.level = new Level();
            views[i].local.uuid = UUID.randomUUID();
            Couch.views.add(views[i]);
        }
        Collections.reverse(Couch.views);
        for (int i = 0; i < 4; i++) {
            for (int j = 0; j < 4; j++) {
                AbstractClientPlayer p = i == j ? views[i].local : new AbstractClientPlayer();
                p.level = views[i].local.level;
                p.uuid = views[j].local.uuid;
                copies[i][j] = p;
            }
        }
    }

    static void body(String mask) throws Exception {
        Body hook = new Body() {};
        Method body = Body.class.getDeclaredMethod("couchcraft$body", CallbackInfoReturnable.class);
        body.setAccessible(true);
        Toggle toggleHook = new Toggle() {};
        Method toggle = Toggle.class.getDeclaredMethod("couchcraft$toggle", boolean.class);
        toggle.setAccessible(true);
        for (int i = 0; i < 4; i++) {
            mc.camera = views[i].local;
            boolean off = mask.charAt(i) == '0';
            assert Effects.suppressBody() == off;
            CallbackInfoReturnable<Boolean> result = new CallbackInfoReturnable<>();
            body.invoke(hook, result);
            // null laisse FPM lire sa propre préférence, y compris si F6 l'a désactivé.
            assert off ? result.value == Boolean.FALSE : result.value == null;
            for (boolean global : new boolean[]{true, false}) {
                Toggle.enabled = global;
                assert (boolean)toggle.invoke(toggleHook, global && !off) == global;
            }
            views[i].removed = true;
            assert !Effects.suppressBody();
            views[i].removed = false;
            views[i].local.removed = true;
            assert !Effects.suppressBody();
            views[i].local.removed = false;
            mc.camera = copies[i][(i + 1) % 4];
            assert !Effects.suppressBody();
        }
        mc.camera = null;
        assert !Effects.suppressBody();
    }

    static void layers(String mask) throws Exception {
        Method hook = Layers.class.getDeclaredMethod("couchcraft$layers", Avatar.class,
                Class.forName("dev.tr7zw.skinlayers.accessor.PlayerSettings"), boolean.class, CallbackInfoReturnable.class);
        hook.setAccessible(true);
        for (int i = 0; i < 4; i++) {
            mc.camera = views[i].local;
            for (int j = 0; j < 4; j++) {
                var player = copies[i][j];
                boolean off = mask.charAt(j) == '0';
                assert Effects.suppressLayers(player) == off;
                for (boolean slim : new boolean[]{true, false}) {
                    CallbackInfoReturnable<Boolean> result = new CallbackInfoReturnable<>();
                    hook.invoke(null, player, null, slim, result);
                    assert off ? result.value == Boolean.FALSE : result.value == null;
                }
                player.removed = true;
                assert !Effects.suppressLayers(player);
                player.removed = false;
            }
        }
        var remote = new AbstractClientPlayer();
        remote.uuid = UUID.randomUUID();
        remote.level = views[0].local.level;
        assert !Effects.suppressLayers(remote);
        remote.uuid = views[1].local.uuid;
        remote.level = new Level();
        assert !Effects.suppressLayers(remote);
        assert !Effects.suppressLayers(null);
        assert !Effects.suppressLayers(new Avatar());
        views[1].removed = true;
        assert !Effects.suppressLayers(copies[0][1]);
        views[1].removed = false;
        assert Effects.suppressLayers(copies[0][1]) == (mask.charAt(1) == '0');
    }

    public static void main(String[] args) throws Exception {
        prepare();
        if (!args[0].equals("-")) body(args[0]);
        if (!args[1].equals("-")) layers(args[1]);
        Couch.views.clear();
        assert !Effects.suppressLayers(copies[1][0]);
        assert !Effects.suppressBody();
    }
}
