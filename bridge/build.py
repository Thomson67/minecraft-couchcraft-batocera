"""Recompiler avec python3 bridge/build.py et un JDK 21+. Aucun fichier de jeu requis."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
MOD = "couchcraft-online"
CLASSES = ("fr/couchcraft/online/OnlineWorld.class", "fr/couchcraft/online/mixin/HostBridgeStart.class")
# Seules les signatures publiques utilisées par le pont sont nécessaires.
# Les classes de substitution ne sont jamais incluses dans le JAR installé.
STUBS = {
    "org.spongepowered.asm.mixin.Mixin": "@interface Mixin { Class<?>[] value(); boolean remap(); }",
    "org.spongepowered.asm.mixin.injection.At": "@interface At { String value(); }",
    "org.spongepowered.asm.mixin.injection.Inject": """@interface Inject {
        String[] method(); At[] at(); boolean cancellable() default false;
    }""",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfo": "class CallbackInfo { public void cancel() {} }",
    "icu.wuhui.voxlink.network.P2PBridge": """class P2PBridge {
        public static boolean isRunning() {return false;}
        public static int getHostPort() {return -1;}
    }""",
    "net.fabricmc.api.ClientModInitializer": "interface ClientModInitializer { void onInitializeClient(); }",
    "net.fabricmc.fabric.api.event.Event": "abstract class Event<T> { public abstract void register(T handler); }",
    "net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents": """class ClientTickEvents {
        public interface EndTick { void onEndTick(net.minecraft.client.Minecraft mc); }
        public static net.fabricmc.fabric.api.event.Event<EndTick> END_CLIENT_TICK;
    }""",
    "net.minecraft.client.Minecraft": """class Minecraft {
        public net.minecraft.client.player.LocalPlayer player;
        public net.minecraft.client.gui.Gui gui;
        public net.minecraft.client.server.IntegratedServer getSingleplayerServer() {return null;}
        public net.minecraft.client.multiplayer.ClientPacketListener getConnection() {return null;}
    }""",
    "net.minecraft.client.gui.Gui": """class Gui {
        public net.minecraft.client.gui.screens.Screen screen() {return null;}
        public void setScreen(net.minecraft.client.gui.screens.Screen value) {}
    }""",
    "net.minecraft.client.gui.screens.Screen": "class Screen {}",
    "net.minecraft.client.gui.screens.TitleScreen": "class TitleScreen extends Screen {}",
    "net.minecraft.client.gui.screens.DisconnectedScreen": "class DisconnectedScreen extends Screen {}",
    "net.minecraft.client.multiplayer.ClientPacketListener": "class ClientPacketListener {}",
    "net.minecraft.client.server.IntegratedServer": """class IntegratedServer {
        public boolean isPublished() {return false;}
        public boolean usesAuthentication() {return true;}
        public void setUsesAuthentication(boolean value) {}
        public int getPort() {return 0;}
    }""",
    "net.minecraft.client.player.LocalPlayer": """class LocalPlayer {
        public void sendSystemMessage(net.minecraft.network.chat.Component message) {}
    }""",
    "net.minecraft.network.chat.Component": """interface Component {
        static MutableComponent literal(String message) {return null;}
    }""",
    "net.minecraft.network.chat.MutableComponent": "class MutableComponent implements Component {}",
    "icu.wuhui.voxlink.VoxLinkMod": """class VoxLinkMod {
        public static icu.wuhui.voxlink.room.RoomManager getRoomManager() {return null;}
        public static icu.wuhui.voxlink.config.VoxLinkConfig getConfig() {return null;}
    }""",
    "icu.wuhui.voxlink.config.VoxLinkConfig": """class VoxLinkConfig {
        public boolean isOfflineMode() {return true;}
    }""",
    "icu.wuhui.voxlink.room.RoomInfo": """class RoomInfo {
        public String getCode() {return null;}
        public String getName() {return null;}
        public boolean isHost() {return false;}
        public int getHostPort() {return -1;}
        public boolean isVisible() {return false;}
        public boolean hasPassword() {return false;}
    }""",
    "icu.wuhui.voxlink.room.RoomManager": """class RoomManager {
        public RoomInfo getCurrentRoom() {return null;}
        public java.util.concurrent.CompletableFuture<RoomInfo> createRoom(
            String name, String password, int limit, int port, boolean visible, String policy, String category) {return null;}
        public void leaveRoom(String detail) {}
    }""",
    "icu.wuhui.voxlink.ui.AttemptingJoinScreen": """class AttemptingJoinScreen extends net.minecraft.client.gui.screens.Screen {
        public AttemptingJoinScreen(net.minecraft.client.gui.screens.Screen parent, String code, String password) {}
        public void onClose() {}
    }""",
}


def compile_sources(root, stubs, sources, compiler=("java", "-m", "jdk.compiler/com.sun.tools.javac.Main")):
    files = list(sources)
    for name, signature in stubs.items():
        package, _, cls = name.rpartition(".")
        path = root / (cls + ".java")
        retention = ("@java.lang.annotation.Retention(java.lang.annotation.RetentionPolicy.RUNTIME) "
                     if "@interface" in signature and cls != "Mixin" else "")
        path.write_text(f"package {package}; {retention}public {signature}\n")
        files.append(path)
    subprocess.run([*compiler, "-proc:none", "-source", "21", "-target", "21", "-g:none", "-d", root, *files], check=True)


def build(dest, compiler=("java", "-m", "jdk.compiler/com.sun.tools.javac.Main")):
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_sources(root, STUBS, [HERE / "OnlineWorld.java", HERE / "HostBridgeStart.java"], compiler)
        meta = {"schemaVersion": 1, "id": "couchcraft_online", "version": "2.1.0", "environment": "client",
                "mixins": [MOD + ".mixins.json"],
                "name": "Couchcraft Online", "entrypoints": {"client": ["fr.couchcraft.online.OnlineWorld"]},
                "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25",
                            "fabric-api": "*", "voxlink": "=1.2.4-26.3"}}
        mixin = {"required": True, "package": "fr.couchcraft.online.mixin", "compatibilityLevel": "JAVA_25",
                 "client": ["HostBridgeStart"], "injectors": {"defaultRequire": 1}}
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
            archive.writestr(ZipInfo(MOD + ".mixins.json"), json.dumps(mixin))
            for name in CLASSES:
                archive.writestr(ZipInfo(name), (root / name).read_bytes())


if __name__ == "__main__":
    build(HERE.parent / (MOD + ".jar"))
