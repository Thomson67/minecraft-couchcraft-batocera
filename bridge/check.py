"""Tester le pont livré sur Linux avec un JDK 21+, sans connexion ni installation du jeu."""
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from build import HERE, MOD, STUBS, build, compile_sources


def fixtures():
    stubs = STUBS.copy()

    def change(cls, old, new):
        key = next(k for k in stubs if k.endswith("." + cls))
        assert old in stubs[key]
        stubs[key] = stubs[key].replace(old, new, 1)

    change("CallbackInfo", "void cancel() {}", "boolean cancelled; public void cancel() {cancelled=true;}")
    stubs["icu.wuhui.voxlink.network.P2PBridge"] = """class P2PBridge {
        public static volatile boolean running;
        public static volatile int port = -1;
        public static final java.util.concurrent.CountDownLatch checked = new java.util.concurrent.CountDownLatch(1);
        public static final java.util.concurrent.CountDownLatch portRead = new java.util.concurrent.CountDownLatch(1);
        public static boolean isRunning() {boolean value = running; checked.countDown(); return value;}
        public static int getHostPort() {int value = port; portRead.countDown(); return value;}
    }"""
    change("ClientTickEvents", "END_CLIENT_TICK;", """END_CLIENT_TICK =
        new net.fabricmc.fabric.api.event.Event<>() {
            public void register(EndTick action) {registered=action;}
        };
        public static EndTick registered;""")
    change("Minecraft", "Gui gui;", """Gui gui=new net.minecraft.client.gui.Gui();
        public net.minecraft.client.server.IntegratedServer server;""")
    change("Minecraft", "return null;", "return server;")
    change("Minecraft", "return null;", "return player==null?null:new net.minecraft.client.multiplayer.ClientPacketListener();")
    change("IntegratedServer", "return false;", "return published;")
    change("IntegratedServer", "return 0;}", "return port;} public int port; public boolean published;")
    change("IntegratedServer", "return true;}", "return verified;} public boolean verified=true; public int changes;")
    change("IntegratedServer", "boolean value) {}", "boolean value) {verified=value;changes++;}")
    change("Gui", "return null;", "return current;")
    change("Gui", "value) {}", "value) {current=value;} private net.minecraft.client.gui.screens.Screen current;")
    change("DisconnectedScreen", "{}", """{public DisconnectedScreen(Screen parent,
        net.minecraft.network.chat.Component title, net.minecraft.network.chat.Component reason) {}}""")
    change("LocalPlayer", "message) {}", """message) {messages.add(message.toString());}
        public java.util.List<String> messages=new java.util.ArrayList<>();""")
    change("Component", "return null;", "return new MutableComponent(message);")
    change("MutableComponent", "{}", """{private String text;
        MutableComponent(String t){text=t;} public String toString(){return text;}}""")
    change("VoxLinkMod", "return null;}", """return rooms;}
        static final icu.wuhui.voxlink.room.RoomManager rooms=new icu.wuhui.voxlink.room.RoomManager();""")
    change("VoxLinkMod", "return null;}", """return config;}
        static final icu.wuhui.voxlink.config.VoxLinkConfig config=new icu.wuhui.voxlink.config.VoxLinkConfig();""")
    change("VoxLinkConfig", "return true;}", "return local;} public boolean local=true;")
    change("RoomInfo", "return null;", 'return "ABCD23";')
    change("RoomInfo", "return null;}", 'return name;} public String name="FABCDEFG Demo";')
    change("RoomInfo", "hasPassword() {return false;}", "hasPassword() {return password;} public boolean password=true;")
    change("RoomInfo", "isHost() {return false;}", "isHost() {return host;} public boolean host;")
    change("RoomInfo", "isVisible() {return false;}", "isVisible() {return visible;} public boolean visible;")
    change("RoomInfo", "getHostPort() {return -1;}", "getHostPort() {return port;} public int port=25565;")
    change("RoomManager", "return null;}", """return room;}
        public RoomInfo room;
        public int limit, port, calls, leaves;
        public String policy, name, password;
        public boolean visible;
        public java.util.concurrent.CompletableFuture<RoomInfo> result=new java.util.concurrent.CompletableFuture<>();""")
    change("RoomManager", "return null;", """this.limit=limit;this.port=port;this.visible=visible;
        this.policy=policy;this.name=name;this.password=password;calls++;return result;""")
    change("RoomManager", "detail) {}", "detail) {room=null;leaves++;}")
    change("AttemptingJoinScreen", "password) {}", """password) {
        this.parent=parent;this.code=code;this.password=password;}
        public String code,password; public boolean closed;
        public net.minecraft.client.gui.screens.Screen parent;
        public static net.minecraft.client.Minecraft mc;""")
    change("AttemptingJoinScreen", "onClose() {}", "onClose() {closed=true;mc.gui.setScreen(parent);}")
    return stubs


def test():
    jar = HERE.parent / (MOD + ".jar")
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        build(root / "rebuilt.jar")
        with ZipFile(jar) as archive, ZipFile(root / "rebuilt.jar") as rebuilt:
            assert archive.namelist() == rebuilt.namelist()
            assert all(archive.read(k) == rebuilt.read(k) for k in archive.namelist()), "Recompiler le pont avec le JDK 21"
        compile_sources(root, fixtures(), [])
        cp = os.pathsep.join(map(str, (jar, root)))
        subprocess.run(["java", "-m", "jdk.compiler/com.sun.tools.javac.Main", "-proc:none", "-cp", cp,
                        "-sourcepath", "", "-d", root, HERE / "OnlineProbe.java", HERE / "HostBridgeProbe.java"], check=True)
        subprocess.run(["java", "-ea", "-cp", cp, "HostBridgeProbe"], check=True, timeout=12)
        for mode in ("private", "public", "late", "replaced", "error", "invalid", "guest", "guest-cancel", "guest-mismatch",
                     "local-private", "local-public", "local-no-password", "local-denied", "local-late",
                     "local-error", "local-wrong-port", "local-hidden", "local-closed", "local-replaced",
                     "local-preexisting", "local-visibility", "local-password", "local-revoked", "local-world",
                     "local-reset", "local-wrong-owner", "invalid-guest", "invalid-scope"):
            (root / "joined").unlink(missing_ok=True)
            row = ["host", "FABCDEFG Demo", "4", "0", "One time"]
            if mode.startswith("guest") or mode == "invalid-guest":
                row = ["join", "ABCD23", "0", "0", "One time"]
            elif mode in ("public", "local-public", "invalid"):
                row[3] = "1"
                if mode != "invalid":
                    row[4] = ""
            elif mode == "local-no-password":
                row[4] = ""
            row += ["FABCDEFG ", "Code", "closed", "failure", "mismatch"]
            if mode.startswith(("local-", "invalid-")):
                scope = "local-public" if mode in ("local-public", "invalid-scope") else "local-private"
                row += [scope, "blocked", "local"]
            data = "\n".join(row) + "\n"
            read, write = os.pipe()
            with os.fdopen(read) as reader:
                with os.fdopen(write, "w") as writer:
                    writer.write(data)
                env = dict(os.environ, COUCHCRAFT_ONLINE_FD=str(reader.fileno()), COUCHCRAFT_ONLINE_DIR=work)
                subprocess.run(["java", "-ea", "-cp", cp, "OnlineProbe", mode], check=True,
                               env=env, pass_fds=(read,), timeout=15)
            print("OK", mode)


def signatures(voxlink, fabric):
    """Lire les signatures des API et la cible du mixin sans charger les classes des mods."""
    methods = {
        "icu.wuhui.voxlink.VoxLinkMod": ["static icu.wuhui.voxlink.room.RoomManager getRoomManager()",
                                         "static icu.wuhui.voxlink.config.VoxLinkConfig getConfig()"],
        "icu.wuhui.voxlink.config.VoxLinkConfig": ["public boolean isOfflineMode()"],
        "icu.wuhui.voxlink.network.P2PBridge": [
            "public static boolean isRunning()", "public static int getHostPort()",
            "private static void acceptHostConnections(java.net.ServerSocket, int)"],
        "icu.wuhui.voxlink.room.RoomManager": [
            "icu.wuhui.voxlink.room.RoomInfo getCurrentRoom()",
            "java.util.concurrent.CompletableFuture<icu.wuhui.voxlink.room.RoomInfo> "
            "createRoom(java.lang.String, java.lang.String, int, int, boolean, java.lang.String, java.lang.String)",
            "void leaveRoom(java.lang.String)"],
        "icu.wuhui.voxlink.room.RoomInfo": ["java.lang.String getName()", "java.lang.String getCode()",
                                             "boolean isHost()", "boolean hasPassword()", "boolean isVisible()",
                                             "int getHostPort()"],
        "icu.wuhui.voxlink.ui.AttemptingJoinScreen": [
            "AttemptingJoinScreen(net.minecraft.client.gui.screens.Screen, java.lang.String, java.lang.String)", "void onClose()"],
        "net.fabricmc.fabric.api.event.Event": ["void register(T)"],
        "net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents": ["ClientTickEvents$EndTick> END_CLIENT_TICK;"],
        "net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents$EndTick": [
            "void onEndTick(net.minecraft.client.Minecraft)"],
    }
    with tempfile.TemporaryDirectory() as work, ZipFile(fabric) as api:
        paths = [voxlink]
        for module in ("fabric-api-base", "fabric-lifecycle-events-v1"):
            name = next(k for k in api.namelist() if Path(k).name.startswith(module + "-") and k.endswith(".jar"))
            dest = Path(work) / (module + ".jar")
            dest.write_bytes(api.read(name))
            paths.append(str(dest))
        text = subprocess.check_output(["java", "-m", "jdk.jdeps/com.sun.tools.javap.Main", "-p",
                                        "-cp", os.pathsep.join(paths), *methods], text=True)
        for cls, required in methods.items():
            group = re.search(r"^public .*?\b(?:class|interface) " + re.escape(cls) + r"(?=[ <])[^\n]*\n([^}]+)", text, re.M)
            if not group:
                raise RuntimeError(cls)
            body = group[1]
            for item in required:
                if item not in body:
                    raise RuntimeError(f"{cls} · {item}")
    print("OK · VoxLink et Fabric API")


if __name__ == "__main__":
    if len(sys.argv) not in (1, 3):
        raise SystemExit("python3 bridge/check.py [voxlink.jar fabric-api.jar]")
    test()
    if len(sys.argv) == 3:
        signatures(*sys.argv[1:])
