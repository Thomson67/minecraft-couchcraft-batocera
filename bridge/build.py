"""Recompiler avec python3 bridge/build.py et un JDK 21+. Aucun fichier de jeu requis."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
MOD = "couchcraft-online"
CLASS = "fr/couchcraft/online/OnlineWorld.class"
# Signatures publiques strictement nécessaires à la compilation. Seule OnlineWorld va dans le JAR.
STUBS = {
    "net.minecraft.client.Minecraft": """class Minecraft {
        public net.minecraft.client.player.LocalPlayer player;
        public net.minecraft.client.server.IntegratedServer getSingleplayerServer() {return null;}
        public net.minecraft.client.multiplayer.ClientPacketListener getConnection() {return null;}
    }""",
    "net.minecraft.client.multiplayer.ClientPacketListener": "class ClientPacketListener {}",
    "net.minecraft.client.server.IntegratedServer": """class IntegratedServer {
        public boolean isPublished() {return false;}
        public int getPort() {return 0;}
    }""",
    "net.minecraft.client.player.LocalPlayer": """class LocalPlayer {
        public void sendSystemMessage(net.minecraft.network.chat.Component message) {}
    }""",
    "net.minecraft.network.chat.Component": """interface Component {
        static MutableComponent literal(String message) {return null;}
    }""",
    "net.minecraft.network.chat.MutableComponent": "class MutableComponent implements Component {}",
    "org.spongepowered.asm.mixin.Mixin": "@interface Mixin { Class<?>[] value(); }",
    "org.spongepowered.asm.mixin.Unique": "@interface Unique {}",
    "org.spongepowered.asm.mixin.injection.At": "@interface At { String value(); }",
    "org.spongepowered.asm.mixin.injection.Inject": "@interface Inject { String[] method(); At[] at(); }",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfo": "class CallbackInfo {}",
}


def build(dest, compiler=("java", "-m", "jdk.compiler/com.sun.tools.javac.Main")):
    with TemporaryDirectory() as work:
        root = Path(work)
        sources = [HERE / "OnlineWorld.java"]
        for name, signature in STUBS.items():
            package, _, cls = name.rpartition(".")
            path = root / (cls + ".java")
            retention = ("@java.lang.annotation.Retention(java.lang.annotation.RetentionPolicy.RUNTIME) "
                         if "@interface" in signature and cls != "Mixin" else "")
            path.write_text(f"package {package}; {retention}public {signature}\n")
            sources.append(path)
        subprocess.run([*compiler, "-proc:none", "-source", "21", "-target", "21", "-g:none", "-d", root, *sources], check=True)
        meta = {"schemaVersion": 1, "id": "couchcraft_online", "version": "1.0.0", "environment": "client",
                "name": "Couchcraft Online", "mixins": [MOD + ".mixins.json"],
                "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25"}}
        mixin = {"required": True, "package": "fr.couchcraft.online", "compatibilityLevel": "JAVA_25",
                 "client": ["OnlineWorld"], "injectors": {"defaultRequire": 1}}
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
            archive.writestr(ZipInfo(MOD + ".mixins.json"), json.dumps(mixin))
            archive.writestr(ZipInfo(CLASS), (root / CLASS).read_bytes())


if __name__ == "__main__":
    build(HERE.parent / (MOD + ".jar"))
