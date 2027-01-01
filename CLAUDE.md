# Wood Pearl : note de reprise

Ce fichier résume le travail fait dans une session cloud, pour continuer sur un ordinateur.
Lire aussi `README.md` (installation, hypothèses, limites) et `calculs.md`. Répondre à l'utilisateur en français.

## Projet
Modèle 3D paramétrique d'une ligne de litière pour chat en billes de farine de bois. Projet Wood Pearl, client Delhez Bois.
Étude de concept, non certifiée. But : présenter la ligne à un fabricant de machines ou à une banque.
Contraintes : logiciels gratuits, Mac (Apple Silicon possible), pas de Windows. L'utilisateur consulte souvent le visualiseur sur téléphone.

## Décisions de l'utilisateur
- Granulation par croissance : 3 assiettes de 4,5 m, crible, recyclage, sécheur à bande. 5 t/h nominal, 7 t/h au minimum pour chaque machine.
- Presses à rouleaux gardées « à l'essai » (variante `p`), masquées par défaut. Extrusion et granulation à filière supprimées ; elles restent dans l'historique git.
- **`essai.yaml` est le seul fichier à modifier après les essais.** Tout doit être recalculé à partir de lui, y compris `recette.md`, `bilan_ligne.md`, `parametres_machines.yaml`, `plan_essais.md` et `fiche_essais.csv`.
- Recette (janvier 2027) : amidon 2 %, guar 4 % et zéolite 3 % en enrobage à sec. Ni parfum, ni promesse biocide. Replis : 2,5 % et 6 % de guar. Billes de 7 à 8 mm, comparées à 3 à 5 mm pendant les essais.
- Chaque chiffre des documents est marqué source, calculé ou hypothèse. Dire quand seul un résumé a été lu.
- Vente au volume : boîte de 10 L (392 × 196 × 137 mm depuis la V7, 400 × 200 × 131 avant) ; la masse est un résultat (volume × densité).
- Billes mouillées à 40 % par défaut pour dimensionner la maquette ; cas de 40 à 60 % comparés, 55 % probable.
- Cogénération d'abord, chaudière biomasse ensuite. Réserve en pointillés pour 6 MW. Récupération de chaleur sous 1 kWh par kg d'eau.
- Hall de 56 × 24 × 10 m, chaufferie dehors. Silos et filtre à l'extérieur, évents vers une zone interdite.
- Stockage amont de 24 h, avec une option de liaison directe à la ligne de pellets.
- Cogénération : 1,2 MW et 90 °C par défaut. L'utilisateur doit donner les vrais chiffres.
- Deux lignes de conditionnement : doseuses à 25 boîtes/min, palettiseurs à 480 colis/h. Au moins 20 % de marge.
- V7, demandé par l'utilisateur : 2 EcoPulser Twin (Pallmann / Siempelkamp) à la place des broyeurs ; refroidisseur devenu échangeur à plaques, son eau chaude sert au séchage ; trois boîtes emboîtées dans une caisse ; aucun chariot élévateur, stockage final des palettes entièrement automatique.
- Allées d'au moins 1 m, vérifiées par les tests.
- Style « bureau d'études » : gris industriels, acier galvanisé, bleu acier en seul accent, jaune réservé à la sécurité. Pas de couleurs vives, ni de pastilles, ni d'emoji. Couleurs par étape en option seulement.
- Parcours de la matière en tirets bleus, de l'arrivée de la farine au camion, visible par défaut.

## Travail fait
- V1 : ligne complète, exports, visualiseur, bilans, tests.
- V2 : nouveau rendu, plan coté, nomenclature numérotée, magasin de boîtes à plat et formeuse, big bags de guar et de zéolite, détection d'étincelles, laboratoire.
- V3 : cadences d'emballage, boîte de 131 mm, sécheur, tamis, emplacements réservés, tableau « Ce qui limite la ligne » dans `calculs.md` (`bilan.limites`).
- V4 : auxiliaires à 7 t/h, 5e broyeur, variante c (supprimée en V5), `SOMMAIRE.md` et `fiche_achat.md`.
- V5 : assiettes granulatrices, chaufferie et récupération de chaleur, vente au volume, modèle détaillé, vues en coupe, animations, mode « Suivre la farine ».
- V6 : environ 73 000 pièces (visserie, câbles, tôlerie, charpente, sécurité, atelier), matières et reflets calculés, vue éclatée, nom des pièces, images Blender (`rendus/`), vérifications d'ingénierie (`common/verif.py`). Corrigé grâce à elles : gaines du sécheur, élévateurs, vitesse des broyeurs, trémies trop plates, allée de gerbage.
- V7 : EcoPulser (`m02`), échangeur à plaques (`m06`, boucle d'eau dans `m05c`), encaisseuse (`m10`), stockage automatique et chargement du camion (`m16_stockage_auto.py`, animation `robot` dans le visualiseur, données `Ligne.auto`). La caisse garde 600 × 400 mm hors tout pour la palette Europe : c'est la boîte qui a rétréci.
- V8 : recette, bilan étape par étape, fiches de réglage et plan d'essais, générés par `common/recette.py`, `bilan_ligne.py`, `reglages.py` et `essais.py`. Réglages affichés dans le visualiseur. `essai.yaml` réécrit en 7 parties ; `common/config.py` recopie ses valeurs dans la configuration (`RENVOIS`).
- Ensuite : parcours de la matière (`Ligne.parcours` dans `assembly.py`, fonction `parcours` dans `viewer/gabarit.html`).

## Où modifier
- Réglages : `essai.yaml` et `config.yaml`. Bilans : `common/bilan.py`. Visite guidée : `common/suivi.py` (temps, états, caméra) et `Ligne.troncons` (trajets). Implantation et flux : `assembly.py`. Machines : `machines/`. Couleurs et matériaux : `common/forme.py`.
- Dans `Machine` : `with m.enveloppe()` pour ce qui devient transparent en coupe, `with m.mobile(...)` pour ce qui bouge, `m.effet(...)` pour la matière dessinée par le visualiseur, `m.capteur`, `m.trappe`, `m.reducteur`… pour les détails.
- Détails : `with m.menu()` pour le petit matériel (absent des STEP, STL et contrôles d'allée), `with m.sur("murar")` pour ce qui est fixé à une paroi, `m.vis_hexa`, `m.rang_vis`, `m.panneautage`, `m.collerette`, `m.platine`, `m.gousset`, `m.flexible`, `m.ventilateur`.
- Formes : boîtes, cylindres, barres et coudes sont transmis comme des formules (`Piece.prim`) et redessinés dans `viewer/gabarit.html` (`decoder`). Garder les deux côtés identiques. La forme CAO n'est calculée qu'à la demande.
- Vérifications : `common/verif.py`. Si une échoue, changer la machine, jamais la limite.
- Visualiseur : modifier `viewer/gabarit.html`, jamais `viewer/index.html`, qui est généré.
- Après chaque modification : `python build.py` (`--rapide` sans les STEP), puis `pytest tests` (77 tests).
- Contrôler le rendu par des captures, sur grand écran et sur téléphone.

## Dépôt GitHub
- https://github.com/vfpinescript/wood-pearl-machine, branche `main`.
- `exports/step/ligne_complete.step` dépasse la limite de 100 Mo de GitHub : il est ignoré par git et remplacé par `ligne_complete.step.zip`. Refaire ce zip après `python build.py`.

## Visualiseur en ligne
Artefact de l'utilisateur (partagé publiquement depuis décembre 2026) : https://claude.ai/artifact/NqvtvHPsrvN7j8KZyVkBHY
Le mettre à jour avec `viewer/index.html`, sans en créer un nouveau.

## Points ouverts
1. Essai sur assiette avec la vraie farine : humidité, densité, solidité, classement. Rien ne doit être acheté avant.
2. Rien n'a été testé sur Mac : commencer par `bash verif_mac.sh`, puis vérifier la fluidité du visualiseur.
3. Chiffres réels de la cogénération.
4. **Sécheur sans doute trop petit** : 7,1 t/h à 40 % d'humidité, mais 3,7 t/h à 55 %. Ne pas agrandir la maquette avant l'essai ou l'accord de l'utilisateur. Sans chaudière : 2,6 t/h.
5. Encrassement de l'échangeur, permis et émissions de la chaudière.
6. Étude ATEX à refaire pour une poussière de 150 µm.
7. Prix, masses et puissances : ordres de grandeur, sans devis.
8. **EcoPulser : finesse de 150 µm non garantie** (débit total sur bois sec, partie fine à tamiser selon la fiche 2025). Essai obligatoire. À 60 kWh/t, la ligne tomberait à 2,8 t/h.
9. Caisses à plat : environ 29 palettes par jour, réserve non dessinée. Fournitures encore au transpalette.
10. Transformateur de 1 600 kVA à prévoir ; équipements du bâtiment dessinés mais non chiffrés.
11. Panneaux Ex et boîtiers d'arrêt d'urgence neutres dans la maquette ; jaunes sur site.
