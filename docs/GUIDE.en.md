# Minecraft Couchcraft for Batocera · Complete guide

[Back to the project](README.en.md) · [Français](../GUIDE.md) · **English** · [Deutsch](GUIDE.de.md) · [Español](GUIDE.es.md) · [Italiano](GUIDE.it.md)

| What you want to do | Quick links |
| --- | --- |
| Get started | [Installation](#install-or-update-the-stable-release) · [First game](#your-first-game) · [Controls](#controller-shortcuts) · [Language](#change-the-language) |
| Play together | [Split-screen](#split-screen-and-lan) · [LAN](#local-network) · [VoxLink](#online-with-voxlink) · [Java servers](#online-microsoft) · [Voice chat](#voice-chat) |
| Pick an adventure | [Custom survival](#custom-survival) · [Four-player campaigns](#choosing-a-four-player-adventure) · [The Twilight Forest](#the-twilight-forest) |
| Customize the game | [Skins](#choose-your-skins) · [3D characters](#3d-characters) · [Graphics](#graphics-settings-for-all-modes) · [Textures](#detailed-textures) |
| Troubleshoot | [Microsoft sign-in](#local-profile-or-microsoft-account) · [Stuck on save](#stuck-on-saving-world) · [Game files](#worlds-mods-and-packs) · [Logs](#updates-and-troubleshooting) |

A standalone launcher for **Batocera x86-64**, Minecraft Java 26.3, Fabric and Couchcraft. Use a controller to play in split-screen, over LAN, in a VoxLink room or on Java servers with a Microsoft account. [What’s new in v0.6.0 (FR)](../releases/v0.6.0.md) · [Launcher guide](#game-catalog-and-split-screen) Screenshots show the French interface.

**New in v0.6.0** · Open **Settings → Skins** and press **Y / △** or **F7** to [choose a 3D character](#3d-characters) for each player. The wardrobe includes 34 models, with 22 more available through Wine Fox & Friends. For animated pickaxe swings, select **Settings → Launch and graphics → Player animations → Smooth**.

Open **GAME MODE** to explore [The Twilight Forest with its French translation](#the-twilight-forest). You can also start a campaign with your chosen profile in singleplayer, over [LAN](#local-network) or with [VoxLink](#online-with-voxlink). The launcher reuses compatible files and prepares missing Minecraft and Fabric files.

## Install or update the stable release

Close Minecraft, CLauncher and the port menu. Run this command in an SSH terminal on each Batocera PC.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

**Coming from `test/catalogue`?** Run this command once to switch to the stable channel. Automatic updates keep your current channel. **Already on stable with updates enabled?** You can wait for the next automatic check. Your worlds, profiles, saved accounts, skins and settings stay in place. If you customized the base script or the Ports entry, installation stops to protect your changes.

You need internet access to install the port and download missing files. The launcher reuses the v0.2.0 base installation or installs it if needed. Refresh the game list in EmulationStation, open **Ports → Minecraft** and select **PLAY**. If CLauncher opens, keep **26.3** and **Fabric**, then press **Start / Options** or click **Play**.

You can also copy [install.sh](https://github.com/Thomson67/minecraft-couchcraft-batocera/blob/main/install.sh) to `/userdata` through the Batocera network share and run `bash /userdata/install.sh` over SSH. To install from a single Python file, use the standalone `install-minecraft-couchcraft.py` package from the [release](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest). The file with the same name at the root of the source tree contains only the base installer.

### Launcher updates

With **Settings → Automatic updates** enabled, the launcher checks its channel once a day when you open the menu. Each PC keeps its channel. The updater verifies files against the Git manifest before replacing the launcher. If GitHub is unreachable, the installed version remains available. The port waits at least 15 minutes after a failed check. Custom changes to launcher files suspend automatic updates. Worlds, accounts, skins and settings live outside the folder being replaced.

To check immediately, close the game and launcher, then run this command over SSH. It works even with automatic updates disabled.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py mettre-a-jour
```

### Install the test branch

This optional channel tracks new commits on `test/catalogue`. To try upcoming changes, close the game and launcher, then run this command.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/test/catalogue/install-catalogue.sh | bash
```

## Game catalog and split-screen

The menu supports five languages. All modes share graphics settings and a wardrobe. Each mode keeps its own worlds. The port uses Minecraft Java **26.3**, Fabric Loader **0.19.5 or later**, Couchcraft **0.2.x** and Temurin **25**. It runs independently of PartyDeck.

At launch, the port reuses compatible files from **Classic Minecraft** or another mode. It downloads missing Minecraft Java 26.3 and Fabric files from Mojang and Fabric and verifies them. You need internet access for this step. These downloads send no sign-in credentials and exclude music and records, which remain local. Each game entry keeps its worlds, mods and settings.

### Main menu

![Launcher home screen on a 16:9 display before the first download](../interface/accueil.jpg)

Open **Ports → Minecraft**. The home screen highlights **PLAY**. The first launch defaults to **Classic Minecraft**. After that, the launcher remembers the last mode played on this PC, including your combination of activities in **Custom survival**. If that mode is no longer available, the launcher returns to **Classic Minecraft**.

Browsing or selecting an entry leaves the saved mode unchanged until you launch the game. Returning to the launcher never opens a world or room automatically.

| Menu | What it does |
| --- | --- |
| **PLAY** | Start the active mode with **A / ✕**, **Enter** or **Start**. |
| **GAME MODE** | Browse Classic Minecraft, Custom survival, campaigns and other adventures. Each mode has its own worlds. |
| **ONLINE** | Open [Java servers with Microsoft](#online-microsoft) or [VoxLink rooms](#online-with-voxlink) for the active mode. Press **X / □ / F5** to switch accounts. |
| **SETTINGS** | Manage [**Accounts**](#local-profile-or-microsoft-account), change **Language**, adjust startup and rendering in **Launch and graphics**, assign outfits to player names in **Skins**, set up [**Voice chat**](#voice-chat) and open [**Network**](#local-network) for LAN play. |
| **HELP** | Read setup instructions, controls, multiplayer tips and adventure guides. |

To switch modes, open **GAME MODE** and browse with **Up / Down**. Controller icons show available buttons. If an entry says **Not installed**, press **A / ✕** or **Enter** and wait for installation to finish. Select the ready entry to return home, then choose **PLAY**. To launch a ready entry directly, press **Start / Options**.

Press **B / ○** or **Esc** to go back. In the mode list, this keeps the active mode. On the home screen, it exits the launcher.

| Game mode | Help |
| --- | --- |
| ![Classic Minecraft with controller shortcuts](../interface/modes.jpg) | ![Main menu guide](../interface/aide.jpg) |

### Home screen appearance and controls

![Settings and PlayStation controls](../interface/ambiance.jpg)

**Settings → Animated background** cycles the cabin scene through day and night. Lights reflect on the lake, smoke rises from the chimney and the seasons change. The animation continues in home screen settings, pauses in other menus and stops before the game launches. Choose **No** for a still background.

The launcher includes the scenery layers as PNG files. If the setting shows **Unavailable**, close the launcher and reinstall the catalog to restore the files. Your preference is saved.

**Settings → Menu music** uses mpv at 45% volume. It plays menu tracks already installed with Minecraft 26.3 and gives priority to your own `.ogg` files in `/userdata/saves/minecraft/catalogue/musique/`. The player never downloads music. Without tracks or mpv, the launcher stays silent. Playback stops before the game starts.

Both options default to on. Confirm or press **Left / Right** to change an option. The launcher saves the setting on this PC.

Button prompts follow the last controller used in the launcher menus, including on-screen keyboards. A recognized DualSense or DualShock shows PlayStation symbols. Controllers using XInput show Xbox buttons regardless of the physical controller. CLauncher and Minecraft have their own controls.

### Change the language

![Language selection in Settings](../interface/langue.jpg)

On first launch, choose **PARAMÈTRES → Langue → English**. To change it later, open **SETTINGS → Language**. Press **A / ✕** or **Enter** to display the choices. Use **Up / Down** to select French (default), English, German, Spanish or Italian. Confirm again to save, or press **B / ○** or **Esc** to cancel.

The menus and help switch immediately. The launcher applies the selected language to Minecraft at every launch, even if you changed it in the game. Dialogue, map objectives and mods depend on translations supplied by their authors. The CLauncher 1.0.3 version screen stays in English because it supports only English and Russian.

### Your first game

1. Select **PLAY**. If CLauncher opens, keep **26.3** and **Fabric**. Choose your player name and press **Start**. You can uncheck *Performance Mods* to avoid unnecessary downloads.
2. In **Singleplayer**, open the world supplied with the adventure or create a survival world. Once P1 is in the world, P2, P3 and P4 each press **Start** in turn and select their profiles. With four players, Couchcraft divides the screen into four views.
3. To return to EmulationStation, save and quit the world, then select **Quit Game** on the Minecraft main menu. CLauncher closes automatically after a normal exit. **Hotkey + Start** remains available.

### Stuck on Saving world

Leave the game open and avoid pressing **Hotkey + Start** repeatedly. The launcher automatically monitors worlds opened on this PC in singleplayer, split-screen or as a LAN or VoxLink host. Monitoring works with direct launch and CLauncher. It does not cover worlds you join on another PC.

1. The launcher identifies the world from the `session.lock` file held open by the current integrated server. It never picks a save by date. Pausing or returning to the menu alone cannot trigger a shutdown.
2. If the game seems stuck while exiting for 60 seconds, the launcher records a local diagnostic report. While the server or world files remain open, it only collects diagnostics. If no shutdown request is pending, it waits for two matching Java traces showing that rendering is stuck during disconnection.
3. The launcher checks for 15 seconds of inactivity, locks the released world and copies all files except `session.lock`. It verifies the copy byte by byte, checks that `level.dat` decompresses and validates several structural markers. It leaves at least 1 GiB free. Any recognized save error, write activity, missing file or uncertainty about the Java virtual machine (JVM) cancels the intervention.
4. The launcher first asks Java to exit and allows 30 seconds. It avoids repeating a request that is already stuck. It only forces that specific JVM to close after detecting a stalled shutdown and rechecking inactivity, the world and the backup. The whole process can take more than two minutes. The copy protects data already written to disk. Progress still in memory may be lost.

Backups are stored in `/userdata/saves/minecraft/catalogue/sauvegardes/secours-…/saves/<monde>/`. They stay separate from your games. The launcher never restores or deletes them automatically. Check the original world the next time you launch before restoring anything.

On the next launch, open **HELP → Troubleshooting**. For a recorded incident you’ll see the date, the action taken and the path to any backup. Run the following command over SSH to read the filtered report. It persists across sessions and can be empty if no incident was detected.

```bash
tail -40 /userdata/system/minecraft-couchcraft/diagnostic-sortie.log
```

If the screen stays frozen and the launcher takes no action, you can also request a trace during the freeze, before pressing **Hotkey + Start**. This command leaves the game running. Share only the filtered output and keep the raw `game.log` log on your PC.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/diagnostic_sortie.py --trace
```

### Local profile or Microsoft account

Open **SETTINGS → Accounts**. **Local profile** is active by default. It uses your CLauncher name for **PLAY** and games you host. For games you join, you can pick a guest name shared by LAN and Online.

**Sign in directly with a QR code.** The launcher includes the public application ID and checks the account’s Minecraft Java Edition access and Java profile. The optional `microsoft-client-id.txt` file takes priority if present. See [COMPTES.md (French)](../COMPTES.md) for details.

1. **Choose a mode.** In **GAME MODE**, install the entry if necessary and select it. You can sign in to Microsoft before your first game.
2. **Open Settings → Accounts → Microsoft account.** On a personal PC, choose **Remember me → On this PC** and confirm to keep your account available after a restart. On a shared PC, leave **This time** selected. Choose **Sign in with a QR code**.
3. **Scan the QR code** with your phone or open the displayed address in a browser. The QR code contains only the Microsoft address. On the Microsoft page, enter the code beside the QR code, check the account and application, then confirm. Only use a code you just requested on this PC. Keep it private.
4. **Return to the TV.** Once Microsoft confirms your approval, the QR code gives way to Xbox, Minecraft, Java access and profile checks. The summary shows your Java name, sign-in status and how long the launcher will remember you. Select **Continue** to return to settings, then choose **PLAY**, **Play as a LAN guest** or **ONLINE**. Your Java name replaces the guest name while your Microsoft account is active. Each PC in the same game needs a separate identity.

**Find your progress.** Minecraft identifies each player by a unique identifier (UUID). Switching from a local profile to Microsoft may show a different inventory in the same world, even with an identical name. To find the previous inventory, use the same profile and sign-in rules as on your first visit.

**Find your account.** If your Java name is already visible, change the duration under **Settings → Accounts → Remember me** without scanning the QR code again. Your choice stays visible beside **Remember me**.

| Option | After closing the launcher | After restarting Batocera |
| --- | --- | --- |
| This time (default) | Sign in again | Sign in again |
| Until restart | Account saved | Sign in again |
| On this PC (requires confirmation) | Account saved | Account saved |

With **On this PC**, the launcher shows **Saved account** after a restart. It checks and renews the session when you start the game. If Microsoft requires another sign-in, choose **Sign out and forget**, then use the QR code again. Anyone who launches Minecraft on this PC can use a saved account. Check the duration in the summary. If Microsoft disallows renewal, the launcher displays **This time**. See [how account data is stored (French)](../COMPTES.md#données-de-connexion).

**Sign out or change accounts.** Switching to **Local profile** keeps the Microsoft account for the selected duration. Select **Microsoft account** again to use it. To remove it from this PC, select **Sign out and forget** and confirm. Your worlds stay in place. You can then sign in with another account.

### Local network

![Network screen showing a sample local address and a fixed port](../interface/reseau.jpg)

On the same network, choose the same entry, versions and mods on each PC. Check the mode on the home screen and open **Settings → Network**. The launcher prepares missing files on each PC when the game starts.

1. **On the host PC**, enable **Auto-open to LAN**. Note the address under **This PC’s local IP**. If several addresses appear, use the one on the network shared with the guest.
2. Under **LAN port**, press **Left / Right** to choose **Auto** or **Fixed**. For a fixed port, keep the suggested `25565` or press **A** to enter a number between `1024` and `65535`. Save with **Start / F8**.
3. Select **PLAY** and open your world in **Singleplayer**. In **Auto** mode, check the chat for the port assigned to this session.
4. **On the guest PC**, open **Settings → Network**. With a local profile, choose a **Guest name** different from everyone else’s. With Microsoft, the game uses your Java name. Select **Play as a LAN guest** to launch the active mode. In Minecraft, choose **Multiplayer**, then the host’s world.
5. If the world does not appear, select **Direct Connection** and enter the host’s IP address followed by the port, for example `192.168.1.20:25565`. Replace both values with those from the host PC.

The initial setting reflects the installed LAN mod. To stop sharing your worlds automatically, disable **Auto-open to LAN** and save with **Start / F8**. This applies to every mode without renaming files. You can still join games. Re-enable this option to host a VoxLink room.

If the fixed port is busy, the game reports that sharing failed. Switch back to **Auto** or choose a different number before relaunching. Press **X / F5** to refresh the addresses after changing networks.

### Online Microsoft

1. **Choose a mode.** Try **Classic Minecraft** first. On a remote server, the server supplies the world and game rules. Check that it supports the Java 26.3 client and the mods in your profile.
2. **Open ONLINE → Online Microsoft** and choose **Sign in with a QR code** if you’re signed out. If you have a saved account, select it. The active profile appears at the top. Return to local play at any time with **X / □ / F5 → Local profile**.
3. **Check your Java name** in the summary after QR sign-in and select **Continue**. Back in **Online Microsoft**, choose **Browse servers**. The launcher opens Minecraft with the verified profile. Accept the game’s warnings if you want to proceed. If the title screen stays open, choose **Play online** with Omega or **Multiplayer** with classic Couchcraft. The server list opens and waits for your selection.
4. **Choose a server or add its address.** [Omega](https://github.com/Darknior/CouchcraftOmegaIris/blob/lab-v0.4.4/docs/network/README.md) offers language and country filters, favorites and a history. Server operators can see your IP address when you send requests. If in doubt, keep resource packs set to prompt first.

**One player per PC on internet servers.** Only the signed-in player connects. Extra controllers cannot start additional Microsoft sessions. The account’s multiplayer permissions still apply. This does not register you in a VoxLink room. Realms access is untested.

If sign-in fails, the step and reason stay on screen. If Java access is unconfirmed, check that the same account opens Minecraft Java Edition in the official launcher. Choose **Retry** or **Back**. When asking for help, share [the step and message (French)](../COMPTES.md#si-la-connexion-sarrête-après-laccord-microsoft) and keep QR codes, sign-in codes and tokens private.

An expired Microsoft session never switches automatically to a local name. To change accounts, open **Accounts → Sign out and forget**. The [server browser module (FR)](../bridge/servers/README.md) only loads for this launch.

### Online with VoxLink

![VoxLink room menu for Classic Minecraft](../interface/online.jpg)

**ONLINE → Online VoxLink** uses [VoxLink Fabric 1.2.4](https://modrinth.com/mod/voxlink/version/1yxkyz6M) for Minecraft Java 26.3. **PLAY** and regular LAN games work independently. Try a private room in a test world first. There is no need to set up port forwarding on the router.

**Upgrading from the CLI version** · Close Minecraft and CLauncher, then update the port on each PC. Recreate your room under **ONLINE → Online VoxLink** and use the new code. Your worlds, guest name, settings and favorites are preserved. Old codes may have expired. The previous executable may remain cached but the launcher no longer uses it.

1. **On every PC**, install the same catalog version. In **GAME MODE**, select the same entry with **A** or **Enter**. In **Custom survival**, select the same activities.
2. **Check the active profile** under **Settings → Accounts**, then choose **ONLINE → Online VoxLink**. Even for a new campaign, the launcher prepares the files and starts Minecraft directly with that profile. On the host, keep [Auto-open to LAN](#local-network) enabled under **Settings → Network**.
3. **On the host**, select **Create a room**, give it a name of up to 11 characters and set **Maximum PCs**, including the host. Prefer **Private** with a password on a trusted local network. To require verified guest sessions, leave **Local VoxLink profiles** set to **No**. To also accept trusted friends using local profiles, choose **Yes**. For public rooms or when allowing local profiles, the default selection is **Cancel**. Read the warning, move down to **Publish and play** or **Allow and play**, then confirm. In **Singleplayer**, open the world or campaign save you want to share. Give your friends the **six-character code** shown in chat and the password if you set one.
4. **On the guest PC**, open **Join by code** or pick a room under **Public rooms** or **Favourites and history**. Enter the password if needed, check your **Guest name** or Minecraft Java name, then select **Join**. At the Minecraft title screen, the mod opens its connection screen and attempts to join. Complete any first-run setup to reach the title screen. The host keeps the game save.
5. **To stop sharing**, the host saves and quits the world. Opening another world in the same session does not create a new room. To share it, exit Minecraft and use **ONLINE → Online VoxLink** again.

If the form reappears with **Could not start Minecraft**, check the reason at the top right. For a failed download or backup, check internet access and free space, then retry with **Start / Options**. The form keeps your entries.

Your account choice and room access rules are independent. **Local VoxLink profiles** resets to **No** for each new private or public room. **Yes** applies only to the world shared during that room session, including direct LAN connections. A password only protects access through VoxLink. Minecraft does not verify who owns a local name. Someone could take your name and gain access to your inventory. Avoid this setting with strangers.

![Picking a guest name to join a room](../interface/invite.jpg)

With **Local profile**, the launcher suggests your custom local name or a name like `Invite_A4B2C7` if you still use `Joueur1`. Pick 1–16 characters from `A–Z`, `a–z`, `0–9` and `_`. This PC remembers one guest name across all modes, shared by **Online** and **Play as a LAN guest**. Assign it a skin under **Settings → Skins**. CLauncher, **PLAY** and games you host keep your local name.

In a text field, **A / ✕** opens the Online keyboard. Use the D-pad to select a key, **A / ✕** to type it, **X / □** to delete a character, **Start / Options** to confirm and **B / ○** to cancel.

| Task | What to do |
| --- | --- |
| Find a game | Select the host’s game mode before opening **Online → Online VoxLink → Public rooms**. The list shows rooms compatible with that Minecraft 26.3 Fabric profile. If empty, the launcher retries up to six times at ten-second intervals. Press **X / F5** to search again. |
| Room missing from the list | On the host, check that you chose **Public** without a password and confirmed with **Publish and play**. Open the world in **Singleplayer**. Once the code appears in chat, guests can use **Online → Online VoxLink → Join by code**, even with an empty list. |
| Find a room again | In **Favourites and history**, press **X / □** to add or remove a favorite. This PC stores codes without passwords. Even saved codes can expire. Ask the host for a new one. |
| Fix “That name is already taken” | With Microsoft, use a different Java profile on each PC. With a local profile, change **Guest name** under **Online** or **Settings → Network**. Pick a name distinct from the host and all other players, including split-screen players. To recover your inventory in a previous world, use your original name with exactly the same capitalization. |
| Fix “Invalid session” | If the room requires a verified session, use [**Microsoft account**](#local-profile-or-microsoft-account). If already signed in, sign out and back in. To welcome trusted friends using local profiles, the host can recreate the room with **Local VoxLink profiles → Yes** and share the new code. |
| Make a game visible on VoxLink | Leave **Password** blank, set **Visibility** to **Public** and confirm with **Publish and play**. A password automatically makes the room private. Before launch, the launcher backs up the profile’s worlds to `/userdata/saves/minecraft/catalogue/sauvegardes/`. Allow enough space. Worlds created afterwards are outside this backup. |
| Fix an incompatible profile | Check the entry and versions on each PC, update the profile with **X / F5** if necessary, then retry directly in **Online VoxLink**. VoxLink never installs mods supplied by the host. Check personal mods and imports separately. |

**Maximum PCs counts computers.** Couchcraft supports split-screen on the host. Each guest PC brings one player. Map limits count everyone, including players sharing a screen. Anaglyph needs two players in total. Les lettres de minuit and La boussole des brumes require exactly four. Combined split-screen and internet play still needs confirmation on Batocera.

**Access and privacy.** Private rooms stay out of the directory. Use a password unique to this game. Strangers can change a public world. The code shown in chat may appear in local Minecraft logs. Redact it before sharing them.

On first launch of Online VoxLink, the port downloads the official VoxLink JAR and adds Fabric API if the active profile lacks it. It checks download sizes, SHA-512 hashes and metadata. The JARs stay cached outside your personal `mods` folders. If you installed VoxLink manually, remove that copy before starting Online. Public rooms come from the VoxLink HTTPS directory. The [Fabric bridge (FR)](../bridge/README.md) passes your request to the mod inside Minecraft. Passwords entered in the launcher stay out of Java arguments and history.

VoxLink is a third-party service. Connection quality depends on the networks and service availability. The service and other players may see your IP address. The launcher disables automatic UPnP, relaying for others, automatic log uploads, VoxLink update checks, mod list publication and mod checks on connection. A TURN relay may still be used. Online follows Minecraft access rules.

### Voice chat

![Default voice chat settings](../interface/vocal.jpg)

Voice chat is **off by default**. To talk between PCs, update the launcher on both machines. Split-screen players on one PC share **one microphone and one voice**. For couch co-op, **Group** keeps everyone in touch even when characters move apart.

1. On the host and every PC that wants to chat, open **Settings → Voice chat** and select **On**. The settings apply to all modes from the next game.
2. Choose the **Microphone** with Left and Right. Press **X / F5** to refresh the list. Select **Test microphone** with **A / Enter** and speak for five seconds. The meter measures the level locally without recording or transmitting audio. Reconnect a disconnected microphone or choose another input before playing.
3. On the host, choose **Chat mode → Proximity** to hear nearby characters or **Group** to bring players into a temporary group regardless of distance.
4. Save with **Start / F8** on each PC. On first activation the launcher downloads [Simple Voice Chat 2.6.28 for Fabric 26.3](https://modrinth.com/plugin/simple-voice-chat/version/6mgv79ZZ) and verifies its SHA-512 hash. The mod stays cached for future games.
5. For room voice chat, use **Online → Online VoxLink** and select the same game mode on both PCs. Rooms with voice enabled show **Voice chat** in the list. Guests can still join the world with voice disabled. On the same network, use the usual LAN connection.

| Setting | In the game |
| --- | --- |
| **Push to talk** | By default, hold **Hotkey + L3** (click the left stick) to talk. Release to stop transmitting. |
| **Voice activation** | Room sounds may be transmitted whenever they exceed the threshold. Press the shortcut to mute or unmute during play. Each launch re-enables detection if you keep this mode. |
| **Controller shortcut** | Choose Hotkey with L3, R3, L2 or R2. If you disable the shortcut, assign a keyboard key in Minecraft controls for push to talk. |
| **Sensitivity** | Start at 60% with voice activation. Raise it if the start of sentences gets cut off. Lower it if room noise activates the microphone. |
| **Voice volume** | Adjust other players’ volume independently of microphone sensitivity. |

Settings are stored in `/userdata/saves/minecraft/catalogue/vocal.json`. The launcher keeps the mod and its configuration in `/userdata/system/minecraft-couchcraft/vocal/`. It loads the mod and the [voice bridge (FR)](../bridge/voice/README.md) only when voice is enabled. If you manually installed Simple Voice Chat in the classic `mods` folder, avoid duplicates by removing your copy or leaving the launcher’s voice chat disabled.

**With VoxLink**, enable voice on both PCs to talk. The mod uses UDP port **24454**. If it is busy, close the game using it or disable voice. No additional router port forwarding is needed. The host’s LAN server remains accessible on the local network. Heavy traffic or a remote relay can delay audio.

### Skip the CLauncher version screen

This setting affects **PLAY** with a **local profile**. An active Microsoft account, LAN guest mode and both Online services always use direct launch.

From the home screen, open **SETTINGS → Launch and graphics** or press **L3**, **R3** or **F6**. On the first row, press **Right** to choose **Direct launch → Yes**. Confirm with **A / ✕** or **Enter**, then select **PLAY** on the home screen.

The catalog stays available for choosing your profile, skins and graphics. Direct launch defaults to off and applies to all entries. To change your local player name or memory allocation in CLauncher, switch back to **No**. Change your **Guest name** directly in **Online**.

If you keep this screen, the port prepares Minecraft and Fabric before opening CLauncher. Check your name, keep **26.3** and **Fabric**, then press **Start** or **Play**. Automatic shutdown waits for the game to exit normally so Minecraft can save the world.

### Catalog controls

| In the catalog | Xbox / PlayStation controller | Keyboard |
| --- | --- | --- |
| Browse menus or entries | Up or Down | ↑ or ↓ |
| Confirm, install or select a mode | A / ✕ | Enter |
| Launch the active mode from PLAY | A / ✕ or Start / Options | Enter |
| Start a ready entry directly | Start / Options | — |
| Change the player filter | Hotkey + Select, or Hotkey + RB / R1 if Select is the Hotkey | F4 or Tab |
| Open the guide from the home screen | HELP | F3 |
| Open help for the current entry | Left | ← or F3 |
| Scroll through the description | Right | → or Page Down |
| Switch guide sections | Up or Down | ↑ or ↓ |
| Read ahead or go back in the guide | Right or Left | → or ← |
| Choose skins from the home screen or Settings | LB / L1 | F1 |
| Open a player’s grid or select the displayed skin | A / ✕ | Enter |
| Change pages in the skin grid | LB and RB / L1 and R1 | F1 and F2 |
| Next pack in the grid | X / □ | F5 |
| Next pack in the player list | RB / R1 | F2 |
| Save outfits to this PC from the player list | Start / Options | F8 |
| Open upload confirmation from the Microsoft row, outside the grid | X / □ | F5 |
| Open Launch and graphics from the home screen or Settings | Click L3 or R3 | F6 |
| Enlarge the selected graphics preview | Y / △ | F2 |
| Adjust first-person body or skin depth per player | Y / △ | F2 |
| Compare settings in the preview without applying them | Left or Right | ← or → |
| Save Network or Voice chat settings | Start / Options | F8 |
| Reset only the rendering settings in Launch and graphics | X / □ then A / ✕ | F5 then Enter |
| Check and update the profile | X / □ | F5 |
| Remove profile add-ons | Y / △ | Delete |
| Cancel, go back or exit from the home screen | B / ○ | Esc |

The menu also supports a mouse. If GTK 3 is unavailable, the classic launch method takes over.

The catalog includes the background and [Jersey 10](../interface/OFL.txt) font. The launcher reads the logo from the installed game on your PC. If missing, it displays the pixelated title shown in the screenshot.

### Custom survival

Want to explore and cook in the same world? Open **GAME MODE → Custom survival**. Farming and dungeons are already checked.

| Activity | Add-on | How to start |
| --- | --- | --- |
| Cooking and gardening | Farmer’s Delight Refabricated | Plant your first crops and make a meal. |
| Dungeons and taverns | Dungeons and Taverns | Find a tavern and its cartographer. |
| New landscapes | Terralith | Explore mountains and new biomes. |
| Goals to complete | BlazeandCave’s Advancements | Open **Advancements** to choose a challenge. The text is in English. |

1. Move with **Up / Down**. Press **A / ✕** or **Enter** to check or uncheck an activity. Pick at least one.
2. Press **Start** or move down to the confirmation button. The launcher prepares the mods together and returns you to the matching entry.
3. Select the entry with **A**, then choose **PLAY**. If CLauncher opens, press **Start**. In **Singleplayer**, create a survival world. Once P1 is in the world, guests join with **Start**.

**Resume a game.** Each of the 15 combinations has its own worlds. Select the installed entry or check the same activities again in any order. A single activity brings back its original entry and saves. Adding or removing an activity opens a different selection. On LAN, prepare the same combination on each PC.

Fabric loads mods at startup. Removing a mod that adds blocks or changes terrain generation can make a world unusable. To change activities, quit Minecraft and return to the catalog. Campaigns follow their own rules and stay separate.

### Choose your skins

**With an active Microsoft account**, go to **Settings → Skins**. Check your Java name on P1’s **Microsoft** row, open the grid with **A / ✕** or **Enter** and pick an outfit. Other profiles keep their own choices, even if your CLauncher name matches.

| Where should the skin appear? | Back on P1’s Microsoft row |
| --- | --- |
| Only on this Batocera PC | Select **Apply locally** with **Start / Options** or **F8**. Split-screen players see your outfit. Your Java profile stays unchanged. |
| On all your devices and servers that display official skins | Press **X / □** or **F5** to open **Java profile**. Check the preview and name. Choose the arms with **Left / Right**. **Cancel** is selected by default. Choose **Upload** with **Up / Down**, then confirm with **A / ✕** or **Enter**. |

Keep the PNG of your previous skin if you want to restore it later. **Upload** changes the Java profile and leaves local settings alone. The change may take a little time to appear. [Upload details in French](../COMPTES.md#changer-le-skin-de-j1)

**To show the official skin on this Batocera PC**, open P1’s grid, select the first tile, **Account skin**, then **Apply locally**. This is the default choice. A local outfit may hide your new skin until you return to this tile.

#### Choose local outfits for each player

A skin changes your character’s appearance. Textures change the look of the world. **Each player name keeps its outfit across all modes** on this PC. After an update, the launcher uses the Classic Minecraft wardrobe. If there was none, it takes the most recent wardrobe from the installed modes. Older files stay in place.

1. Open **SETTINGS → Skins** or press **LB / L1** or **F1** on the home screen or in **SETTINGS**. The first name is selected. Choose the player with **Up / Down** and open the grid with **A / ✕** or **Enter**.
2. Browse **24 previews per page** (8 columns × 3 rows) with the D-pad or arrow keys. Change pages with **LB / RB** on Xbox, **L1 / R1** on PlayStation or **F1 / F2** on a keyboard. **X / □** or **F5** jumps to the next pack.
3. Press **A / ✕** or **Enter** to pick the outfit, enable skins and return to the list. **B / ○** or **Esc** closes the grid without changing the outfit. Repeat for the other players.
4. In the name list, press **Start / Options** or **F8** to save all players’ local choices. **B / ○** or **Esc** discards unsaved local selections. The first activation downloads CustomSkinLoader.
5. Choose **PLAY** on the home screen and press **Start** if CLauncher opens. Each guest should select the right name when joining. In the world, press **D-pad Up** or **F5** to see your character from behind, then from the front. A third press restores the usual view.

**Quick selection outside the grid** · On a player name, press **Left / Right** to change outfits or **RB / R1** or **F2** to skip to the next pack. On the row above the first name, **Left / Right** toggles skins for all players.

The catalog offers **147 skins in 14 collections**. The launcher installs 129 directly. The wardrobe retains earlier choices and personal PNG files. To switch from Mario to Spider-Man, select the name wearing Mario and press **R1 / F2** once.

| Included collection | Skins |
| --- | --- |
| Video games | Mario, Bowser, Link, Yoshi, Zelda, Toad, Wario, Waluigi, Shy Guy, Donkey Kong, Samus Aran, Mega Man, Sonic, Reimu Hakurei, Ayano Aishi, Yuri (DDLC), Link with shield, Link in blue |
| Comics | Spider-Man, Batman, Iron Man, Captain America, Deadpool, Groot, Joker, Miles Morales, Loki, Venom, Cyclops, Wolverine, Captain America 2 |
| Manga and games | Goku Super Saiyan, Luffy, Ash, Retro Yoshi, Rider, Azure mage, Hu Tao, Son Goku, Naruto Uzumaki, Itachi Uchiha, Roronoa Zoro, Zenitsu Agatsuma, Ayanokoji, Ruby schoolgirl, Scarlet outfit, Armored Saber |
| Cartoons | Homer Simpson, Taz, Winnie, Minion, Rick Sanchez, Peter Griffin |
| Adventure | Stormtrooper, Skeleton pirate, Aviator, Zombie, Stylish Herobrine, Leather armor, Pirate frog, Ghostface, Pirate captain, Nether King, Masked soldier, Blacksmith, Lumberjack, Golden shadow, Explorer, Caped hero, Fox mage, Old sage, Toga sage, Midnight mask, Khaki officer |
| Animals and holidays | Santa Claus, Christmas elf, Festive penguin, Ronald, Giant panda, Doge, Neko, Pink Neko, Snowman, Gorilla, Black cat, Scarfed penguin, Christmas duck, Grinch, Christmas Steve, Grey scarf, Santa hat, Monkey in shades |
| Styles | Red jacket, Pastel pink, Gentleman, Red tie, Gold chain, Awesome Boy, Galaxy Girl, GamerFleet, Jazzghost, Jenny Belle, Verity, Bow tie, Pink dress, Sand cardigan, Pink hair, Black apron, Cream jacket |
| Oddities | Cat in a suit, Chicken zombie, Dapper fox, Fox pajamas, Pink zombie, Steve in a toga, Pumpkin, Duck pilot, Chicken Steve, Agent Chicken |
| Streetwear | Black suit, Blue hoodie, Sunglasses, White T-shirt, Spider hoodie, Gothic style, Neon Creeper, Orange outfit, Green braids, Portugal No. 7 |

You can leave an existing `Skins-26.zip` in place. The wardrobe hides known duplicates in ZIP files and retains each player’s outfit. To keep a separate variant, add its PNG to `skins/mes-skins/`.

The first time you open the wardrobe, it retrieves the remaining 18 PNGs from their authors, verifies them and caches them. **Classics**, **Fantasy** and **Agents** use designs by [Alexander Tkachev](https://github.com/sasha-tkachev/minecraft-skins) and [Melanie Meier’s engineer](https://github.com/MelanieMeier/minecraft-wardrobe). **Animals** and **City** come from [SkinStash](https://handmadeskins.com/about/). The launcher loads outfits with [CustomSkinLoader](https://modrinth.com/mod/customskinloader).

**Add your own skins.** Copy your pack to `/userdata/saves/minecraft/skins.zip` without unzipping it. You can also copy PNGs or multiple ZIPs to `/userdata/saves/minecraft/skins/mes-skins/`. Java PNGs at 64 × 64 and older 64 × 32 PNGs are supported. Reopen the picker. Each ZIP’s name becomes the collection name and `skins.zip` appears as **My pack**.

Older `/userdata/saves/minecraft/skins/<pseudo>.png` files remain available under **Custom PNG**. The launcher keeps selected copies in `catalogue/vestiaire/` and leaves the originals untouched. After changing your CLauncher name or adding a new guest in the game, quit the game and reopen the wardrobe to choose their outfit. Each PC uses its own files.

### 3D characters

This experimental option uses [Better Player Model 1.1.6](https://github.com/Zhop0rez/BetterPlayerModel/releases/tag/v1.1.6) for Fabric 26.3. The wardrobe includes **34 models at installation** (four project designs and 30 YSM choices) and **22 additional characters** in **Wine Fox & Friends**. Both the grid and the large preview show each full character in a fixed pose without shader effects.

| Knight | Ranger | Mage | Explorer |
| --- | --- | --- | --- |
| ![Knight](../modeles-3d/chevalier.png) | ![Ranger](../modeles-3d/rodeuse.png) | ![Mage](../modeles-3d/mage.png) | ![Explorer](../modeles-3d/explorateur.png) |

1. In **Settings → Skins**, open **3D characters** with **Y / △** or **F7**.
2. To add bonus characters, select **Wine Fox & Friends** at the bottom right of the first page and confirm with **A / ✕** or **Enter**. The launcher downloads the collection once (about 10 MiB), creates portraits on this PC and opens the first page. Use the same tile to return there.
3. Choose a slot from P1 to P4 with **LB / RB**, **L1 / R1** or **F1 / F2**. Browse with the D-pad and confirm a character with **A / ✕** or **Enter**. You can keep regular skins in any slot. Each model follows its Couchcraft slot, even with a Microsoft account.
4. Save with **Start / Options** or **F8**. The first activation sets up the mod and Fabric API. Open a world and press **F5** for third-person view. Models may take a few seconds to load.
5. To restore the original skins and effects, return to the 3D grid, press **X / □** or **F5**, then save. You can also choose **Classic skin** for a single slot.

**Compatibility.** Mix YSM models and PNG skins in the same game. Under **Settings → Launch and graphics**, **Player animations → Smooth** retains smooth animations for PNG players and adapts walking, running, tool swings and mining to compatible 3D models. This is experimental and varies by model. **Classic** restores original model animations without changing outfits. You can adjust first-person body and skin depth per player.

The wardrobe loads models on the client. The launcher sends them neither to the server nor to your Java profile. Other PCs may therefore show regular skins. The map’s player limit still applies.

**In-game player preview.** Better Player Model can display a miniature character at the top left. The launcher hides it by default. To show it, open **Settings → Launch and graphics → Player preview**, choose **Yes** and apply. This applies to every mode using a 3D model and resets to your choice on startup. The FPS counter, third-person view and wardrobe portraits have separate settings.

**Included YSM collection.** In the 3D grid, click the right stick (**R3 / RS** or **F6**) to show the 30 YSM models across five pages. Press again or use Back to see all models. The filter keeps your current four choices. Only selected characters load at startup.

- **To try four-player mode**, select Mili, AnAn, Vivi and Gemini Glace. To tell two players apart, try the black and white foxes. Gemini Glace uses a 256 px texture and Gemini Étoiles a 1,024 px texture.
- **Star Bai (Sta)** is in Wine Fox & Friends, outside the YSM filter. If you already installed the collection, the launcher recreates all 22 full-body previews locally on first opening without downloading the models again.
- **Offline**, all bundled previews are available from installation. If an older installation lost the thumbnail for Changli, Escanor, Sun Wukong or Tokai Teio, the launcher can retrieve a fallback view from 9Minecraft and store it on this PC.
- [The 30 entries reviewed and their previews (FR)](../modeles-3d/SELECTION.md) · [Credits and redistribution terms (FR)](../modeles-3d/ysm/CREDITS.md). Several models are for noncommercial use only.

**Import a personal model.** Place a trusted `.ysm` file up to 16 MiB in `/userdata/saves/minecraft/skins/mes-modeles-3d/`. For a preview, add a PNG with the same base name. Close and reopen the wardrobe. The mod reads the file at game startup. Unrecognized formats leave the usual skin in place.

**Wine Fox & Friends.** These characters come from the Pure Java version of the mod. Collection files stay on the PC. The launcher checks each part before building the cache. It retains models, textures, animations, 28 sound effects, credits and author licenses. The download excludes the 26 music files and stops one of MoMo’s animations from playing an in-game music disc. The dances remain. Sound effects vary by outfit and action. Only your chosen characters are prepared for each session.

**Optional full JAR.** If you already have the complete file, copy it to `/userdata/saves/minecraft/catalogue/imports/better-player-model-pure-java-1.1.6-26.3.jar`. The launcher verifies its SHA-256 hash and gives the intact file priority even if the automatic variant is cached. Characters then become available directly with the sounds in the local file.

**Test on Batocera.** Start in a classic world, assign four different models and join with Start on each controller. Line up the players, switch to third-person view and have each walk and jump. Check the other three views, then have a guest leave and return. Repeat with Omega Iris if you use it. The simulated four-view test verifies assignments and retention of animations. Rendering and performance on hardware still need confirmation.

### Graphics settings for all modes

Open **SETTINGS → Launch and graphics**. You can also press **L3**, **R3** or **F6** on the home screen or in **SETTINGS**. If one stick button is your Hotkey, use the other. Settings apply to every mode on this PC. All views share the same graphics preset. You can set **First-person body** and **3D skin layers** separately for P1 through P4. Each adventure still has its own player limit.

The second row, **Graphics preset**, offers three choices. Confirm with **A / ✕** or **Enter**. You can keep the same FPS and VSync settings across presets.

| Preset | Visuals | Solo distance | Distance for 2–4 players | Simulation |
| --- | --- | --- | --- | --- |
| Custom | Restores your choice of renderer, textures and shaders | Your setting | Your setting | Set by the game |
| Realistic | Your choice of textures, Derivative 26.5 and OpenGL | 16 chunks | 12 chunks | 8 chunks |
| Ultra realistic | Your choice of textures, longer view distance and destruction effects with Physics Mod | 32 chunks | 16 chunks | 12 chunks |

**Changing trees, grass and blocks**

1. In **Settings → Launch and graphics → Graphics preset**, choose **Realistic** or **Ultra realistic**.
2. Scroll down to **Textures**. Try **rotrBLOCKS 128x · 3D** for fuller foliage. With four players, start with **Realistic** and the less demanding **rotrBLOCKS 128x · 2D**. **ModernArch 128x** suits modern buildings and **Optimum Realism 64x** offers detailed blocks.
3. If you picked a pack other than Patrix, set **Patrix mobs** just below **Textures**. Keep **Yes** (default) to combine Patrix animals with rotrBLOCKS foliage, for example. **No** keeps the mobs from your chosen pack or the base game.
4. Confirm with **A / ✕** or **Enter**. For rotrBLOCKS, accept the author’s terms. The launcher remembers a separate pack for **Realistic**, **Ultra realistic** and **Custom**.

Both realistic presets share the **Patrix mobs** setting. With **Yes**, the launcher gives priority to the mob models, textures and variants available in the Patrix archive. It prepares them on your PC and leaves the original ZIPs intact. Blocks and plants come from your chosen pack. The in-game result still needs checking. The default [Patrix 32× Basic](https://www.curseforge.com/minecraft/texture-packs/patrix-32x/files/9400829) pack already includes its own mobs, so this row disappears when you select it. For your character’s outfit, open [**Settings → Skins**](#choose-your-skins).

With any texture pack, both realistic presets keep [Derivative](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166), Lithium, Continuity (glass fix), Entity Model Features (EMF) and Entity Texture Features (ETF). Changing textures leaves distances, player animations and the preset’s physics unchanged.

Derivative keeps normal maps for surface detail. Specular maps and parallax stay off to avoid the red artifacts reported by [Darknior](https://github.com/Darknior/Bato-Minecraft/blob/v0.5.1/docs/ultra-realism.md). The [render distance module](../bridge/distance/RenderDistance.java) responds when you switch between one and multiple local views. Network players alone do not trigger this change. The server may cap the distance. Four-player performance still needs measuring on Batocera.

**Player animations.** Open **Settings → Launch and graphics → Player animations**, select **Smooth**, then confirm **Apply** with **A / ✕** or **Enter**. In the world, press **D-pad Up** or **F5** and move around to see your character in motion. To turn the mod off, go back to **Classic** (default) and apply your choice.

The launcher downloads [Smooth Player Animations 2.1.0+26.3 for Fabric](https://modrinth.com/mod/smoothplayeranimations/version/F86g7aQe) (`spa_packs`) and Fabric API as needed. The port does not distribute these JARs. This client-side setting applies to all views and modes on this PC, with or without Patrix.

- **PNG skin** · Smooth Player Animations animates walking, running and jumping, even when another player uses a 3D model.
- **3D model** · When at least one player uses a model, choosing **Smooth** also loads `couchcraft-motion.jar`. This experimental bridge moves arms and legs during walks and runs. It animates the arm swinging a tool or mining a block whether you’re standing still or walking. In first person, the swing also applies to the hands that Better Player Model draws separately. Results vary by model. Eating, drinking, shooting a bow and other special actions keep their original animations, as do incompatible models.

With **Smooth**, the launcher also loads [Couchcraft Animations](../bridge/animations/SharedViews.java). This fix preserves movement in each view as Couchcraft switches players. If you already selected **Smooth**, just update the launcher. To check the result, have P1 run while P2 mines with a pickaxe. Watch both views, then switch cameras with **F5** and swap roles. Split-screen rendering still needs confirmation on Batocera.

If Classic Minecraft reports an animation conflict, close the game and move the old JARs involved out of `/userdata/saves/minecraft/mods/`. Look for the IDs `smoothplayeranimations`, `smoothplayeranimations_lv2` and `mc_motion_matching`. Restart the game.

**First-person body and 3D skin layers.** Each effect defaults to **No** and can be set independently. In **Settings → Launch and graphics**, press **Left / Right** on either row to change that setting for everyone. To adjust an effect for individual players, follow these steps.

1. Select the effect and open **Per player** with **Y / △** or **F2**.
2. Pick a slot from **P1** to **P4** with **Up / Down**. Change its value with **Left / Right**. With a mouse, click the slot you want.
3. Return to the list with **Y / △** or **F2** to adjust the other effect. In the panel, **B / ○** or **Esc** cancels changes to that row.
4. Press **A / ✕** or **Enter** to apply your choices to every mode. For example, you can show the body for P1 and P2 and enable 3D layers for P2 alone.

**First-person body** lets you see your character when you look down. With a YSM model, this effect is experimental. It hides your head only in your own first-person view. Everyone else still sees your whole character. If an accessory gets in the way, turn the effect off for your slot. Four-player rendering still needs confirmation on Batocera.

**3D skin layers** adds depth to details on the outer layer of a PNG skin. YSM models keep their original shape regardless of this setting. Press **D-pad Up** or **F5** and look at your character up close from an angle. In **Video games**, for instance, compare Link’s tunic to Mario’s overalls. The tunic covers more of the torso. A skin without a second layer stays flat.

On Fabric 26.3, CustomSkinLoader 15.2 already supplies a texture that 3D Skin Layers 1.12.0 can read. When **3D skin layers** and **Player animations → Smooth** are both on, the launcher automatically adds [Couchcraft Relief](../bridge/relief/AnimatedLayers.java) so raised parts of PNG skins follow the motion, even when other players use 3D models. It runs on the client and leaves the PNGs and original mods unchanged. To compare results, keep the same skin and switch only the animations to **Classic**. The in-game result still needs confirmation on Batocera.

**Comparing previews.** In **Launch and graphics**, highlight **Graphics preset**, **Complementary shaders**, **Textures**, **Render distance** or, with shaders active, **Shader quality**. Press **Y / △** or **F2** to enlarge the preview for that row. Here, **Left / Right** browses values for this setting alone without applying them. Press **B / ○** or **Esc** to return to the form.

Images from the authors and Darknior give you an idea of the results, which may vary on your PC. The **Realistic** landscape illustrates the Derivative shader. The author does not specify which textures the image uses. Diagrams show differences in distance and quality. Other settings, such as the FPS cap, have an explanation without a preview.

**Using your own screenshots.** Press **F2** in Minecraft. Next time you open the launcher, your latest screenshot illustrates the preset, pack, animations and player effects you chose on this PC. For **Custom**, the other visual settings must also match. To compare two packs, take both screenshots in the same spot.

Originals stay in `screenshots/` and no screenshots are sent online. The launcher stores copies in `/userdata/saves/minecraft/catalogue/graphismes/` and keeps the eight most recent ones for **Custom** (`custom-<empreinte>.png`). The previous `custom.png` copy stays on disk. Press F2 in the game again to associate an image with your current settings.

**Waves and physics.** Ultra realistic uses [Physics Mod 3.2.8 public](https://modrinth.com/mod/physicsmod/version/jTBmURC6). For the Ocean V3 waves in the example, place your own copy of `physics-mod-pro-v190b-fabric-mc-26.3.jar` in `/userdata/saves/minecraft/catalogue/imports/`. Apply Ultra realistic again. The launcher checks the file, prepares the Ocean V3 variant of Derivative on your PC and keeps the original archive. To go back to the public edition, remove the Pro JAR from imports and confirm the preset again. The launcher does not distribute the Pro edition.

**Exceptions.** Anaglyph, Tales of Silta, Rule Zero and City of the Dead keep their own resources and do not use the two realistic presets. In other modes, choose **Custom** to return to the manual settings below. JARs added by the two realistic presets stay in temporary sessions.

The right panel explains each value as you press **Left / Right**. Compare options before you confirm. Updates keep your shared settings. If you still had individual settings for each adventure, the launcher uses those from **Classic Minecraft**.

| FPS counter | Vertical sync |
| --- | --- |
| ![Always show FPS](../interface/fps.jpg) | ![Turning on VSync](../interface/vsync.jpg) |

1. Select a setting with **Up / Down** and change it with **Left / Right**. For a first game with four players, try **Reimagined**, **Medium**, **12 chunks** and **OpenGL**.
2. Press **A / ✕** or **Enter** to download and check the components. **B / ○** or **Esc** cancels pending changes. If a download fails, the previous selection stays in place.
3. Select **PLAY** on the home screen. If CLauncher opens, keep **26.3** and **Fabric** and press **Start**. Once P1 loads the world, each guest presses **Start**. To reduce the load, try 8 chunks, Low quality or Omega without shaders.
4. To reset graphics for every mode, reopen **SETTINGS → Launch and graphics** and press **X / □** or **F5**, then **A**. Your direct launch setting stays the same. On an installed mode’s page, X / F5 updates the mode.

| Setting | Options and limits |
| --- | --- |
| Engine | Classic Couchcraft uses the standard renderer. Omega adds Sodium for terrain and Iris for shaders. Try Omega without shaders to compare four-player performance. |
| Shaders | [Reimagined](../interface/shaders.jpg) keeps blocky clouds. Unbound gives the sky and water a more realistic look. Both enable Omega. Rule Zero keeps shaders off. |
| Quality | Affects shaders only. Shadows reach 96 blocks on Low, 128 on Medium, 192 on High and 224 on Ultra. High adds mob shadows. Ultra adds colored lights, puddles and more. |
| Night brightness | **Natural** (default) keeps the shader’s brightness. Try **Slightly brighter**, **Bright** or **Very bright** to see players better at night. |
| Depth of field | Only for **Realistic** and **Ultra realistic**. **Sharp foreground** (default) samples distance at nine points per view. Your character and the first five blocks stay in focus. Focus follows the scenery smoothly, with limited blur in the distance. **Cinematic** focuses on your target and blurs what lies in front and behind it. **Light** keeps that focus at 20% of the blur strength. **Off** disables the effect. |
| Textures | Vanilla, Faithful 32x and 64x, Stay True Updated, Optimum Realism 64x, rotrBLOCKS 128x in 2D or 3D and ModernArch 128x. “Game packs” keeps your packs in Classic Minecraft and uses Vanilla in other modes. Anaglyph, Tales of Silta, Rule Zero and City of the Dead always keep their own resources. |
| Render distance | Game setting, 8, 12, 16, 24 or 32 chunks. Simulation distance stays the same. |
| Player animations | **Classic** (default) keeps the original game and 3D model movements. **Smooth** enables Smooth Player Animations for PNGs and adapts walking, running, tool swings and mining to compatible 3D models (experimental). |
| First-person body | [First-person Model 2.8.0](https://modrinth.com/mod/first-person-model/version/habJ03jb) with Not Enough Animations 1.12.8 and Fabric API. Press **Y / △** or **F2** to choose players. In the game, **F6** affects all enabled views. YSM model support is experimental. |
| 3D skin layers | [3D Skin Layers 1.12.0](https://modrinth.com/mod/3dskinlayers/version/Dt9uLOmM) adds depth to the outer layer of PNG skins. Press **Y / △** or **F2** to choose players. YSM models already have their own shape. |
| Graphics API | Game setting, OpenGL or Vulkan. Vulkan enables Omega. The game treats this as a preference, subject to hardware and driver support. The port still handles input through X11 / XWayland. |
| Show FPS | **Always** shows Minecraft’s built-in counter during play. **With F3** shows it only in the debug panel. **Game setting** restores the mode’s own choice. |
| VSync (vertical sync) | **On** reduces screen tearing when you turn the camera. **Off** may reduce input lag. **Game setting** restores the mode’s own preference. |
| [FPS limit](../interface/limite-fps.jpg) | **30, 60, 90 or 120 FPS** cap the number of frames rendered per second. **Unlimited** removes Minecraft’s cap. **Game setting** restores each mode’s previous value. |

**If P2 looks completely black at night**, try **Settings → Launch and graphics → Night brightness → Bright**, then confirm **Apply**. The row appears for **Realistic** and **Ultra realistic** (Derivative or Derivative-Pro). In **Custom**, first enable **Complementary Reimagined** or **Unbound**. All views share this setting. It leaves the game’s gamma untouched and has no effect in modes without shaders, such as Rule Zero.

**If your weapon looks blurry in first person**, choose **Settings → Launch and graphics → Depth of field → Sharp foreground**, then confirm **Apply**. You can keep First-person Model and your animations. For this setting shared by all views, the launcher builds a Derivative variant on your PC from the verified ZIP. The original stays intact and no extra download is needed. When the camera is behind your character, the shader also samples distances on both sides of the character so focus doesn’t lock onto the head. It limits the blur radius to two pixels and retains part of the sharp image. To isolate the effect, switch to **Off**, restart the game and aim at the same block.

The FPS counter, VSync and FPS limit work independently. All three default to **Game setting** to keep each mode’s preferences. The port uses `debug-profile.json` for the counter, then `enableVsync` and `maxFps` in `options.txt` for sync and the limit. Once confirmed, your choices take effect next time you launch the mode.

**On a 60 Hz TV**, start with [60 FPS](../interface/limite-fps.jpg). With four players, the cap applies to the whole window. If the frame rate varies considerably between 30 and 60 FPS, try 30 FPS for steadier motion. Even on **Unlimited**, VSync or the driver may still limit the number of frames displayed.

**To compare two settings**, enable **Show FPS → Always**. Wait for the terrain to load. Note the frame rate and turn the camera. Quit the game, change just one option and return to the same spot with the same number of players. In split-screen, the counter measures the frame rate of the entire window. Classic Couchcraft may repeat the counter in several views. With Omega, check P1’s view first.

In **Custom**, choose [Faithful 32x](https://modrinth.com/resourcepack/faithful-32x) under **Textures** for finer detail or [Stay True Updated](https://www.curseforge.com/minecraft/texture-packs/stay-true-updated/files/10464448) to change wood and vegetation. In SuwLeBalai’s 16× port of Stay True, Minecraft 26.3 ignores seven block files with spaces in their names. The Custom preset adds neither OptiFine nor Continuity. Connected textures still need testing.

#### Detailed textures

![Selecting rotrBLOCKS 3D foliage in Launch and graphics](../interface/textures.jpg)

Open **Settings → Launch and graphics → Textures**. Browse with **Left / Right** and confirm with **A / ✕** or **Enter**. The launcher downloads the pack from its author, verifies its size and checksum, then caches it. If you enable **Patrix mobs**, it also downloads Patrix as needed. The change applies on the next launch without creating another game mode or a copy of the world.

| Free pack for Java 26.3 | Download | Tips |
| --- | ---: | --- |
| [Faithful 64x, Release 15](https://modrinth.com/resourcepack/faithful-64x/version/6QfM0mZq) | 18.5 MiB | Custom preset only. Keeps the original look with finer details. A good first choice for four players. |
| [Optimum Realism 64x, R4.2.3](https://modrinth.com/resourcepack/optimum-realism/version/7L50ruc8) | 74.5 MiB | Realistic blocks. Some [advanced effects](https://optimumrealism.com/installation) need extra mods that the port does not install. |
| [rotrBLOCKS 128x, V89 2D](https://modrinth.com/resourcepack/rotrblocks/version/gYECQJlq) | 188.6 MiB | Flat foliage. Try this first for split-screen. |
| [rotrBLOCKS 128x, V89 3D](https://modrinth.com/resourcepack/rotrblocks/version/QKS1LuEc) | 189.4 MiB | 3D foliage, more demanding in forests. Try Omega Iris. |
| [ModernArch 128x, v5.0.1](https://modrinth.com/resourcepack/modernarch/version/HeRGAuwe) | 243.7 MiB | Detailed materials for modern buildings. If the game cannot load the textures, go back to 64x. |

Textures work independently of your shader choice. With **Complementary Reimagined** or **Unbound**, the launcher selects the labPBR material format for Optimum Realism, rotrBLOCKS and ModernArch. Parallax stays off on **Low** and **Medium**. Higher levels use your parallax setting or the shader’s default. Check effects and four-player performance on your machine.

The authors host the ZIPs in their repositories. [Faithful Resource Pack](https://faithfulpack.net/) publishes Faithful 64x under its [license](https://faithfulpack.net/license). Use the free editions for personal use. Before installing either rotrBLOCKS variant, the launcher asks you to accept [illystray’s terms](https://illystray.com/terms/).

#### Omega engine

Omega mode uses [Darknior’s](https://github.com/Darknior/Bato-Minecraft/tree/v0.5.1) builds of [CouchcraftOmegaIris lab.8](https://github.com/Darknior/CouchcraftOmegaIris/releases/tag/lab-v0.4.4), [Iris lab.2](https://github.com/Darknior/Iris/releases/tag/lab-v0.2.0) and [Sodium lab.2](https://github.com/Darknior/Bato-Minecraft/releases/tag/v0.2.0). The port loads these three JARs alongside Fabric API in the session folder. The original Couchcraft JAR stays in place. In Classic Minecraft, the session also includes your personal JARs, which may affect compatibility. Avoid combining multiple engines or controller mods.

Both styles use the same [official Complementary Unbound r5.10.1 ZIP](https://modrinth.com/shader/complementary-unbound/version/6R8q1g3h). The Iris menu shows this name even in Reimagined mode. The port sets `SHADER_STYLE` and quality options in the adjacent `.zip.txt` file. The launcher reapplies your explicit choices at startup.

The `/userdata/saves/minecraft/catalogue/graphismes/` folder holds verified downloads and, once confirmed, your shared settings in `global.json`. The `*.origine.json` files store the values to restore for each mode. Keep them in place. To repair the cache, open **Launch and graphics** and confirm again. If the screen stays black after a change, try OpenGL or reset the graphics. With the game closed, run this command over SSH to restore the default graphics for all modes.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py graphismes classic --defaut
```

### Built-in guide

On the home screen, choose **HELP** or press **F3**. The layout and controller icons match **GAME MODE**. Use **Up / Down** to choose a topic and **Left / Right** to scroll the text. The first topic explains how to set up Minecraft and enter your first world. The others cover controls, split-screen, LAN, **Online VoxLink**, **Voice chat**, files, updates and troubleshooting. **Install the port** includes the SSH command for another machine.

In **GAME MODE**, press **Left** or **F3** to open the guide for the highlighted entry. Check installation requirements, dependencies, first objectives and limits for each profile even before downloading it. The catalog offers content for Minecraft Java 26.3 with Fabric. **B / ○** or **Esc** returns to the screen where you opened the guide. You can read it offline.

### Choosing a four-player adventure

In **GAME MODE**, click **4-player campaigns** or use the filter shortcut. The **Solo**, **2 players**, **3 players** and **4 players** buttons cover all genres. The **Imports** filter groups Rule Zero and BetterEnd. They also appear in **All** once the required file is present or the entry is installed. The filter stays selected while you read a guide or install a mode. It does not connect any controllers.

Each entry lists the intended local player count, split-screen and LAN support, length, content language, difficulty and family tips. Play times, difficulty and family recommendations are estimates. Compatibility marked “To be confirmed” still needs a real play session on Batocera. The guide specifies what has been verified.

| Campaign | Getting started and progressing | Installation |
| --- | --- | --- |
| **Les lettres de minuit** | FR · Requires four players. Decipher Léonie’s letters by matching items at four sorting stations. About 25–50 min. | Automatic |
| **La boussole des brumes** | FR · Requires four players. Follow Nori’s trail, cross a ford and climb through tunnels to the summit. About 45–90 min. | Automatic |
| [The Last Adventure](https://github.com/jannispkz/mc-the-last-adventure) | EN · Six doors, six trials and two boss fights. The group must progress together. | Automatic |
| [New in Town](https://modrinth.com/datapack/new-in-town) | EN · Build and defend a settlement. Pick up a log and open the *Town Charter* book on clear ground away from water. | Automatic, version 2.27.1 |
| [Rule Zero](https://www.curseforge.com/minecraft/worlds/rule-zero/files/10306543) | EN · Five chapters, 20–30 min. Includes flashing lights and an upside-down view. The launcher turns shaders off for this map. Wait for all guests before ringing the bell. | Local ZIP 1.0.1 |
| [Ultimate Warrior · City of the Dead](https://www.planetminecraft.com/project/ultimate-warrior-city-of-the-dead/) | EN (unconfirmed) · Explore a zombie-infested city. Choose the co-op campaign. | Automatic, version 1.1.5 |
| **Le phare de Brume** | FR · Relight the lighthouse. Each player completes six objectives. | Automatic |
| **La fête du moulin** | FR · Share the harvest to save the banquet. Each player progresses individually. | Automatic |

**For the two stories that require exactly four players**, create a normal Survival world. Peaceful difficulty works. Read the chat and gather all four players together. Each player holds their item in their main hand. The chapter is complete when all four conditions are met at the same time. You keep all items. The story waits whenever there are more or fewer than four active players, excluding spectators. The world saves your chapter. Create a new world to restart after the epilogue.

**City of the Dead** downloads from UpsetNoodles’ Google Drive. Select **Install**, then press **Start** on the entry. In Singleplayer, open **Ultimate Warrior [1.1.5]** and choose the co-op campaign. If you have the original ZIP, put it in `/userdata/saves/minecraft/catalogue/imports/` under the name `Ultimate Warrior [1.1.5].zip`. The launcher also accepts the previous filename `ultimate-warrior-city-of-the-dead-52463-v1.1.5.zip` if the file is identical. It checks the size and SHA-512 hash before extraction. A world you’ve already started stays in place.

In **GAME MODE → Imports**, **Rule Zero** requires the original ZIP with its soundtrack and resources. Open the entry and select **Wait for file**. Copy `RuleZero-26.3.zip` from the author’s page to `/userdata/saves/minecraft/catalogue/imports/`. If it’s already there, choose **Install**. The launcher checks paths, verifies that the archive contains exactly one Java 26.3 world and looks for the bundled pack for LAN guests. It has no reference hash for this ZIP.

### Other content available on demand

| Profile | Getting started |
| --- | --- |
| [Anaglyph](https://github.com/Ctarron/Anaglyph/releases/tag/v1.1.4) | Two-player puzzle map, 30–45 min. Includes the resource pack for LAN play. |
| [BlazeandCave’s Advancements](https://modrinth.com/datapack/blazeandcaves-advancements-pack) | Over 1,000 goals. Version 1.21.1 of Cavinator1’s pack here corresponds to Minecraft 26.3. |
| [Advancement Recipes](https://modrinth.com/datapack/advancement-recipes) | Complete quests to unlock recipes. |
| [Dungeons and Taverns](https://modrinth.com/datapack/dungeons-and-taverns) | Explore dungeons and hunt for treasure. |
| [Qraftyfied](https://modrinth.com/datapack/qraftyfied) | Discover new structures. |
| [Terralith](https://modrinth.com/mod/terralith) | Explore biomes with Lithostitched. |
| [BetterNether](https://modrinth.com/mod/betternether) | Step through a Nether portal. The profile includes WunderLib, WorldWeaver and BCLib. |
| [Farmer’s Delight Refabricated](https://modrinth.com/mod/farmers-delight-refabricated) | Grow crops and cook together. |
| [Tales of Silta 2.2](https://modrinth.com/datapack/tales-of-silta/version/ToS-2.2-for26.3) | Spells and boss fights in Survival. The launcher installs Fabric API, the data pack and the required visuals. |
| [The Twilight Forest](#the-twilight-forest) | Automatic installation with sound effects and a French language add-on. Open a portal to a new dimension, explore its dungeons and defeat bosses to reach new areas. |

In **Le phare de Brume** and **La fête du moulin**, follow the chat and the **Advancements** menu. If you already have an item, put it in a chest and pick it up again. Fabric API loads the data for these profiles when you create the world.

### The Twilight Forest

The [unofficial Re26 port for Fabric 26.3, version 4.8.4219](https://github.com/Lonmo0208/Twilightforest-Re26/releases/tag/Fabric-26.3-4.8.4219) adds a dimension to your world. You reach it through a portal you build in Survival.

1. In **GAME MODE → All → The Twilight Forest**, select **Install** with **A / ✕** or **Enter**. The launcher sets up the mod with its sound effects, Fabric API and Fabric Loader **0.20.0 or later**. Forge Config API Port is already included.
2. To use the French add-on, choose **Français** in language settings. It translates the explorer’s journal, goals, menus, names and subtitles.
3. In **Singleplayer**, create a Survival world. Dig a **2 × 2** pool one block deep and fill it with water. Plant a flower on each of the **12 dirt blocks** around it, including the corners. Throw **one diamond** into the water. Enter the portal after the lightning strike.
4. Look for the **Naga** in its courtyard, then follow the goals in **Advancements**. Always reopen this world from the same entry.

**Automatic download.** The launcher requests only the parts of the JAR that exclude the nine music tracks. If the server refuses partial reads, installation stops. Try again later or use your own full original.

**To keep the music**, copy the intact [original JAR](#authors-original-files) into `/userdata/saves/minecraft/catalogue/imports/` and select **Install**. If the entry is already installed, choose **Update** with **X / □** or **F5**. The launcher checks the JAR’s size and SHA-256 hash. It prefers a valid original even if you renamed it and kept the `.jar` extension or if it’s already in the classic profile’s `mods/` folder. Updating preserves the full JAR if installed and keeps your worlds.

Split-screen, LAN and VoxLink still need testing on Batocera. For network play, install the same version on every PC.

The [French add-on](../twilightforest-fr.json) adapts and expands on [text from TeamTwilight and the Re26 contributors](https://github.com/Lonmo0208/Twilightforest-Re26/tree/Fabric-26.3-4.8.4219/src/main/resources/assets/twilightforest/lang). It uses the same [CC BY-NC-SA 4.0 asset license](https://github.com/Lonmo0208/Twilightforest-Re26/blob/Fabric-26.3-4.8.4219/ASSET_LICENSE). It applies only to this entry and has priority over the selected textures.

### Authors’ original files

To install **Tales of Silta** from Modrinth, press A. For the graphics pack, the launcher requests only the sections containing visuals, excluding the music tracks. It checks the server’s partial response, the version, the hashes of those sections and the ZIP prepared on Batocera. If the server refuses a partial read, installation stops. Try again later or use your original ZIP.

**[BetterEnd 26.303.0](https://modrinth.com/mod/betterend/version/bJL5FcNQ)** uses a JAR that includes music. [Team BetterX’s terms](https://github.com/quiqueck/BetterEnd/blob/release/26.3/LICENSE.ASSETS) require its resources to remain in the intact official JAR. Download it manually.

1. In **GAME MODE → Imports → BetterEnd**, choose **A · Wait for file**. Cancel with **B** or **Esc**.
2. Copy the JAR listed below to `/userdata/saves/minecraft/catalogue/imports/`, accessible on the network share under **saves → minecraft → catalogue → imports**. Keep the file intact. The catalog can also reuse a copy in the classic profile’s `mods/` folder.
3. The launcher checks the size and SHA-512 hash, then installs the profile with Fabric API, WunderLib, WorldWeaver and BCLib. If the JAR is present when you open the menu, just select **Install**.

| Profile | Original in `catalogue/imports/` | Use |
| --- | --- | --- |
| BetterEnd | `better-end-26.303.0-fabric.jar` | Required. Renamed files with the .jar extension are also recognized. |
| The Twilight Forest | `twilightforest.re26-26.3-4.8.4219-fabric.jar` | Optional for music. Only the Re26 port for Fabric is supported. |
| Tales of Silta | `resourcepack_tales_of_silta_26.3.zip` | Optional. The data pack still installs automatically. |

If you have the full Tales of Silta ZIP, keep the filename shown above and copy it over before installing or updating with **X / F5**. Previously installed originals remain usable. The launcher rejects modified files and files from other versions.

### Data, updates and LAN

**Finding old worlds.** The update makes a one-time copy of worlds from the former Local skins, Faithful 32x, Stay True Updated and Super Mario Mash-up entries in **Classic Minecraft → Singleplayer**. Each copied folder starts with the old entry’s name in square brackets. The world name in Minecraft stays the same. A number distinguishes folders if names conflict. Continue your game on the copy.

Originals stay under `/userdata/saves/minecraft/catalogue/profils/` in `skins/saves/`, `faithful/saves/`, `staytrue/saves/` and `mario/saves/`. Allow enough space for the copies. The installer reports folders it cannot copy over SSH, for instance if a world contains a symbolic link. Fix the issue and rerun the installer. The `catalogue/mondes-repris/` folder tracks completed copies so future updates won’t recreate them.

- Each profile uses `/userdata/saves/minecraft/catalogue/profils/<id>/`. Worlds are in `saves/`, settings in `config/` and the log in `logs/latest.log`. The launcher copies guest profiles from the classic game during initial setup. Subsequent changes are independent.
- Updates and reinstalls never overwrite existing maps. An update backs up worlds, settings and the manifest in `catalogue/sauvegardes/`. Allow enough space. Removing add-ons leaves worlds and settings in place.
- Files come from the original projects. See [catalogue.lock.json](../catalogue.lock.json) for versions, declared licenses and hashes. The launcher adapts data ZIPs into resource modules locally. This repository does not redistribute the authors’ JARs or maps.
- A launcher update may offer new content. Press **X / F5** to apply the offered version or repair a profile. The catalog does not automatically pick the latest mod release.
- The profiles’ JVM settings isolate the JARs in `.session/mods` from CLauncher optimizations. The port manages the `.session` and `.actif` folders and their targets. Keep personal additions in the classic profile.
- [Local network settings](#local-network) are in `/userdata/saves/minecraft/catalogue/reseau.json`. Worlds stay on the host PC and each PC installs its own mods.

### Returning to the standard launch

Close Minecraft and CLauncher, then use this command. It restores the classic entry and keeps your profiles.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py retirer
```

To list or install profiles over SSH, use the same program with `lister` or `ajouter anaglyph`. To launch a profile directly over SSH, use `jouer anaglyph` or `jouer classic`.

### Checks

The `python3 -m unittest discover -s tests -v` command tests the menu, filters, guide, controller events, stories, dependencies, hashes, imports and rollback offline. The catalog has 17 automatic profiles, 2 imports and 11 additional combinations of activities. The four French stories and New in Town passed data loading checks on Java Edition 26.3. Menus and language switching were tested in GTK in all five languages at 720p and 1080p with four simulated controllers. Data and Fabric dependency checks do not cover rendering, mixins or physical controllers. To try four views, choose Les lettres de minuit and check that the chapter resumes after P4 leaves and rejoins.

With JDK 21, `python3 bridge/animations/check.py` rebuilds the animation add-on, compares the JAR and simulates P2 through P4 joining and leaving. Pass the path to the official Smooth Player Animations JAR as an argument to check its hash and the two targeted methods as well. After a change, rebuild with `python3 bridge/animations/build.py` and update the JAR’s SHA-256 in `graphismes.py`.

For 3D skin layers, `python3 bridge/relief/check.py` checks the JAR and all six skin parts in four simulated views. Pass the path to the Smooth Player Animations JAR to check the second render pass signature as well. To rebuild this add-on, use `python3 bridge/relief/build.py` and then update `RELIEF_HASH` in `graphismes.py`.

#### Testing voice chat on two Batocera PCs

1. Check both microphone meters, then start a private **Classic Minecraft** room with **Group** on the host. Check that voices travel both ways while holding **Hotkey + L3** and transmission stops on release.
2. Add a controller on the host. Check that players on that PC share the same microphone. Move the characters on the two PCs apart and make sure you can still talk.
3. Restart with **Proximity** and **Voice activation**. Try muting, then check that the volume drops with distance. Finally, connect with voice chat disabled on the guest PC.

#### Testing online play on two Batocera PCs

1. Use two separate internet connections. Select **Classic Minecraft** on both PCs, then create a private room with a password in a test world. Check that **Local VoxLink profiles** is set to **No**, choose **Yes** and confirm with **Allow and play**. If both PCs use `Joueur1`, check that the form suggests a different guest name.
2. On the guest PC, check that the room is absent from the public list. Try an incorrect password, then restart **Online VoxLink** with the correct one. Check that the mod shows the connection attempt in Minecraft, the game joins the host’s world and both players can see each other. Then try a second controller on the host.
3. Leave the host world and make sure the guest disconnects. Open another world in the same session and verify that the old code cannot be used to join it.
4. Repeat with a **Custom survival** combination never launched on either PC. Go directly from its entry to **ONLINE → Online VoxLink**. Verify that **Local VoxLink profiles** has returned to **No** before choosing **Yes** again. Check that the guest name was saved and **PLAY** kept the local name. Check that a public room for a different combination stays hidden, then try the same selection on both PCs.
5. To test the public list, use only the test world. Cancel the first publication, then confirm the next. Check the backup, make sure the room appears on the second PC and verify that it disappears after closing.

## Controller shortcuts

| Action | Control |
| --- | --- |
| Move the pointer in CLauncher | Left stick or D-pad |
| Move the pointer in Minecraft menus | Left stick |
| Click | **A** on Xbox or **✕** on PlayStation |
| Start **Play** in CLauncher | **Start / Options** |
| Open or close the on-screen keyboard | **Hotkey + Select** or **Hotkey + R1** if Hotkey and Select use the same button |
| Return to EmulationStation | **Hotkey + Start / Options** closes Minecraft and CLauncher |

To use the on-screen keyboard, first select a text field with P1. Move with the D-pad or left stick, confirm with **A / ✕**, and close with **B / ○**. Couchcraft shows its own keyboard for guest profiles.

## Split-screen and LAN

- **On the same PC**, use P1 to create or open a world in **Singleplayer**. Once in the world, press **Start / Options** on P2’s controller and choose a profile. To assign a free controller to P1, press **View / Create** on that controller.
- **If a controller turns off during play**, turn it on again and wait a second. If its view is still open and the controller is recognized, it returns to its slot. Automatic reconnection may fail when two controllers are indistinguishable. To take over P1 with a free controller, use **Select / View** or **Create**. **Start / Options** may open the new guest selector.
- **From another PC**, join the world in **Multiplayer** on the same network with a compatible Minecraft version. Singleplayer worlds automatically open to LAN. If the world does not appear in the list, use **Direct Connection** with the host’s IP address and the port shown in chat.
- **To disable automatic LAN sharing**, go to **Settings → Network**, select **Auto-open to LAN → No** and save. Turn it back on to host a VoxLink room.

## Worlds, mods and packs

Your game data is in **`/userdata/saves/minecraft`**. Open the **saves → minecraft** network share to access it and add your content while Minecraft is closed.

| Relative path | Contents |
| --- | --- |
| `saves/` | Minecraft worlds |
| `saves/<monde>/datapacks/` | A world’s data packs |
| `mods/` | Mods compatible with Fabric and the installed version of Minecraft |
| `resourcepacks/` | Resource packs to enable in the game |
| `config/` | Mod settings |
| `screenshots/` | Screenshots |

The launcher and Java are installed in `/userdata/system/minecraft-couchcraft`. The port has its own folder and Java runtime.

## Updates and troubleshooting

The [launcher and catalog](#launcher-updates) follow the channel you chose at installation. The port checks separately for compatible **Couchcraft 0.2.x** and **Temurin 25** patches at most once a day. Each release pins the Minecraft and CLauncher versions.

To check your installation or look for patches manually, close Minecraft and CLauncher, then run these commands.

```sh
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py verifier
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py mettre-a-jour
```

| Log | Location |
| --- | --- |
| Minecraft | `/userdata/saves/minecraft/logs/latest.log` |
| CLauncher | `/userdata/system/minecraft-couchcraft/home/.clauncher/logs/` |
| Controller in CLauncher | `/userdata/system/minecraft-couchcraft/manette-clauncher.log` |
| On-screen keyboard | `/userdata/system/minecraft-couchcraft/clavier-virtuel.log` |

Classic Couchcraft disables Sodium and Iris. The catalog’s Omega mode loads its own adapted versions. If controller shortcuts do not respond, check the **Hotkey**, **Start** and **Select** or **R1** assignments in EmulationStation.

## Projects used

- [CLauncher](https://github.com/chepupel123/CLauncher)
- [Couchcraft](https://github.com/zortos293/Couchcraft)
- [VoxLink Fabric](https://modrinth.com/mod/voxlink/version/1yxkyz6M) for Online VoxLink rooms
- [Fabric](https://fabricmc.net/)
- [Eclipse Temurin](https://adoptium.net/)
