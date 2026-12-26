"""Essai de la passerelle sans jeu, avec contrôle optionnel du JAR 2.6.28 fourni en argument."""
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import HERE, DEST, JAVAC, compile_classes


def check_signatures(jar):
    methods = {
        "Voicechat": ["java.nio.file.Path getVoicechatConfigFolder()", "ServerVoiceEvents SERVER;"],
        "voice.client.ClientManager": ["void onPublishServer(int)", "ClientPlayerStateManager getPlayerStateManager()"],
        "voice.client.ClientPlayerStateManager": ["boolean isMuted()", "void setMuted(boolean)"],
        "voice.client.MicrophoneProcessor": ["boolean " + name + "()" for name in
                                             ("isPttButtonDown", "isAnyTalkButtonDown", "shouldTransmitAudio", "isMuted")],
        "voice.server.ServerVoiceEvents": ["Server getServer()"],
        "voice.server.Server": ["int getPort()"],
        "api.VoicechatPlugin": ["registerEvents(de.maxhenkel.voicechat.api.events.EventRegistration)"],
        "api.events.EventRegistration": ["registerEvent(java.lang.Class<T>, java.util.function.Consumer<T>)"],
        "api.events.PlayerConnectedEvent": ["VoicechatConnection getConnection()"],
        "api.events.ServerEvent": ["VoicechatServerApi getVoicechat()"],
        "api.events.VoicechatServerStoppedEvent": ["extends de.maxhenkel.voicechat.api.events.ServerEvent"],
        "api.VoicechatServerApi": ["Group getGroup(java.util.UUID)", "Group$Builder groupBuilder()"],
        "api.VoicechatConnection": ["boolean isInGroup()", "void setGroup(de.maxhenkel.voicechat.api.Group)"],
        "api.Group": ["java.util.UUID getId()"],
        "api.Group$Builder": ["Group$Builder setName(java.lang.String)", "Group$Builder setPersistent(boolean)", "Group build()"],
    }
    for cls, expected in methods.items():
        listing = subprocess.check_output(["java", "-m", "jdk.jdeps/com.sun.tools.javap.Main", "-p",
                                           "-cp", jar, "de.maxhenkel.voicechat." + cls], text=True)
        for signature in expected:
            if signature not in listing:
                raise RuntimeError(f"{cls} · {signature}")
    print("OK · Simple Voice Chat")


def check_voxlink(jar):
    """Vérifier le relais du mod sans charger ni lancer son code."""
    registry = subprocess.check_output(["java", "-m", "jdk.jdeps/com.sun.tools.javap.Main", "-p", "-c",
                                       "-cp", jar, "icu.wuhui.voxlink.room.TransportBridgeRegistry"], text=True)
    method = registry.partition("static void startVoiceForwardBridge(")[2].partition("\n\n")[0]
    if ("ConnectionManager.startVoiceForwardBridge:" not in registry
            or not re.search(r"\bsipush\s+24454\b", method)
            or 'UdpForwardBridge."<init>"' not in method):
        raise RuntimeError("Relais UDP 24454 de VoxLink à vérifier")
    print("OK · VoxLink UDP 24454")


def run():
    with ZipFile(DEST) as jar:
        for name in jar.namelist():
            if name.endswith(".class") and not name.startswith("fr/couchcraft/voice/"):
                raise RuntimeError(name)
    with TemporaryDirectory() as work:
        root = Path(work)
        compile_classes(root)
        cp = os.pathsep.join((str(DEST), work))
        subprocess.run([*JAVAC, "-cp", cp, "-d", work, HERE / "VoiceProbe.java"], check=True)
        for case in ("lan", "online", "conflict"):
            folder = root / case
            (folder / "config").mkdir(parents=True)
            env = dict(PATH=os.defpath, COUCHCRAFT_VOICE_DIR=str(folder),
                       COUCHCRAFT_VOICE_CONFIG=str(folder / "config"), COUCHCRAFT_VOICE_LANG="fr")
            if case != "lan":
                env.update(COUCHCRAFT_VOICE_VOXLINK="1", COUCHCRAFT_VOICE_GROUP="1")
            subprocess.run(["java", "-ea", "-cp", cp, "fr.couchcraft.voice.mixin.VoiceProbe", case],
                           check=True, env=env)


if __name__ == "__main__":
    run()
    if len(sys.argv) > 1:
        check_signatures(Path(sys.argv[1]))
    if len(sys.argv) > 2:
        check_voxlink(Path(sys.argv[2]))
