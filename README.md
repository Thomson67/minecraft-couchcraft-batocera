# Minecraft Couchcraft pour Batocera

Port autonome pour Batocera **x86-64**, avec Minecraft Java, Fabric et Couchcraft. Le lanceur CLauncher prépare un profil avec un pseudo local. Couchcraft permet de jouer à la manette et en écran partagé dans la même fenêtre. La [release v0.2.0](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/tag/v0.2.0) utilise Minecraft Java 26.3 et Java 25.

## Catalogue sur la branche test/catalogue

Cette branche ajoute un menu en français **avant CLauncher** dans **Ports → Minecraft**. Le profil classique reste sélectionné par défaut. Les autres profils ont leurs propres mondes et configurations. Ils utilisent Minecraft Java **26.3**, Fabric Loader **0.19.5 ou supérieur**, Couchcraft **0.2.x** et Temurin **25**. Le port reste indépendant de PartyDeck.

### Installer la branche

Ferme le jeu et CLauncher. Dans le terminal SSH de Batocera x86-64, lance la commande suivante.

```sh
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/test/catalogue/install-catalogue.sh | bash
```

Le script réutilise le port v0.2.0 ou l’installe s’il est absent. Une autre version du script de base ou une entrée Ports personnalisée reste intacte. Sur une première installation, actualise la liste des jeux dans EmulationStation.

1. Ouvre **Ports → Minecraft**. Choisis **Anaglyph** pour une première partie à deux.
2. Appuie sur **A / croix** pour installer. Lorsque la fiche indique **Installé**, valide à nouveau pour ouvrir CLauncher.
3. Garde **26.3** et **Fabric** dans CLauncher. Utilise **Start** pour lancer le jeu. Tu peux décocher *Performance Mods* pour éviter des téléchargements inutiles.
4. Dans **Solo**, ouvre le monde installé ou crée un monde de survie pour les profils sans carte. Dans le monde, J2 appuie sur **Start** et choisit son profil.
5. Pour changer de contenu, ferme le jeu et CLauncher avec **Hotkey + Start**, puis rouvre Minecraft dans Ports.

| Dans le catalogue | Manette Xbox / PlayStation | Clavier |
| --- | --- | --- |
| Sélectionner une fiche | Haut ou bas | ↑ ou ↓ |
| Ouvrir le guide sur la fiche sélectionnée | Gauche | ← ou F3 |
| Faire défiler le descriptif | Droite | → ou Page suivante |
| Changer de rubrique dans le guide | Haut ou bas | ↑ ou ↓ |
| Lire la suite ou remonter dans le guide | Droite ou gauche | → ou ← |
| Installer, jouer ou confirmer | A / croix | Entrée |
| Jouer si le profil est prêt | Start / Options | Entrée |
| Activer ou retirer les skins locaux | LB / L1 | F1 |
| Activer ou retirer Faithful 32x | RB / R1 | F2 |
| Vérifier et mettre à jour le profil | X / carré | F5 |
| Retirer les extensions du profil | Y / triangle | Suppr |
| Annuler ou quitter | B / rond | Échap |

Le menu accepte aussi la souris. Si GTK 3 est indisponible, le démarrage classique prend le relais. Les profils ne se cumulent pas. Les options d’apparence sont proposées individuellement après installation. Faithful reste désactivé sur les profils qui imposent leurs propres textures.

### Guide intégré

Sélectionne **Minecraft classique** puis appuie sur **Gauche** ou **F3**, ou clique sur **Guide**. La première rubrique explique comment installer Minecraft depuis CLauncher et entrer dans son premier monde. Les suivantes couvrent les commandes, l’écran partagé, le LAN, les fichiers, les mises à jour et le dépannage. La rubrique **Installer le port** contient la commande SSH pour une autre machine.

Sur une autre fiche, le guide s’ouvre directement sur le contenu choisi. Tu peux consulter les conditions d’installation, les dépendances, les premiers objectifs et les limites de chaque profil, même avant le téléchargement. Les fiches indisponibles expliquent le motif du blocage. **B / rond** ou **Échap** revient à la sélection. La consultation fonctionne hors ligne.

### Contenus à la demande

| Profil | Point de départ |
| --- | --- |
| [Anaglyph](https://github.com/Ctarron/Anaglyph/releases/tag/v1.1.4) | Carte pour deux, 30 à 45 min d’énigmes. Le pack de ressources utile en LAN est inclus. |
| [The Last Adventure](https://github.com/jannispkz/mc-the-last-adventure) | Dans le village, traversez les six portes, puis sonnez la cloche. |
| Le phare de Brume | Six objectifs en français pour rallumer un phare après la tempête. Fabrique un établi pour commencer. |
| La fête du moulin | Six objectifs en français, des premières graines au gâteau du village. |
| [BlazeandCave’s Advancements](https://modrinth.com/datapack/blazeandcaves-advancements-pack) | Plus de 1 000 objectifs. Le numéro 1.21.1 du pack de Cavinator1 correspond ici à Minecraft 26.3. |
| [Advancement Recipes](https://modrinth.com/datapack/advancement-recipes) | Débloque les recettes en terminant des quêtes. |
| [Dungeons and Taverns](https://modrinth.com/datapack/dungeons-and-taverns) | Explore des donjons et cherche des trésors. |
| [Qraftyfied](https://modrinth.com/datapack/qraftyfied) | Découvre des structures inédites. |
| [Terralith](https://modrinth.com/mod/terralith) | Pars explorer les biomes avec Lithostitched. |
| [BetterNether](https://modrinth.com/mod/betternether) | Franchis le portail du Nether. WunderLib, WorldWeaver et BCLib sont installés avec le profil. |
| [Farmer’s Delight Refabricated](https://modrinth.com/mod/farmers-delight-refabricated) | Cultive et cuisine à plusieurs. |
| [Skins locaux](https://modrinth.com/mod/customskinloader) | Deux skins et prise en charge des PNG par pseudo. |
| [Faithful 32x](https://modrinth.com/resourcepack/faithful-32x) | Textures plus détaillées en survie. |
| [Super Mario Mash-up 1.7](https://modrinth.com/resourcepack/super-mario-mash-up/version/1.7) | Visuels du portage Java. Crée un monde pour découvrir les textures. Carte et skins Mario exclus. |
| [Tales of Silta 2.2](https://modrinth.com/datapack/tales-of-silta/version/ToS-2.2-for26.3) | Sorts et combats de boss en survie. Le lanceur installe Fabric API, le datapack et les visuels requis. |

Les deux petites histoires ajoutent des objectifs au monde généré. La progression et les récompenses sont individuelles. Suis le chat et le menu **Progrès**. Si un objet est déjà en ta possession, dépose-le dans un coffre et reprends-le. Fabric API charge les données dans les profils concernés dès la création du monde.

Le mode skins lit `/userdata/saves/minecraft/skins/<pseudo>.png`. Utilise un fichier de skin 64 × 64 et le nom du profil Minecraft, par exemple `Player2.png`. Au lancement, les exemplaires de [l’armure d’Alexander Tkachev](https://github.com/sasha-tkachev/minecraft-skins) (MIT) et de [Corbin, ingénieur](https://github.com/MelanieMeier/minecraft-wardrobe) (CC0) complètent les fichiers absents pour l’hôte et le premier invité connu. Les licences sont copiées à côté. Après un changement de pseudo ou la création d’un nouvel invité, adapte le nom du PNG. Chaque PC utilise ses propres fichiers.

### Fichiers des auteurs

**Mario et Silta** s’installent avec A depuis les versions publiées par les auteurs sur Modrinth. Le lanceur demande uniquement les portions des packs contenant les visuels, sans les pistes musicales. Il vérifie la réponse partielle du serveur, la version, les empreintes des portions et le ZIP préparé sur Batocera. Si le serveur refuse une lecture partielle, l’installation s’arrête. Réessaie plus tard ou utilise ton ZIP original.

**[BetterEnd 26.303.0](https://modrinth.com/mod/betterend/version/bJL5FcNQ)** utilise un JAR qui inclut des musiques. Les [conditions de Team BetterX](https://github.com/quiqueck/BetterEnd/blob/release/26.3/LICENSE.ASSETS) prévoient de conserver ses ressources dans le JAR officiel intact. Son téléchargement reste manuel.

1. Sur la fiche BetterEnd, choisis **A · Attendre le fichier**. Tu peux annuler avec **B** ou **Échap**.
2. Copie le JAR indiqué ci-dessous dans `/userdata/saves/minecraft/catalogue/imports/`, accessible par le partage **saves → minecraft → catalogue → imports**. Garde le fichier intact. Le catalogue peut également réutiliser un exemplaire déjà présent dans le dossier `mods/` du profil classique.
3. Le lanceur vérifie la taille et le SHA-512, puis installe le profil avec Fabric API, WunderLib, WorldWeaver et BCLib. Si le JAR est déjà présent à l’ouverture du menu, appuie simplement sur **Installer**.

| Profil | Original dans `catalogue/imports/` | Utilisation |
| --- | --- | --- |
| BetterEnd | `better-end-26.303.0-fabric.jar` | Requis. Un exemplaire renommé en .jar est aussi reconnu. |
| Super Mario Mash-up | `Super Mario Mash-Up.zip` | Facultatif. Le ZIP complet prend la place du pack visuel. |
| Tales of Silta | `resourcepack_tales_of_silta_26.3.zip` | Facultatif. Le datapack reste automatique. |

Si tu disposes d’un des ZIP complets, garde le nom indiqué et dépose-le avant l’installation ou la mise à jour avec **X / F5**. Les originaux déjà installés restent utilisables. Les fichiers d’une autre version ou modifiés sont refusés.

Le pack Mario seul ne requiert pas Legacy4J. [Deluxe 26.3 bêta 2](https://modrinth.com/modpack/super-mario-mash-up-pack-deluxe/version/26.3-beta2) embarque Sodium, Iris et Controlify. Couchcraft déclare Sodium et Iris incompatibles. [Legacy Worlds](https://modrinth.com/resourcepack/legacy-worlds) et [la carte séparée](https://www.curseforge.com/minecraft/worlds/super-mario-mash-up-world) ne déclarent pas de version 26.3. Ces fiches restent indisponibles, comme Creative Co-Operation, Dungeons & Crafting, Cobblemon et The Aether. Le port ne rétrograde aucun monde.

### Données, mises à jour et LAN

- Chaque profil utilise `/userdata/saves/minecraft/catalogue/profils/<id>/`. Les mondes sont dans `saves/`, les paramètres dans `config/` et le journal dans `logs/latest.log`. Les profils invités du jeu classique sont copiés à la première préparation. Les modifications ultérieures sont indépendantes.
- Les cartes existantes ne sont jamais réécrites lors d’une mise à jour ou d’une réinstallation. Une mise à jour sauvegarde les mondes, les paramètres et le manifeste dans `catalogue/sauvegardes/`. Prévois l’espace nécessaire. Le retrait des extensions laisse les mondes et réglages en place.
- Les fichiers téléchargés proviennent des projets d’origine. Les versions, les licences déclarées et les empreintes sont dans [catalogue.lock.json](catalogue.lock.json). Les ZIP de données sont adaptés localement en modules de ressources. Les JAR et les cartes des auteurs ne sont pas redistribués dans ce dépôt.
- Relance la commande de cette branche pour recevoir une nouvelle sélection. Utilise ensuite **X / F5** pour appliquer la version proposée ou réparer un profil. Le catalogue ne choisit pas automatiquement le dernier mod paru.
- Les paramètres JVM des profils isolent les JAR de `.session/mods` des optimisations de CLauncher. Les dossiers `.session`, `.actif` et leurs cibles sont gérés par le port. Garde tes ajouts personnels dans le profil classique.
- Pour jouer en LAN, sélectionne la même aventure et les mêmes versions sur les deux machines. Le profil reprend le choix d’ouverture LAN du jeu classique. Les invités en split rejoignent le monde de l’hôte local. Les clients distants rejoignent par **Multijoueur**. Aucune copie des mondes ou synchronisation réseau des mods n’est lancée.

### Retour au lancement habituel

Ferme Minecraft et CLauncher puis utilise cette commande. Elle rétablit l’entrée classique en conservant les profils.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py retirer
```

Pour consulter la liste ou installer un profil par SSH, utilise le même programme avec `lister` ou `ajouter anaglyph`. Pour ouvrir un profil directement depuis SSH, utilise `jouer anaglyph` ou `jouer classic`.

### Vérifications

La commande `python3 -m unittest discover -s tests -v` couvre le menu, le guide, les événements de la manette, l’installation, les dépendances, les empreintes, les imports et le retour arrière, sans réseau. La préparation des 15 profils automatiques et la résolution des manifestes Fabric ne valident pas le rendu, les mixins ou les manettes physiques. Sur Batocera, vérifie d’abord Anaglyph à deux, la reprise après fermeture, puis le retour aux mondes classiques. Pour le LAN, teste ensuite la jonction d’un second PC avec le même profil.

---

## Installation ou mise à jour de la version stable

Ferme Minecraft et CLauncher si une session est ouverte. Depuis une connexion SSH à Batocera, exécute cette commande.

```sh
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

La commande installe la [dernière release stable](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest). Une connexion Internet est nécessaire pour l’installation et le premier lancement.

1. Actualise les listes dans EmulationStation, puis ouvre **Ports → Minecraft**.
2. Dans CLauncher, appuie sur **Start / Options** ou clique sur **Play**. CLauncher télécharge Minecraft et Fabric au premier lancement.
3. Minecraft démarre en plein écran après l’installation. Garde le profil Fabric configuré pour Couchcraft.

Pour une installation depuis le partage Batocera, télécharge `install-minecraft-couchcraft.py` depuis la page de la release, copie-le dans `/userdata` et lance `python3 /userdata/install-minecraft-couchcraft.py` en SSH.

La mise à jour reprend les mondes, les contenus et les réglages existants. Elle remplace l’ancienne entrée **Minecraft 26.3 (Couchcraft)** créée par le port et reprend ses métadonnées et visuels EmulationStation.

## Commandes à la manette

| Action | Commande |
| --- | --- |
| Déplacer le pointeur dans CLauncher | Stick gauche ou croix directionnelle |
| Déplacer le pointeur dans les menus Minecraft | Stick gauche |
| Cliquer | **A** sur Xbox ou **✕** sur PlayStation |
| Lancer **Play** depuis CLauncher | **Start / Options** |
| Ouvrir ou fermer le clavier virtuel | **Hotkey + Select** ou **Hotkey + R1** si Hotkey et Select sont associés au même bouton |
| Revenir à EmulationStation | **Hotkey + Start / Options** ferme Minecraft et CLauncher |

Pour utiliser le clavier virtuel, sélectionne d’abord le champ de texte avec J1. Déplace-toi avec la croix ou le stick gauche, valide avec **A / ✕**, ferme avec **B / ○**. Couchcraft affiche son propre clavier pour les profils invités.

## Écran partagé et LAN

- **Sur la même machine**. Avec J1, crée ou ouvre un monde en **Solo**. Une fois dans le monde, appuie sur **Start / Options** sur la manette de J2 et sélectionne son profil. Si tu dois attribuer une manette libre à J1, appuie sur **View / Create** sur cette manette.
- **Depuis une autre machine**. Les mondes solo s’ouvrent automatiquement au LAN. Rejoins le monde dans **Multijoueur** sur une machine du même réseau avec une version Minecraft compatible. Si le monde ne s’affiche pas dans la liste, utilise **Connexion directe** avec l’adresse IP de l’hôte et le port indiqué dans le chat.
- **Désactiver l’ouverture automatique au LAN**. Ferme Minecraft et ajoute le suffixe `.disabled` à `couchcraft-lan-auto-1.0.0-mc26.3.jar` dans `/userdata/saves/minecraft/mods`. Retire le suffixe pour le réactiver.

## Mondes, mods et packs

Les données du jeu sont dans **`/userdata/saves/minecraft`**. Tu peux y accéder depuis le partage **saves → minecraft** et y ajouter tes contenus quand Minecraft est fermé.

| Chemin relatif | Contenu |
| --- | --- |
| `saves/` | Mondes Minecraft |
| `saves/<monde>/datapacks/` | Datapacks d’un monde |
| `mods/` | Mods compatibles avec Fabric et la version de Minecraft installée |
| `resourcepacks/` | Packs de ressources à activer dans le jeu |
| `config/` | Réglages des mods |
| `screenshots/` | Captures d’écran |

Le lanceur et Java sont installés dans `/userdata/system/minecraft-couchcraft`. Le port utilise son propre dossier et son propre Java.

## Mises à jour et dépannage

Le port vérifie au lancement, au maximum une fois par jour, les correctifs compatibles de **Couchcraft 0.2.x** et de **Temurin 25**. La version de Minecraft et celle de CLauncher sont fixées par la release. Pour installer une nouvelle release du port, relance la commande SSH ci-dessus.

Pour vérifier l’installation ou déclencher manuellement la recherche de correctifs, utilise les commandes suivantes, avec Minecraft et CLauncher fermés.

```sh
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py verifier
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py mettre-a-jour
```

| Journal | Emplacement |
| --- | --- |
| Minecraft | `/userdata/saves/minecraft/logs/latest.log` |
| CLauncher | `/userdata/system/minecraft-couchcraft/home/.clauncher/logs/` |
| Manette dans CLauncher | `/userdata/system/minecraft-couchcraft/manette-clauncher.log` |
| Clavier virtuel | `/userdata/system/minecraft-couchcraft/clavier-virtuel.log` |

Le port désactive Sodium et Iris pour la session Couchcraft. Si les raccourcis manette ne répondent pas, vérifie l’affectation de **Hotkey**, **Start** et **Select** ou **R1** dans EmulationStation.

## Projets utilisés

- [CLauncher](https://github.com/chepupel123/CLauncher)
- [Couchcraft](https://github.com/zortos293/Couchcraft)
- [Fabric](https://fabricmc.net/)
- [Eclipse Temurin](https://adoptium.net/)
