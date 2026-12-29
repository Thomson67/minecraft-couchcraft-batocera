"""Construire le mod de reconnexion avec un JDK 21, sans téléchargement."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bridge.build import compile_sources

DEST = HERE.parents[1] / "couchcraft-reconnect.jar"
CONFIG = "couchcraft-reconnect.mixins.json"
PACKAGE = "fr.couchcraft.reconnect"
CLASSES = ("fr/couchcraft/reconnect/Reconnect.class", "fr/couchcraft/reconnect/mixin/PadRefresh.class")
SOURCES = [HERE / "Reconnect.java", HERE / "PadRefresh.java"]

# Signatures communes à zortos293/Couchcraft v0.2.0 et Darknior/CouchcraftOmegaIris lab-v0.4.4.
# Les doubles SDL et Minecraft servent uniquement à la compilation et au contrôle hors jeu.
STUBS = {
    "org.spongepowered.asm.mixin.Mixin": "@interface Mixin { Class<?>[] value(); boolean remap(); }",
    "org.spongepowered.asm.mixin.Unique": "@interface Unique {}",
    "org.spongepowered.asm.mixin.injection.At": "@interface At { String value(); }",
    "org.spongepowered.asm.mixin.injection.Inject": """@interface Inject {
        String[] method(); At[] at(); boolean remap(); int require();
    }""",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfo": "class CallbackInfo {}",
    "net.minecraft.client.Minecraft": """class Minecraft {
        private static final Minecraft client = new Minecraft();
        public static Minecraft getInstance() {return client;}
        public net.minecraft.client.multiplayer.ClientLevel level;
    }""",
    "net.minecraft.client.multiplayer.ClientLevel": "class ClientLevel {}",
    "dev.couchcraft.input.Gamepads": """class Gamepads {
        public static final java.util.List<Gamepad> devices = new java.util.ArrayList<>();
        public static java.util.List<Gamepad> connected() {return new java.util.ArrayList<>(devices);}
    }""",
    "dev.couchcraft.input.Gamepad": """class Gamepad {
        private final String key, name;
        public boolean connected = true, start;
        public dev.couchcraft.context.PlayerContext player;
        public Gamepad(String id, String model) {key=id; name=model;}
        public String deviceKey() {return key;}
        public String name() {return name;}
        public boolean isConnected() {return connected;}
        public dev.couchcraft.context.PlayerContext owner() {return player;}
    }""",
    "dev.couchcraft.context.PlayerContext": """class PlayerContext {
        public boolean removed;
        public dev.couchcraft.input.Gamepad pad;
        public boolean isRemoved() {return removed;}
    }""",
    "dev.couchcraft.context.Couch": """class Couch {
        public static final java.util.List<PlayerContext> views = new java.util.ArrayList<>();
        public static java.util.List<PlayerContext> contexts() {return java.util.Collections.unmodifiableList(views);}
        public static void attachPad(PlayerContext player, dev.couchcraft.input.Gamepad pad) {
            assert pad.owner() == null && pad.isConnected();
            assert views.contains(player) && !player.isRemoved();
            if (player.pad != null) player.pad.player = null;
            player.pad = pad;
            pad.player = player;
            pad.start = false;
        }
    }""",
}


def build(dest=DEST):
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_sources(root, STUBS, SOURCES)
        meta = {"schemaVersion": 1, "id": "couchcraft_reconnect", "version": "1.0.0+26.3",
                "name": "Couchcraft Reconnect", "environment": "client", "mixins": [CONFIG],
                "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25", "couchcraft": "*"}}
        mixin = {"required": False, "package": PACKAGE + ".mixin", "compatibilityLevel": "JAVA_25",
                 "client": ["PadRefresh"], "injectors": {"defaultRequire": 0}}
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
            archive.writestr(ZipInfo(CONFIG), json.dumps(mixin))
            for name in CLASSES:
                archive.writestr(ZipInfo(name), (root / name).read_bytes())


if __name__ == "__main__":
    build()
