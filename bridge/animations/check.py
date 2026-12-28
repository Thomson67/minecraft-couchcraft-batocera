"""Vérification hors ligne avec 1 à 4 vues et des joueurs distants."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from build import DEST, PACKAGE, STUBS, build, compile_sources


PROBE = """
import dev.couchcraft.context.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import java.util.*;

class Probe {
    public static void main(String[] args) throws Exception {
        var type = Class.forName(args[0]);
        var joining = type.getDeclaredMethod("couchcraft$joining", Minecraft.class, CallbackInfo.class);
        var keep = type.getDeclaredMethod("couchcraft$keepView", Minecraft.class,
                                         AbstractClientPlayer.class, CallbackInfoReturnable.class);
        joining.setAccessible(true);
        keep.setAccessible(true);
        var mc = new Minecraft();
        var players = new ArrayList<AbstractClientPlayer>();
        var history = new IdentityHashMap<AbstractClientPlayer, Integer>();
        for (int n : new int[]{1, 2, 3, 4, 3, 2, 1}) {
            if (n > Couch.views.size()) {
                Couch.views.add(new PlayerContext(null));
                mc.level = null;
                var loading = new CallbackInfo();
                joining.invoke(null, mc, loading);
                assert loading.cancelled == (n > 1);
                var local = new LocalPlayer();
                local.world = new ClientLevel();
                Couch.views.set(n - 1, new PlayerContext(local));
                var remote = new AbstractClientPlayer();
                remote.world = local.world;
                players.add(local);
                players.add(remote);
            } else {
                Couch.views.remove(n);
                players.subList(2 * n, players.size()).clear();
            }
            int before = history.getOrDefault(players.getFirst(), 0);
            for (int tick = 0; tick < 40; tick++) {
                for (var view : Couch.views) {
                    mc.level = (ClientLevel) view.player().level();
                    var start = new CallbackInfo();
                    joining.invoke(null, mc, start);
                    assert !start.cancelled;
                    var dead = new AbstractClientPlayer();
                    dead.world = players.getFirst().level();
                    dead.removed = true;
                    history.put(dead, 1);
                    var it = history.keySet().iterator();
                    while (it.hasNext()) {
                        var p = it.next();
                        var cb = new CallbackInfoReturnable<Boolean>();
                        keep.invoke(null, mc, p, cb);
                        if (cb.cancelled ? cb.result : p.isRemoved() || p.level() != mc.level) it.remove();
                    }
                    for (var p : players) if (p.world == mc.level) history.merge(p, 1, Integer::sum);
                }
                assert history.size() == 2 * n;
                assert history.get(players.getFirst()) == before + tick + 1;
            }
            for (var p : players) assert history.get(p) >= 40;
        }
        mc.level = null;
        var end = new CallbackInfo();
        joining.invoke(null, mc, end);
        assert !end.cancelled;
    }
}
"""


def check():
    with TemporaryDirectory() as work:
        root = Path(work)
        staged = root / DEST.name
        build(staged)
        if staged.read_bytes() != DEST.read_bytes():
            raise ValueError("Le JAR livré ne correspond pas aux sources.")
        probe = root / "Probe.java"
        probe.write_text(PROBE)
        compile_sources(root, STUBS, [probe])
        subprocess.run(["java", "-ea", "-cp", os.pathsep.join(map(str, (DEST, root))),
                        "Probe", PACKAGE + ".SharedViews"], check=True)
    if len(sys.argv) > 1:
        spa = Path(sys.argv[1])
        lock = json.loads(DEST.with_name("catalogue.lock.json").read_text())
        if hashlib.sha512(spa.read_bytes()).hexdigest() != lock["graphics"]["spa_packs"]["sha512"]:
            raise ValueError("Version de Smooth Player Animations différente du catalogue.")
        code = subprocess.check_output(["java", "-m", "jdk.jdeps/com.sun.tools.javap.Main", "-p", "-c",
                                        "-cp", spa, "com.huaxiaosheng.spapacks.client.PlayerAnimations"], text=True)
        for signature in ("void lambda$install$0(net.minecraft.client.Minecraft);",
                          "boolean lambda$install$1(net.minecraft.client.Minecraft, net.minecraft.client.player.AbstractClientPlayer);",
                          "java/util/Set.removeIf", "java/util/Map.clear"):
            if signature not in code:
                raise ValueError(f"Vérifie la cible de l’injection · {signature}")
    print("Couchcraft Animations · 1 → 4 → 1 vues OK")


if __name__ == "__main__":
    check()
