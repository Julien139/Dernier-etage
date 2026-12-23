# Dernier étage

Jeu de ferme, d'exploration et de survie en 3D, jouable dans le navigateur et installable sur téléphone. Univers, personnages et créatures originaux.

Odile, ascensoriste, est coincée au 412e étage : un vaste pays sauvage au-dessus des nuages. Il faut cultiver, explorer, descendre dans les autres étages pour sauver les voisins et découvrir de nouvelles plantes, repousser les Suies la nuit et réparer l'ascenseur.

- Tout le jeu est dans `index.html`. L'équilibrage (légumes, étapes, étages, métiers, ennemis) est au début du script, le relief et la végétation dans « le dernier étage », les missions dans « EXPÉDITIONS ».
- `sw.js` gère le mode hors ligne. Changer le numéro de `V` quand un autre fichier que `index.html` est modifié.
- `modeles.glb` contient tous les objets (plantes, bâtiments, créatures, voisins, végétation) dans un format compact lu par `GEO(nom)` ; `odile.glb` contient l'héroïne, son squelette et ses gestes. Les sources Blender (Python) sont dans `sources-3d/`.
- Three.js 0.147 et son GLTFLoader, et les polices Federo et Figtree sont inclus, avec leurs licences.

## Crédits des ressources 3D (toutes CC0)

- Végétation (arbres, sapins, herbes, fleurs, rochers) : Stylized Nature MegaKit, Quaternius.
- Anatomie de base des personnages : MakeHuman, retravaillée et habillée pour le jeu.
- Marche, course et quelques gestes : KayKit Adventurers, Kay Lousberg, adaptés au squelette d'Odile. Bêcher, frapper et arroser sont originaux.
- Tout le reste (plantes, créatures, bâtiments, objets) est modélisé pour le jeu.
