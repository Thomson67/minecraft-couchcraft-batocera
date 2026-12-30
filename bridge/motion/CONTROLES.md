# Coups d’outil et minage — contrôle du vestiaire

Essais hors jeu de Couchcraft Motion 1.1.0 pour Minecraft 26.3 avec Better Player Model 1.1.6 et Smooth Player Animations 2.1.0. Les essais du 30 décembre 2026 portaient sur 58 modèles, hors imports personnels. Ce bilan reprend uniquement les résultats des 56 personnages encore proposés dans le vestiaire.

| Collection | Personnages | Séquences sur le corps | Séquences sur les mains séparées |
| --- | ---: | ---: | ---: |
| Créations du lanceur | 4 | 192 | 64 |
| Wine Fox & Friends | 22 | 1 056 | 352 |
| Sélection YSM, dont Silver Bell | 30 | 1 440 | 480 |
| **Total validé** | **56** | **2 688** | **896** |

## Ce qui a été vérifié

Les essais utilisent la géométrie des modèles du vestiaire, le lecteur de BPM pour les fichiers YSM, les calculs de matrices de BPM et la courbe `interact` de SPA. Les actions du joueur, les poses de départ et les appels de rendu ont été simulés. Les accesseurs de Fabric ont été vérifiés par leurs signatures. Ces contrôles ne démarrent pas le jeu.

- **Corps entier.** Pour chaque personnage, 48 séquences combinent trois angles de visée (−45°, 0° et +70°), deux poses de départ, deux mains dominantes, deux mains actives et deux coups successifs. Le contrôle compare le déplacement du point d’attache de l’objet à la transformation de la main. Il vérifie que l’autre bras reste intact et que les rotations originales sont rétablies après chaque pose.
- **Mains séparées.** Pour chaque personnage, 16 séquences vérifient les deux côtés, les deux mains dominantes, deux poses de départ et deux coups. Le contrôle vérifie que la géométrie du bras actif bouge dans la copie destinée au rendu sans altérer la copie opposée ou le modèle source. Dans ce chemin, Minecraft gère le dessin de l’objet indépendamment.
- **Silver Bell.** Le corps a des repères de main distincts de ceux du modèle des bras. Les 48 séquences du corps et les 16 séquences des bras passent. Le test de minage continu vérifie que le geste recommence quand la progression de frappe revient à zéro, même si le bouton reste enfoncé.

## Limites par modèle

- **Bloc animé et Pigeon fou** utilisent une frappe de faible amplitude sur le corps. Leurs mouvements de déplacement restent natifs.
- **Skull Hoodie Girl, Kung-fu et Survivante** n’ont pas d’articulation de coude distincte dans le modèle des mains séparées. Le mouvement passe par l’épaule.
- **Reme, Kung-fu et Survivante** n’ont pas les deux repères standards de main sur le modèle séparé. **Grande Wine Fox** n’a pas le repère droit. Les bras ont été contrôlés par leur géométrie. Ces absences ne concernent pas les points d’attache du corps entier.

La prise en main visuelle, le cadrage avec les shaders, les transitions entre gestes et la fluidité en écran partagé restent à valider sur Batocera. Les séquences ci-dessus vérifient le mouvement et les restaurations, sans mesurer la qualité de l’image.
