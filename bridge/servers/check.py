"""Contrôle du JAR livré sur des écrans simulés, sans réseau ni session de jeu."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import CLASS, CONFIG, DEST, HERE, STUBS, build, compile_sources


PROBE = """
import fr.couchcraft.servers.mixin.OpenServers;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.*;
import net.minecraft.client.multiplayer.ClientLevel;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

class Probe {
    public static void main(String[] args) throws Exception {
        var tick = OpenServers.class.getDeclaredMethod("couchcraftServers$open", CallbackInfo.class);
        tick.setAccessible(true);
        var inject = tick.getAnnotation(Inject.class);
        assert inject.require() == 0 && !inject.remap();
        assert inject.method()[0].equals("tick()V") && inject.at()[0].value().equals("TAIL");
        var ci = new CallbackInfo();
        for (String key : new String[]{"menu.multiplayer", "couchcraft.network.internet"}) {
            for (String test : new String[]{"normal", "hidden", "inactive", "denied", "missing",
                                             "ambiguous", "navigated", "in-game"}) {
                var mc = new Minecraft();
                tick.invoke(mc, ci);
                var title = new TitleScreen();
                var lan = new Button("couchcraft.network.join");
                var realms = new Button("menu.online");
                title.children.addAll(java.util.List.of(new Object(), lan, realms));
                var internet = new Button(key);
                var other = new Button(key);
                var warning = new Screen();
                internet.action = () -> mc.gui.current = warning;
                mc.gui.current = title;
                mc.gui.loading = new Object();
                for (int i = 0; i < 10; i++) tick.invoke(mc, ci);
                mc.gui.loading = null;
                tick.invoke(mc, ci);
                if (!test.equals("missing")) title.children.add(internet);
                switch (test) {
                    case "hidden" -> internet.visible = false;
                    case "inactive" -> internet.active = false;
                    case "denied" -> mc.allowed = false;
                    case "ambiguous" -> title.children.add(other);
                    case "navigated" -> mc.gui.current = new Screen();
                    case "in-game" -> mc.level = new ClientLevel();
                }
                tick.invoke(mc, ci);
                int expected = test.equals("normal") ? 1 : 0;
                assert (mc.gui.current == warning) == (expected == 1) : test;
                assert internet.presses == expected : test;
                // Après retour ou levée d'une restriction, ne plus toucher aux boutons.
                internet.visible = internet.active = mc.allowed = true;
                mc.level = null;
                mc.gui.current = title;
                title.children.clear();
                title.children.add(internet);
                for (int i = 0; i < 20; i++) tick.invoke(mc, ci);
                assert internet.presses == expected : test;
                assert lan.presses + realms.presses + other.presses == 0;
            }
        }
    }
}
"""


def run():
    with ZipFile(DEST) as jar:
        assert set(jar.namelist()) == {"fabric.mod.json", CONFIG, CLASS}
        assert json.loads(jar.read(CONFIG))["required"] is False
        assert json.loads(jar.read("fabric.mod.json"))["environment"] == "client"
    with TemporaryDirectory() as work:
        root = Path(work)
        staged = root / DEST.name
        build(staged)
        if staged.read_bytes() != DEST.read_bytes():
            raise ValueError("Le JAR livré ne correspond pas aux sources.")
        probe = root / "Probe.java"
        probe.write_text(PROBE, encoding="utf-8")
        compile_sources(root, STUBS, [HERE / "OpenServers.java", probe])
        (root / CLASS).unlink()
        cp = os.pathsep.join((str(DEST), work))
        subprocess.run(["java", "-ea", "-cp", cp, "Probe"], check=True)
    print("Couchcraft Servers · 16 scénarios OK, JAR identique")


if __name__ == "__main__":
    run()
