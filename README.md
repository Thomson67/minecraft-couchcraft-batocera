# Minecraft Couchcraft pour Batocera

**Français** · [English](docs/README.en.md) · [Deutsch](docs/README.de.md) · [Español](docs/README.es.md) · [Italiano](docs/README.it.md)

Joue à **Minecraft Java 26.3** sur **Batocera x86-64**, en solo ou en **écran partagé jusqu’à 4 joueurs**. Prévois une manette par joueur. Le lanceur prépare Minecraft, Fabric et Couchcraft sans dépendre de PartyDeck.

[Dernière version stable](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest) · [Guide complet](GUIDE.md) · [Dépannage](GUIDE.md#mises-à-jour-et-dépannage)

## Installer ou mettre à jour

Ferme Minecraft, CLauncher et le lanceur. Sur Batocera, exécute cette commande en SSH avec une connexion Internet.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

Actualise la liste des jeux dans EmulationStation, puis ouvre **Ports → Minecraft**. Si tu viens de `test/catalogue`, la commande te fait passer sur le canal stable. Tes mondes, comptes mémorisés, skins et réglages sont conservés.

Dans **PARAMÈTRES → Langue**, choisis la langue du lanceur, de l’aide et de Minecraft.

## Jouer à plusieurs sur le même écran

1. Choisis **JOUER** avec **A / ✕**. La première partie démarre sur **Minecraft classique** avec un profil local par défaut. Si CLauncher s’ouvre, garde **26.3** et **Fabric**, puis appuie sur **Start / Options**.
2. Avec la première manette, ouvre **Solo** et crée un monde ou charge une sauvegarde.
3. Une fois dans le monde, chaque autre joueur appuie à son tour sur **Start / Options** et choisit son profil. L’écran se divise automatiquement.

Pour quitter, sauvegarde le monde, puis choisis **Quitter le jeu** dans Minecraft.

<p align="center"><img src="interface/accueil.jpg" width="600" alt="Accueil du lanceur Minecraft Couchcraft sur Batocera"></p>

## Choisir une partie

| Envie de jouer… | Où aller |
| --- | --- |
| [En campagne à quatre](GUIDE.md#choisir-une-aventure-à-quatre) | **MODE DE JEU → Campagnes à 4**. Ouvre le guide de la fiche avec **←** ou **F3** pour vérifier le nombre de joueurs et les prérequis. |
| [Avec tes mods préférés](GUIDE.md#survie-à-la-carte) | **MODE DE JEU → Survie à la carte**. Coche les activités voulues. Chaque combinaison garde ses propres mondes. |
| [Sur le même réseau](GUIDE.md#réseau-local) | **PARAMÈTRES → Réseau**. Active **Ouverture LAN automatique** chez l’hôte et choisis **Lancer en invité LAN** sur l’autre PC. |
| [Entre amis sur Internet](GUIDE.md#online-avec-voxlink) | **ONLINE → Online VoxLink**. Crée un salon privé, ouvre ton monde en **Solo** et partage le code affiché dans le chat. Le vocal se règle dans [**PARAMÈTRES → Chat vocal**](GUIDE.md#chat-vocal). |
| [Sur un serveur Java](GUIDE.md#online-microsoft) | **ONLINE → Online Microsoft**. Connecte-toi par QR code avec un compte qui a accès à Minecraft Java. Un seul joueur par PC. |

En LAN et avec VoxLink, sélectionne le même mode et les mêmes mods sur chaque PC. Réserve les profils locaux aux joueurs de confiance, car leurs pseudos ne sont pas vérifiés.

## Personnaliser ta partie

- [**PARAMÈTRES → Skins**](GUIDE.md#choisir-mes-skins) ouvre le vestiaire. Appuie sur **Y / △** ou **F7** pour [choisir un personnage 3D](GUIDE.md#personnages-3d) par joueur, puis sur **Start / Options** pour enregistrer. Le vestiaire propose 34 modèles et 22 autres en option avec **Wine Fox & Friends**. Les modèles 3D restent sur ce PC.
- [**PARAMÈTRES → Lancement et graphismes**](GUIDE.md#graphismes-communs-à-tous-les-modes) regroupe les textures, shaders et réglages de FPS. Choisis **Animations du joueur → Fluides** pour animer la marche et les coups de pioche sur les modèles compatibles.

Les mondes et les fichiers du jeu se trouvent dans `/userdata/saves/minecraft/`. Ouvre **AIDE** avec **F3** pour consulter le guide hors ligne.

[Commandes à la manette](GUIDE.md#commandes-à-la-manette) · [Comptes Microsoft](GUIDE.md#profil-local-ou-compte-microsoft) · [The Twilight Forest](GUIDE.md#the-twilight-forest) · [Crédits des modèles 3D](modeles-3d/ysm/CREDITS.md)
