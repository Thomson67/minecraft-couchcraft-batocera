# Couchcraft 3D

Le complément s’active uniquement si une place du vestiaire a un modèle. Il utilise les API de [Better Player Model Pure Java 1.1.6](https://github.com/Zhop0rez/BetterPlayerModel/tree/b68f6ba4691bdf7ee5f6fcad154f025163cb0b28), Fabric 26.3 et les classes de contexte communes à Couchcraft et Omega Iris.

## Vérification hors jeu

Depuis la racine du dépôt, avec un JDK 21 ou plus récent, lance les commandes suivantes.

```sh
python3 -B bridge/models/build.py
python3 -B bridge/models/check.py
python3 -B -m unittest discover -s tests
```

Le contrôle recompile le complément et compare les octets au JAR livré. En donnant en argument à `check.py` le chemin local du JAR Pure Java 1.1.6 pour 26.3, on vérifie aussi la compilation contre les classes BPM réelles. Après toute modification du JAR livré, mettre à jour son SHA-256 dans `modeles_3d.py`.

Les doubles Fabric et Couchcraft représentent quatre mondes clients, chacun avec quatre représentations des mêmes joueurs. Le contrôle fait varier l’ordre des vues, le nombre de participants, le départ et le retour d’un invité, le changement de session et le mélange de PNG et de modèles 3D. Ces vérifications couvrent les affectations et la conservation des états. Elles ne mesurent ni le rendu des shaders ni la fluidité en jeu.

## Fonctionnement

Les fichiers de modèle restent à côté des mods dans la session temporaire. Le complément appelle l’import local de BPM une fois par modèle demandé et par session de synchronisation. Il ne demande ni envoi ni changement de modèle au serveur.

Le lanceur transmet `COUCHCRAFT_MODEL_HUD=off` (par défaut) ou `on` aux sessions 3D. Dès que la configuration du mod est chargée, le complément règle une seule fois `DISABLE_PLAYER_RENDER` qui commande la miniature en haut à gauche. Sans instruction, BPM conserve son choix. Le menu du mod reste utilisable pendant la partie.

* Dans `PlayerCapability.get(Player)`, retrouver la place par l’UUID du joueur local puis isoler les animations par objet. Le cache d’origine, partagé par UUID, libérait la copie d’une autre vue en la remplaçant.
* Dans `AnimatableEntity.isDebugMode()`, garder les animations gérées tant que leur monde appartient à une vue active. Cette méthode décide notamment si le cache abandonne une autre vue.
* Si la place utilise un PNG ou si le modèle n’est pas encore chargé, conserver le rendu ordinaire. Les joueurs hors de Couchcraft restent gérés par BPM.

## Essai à quatre

Assigne quatre modèles différents, ouvre un monde puis fais rejoindre les invités un par un. Mets les quatre avatars dans le champ de vision, sans masque ni armure. Compare les déplacements dans chaque vue et refais le test après le retour de J2. Pour isoler les messages du complément dans le dernier journal de la partie, utilise le filtre suivant sur Batocera.

```sh
cd /userdata/system/minecraft-couchcraft
log=$(ls -t home/.clauncher/game.log profils/*/.clauncher/game.log 2>/dev/null | head -1)
grep -F '[Couchcraft 3D]' "$log" | tail -24
```

Le nombre `views` indique combien de représentations ont été associées en mémoire au moment du message. Il peut atteindre 16. Il ne prouve pas qu’elles sont toutes effectivement visibles.
