# Vérifications

84 vérifications à 7 t/h, dont **0 échec**. Fichier généré par `python build.py`.

Chaque valeur est comparée à une limite usuelle. Si l'une échoue, il faut changer la machine, pas la limite. Ce sont des calculs de concept : ils ne remplacent ni le fabricant, ni un bureau d'études.

**Marges inférieures à 10 %** : surface de plaques (0,35 %) ; volume intérieur d'une boîte (0,60 %) ; longueur du plateau de chargement (1,52 %) ; tamis vibrant final : trémie des fines (1,79 %) ; gaine d'air chaud (1,80 %) ; extraction d'air humide, chaque gaine (3,25 %) ; échangeur à plaques (refroidisseur) : trémie de sortie (3,67 %) ; air humide vers l'échangeur (4,05 %) ; air recirculé (4,44 %) ; élévateur de réception : vitesse (5,00 %) ; élévateur du silo tampon : vitesse (5,00 %) ; élévateur des broyeurs : vitesse (5,00 %) ; élévateur du mélangeur : vitesse (5,00 %) ; élévateur des assiettes : vitesse (5,00 %).

## Assiettes

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Vitesse, part de la vitesse critique | 64,0 % | ≤ 75,0 % | conforme | au-delà, les billes collent au rebord ; vitesse critique 17.2 tr/min | usage des granulateurs à assiette |
| Vitesse, part de la vitesse critique (mini) | 64,0 % | ≥ 45,0 % | conforme | en dessous, les billes glissent sans rouler | usage des granulateurs à assiette |
| Puissance pour soulever une charge double | 15,3 kW | ≤ 44,0 kW | conforme | charge doublée (croûte collée), bras de levier 0,6 R, rendement 0,85 ; racleurs non comptés | calcul |

## Broyage

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Débit d'un seul EcoPulser | 10,0 t/h | ≥ 7,28 t/h | conforme | débit total de la fiche, pour la couche de surface de panneaux ; **ne prouve pas la finesse** | fiche du fabricant |
| Charge des moteurs, une machine seule | 72,8 % | ≤ 95,0 % | conforme | 8,8 kWh/t ; à 23 kWh/t mesurés, les deux machines ne suffiraient plus | essai.yaml |
| Vitesse des rotors | 3000 tr/min | ≤ 3500 tr/min | conforme | plage de 2 800 à 3 500 tr/min | fiche du fabricant |

## Échangeur à plaques

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Surface de plaques | 802 m² | ≥ 799 m² | conforme | 89 kW, 9,8 W/m²/K, écart moyen de 11,4 °C, au débit des auxiliaires | calcul de conduction ; conductivité du lit à mesurer |
| Passage entre plaques, en diamètres de bille | 4,00 fois | ≥ 3,50 fois | conforme | les billes ne doivent pas former de voûte ; plage courante de 20 à 40 mm | usage des échangeurs à plaques pour vrac |
| Vitesse de descente des billes | 0,12 m/min | ≤ 0,40 m/min | conforme | lit serré, sans frottement fort | environ 0,3 m/min pour les pellets de bois, d'après un fabricant |
| Eau dans les tubes DN 50 | 0,37 m/s | ≤ 1,50 m/s | conforme | 3,1 m³/h | calcul |

## Convoyeurs

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Élévateur de réception : capacité | 119 m³/h | ≥ 90,0 m³/h | conforme | godets de 460 mm tous les 240 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur de réception : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Transporteur de la fosse : vitesse nécessaire | 57,3 tr/min | ≤ 95,0 tr/min | conforme | 90 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Transporteur de répartition : vitesse nécessaire | 57,3 tr/min | ≤ 95,0 tr/min | conforme | 90 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Transporteur de remplissage des silos : vitesse nécessaire | 57,3 tr/min | ≤ 95,0 tr/min | conforme | 90 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Élévateur du silo tampon : capacité | 64,2 m³/h | ≥ 44,1 m³/h | conforme | godets de 280 mm tous les 220 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur du silo tampon : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Convoyeur du stockage amont : vitesse nécessaire | 28,1 tr/min | ≤ 95,0 tr/min | conforme | 44 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Convoyeur de liaison directe : vitesse nécessaire | 28,1 tr/min | ≤ 95,0 tr/min | conforme | 44 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Élévateur des broyeurs : capacité | 64,2 m³/h | ≥ 44,1 m³/h | conforme | godets de 280 mm tous les 220 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur des broyeurs : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Vis de répartition des broyeurs : vitesse nécessaire | 53,0 tr/min | ≤ 110 tr/min | conforme | 44 m³/h, Ø 340 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Élévateur du mélangeur : capacité | 64,2 m³/h | ≥ 44,1 m³/h | conforme | godets de 280 mm tous les 220 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur du mélangeur : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Vis de sortie du mélangeur : vitesse nécessaire | 34,9 tr/min | ≤ 110 tr/min | conforme | 29 m³/h, Ø 340 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Élévateur des assiettes : capacité | 64,2 m³/h | ≥ 37,6 m³/h | conforme | godets de 280 mm tous les 220 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur des assiettes : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Bande d'alimentation des assiettes : vitesse nécessaire | 0,91 m/s | ≤ 1,20 m/s | conforme | 38 m³/h, bande plate de 450 mm, talus dynamique de 20° | calcul |
| Bande de collecte des assiettes : vitesse nécessaire | 0,66 m/s | ≤ 1,20 m/s | conforme | 35 m³/h, bande plate de 500 mm, talus dynamique de 20° | calcul |
| Bande de collecte transversale : vitesse nécessaire | 0,84 m/s | ≤ 1,20 m/s | conforme | 35 m³/h, bande plate de 450 mm, talus dynamique de 20° | calcul |
| Élévateur en Z du crible : capacité | 39,2 m³/h | ≥ 34,6 m³/h | conforme | godets de 380 mm tous les 250 mm, remplis à 65 %, 0,5 m/s | calcul |
| Élévateur en Z du crible : vitesse | 0,50 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Élévateur en Z du sécheur : capacité | 39,2 m³/h | ≥ 24,2 m³/h | conforme | godets de 380 mm tous les 250 mm, remplis à 65 %, 0,5 m/s | calcul |
| Élévateur en Z du sécheur : vitesse | 0,50 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Bande de retour des petites billes : vitesse nécessaire | 0,44 m/s | ≤ 1,20 m/s | conforme | 7 m³/h, bande plate de 300 mm, talus dynamique de 20° | calcul |
| Bande de retour des billes broyées : vitesse nécessaire | 0,10 m/s | ≤ 1,20 m/s | conforme | 4 m³/h, bande plate de 450 mm, talus dynamique de 20° | calcul |
| Vis de recyclage : vitesse nécessaire | 11,4 tr/min | ≤ 110 tr/min | conforme | 4 m³/h, Ø 260 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Élévateur en Z du refroidisseur : capacité | 39,2 m³/h | ≥ 25,0 m³/h | conforme | godets de 380 mm tous les 250 mm, remplis à 65 %, 0,5 m/s | calcul |
| Élévateur en Z du refroidisseur : vitesse | 0,50 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Élévateur en Z de transfert : capacité | 39,2 m³/h | ≥ 25,0 m³/h | conforme | godets de 380 mm tous les 250 mm, remplis à 65 %, 0,5 m/s | calcul |
| Élévateur en Z de transfert : vitesse | 0,50 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Bande de transfert 1 : vitesse nécessaire | 0,61 m/s | ≤ 1,20 m/s | conforme | 25 m³/h, bande plate de 450 mm, talus dynamique de 20° | calcul |
| Bande de transfert 2 : vitesse nécessaire | 0,61 m/s | ≤ 1,20 m/s | conforme | 25 m³/h, bande plate de 450 mm, talus dynamique de 20° | calcul |
| Bande de transfert 3 : vitesse nécessaire | 0,61 m/s | ≤ 1,20 m/s | conforme | 25 m³/h, bande plate de 450 mm, talus dynamique de 20° | calcul |
| Élévateur en Z du conditionnement : capacité | 39,2 m³/h | ≥ 25,0 m³/h | conforme | godets de 380 mm tous les 250 mm, remplis à 65 %, 0,5 m/s | calcul |
| Élévateur en Z du conditionnement : vitesse | 0,50 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Bande vers la ligne 2 : vitesse nécessaire | 0,40 m/s | ≤ 1,20 m/s | conforme | 12 m³/h, bande plate de 400 mm, talus dynamique de 20° | calcul |

## Air et chaleur

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Gaine d'air chaud | 14,7 m/s | ≤ 15,0 m/s | conforme | perte de charge et bruit | usage en ventilation industrielle |
| Extraction d'air humide, chaque gaine | 14,5 m/s | ≤ 15,0 m/s | conforme | perte de charge et bruit | usage en ventilation industrielle |
| Air humide vers l'échangeur | 14,4 m/s | ≤ 15,0 m/s | conforme | perte de charge et bruit | usage en ventilation industrielle |
| Air recirculé | 14,3 m/s | ≤ 15,0 m/s | conforme | perte de charge et bruit | usage en ventilation industrielle |
| Air à travers les bandes du sécheur | 0,31 m/s | ≤ 0,80 m/s | conforme | les billes ne doivent pas se soulever | calcul, air réparti sur toute la surface |
| Fumées dans la cheminée | 8,18 m/s | ≤ 15,0 m/s | conforme | 10080 m³/h à 160 °C, 9,5 kg de fumées par kg de bois | calcul |
| Eau chaude de la chaudière | 1,10 m/s | ≤ 2,00 m/s | conforme | écart de 25 °C entre départ et retour, tube de 170 mm | calcul |

## Écoulement

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Raccord à la ligne de pellets existante : trémie basse | 66,8 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Préparation du liant et de l'eau : trémie de liant en poudre | 66,0 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |
| Assiette granulatrice : trémie d'alimentation pesée | 69,6 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Crible des billes mouillées et broyeur de recyclage : trémie des petites billes | 58,6 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Crible des billes mouillées et broyeur de recyclage : descente des grosses billes | 54,0 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Crible des billes mouillées et broyeur de recyclage : trémie de sortie du broyeur | 67,3 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Presse à rouleaux (à l'essai) : trémie de gavage | 65,2 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Échangeur à plaques (refroidisseur) : trémie de sortie | 41,5 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Tamis vibrant final : trémie des fines | 56,0 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |
| Enrobeuse à tambour : trémie de gomme guar | 72,6 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |
| Enrobeuse à tambour : trémie de zéolite | 65,4 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |
| Stockage et vidange des big bags : trémie de vidange | 67,4 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |
| Stockage et vidange des big bags : trémie de vidange | 67,4 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |
| Doseuse et fermeuse de boîtes : trémie tampon de billes | 67,2 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Filtre à manches et ventilateur : trémie à poussières | 60,9 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |
| Chaudière biomasse d'appoint : trémie de multicyclone | 66,6 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |

## Structure

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Flèche d'une rive de passerelle | 1,52 mm | ≤ 15,0 mm | conforme | UPN 120, portée 3 m, 250 kg/m² | EN 1993, EN ISO 14122 |
| Pression sous un pied de rayonnage | 0,72 MPa | ≤ 8,00 MPa | conforme | 2120 kg par pied, platine de 170 mm, dalle C25/30 | EN 1992 |

## Manutention

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Palettes rangées et sorties par le transstockeur | 29,2 par h | ≥ 17,4 par h | conforme | cycle double de 105 s, taux de marche de 85 % | calcul simplifié |
| Largeur de l'allée du transstockeur | 1600 mm | ≥ 1400 mm | conforme | palette de 1 200 mm en travers et 100 mm de jeu de chaque côté | usage des transstockeurs |
| Hauteur libre sous plafond | 772 mm | ≥ 500 mm | conforme | du haut du rayonnage à la charpente ; sprinklers et éclairage à contourner | à confirmer avec l'assureur |
| Jeu sous le rail haut, palette levée au dernier niveau | 110 mm | ≥ 100 mm | conforme | palette soulevée de 90 mm par les fourches | calcul |
| Préparation d'un camion par le transstockeur | 57,5 min | ≤ 96,9 min | conforme | doit être plus courte que la production d'un camion | calcul |
| Longueur du plateau de chargement | 13400 mm | ≥ 13200 mm | conforme | 33 palettes : 11 rangs de 3 | calcul |

## Emballage

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Jeu en longueur dans la caisse | 6,00 mm | ≥ 3,00 mm | conforme | trois boîtes côte à côte | calcul |
| Volume intérieur d'une boîte | 10,1 L | ≥ 10,0 L | conforme | carton de 1,5 mm | calcul |

## Explosion

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Surface d'évents, filtre à manches | 5,41 m² | ≥ 1,21 m² | conforme | 33 m³, Kst 150, 0,3 bar de pression réduite, forme compacte | formule de l'EN 14491, indicatif : étude ATEX obligatoire |
| Surface d'évents, un silo amont | 8,82 m² | ≥ 7,63 m² | conforme | 378 m³, Kst 150, 0,3 bar de pression réduite, forme compacte | formule de l'EN 14491, indicatif : étude ATEX obligatoire |
| Surface d'évents, silo tampon | 1,99 m² | ≥ 1,66 m² | conforme | 50 m³, Kst 150, 0,3 bar de pression réduite, forme compacte | formule de l'EN 14491, indicatif : étude ATEX obligatoire |

## Électricité

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Charge d'un transformateur de 1 600 kVA | 54,7 % | ≤ 85,0 % | conforme | 805 kW absorbés, cos φ 0,92 ; transformateur à prévoir, non dessiné | calcul |

## Non vérifié

**Finesse de broyage** : le fabricant de l'EcoPulser ne publie pas de taille de sortie et demande de tamiser la partie fine. **Condensation** sur les plaques froides : l'air sec de balayage est prévu, son débit est une hypothèse. **Tenue au feu** du stockage automatique : sprinklers dans les rangs à étudier avec l'assureur.

Fatigue, vibrations et vitesses critiques des arbres, assemblages boulonnés, tenue des pieds au séisme et au vent, fondations, sélectivité électrique, acoustique, risques machine (EN ISO 12100). Le petit matériel dessiné (vis, goussets, câbles) est représentatif : il n'est pas dimensionné.
