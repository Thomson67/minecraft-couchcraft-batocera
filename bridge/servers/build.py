"""Construire le raccourci Multijoueur hors ligne avec le JDK 21."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bridge.build import compile_sources

DEST = HERE.parents[1] / "couchcraft-servers.jar"
CONFIG = "couchcraft-servers.mixins.json"
PACKAGE = "fr.couchcraft.servers.mixin"
CLASS = PACKAGE.replace(".", "/") + "/OpenServers.class"

# Doubles de compilation pour le test hors jeu, exclus du JAR.
STUBS = {
    "org.spongepowered.asm.mixin.Mixin": "@interface Mixin { Class<?>[] value(); boolean remap(); }",
    "org.spongepowered.asm.mixin.Unique": "@interface Unique {}",
    "org.spongepowered.asm.mixin.injection.At": "@interface At { String value(); }",
    "org.spongepowered.asm.mixin.injection.Inject": """@interface Inject {
        String[] method(); At[] at(); boolean remap(); int require();
    }""",
    "org.spongepowered.asm.mixin.injection.callback.CallbackInfo": "class CallbackInfo {}",
    "net.minecraft.client.Minecraft": """class Minecraft extends fr.couchcraft.servers.mixin.OpenServers {
        public net.minecraft.client.gui.Gui gui = new net.minecraft.client.gui.Gui();
        public net.minecraft.client.multiplayer.ClientLevel level;
        public boolean allowed = true;
        public boolean allowsMultiplayer() {return allowed;}
    }""",
    "net.minecraft.client.multiplayer.ClientLevel": "class ClientLevel {}",
    "net.minecraft.client.gui.Gui": """class Gui {
        public Object loading;
        public Object overlay() {return loading;}
        public net.minecraft.client.gui.screens.Screen current;
        public net.minecraft.client.gui.screens.Screen screen() {return current;}
    }""",
    "net.minecraft.client.gui.screens.Screen": """class Screen {
        public java.util.List<Object> children = new java.util.ArrayList<>();
        public java.util.List<Object> children() {return children;}
    }""",
    "net.minecraft.client.gui.screens.TitleScreen": "class TitleScreen extends Screen {}",
    "net.minecraft.network.chat.Component": "interface Component {Object getContents();}",
    "net.minecraft.network.chat.contents.TranslatableContents": "record TranslatableContents(String getKey) {}",
    "net.minecraft.client.input.InputWithModifiers": "interface InputWithModifiers {}",
    "net.minecraft.client.gui.components.Button": """class Button {
        public boolean active = true, visible = true;
        public int presses;
        public final String key;
        public Runnable action = () -> {};
        public Button(String key) {this.key = key;}
        public net.minecraft.network.chat.Component getMessage() {
            return () -> new net.minecraft.network.chat.contents.TranslatableContents(key);
        }
        public void onPress(Object ignored) {throw new AssertionError("Mauvaise surcharge");}
        public void onPress(net.minecraft.client.input.InputWithModifiers input) {
            assert input == null; presses++; action.run();
        }
    }""",
}


def build(dest=DEST):
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_sources(root, STUBS, [HERE / "OpenServers.java"])
        meta = {"schemaVersion": 1, "id": "couchcraft_servers", "version": "1.0.0+26.3",
                "name": "Couchcraft Servers", "environment": "client", "mixins": [CONFIG],
                "depends": {"fabricloader": ">=0.19.5", "minecraft": "26.3", "java": ">=25"}}
        mixin = {"required": False, "package": PACKAGE, "compatibilityLevel": "JAVA_25",
                 "client": ["OpenServers"], "injectors": {"defaultRequire": 0}}
        with ZipFile(dest, "w") as archive:
            archive.writestr(ZipInfo("fabric.mod.json"), json.dumps(meta))
            archive.writestr(ZipInfo(CONFIG), json.dumps(mixin))
            archive.writestr(ZipInfo(CLASS), (root / CLASS).read_bytes())


if __name__ == "__main__":
    build()
