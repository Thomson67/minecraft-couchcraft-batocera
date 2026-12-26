"""Tester le JAR livré sur des mondes factices sans Minecraft ni écoute réseau."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import CLASS, DEST, JAVAC, compile_classes

PROBE = """
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.multiplayer.ClientPacketListener;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.network.chat.MutableComponent;
import fr.couchcraft.lan.FixedLan;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

class Probe {
    public static void main(String[] args) throws Exception {
        int expected = Integer.parseInt(args[0]);
        var tick = FixedLan.class.getDeclaredMethod("couchcraftLan$open", CallbackInfo.class);
        tick.setAccessible(true);
        var client = new Minecraft();
        var ci = new CallbackInfo();
        tick.invoke(client, ci);
        var first = client.server = new IntegratedServer();
        tick.invoke(client, ci);
        client.player = new LocalPlayer();
        tick.invoke(client, ci);
        client.level = new ClientLevel();
        tick.invoke(client, ci);
        assert first.attempts == 0 && client.player.messages == 0;
        client.connection = new ClientPacketListener();
        for (int i = 0; i < 5; i++) tick.invoke(client, ci);
        assert first.port == expected;
        assert first.attempts == (expected == 0 ? 0 : 1);
        assert client.player.messages == 1;
        var msg = (MutableComponent) client.player.last;
        if (expected == 0) {
            assert msg.key().equals("commands.publish.failed");
            return;
        }
        assert msg.key().equals("commands.publish.started.lan") && msg.args()[0].equals(expected);
        var conflict = client.server = new IntegratedServer();
        conflict.busy = true;
        tick.invoke(client, ci);
        conflict.busy = false;
        tick.invoke(client, ci);
        assert conflict.attempts == 1 && conflict.port == expected && !conflict.published;
        assert ((MutableComponent) client.player.last).key().equals("commands.publish.failed");
        client.server = null;
        tick.invoke(client, ci);
        client.server = conflict;
        tick.invoke(client, ci);
        assert conflict.attempts == 2 && conflict.published;
        client.server = new IntegratedServer();
        client.server.published = true;
        tick.invoke(client, ci);
        assert client.server.attempts == 0 && client.player.messages == 3;
    }
}
"""


def run():
    with ZipFile(DEST) as jar:
        assert [x for x in jar.namelist() if x.endswith(".class")] == [CLASS]
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_classes(root)
        # Résoudre la classe testée depuis le JAR, même si le source a changé.
        (root / CLASS).unlink()
        cp = os.pathsep.join((str(DEST), work))
        probe = root / "Probe.java"
        probe.write_text(PROBE)
        subprocess.run([*JAVAC, "-cp", cp, "-d", work, "-sourcepath", "", probe], check=True)
        for value in (None, "", "0", "1023", "-1024", "65536", "999999999999", "1234x", "1024", "25565", "65535"):
            env = {"PATH": os.defpath}
            if value is not None:
                env["COUCHCRAFT_LAN_PORT"] = value
            expected = value if value in ("1024", "25565", "65535") else "0"
            subprocess.run(["java", "-ea", "-cp", cp, "Probe", expected], env=env, check=True)
    print("OK · port LAN fixe, ouverture unique, monde déjà ouvert, conflit, configuration invalide")


if __name__ == "__main__":
    run()
