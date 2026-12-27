"""Recompiler avec python3 bridge/distance/build.py et un JDK 21+, hors ligne."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
DEST = HERE.parents[1] / "couchcraft-distance.jar"
ENTRY = "fr.couchcraft.distance.RenderDistance"
CLASS = ENTRY.replace(".", "/") + ".class"
JAVAC = ["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-encoding", "UTF-8",
         "-proc:none", "-source", "21", "-target", "21", "-g:none"]

# Signatures Fabric 26.3 et CouchcraftOmegaIris lab-v0.4.4. Les doubles restent hors du JAR.
STUBS = {
    "net.fabricmc.api.ClientModInitializer": "interface ClientModInitializer { void onInitializeClient(); }",
    "net.fabricmc.fabric.api.event.Event": "abstract class Event<T> { public abstract void register(T handler); }",
    "net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents": """class ClientTickEvents {
        public interface EndTick { void onEndTick(net.minecraft.client.Minecraft mc); }
        public static EndTick callback;
        public static final net.fabricmc.fabric.api.event.Event<EndTick> END_CLIENT_TICK =
            new net.fabricmc.fabric.api.event.Event<>() {
                public void register(EndTick action) {callback = action;}
            };
    }""",
    "net.minecraft.client.Minecraft": """class Minecraft {
        public Options options = new Options();
        public net.minecraft.client.player.LocalPlayer player;
        public net.minecraft.client.multiplayer.ClientLevel level;
    }""",
    "net.minecraft.client.player.LocalPlayer": "class LocalPlayer {}",
    "net.minecraft.client.multiplayer.ClientLevel": "class ClientLevel {}",
    "net.minecraft.client.Options": """class Options {
        public int reads, broadcasts;
        public OptionInstance<Integer> distance = new OptionInstance<>();
        public OptionInstance<Integer> renderDistance() {reads++; return distance;}
        public void broadcastOptions() {broadcasts++;}
    }""",
    "net.minecraft.client.OptionInstance": """class OptionInstance<T> {
        public T value;
        public int writes;
        public T get() {return value;}
        public void set(T value) {writes++; this.value = value;}
    }""",
    "dev.couchcraft.context.Couch": """class Couch {
        public static int players;
        public static boolean guest;
        public static boolean ready() {return players > 0;}
        public static boolean isGuestActive() {return guest;}
        public static boolean isSplit() {return players > 1;}
    }""",
}


def compile_classes(root):
    sources = [HERE / "RenderDistance.java"]
    for name, signature in STUBS.items():
        package, _, cls = name.rpartition(".")
        path = root / (cls + ".java")
        path.write_text(f"package {package}; public {signature}\n")
        sources.append(path)
    subprocess.run([*JAVAC, "-d", root, *sources], check=True)


def build(dest=DEST):
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_classes(root)
        meta = {"schemaVersion": 1, "id": "couchcraft_distance", "version": "1.0.0+26.3", "environment": "client",
                "name": "Couchcraft Distance", "entrypoints": {"client": [ENTRY]},
                "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25", "fabric-api": "*"}}
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
            archive.writestr(ZipInfo(CLASS), (root / CLASS).read_bytes())


if __name__ == "__main__":
    build()
