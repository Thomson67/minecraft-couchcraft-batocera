# Vollständige Anleitung zu Minecraft Couchcraft für Batocera

[Zurück zur Projektseite](README.de.md) · [Français](../GUIDE.md) · [English](GUIDE.en.md) · **Deutsch** · [Español](GUIDE.es.md) · [Italiano](GUIDE.it.md)

| Was möchtest du tun? | Direkt zum Thema |
| --- | --- |
| Loslegen | [Installation](#stabile-version-installieren-oder-aktualisieren) · [Erste Partie](#erste-partie) · [Steuerung](#steuerung-mit-dem-controller) · [Sprache](#sprache-ändern) |
| Zusammenspielen | [Splitscreen](#splitscreen-und-lan) · [LAN](#lokales-netzwerk) · [VoxLink](#online-mit-voxlink) · [Java-Server](#online-microsoft) · [Sprachchat](#sprachchat) |
| Ein Abenteuer wählen | [Eigene Survival-Welt](#eigene-survival-welt) · [Kampagnen für vier](#ein-abenteuer-für-vier-spieler-auswählen) · [The Twilight Forest](#the-twilight-forest) |
| Das Spiel anpassen | [Skins](#skins-auswählen) · [3D-Figuren](#3d-figuren) · [Grafik](#gemeinsame-grafik-für-alle-spielmodi) · [Texturen](#detaillierte-texturen) |
| Ein Problem lösen | [Microsoft-Anmeldung](#lokales-profil-oder-microsoft-konto) · [Spiel hängt beim Speichern](#spiel-hängt-beim-speichern-der-welt) · [Spieldateien](#welten-mods-und-pakete) · [Protokolle](#updates-und-fehlerbehebung) |

Eigenständiger Launcher für **Batocera x86-64**, Minecraft Java 26.3, Fabric und Couchcraft. Spiele mit dem Controller im Splitscreen, im LAN, in einem VoxLink-Raum oder mit einem Microsoft-Konto auf Java-Servern. [Neuerungen in v0.6.0 (FR)](../releases/v0.6.0.md) · [Anleitung zum Launcher](#katalog-und-splitscreen) Die Screenshots zeigen die französische Oberfläche.

**Neu in v0.6.0** · Öffne **Einstellungen → Skins** und drücke **Y / Dreieck** oder **F7**, um für jeden Spieler eine [3D-Figur auszuwählen](#3d-figuren). Die Garderobe enthält bei der Installation 34 Modelle. Wine Fox & Friends ergänzt 22 weitere. Für animierte Spitzhackenschläge wähle **Einstellungen → Start und Grafik → Spieleranimationen → Flüssig**.

Unter **SPIELMODUS** findest du [The Twilight Forest mit französischer Übersetzung](#the-twilight-forest). Du kannst eine Kampagne auch direkt mit deinem Wunschprofil starten, allein, im [LAN](#lokales-netzwerk) oder über [VoxLink](#online-mit-voxlink). Der Launcher nutzt vorhandene kompatible Dateien und ergänzt fehlende Minecraft- und Fabric-Dateien.

## Stabile Version installieren oder aktualisieren

Schließe Minecraft, CLauncher und das Menü des Ports. Führe diesen Befehl auf jedem Batocera-PC per SSH aus.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

**Wenn du `test/catalogue` verwendest**, wechselt dieser Befehl einmalig zum stabilen Kanal. Automatische Updates bleiben im gewählten Kanal. **Bei einer stabilen Version mit aktivierten Updates** kannst du auch die nächste automatische Prüfung abwarten. Welten, Profile, gespeicherte Konten, Skins und Einstellungen bleiben erhalten. Wenn du das Basisskript oder den Eintrag unter Ports angepasst hast, bricht die Installation ab, um deine Änderungen zu schützen.

Für die Installation und den Download fehlender Dateien brauchst du Internet. Der Katalog verwendet die Basis des Ports v0.2.0 oder installiert sie bei Bedarf. Aktualisiere die Spieleliste in EmulationStation, öffne **Ports → Minecraft** und wähle **SPIELEN**. Wenn sich CLauncher öffnet, behalte **26.3** und **Fabric** bei und drücke **Start / Options** oder klicke auf **Play**.

Du kannst [install.sh](https://github.com/Thomson67/minecraft-couchcraft-batocera/blob/main/install.sh) auch über die Batocera-Freigabe nach `/userdata` kopieren und per SSH `bash /userdata/install.sh` ausführen. Für die Installation aus einer einzelnen Python-Datei verwende das eigenständige Paket `install-minecraft-couchcraft.py` aus dem [Release](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest). Die gleichnamige Datei im Stammverzeichnis des Quellcodes enthält nur die Basis des Ports.

### Launcher-Updates

Wenn **Einstellungen → Automatische Updates** aktiviert ist, sucht der Port beim Öffnen des Menüs einmal täglich nach der neuesten Version seines Kanals. Jeder PC behält seinen Kanal. Vor dem Austausch des Launchers werden die Dateien anhand des Git-Manifests geprüft. Ist GitHub nicht erreichbar, bleibt die installierte Version verfügbar. Nach einem Fehler wartet der Port mindestens 15 Minuten. Eigene Änderungen am Launcher setzen automatische Updates aus. Welten, Konten, Skins und Einstellungen liegen außerhalb des ersetzten Ordners.

Für eine sofortige Prüfung schließe Spiel und Launcher und führe diesen Befehl per SSH aus. Das funktioniert auch bei deaktivierten automatischen Updates.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py mettre-a-jour
```

### Testversion installieren

Dieser optionale Kanal folgt den neuen Commits auf `test/catalogue`. Um kommende Funktionen auszuprobieren, schließe Spiel und Launcher und führe diesen Befehl aus.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/test/catalogue/install-catalogue.sh | bash
```

## Katalog und Splitscreen

Das Menü bietet fünf Sprachen. Alle Spielmodi nutzen dieselben Grafikeinstellungen und dieselbe Garderobe. Jeder Modus hat eigene Welten. Der Port verwendet Minecraft Java **26.3**, Fabric Loader **ab 0.19.5**, Couchcraft **0.2.x** und Temurin **25**. Er funktioniert unabhängig von PartyDeck.

Beim Start nutzt der Port kompatible Dateien aus **Klassisches Minecraft** oder einem anderen Modus. Fehlende Dateien für Minecraft Java 26.3 und Fabric lädt er von Mojang und Fabric herunter und prüft sie. Dafür brauchst du Internet. Beim Download werden keine Anmeldedaten übermittelt. Musik und Schallplatten bleiben lokal und sind vom Download ausgenommen. Jeder Eintrag behält seine Welten, Mods und Einstellungen.

### Hauptmenü

![Startbildschirm des Launchers auf einem 16:9-Bildschirm vor dem ersten Download](../interface/accueil.jpg)

Öffne **Ports → Minecraft**. Im Hauptmenü ist **SPIELEN** vorausgewählt. Beim ersten Mal schlägt der Launcher **Klassisches Minecraft** vor. Danach merkt er sich den zuletzt auf diesem PC gestarteten Modus, einschließlich deiner Aktivitäten in **Eigene Survival-Welt**. Ist er nicht mehr spielbar, wählt der Launcher wieder **Klassisches Minecraft**.

Du kannst die Einträge durchblättern oder einen auswählen, ohne den gespeicherten Modus zu ändern. Der Launcher merkt sich die neue Wahl beim Spielstart. Bei der Rückkehr zum Launcher öffnet sich keine Welt und kein Raum automatisch.

| Menü | Funktion |
| --- | --- |
| **SPIELEN** | Starte den aktiven Modus mit **A / Kreuz**, **Eingabe** oder **Start**. |
| **SPIELMODUS** | Hier findest du Klassisches Minecraft, Eigene Survival-Welt, Kampagnen und weitere Abenteuer. Jeder Modus behält seine Welten. |
| **ONLINE** | Öffne [Java-Server mit Microsoft](#online-microsoft) oder [VoxLink-Räume](#online-mit-voxlink) für den aktiven Modus. Mit **X / Quadrat / F5** wechselst du das Konto. |
| **EINSTELLUNGEN** | Öffne [**Konten**](#lokales-profil-oder-microsoft-konto), wähle die **Sprache**, passe **Start und Grafik** an, ordne unter **Skins** jedem Spielernamen ein Outfit zu, richte den [**Sprachchat**](#sprachchat) ein oder öffne [**Netzwerk**](#lokales-netzwerk) für LAN-Partien. |
| **HILFE** | Hier findest du Installationsanleitungen, Steuerung, Tipps zum Zusammenspielen und Informationen zu den Abenteuern. |

Öffne **SPIELMODUS** und blättere mit **Oben / Unten** durch die Einträge. Die Controllersymbole zeigen die verfügbaren Tasten. Steht dort **Nicht installiert**, bestätige mit **A / Kreuz** oder **Eingabe** und warte, bis die Installation abgeschlossen ist. Bestätige den spielbereiten Eintrag, um zum Hauptmenü zurückzukehren, und wähle **SPIELEN**. Mit **Start / Options** kannst du ihn auch direkt starten.

**B / Kreis** oder **Esc** führt zum vorherigen Bildschirm zurück. In der Modusliste bleibt dabei der aktive Modus erhalten. Im Hauptmenü beendest du damit den Launcher.

| Spielmodus | Hilfe |
| --- | --- |
| ![Eintrag für Klassisches Minecraft mit Controllerbelegung](../interface/modes.jpg) | ![Hilfe zum Hauptmenü](../interface/aide.jpg) |

### Hintergrund und Steuerung im Hauptmenü

![Einstellungen und PlayStation-Steuerung](../interface/ambiance.jpg)

Mit **Einstellungen → Animierter Hintergrund** wechselt die Hütte zwischen Tag und Nacht. Im See spiegeln sich Lichter, aus dem Schornstein steigt Rauch und die Jahreszeiten wechseln. Die Animation bleibt in den Einstellungen des Hauptmenüs sichtbar. In anderen Menüs pausiert sie und vor dem Spielstart endet sie. Wähle **Nein** für ein unbewegtes Bild.

Die Hintergrundebenen liegen dem Launcher als PNG-Dateien bei. Steht bei der Einstellung **Nicht verfügbar**, schließe den Launcher und installiere den Katalog erneut, um die Dateien wiederherzustellen. Deine Auswahl bleibt gespeichert.

**Einstellungen → Menümusik** verwendet mpv mit 45 % Lautstärke. Es spielt die mit Minecraft 26.3 bereits installierten Menütitel ab. Eigene `.ogg`-Dateien in `/userdata/saves/minecraft/catalogue/musique/` haben Vorrang. Der Player lädt keine Musik herunter. Ohne Titel oder mpv bleibt der Launcher stumm. Die Wiedergabe endet vor dem Spielstart.

Beide Optionen sind standardmäßig aktiviert. Zum Ändern bestätige die Option oder drücke **Links / Rechts**. Der Launcher speichert die Auswahl auf diesem PC.

Die angezeigten Tasten richten sich nach dem zuletzt in den Katalogmenüs verwendeten Controller, auch auf den Bildschirmtastaturen. Erkannte DualSense- oder DualShock-Controller zeigen PlayStation-Symbole. Bei XInput erscheinen Xbox-Tasten unabhängig vom tatsächlichen Modell. Die Steuerung von CLauncher und Minecraft bleibt davon unabhängig.

### Sprache ändern

![Sprachauswahl in den Einstellungen](../interface/langue.jpg)

Öffne **EINSTELLUNGEN → Sprache**. Beim ersten Start heißt der Menüpunkt „PARAMÈTRES → Langue“. Öffne die Auswahl mit **A / Kreuz** oder **Eingabe**. Wähle mit **Oben / Unten** Deutsch, Französisch (Standard), Englisch, Spanisch oder Italienisch und bestätige erneut zum Speichern. **B / Kreis** oder **Esc** bricht ab.

Menü und Hilfe wechseln sofort die Sprache. Bei jedem Start stellt der Katalog Minecraft auf die gewählte Sprache ein, auch wenn du sie im Spiel geändert hast. Dialoge, Kartenziele und Mods hängen von den Übersetzungen ihrer Autoren ab. Die Versionsauswahl von CLauncher 1.0.3 bleibt Englisch, da diese Version nur Englisch und Russisch unterstützt.

### Erste Partie

1. Wähle **SPIELEN**. Öffnet sich CLauncher, behalte **26.3** und **Fabric** bei. Wähle deinen Spielernamen und drücke **Start**. Du kannst *Performance Mods* abwählen, um unnötige Downloads zu vermeiden.
2. Öffne unter **Einzelspieler** die mitgelieferte Abenteuerwelt oder erstelle eine Überlebenswelt. Sobald Spieler 1 in der Welt ist, drücken Spieler 2, 3 und 4 nacheinander **Start** und wählen ihr Profil. Zu viert teilt Couchcraft den Bildschirm in vier Ansichten.
3. Um zu EmulationStation zurückzukehren, speichere und verlasse die Welt und wähle im Minecraft-Hauptmenü **Spiel beenden**. CLauncher schließt sich beim normalen Beenden automatisch. **Hotkey + Start** bleibt verfügbar.

### Spiel hängt beim Speichern der Welt

Lass das Spiel geöffnet und drücke **Hotkey + Start** nicht mehrfach. Der Launcher überwacht automatisch die auf diesem PC geöffneten Welten, ob allein, im Splitscreen oder als LAN- oder VoxLink-Host. Das funktioniert beim Direktstart und über CLauncher. Trittst du einer Welt auf einem anderen PC bei, gilt die Überwachung für diese Welt nicht.

1. Der Launcher erkennt die Welt an der Datei `session.lock`, die der integrierte Server dieser Sitzung geöffnet hat. Er wählt Spielstände nie anhand des Datums aus. Eine Pause oder die Rückkehr zum Menü allein löst keine Beendigung aus.
2. Dauert das Beenden ungewöhnlich lange, speichert der Launcher nach 60 Sekunden einen lokalen Diagnosebericht. Solange der Server läuft oder Weltdateien offen sind, bleibt es bei der Diagnose. Liegt keine Aufforderung zum Beenden vor, wartet er auf zwei übereinstimmende Java-Protokollauszüge, die zeigen, dass die Grafikausgabe beim Trennen der Verbindung hängt.
3. Er prüft 15 Sekunden lang, ob die Welt inaktiv ist, sperrt die freigegebene Welt und kopiert ihre Dateien bis auf `session.lock`. Er vergleicht die Kopie Byte für Byte, prüft die Dekomprimierung von `level.dat` und mehrere Strukturmerkmale. Mindestens 1 GiB bleibt frei. Ein erkannter Speicherfehler, ein Schreibzugriff, eine fehlende Datei oder Zweifel an der Identität der JVM brechen den Eingriff ab.
4. Der Launcher fordert Java zunächst zum Beenden auf und wartet 30 Sekunden. Hängt eine solche Anforderung bereits, wiederholt er sie nicht. Er beendet nur diese JVM zwangsweise und nur, wenn der Stillstand beim Beenden feststeht und er Inaktivität, Welt und Kopie erneut geprüft hat. Insgesamt kann das mehr als zwei Minuten dauern. Die Kopie sichert den Stand auf dem Datenträger. Fortschritte, die noch im Arbeitsspeicher liegen, können verloren gehen.

Die Kopien liegen in `/userdata/saves/minecraft/catalogue/sauvegardes/secours-…/saves/<monde>/`. Sie bleiben von deinen Spielständen getrennt und werden nie automatisch wiederhergestellt oder gelöscht. Prüfe beim nächsten Start die ursprüngliche Welt, bevor du eine Kopie wiederherstellst.

Öffne beim nächsten Start **HILFE → Fehlerbehebung**. Bei einem erfassten Vorfall siehst du Datum, Maßnahmen des Launchers und gegebenenfalls den Pfad zur Kopie. Mit dem folgenden SSH-Befehl liest du den gefilterten Bericht. Er bleibt über Sitzungen hinweg erhalten und kann leer sein, wenn kein Vorfall erkannt wurde.

```bash
tail -40 /userdata/system/minecraft-couchcraft/diagnostic-sortie.log
```

Bleibt der Bildschirm ohne Eingriff hängen, kannst du während der Blockade vor **Hotkey + Start** eine Java-Diagnose anfordern. Dieser Befehl beendet das Spiel nicht. Teile nur die gefilterte Ausgabe und behalte das ungefilterte Protokoll `game.log` auf deinem PC.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/diagnostic_sortie.py --trace
```

### Lokales Profil oder Microsoft-Konto

Öffne **EINSTELLUNGEN → Konten**. Standardmäßig ist **Lokales Profil** aktiv. Bei **SPIELEN** und für deine eigenen Partien verwendet es deinen CLauncher-Namen. Zum Beitreten kannst du einen gemeinsamen Gastnamen für LAN und Online wählen.

**Du kannst dich direkt per QR-Code anmelden.** Der Launcher enthält die öffentliche Anwendungs-ID und überprüft den Zugriff auf Minecraft Java Edition sowie das Java-Profil des Kontos. Die optionale Datei `microsoft-client-id.txt` hat Vorrang, falls vorhanden. Details findest du in [COMPTES.md (FR)](../COMPTES.md).

1. **Wähle deinen Modus.** Installiere bei Bedarf unter **SPIELMODUS** den gewünschten Eintrag und wähle ihn aus. Du kannst dich schon vor der ersten Partie bei Microsoft anmelden.
2. **Öffne Einstellungen → Konten → Microsoft-Konto.** Wenn du dein Konto nach dem Neustart auf deinem eigenen PC wiederverwenden möchtest, wähle **Anmeldung speichern → Auf diesem PC** und bestätige. Auf einem gemeinsam genutzten PC belasse es bei **Nur dieses Mal**. Bestätige **Mit QR-Code anmelden**.
3. **Scanne den QR-Code** mit dem Smartphone oder öffne die angezeigte Adresse im Browser. Der QR-Code enthält nur die Microsoft-Adresse. Gib auf der Microsoft-Seite den Code neben dem QR-Code ein, prüfe Konto und Anwendung und bestätige. Verwende nur einen Code, den du gerade auf diesem PC angefordert hast. Halte ihn geheim.
4. **Schau wieder auf den Fernseher.** Sobald deine Zustimmung beim Launcher ankommt, zeigt er anstelle des QR-Codes die Prüfungen für Xbox, Minecraft, Java-Zugriff und Profil an. Die Zusammenfassung zeigt deinen Java-Namen, den Anmeldestatus und die tatsächliche Speicherdauer. Mit **Weiter** kehrst du zu den Einstellungen zurück. Wähle **SPIELEN**, **Als LAN-Gast starten** oder **ONLINE**. Solange dein Microsoft-Konto aktiv ist, ersetzt dein Java-Name den Gastnamen. Jeder PC in derselben Partie braucht eine eigene Identität.

**Spielfortschritt wiederfinden.** Minecraft erkennt Spieler an einer eindeutigen Kennung (UUID). Wechselst du vom lokalen Profil zum Microsoft-Konto, siehst du daher eventuell in derselben Welt ein anderes Inventar, selbst bei gleichem Namen. Um dein vorheriges Inventar wiederzufinden, verwende dasselbe Profil und dieselben Anmelderegeln wie beim ersten Besuch.

**Konto wiederverwenden.** Wird dein Java-Name bereits angezeigt, kannst du die Dauer unter **Einstellungen → Konten → Anmeldung speichern** ändern, ohne den QR-Code erneut zu scannen. Die gewählte Dauer steht neben **Anmeldung speichern**.

| Auswahl | Nach dem Schließen des Launchers | Nach einem Neustart von Batocera |
| --- | --- | --- |
| Nur dieses Mal (Standard) | Erneute Anmeldung | Erneute Anmeldung |
| Bis zum Neustart | Konto gespeichert | Erneute Anmeldung |
| Auf diesem PC (mit Bestätigung) | Konto gespeichert | Konto gespeichert |

Bei **Auf diesem PC** zeigt der Launcher nach einem Neustart **Gespeichertes Konto** an. Beim Spielstart prüft und erneuert er die Sitzung. Verlangt Microsoft eine erneute Anmeldung, wähle **Abmelden und entfernen** und melde dich erneut per QR-Code an. Jeder, der Minecraft auf diesem PC startet, kann ein gespeichertes Konto nutzen. Prüfe die Dauer in der Zusammenfassung. Erlaubt Microsoft keine Verlängerung, zeigt der Launcher **Nur dieses Mal** an. Beachte die [Hinweise zur Speicherung (FR)](../COMPTES.md#données-de-connexion).

**Abmelden oder Konto wechseln.** Beim Wechsel zu **Lokales Profil** bleibt das Microsoft-Konto für die gewählte Dauer gespeichert. Wähle zum erneuten Verwenden wieder **Microsoft-Konto**. Um das Konto von diesem PC zu entfernen, wähle **Abmelden und entfernen** und bestätige. Deine Welten bleiben erhalten. Anschließend kannst du dich mit einem anderen Konto anmelden.

### Lokales Netzwerk

![Netzwerkeinstellungen mit einer beispielhaften lokalen Adresse und einem festen Port](../interface/reseau.jpg)

Wähle auf allen PCs im selben Netzwerk denselben Eintrag mit denselben Versionen und Mods. Prüfe den Modus im Hauptmenü und öffne **Einstellungen → Netzwerk**. Beim Spielstart bereitet der Launcher auf jedem PC fehlende Dateien vor.

1. **Auf dem Host-PC** aktivierst du **LAN automatisch öffnen**. Notiere die Adresse unter **Lokale IP dieses PCs**. Bei mehreren Adressen wähle die des gemeinsamen Netzwerks mit dem Gast.
2. Wähle bei **LAN-Port** mit **Links / Rechts** zwischen **Auto** und **Fest**. Bei festem Port kannst du `25565` beibehalten oder mit **A** eine andere Nummer zwischen `1024` und `65535` eingeben. Speichere mit **Start / F8**.
3. Wähle **SPIELEN** und öffne deine Welt unter **Einzelspieler**. Bei **Auto** findest du den zugewiesenen Port im Chat.
4. **Auf dem Gast-PC** öffnest du **Einstellungen → Netzwerk**. Wähle bei einem lokalen Profil unter **Gastname** einen Namen, den kein anderer Spieler verwendet. Mit Microsoft verwendet das Spiel deinen Java-Namen. Wähle **Als LAN-Gast starten**, um den aktiven Modus zu öffnen. Wähle in Minecraft **Mehrspieler** und dann die Welt des Hosts.
5. Erscheint die Welt nicht, wähle **Direktverbindung** und gib die IP-Adresse des Hosts gefolgt vom Port ein, etwa `192.168.1.20:25565`. Ersetze beide Werte durch die des Host-PCs.

Anfangs übernimmt der Launcher den Status der installierten LAN-Mod. Deaktiviere **LAN automatisch öffnen** und speichere mit **Start / F8**, damit deine Welten nicht mehr automatisch im Netzwerk freigegeben werden. Das gilt für alle Modi, ohne dass du Dateien umbenennen musst. Du kannst weiterhin Partien beitreten. Zum Erstellen eines VoxLink-Raums aktiviere diese Option wieder.

Ist der feste Port belegt, meldet das Spiel eine fehlgeschlagene Freigabe. Wähle vor dem erneuten Start **Auto** oder einen anderen Port. Nach einem Netzwerkwechsel aktualisierst du die angezeigten Adressen mit **X / F5**.

### Online Microsoft

1. **Wähle deinen Modus.** Probiere zunächst **Klassisches Minecraft**. Bei einem externen Server bestimmt der Server die Welt und die Spielregeln. Prüfe, ob er den Java-Client 26.3 und die Mods deines Profils unterstützt.
2. **Öffne ONLINE → Online Microsoft** und wähle **Mit QR-Code anmelden**, falls du noch nicht angemeldet bist. Ein bereits gespeichertes Konto kannst du direkt wählen. Das aktive Profil steht oben auf dem Bildschirm. Mit **X / Quadrat / F5 → Lokales Profil** wechselst du jederzeit zurück.
3. **Prüfe deinen Java-Namen** nach der Anmeldung per QR-Code in der Zusammenfassung und bestätige mit **Weiter**. Wähle in **Online Microsoft** dann **Server anzeigen**. Der Launcher öffnet Minecraft mit dem geprüften Profil. Bestätige die Warnungen des Spiels, wenn du fortfahren möchtest. Bleibt das Titelmenü stehen, wähle bei Omega **Online spielen** oder im klassischen Modus **Mehrspieler**. Die Liste öffnet sich ohne automatischen Beitritt.
4. **Wähle einen Server oder füge seine Adresse hinzu.** [Omega](https://github.com/Darknior/CouchcraftOmegaIris/blob/lab-v0.4.4/docs/network/README.md) bietet Sprach- und Länderfilter, Favoriten und einen Verlauf. Die jeweiligen Serverbetreiber können bei Anfragen deine IP-Adresse sehen. Lass dich im Zweifel vor dem Laden von Ressourcenpaketen fragen.

**Ein Spieler pro PC auf Internetservern.** Nur der angemeldete Spieler tritt bei. Zusätzliche Controller erzeugen keine weiteren Microsoft-Sitzungen. Die Mehrspielerberechtigungen des Kontos gelten weiterhin. Es erfolgt keine Anmeldung in einem VoxLink-Raum. Der Realms-Zugang wurde nicht getestet.

Scheitert die Verbindung, bleiben der Schritt und die Ursache sichtbar. Wird der Java-Zugriff nicht bestätigt, prüfe, ob du Minecraft Java Edition im offiziellen Launcher mit demselben Konto öffnen kannst. Wähle **Erneut versuchen** oder **Zurück**. Wenn du Hilfe brauchst, nenne [Schritt und Meldung (FR)](../COMPTES.md#si-la-connexion-sarrête-après-laccord-microsoft). Teile weder QR-Code noch Anmeldecode oder Token.

Nach Ablauf einer Microsoft-Sitzung wechselt der Launcher nie automatisch zu einem lokalen Namen. Für einen Kontowechsel öffne **Konten → Abmelden und entfernen**. Das [Navigationsmodul (FR)](../bridge/servers/README.md) wird nur für diesen Start geladen.

### Online mit VoxLink

![VoxLink-Räume für Klassisches Minecraft](../interface/online.jpg)

**ONLINE → Online VoxLink** nutzt [VoxLink Fabric 1.2.4](https://modrinth.com/mod/voxlink/version/1yxkyz6M) für Minecraft Java 26.3. **SPIELEN** und normale LAN-Partien funktionieren unabhängig davon. Probiere zunächst einen privaten Raum mit einer Testwelt. Am Router musst du keine Portweiterleitung einrichten.

**Umstieg von der CLI-Version** · Schließe Minecraft und CLauncher und aktualisiere den Port auf jedem PC. Erstelle den Raum über **ONLINE → Online VoxLink** neu und verwende den neuen Code. Welten, Gastname, Einstellungen und Favoriten bleiben erhalten. Alte Codes können abgelaufen sein. Die alte Programmdatei kann im Cache bleiben, der Launcher verwendet sie nicht mehr.

1. Installiere **auf jedem PC** dieselbe Katalogversion. Wähle in **SPIELMODUS** jeweils denselben Eintrag mit **A** oder **Eingabe**. Wähle bei **Eigene Survival-Welt** dieselben Aktivitäten aus.
2. **Prüfe das aktive Profil** unter **Einstellungen → Konten** und wähle **ONLINE → Online VoxLink**. Auch für eine neue Kampagne bereitet der Launcher die Dateien vor und startet Minecraft direkt mit diesem Profil. Lass auf dem Host-PC unter **Einstellungen → Netzwerk** die [automatische LAN-Freigabe](#lokales-netzwerk) aktiviert.
3. **Als Host** öffnest du **Raum erstellen**. Gib dem Raum einen Namen mit höchstens 11 Zeichen und stelle unter **Max. PCs** die Anzahl einschließlich Host ein. Nutze vorzugsweise **Privat** mit Passwort in einem vertrauenswürdigen lokalen Netz. Sollen Gäste eine geprüfte Sitzung benötigen, lass **Lokale VoxLink-Profile** auf **Nein**. Für vertraute Freunde mit lokalen Profilen wähle **Ja**. Bei öffentlichen Räumen oder lokalen Profilen ist **Abbrechen** vorausgewählt. Lies die Warnung, gehe nach unten zu **Veröffentlichen und spielen** oder **Erlauben und spielen** und bestätige. Öffne unter **Einzelspieler** die gewünschte Welt oder den Spielstand der Kampagne. Gib deinen Freunden den **sechsstelligen Code** aus dem Chat und gegebenenfalls das Passwort.
4. **Als Gast** öffnest du **Mit Code beitreten** oder wählst unter **Öffentliche Räume** oder **Favoriten und Verlauf** einen Raum aus. Gib gegebenenfalls das Passwort ein, prüfe **Gastname** oder deinen Minecraft-Java-Namen und bestätige mit **Beitreten**. Im Minecraft-Titelmenü öffnet die Mod ihren Verbindungsbildschirm und versucht beizutreten. Falls Minecraft beim ersten Start Einstellungen verlangt, schließe sie ab, um zum Titelmenü zu gelangen. Der Spielstand bleibt beim Host.
5. **Zum Beenden der Freigabe** speichert und verlässt der Host die Welt. Öffnet er in derselben Sitzung eine andere Welt, entsteht kein neuer Raum. Zum Teilen beende Minecraft und öffne erneut **ONLINE → Online VoxLink**.

Kehrst du mit **Start fehlgeschlagen** zum Formular zurück, lies die Ursache oben rechts. Ist der Download oder das Speichern fehlgeschlagen, prüfe Internet und freien Speicherplatz. Versuche es mit **Start / Options** erneut. Deine Eingaben bleiben erhalten.

Deine Kontowahl und die Zugangsregeln für deinen Raum sind voneinander unabhängig. **Lokale VoxLink-Profile** steht bei jedem neuen privaten oder öffentlichen Raum wieder auf **Nein**. **Ja** gilt nur für die in diesem Raum geteilte Welt, auch bei direkten LAN-Verbindungen. Das Passwort schützt nur den Zugang über VoxLink. Minecraft prüft nicht, wem ein lokaler Name gehört. Ein anderer Spieler könnte deinen Namen übernehmen und auf dein Inventar zugreifen. Vermeide diese Option bei Fremden.

![Auswahl des Gastnamens für den Beitritt zu einem Raum](../interface/invite.jpg)

Bei **Lokales Profil** schlägt der Launcher deinen selbst gewählten lokalen Namen vor. Verwendest du noch den Standardnamen, lautet der Vorschlag etwa `Invite_A4B2C7` statt `Joueur1`. Verwende 1 bis 16 Zeichen aus `A–Z`, `a–z`, `0–9` und `_`. Dieser PC merkt sich einen Gastnamen für alle Modi, sowohl für **Online** als auch für **Als LAN-Gast starten**. Unter **Einstellungen → Skins** kannst du ihm ein Outfit zuweisen. CLauncher, **SPIELEN** und deine eigenen Partien behalten deinen lokalen Namen.

In einem Textfeld öffnet **A / Kreuz** die Tastatur des Online-Menüs. Wähle eine Taste mit dem Steuerkreuz und gib sie mit **A / Kreuz** ein. **X / Quadrat** löscht ein Zeichen, **Start / Options** bestätigt die Eingabe, **B / Kreis** bricht ab.

| Anliegen | Vorgehen |
| --- | --- |
| Partie finden | Wähle den Modus des Hosts, bevor du **Online → Online VoxLink → Öffentliche Räume** öffnest. Die Liste zeigt mit diesem Profil unter Minecraft 26.3 Fabric kompatible Räume. Bei leerer Liste versucht der Launcher es bis zu sechsmal im Abstand von zehn Sekunden. **X / F5** startet die Suche neu. |
| Raum fehlt in der Liste | Prüfe beim Host, ob **Öffentlich** ohne Passwort gewählt und mit **Veröffentlichen und spielen** bestätigt wurde. Öffne die Welt unter **Einzelspieler**. Sobald der Code im Chat erscheint, kann der Gast **Online → Online VoxLink → Mit Code beitreten** nutzen, auch wenn die Liste leer ist. |
| Raum wiederfinden | Unter **Favoriten und Verlauf** fügst du mit **X / Quadrat** einen Favoriten hinzu oder entfernst ihn. Die Codes werden ohne Passwörter auf diesem PC gespeichert. Auch Codes in den Favoriten können ablaufen. Bitte den Host dann um einen neuen Code. |
| „Dieser Name ist bereits vergeben“ | Bei Microsoft muss jeder PC ein eigenes Java-Profil nutzen. Bei lokalen Profilen ändere **Gastname** unter **Online** oder **Einstellungen → Netzwerk**. Wähle einen anderen Namen als der Host und alle anderen Spieler, auch im Splitscreen. Für dein bisheriges Inventar in einer früher besuchten Welt brauchst du genau deinen alten Namen mit derselben Groß- und Kleinschreibung. |
| „Ungültige Sitzung“ | Verlangt der Raum eine geprüfte Sitzung, wähle [**Microsoft-Konto**](#lokales-profil-oder-microsoft-konto). Nutzt du es bereits, melde dich ab und wieder an. Für vertraute Freunde mit lokalen Profilen kann der Host den Raum mit **Lokale VoxLink-Profile → Ja** neu erstellen und den neuen Code weitergeben. |
| Partie in VoxLink sichtbar machen | Lass **Passwort** leer, stelle **Sichtbarkeit** auf **Öffentlich** und bestätige mit **Veröffentlichen und spielen**. Ein Passwort macht den Raum automatisch privat. Vor dem Start sichert der Launcher die Profilwelten in `/userdata/saves/minecraft/catalogue/sauvegardes/`. Plane den erforderlichen Platz ein. Eine später erstellte Welt fehlt in dieser Kopie. |
| Inkompatibles Profil korrigieren | Prüfe Eintrag und Versionen auf jedem PC, aktualisiere das Profil bei Bedarf mit **X / F5** und versuche es direkt in **Online VoxLink** erneut. VoxLink installiert keine Mods des Hosts. Prüfe eigene Mods und Importe separat. |

**Max. PCs zählt die Rechner.** Couchcraft erlaubt Splitscreen beim Host. Jeder Gast-PC bringt einen Spieler mit. Die Kartenlimits zählen alle Personen, auch an einem gemeinsamen Bildschirm. Anaglyph erfordert insgesamt zwei Spieler. Les lettres de minuit und La boussole des brumes brauchen genau vier Teilnehmer. Die Kombination aus Splitscreen und Internet muss auf Batocera noch getestet werden.

**Zugang und Datenschutz.** Private Räume erscheinen nicht im Verzeichnis. Verwende ein eigenes Passwort für diese Partie. Fremde können öffentliche Welten verändern. Der Code aus dem Chat kann in den lokalen Minecraft-Protokollen stehen. Blende ihn aus, bevor du sie weitergibst.

Beim ersten Start von Online VoxLink lädt der Port die offizielle VoxLink-JAR herunter und ergänzt bei Bedarf Fabric API im aktiven Profil. Er prüft Größe, SHA-512-Prüfsumme und Metadaten der Downloads. Die JAR-Dateien bleiben außerhalb deiner persönlichen `mods`-Ordner im Cache. Entferne eine manuell installierte Kopie von VoxLink vor dem Online-Start. Die öffentlichen Räume kommen aus dem HTTPS-Verzeichnis von VoxLink. Die [Fabric-Brücke (FR)](../bridge/README.md) übergibt die Anfrage an die Mod in Minecraft. Ein im Launcher eingegebenes Passwort erscheint weder in den Java-Argumenten noch im Verlauf.

VoxLink ist ein Drittanbieterdienst. Die Verbindungsqualität hängt von den Netzwerken und der Verfügbarkeit des Dienstes ab. Der Dienst und andere Teilnehmer können deine IP-Adresse sehen. Der Launcher deaktiviert automatisches UPnP, die Weiterleitung für andere Spieler, den automatischen Protokollversand, die VoxLink-Updatesuche, die Veröffentlichung der Modliste und deren Prüfung beim Verbindungsaufbau. Ein TURN-Relay bleibt möglich. Für Online gelten weiterhin die Minecraft-Zugangsregeln.

### Sprachchat

![Standardeinstellungen für den Sprachchat](../interface/vocal.jpg)

Der Sprachchat ist **standardmäßig ausgeschaltet**. Zum Sprechen zwischen zwei PCs aktualisiere den Launcher auf beiden Geräten. Im Splitscreen teilen sich alle Spieler eines PCs **ein Mikrofon und eine Stimme**. Beim gemeinsamen Spielen auf dem Sofa bleibt ihr im Modus **Gruppe** in Kontakt, auch wenn sich die Figuren voneinander entfernen.

1. Öffne auf dem Host und jedem PC, der mitreden möchte, **Einstellungen → Sprachchat** und wähle **Ein**. Die Einstellungen gelten ab der nächsten Partie für alle Modi.
2. Wähle mit Links und Rechts das **Mikrofon** aus. **X / F5** aktualisiert die Liste. Bestätige **Mikrofon testen** mit **A / Eingabe** und sprich fünf Sekunden lang. Die Anzeige misst den Pegel auf diesem PC, ohne Ton zu speichern oder zu übertragen. Wurde das gewählte Mikrofon getrennt, schließe es wieder an oder wähle vor dem Spielen einen anderen Eingang.
3. Wähle auf dem Host **Chatmodus → Nähe**, um Figuren in der Nähe zu hören, oder **Gruppe**, um alle Teilnehmer unabhängig von der Entfernung vorübergehend in einer Gruppe zu vereinen.
4. Speichere auf jedem PC mit **Start / F8**. Bei der ersten Aktivierung lädt der Launcher [Simple Voice Chat 2.6.28 für Fabric 26.3](https://modrinth.com/plugin/simple-voice-chat/version/6mgv79ZZ) herunter und prüft die SHA-512-Prüfsumme. Die Mod bleibt für weitere Partien im Cache.
5. Für den Sprachchat in einem Raum wähle auf beiden PCs denselben Spielmodus und öffne **Online → Online VoxLink**. Räume mit Sprachchat tragen in der Liste die Kennzeichnung **Sprachchat**. Gäste können der Welt auch bei ausgeschaltetem Sprachchat beitreten. Im selben Netzwerk nutzt du wie gewohnt das LAN.

| Einstellung | Verwendung im Spiel |
| --- | --- |
| **Push-to-Talk** | Halte beim Sprechen standardmäßig **Hotkey + L3** (linken Stick drücken) gedrückt. Lass los, um die Übertragung zu beenden. |
| **Sprachaktivierung** | Geräusche im Zimmer können übertragen werden, sobald sie den Schwellenwert überschreiten. Mit der Tastenkombination schaltest du das Mikrofon während des Spiels stumm oder wieder ein. Wenn du diesen Modus beibehältst, ist die Erkennung bei jedem neuen Spielstart wieder aktiv. |
| **Controller-Taste** | Kombiniere Hotkey mit L3, R3, L2 oder R2. Deaktivierst du den Kurzbefehl, belege in der Minecraft-Steuerung eine Tastaturtaste zum manuellen Sprechen. |
| **Empfindlichkeit** | Beginne im automatischen Modus mit 60 %. Erhöhe den Wert, wenn Satzanfänge fehlen. Verringere ihn, wenn Raumgeräusche das Mikrofon aktivieren. |
| **Sprachlautstärke** | Regelt die Lautstärke der anderen Spieler unabhängig von deiner Mikrofonempfindlichkeit. |

Die Einstellungen liegen in `/userdata/saves/minecraft/catalogue/vocal.json`. Der Launcher speichert die Mod und ihre Konfiguration in `/userdata/system/minecraft-couchcraft/vocal/`. Er lädt die Mod und die [Sprachchat-Brücke (FR)](../bridge/voice/README.md) nur bei aktiviertem Sprachchat. Hast du Simple Voice Chat bereits manuell im klassischen `mods`-Ordner installiert, entferne deine Kopie oder lass den Sprachchat des Launchers ausgeschaltet, damit die Mod nur einmal geladen wird.

**Mit VoxLink** müssen beide PCs für ein Gespräch den Sprachchat aktivieren. Die Mod verwendet UDP-Port **24454**. Ist er belegt, beende die Partie, die ihn verwendet, oder schalte den Sprachchat aus. Eine zusätzliche Portweiterleitung am Router ist nicht erforderlich. Der LAN-Server des Hosts bleibt in seinem Netzwerk erreichbar. Eine ausgelastete Verbindung oder ein weit entferntes Relay kann die Sprachübertragung verzögern.

### Versionsauswahl von CLauncher überspringen

Diese Einstellung betrifft **SPIELEN** mit einem **lokalen Profil**. Mit aktivem Microsoft-Konto, als LAN-Gast und bei beiden Online-Diensten gilt immer der Direktstart.

Öffne im Hauptmenü **EINSTELLUNGEN → Start und Grafik** oder drücke **L3**, **R3** oder **F6**. Drücke in der ersten Zeile **Rechts**, um **Direktstart → Ja** zu wählen. Bestätige mit **A / Kreuz** oder **Eingabe** und wähle im Hauptmenü **SPIELEN**.

Im Katalog kannst du weiterhin Profil, Skins und Grafik auswählen. Der Direktstart ist standardmäßig ausgeschaltet und gilt für alle Einträge. Um deinen lokalen Namen oder die Speicherzuteilung in CLauncher zu ändern, schalte wieder auf **Nein**. Den **Gastnamen** kannst du direkt unter **Online** ändern.

Wenn du die Versionsauswahl beibehältst, bereitet der Port Minecraft und Fabric vor dem Öffnen von CLauncher vor. Prüfe deinen Namen, behalte **26.3** und **Fabric** bei und drücke **Start** oder **Play**. Das automatische Schließen wartet auf das reguläre Spielende, damit Minecraft Zeit zum Speichern der Welt hat.

### Steuerung im Katalog

| Im Katalog | Xbox- / PlayStation-Controller | Tastatur |
| --- | --- | --- |
| Menü oder Einträge durchsuchen | Oben oder unten | ↑ oder ↓ |
| Bestätigen, Modus installieren oder auswählen | A / Kreuz | Eingabe |
| Aktiven Modus über SPIELEN starten | A / Kreuz oder Start / Options | Eingabe |
| Spielbereiten Eintrag ohne Rückkehr ins Hauptmenü starten | Start / Options | — |
| Spielerfilter wechseln | Hotkey + Select oder Hotkey + RB / R1, wenn Select der Hotkey ist | F4 oder Tab |
| Anleitung im Hauptmenü öffnen | HILFE | F3 |
| Anleitung zum angezeigten Eintrag öffnen | Links | ← oder F3 |
| Beschreibung weiterblättern | Rechts | → oder Bild ab |
| Thema in der Anleitung wechseln | Oben oder unten | ↑ oder ↓ |
| In der Anleitung weiter- oder zurückblättern | Rechts oder links | → oder ← |
| Skins im Hauptmenü oder in den Einstellungen auswählen | LB / L1 | F1 |
| Raster für einen Spielernamen öffnen oder angezeigten Skin wählen | A / Kreuz | Eingabe |
| Seite im Skin-Raster wechseln | LB und RB / L1 und R1 | F1 und F2 |
| Nächstes Paket im Raster | X / Quadrat | F5 |
| Nächstes Paket in der Namensliste | RB / R1 | F2 |
| Outfits in der Namensliste auf diesem PC speichern | Start / Options | F8 |
| Upload-Bestätigung in der Microsoft-Zeile außerhalb des Rasters öffnen | X / Quadrat | F5 |
| Start und Grafik im Hauptmenü oder in den Einstellungen öffnen | L3 oder R3 drücken | F6 |
| Vorschau der gewählten Grafikoption vergrößern | Y / Dreieck | F2 |
| Körper in der Egoperspektive oder Skin-Relief je Spieler einstellen | Y / Dreieck | F2 |
| Werte in der Vorschau vergleichen, ohne sie zu übernehmen | Links oder rechts | ← oder → |
| Einstellungen für Netzwerk oder Sprachchat speichern | Start / Options | F8 |
| Unter Start und Grafik nur die Grafikeinstellungen zurücksetzen | X / Quadrat, dann A / Kreuz | F5, dann Eingabe |
| Profil prüfen und aktualisieren | X / Quadrat | F5 |
| Erweiterungen aus dem Profil entfernen | Y / Dreieck | Entf |
| Abbrechen, zurückgehen oder im Hauptmenü beenden | B / Kreis | Esc |

Das Menü lässt sich auch mit der Maus bedienen. Falls GTK 3 fehlt, startet der Port auf klassischem Weg.

Hintergrund und Schriftart [Jersey 10](../interface/OFL.txt) sind im Katalog enthalten. Der Launcher liest das Logo aus dem auf deinem PC installierten Spiel. Fehlt es, erscheint der verpixelte Titel aus dem Bildschirmfoto.

### Eigene Survival-Welt

Möchtest du in derselben Welt auf Entdeckungsreise gehen und kochen? Öffne **SPIELMODUS → Eigene Survival-Welt**. Landwirtschaft und Verliese sind bereits ausgewählt.

| Aktivität | Erweiterung | Einstieg |
| --- | --- | --- |
| Kochen und Gärtnern | Farmer’s Delight Refabricated | Pflanze die ersten Nutzpflanzen an und bereite eine Mahlzeit zu. |
| Verliese und Tavernen | Dungeons and Taverns | Suche eine Taverne und ihren Kartografen. |
| Neue Landschaften | Terralith | Erkunde Berge und neue Biome. |
| Ziele erreichen | BlazeandCave’s Advancements | Öffne **Fortschritte**, um eine Herausforderung zu wählen. Die Texte sind auf Englisch. |

1. Navigiere mit **Oben / Unten**. **A / Kreuz** oder **Eingabe** wählt eine Aktivität aus oder ab. Wähle mindestens eine.
2. Drücke **Start** oder gehe nach unten zur Bestätigung. Der Launcher bereitet die Mods gemeinsam vor und bringt dich zum passenden Eintrag zurück.
3. Wähle den Eintrag mit **A** aus und dann **SPIELEN**. Öffnet sich CLauncher, drücke **Start**. Erstelle unter **Einzelspieler** eine Überlebenswelt. Sobald Spieler 1 in der Welt ist, treten die Gäste mit **Start** bei.

**Partie fortsetzen.** Jede der 15 Kombinationen hat eigene Welten. Wähle den bereits installierten Eintrag oder markiere dieselben Aktivitäten erneut, in beliebiger Reihenfolge. Eine einzelne Aktivität führt zum ursprünglichen Eintrag und den bisherigen Spielständen. Fügst du eine Aktivität hinzu oder entfernst eine, öffnet sich eine andere Auswahl. Im LAN richte auf jedem PC dieselbe Kombination ein.

Fabric lädt Mods beim Start. Entfernst du eine Mod, die Blöcke hinzufügt oder die Geländeerzeugung ändert, kann die Welt unbrauchbar werden. Zum Wechseln der Aktivitäten beende Minecraft und kehre zum Katalog zurück. Kampagnen haben eigene Regeln und bleiben getrennt.

### Skins auswählen

**Mit einem aktiven Microsoft-Konto** öffnest du **Einstellungen → Skins**. Prüfe in der Zeile **Microsoft** für Spieler 1 deinen Java-Namen, öffne das Raster mit **A / Kreuz** oder **Eingabe** und wähle ein Outfit. Andere Profile behalten ihre Auswahl, selbst wenn dein CLauncher-Name identisch ist.

| Wo möchtest du diesen Skin tragen? | Zurück in der Microsoft-Zeile von Spieler 1 |
| --- | --- |
| Nur auf diesem Batocera-PC | Bestätige **Lokal anwenden** mit **Start / Options** oder **F8**. Im Splitscreen sehen die anderen Spieler dein Outfit. Dein Java-Profil bleibt unverändert. |
| Auf allen deinen Geräten und auf Servern, die offizielle Skins anzeigen | Öffne mit **X / Quadrat** oder **F5** das **Java-Profil**. Prüfe Vorschau und Namen. Wähle die Arme mit **Links / Rechts**. **Abbrechen** ist vorausgewählt. Wähle **Hochladen** mit **Oben / Unten** und bestätige mit **A / Kreuz** oder **Eingabe**. |

Bewahre die PNG-Datei deines bisherigen Skins auf, falls du ihn später wiederherstellen möchtest. **Hochladen** ändert das Java-Profil und lässt die lokalen Einstellungen unverändert. Die Änderung kann mit etwas Verzögerung sichtbar werden. [Hinweise zum Hochladen (FR)](../COMPTES.md#changer-le-skin-de-j1)

**Um auf diesem Batocera-PC den offiziellen Skin anzuzeigen**, öffne das Raster für Spieler 1, wähle die erste Kachel **Konto-Skin** und dann **Lokal anwenden**. Das ist die Standardeinstellung. Ein zuvor gewähltes lokales Outfit kann den neuen Skin verdecken, bis du wieder diese Kachel wählst.

#### Lokale Outfits für die Spieler wählen

Ein Skin ändert das Aussehen deiner Figur, Texturen verändern die Welt. **Jeder Spielername behält auf diesem PC sein Outfit in allen Modi.** Nach dem Update übernimmt der Launcher die Garderobe aus Klassisches Minecraft. Gab es dort keine, nutzt er die neueste unter den installierten Modi. Die bisherigen Dateien bleiben erhalten.

1. Öffne **EINSTELLUNGEN → Skins** oder drücke im Hauptmenü oder in den **EINSTELLUNGEN** **LB / L1** oder **F1**. Der erste Name ist vorausgewählt. Wähle mit **Oben / Unten** den Spieler und öffne das Raster mit **A / Kreuz** oder **Eingabe**.
2. Durchsuche die **24 Vorschaubilder pro Seite** (8 Spalten × 3 Zeilen) mit dem Steuerkreuz oder den Pfeiltasten. Wechsle die Seite mit **LB / RB** auf Xbox, **L1 / R1** auf PlayStation oder **F1 / F2** auf der Tastatur. **X / Quadrat** oder **F5** springt zum nächsten Paket.
3. Drücke **A / Kreuz** oder **Eingabe**, um ein Outfit zu wählen, Skins zu aktivieren und zur Liste zurückzukehren. **B / Kreis** oder **Esc** schließt das Raster ohne Änderung. Wiederhole das für die anderen Spieler.
4. In der Namensliste speicherst du mit **Start / Options** oder **F8** die lokale Auswahl aller Spieler. **B / Kreis** oder **Esc** verwirft nicht gespeicherte lokale Änderungen. Bei der ersten Aktivierung wird CustomSkinLoader heruntergeladen.
5. Wähle im Hauptmenü **SPIELEN** und drücke **Start**, falls CLauncher erscheint. Jeder Gast muss beim Beitritt den richtigen Namen wählen. Drücke in der Welt **auf dem Steuerkreuz nach oben** oder **F5**, um deine Figur erst von hinten, dann von vorn zu sehen. Ein dritter Druck stellt die gewohnte Ansicht wieder her.

**Schnellauswahl ohne Raster** · Auf einem Spielernamen wechselst du mit **Links / Rechts** das Outfit und mit **RB / R1** oder **F2** zum nächsten Paket. In der Zeile über dem ersten Namen schaltet **Links / Rechts** die Skins für alle Spieler ein oder aus.

Der Katalog bietet **147 Skins in 14 Sammlungen**. Der Launcher installiert 129 direkt. Deine bisherigen Einstellungen und eigenen PNGs bleiben in der Garderobe erhalten. Um von Mario zu Spider-Man zu wechseln, wähle den Namen mit dem Mario-Skin und drücke einmal **R1 / F2**.

| Enthaltene Sammlung | Skins |
| --- | --- |
| Videospiele | Mario, Bowser, Link, Yoshi, Zelda, Toad, Wario, Waluigi, Shy Guy, Donkey Kong, Samus Aran, Mega Man, Sonic, Reimu Hakurei, Ayano Aishi, Yuri (DDLC), Link mit Schild, Link in Blau |
| Comics | Spider-Man, Batman, Iron Man, Captain America, Deadpool, Groot, Joker, Miles Morales, Loki, Venom, Cyclops, Wolverine, Captain America 2 |
| Manga und Spiele | Goku Super Saiyan, Luffy, Ash, Retro-Yoshi, Reiter, Azurmagier, Hu Tao, Son Goku, Naruto Uzumaki, Itachi Uchiha, Roronoa Zoro, Zenitsu Agatsuma, Ayanokoji, Schülerin in Rot, Scharlachrot, Saber in Rüstung |
| Zeichentrick | Homer Simpson, Taz, Winnie, Minion, Rick Sanchez, Peter Griffin |
| Abenteuer | Stormtrooper, Skelettpirat, Flieger, Zombie, Edler Herobrine, Lederrüstung, Piratenfrosch, Ghostface, Piratenkapitän, Netherkönig, Maskensoldat, Schmied, Holzfäller, Goldschatten, Entdecker, Held mit Umhang, Fuchsmagier, Alter Weiser, Weiser in Toga, Nachtmaske, Offizier in Khaki |
| Tiere und Feste | Weihnachtsmann, Weihnachtselfe, Festtagspinguin, Ronald, Riesenpanda, Doge, Neko, Rosa Neko, Schneemann, Gorilla, Schwarze Katze, Pinguin mit Schal, Weihnachtsente, Grinch, Weihnachtssteve, Grauer Schal, Weihnachtsmütze, Affe mit Brille |
| Stile | Rote Jacke, Pastellrosa, Gentleman, Rote Krawatte, Goldkette, Awesome Boy, Galaxy Girl, GamerFleet, Jazzghost, Jenny Belle, Verity, Fliege, Rosa Kleid, Beige Strickjacke, Rosa Haare, Schwarze Schürze, Cremefarbene Jacke |
| Kurioses | Katze im Anzug, Hühnerzombie, Eleganter Fuchs, Fuchspyjama, Rosa Zombie, Steve in Toga, Kürbis, Pilotenente, Hühnersteve, Agent Huhn |
| Streetwear | Schwarzer Anzug, Blauer Hoodie, Sonnenbrille, Weißes T-Shirt, Spinnenhoodie, Gothic-Stil, Neon-Creeper, Oranges Outfit, Grüne Zöpfe, Portugal Nr. 7 |

Hast du `Skins-26.zip` bereits kopiert, kannst du die Datei liegen lassen. Die Garderobe blendet bekannte Duplikate aus den ZIP-Dateien aus und behält das aktuelle Outfit jedes Spielers bei. Für eine gesonderte Variante lege ihre PNG-Datei in `skins/mes-skins/` ab.

Beim ersten Öffnen lädt die Garderobe die übrigen 18 PNGs von den Autoren, prüft sie und speichert sie im Cache. **Klassiker**, **Fantasy** und **Agenten** verwenden Werke von [Alexander Tkachev](https://github.com/sasha-tkachev/minecraft-skins) und den [Ingenieur von Melanie Meier](https://github.com/MelanieMeier/minecraft-wardrobe). **Tiere** und **Stadt** stammen von [SkinStash](https://handmadeskins.com/about/). Der Launcher lädt die Outfits mit [CustomSkinLoader](https://modrinth.com/mod/customskinloader).

**Eigene Skins hinzufügen.** Kopiere dein Paket ohne Entpacken nach `/userdata/saves/minecraft/skins.zip`. Du kannst PNGs oder mehrere ZIPs auch in `/userdata/saves/minecraft/skins/mes-skins/` ablegen. Java-PNGs mit 64 × 64 und ältere mit 64 × 32 Pixeln werden unterstützt. Öffne die Auswahl erneut. Jede ZIP-Datei gibt der Sammlung ihren Namen, `skins.zip` erscheint als **Mein Paket**.

Alte Dateien unter `/userdata/saves/minecraft/skins/<pseudo>.png` sind weiterhin als **Eigenes PNG** verfügbar. Der Launcher speichert die gewählten Kopien in `catalogue/vestiaire/`, ohne die Originale zu verändern. Änderst du deinen CLauncher-Namen oder fügst im Spiel einen neuen Gast hinzu, beende das Spiel und öffne die Garderobe erneut, um das Outfit zu wählen. Jeder PC nutzt seine eigenen Dateien.

### 3D-Figuren

Diese experimentelle Option nutzt [Better Player Model 1.1.6](https://github.com/Zhop0rez/BetterPlayerModel/releases/tag/v1.1.6) für Fabric 26.3. Die Garderobe bietet **34 Modelle ab der Installation** (vier eigene Entwürfe des Projekts und 30 YSM-Modelle) sowie **22 zusätzliche Figuren** in **Wine Fox & Friends**. Raster und große Vorschau zeigen jede Figur von Kopf bis Fuß in einer festen Haltung ohne Shader-Effekte.

| Ritter | Waldläuferin | Magier | Entdecker |
| --- | --- | --- | --- |
| ![Ritter](../modeles-3d/chevalier.png) | ![Waldläuferin](../modeles-3d/rodeuse.png) | ![Magier](../modeles-3d/mage.png) | ![Entdecker](../modeles-3d/explorateur.png) |

1. Öffne unter **Einstellungen → Skins** die **3D-Figuren** mit **Y / Dreieck** oder **F7**.
2. Für die zusätzlichen Figuren wähle **Wine Fox & Friends** unten rechts auf der ersten Seite und bestätige mit **A / Kreuz** oder **Eingabe**. Der Launcher lädt die Sammlung einmalig herunter (ca. 10 MiB), erstellt die Vorschaubilder auf diesem PC und öffnet ihre erste Seite. Dieselbe Kachel bringt dich dorthin zurück.
3. Wähle den Platz für Spieler 1 bis 4 mit **LB / RB**, **L1 / R1** oder **F1 / F2**. Blättere mit dem Steuerkreuz und bestätige die Figur mit **A / Kreuz** oder **Eingabe**. Du kannst an einzelnen Plätzen den gewohnten Skin behalten. Das Modell ist auch mit Microsoft-Konto an den jeweiligen Platz in Couchcraft gebunden.
4. Speichere mit **Start / Options** oder **F8**. Bei der ersten Aktivierung werden die Mod und Fabric API vorbereitet. Starte dann eine Welt und betrachte die Figur mit **F5** von außen. Das Modell kann einige Sekunden zum Laden brauchen.
5. Um die ursprünglichen Skins und Effekte wiederherzustellen, kehre zum 3D-Raster zurück, drücke **X / Quadrat** oder **F5** und speichere. Du kannst auch für einen einzelnen Platz **Standard-Skin** wählen.

**Kompatibilität.** Du kannst YSM-Modelle und PNG-Skins in derselben Partie kombinieren. Unter **Einstellungen → Start und Grafik** behält **Spieleranimationen → Flüssig** die flüssigen Animationen für PNG-Skins bei und passt Gehen, Rennen, Werkzeugschläge und Blockabbau an kompatible 3D-Modelle an. Das Ergebnis ist experimentell und variiert je nach Modell. **Klassisch** stellt die Originalanimationen jedes Modells wieder her, ohne die Outfits zu ändern. Körper in der Egoperspektive und Skin-Relief lassen sich pro Spieler einstellen.

Die Modelle der Garderobe werden auf dem Client geladen. Der Launcher sendet sie weder an den Server noch an das Java-Profil. Andere PCs können daher die gewohnten Skins anzeigen. Die Spielergrenze der Karte gilt weiterhin.

**Spielervorschau im Spiel.** Better Player Model kann oben links eine kleine Kopie der Figur anzeigen. Der Launcher blendet sie standardmäßig aus. Um sie einzublenden, wähle unter **Einstellungen → Start und Grafik → Spielervorschau** den Wert **Ja** und übernimm ihn. Das gilt für alle Modi mit 3D-Modell und wird bei jedem Spielstart erneut angewendet. FPS, Außenansicht und Vorschaubilder der Garderobe sind davon unabhängig.

**Enthaltene YSM-Sammlung.** Drücke im 3D-Raster den rechten Stick (**R3 / RS** oder **F6**), um die 30 YSM-Modelle auf fünf Seiten anzuzeigen. Drücke erneut oder gehe zurück, um wieder alle Modelle zu sehen. Die Auswahl für alle vier Spieler bleibt beim Filtern erhalten. Beim Start werden nur die ausgewählten Figuren geladen.

- **Zum Ausprobieren zu viert** wähle Mili, AnAn, Vivi und Gemini Glace. Um zwei Spieler gut zu unterscheiden, probiere den schwarzen und den weißen Fuchs. Gemini Glace hat eine 256-Pixel-Textur, Gemini Étoiles eine mit 1.024 Pixeln.
- **Star Bai (Sta)** findest du in Wine Fox & Friends außerhalb des YSM-Filters. Ist die Sammlung bereits installiert, werden die 22 Ganzkörperansichten beim ersten Öffnen lokal neu erstellt, ohne die Modelle erneut herunterzuladen.
- **Offline** stehen alle mitgelieferten Vorschaubilder direkt nach der Installation zur Verfügung. Fehlt bei einer älteren Installation das Bild von Changli, Escanor, Sun Wukong oder Tokai Teio, kann eine Ersatzansicht von 9Minecraft geladen und auf diesem PC gespeichert werden.
- [Die 30 geprüften Einträge und Vorschauen (FR)](../modeles-3d/SELECTION.md) · [Urheber und Weitergabebedingungen (FR)](../modeles-3d/ysm/CREDITS.md). Einige Modelle dürfen nur nichtkommerziell verwendet werden.

**Eigenes Modell importieren.** Lege eine vertrauenswürdige `.ysm`-Datei von höchstens 16 MiB in `/userdata/saves/minecraft/skins/mes-modeles-3d/` ab. Für die Vorschau füge eine gleichnamige PNG-Datei hinzu. Schließe die Garderobe und öffne sie erneut. Die Mod liest die Datei beim Spielstart. Erkennt sie das Format nicht, bleibt der gewohnte Skin erhalten.

**Wine Fox & Friends.** Die Figuren stammen aus der Pure-Java-Version der Mod. Die Sammlungsdateien bleiben auf dem PC. Der Launcher prüft jeden Abschnitt vor dem Zwischenspeichern. Er behält Modelle, Texturen, Animationen, 28 Geräusche, Urheberangaben und Lizenzen bei. Die 26 Musikdateien sind vom Download ausgeschlossen. Der Aufruf einer Schallplatte im Spiel bei einer MoMo-Animation ist deaktiviert. Die Tänze bleiben erhalten. Geräusche hängen von Outfit und Aktion ab. Für die Sitzung werden nur die ausgewählten Figuren vorbereitet.

**Optionale vollständige JAR-Datei.** Falls du die vollständige Datei schon hast, kopiere sie nach `/userdata/saves/minecraft/catalogue/imports/better-player-model-pure-java-1.1.6-26.3.jar`. Der Launcher prüft ihren SHA-256-Wert und lädt sie bevorzugt und unverändert, auch wenn die automatische Variante im Cache liegt. Die Figuren stehen dann direkt mit den Klängen der lokalen Datei zur Verfügung.

**Test auf Batocera.** Beginne mit einer klassischen Welt, weise vier verschiedene Modelle zu und lass jeden Controller mit Start beitreten. Stelle die Spieler nebeneinander, wechsle in die Außenansicht und lass jeden Spieler gehen und springen. Prüfe die drei anderen Ansichten. Lass dann einen Gast die Partie verlassen und wieder beitreten. Wiederhole den Test gegebenenfalls mit Omega Iris. Der simulierte Test mit vier Ansichten prüft Zuordnungen und den Erhalt der Animationen. Grafik und Leistung auf echter Hardware sind noch zu bestätigen.

### Gemeinsame Grafik für alle Spielmodi

Öffne **EINSTELLUNGEN → Start und Grafik**. Du kannst im Hauptmenü oder in den **EINSTELLUNGEN** auch **L3**, **R3** oder **F6** drücken. Ist ein Stick als Hotkey belegt, nutze den anderen. Die Auswahl gilt für alle Modi auf diesem PC. Alle Ansichten teilen sich ein Grafikprofil. **Körper in Ego-Sicht** und **3D-Skins** lassen sich für Spieler 1 bis 4 einzeln einstellen. Die Spielergrenze jedes Abenteuers gilt weiterhin.

In der zweiten Zeile **Grafikprofil** stehen drei Optionen zur Wahl. Bestätige mit **A / Kreuz** oder **Eingabe**. Deine FPS- und VSync-Einstellungen kannst du bei allen Profilen beibehalten.

| Profil | Darstellung | Sichtweite allein | Sichtweite zu zweit bis viert | Simulationsdistanz |
| --- | --- | --- | --- | --- |
| Benutzerdefiniert | Deine Auswahl von Grafikengine, Texturen und Shadern | Nach Einstellung | Nach Einstellung | Wie im Spiel |
| Realistisch | Texturen nach Wahl, Derivative 26.5 und OpenGL | 16 Chunks | 12 Chunks | 8 Chunks |
| Ultrarealistisch | Texturen nach Wahl, höhere Sichtweite und Zerstörungseffekte mit Physics Mod | 32 Chunks | 16 Chunks | 12 Chunks |

**Bäume, Gras und Blöcke ändern**

1. Wähle unter **Einstellungen → Start und Grafik → Grafikprofil** entweder **Realistisch** oder **Ultrarealistisch**.
2. Gehe nach unten zu **Texturen**. Probiere **rotrBLOCKS 128x · 3D** für plastisches Laub. Zu viert beginne mit **Realistisch** und der sparsameren Variante **rotrBLOCKS 128x · 2D**. **ModernArch 128x** eignet sich für moderne Bauten, **Optimum Realism 64x** für detailreiche Blöcke.
3. Hast du ein anderes Paket als Patrix gewählt, stelle **Patrix-Kreaturen** direkt unter **Texturen** ein. Lass **Ja** (Standard) stehen, um beispielsweise Patrix-Tiere mit rotrBLOCKS-Laub zu kombinieren. **Nein** behält die Kreaturen des gewählten Pakets oder Spiels bei.
4. Bestätige mit **A / Kreuz** oder **Eingabe**. Bei rotrBLOCKS bestätige die Bedingungen des Autors. Der Launcher merkt sich für **Realistisch**, **Ultrarealistisch** und **Benutzerdefiniert** jeweils ein eigenes Paket.

Die Einstellung **Patrix-Kreaturen** gilt für beide realistischen Profile. Mit **Ja** lädt der Launcher bevorzugt die Modelle, Texturen und Varianten der Kreaturen aus dem Patrix-Archiv. Er bereitet sie auf deinem PC vor und lässt die Original-ZIP-Dateien unverändert. Blöcke und Vegetation stammen weiterhin aus dem gewählten Paket. Das Ergebnis im Spiel muss noch überprüft werden. Das standardmäßig vorgeschlagene Komplettpaket [Patrix 32× Basic](https://www.curseforge.com/minecraft/texture-packs/patrix-32x/files/9400829) enthält die Kreaturen bereits. Deshalb wird diese Zeile bei Auswahl des Pakets ausgeblendet. Für das Outfit deines Spielers öffne [**Einstellungen → Skins**](#skins-auswählen).

Unabhängig vom Paket behalten beide realistischen Profile [Derivative](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166), Lithium, Continuity (Korrektur der Glasscheiben), Entity Model Features (EMF) und Entity Texture Features (ETF) bei. Auch die Distanzen, die Spieleranimationen und die Physik des Profils bleiben unverändert.

Derivative nutzt weiterhin Normal Maps für Oberflächendetails. Specular Maps und Parallaxeneffekte bleiben deaktiviert, um die von [Darknior](https://github.com/Darknior/Bato-Minecraft/blob/v0.5.1/docs/ultra-realism.md) gemeldeten roten Artefakte zu vermeiden. Das [Modul für die Sichtweite](../bridge/distance/RenderDistance.java) reagiert auf den Wechsel zwischen einer und mehreren lokalen Ansichten. Spieler im Netzwerk allein lösen diesen Wechsel nicht aus. Der Server kann die Sichtweite begrenzen. Die Leistung zu viert muss auf Batocera noch gemessen werden.

**Spieleranimationen.** Öffne **Einstellungen → Start und Grafik → Spieleranimationen**, wähle **Flüssig** und bestätige **Anwenden** mit **A / Kreuz** oder **Eingabe**. Drücke in der Spielwelt **Steuerkreuz nach oben** oder **F5** und bewege dich, um deine Figur in Aktion zu sehen. Zum Deaktivieren der Mod wechsle zurück zu **Klassisch** (Standard) und übernimm die Auswahl.

Der Launcher lädt [Smooth Player Animations 2.1.0+26.3 für Fabric](https://modrinth.com/mod/smoothplayeranimations/version/F86g7aQe) (`spa_packs`) und bei Bedarf Fabric API herunter. Der Port liefert diese JAR-Dateien nicht mit. Die Einstellung wirkt auf dem Client für alle Ansichten und Modi dieses PCs, mit und ohne Patrix.

- **PNG-Skin** · Smooth Player Animations animiert Gehen, Rennen und Springen, auch wenn ein anderer Spieler ein 3D-Modell verwendet.
- **3D-Modell** · Nutzt mindestens ein Platz ein Modell, fügt der Launcher bei der Einstellung **Flüssig** auch `couchcraft-motion.jar` hinzu. Diese experimentelle Erweiterung animiert Arme und Beine beim Gehen und Rennen. Sie animiert auch den Schlagarm beim Schlagen mit einem Werkzeug oder beim Abbauen eines Blocks, im Stehen wie im Gehen. In der Egoperspektive gilt die Bewegung auch für die von Better Player Model separat dargestellten Hände. Das Ergebnis hängt vom Modell ab. Essen, Trinken, Bogenschießen und andere besondere Aktionen behalten ihre ursprünglichen Animationen, ebenso wie inkompatible Modelle.

Bei **Flüssig** lädt der Launcher auch [Couchcraft Animations](../bridge/animations/SharedViews.java). Diese Korrektur erhält die Bewegungen in jeder Ansicht, wenn Couchcraft von einem Spieler zum nächsten wechselt. Hast du bereits **Flüssig** gewählt, genügt ein Launcher-Update. Zum Testen lass Spieler 1 rennen, während Spieler 2 mit einer Spitzhacke gräbt. Beobachte beide Ansichten, wechsle mit **F5** die Kamera und wiederhole den Test mit vertauschten Rollen. Die Darstellung im Splitscreen muss auf Batocera noch bestätigt werden.

Meldet Klassisches Minecraft einen Konflikt bei den Animationen, schließe das Spiel und verschiebe die betroffenen alten JAR-Dateien aus `/userdata/saves/minecraft/mods/` in einen anderen Ordner. Suche nach den Kennungen `smoothplayeranimations`, `smoothplayeranimations_lv2` und `mc_motion_matching`. Starte das Spiel anschließend neu.

**Körper in der Egoperspektive und 3D-Skins.** Beide Effekte sind unabhängig und stehen standardmäßig auf **Nein**. Unter **Einstellungen → Start und Grafik** änderst du mit **Links / Rechts** in der jeweiligen Zeile die Einstellung für alle Spieler. So passt du einen Effekt für einzelne Plätze an.

1. Wähle die Zeile des Effekts aus und öffne **Pro Spieler** mit **Y / Dreieck** oder **F2**.
2. Wähle mit **Oben / Unten** einen Platz von **Spieler 1** bis **Spieler 4**. Ändere den Wert mit **Links / Rechts**. Mit der Maus klickst du auf den gewünschten Platz.
3. Kehre mit **Y / Dreieck** oder **F2** zur Liste zurück, um den anderen Effekt einzustellen. Im Einstellfeld verwirfst du mit **B / Kreis** oder **Esc** die Änderungen dieser Zeile.
4. Drücke **A / Kreuz** oder **Eingabe**, um deine Auswahl für alle Modi zu übernehmen. Du kannst zum Beispiel den Körper für Spieler 1 und 2 einblenden und das Relief nur für Spieler 2 aktivieren.

Mit **Körper in Ego-Sicht** siehst du deine Figur, wenn du nach unten schaust. Bei einem YSM-Modell ist dieser Effekt experimentell. Er blendet deinen Kopf nur in deiner eigenen Egoperspektive aus. Andere Spieler sehen weiterhin deine ganze Figur. Stört dich ein Zubehörteil, deaktiviere den Effekt für deinen Platz. Die Darstellung zu viert muss auf Batocera noch bestätigt werden.

**3D-Skins** verleiht den auf die äußere Schicht eines PNG-Skins gezeichneten Details Tiefe. YSM-Modelle behalten unabhängig von dieser Einstellung ihre ursprüngliche Form. Drücke **Steuerkreuz nach oben** oder **F5** und betrachte deine Figur aus der Nähe schräg von vorn. Vergleiche bei **Videospiele** zum Beispiel Links Tunika mit Marios Latzhose. Die Tunika bedeckt einen größeren Teil des Oberkörpers. Ein Skin ohne zweite Schicht bleibt flach.

Bei Fabric 26.3 liefert CustomSkinLoader 15.2 bereits eine Textur, die 3D Skin Layers 1.12.0 lesen kann. Sind **3D-Skins** und **Spieleranimationen → Flüssig** gleichzeitig aktiv, ergänzt der Launcher automatisch [Couchcraft Relief](../bridge/relief/AnimatedLayers.java). Dadurch folgen die erhabenen Details der PNG-Skins den Bewegungen, auch wenn andere Spieler ein 3D-Modell verwenden. Die Erweiterung läuft auf dem Client und lässt PNGs und Originalmods unverändert. Behalte zum Vergleichen denselben Skin und stelle nur die Animationen auf **Klassisch**. Die Darstellung im Spiel muss auf Batocera noch bestätigt werden.

**Vorschauen vergleichen.** Wähle unter **Start und Grafik** die Zeile **Grafikprofil**, **Complementary-Shader**, **Texturen**, **Sichtweite** oder bei aktivem Shader **Shader-Qualität**. Drücke **Y / Dreieck** oder **F2**, um die jeweilige Vorschau zu vergrößern. In dieser Ansicht blätterst du mit **Links / Rechts** durch die Werte dieser einen Einstellung, ohne sie zu übernehmen. Mit **B / Kreis** oder **Esc** kehrst du zum Formular zurück.

Die Bilder der Autoren und von Darknior vermitteln einen Eindruck von der Darstellung, die auf deinem PC abweichen kann. Die Beispiellandschaft bei **Realistisch** zeigt den Shader Derivative. Der Autor macht keine Angaben zu den Texturen im Bild. Bei Sichtweite und Qualität veranschaulichen Schaubilder die Unterschiede. Andere Einstellungen wie das FPS-Limit haben weiterhin eine Erklärung ohne Vorschau.

**Eigene Screenshots anzeigen.** Drücke in Minecraft **F2**. Beim nächsten Öffnen des Launchers dient dein letzter Screenshot als Vorschau für das auf diesem PC gewählte Profil, das Paket, die Animationen und die Spielereffekte. Bei **Benutzerdefiniert** müssen auch die übrigen Grafikeinstellungen übereinstimmen. Um zwei Pakete zu vergleichen, nimm die Screenshots am selben Ort auf.

Die Originale bleiben in `screenshots/` und keine Aufnahme wird ins Internet übertragen. Der Launcher legt Kopien in `/userdata/saves/minecraft/catalogue/graphismes/` ab und behält für **Benutzerdefiniert** die acht neuesten (`custom-<empreinte>.png`). Die alte Kopie `custom.png` bleibt auf der Festplatte. Drücke im Spiel erneut F2, um den aktuellen Einstellungen ein Bild zuzuordnen.

**Wellen und Physik.** Ultrarealistisch verwendet die [öffentliche Version von Physics Mod 3.2.8](https://modrinth.com/mod/physicsmod/version/jTBmURC6). Für die Ocean-V3-Wellen aus dem Beispiel benötigst du deine eigene Kopie von `physics-mod-pro-v190b-fabric-mc-26.3.jar` in `/userdata/saves/minecraft/catalogue/imports/`. Wende Ultrarealistisch erneut an. Der Launcher prüft die Datei, bereitet die Ocean-V3-Variante von Derivative auf deinem PC vor und behält das Originalarchiv. Für die Rückkehr zur öffentlichen Version entferne die Pro-JAR-Datei aus dem Importordner und bestätige das Profil erneut. Der Launcher liefert die Pro-Version nicht mit.

**Ausnahmen.** Anaglyph, Tales of Silta, Rule Zero und City of the Dead behalten ihre eigenen Ressourcen und aktivieren die beiden realistischen Profile nicht. In den anderen Modi kommst du mit **Benutzerdefiniert** zu den folgenden manuellen Einstellungen zurück. Die von beiden Profilen ergänzten JAR-Dateien bleiben auf die temporären Sitzungen beschränkt.

Sobald du **Links / Rechts** drückst, erklärt der rechte Bereich den ausgewählten Wert. So kannst du die Möglichkeiten vor der Bestätigung vergleichen. Das Update behält deine gemeinsamen Einstellungen bei. Falls du noch individuelle Einstellungen pro Abenteuer hattest, übernimmt der Launcher die von **Klassisches Minecraft**.

| FPS-Anzeige | Vertikale Synchronisierung |
| --- | --- |
| ![Dauerhafte FPS-Anzeige](../interface/fps.jpg) | ![VSync aktivieren](../interface/vsync.jpg) |

1. Wähle mit **Oben / Unten** eine Einstellung und ändere ihren Wert mit **Links / Rechts**. Für einen ersten Versuch zu viert wähle **Reimagined**, **Mittel**, **12 Chunks** und **OpenGL**.
2. Drücke **A / Kreuz** oder **Eingabe**, um die Komponenten herunterzuladen und zu überprüfen. Mit **B / Kreis** oder **Esc** verwirfst du die aktuellen Änderungen. Bei einem Downloadfehler bleibt die bisherige Auswahl erhalten.
3. Wähle im Hauptmenü **SPIELEN**. Öffnet sich CLauncher, behalte **26.3** und **Fabric** bei und drücke **Start**. Sobald Spieler 1 die Welt geladen hat, drückt jeder Gast **Start**. Um die Last zu verringern, probiere 8 Chunks, niedrige Qualität oder Omega ohne Shader.
4. Um die Grafik für alle Modi zurückzusetzen, öffne erneut **EINSTELLUNGEN → Start und Grafik** und drücke **X / Quadrat** oder **F5**, danach **A**. Deine Einstellung zum Direktstart bleibt unverändert. Bei einem installierten Eintrag dient X / F5 dem Aktualisieren.

| Einstellung | Optionen und Grenzen |
| --- | --- |
| Engine | Das klassische Couchcraft verwendet die gewohnte Darstellung. Omega ergänzt Sodium für das Gelände und Iris für die Shader. Probiere Omega ohne Shader, um die Leistung zu viert zu vergleichen. |
| Shader | [Reimagined](../interface/shaders.jpg) behält die würfelförmigen Wolken bei. Unbound lässt Himmel und Wasser realistischer erscheinen. Beide aktivieren Omega. Bei Rule Zero bleiben Shader deaktiviert. |
| Qualität | Wirkt sich nur auf Shader aus. Schatten reichen bei Niedrig bis zu 96 Blöcke weit, bei Mittel 128, bei Hoch 192 und bei Ultra 224. Hoch ergänzt Schatten für Kreaturen. Ultra fügt unter anderem farbiges Licht und Pfützen hinzu. |
| Nachthelligkeit | **Natürlich** (Standard) behält die Helligkeit des Shaders bei. Probiere **Leicht aufgehellt**, **Hell** oder **Sehr hell**, um die Spieler nachts besser zu erkennen. |
| Schärfentiefe | Nur bei **Realistisch** und **Ultrarealistisch**. **Scharfer Vordergrund** (Standard) misst die Entfernung an neun Punkten pro Ansicht. Die Figur und die ersten fünf Blöcke bleiben im scharfen Bereich. Der Fokus passt sich sanft der Umgebung an und die Unschärfe in der Ferne bleibt begrenzt. **Filmisch** stellt dein Ziel scharf und lässt Vorder- und Hintergrund verschwimmen. **Leicht** behält diesen Fokus bei und reduziert die Stärke der Unschärfe auf 20 %. **Aus** schaltet den Effekt ab. |
| Texturen | Vanilla, Faithful 32x und 64x, Stay True Updated, Optimum Realism 64x, rotrBLOCKS 128x in 2D oder 3D und ModernArch 128x. „Spielpakete“ behält deine Pakete im Modus Klassisches Minecraft bei und verwendet in den anderen Modi Vanilla. Anaglyph, Tales of Silta, Rule Zero und City of the Dead behalten immer ihre eigenen Ressourcen. |
| Sichtweite | Spieleinstellung, 8, 12, 16, 24 oder 32 Chunks. Die Simulationsdistanz bleibt unverändert. |
| Spieleranimationen | **Klassisch** (Standard) behält die Bewegungen des Spiels und der 3D-Modelle bei. **Flüssig** aktiviert Smooth Player Animations für PNG-Skins und passt Gehen, Rennen, Werkzeugschläge und Blockabbau an kompatible 3D-Modelle an (experimentell). |
| Körper in Ego-Sicht | [First-person Model 2.8.0](https://modrinth.com/mod/first-person-model/version/habJ03jb) mit Not Enough Animations 1.12.8 und Fabric API. Wähle die Spieler mit **Y / Dreieck** oder **F2**. Im Spiel wirkt **F6** auf alle aktivierten Ansichten. Experimentelle Unterstützung für YSM-Modelle. |
| 3D-Skins | [3D Skin Layers 1.12.0](https://modrinth.com/mod/3dskinlayers/version/Dt9uLOmM) verleiht der äußeren Schicht von PNG-Skins Tiefe. Wähle die Spieler mit **Y / Dreieck** oder **F2**. YSM-Modelle haben bereits eine eigene räumliche Form. |
| Grafik-API | Spieleinstellung, OpenGL oder Vulkan. Vulkan aktiviert Omega. Die Wahl ist eine Vorgabe für das Spiel und hängt von Hardware und Treiber ab. Der Port behält die Eingabesteuerung über X11 / XWayland bei. |
| FPS anzeigen | **Immer** zeigt den integrierten FPS-Zähler von Minecraft während der Partie an. Mit der Option **Mit F3** erscheint er nur in der Debug-Ansicht. **Spieleinstellung** stellt die Einstellung des jeweiligen Modus wieder her. |
| VSync (Bildabgleich) | **Ein** vermindert Bildrisse beim Drehen der Kamera. **Aus** kann die Reaktionszeit verkürzen. **Spieleinstellung** stellt die Einstellung des jeweiligen Modus wieder her. |
| [FPS-Limit](../interface/limite-fps.jpg) | **30, 60, 90 oder 120 FPS** begrenzen die Anzahl der pro Sekunde berechneten Bilder. **Unbegrenzt** hebt das Limit von Minecraft auf. **Spieleinstellung** stellt den vorherigen Wert jedes Modus wieder her. |

**Falls Spieler 2 nachts ganz schwarz erscheint**, probiere **Einstellungen → Start und Grafik → Nachthelligkeit → Hell** und bestätige mit **Anwenden**. Die Zeile erscheint bei **Realistisch** und **Ultrarealistisch** (Derivative oder Derivative-Pro). Bei **Benutzerdefiniert** aktiviere zunächst **Complementary Reimagined** oder **Unbound**. Die Einstellung gilt für alle Ansichten und lässt den Gammawert des Spiels unverändert. In Modi ohne Shader wie Rule Zero bleibt sie wirkungslos.

**Ist deine Waffe in der Egoperspektive unscharf**, wähle **Einstellungen → Start und Grafik → Schärfentiefe → Scharfer Vordergrund** und bestätige mit **Anwenden**. Du kannst First-person Model und deine Animationen beibehalten. Für diese Einstellung, die für alle Ansichten gilt, bereitet der Launcher auf deinem PC eine Variante von Derivative aus dem geprüften ZIP-Archiv vor. Das Original bleibt unverändert und du brauchst keinen zusätzlichen Download. In der Rückansicht berücksichtigt der Shader auch die Entfernungen links und rechts der Figur, damit die Kamera nicht auf den Kopf fokussiert. Der Shader begrenzt den Unschärferadius auf zwei Pixel und behält einen Anteil des scharfen Bildes bei. Um nur diesen Effekt zu vergleichen, wähle **Aus**, starte das Spiel erneut und ziele auf denselben Block.

FPS-Anzeige, VSync und FPS-Limit sind voneinander unabhängig. Alle drei stehen standardmäßig auf **Spieleinstellung**, um die Einstellungen des jeweiligen Modus zu erhalten. Der Port verwendet `debug-profile.json` für den Zähler sowie `enableVsync` und `maxFps` in `options.txt` für die Synchronisierung und das Limit. Nach der Bestätigung gelten die Einstellungen beim nächsten Start des Modus.

**Bei einem Fernseher mit 60 Hz** starte mit [60 FPS](../interface/limite-fps.jpg). Zu viert gilt das Limit für das gesamte Fenster. Schwankt die Bildrate stark zwischen 30 und 60 FPS, probiere 30 FPS für einen gleichmäßigeren Bildablauf. Selbst mit **Unbegrenzt** können VSync oder der Treiber die angezeigte Bildrate noch begrenzen.

**Um zwei Einstellungen zu vergleichen**, aktiviere **FPS anzeigen → Immer**. Warte, bis das Gelände geladen ist. Notiere die Bilder pro Sekunde und drehe die Kamera. Beende das Spiel, ändere nur eine Option und kehre mit derselben Spielerzahl an denselben Ort zurück. Im Splitscreen geben die FPS an, wie flüssig das gesamte Fenster läuft. Beim klassischen Couchcraft kann der Zähler in mehreren Ansichten erscheinen. Schau bei Omega zuerst in die Ansicht von Spieler 1.

Wähle bei **Benutzerdefiniert** in der Zeile **Texturen** das Paket [Faithful 32x](https://modrinth.com/resourcepack/faithful-32x) für mehr Details oder [Stay True Updated](https://www.curseforge.com/minecraft/texture-packs/stay-true-updated/files/10464448) für andere Holzarten und Pflanzen. In SuwLeBalais 16×-Portierung von Stay True ignoriert Minecraft 26.3 sieben Blockdateien mit Leerzeichen im Namen. Das Profil Benutzerdefiniert fügt weder OptiFine noch Continuity hinzu. Verbundene Texturen müssen noch getestet werden.

#### Detaillierte Texturen

![3D-Laub von rotrBLOCKS unter Start und Grafik auswählen](../interface/textures.jpg)

Wähle **Einstellungen → Start und Grafik → Texturen**. Blättere mit **Links / Rechts** durch die Optionen und bestätige mit **A / Kreuz** oder **Eingabe**. Der Launcher lädt das gewählte Paket vom Autor herunter, prüft Größe und Prüfsumme und legt es im Cache ab. Aktivierst du **Patrix-Kreaturen**, lädt er bei Bedarf auch Patrix herunter. Die Änderung gilt ab dem nächsten Start. Es entsteht weder ein neuer Spielmodus noch eine Kopie der Welt.

| Kostenloses Paket für Java 26.3 | Download | Tipps |
| --- | ---: | --- |
| [Faithful 64x, Release 15](https://modrinth.com/resourcepack/faithful-64x/version/6QfM0mZq) | 18,5 MiB | Nur im Profil Benutzerdefiniert. Bewahrt den ursprünglichen Stil mit feineren Details. Ein guter Einstieg zu viert. |
| [Optimum Realism 64x, R4.2.3](https://modrinth.com/resourcepack/optimum-realism/version/7L50ruc8) | 74,5 MiB | Realistische Blöcke. Einige [erweiterte Effekte](https://optimumrealism.com/installation) erfordern zusätzliche Mods, die der Port nicht installiert. |
| [rotrBLOCKS 128x, V89 2D](https://modrinth.com/resourcepack/rotrblocks/version/gYECQJlq) | 188,6 MiB | Flaches Laub, für den Einstieg im Splitscreen empfohlen. |
| [rotrBLOCKS 128x, V89 3D](https://modrinth.com/resourcepack/rotrblocks/version/QKS1LuEc) | 189,4 MiB | Räumliches Laub, in Wäldern anspruchsvoller. Probiere Omega Iris. |
| [ModernArch 128x, v5.0.1](https://modrinth.com/resourcepack/modernarch/version/HeRGAuwe) | 243,7 MiB | Detaillierte Materialien für moderne Bauten. Falls das Spiel die Texturen nicht laden kann, wechsle zurück zu 64x. |

Die Texturen funktionieren unabhängig von der Shader-Auswahl. Bei **Complementary Reimagined** oder **Unbound** wählt der Launcher für Optimum Realism, rotrBLOCKS und ModernArch das Materialformat labPBR. Bei den Qualitätsstufen **Niedrig** und **Mittel** bleibt die Parallaxe ausgeschaltet. Höhere Stufen übernehmen deine Parallaxeneinstellung oder den Standardwert des Shaders. Wie die Effekte zu viert aussehen und wie flüssig sie laufen, musst du noch auf deinem Gerät prüfen.

Die ZIP-Dateien bleiben in den Repositories der Autoren. [Faithful Resource Pack](https://faithfulpack.net/) veröffentlicht Faithful 64x unter seiner [Lizenz](https://faithfulpack.net/license). Nutze die kostenlosen Versionen für private Zwecke. Vor der Installation einer rotrBLOCKS-Variante bittet dich der Launcher, die [Bedingungen von illystray](https://illystray.com/terms/) zu akzeptieren.

#### Omega-Engine

Der Omega-Modus verwendet die Versionen von [Darknior](https://github.com/Darknior/Bato-Minecraft/tree/v0.5.1) für [CouchcraftOmegaIris lab.8](https://github.com/Darknior/CouchcraftOmegaIris/releases/tag/lab-v0.4.4), [Iris lab.2](https://github.com/Darknior/Iris/releases/tag/lab-v0.2.0) und [Sodium lab.2](https://github.com/Darknior/Bato-Minecraft/releases/tag/v0.2.0). Der Port lädt diese drei JAR-Dateien zusammen mit Fabric API aus dem Sitzungsordner. Die Original-JAR von Couchcraft bleibt an ihrem Platz. Im Modus Klassisches Minecraft werden deine übrigen eigenen JAR-Dateien in diese Sitzung übernommen und können die Kompatibilität beeinträchtigen. Vermeide die gleichzeitige Verwendung mehrerer Engines oder Controller-Mods.

Beide Stile verwenden dasselbe [offizielle ZIP-Archiv Complementary Unbound r5.10.1](https://modrinth.com/shader/complementary-unbound/version/6R8q1g3h). Deshalb zeigt das Iris-Menü diesen Namen auch im Modus Reimagined an. Der Port legt `SHADER_STYLE` und die Qualitätsoptionen in der danebenliegenden Datei `.zip.txt` fest. Beim Start werden die im Launcher ausdrücklich gewählten Einstellungen erneut angewendet.

Der Ordner `/userdata/saves/minecraft/catalogue/graphismes/` enthält die geprüften Downloads und nach der Bestätigung deine gemeinsamen Einstellungen in `global.json`. Die Dateien `*.origine.json` speichern die Werte, die in jedem Modus wiederherzustellen sind. Lass sie an ihrem Platz. Um den Cache zu reparieren, öffne **Start und Grafik** und bestätige erneut. Bleibt das Bild nach einer Änderung schwarz, probiere OpenGL oder setze die Grafik zurück. Bei geschlossenem Spiel stellst du per SSH mit diesem Befehl die Standardgrafik für alle Modi wieder her.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py graphismes classic --defaut
```

### Integrierte Anleitung

Wähle im Hauptmenü **HILFE** oder drücke **F3**. Aufbau und Controller-Symbole entsprechen denen im Menü **SPIELMODUS**. Wähle mit **Oben / Unten** ein Thema und scrolle mit **Links / Rechts** durch den Text. Der erste Abschnitt erklärt, wie du Minecraft installierst und deine erste Welt betrittst. Die weiteren Abschnitte behandeln die Steuerung, Splitscreen, LAN, **Online mit VoxLink**, den **Sprachchat**, Dateien, Updates und die Fehlerbehebung. Im Abschnitt **Port installieren** findest du den SSH-Befehl für einen weiteren Rechner.

Drücke unter **SPIELMODUS** die Taste **Links** oder **F3**, um die Anleitung zum angezeigten Eintrag zu öffnen. Bereits vor dem Download kannst du dich über Installationsvoraussetzungen, Abhängigkeiten, erste Ziele und Grenzen jedes Profils informieren. Der Katalog bietet Inhalte für Minecraft Java 26.3 mit Fabric. Mit **B / Kreis** oder **Esc** kehrst du zu dem Bildschirm zurück, von dem aus du die Anleitung geöffnet hast. Die Anleitung funktioniert auch offline.

### Ein Abenteuer für vier Spieler auswählen

Klicke unter **SPIELMODUS** auf **4er-Kampagnen** oder nutze die Tastenkombination für den Filter. Die Schaltflächen **Solo**, **2 Spieler**, **3 Spieler** und **4 Spieler** decken alle Genres ab. Im Filter **Importe** findest du Rule Zero und BetterEnd. Diese Einträge erscheinen auch unter **Alle**, wenn die benötigte Datei vorhanden oder der Inhalt bereits installiert ist. Während du die Anleitung liest und Inhalte installierst, bleibt der Filter ausgewählt. Er verbindet keine Controller.

Jeder Eintrag nennt die vorgesehene lokale Spielerzahl, Spieldauer, Sprache und Schwierigkeit. Du findest darin auch Informationen zu Splitscreen und LAN sowie Tipps für Familien. Geschätzte Spieldauer, Schwierigkeit und Familienempfehlungen dienen als Orientierung. Bei der Angabe „Noch unbestätigt“ steht ein Praxistest der Kompatibilität auf Batocera aus. In der Anleitung steht, was bereits geprüft wurde.

| Kampagne | Einstieg und Fortschritt | Installation |
| --- | --- | --- |
| **Les lettres de minuit** | FR · Vier Spieler erforderlich. Entschlüsselt Léonies Briefe, indem ihr den vier Sortierstationen Gegenstände zuordnet. Etwa 25 bis 50 Min. | Automatisch |
| **La boussole des brumes** | FR · Vier Spieler erforderlich. Folgt Noris Spur, durchquert eine Furt und steigt durch Stollen zum Gipfel hinauf. Etwa 45 bis 90 Min. | Automatisch |
| [The Last Adventure](https://github.com/jannispkz/mc-the-last-adventure) | EN · Sechs Türen, sechs Prüfungen und zwei Bosskämpfe. Die Gruppe muss gemeinsam vorankommen. | Automatisch |
| [New in Town](https://modrinth.com/datapack/new-in-town) | EN · Gründet und verteidigt eine Siedlung. Hebt einen Holzstamm auf und öffnet das Buch *Town Charter* auf einer freien Fläche weit weg vom Wasser. | Automatisch, Version 2.27.1 |
| [Rule Zero](https://www.curseforge.com/minecraft/worlds/rule-zero/files/10306543) | EN · Fünf Kapitel, 20 bis 30 Min. Lichtblitze und umgekehrte Ansicht. Der Launcher deaktiviert die Shader für diese Karte. Wartet auf alle Gäste, bevor ihr die Glocke läutet. | Lokales ZIP-Archiv 1.0.1 |
| [Ultimate Warrior · City of the Dead](https://www.planetminecraft.com/project/ultimate-warrior-city-of-the-dead/) | EN noch unbestätigt · Erkundet eine von Zombies heimgesuchte Stadt. Wählt die Koop-Kampagne. | Automatisch, Version 1.1.5 |
| **Le phare de Brume** | FR · Bringt den Leuchtturm wieder zum Leuchten. Jeder Spieler erfüllt seine sechs Ziele. | Automatisch |
| **La fête du moulin** | FR · Teilt eure Ernte, um das Festmahl zu retten. Individueller Fortschritt. | Automatisch |

**Für die beiden Geschichten, die genau vier Spieler erfordern**, erstellt ihr eine normale Welt im Überlebensmodus. Der Schwierigkeitsgrad Friedlich eignet sich dafür. Lest den Chat und rückt zu viert zusammen. Jeder Spieler hält seinen Gegenstand in der Haupthand. Das Kapitel ist geschafft, wenn alle vier Bedingungen gleichzeitig erfüllt sind. Dabei wird kein Gegenstand verbraucht. Solange die Zahl der Spieler ohne Zuschauer von vier abweicht, wartet das Spiel. Das Kapitel bleibt in der Welt gespeichert. Erstellt nach dem Epilog eine weitere Welt, um von vorn zu beginnen.

**City of the Dead** wird von UpsetNoodles’ Google Drive heruntergeladen. Wählt **Installieren** und startet den Eintrag mit **Start**. Öffnet im Einzelspieler **Ultimate Warrior [1.1.5]** und wählt die Koop-Kampagne. Wenn ihr das Original-ZIP bereits habt, legt es in `/userdata/saves/minecraft/catalogue/imports/` unter dem Namen `Ultimate Warrior [1.1.5].zip` ab. Der Launcher akzeptiert auch den früheren Namen `ultimate-warrior-city-of-the-dead-52463-v1.1.5.zip`, sofern die Datei identisch ist. Vor dem Entpacken prüft er Größe und SHA-512-Prüfsumme. Eine bereits begonnene Welt bleibt erhalten.

Unter **SPIELMODUS → Importe** benötigt **Rule Zero** das Original-ZIP mit Soundtrack und Ressourcen. Öffnet den Eintrag und wählt **Auf Datei warten**. Kopiert `RuleZero-26.3.zip` von der Seite des Autors nach `/userdata/saves/minecraft/catalogue/imports/`. Ist die Datei bereits vorhanden, wählt **Installieren**. Der Launcher prüft die Pfade, das Vorhandensein genau einer Welt für Java 26.3 und das integrierte Paket für LAN-Gäste. Für dieses ZIP-Archiv liegt ihm keine Referenzprüfsumme vor.

### Weitere Inhalte auf Abruf

| Profil | Einstieg |
| --- | --- |
| [Anaglyph](https://github.com/Ctarron/Anaglyph/releases/tag/v1.1.4) | Karte für zwei Spieler mit 30 bis 45 Minuten Rätselspaß. Das im LAN hilfreiche Ressourcenpaket ist enthalten. |
| [BlazeandCave’s Advancements](https://modrinth.com/datapack/blazeandcaves-advancements-pack) | Über 1.000 Ziele. Die Versionsnummer 1.21.1 des Pakets von Cavinator1 entspricht hier Minecraft 26.3. |
| [Advancement Recipes](https://modrinth.com/datapack/advancement-recipes) | Schalte durch das Abschließen von Quests Rezepte frei. |
| [Dungeons and Taverns](https://modrinth.com/datapack/dungeons-and-taverns) | Erkunde Verliese und suche Schätze. |
| [Qraftyfied](https://modrinth.com/datapack/qraftyfied) | Entdecke ganz neue Bauwerke. |
| [Terralith](https://modrinth.com/mod/terralith) | Erkunde die Biome mit Lithostitched. |
| [BetterNether](https://modrinth.com/mod/betternether) | Durchquere das Netherportal. WunderLib, WorldWeaver und BCLib werden mit dem Profil installiert. |
| [Farmer’s Delight Refabricated](https://modrinth.com/mod/farmers-delight-refabricated) | Betreibt gemeinsam Landwirtschaft und kocht zusammen. |
| [Tales of Silta 2.2](https://modrinth.com/datapack/tales-of-silta/version/ToS-2.2-for26.3) | Zaubersprüche und Bosskämpfe im Überlebensmodus. Der Launcher installiert Fabric API, das Datenpaket und die erforderlichen Grafiken. |
| [The Twilight Forest](#the-twilight-forest) | Automatische Installation mit Geräuschen und französischer Sprachergänzung. Öffne ein Portal in eine neue Dimension, erkunde ihre Verliese und besiege Bosse, um in neue Gebiete zu gelangen. |

Folge bei **Le phare de Brume** und **La fête du moulin** den Hinweisen im Chat und im Menü **Fortschritte**. Besitzt du einen Gegenstand bereits, lege ihn in eine Truhe und nimm ihn wieder heraus. Beim Erstellen der Welt lädt Fabric API die Daten in den betreffenden Profilen.

### The Twilight Forest

Die [inoffizielle Re26-Portierung für Fabric 26.3, Version 4.8.4219](https://github.com/Lonmo0208/Twilightforest-Re26/releases/tag/Fabric-26.3-4.8.4219) erweitert deine Welt um eine Dimension. Du erreichst sie über ein Portal, das du im Überlebensmodus baust.

1. Wähle unter **SPIELMODUS → Alle → The Twilight Forest** mit **A / Kreuz** oder **Eingabe** die Option **Installieren**. Der Launcher bereitet die Mod mit ihren Geräuschen, Fabric API und Fabric Loader **0.20.0 oder höher** vor. Forge Config API Port ist bereits enthalten.
2. Wähle in den Spracheinstellungen **Français**, um die französische Ergänzung zu nutzen. Sie übersetzt das Forschertagebuch, die Ziele, Menüs, Namen und Untertitel der Mod.
3. Erstelle unter **Einzelspieler** eine Welt im Überlebensmodus. Hebe ein **2 × 2** Blöcke großes und einen Block tiefes Becken aus und fülle es mit Wasser. Pflanze auf jedem der **12 Erdblöcke** am Rand eine Blume, auch an den Ecken. Wirf **einen Diamanten** ins Wasser. Betritt nach dem Blitz das Portal.
4. Suche die **Naga** in ihrem Hof und folge dann den Zielen unter **Fortschritte**. Öffne diese Welt immer über denselben Eintrag.

**Automatischer Download.** Der Launcher fordert nur die Teile der JAR-Datei an, die die neun Musikstücke nicht enthalten. Lehnt der Server einen teilweisen Abruf ab, bricht die Installation ab. Versuche es später erneut oder verwende deine vollständige Originaldatei.

**Um die Musik zu behalten**, kopiere die [Original-JAR-Datei](#dateien-der-autoren) unverändert nach `/userdata/saves/minecraft/catalogue/imports/` und wähle **Installieren**. Ist der Inhalt bereits installiert, wähle **Aktualisieren** mit **X / Quadrat** oder **F5**. Der Launcher prüft Größe und SHA-256-Prüfsumme der JAR-Datei. Ein gültiges Original hat Vorrang, auch wenn du es unter Beibehaltung der Endung `.jar` umbenannt hast oder es bereits im Ordner `mods/` des klassischen Profils liegt. Bei einem Update bleiben die bereits installierte vollständige JAR-Datei und deine Welten erhalten.

Splitscreen, LAN und VoxLink müssen auf Batocera noch getestet werden. Installiere für Netzwerkspiele auf jedem PC dieselbe Version.

Die [französische Sprachergänzung](../twilightforest-fr.json) passt die [Texte von TeamTwilight und den Mitwirkenden von Re26](https://github.com/Lonmo0208/Twilightforest-Re26/tree/Fabric-26.3-4.8.4219/src/main/resources/assets/twilightforest/lang) an und ergänzt sie. Sie übernimmt die [Lizenz CC BY-NC-SA 4.0 der Ressourcen](https://github.com/Lonmo0208/Twilightforest-Re26/blob/Fabric-26.3-4.8.4219/ASSET_LICENSE). Sie gilt nur für diesen Eintrag und hat Vorrang vor den gewählten Texturen.

### Dateien der Autoren

**Tales of Silta** installierst du mit A von Modrinth. Für das Grafikpaket fordert der Launcher nur die Abschnitte mit Grafiken an, ohne Musikstücke. Er prüft die Teilantwort des Servers, die Version, die Prüfsummen der Abschnitte und das auf Batocera vorbereitete ZIP-Archiv. Lehnt der Server einen teilweisen Abruf ab, bricht die Installation ab. Versuche es später erneut oder verwende dein Original-ZIP.

**[BetterEnd 26.303.0](https://modrinth.com/mod/betterend/version/bJL5FcNQ)** verwendet eine JAR-Datei mit Musik. Die [Bedingungen von Team BetterX](https://github.com/quiqueck/BetterEnd/blob/release/26.3/LICENSE.ASSETS) sehen vor, dass die Ressourcen in der unveränderten offiziellen JAR-Datei verbleiben. Der Download erfolgt weiterhin manuell.

1. Wähle unter **SPIELMODUS → Importe → BetterEnd** den Punkt **A · Auf Datei warten**. Mit **B** oder **Esc** kannst du abbrechen.
2. Kopiere die unten genannte JAR-Datei nach `/userdata/saves/minecraft/catalogue/imports/`. Du erreichst den Ordner über die Freigabe **saves → minecraft → catalogue → imports**. Lass die Datei unverändert. Der Katalog kann auch ein bereits vorhandenes Exemplar im Ordner `mods/` des klassischen Profils verwenden.
3. Der Launcher prüft die Größe und den SHA-512-Wert und installiert dann das Profil mit Fabric API, WunderLib, WorldWeaver und BCLib. Liegt die JAR-Datei beim Öffnen des Menüs schon vor, drücke einfach **Installieren**.

| Profil | Original in `catalogue/imports/` | Verwendung |
| --- | --- | --- |
| BetterEnd | `better-end-26.303.0-fabric.jar` | Erforderlich. Auch eine umbenannte Datei mit der Endung .jar wird erkannt. |
| The Twilight Forest | `twilightforest.re26-26.3-4.8.4219-fabric.jar` | Optional für die Musik. Nur die Re26-Portierung für Fabric. |
| Tales of Silta | `resourcepack_tales_of_silta_26.3.zip` | Optional. Das Datenpaket wird weiterhin automatisch installiert. |

Hast du das vollständige ZIP-Archiv von Tales of Silta, behalte den angegebenen Namen bei und lege es vor der Installation oder dem Update mit **X / F5** im Ordner ab. Bereits installierte Originale lassen sich weiterverwenden. Geänderte Dateien und Dateien anderer Versionen werden abgelehnt.

### Daten, Updates und LAN

**Alte Welten wiederfinden.** Das Update kopiert die Welten der früheren Einträge Lokale Skins, Faithful 32x, Stay True Updated und Super Mario Mash-up einmalig nach **Klassisches Minecraft → Einzelspieler**. Der Ordnername jeder Kopie beginnt mit dem Namen des früheren Eintrags in eckigen Klammern. Der in Minecraft vergebene Weltname bleibt gleich. Bei Namenskonflikten unterscheidet eine Nummer die Ordner. Setze deine Partie in der Kopie fort.

Die Originale bleiben unter `/userdata/saves/minecraft/catalogue/profils/` in `skins/saves/`, `faithful/saves/`, `staytrue/saves/` und `mario/saves/`. Plane für die Kopien ausreichend Speicherplatz ein. Das Programm meldet per SSH, welche Ordner es nicht kopieren kann, etwa wenn eine Welt einen symbolischen Link enthält. Starte die Installation erneut, sobald du das Problem behoben hast. Der Ordner `catalogue/mondes-repris/` erfasst abgeschlossene Kopiervorgänge, damit die Kopien nicht bei jedem Update neu angelegt werden.

- Jedes Profil verwendet `/userdata/saves/minecraft/catalogue/profils/<id>/`. Die Welten liegen in `saves/`, die Einstellungen in `config/` und das Protokoll in `logs/latest.log`. Die Gastprofile des klassischen Spiels werden bei der ersten Vorbereitung kopiert. Spätere Änderungen sind unabhängig voneinander.
- Bei einem Update oder einer Neuinstallation werden vorhandene Karten nie überschrieben. Ein Update sichert Welten, Einstellungen und Manifest in `catalogue/sauvegardes/`. Plane dafür ausreichend Speicherplatz ein. Beim Entfernen von Erweiterungen bleiben Welten und Einstellungen erhalten.
- Die Downloads stammen aus den jeweiligen Originalprojekten. Versionen, angegebene Lizenzen und Prüfsummen findest du in [catalogue.lock.json](../catalogue.lock.json). Die ZIP-Archive mit Daten werden lokal in Ressourcenmodule umgewandelt. Die JAR-Dateien und Karten der Autoren werden über dieses Repository nicht weiterverteilt.
- Ein Launcher-Update kann neue Inhalte anbieten. Verwende **X / F5**, um die angebotene Version zu übernehmen oder ein Profil zu reparieren. Der Katalog wählt nicht automatisch die neueste veröffentlichte Mod aus.
- Die JVM-Einstellungen der Profile trennen die JAR-Dateien in `.session/mods` von den Optimierungen von CLauncher. Der Port verwaltet die Ordner `.session` und `.actif` sowie deren Ziele. Bewahre eigene Ergänzungen im klassischen Profil auf.
- Die [LAN-Einstellungen](#lokales-netzwerk) befinden sich in `/userdata/saves/minecraft/catalogue/reseau.json`. Die Welten bleiben auf dem Host-PC und jeder PC installiert seine eigenen Mods.

### Zum gewohnten Start zurückkehren

Schließe Minecraft und CLauncher und führe den folgenden Befehl aus. Er stellt den klassischen Eintrag wieder her und behält die Profile bei.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py retirer
```

Um die Liste per SSH anzuzeigen oder ein Profil zu installieren, verwende dasselbe Programm mit `lister` oder `ajouter anaglyph`. Zum direkten Öffnen eines Profils per SSH verwende `jouer anaglyph` oder `jouer classic`.

### Prüfungen

Der Befehl `python3 -m unittest discover -s tests -v` prüft Menü, Filter, Anleitung, Controller-Ereignisse, Geschichten, Abhängigkeiten, Prüfsummen, Importe und das Rückgängigmachen von Änderungen ohne Netzwerkverbindung. Der Katalog enthält 17 automatische Profile, 2 Importe und 11 zusätzliche Kombinationen mehrerer Aktivitäten. Die vier französischsprachigen Geschichten und New in Town haben den Ladetest für die Daten unter Java Edition 26.3 bestanden. Menüs und Sprachwechsel wurden unter GTK in allen fünf Sprachen bei 720p und 1080p mit vier simulierten Controllern erprobt. Die Tests der Daten und der Abhängigkeitsauflösung von Fabric prüfen weder die Darstellung noch Mixins oder echte Controller. Um alle vier Ansichten zu testen, wähle Les lettres de minuit und prüfe, ob das Kapitel fortgesetzt wird, nachdem Spieler 4 ausgestiegen und wieder beigetreten ist.

Mit einem JDK 21 baut `python3 bridge/animations/check.py` die Animationserweiterung neu, vergleicht die JAR-Datei und simuliert das Beitreten und Verlassen der Partie durch Spieler 2 bis 4. Gib als Argument den Pfad zur offiziellen JAR-Datei von Smooth Player Animations an, um auch ihre Prüfsumme und die beiden betroffenen Methoden zu prüfen. Baue die Erweiterung nach einer Änderung mit `python3 bridge/animations/build.py` neu und trage den SHA-256-Wert der JAR-Datei in `graphismes.py` ein.

Für das Relief prüft `python3 bridge/relief/check.py` die JAR-Datei und die sechs Teile des Skins in vier simulierten Ansichten. Übergib den Pfad zur JAR-Datei von Smooth Player Animations als Argument, um auch die Signatur des zweiten Renderdurchlaufs zu prüfen. Baue diese Erweiterung mit `python3 bridge/relief/build.py` neu und aktualisiere anschließend `RELIEF_HASH` in `graphismes.py`.

#### Sprachchat auf zwei Batocera-PCs testen

1. Prüfe die Pegelanzeige jedes Mikrofons und starte dann im Modus **Klassisches Minecraft** einen privaten Raum mit der Einstellung **Gruppe** beim Host. Prüfe, ob der Ton beim Gedrückthalten von **Hotkey + L3** in beide Richtungen übertragen wird und nach dem Loslassen verstummt.
2. Füge beim Host einen Controller hinzu. Prüfe, ob die Spieler dieses PCs dasselbe Mikrofon nutzen. Bewege die Figuren auf beiden Rechnern voneinander weg und prüfe, ob das Gespräch weiterläuft.
3. Starte erneut mit **Nähe** und **Sprachaktivierung**. Teste die Stummschaltung und prüfe dann, ob die Lautstärke mit zunehmendem Abstand sinkt. Verbinde dich zum Schluss bei ausgeschaltetem Sprachchat auf dem Gast-PC.

#### Online-Modus auf zwei Batocera-PCs testen

1. Verwende zwei getrennte Internetverbindungen. Wähle auf beiden PCs **Klassisches Minecraft** und erstelle dann in einer Testwelt einen privaten Raum mit Passwort. Vergewissere dich, dass bei **Lokale VoxLink-Profile** die Option **Nein** ausgewählt ist. Wähle **Ja** und bestätige mit **Erlauben und spielen**. Wenn beide PCs `Joueur1` verwenden, prüfe, ob das Formular einen anderen Gastnamen vorschlägt.
2. Prüfe auf dem Gast-PC, ob der Raum in der öffentlichen Liste verborgen bleibt. Probiere ein falsches Passwort und starte **Online VoxLink** mit dem richtigen erneut. Prüfe, ob die Mod den Verbindungsversuch in Minecraft anzeigt, ob der Gast der Welt des Hosts beitritt und ob sich die beiden Spieler sehen. Teste anschließend einen zweiten Controller beim Host.
3. Verlasse die Welt auf dem Host und prüfe, ob die Verbindung des Gasts getrennt wird. Öffne in derselben Sitzung eine andere Welt und prüfe, ob ein Beitritt mit dem alten Code ausgeschlossen ist.
4. Wiederhole den Test mit einer auf diesen PCs noch nie gestarteten Kombination unter **Eigene Survival-Welt**. Wechsle vom Eintrag direkt zu **ONLINE → Online VoxLink**. Prüfe, ob **Lokale VoxLink-Profile** wieder auf **Nein** steht, bevor du erneut **Ja** wählst. Vergewissere dich, dass der Gastname gespeichert bleibt und **SPIELEN** den lokalen Spielernamen beibehalten hat. Prüfe, ob ein öffentlicher Raum mit einer anderen Kombination verborgen bleibt, und teste dann auf beiden Seiten dieselbe Auswahl.
5. Verwende zum Testen der öffentlichen Liste ausschließlich die Testwelt. Brich die erste Veröffentlichung ab und bestätige die nächste. Prüfe die Sicherung und ob der Raum auf dem zweiten PC erscheint und nach dem Schließen wieder verschwindet.

## Steuerung mit dem Controller

| Aktion | Steuerung |
| --- | --- |
| Mauszeiger in CLauncher bewegen | Linker Stick oder Steuerkreuz |
| Mauszeiger in den Minecraft-Menüs bewegen | Linker Stick |
| Klicken | **A** auf Xbox oder **✕** auf PlayStation |
| In CLauncher **Play** auslösen | **Start / Options** |
| Bildschirmtastatur öffnen oder schließen | **Hotkey + Select** oder **Hotkey + R1**, wenn Hotkey und Select auf derselben Taste liegen |
| Zu EmulationStation zurückkehren | **Hotkey + Start / Options** schließt Minecraft und CLauncher |

Um die Bildschirmtastatur zu verwenden, wähle zunächst als Spieler 1 das Textfeld aus. Navigiere mit dem Steuerkreuz oder dem linken Stick, bestätige mit **A / ✕** und schließe die Tastatur mit **B / ○**. Für Gastprofile zeigt Couchcraft seine eigene Tastatur an.

## Splitscreen und LAN

- **Auf demselben Gerät** erstellst oder öffnest du als Spieler 1 unter **Einzelspieler** eine Welt. Sobald du in der Welt bist, drücke **Start / Options** auf dem Controller von Spieler 2 und wähle dessen Profil aus. Um Spieler 1 einen freien Controller zuzuweisen, drücke auf diesem Controller **View / Create**.
- **Falls sich ein Controller im Spiel ausschaltet**, schalte ihn wieder ein und warte eine Sekunde. Ist seine Ansicht noch da und wird der Controller erkannt, übernimmt er wieder seinen Platz. Lassen sich zwei Controller nicht unterscheiden, ist die automatische Wiederzuordnung eventuell nicht möglich. Um Spieler 1 mit einem freien Controller zu übernehmen, drücke **Select / View** oder **Create**. **Start / Options** kann die Auswahl für einen neuen Gast öffnen.
- **Von einem anderen Gerät aus** kannst du einer Einzelspielerwelt beitreten, die automatisch für das LAN geöffnet wird. Wähle auf einem Gerät im selben Netzwerk mit einer kompatiblen Minecraft-Version die Welt unter **Mehrspieler**. Erscheint sie nicht in der Liste, verwende **Direktverbindung** mit der IP-Adresse des Hosts und dem im Chat angezeigten Port.
- **Automatische LAN-Freigabe deaktivieren.** Wähle unter **Einstellungen → Netzwerk** die Option **LAN automatisch öffnen → Nein** und speichere. Aktiviere sie wieder, um einen VoxLink-Raum zu hosten.

## Welten, Mods und Pakete

Die Spieldaten liegen in **`/userdata/saves/minecraft`**. Über die Freigabe **saves → minecraft** kannst du darauf zugreifen und bei geschlossenem Minecraft eigene Inhalte hinzufügen.

| Relativer Pfad | Inhalt |
| --- | --- |
| `saves/` | Minecraft-Welten |
| `saves/<monde>/datapacks/` | Datenpakete einer Welt |
| `mods/` | Mods, die mit Fabric und der installierten Minecraft-Version kompatibel sind |
| `resourcepacks/` | Ressourcenpakete zum Aktivieren im Spiel |
| `config/` | Einstellungen der Mods |
| `screenshots/` | Screenshots |

Der Launcher und Java sind in `/userdata/system/minecraft-couchcraft` installiert. Der Port verwendet seinen eigenen Ordner und seine eigene Java-Installation.

## Updates und Fehlerbehebung

Der [Launcher und sein Katalog](#launcher-updates) folgen dem bei der Installation gewählten Kanal. Der Port sucht separat höchstens einmal am Tag nach kompatiblen Korrekturen für **Couchcraft 0.2.x** und **Temurin 25**. Die Versionen von Minecraft und CLauncher sind durch das Release vorgegeben.

Schließe Minecraft und CLauncher und verwende die folgenden Befehle, um die Installation zu überprüfen oder die Suche nach Korrekturen manuell auszulösen.

```sh
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py verifier
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py mettre-a-jour
```

| Protokoll | Speicherort |
| --- | --- |
| Minecraft | `/userdata/saves/minecraft/logs/latest.log` |
| CLauncher | `/userdata/system/minecraft-couchcraft/home/.clauncher/logs/` |
| Controller in CLauncher | `/userdata/system/minecraft-couchcraft/manette-clauncher.log` |
| Bildschirmtastatur | `/userdata/system/minecraft-couchcraft/clavier-virtuel.log` |

Das klassische Couchcraft deaktiviert Sodium und Iris. Der Omega-Modus des Katalogs lädt die angepassten Versionen. Reagieren die Controller-Tastenkombinationen nicht, prüfe die Belegung von **Hotkey**, **Start** und **Select** oder **R1** in EmulationStation.

## Verwendete Projekte

- [CLauncher](https://github.com/chepupel123/CLauncher)
- [Couchcraft](https://github.com/zortos293/Couchcraft)
- [VoxLink Fabric](https://modrinth.com/mod/voxlink/version/1yxkyz6M) für Online-Räume mit VoxLink
- [Fabric](https://fabricmc.net/)
- [Eclipse Temurin](https://adoptium.net/)
