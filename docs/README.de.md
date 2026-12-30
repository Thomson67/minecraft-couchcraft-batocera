# Minecraft Couchcraft für Batocera

[Français](../README.md) · [English](README.en.md) · **Deutsch** · [Español](README.es.md) · [Italiano](README.it.md)

Spiele **Minecraft Java 26.3** auf **Batocera x86-64** mit dem Controller, allein oder **mit bis zu vier Spielern im Splitscreen** auf einem PC. Der Launcher richtet Minecraft, Fabric und Couchcraft ein und funktioniert unabhängig von PartyDeck.

[Aktuelle stabile Version](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest) · [Ausführliche Anleitung](GUIDE.de.md) · [Fehlerbehebung](GUIDE.de.md#updates-und-fehlerbehebung)

## Installation und Updates

Schließe Minecraft, CLauncher und den Couchcraft-Launcher. Verbinde Batocera mit dem Internet und führe diesen Befehl per SSH auf dem Gerät aus.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

Aktualisiere die Spieleliste in EmulationStation und öffne **Ports → Minecraft**. Wenn du bisher `test/catalogue` genutzt hast, wechselst du mit diesem Befehl auf den stabilen Kanal. Deine Welten, gespeicherten Konten, Skins und Einstellungen bleiben erhalten.

Beim ersten Start ist das Menü auf Französisch. Wähle **PARAMÈTRES → Langue → Deutsch** für den Launcher, die Hilfe und Minecraft. Später kannst du die Sprache unter **EINSTELLUNGEN → Sprache** ändern.

## Gemeinsam an einem Bildschirm spielen

1. Wähle **SPIELEN** mit **A / ✕**. Beim ersten Start ist **Klassisches Minecraft** mit einem lokalen Profil vorausgewählt. Falls sich CLauncher öffnet, behalte **26.3** und **Fabric** bei und drücke **Start / Options**.
2. Wähle mit dem ersten Controller **Einzelspieler** und erstelle eine Welt oder lade einen Spielstand.
3. Sobald du in der Welt bist, drücken die anderen Spieler nacheinander **Start / Options** auf ihrem Controller und wählen ihr Profil. Der Bildschirm teilt sich automatisch auf.

Speichere und verlasse die Welt. Wähle anschließend im Minecraft-Menü **Spiel beenden**.

<p align="center"><img src="../interface/accueil.jpg" width="600" alt="Startmenü von Minecraft Couchcraft auf Batocera in französischer Sprache"></p>

## Spielmodus wählen

| Was möchtest du spielen? | So geht’s |
| --- | --- |
| [Eine Kampagne zu viert](GUIDE.de.md#ein-abenteuer-für-vier-spieler-auswählen) | **SPIELMODUS → 4er-Kampagnen**. Öffne mit **←** oder **F3** die Anleitung zur ausgewählten Kampagne. Dort findest du die Spielerzahl und die Voraussetzungen. |
| [Mit deinen Lieblingsmods](GUIDE.de.md#eigene-survival-welt) | **SPIELMODUS → Eigene Survival-Welt**. Wähle die gewünschten Aktivitäten aus. Jede Kombination hat ihre eigenen Welten. |
| [Im selben Netzwerk](GUIDE.de.md#lokales-netzwerk) | **EINSTELLUNGEN → Netzwerk**. Aktiviere auf dem Host **LAN automatisch öffnen** und wähle auf dem anderen PC **Als LAN-Gast starten**. |
| [Mit Freunden übers Internet](GUIDE.de.md#online-mit-voxlink) | **ONLINE → Online VoxLink**. Erstelle einen privaten Raum, öffne deine Welt unter **Einzelspieler** und gib deinen Freunden den Code aus dem Chat. Den Sprachchat richtest du unter [**EINSTELLUNGEN → Sprachchat**](GUIDE.de.md#sprachchat) ein. |
| [Auf einem Java-Server](GUIDE.de.md#online-microsoft) | **ONLINE → Online Microsoft**. Melde dich per QR-Code mit einem Konto an, das Zugriff auf Minecraft Java hat. Pro PC kann ein Spieler beitreten. |

Wähle für LAN und VoxLink auf allen PCs denselben Spielmodus und dieselben Mods. Lass lokale Profile nur bei Spielern zu, denen du vertraust. Ihre Spielernamen werden nicht überprüft.

## Dein Spiel anpassen

- Öffne unter [**EINSTELLUNGEN → Skins**](GUIDE.de.md#skins-auswählen) die Garderobe. Drücke **Y / △** oder **F7**, um für jeden Spieler [eine 3D-Figur auszuwählen](GUIDE.de.md#3d-figuren). Speichere mit **Start / Options**. 34 Modelle sind enthalten, 22 weitere kannst du mit **Wine Fox & Friends** hinzufügen. Die 3D-Modelle bleiben auf diesem PC.
- Unter [**EINSTELLUNGEN → Start und Grafik**](GUIDE.de.md#gemeinsame-grafik-für-alle-spielmodi) findest du Texturen, Shader und FPS-Einstellungen. Wähle **Spieleranimationen → Flüssig**, damit sich kompatible Figuren beim Gehen und beim Schwingen der Spitzhacke flüssiger bewegen.

Deine Welten und Spieldateien liegen unter `/userdata/saves/minecraft/`. Mit **F3** öffnest du die **HILFE**. Sie ist auch offline auf Deutsch verfügbar.

[Controller-Belegung](GUIDE.de.md#steuerung-mit-dem-controller) · [Microsoft-Konten](GUIDE.de.md#lokales-profil-oder-microsoft-konto) · [The Twilight Forest](GUIDE.de.md#the-twilight-forest) · [Urheber der 3D-Modelle (FR)](../modeles-3d/ysm/CREDITS.md)
