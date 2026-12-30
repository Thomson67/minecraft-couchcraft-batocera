# Effets par place Couchcraft

Le lanceur transmet `COUCHCRAFT_BODY_MASK` pour la vue subjective et `COUCHCRAFT_LAYERS_MASK` pour le relief. Le premier chiffre correspond à J1 et le quatrième à J4. La valeur `1010` autorise J1 et J3. Une valeur absente ou mal formée laisse le mod concerné décider.

- [First-person Model 2.8.0](https://github.com/tr7zw/FirstPersonModel/tree/5b736bfa64463317f2ba70d8a2ff9bfb28f722e2) consulte `FirstPersonBase.isEnabled()` pour le corps et pour le rendu des objets tenus. Le complément filtre cette réponse selon le personnage de la caméra locale. Dans `FirstPersonModelCore.onTick()`, F6 conserve l’état global du mod. Une place exclue reste exclue après une bascule.
- [3D Skin Layers 1.12.0](https://github.com/tr7zw/3d-Skin-Layers/tree/29a554d6cfe88bfaf2c3afe00350363cd174d9c4) prépare le corps et les manches via la surcharge de `SkinUtil.setup3dLayers` qui reçoit l’avatar. Le filtre vérifie le monde client et retrouve la place de cet avatar par son UUID. Chaque caméra voit ainsi le même relief sur le joueur concerné. Les têtes sous forme de blocs et les joueurs distants gardent le comportement du mod.

Chaque cible est facultative. Ce complément n’a aucune dépendance à Better Player Model. Il ne modifie ni les skins ni les animations.

## Vérification

Depuis la racine du dépôt avec un JDK 21 ou plus récent, lancer `python3 -B bridge/effects/build.py` pour reconstruire le JAR puis `python3 -B bridge/effects/check.py` pour contrôler sa reproductibilité et simuler quatre vues avec des doubles Java. Le test inclut les choix mixtes et une session sans le mod de relief. Il ne remplace pas un lancement Fabric sur Batocera.

En jeu, choisir le corps pour J1 et le relief pour J2 seul. Regarder les pieds dans chaque vue, puis comparer les manches de J2 depuis les deux caméras. Essayer F6, un objet dans chaque main, un changement de perspective et le retour de J2 après déconnexion.
