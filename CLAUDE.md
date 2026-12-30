# Wood Pearl : note de reprise

Ce fichier résume le travail fait dans une session cloud, pour continuer sur un ordinateur.
Lire aussi `README.md` (installation, hypothèses, limites) et `calculs.md`. Répondre à l'utilisateur en français.

## Projet
Modèle 3D paramétrique d'une ligne de litière pour chat en billes de farine de bois. Projet Wood Pearl, client Delhez Bois.
Étude de concept, non certifiée. But : présenter la ligne à un fabricant de machines ou à une banque.
Contraintes : logiciels gratuits, Mac (Apple Silicon possible), pas de Windows. L'utilisateur consulte souvent le visualiseur sur téléphone.

## Décisions de l'utilisateur
- 5 t/h nominal, 6 t/h mécanique. Presses à rouleaux (variante a) par défaut ; extrusion (variante b) conservée mais signalée comme limitée.
- Hall de 40 × 20 × 8 m, deux rangées, tout paramétrique. Silos et filtre à l'extérieur, évents vers une zone interdite.
- Stockage amont de 24 h, avec une option de liaison directe à la ligne de pellets.
- Cogénération : 1,2 MW et 90 °C par défaut. L'utilisateur doit donner les vrais chiffres.
- Boîte de 400 × 200 × 125 mm (5 kg), 3 boîtes par colis, 52 colis par palette Europe, 780 kg.
- Allées d'au moins 1 m, vérifiées par les tests.
- Style « bureau d'études » : gris industriels, acier galvanisé, bleu acier en seul accent, jaune réservé à la sécurité. Pas de couleurs vives, ni de pastilles, ni d'emoji. Couleurs par étape en option seulement.
- Parcours de la matière en tirets bleus, de l'arrivée de la farine au camion, visible par défaut.

## Travail fait
- V1 : ligne complète, exports, visualiseur, bilans, tests.
- V2 : nouveau rendu, plan coté, nomenclature numérotée, magasin de boîtes à plat et formeuse, big bags de guar et de zéolite, détection d'étincelles, laboratoire.
- Ensuite : parcours de la matière (`Ligne.parcours` dans `assembly.py`, fonction `parcours` dans `viewer/gabarit.html`).

## Où modifier
- Réglages : `config.yaml`. Implantation et flux : `assembly.py`. Machines : `machines/`. Couleurs et matériaux : `common/forme.py`.
- Visualiseur : modifier `viewer/gabarit.html`, jamais `viewer/index.html`, qui est généré.
- Après chaque modification : `python build.py` (`--rapide` sans les STEP), puis `pytest tests` (39 tests).
- Contrôler le rendu par des captures, sur grand écran et sur téléphone.

## Dépôt GitHub
- https://github.com/vfpinescript/wood-pearl-machine, branche `main`.
- `exports/step/ligne_complete.step` dépasse la limite de 100 Mo de GitHub : il est ignoré par git et remplacé par `ligne_complete.step.zip`. Refaire ce zip après `python build.py`.

## Visualiseur en ligne
Artefact privé de l'utilisateur : https://claude.ai/artifact/NqvtvHPsrvN7j8KZyVkBHY
Le mettre à jour avec `viewer/index.html`, sans en créer un nouveau.

## Points ouverts
1. Rien n'a été testé sur Mac : commencer par `bash verif_mac.sh`.
2. Boîte trop petite : 4,8 kg au maximum au lieu de 5 kg.
3. Tenue des billes sans liant à 18-20 % d'humidité : essai nécessaire chez un fabricant.
4. Variante b limitée à environ 1,9 t/h avec le sécheur modélisé.
5. Étincelles à l'entrée du filtre : 6,4 m disponibles pour 6,0 m nécessaires, avec une réaction supposée de 0,3 s.
6. Prix (2,0 à 4,7 M€ de machines), masses et puissances (863 kW installés) : ordres de grandeur, sans devis.
7. Panneaux Ex et boîtiers d'arrêt d'urgence neutres dans la maquette ; jaunes sur site.
