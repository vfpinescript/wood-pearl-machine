# Wood Pearl : fiche de recherche de machines

Fichier généré par `python build.py`.

## Demande à Claude chat

> Voici les besoins d'une ligne de litière pour chat en billes de farine de bois, formées par croissance sur assiettes. Pour chaque machine, trouve en ligne 2 ou 3 modèles réels de fabricants différents (Europe et Chine). Donne : fabricant, modèle exact, débit annoncé, dimensions, puissance, prix si publié, lien vers la fiche technique.
> Règles :
> 1. **Compare les débits en m³/h**, pas seulement en t/h : les billes sont très légères. Un débit donné pour des engrais ne vaut pas pour du bois.
> 2. Signale toute machine donnée pour un autre produit que le bois.
> 3. N'invente rien : écris « non publié » si une donnée manque.
> 4. Commence par les assiettes, puis par le sécheur : ce sont les deux points les plus incertains. Cherche un fabricant d'assiettes qui fait des **essais sur la farine du client**.
> 5. Vérifie la version ATEX (poussières de bois fines) là où c'est indiqué.

## Matière et produit

- Farine de bois : 19 % d'humidité, 165 kg/m³, à broyer à 150 µm en moyenne.
- Billes mouillées : 40 % d'humidité, environ 429 kg/m³ en vrac, fragiles et collantes.
- **Demander aussi un prix pour des billes à 55 % d'humidité**, le cas le plus probable. À 5 t/h de produit : 5 111 kg/h d'eau à évaporer, 9,9 t/h à l'entrée du sécheur et 14,1 t/h à la sortie des assiettes.
- Billes finies : 7,5 mm, 7 % d'humidité à la sortie du sécheur, 0,28 kg/L.
- Débit de produit fini : 5 t/h nominal, **7 t/h à garantir**, 7.5 t/h pour le mélangeur, le refroidisseur et l'enrobeuse.
- Boîte de 10 L (392 × 196 × 137 mm), caisse de 3, palette de 48 caisses.

## Machines

Dimensions du modèle 3D en mètres, longueur × largeur × hauteur, accès et armoires compris. Ce sont des cibles, pas des cotes obligatoires.

| Rep. | Machine | Qté | Débit à garantir | Caractéristiques visées | Dimensions | Puissance | ATEX |
|---|---|---:|---|---|---|---:|---|
| 02.01 | Broyeur EcoPulser Twin | 2 | 7,3 t/h avec une seule machine | EcoPulser Twin ; **demander un essai** : 150 µm en moyenne sur farine à 19 % d'humidité, énergie, débit d'air, version ATEX | 5,01 × 1,59 × 2,85 | 88 kW | oui |
| 03.01 | Mélangeur-humidificateur | 1 | 10,9 t/h | continu, double arbre ; 1 142 L/h d'eau et de liant ; humidité mesurée en ligne | 4,75 × 3,02 × 3,20 | 34 kW | oui |
| 03.02 | Préparation du liant et de l'eau | 1 | 2 580 L/h | solution d'amidon à 5 % ; cuisson à 95 °C, maintien à 60 °C | 5,66 × 2,11 × 2,55 | 16 kW | non |
| 04.01 | Assiette granulatrice | 3 | 5,5 t/h chacune, tout-venant | Ø 4,5 m, rebord 700 mm, 45 à 55°, vitesse variable, alimentation pesée, racleurs, rampes d'eau et de liant | 4,59 × 6,28 × 6,21 | 61 kW | à étudier |
| 04.02 | Crible des billes mouillées et broyeur de recyclage | 1 | 15,9 t/h, soit 37 m³/h | deux grilles autonettoyantes ; broyeur de recyclage à rouleaux dentés | 2,84 × 3,30 × 4,56 | 18 kW | à étudier |
| 05.01 | Sécheur à bande à plusieurs étages | 1 | 10,4 t/h entrants, 3 690 kg/h d'eau | 187 m² sur 5 étages ; croûtage à 60 °C en couche de 40 mm, puis 90 °C | 13,95 × 5,95 × 7,53 | 159 kW | oui |
| 05.04 | Centrale d'air et récupération de chaleur | 1 | 210 784 m³/h | recirculation de 40 %, échangeur à 50 % ; **moins de 1 kWh par kg d'eau** | 11,30 × 4,09 × 13,58 | 148 kW | à étudier |
| 05.03 | Chaudière biomasse d'appoint | 1 | 2,50 MW utiles | eau à 105 °C ; chutes de bois à 30 % d'humidité, 0,40 t/h ; prévoir un modèle jusqu'à 6 MW | 10,60 × 4,90 × 14,14 | 38 kW | non |
| 05.02 | Silo de chutes de bois | 1 | 80 m³ | fond racleur, sprinkler, coupe-feu | 7,60 × 4,97 × 6,25 | 6 kW | à étudier |
| 06.01 | Échangeur à plaques (refroidisseur) | 1 | 7,2 t/h, soit 27 m³/h | plaques verticales à eau, 799 m², de 58 à 30 °C ; eau rendue à 45 °C ; air sec contre la condensation | 3,01 × 4,18 × 6,48 | 6 kW | oui |
| 07.01 | Tamis vibrant final | 1 | 8 t/h, soit 29 m³/h | deux grilles, 9 et 6 mm | 3,99 × 4,28 × 4,20 | 11 kW | oui |
| 08.01 | Enrobeuse à tambour | 1 | 7,5 t/h, soit 27 m³/h | tambour de 9,9 m³ ; guar 300 kg/h, zéolite 225 kg/h, 75 L/h d'eau | 5,23 × 4,91 × 3,12 | 15 kW | oui |
| 08.02 | Stockage et vidange des big bags | 1 | deux stations | sacs de 500 et 1 000 kg, transfert par aspiration | 5,40 × 1,75 × 3,65 | 7 kW | oui |
| 09.02 | Formeuse de boîtes | 2 | 25 boîtes/min chacune | boîte américaine, fond collé | 1,74 × 2,01 × 2,20 | 4 kW | non |
| 09.03 | Doseuse et fermeuse de boîtes | 2 | **25 boîtes/min chacune** | dose de 10 L au volume, pesée de contrôle, tassement, fermeuse | 4,50 × 1,93 × 4,56 | 10 kW | selon zonage |
| 10.01 | Encaisseuse | 2 | 500 caisses/h chacune | trois boîtes dans une caisse de 600 × 400 × 149 mm, 8,4 kg, caisse livrée à plat, rabats collés | 2,50 × 2,40 × 2,68 | 8 kW | non |
| 11.01 | Palettiseur à portique | 2 | 480 caisses/h chacun | 4 caisses × 12 couches, 1,93 m de haut | 4,04 × 4,04 × 5,14 | 12 kW | non |
| 11.02 | Banderoleuse | 2 | 20 palettes/h chacune | palette légère, 428 kg | 2,10 × 2,42 × 2,68 | 3 kW | non |
| 14.01 | Stockage automatique des palettes | 1 | 17,4 palettes/h, en entrée et en sortie | transstockeur, 118 places, palettes de 1,93 m et 428 kg ; logiciel de gestion compris | 17,03 × 4,82 × 9,35 | 24 kW | non |
| 14.02 | Chargement automatique du camion | 1 | 33 palettes en 8 min environ | remorque standard non modifiée, palettes Europe, petit côté en avant | 18,56 × 3,00 × 2,91 | 22 kW | non |
| 13.02 | Filtre à manches et ventilateur | 1 | 30 000 m³/h | 300 m² de manches, évents | 7,22 × 3,20 × 8,50 | 47 kW | oui |
| 13.05 | Détection d'étincelles et extinction | 1 | 6 points | réaction en 0,3 s au plus, conduit à 20 m/s | – | 0 kW | oui |

Silos de farine : 2 × 378 m³, Ø 7,5 m, plus un silo tampon de 50 m³. Vis, élévateurs et bandes : longueurs dans `bom.csv`.

Prix estimé de toutes les machines : 5,5 à 12,4 M€, sans devis.

## Ce qui limite la ligne

| Étape | Maximum (t/h) | Base du calcul |
|---|---:|---|
| Chaleur, sans la chaudière | (2,6) | 1,2 MW, valeur à confirmer |
| Conditionnement, une ligne arrêtée | (4,0) | 1 ligne sur 2 |
| Assiettes, une arrêtée | (5,2) | 2 assiettes |
| Sécheur, surface de bande | **7,1** | 187 m² |
| Mélangeur | 7,5 | débit demandé au fabricant |
| Enrobeuse et doseurs | 7,5 | débit demandé au fabricant |
| Crible des billes mouillées | 7,5 | débit demandé au fabricant |
| Échangeur à plaques | 7,5 | 802 m² de plaques, conduction à mesurer |
| Assiettes granulatrices | 7,8 | 3 × 5,5 t/h, à prouver par l'essai |
| Chaleur, cogénération et chaudière | 7,9 | 1,2 + 2,50 MW |
| Palettiseurs | 8,1 | 2 × 480 colis/h |
| Tamis final | 8,3 | 8,0 t/h entrants |
| Formeuses de boîtes | 8,4 | 2 × 25 boîtes/min de 2,8 kg |
| Doseuses | 8,4 | 2 × 25 boîtes/min de 2,8 kg |
| Mise en caisse | 8,4 | 2 × 500 colis/h |
| Broyeurs, un en panne | (9,6) | 1 × 10,0 t/h |
| Stockage automatique des palettes | 13,9 | 34 palettes/h, en entrée et en sortie |
| Banderoleuses | 16,1 | 2 × 20 palettes/h |
| Broyeurs, tous en marche | 19,2 | 2 × 10,0 t/h, débit de la fiche, finesse non garantie |

En gras : ce qui limite la ligne. Entre parenthèses : cas particulier, qui ne limite pas la marche normale.

**Maximum de la ligne : 7,1 t/h**, limité par : sécheur, surface de bande. Limite suivante : mélangeur, 7,5 t/h.

## À confirmer par l'essai sur assiette

| Valeur | Aujourd'hui | Type | Source |
|---|---:|---|---|
| Densité en vrac des billes finies | 0,28 kg/L | étude | déduite de billes de pin de 452 kg/m³ (Yandapalli et Mani, 2014) et d'un vrac rempli à 62 % |
| Humidité des billes à la sortie des assiettes, utilisée pour dimensionner la maquette | 40 % | hypothèse | probablement trop basse : voir la ligne suivante |
| Humidité probable des billes, utilisée pour le deuxième cas de bilan_ligne.md | 55 % | hypothèse | des essais sur compost travaillent entre 52 et 58 % ; à 55 %, l'eau remplit environ 70 % des vides de la bille |
| Billes bonnes à la sortie des assiettes | 70 % | hypothèse | à mesurer ; l'étude annonce 66 à 90 % de rendement au laboratoire |
| Billes trop petites, renvoyées aux assiettes | 20 % | hypothèse | à mesurer |
| Billes trop grosses, broyées puis renvoyées au mélangeur | 10 % | hypothèse | à mesurer |
| Débit réel d'une assiette de 4,5 m (billes mouillées, tout-venant) | 5,5 t/h | catalogue | moitié d'un débit de catalogue d'environ 11 t/h pour des engrais, car le bois est plus léger |
| Humidité à la sortie du mélangeur | 30 % | hypothèse | 10 à 15 points sous l'humidité des billes ; le reste de l'eau est pulvérisé sur les assiettes |
| Inclinaison des assiettes | 48 ° | catalogue | plage courante de 40 à 60° chez un fabricant |
| Vitesse des assiettes | 11 tr/min | catalogue | les fabricants conseillent 50 à 75 % de la vitesse critique |
| Part du volume de l'assiette occupée par les billes | 12 % | hypothèse | à mesurer |
| Finesse du broyage (taille moyenne) | 150 µm | étude | 135 µm donne les billes les plus solides, 225 µm reste bon (Yandapalli et Mani, 2014). Le fabricant de l'EcoPulser ne garantit pas cette finesse |
| Énergie de broyage | 8,8 kWh/t | catalogue | fiche EcoPulser Twin : 88 kW pour 10 t/h, sur couche de surface de panneaux. Un broyeur à marteaux demandait 60 kWh/t (hypothèse) pour 150 µm |
| Chaleur par kg d'eau évaporée, sans récupération | 1,25 kWh/kg | hypothèse | bilan d'air à 90 °C ; Swiss Combi annonce 0,75 à 1 kWh/kg pour ses sécheurs |
| Eau évaporée par m² de bande et par heure | 20 kg/h/m² | hypothèse | à mesurer en séchant un lit de vraies billes |
| Humidité des billes à la sortie du sécheur | 7 % | hypothèse | 7 % ici pour obtenir 8 % dans la boîte, car l'enrobage apporte de l'eau ; 5 à 8 % dans US 7124710 |
| Air du premier étage du sécheur | 60 °C | hypothèse | air doux, pour former la croûte sans fendre les billes |
| Épaisseur des billes sur les étages 2 à 5 | 90 mm | catalogue | des sécheurs à bande du commerce acceptent 10 à 80 mm, d'autres 100 mm et plus |

**Rien ne doit être acheté avant cet essai.** Il faut aussi confirmer la puissance réelle de la cogénération, le permis de la chaudière et l'étude ATEX pour une poussière fine.

Étude de concept, non certifiée. Débits, dimensions et puissances sont des estimations, pas des données de fabricant.
