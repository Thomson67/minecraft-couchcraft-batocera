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

## Vue subjective par place

Le masque `COUCHCRAFT_BODY_MASK` décrit les places J1 à J4. Par exemple, `1010` autorise le corps pour J1 et J3. Le [filtre des effets](../effects/README.md) distingue les caméras pour First-person Model et les avatars pour 3D Skin Layers. Le modèle YSM possède déjà sa géométrie. Le relief de la couche externe du PNG reste disponible pour les places classiques.

La passerelle vérifie que l’état de rendu vient de la caméra de [First-person Model 2.8.0](https://github.com/tr7zw/FirstPersonModel/tree/5b736bfa64463317f2ba70d8a2ff9bfb28f722e2) et correspond à l’avatar local chargé dans cette vue. Les aperçus et la miniature sont exclus. Entre la fin du calcul de l’animation et la copie des matrices par BPM, elle masque temporairement le groupe de tête et, à la demande du mod, les bras déjà dessinés séparément. Elle évite aussi de soumettre deux fois les objets tenus. La fin de la soumission restaure les échelles animées, y compris si BPM interrompt le rendu. Le mod de vue subjective est facultatif.

Pour tester sur Batocera, attribue un modèle YSM à J1 et J3, un PNG avec une veste à J2 et J4. Active le corps pour J1 et J2 et le relief uniquement pour J2. Compare les manches depuis les quatre vues, équipe un objet dans chaque main et passe de la vue subjective à la troisième personne avec F5. Vérifie que le visage de J1 est visible depuis les autres vues, en troisième personne et dans la miniature. Teste aussi une déconnexion et le retour de J2. Les créations qui utilisent des groupes personnalisés en dehors de `AllHead`, `Head`, `LeftArm` ou `RightArm` peuvent laisser un accessoire devant la caméra.

## Animations du joueur

Avec **Classiques**, Better Player Model conserve les animations de chaque modèle YSM. Avec **Fluides**, le lanceur charge Smooth Player Animations (SPA) et son complément pour l’écran partagé, y compris dans une partie mêlant PNG et modèles 3D. Si au moins une place utilise un modèle 3D, il ajoute alors `couchcraft-motion.jar`. Cette passerelle expérimentale adapte la marche et la course aux bras et aux jambes des modèles compatibles.

Quand le joueur frappe avec un outil ou mine un bloc, la passerelle suit la progression de chaque coup dans Minecraft, à l’arrêt comme en marchant. Elle anime le bras qui tient l’outil. Si BPM dessine les mains séparément en vue subjective, elle adapte aussi le geste de la main active dans cette vue. Le résultat dépend du squelette du modèle. Les modèles incompatibles et les autres actions spéciales, comme manger, boire et tirer à l’arc, conservent leurs animations d’origine.

Dans la partie à quatre décrite ci-dessus, fais marcher J1 pendant que J2 court. Puis fais miner J1 à la pioche, d’abord sur place, puis en marchant, pendant que J2 reste immobile. Vérifie les coups successifs en vue extérieure et en vue subjective, ainsi que l’absence de mouvement parasite chez J2. Inverse les rôles puis recommence avec J3 et J4. Compare les actions spéciales avec **Classiques** en gardant les mêmes tenues.
