# Couchcraft Motion

Avec **Animations du joueur → Fluides**, le lanceur ajoute ce complément uniquement aux sessions qui contiennent au moins un modèle 3D. Il requiert les versions du catalogue de Smooth Player Animations (SPA), Better Player Model (BPM), Couchcraft Animations et Couchcraft 3D. Les joueurs en PNG utilisent le rendu habituel de SPA. **Classiques** remet les animations BPM d’origine sans modifier le vestiaire.

## Fonctionnement

Quand BPM remplace le rendu de Minecraft, le rendu normal de SPA ne fournit plus la pose du joueur. Pour chaque représentation locale dans une vue, le complément appelle la décision et l’échantillonnage de SPA avec l’horloge du jeu. Il réutilise la même palette si un second rendu survient au même instant.

Le transfert se fait à la fin de `processAnimation`, avant la copie des matrices par BPM. Le complément calcule la flexion locale des bras et des jambes par rapport à leurs parents. Il conserve les pivots, la rotation de repos, les autres axes, les accessoires et le suivi de la tête du modèle. La flexion des genoux et des coudes exige des articulations par paires. Pour une jambe rigide, la direction est approximée à partir de la cuisse et du tibia. Les rotations sont restaurées dans `endRenderState`, que le corps en vue subjective soit activé ou non.

Le transfert est expérimental. Il exige une tête, deux bras et deux jambes aux noms standard, avec des épaules plus hautes que les hanches. Ce contrôle ne garantit pas que les axes d’un modèle personnalisé soient conventionnels. La marche ne remplace plus la rotation des bras qui tiennent un objet. Les attaques et le minage fonctionnent aussi à l’arrêt. Les aperçus, la miniature et les autres usages d’objets (arc, bouclier, nourriture) restent gérés par BPM.

## Frappe et minage

Le geste utilise la progression interpolée de chaque coup de Minecraft. La courbe de levée du bras est lue une seule fois dans le clip `interact` du mod SPA installé. Une courbe de secours est utilisée si cette ressource manque. Le bras actif dépend de la main dominante et de la main qui frappe.

- **Corps complet, y compris en vue subjective.** La passerelle corrige temporairement les rotations de l’épaule et du coude avant le calcul des points d’attache. La visée vers le bas réduit l’élévation du bras. Les modèles atypiques conservent leurs axes avec une flexion réduite. L’animation de frappe reste indépendante de la disponibilité de la marche.
- **Mains séparées.** Le moteur de BPM dessine ici un modèle différent. La passerelle ajuste uniquement la copie des transformations du bras concerné et laisse au jeu le placement de l’objet. Le tableau des pivots et le modèle d’origine restent intacts.

Pour diagnostiquer une frappe, chercher `[Couchcraft Motion]` dans le journal du jeu. Les messages `body swing SPA`, `body swing local` ou `separate hand swing` indiquent le chemin utilisé à la première frappe. Le choix du chemin dépend du réglage de la caméra et du rendu de l’objet. Les deux messages ne sont pas systématiquement attendus.

Voir le [bilan des essais sur les modèles du vestiaire](CONTROLES.md).

## Contrôles hors jeu

Reconstruction et contrôle local depuis la racine du dépôt avec un JDK 21. Après une modification de la passerelle, mettre à jour le SHA-256 de `couchcraft-motion.jar` dans `graphismes.MOTION_HASH`.

```sh
python3 -B bridge/motion/build.py
python3 -B bridge/motion/check.py
```

Le contrôle compare le JAR et son empreinte puis utilise des doubles pour simuler quatre joueurs dans quatre vues. Il provoque aussi une erreur de rotation pour contrôler le repli sur BPM. Le message de repli et le recours à la courbe locale sont attendus pendant cet essai sans SPA.

Pour vérifier les signatures des injections et les animations du mod, fournir un JDK 25 et les dépendances locales dans cet ordre.

```sh
python3 -B bridge/motion/check.py --api "$JDK25" "$BPM_JAR" "$SPA_JAR" "$JOML_JAR" "$GSON_JAR"
```

Le contrôle complémentaire échantillonne les clips de marche, course, recul et pas latéraux de SPA ainsi que le geste de frappe. Il utilise les squelettes et le calcul des matrices de SPA, avec des joueurs, une sélection de clip et des os BPM simulés. Il ne lance pas Minecraft. Les données de ces mods restent extérieures au JAR du complément.

## Sur Batocera

Choisir Silver Bell et une pioche, maintenir le bouton pour miner plusieurs blocs à l’arrêt, puis en marchant. Recommencer à la troisième personne avec F5 et depuis la vue de J2. Vérifier la visée vers le sol et le retour à la pose de repos.

Dans une même partie, faire marcher un personnage 3D pendant qu’un joueur en PNG court. Vérifier les coudes et les genoux dans les deux vues, puis changer de caméra avec F5. Essayer un saut et une attaque, laisser J2 quitter puis rejoindre la partie et comparer avec **Classiques** en gardant les mêmes tenues. Refaire le test avec quatre modèles 3D pour contrôler les performances sur la machine cible.
