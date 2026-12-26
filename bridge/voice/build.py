"""Recompiler avec python3 bridge/voice/build.py et un JDK 21+. Aucun téléchargement."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo
import json
import subprocess

HERE = Path(__file__).resolve().parent
DEST = HERE.parents[1] / "couchcraft-voice.jar"
JAVAC = ["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-proc:none",
         "-source", "21", "-target", "21", "-encoding", "UTF-8", "-g:none"]
MOD = "couchcraft-voice"
MIXINS = ["VoiceConfig", "VoicePort", "VoicePad", "VoiceMic"]
# Interfaces de compilation et doubles pour les essais hors jeu. Seules les classes
# fr.couchcraft.voice sont placées dans le livrable.
STUBS = {
    "net.minecraft.client.Minecraft": """class Minecraft {
        private static final Minecraft mc = new Minecraft();
        public static Minecraft getInstance(){return mc;}
        public net.minecraft.client.player.LocalPlayer player = new net.minecraft.client.player.LocalPlayer();
        public void execute(Runnable job){ job.run(); }
    }""",
    "net.minecraft.client.player.LocalPlayer": """class LocalPlayer {
        public String message;
        public void sendSystemMessage(net.minecraft.network.chat.Component msg) {message=msg.toString();}
    }""",
    "net.minecraft.network.chat.Component": """interface Component {
        static MutableComponent literal(String message){return new MutableComponent(message);}
    }""",
    "net.minecraft.network.chat.MutableComponent": """record MutableComponent(String text) implements Component {
        public String toString(){return text;}
    }""",
    "org.spongepowered.asm.mixin.Mixin": "@interface Mixin { Class<?>[] value(); boolean remap(); }",
    "org.spongepowered.asm.mixin.Shadow": "@interface Shadow {}",
    "org.spongepowered.asm.mixin.injection.At": "@interface At { String value(); }",
    "org.spongepowered.asm.mixin.injection.Inject": """@interface Inject {
        String[] method(); At[] at(); boolean cancellable() default false;
    }""",
    "org.spongepowered.asm.mixin.injection.ModifyVariable": """@interface ModifyVariable {
        String[] method(); At[] at(); boolean argsOnly(); int index();
    }""",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfo": "class CallbackInfo {}",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable": """class CallbackInfoReturnable<T> {
        public T value;
        public void setReturnValue(T v) {value = v;}
    }""",
}

VOICE = {
    "Voicechat": """class Voicechat {
        public static de.maxhenkel.voicechat.voice.server.ServerVoiceEvents SERVER =
            new de.maxhenkel.voicechat.voice.server.ServerVoiceEvents();
    }""",
    "voice.server.ServerVoiceEvents": """class ServerVoiceEvents {
        public Server server = new Server(); public Server getServer(){return server;}
    }""",
    "voice.server.Server": "class Server { public int port; public int getPort(){return port;} }",
    "voice.client.ClientManager": """class ClientManager {
        static final ClientPlayerStateManager state = new ClientPlayerStateManager();
        public static ClientPlayerStateManager getPlayerStateManager(){return state;}
    }""",
    "voice.client.ClientPlayerStateManager": """class ClientPlayerStateManager {
        private boolean muted;
        public boolean isMuted(){return muted;}
        public void setMuted(boolean value){muted=value;}
    }""",
    "voice.client.MicrophoneProcessor": "abstract class MicrophoneProcessor {}",
    "api.VoicechatConnection": "interface VoicechatConnection { boolean isInGroup(); void setGroup(Group g); }",
    "api.VoicechatPlugin": """interface VoicechatPlugin {
        String getPluginId(); void registerEvents(de.maxhenkel.voicechat.api.events.EventRegistration e);
    }""",
    "api.Group": """interface Group {
        java.util.UUID getId();
        interface Builder { Builder setName(String name); Builder setPersistent(boolean value); Group build(); }
    }""",
    "api.VoicechatServerApi": """interface VoicechatServerApi {
        Group getGroup(java.util.UUID id); Group.Builder groupBuilder();
    }""",
    "api.events.EventRegistration": """interface EventRegistration {
        <T> void registerEvent(Class<T> event, java.util.function.Consumer<T> consumer);
    }""",
    "api.events.PlayerConnectedEvent": """interface PlayerConnectedEvent {
        de.maxhenkel.voicechat.api.VoicechatConnection getConnection();
        de.maxhenkel.voicechat.api.VoicechatServerApi getVoicechat();
    }""",
    "api.events.VoicechatServerStoppedEvent": "interface VoicechatServerStoppedEvent {}",
}


def compile_classes(root):
    sources = [HERE / name for name in ("VoiceControls.java", "VoiceGroup.java", "VoiceMixins.java")]
    signatures = {**STUBS, **{"de.maxhenkel.voicechat." + n: v for n, v in VOICE.items()}}
    for name, signature in signatures.items():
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
        meta = {"schemaVersion": 1, "id": "couchcraft_voice", "version": "1.0.0", "environment": "client",
                "name": "Couchcraft Voice", "mixins": [MOD + ".mixins.json"],
                "entrypoints": {"voicechat": ["fr.couchcraft.voice.VoiceGroup"]},
                "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25",
                            "voicechat": "2.6.28+26.3"}}
        mixin = {"required": True, "package": "fr.couchcraft.voice.mixin", "compatibilityLevel": "JAVA_25",
                 "client": MIXINS, "injectors": {"defaultRequire": 1}}
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
            archive.writestr(ZipInfo(MOD + ".mixins.json"), json.dumps(mixin))
            for path in sorted((root / "fr/couchcraft/voice").rglob("*.class")):
                archive.writestr(ZipInfo(path.relative_to(root).as_posix()), path.read_bytes())


if __name__ == "__main__":
    build()
