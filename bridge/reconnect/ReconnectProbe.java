import dev.couchcraft.context.Couch;
import dev.couchcraft.context.PlayerContext;
import dev.couchcraft.input.Gamepad;
import dev.couchcraft.input.Gamepads;
import fr.couchcraft.reconnect.mixin.PadRefresh;
import java.lang.reflect.Method;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

final class ReconnectProbe {
    private static Method before, after;
    private static final Minecraft mc = Minecraft.getInstance();
    private static final String USB = "usb:2dc8:3106:/dev/input/event";
    private static final String NAME = "8BitDo Ultimate";

    private static Method hook(String name, String target, String at) throws Exception {
        Method method = PadRefresh.class.getDeclaredMethod("couchcraftReconnect$" + name, CallbackInfo.class);
        Inject inject = method.getAnnotation(Inject.class);
        assert inject.require() == 0 && !inject.remap();
        assert inject.method()[0].equals(target) && inject.at()[0].value().equals(at);
        method.setAccessible(true);
        return method;
    }

    private static Gamepad pad(String key) {return new Gamepad(key, NAME);}

    private static PlayerContext add(Gamepad pad) {
        PlayerContext player = new PlayerContext();
        Couch.views.add(player);
        if (pad != null) {
            Gamepads.devices.add(pad);
            Couch.attachPad(player, pad);
        }
        return player;
    }

    private static PlayerContext start(Gamepad pad) throws Exception {
        mc.level = new ClientLevel();
        Couch.views.clear();
        Gamepads.devices.clear();
        PlayerContext host = add(pad);
        refresh(Gamepads.connected());
        return host;
    }

    private static void refresh(List<Gamepad> now) throws Exception {
        before.invoke(null, new CallbackInfo());
        for (Gamepad p : Gamepads.devices) if (!now.contains(p)) p.connected = false;
        Gamepads.devices.clear();
        Gamepads.devices.addAll(now);
        after.invoke(null, new CallbackInfo());
        // Nettoyage de fin de handleControllerJoins par les deux variantes.
        for (PlayerContext p : Couch.views) {
            if (p.pad != null && !p.pad.connected) {
                p.pad.player = null;
                p.pad = null;
            }
        }
        after.invoke(null, new CallbackInfo()); // image sans rafraîchissement SDL
    }

    public static void main(String[] args) throws Exception {
        before = hook("snapshot", "refresh()V", "HEAD");
        after = hook("restore", "poll()V", "TAIL");

        // J1, manette éteinte puis rallumée. Le bouton Start ne doit ni
        // ouvrir le sélecteur d'invité ni servir de pause sur cette image.
        for (boolean sameFrame : new boolean[]{true, false}) {
            for (String id : new String[]{USB+"3", USB+"9"}) {
                var old = pad(USB+"3");
                var first = start(old);
                var spare = pad(USB+"1");
                Gamepads.devices.add(spare);
                if (!sameFrame) {
                    refresh(List.of(spare));
                    assert first.pad == null && spare.owner() == null;
                }
                var replacement = pad(id);
                replacement.start = true;
                refresh(List.of(spare, replacement));
                assert replacement.owner() == first && first.pad == replacement;
                assert !replacement.start && spare.owner() == null && old.owner() == null;
                replacement.start = true;
                refresh(List.of(replacement, spare));
                assert replacement.start;  // commandes habituelles dès la prochaine pression
            }
        }

        // Quatre vues, retour désordonné, départs simultanés et deux séries distinctes.
        var a = start(pad("serial:A"));
        var b = add(pad("serial:B"));
        var c = add(pad(USB+"3"));
        var stay = pad(USB+"4");
        var d = add(stay);
        refresh(List.of(stay));
        var usb = pad(USB+"7");
        var second = pad("serial:B");
        var first = pad("serial:A");
        refresh(List.of(usb, stay, second));
        assert a.pad == null && b.pad == second && c.pad == usb && d.pad == stay;
        refresh(List.of(first, usb, second, stay));
        assert a.pad == first && b.pad == second && c.pad == usb && d.pad == stay;

        // Pas de correspondance par ordre d'arrivée si plusieurs places sont possibles.
        for (String key : new String[]{"serial:duplicate", USB+"8"}) {
            a = start(pad(key));
            b = add(pad(key.startsWith("usb") ? USB+"3" : key));
            refresh(List.of());
            first = pad(key);
            refresh(List.of(first));
            assert first.owner() == null && a.pad == null && b.pad == null;
            refresh(List.of(first, pad(key)));
            assert a.pad == null && b.pad == null;
        }
        a = start(pad(USB+"1"));
        refresh(List.of(pad(USB+"2"), pad(USB+"3")));
        assert a.pad == null;

        // Une autre manette, ou une manette déjà affectée, ne doit pas être prise.
        a = start(pad(USB+"1"));
        refresh(List.of(pad("usb:1234:3106:0"), pad("usb:2dc8:ffff:0"),
                        new Gamepad(USB+"2", "Autre"), pad("serial:A")));
        assert a.pad == null;
        a = start(pad("serial:A"));
        second = pad("serial:B");
        second.start = true;
        refresh(List.of(second));
        assert a.pad == null && second.start && second.owner() == null;
        b = add(null);
        first = pad("serial:A");
        Couch.attachPad(b, first);
        refresh(List.of(first));
        assert a.pad == null && b.pad == first;

        // Monde changé, départ volontaire, contexte retiré ou remplacement manuel.
        for (String event : new String[]{"level", "menu", "removed", "left", "manual"}) {
            a = start(pad("serial:A"));
            refresh(List.of());
            switch (event) {
                case "level" -> mc.level = new ClientLevel();
                case "menu" -> mc.level = null;
                case "removed" -> a.removed = true;
                case "left" -> {Couch.views.clear(); add(null);}
                case "manual" -> Couch.attachPad(a, pad("serial:C"));
            }
            first = pad("serial:A");
            refresh(List.of(first));
            assert first.owner() == null : event;
            if (event.equals("manual")) assert a.pad.deviceKey().equals("serial:C");
        }

        // Départ volontaire sans coupure et première manette pour une partie clavier.
        a = start(pad("serial:A"));
        a.pad.player = null;
        a.pad = null;
        refresh(List.of());
        first = pad("serial:A");
        first.start = true;
        refresh(List.of(first));
        assert a.pad == null && first.owner() == null && first.start;
        a = start(null);
        refresh(List.of(first));
        assert a.pad == null && first.owner() == null && first.start;
    }
}
