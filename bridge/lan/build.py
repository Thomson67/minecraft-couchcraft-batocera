"""Recompiler avec python3 bridge/lan/build.py et un JDK 21+. Aucun téléchargement."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
MOD = "couchcraft-lan-fixed"
DEST = HERE.parents[1] / (MOD + ".jar")
CLASS = "fr/couchcraft/lan/FixedLan.class"
JAVAC = ["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-encoding", "UTF-8",
         "-proc:none", "-source", "21", "-target", "21", "-g:none"]
# Déclarations minimales et doubles locaux pour check.py. Seule FixedLan est distribuée.
STUBS = {
    "net.minecraft.client.Minecraft": """class Minecraft extends fr.couchcraft.lan.FixedLan {
        public net.minecraft.client.player.LocalPlayer player;
        public net.minecraft.client.multiplayer.ClientLevel level;
        public net.minecraft.client.server.IntegratedServer server;
        public net.minecraft.client.multiplayer.ClientPacketListener connection;
        public net.minecraft.client.server.IntegratedServer getSingleplayerServer() {return server;}
        public net.minecraft.client.multiplayer.ClientPacketListener getConnection() {return connection;}
    }""",
    "net.minecraft.client.multiplayer.ClientPacketListener": "class ClientPacketListener {}",
    "net.minecraft.client.multiplayer.ClientLevel": "class ClientLevel {}",
    "net.minecraft.server.MinecraftServer": "class MinecraftServer {public enum MultiplayerScope {LAN}}",
    "net.minecraft.client.server.IntegratedServer": """class IntegratedServer {
        public int attempts, port;
        public boolean published, busy;
        public boolean isPublished() {return published;}
        public boolean publishServer(net.minecraft.server.MinecraftServer.MultiplayerScope scope, int port) {
            if (scope == null) throw new AssertionError();
            this.port = port;
            attempts++;
            return published = !busy;
        }
    }""",
    "net.minecraft.client.player.LocalPlayer": """class LocalPlayer {
        public int messages;
        public net.minecraft.network.chat.Component last;
        public void sendSystemMessage(net.minecraft.network.chat.Component message) {last = message; messages++;}
    }""",
    "net.minecraft.network.chat.Component": """interface Component {
        static MutableComponent translatable(String key, Object... args) {return new MutableComponent(key, args);}
        static MutableComponent translatable(String key) {return new MutableComponent(key, new Object[0]);}
    }""",
    "net.minecraft.network.chat.MutableComponent": "record MutableComponent(String key, Object[] args) implements Component {}",
    "org.spongepowered.asm.mixin.Mixin": "@interface Mixin {Class<?>[] value();}",
    "org.spongepowered.asm.mixin.Unique": "@interface Unique {}",
    "org.spongepowered.asm.mixin.injection.At": "@interface At {String value();}",
    "org.spongepowered.asm.mixin.injection.Inject": "@interface Inject {String[] method(); At[] at();}",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfo": "class CallbackInfo {}",
}


def compile_classes(root):
    sources = [HERE / "FixedLan.java"]
    for name, signature in STUBS.items():
        package, _, cls = name.rpartition(".")
        path = root / (cls + ".java")
        retention = ("@java.lang.annotation.Retention(java.lang.annotation.RetentionPolicy.RUNTIME) "
                     if "@interface" in signature and cls != "Mixin" else "")
        path.write_text(f"package {package}; {retention}public {signature}\n")
        sources.append(path)
    subprocess.run([*JAVAC, "-d", root, *sources], check=True)


def build(dest=DEST):
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_classes(root)
        meta = {"schemaVersion": 1, "id": "couchcraft_lan_auto", "version": "1.0.1+26.3", "environment": "client",
                "name": "Couchcraft LAN (fixed port)", "mixins": [MOD + ".mixins.json"],
                "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25"}}
        mixin = {"required": True, "package": "fr.couchcraft.lan", "compatibilityLevel": "JAVA_25",
                 "client": ["FixedLan"], "injectors": {"defaultRequire": 1}}
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
            archive.writestr(ZipInfo(MOD + ".mixins.json"), json.dumps(mixin))
            archive.writestr(ZipInfo(CLASS), (root / CLASS).read_bytes())


if __name__ == "__main__":
    build()
