# Minecraft Couchcraft for Batocera

[Français](../README.md) · **English** · [Deutsch](README.de.md) · [Español](README.es.md) · [Italiano](README.it.md)

Play **Minecraft Java 26.3** on **Batocera x86-64** with a controller, solo or with **2–4 players in split-screen** on one PC. The standalone launcher sets up Minecraft, Fabric and Couchcraft. It runs independently of PartyDeck.

[Latest stable release](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest) · [Full guide (FR)](../GUIDE.md) · [Troubleshooting (FR)](../GUIDE.md#mises-à-jour-et-dépannage)

## Install or update

Close Minecraft, CLauncher and the Couchcraft launcher. Connect your Batocera PC to the internet, then run this command over SSH.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

Refresh the game list in EmulationStation and open **Ports → Minecraft**. If you’re on `test/catalogue`, this command switches you to the stable channel. It keeps your worlds, saved accounts, skins and settings.

The launcher starts in French. Select **PARAMÈTRES → Langue → English** to switch the launcher, help and Minecraft to English. You can change this later in **SETTINGS → Language**.

## Play on the same screen

1. Select **PLAY** with **A / ✕**. The first launch defaults to **Classic Minecraft** with a local profile. If CLauncher opens, keep **26.3** and **Fabric**, then press **Start / Options**.
2. On the first controller, select **Singleplayer** and create or load a world.
3. Once the world loads, have each additional player press **Start / Options** on their controller and choose a profile, one at a time. The screen splits automatically.

To return to Batocera, save and quit the world, then select **Quit Game** in Minecraft.

<p align="center"><img src="../interface/accueil.jpg" width="600" alt="Minecraft Couchcraft launcher on Batocera, shown in French"></p>

## Choose how to play

| What you want to do | Where to go |
| --- | --- |
| Play a campaign with four players | **GAME MODE → 4-player campaigns**. Press **←** or **F3** on a campaign to check the player count and requirements. |
| Combine survival mods | **GAME MODE → Custom survival**. Pick activities to play together. Each combination has its own worlds. |
| Play on the same network | **SETTINGS → Network**. Enable **Auto-open to LAN** on the host. Select **Play as a LAN guest** on the other PC. |
| Play with friends over the internet | **ONLINE → Online VoxLink**. Create a private room, open your world in **Singleplayer** and share the code shown in chat. Set up your mic under **SETTINGS → Voice chat**. |
| Join a Java server | **ONLINE → Online Microsoft**. Scan the QR code to sign in with an account that has access to Minecraft Java. One player per PC. |

For LAN and VoxLink, choose the same mode and mods on each PC. Local profiles use unverified names, so only allow them when playing with people you trust.

## Make it your own

- **SETTINGS → Skins** opens the wardrobe. Press **Y / △** or **F7** to pick a 3D character for each player, then **Start / Options** to save. The launcher includes 34 models. Add 22 more with the optional **Wine Fox & Friends** pack. 3D models stay on this PC.
- **SETTINGS → Launch and graphics** lets you adjust textures, shaders and frame rate. Select **Player animations → Smooth** to animate walking and mining on compatible models.

Worlds and game files are stored in `/userdata/saves/minecraft/`. Press **F3** on the home screen to open the offline guide under **HELP**.

More in French · [Controller shortcuts](../GUIDE.md#commandes-à-la-manette) · [Microsoft accounts](../COMPTES.md) · [The Twilight Forest](../GUIDE.md#the-twilight-forest) · [3D model credits](../modeles-3d/ysm/CREDITS.md)
