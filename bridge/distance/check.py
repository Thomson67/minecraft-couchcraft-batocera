"""Tester le JAR installé avec des doubles de Minecraft, Fabric et Omega, sans réseau."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import CLASS, DEST, ENTRY, JAVAC, compile_classes

PROBE = """
import dev.couchcraft.context.Couch;
import fr.couchcraft.distance.RenderDistance;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;

class Probe {
    public static void main(String[] args) {
        new RenderDistance().onInitializeClient();
        var tick = ClientTickEvents.callback;
        if (args.length == 0) {
            assert tick == null;
            return;
        }
        var mc = new Minecraft();
        var opt = mc.options;
        opt.distance.value = 8;
        tick.onEndTick(mc);
        mc.level = new ClientLevel();
        tick.onEndTick(mc);
        mc.player = new LocalPlayer();
        if (args[0].equals("missing")) {
            for (int i = 0; i < 50; i++) tick.onEndTick(mc);
            assert opt.distance.writes == 0 && opt.broadcasts == 0;
            return;
        }
        tick.onEndTick(mc);
        assert opt.reads == 0;
        int solo = Integer.parseInt(args[0]), split = Integer.parseInt(args[1]);
        Couch.players = 1;
        tick.onEndTick(mc);
        assert opt.distance.value == solo && opt.distance.writes == 1 && opt.broadcasts == 1;
        Couch.players = 2;
        Couch.guest = true;
        tick.onEndTick(mc);
        assert opt.reads == 1 && opt.distance.value == solo;
        Couch.guest = false;
        tick.onEndTick(mc);
        assert opt.distance.value == split && opt.distance.writes == 2 && opt.broadcasts == 2;
        // Pas de nouvelle écriture à 3 et 4 vues, même après un changement manuel.
        opt.distance.value = 10;
        for (int n : new int[]{2, 3, 4, 3, 2}) {
            Couch.players = n;
            for (int i = 0; i < 50; i++) tick.onEndTick(mc);
        }
        assert opt.reads == 2 && opt.distance.value == 10;
        Couch.players = 1;
        tick.onEndTick(mc);
        assert opt.distance.value == solo && opt.distance.writes == 3 && opt.broadcasts == 3;
        // La valeur préconfigurée ne déclenche ni réécriture ni nouveau paquet.
        new RenderDistance().onInitializeClient();
        ClientTickEvents.callback.onEndTick(mc);
        assert opt.reads == 4 && opt.distance.writes == 3 && opt.broadcasts == 3;
    }
}
"""


def run():
    with ZipFile(DEST) as jar:
        assert jar.namelist() == ["fabric.mod.json", CLASS]
        assert json.loads(jar.read("fabric.mod.json"))["entrypoints"] == {"client": [ENTRY]}
        installed = jar.read(CLASS)
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_classes(root)
        assert (root / CLASS).read_bytes() == installed, "Recompiler le JAR avec le JDK 21"
        (root / CLASS).unlink()
        cp = os.pathsep.join((str(DEST), work))
        probe = root / "Probe.java"
        probe.write_text(PROBE)
        compiler = [*JAVAC, "-cp", cp, "-d", work, "-sourcepath", ""]
        subprocess.run([*compiler, probe], check=True)

        def verify(preset, *args, error=None):
            env = dict(os.environ)
            env.pop("COUCHCRAFT_RENDER_PRESET", None)
            if preset is not None:
                env["COUCHCRAFT_RENDER_PRESET"] = preset
            result = subprocess.run(["java", "-ea", "-cp", cp, "Probe", *args], env=env, check=True,
                                    stderr=subprocess.PIPE, text=True, timeout=10)
            if error:
                assert result.stderr.count("Auto adjustment disabled") == 1 and error in result.stderr
            else:
                assert "Auto adjustment disabled" not in result.stderr

        for value in (None, "", "classic", "Ultra", "realistic "):
            verify(value)
        verify("realistic", "16", "12")
        verify("ultra_realistic", "32", "16")
        couch = root / "Couch.java"
        couch.write_text(couch.read_text().replace("isGuestActive()", "unavailable()")
                         .replace("return players > 0;", "return true;"))
        subprocess.run([*compiler, couch], check=True)
        verify("realistic", "missing", error="NoSuchMethodError")
        (root / "dev/couchcraft/context/Couch.class").unlink()
        verify("ultra_realistic", "missing", error="NoClassDefFoundError")
    print("OK · distances solo/écran partagé, transitions, conservation des réglages, Omega absent/incompatible")


if __name__ == "__main__":
    run()
