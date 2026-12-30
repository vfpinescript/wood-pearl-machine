# Wood Pearl : note de reprise

Ce fichier résume le travail fait dans une session cloud, pour continuer sur un ordinateur.
Lire aussi `README.md` (installation, hypothèses, limites) et `calculs.md`. Répondre à l'utilisateur en français.

## Projet
Modèle 3D paramétrique d'une ligne de litière pour chat en billes de farine de bois. Projet Wood Pearl, client Delhez Bois.
Étude de concept, non certifiée. But : présenter la ligne à un fabricant de machines ou à une banque.
Contraintes : logiciels gratuits, Mac (Apple Silicon possible), pas de Windows. L'utilisateur consulte souvent le visualiseur sur téléphone.

## Décisions de l'utilisateur
- 5 t/h nominal, 6 t/h mécanique. Presses à rouleaux (variante a) par défaut ; extrusion (variante b) et granulation avec sphéronisation (variante c) en option, signalées comme limitées.
- Hall de 40 × 20 × 8 m, deux rangées, tout paramétrique. Silos et filtre à l'extérieur, évents vers une zone interdite.
- Stockage amont de 24 h, avec une option de liaison directe à la ligne de pellets.
- Cogénération : 1,2 MW et 90 °C par défaut. L'utilisateur doit donner les vrais chiffres.
- Boîte de 400 × 200 × 131 mm (5 kg), 3 boîtes par colis de 600 × 400 × 131 mm, 52 colis par palette Europe, 780 kg.
- Cadences à garantir : doseuse à 25 boîtes/min (2 têtes ou 2 machines), regroupeuse et palettiseur à 480 colis/h (9,2 palettes/h), tamis à 8 t/h, sécheur de 45 m².
- Mélangeur, refroidisseur, enrobeuse et doseurs à 7 t/h. Cinq broyeurs, dont un de secours.
- Emplacement réservé, sans machine : 3e presse.
- Allées d'au moins 1 m, vérifiées par les tests.
- Style « bureau d'études » : gris industriels, acier galvanisé, bleu acier en seul accent, jaune réservé à la sécurité. Pas de couleurs vives, ni de pastilles, ni d'emoji. Couleurs par étape en option seulement.
- Parcours de la matière en tirets bleus, de l'arrivée de la farine au camion, visible par défaut.

## Travail fait
- V1 : ligne complète, exports, visualiseur, bilans, tests.
- V2 : nouveau rendu, plan coté, nomenclature numérotée, magasin de boîtes à plat et formeuse, big bags de guar et de zéolite, détection d'étincelles, laboratoire.
- V3 : cadences d'emballage, boîte de 131 mm, sécheur, tamis, emplacements réservés, tableau « Ce qui limite la ligne » dans `calculs.md` (`bilan.limites`).
- V4 : auxiliaires à 7 t/h, 5e broyeur, variante c (`machines/m04c_granulation.py`), `SOMMAIRE.md` et `fiche_achat.md`.
- Ensuite : parcours de la matière (`Ligne.parcours` dans `assembly.py`, fonction `parcours` dans `viewer/gabarit.html`).

## Où modifier
- Réglages : `config.yaml`. Implantation et flux : `assembly.py`. Machines : `machines/`. Couleurs et matériaux : `common/forme.py`.
- Visualiseur : modifier `viewer/gabarit.html`, jamais `viewer/index.html`, qui est généré.
- Après chaque modification : `python build.py` (`--rapide` sans les STEP), puis `pytest tests` (55 tests).
- Contrôler le rendu par des captures, sur grand écran et sur téléphone.

## Dépôt GitHub
- https://github.com/vfpinescript/wood-pearl-machine, branche `main`.
- `exports/step/ligne_complete.step` dépasse la limite de 100 Mo de GitHub : il est ignoré par git et remplacé par `ligne_complete.step.zip`. Refaire ce zip après `python build.py`.

## Visualiseur en ligne
Artefact privé de l'utilisateur : https://claude.ai/artifact/NqvtvHPsrvN7j8KZyVkBHY
Le mettre à jour avec `viewer/index.html`, sans en créer un nouveau.

## Points ouverts
1. Rien n'a été testé sur Mac : commencer par `bash verif_mac.sh`.
2. Boîte sans marge : 5,0 kg tout juste avec un carton de 1,5 mm. Avec 3 mm, il faut environ 137 mm de haut.
3. Variante a limitée à 6,9 t/h par la puissance des presses, non prouvé.
4. Tenue des billes sans liant à 18-20 % d'humidité : essai nécessaire chez un fabricant.
5. Variante b limitée à 2,1 t/h (sécheur), variante c à 4,1 t/h (farine trop humide pour granuler). Sécher la farine avant permettrait environ 7 t/h, mais les granulés durs s'arrondissent mal.
6. Étincelles à l'entrée du filtre : 6,4 m disponibles pour 6,0 m nécessaires, avec une réaction supposée de 0,3 s.
7. Prix (2,0 à 4,9 M€ de machines), masses et puissances (937 kW installés) : ordres de grandeur, sans devis.
8. Panneaux Ex et boîtiers d'arrêt d'urgence neutres dans la maquette ; jaunes sur site.
