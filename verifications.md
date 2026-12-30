# Vérifications

74 vérifications à 7 t/h, dont **0 échec**. Fichier généré par `python build.py`.

Chaque valeur est comparée à une limite usuelle. Si l'une échoue, il faut changer la machine, pas la limite. Ce sont des calculs de concept : ils ne remplacent ni le fabricant, ni un bureau d'études.

**Marges inférieures à 10 %** : gaine d'air chaud (0,84 %) ; tamis vibrant final : trémie des fines (1,79 %) ; extraction d'air humide, chaque gaine (4,14 %) ; charge du moteur (4,31 %) ; allée de gerbage (4,35 %) ; air humide vers l'échangeur (4,93 %) ; élévateur de réception : vitesse (5,00 %) ; élévateur du silo tampon : vitesse (5,00 %) ; élévateur des broyeurs : vitesse (5,00 %) ; élévateur du mélangeur : vitesse (5,00 %) ; élévateur des assiettes : vitesse (5,00 %) ; air recirculé (5,32 %) ; charge d'un transformateur de 1 600 kVA (6,06 %) ; refroidisseur à contre-courant : trémie de sortie (6,45 %).

## Assiettes

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Vitesse, part de la vitesse critique | 64,0 % | ≤ 75,0 % | conforme | au-delà, les billes collent au rebord ; vitesse critique 17.2 tr/min | usage des granulateurs à assiette |
| Vitesse, part de la vitesse critique (mini) | 64,0 % | ≥ 45,0 % | conforme | en dessous, les billes glissent sans rouler | usage des granulateurs à assiette |
| Puissance pour soulever une charge double | 15,3 kW | ≤ 44,0 kW | conforme | charge doublée (croûte collée), bras de levier 0,6 R, rendement 0,85 ; racleurs non comptés | calcul |

## Broyage

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Vitesse en bout de marteaux | 105 m/s | ≥ 90,0 m/s | conforme | nécessaire pour 150 µm | usage des broyeurs à marteaux fins |
| Vitesse en bout de marteaux (maxi) | 105 m/s | ≤ 120 m/s | conforme | usure, bruit et échauffement | usage des broyeurs à marteaux fins |
| Charge du moteur | 90,9 % | ≤ 95,0 % | conforme | 60 kWh/t | essai.yaml |

## Convoyeurs

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Élévateur de réception : capacité | 119 m³/h | ≥ 90,0 m³/h | conforme | godets de 460 mm tous les 240 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur de réception : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Transporteur de la fosse : vitesse nécessaire | 57,3 tr/min | ≤ 95,0 tr/min | conforme | 90 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Transporteur de répartition : vitesse nécessaire | 57,3 tr/min | ≤ 95,0 tr/min | conforme | 90 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Transporteur de remplissage des silos : vitesse nécessaire | 57,3 tr/min | ≤ 95,0 tr/min | conforme | 90 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Élévateur du silo tampon : capacité | 64,2 m³/h | ≥ 44,6 m³/h | conforme | godets de 280 mm tous les 220 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur du silo tampon : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Convoyeur du stockage amont : vitesse nécessaire | 28,4 tr/min | ≤ 95,0 tr/min | conforme | 45 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Convoyeur de liaison directe : vitesse nécessaire | 28,4 tr/min | ≤ 95,0 tr/min | conforme | 45 m³/h, Ø 420 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Élévateur des broyeurs : capacité | 64,2 m³/h | ≥ 44,6 m³/h | conforme | godets de 280 mm tous les 220 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur des broyeurs : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Vis de répartition des broyeurs : vitesse nécessaire | 53,5 tr/min | ≤ 110 tr/min | conforme | 45 m³/h, Ø 340 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Élévateur du mélangeur : capacité | 64,2 m³/h | ≥ 44,6 m³/h | conforme | godets de 280 mm tous les 220 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur du mélangeur : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Vis de sortie du mélangeur : vitesse nécessaire | 35,3 tr/min | ≤ 110 tr/min | conforme | 29 m³/h, Ø 340 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
| Élévateur des assiettes : capacité | 64,2 m³/h | ≥ 38,0 m³/h | conforme | godets de 280 mm tous les 220 mm, remplis à 65 %, 0,95 m/s | calcul |
| Élévateur des assiettes : vitesse | 0,95 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Bande d'alimentation des assiettes : vitesse nécessaire | 0,92 m/s | ≤ 1,20 m/s | conforme | 38 m³/h, bande plate de 450 mm, talus dynamique de 20° | calcul |
| Bande de collecte des assiettes : vitesse nécessaire | 0,67 m/s | ≤ 1,20 m/s | conforme | 35 m³/h, bande plate de 500 mm, talus dynamique de 20° | calcul |
| Bande de collecte transversale : vitesse nécessaire | 0,85 m/s | ≤ 1,20 m/s | conforme | 35 m³/h, bande plate de 450 mm, talus dynamique de 20° | calcul |
| Élévateur en Z du crible : capacité | 39,2 m³/h | ≥ 35,0 m³/h | conforme | godets de 380 mm tous les 250 mm, remplis à 65 %, 0,5 m/s | calcul |
| Élévateur en Z du crible : vitesse | 0,50 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Élévateur en Z du sécheur : capacité | 39,2 m³/h | ≥ 24,5 m³/h | conforme | godets de 380 mm tous les 250 mm, remplis à 65 %, 0,5 m/s | calcul |
| Élévateur en Z du sécheur : vitesse | 0,50 m/s | ≤ 1,00 m/s | conforme | faible risque d'étincelle jusqu'à 1 m/s | usage ATEX, à confirmer par le spécialiste |
| Bande de retour des petites billes : vitesse nécessaire | 0,44 m/s | ≤ 1,20 m/s | conforme | 7 m³/h, bande plate de 300 mm, talus dynamique de 20° | calcul |
| Bande de retour des billes broyées : vitesse nécessaire | 0,10 m/s | ≤ 1,20 m/s | conforme | 4 m³/h, bande plate de 450 mm, talus dynamique de 20° | calcul |
| Vis de recyclage : vitesse nécessaire | 11,5 tr/min | ≤ 110 tr/min | conforme | 4 m³/h, Ø 260 mm, remplissage 45 %, pas égal au diamètre | usage des vis pour poudres légères |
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
| Gaine d'air chaud | 14,9 m/s | ≤ 15,0 m/s | conforme | perte de charge et bruit | usage en ventilation industrielle |
| Extraction d'air humide, chaque gaine | 14,4 m/s | ≤ 15,0 m/s | conforme | perte de charge et bruit | usage en ventilation industrielle |
| Air humide vers l'échangeur | 14,3 m/s | ≤ 15,0 m/s | conforme | perte de charge et bruit | usage en ventilation industrielle |
| Air recirculé | 14,2 m/s | ≤ 15,0 m/s | conforme | perte de charge et bruit | usage en ventilation industrielle |
| Air à travers les bandes du sécheur | 0,32 m/s | ≤ 0,80 m/s | conforme | les billes ne doivent pas se soulever | calcul, air réparti sur toute la surface |
| Fumées dans la cheminée | 8,18 m/s | ≤ 15,0 m/s | conforme | 10080 m³/h à 160 °C, 9,5 kg de fumées par kg de bois | calcul |
| Eau chaude de la chaudière | 1,10 m/s | ≤ 2,00 m/s | conforme | écart de 25 °C entre départ et retour, tube de 170 mm | calcul |

## Écoulement

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Raccord à la ligne de pellets existante : trémie basse | 66,8 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Broyeur-calibreur : trémie d'alimentation | 67,1 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |
| Préparation du liant et de l'eau : trémie de liant en poudre | 66,0 ° | ≥ 55,0 ° | conforme | pente de la paroi la moins raide ; poudre | usage des trémies |
| Assiette granulatrice : trémie d'alimentation pesée | 69,6 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Crible des billes mouillées et broyeur de recyclage : trémie des petites billes | 58,6 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Crible des billes mouillées et broyeur de recyclage : descente des grosses billes | 54,0 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Crible des billes mouillées et broyeur de recyclage : trémie de sortie du broyeur | 67,3 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Presse à rouleaux (à l'essai) : trémie de gavage | 65,2 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
| Refroidisseur à contre-courant : trémie de sortie | 42,6 ° | ≥ 40,0 ° | conforme | pente de la paroi la moins raide ; billes | usage des trémies |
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
| Pression sous un pied de rayonnage | 0,55 MPa | ≤ 8,00 MPa | conforme | 1635 kg par pied, platine de 170 mm, dalle C25/30 | EN 1992 |

## Manutention

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Allée de gerbage | 3600 mm | ≥ 3450 mm | conforme | chariot à trois roues de 1,6 t, palette de 1 200 mm | catalogues de chariots |

## Explosion

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Surface d'évents, filtre à manches | 5,41 m² | ≥ 1,21 m² | conforme | 33 m³, Kst 150, 0,3 bar de pression réduite, forme compacte | formule de l'EN 14491, indicatif : étude ATEX obligatoire |
| Surface d'évents, un silo amont | 8,82 m² | ≥ 7,70 m² | conforme | 382 m³, Kst 150, 0,3 bar de pression réduite, forme compacte | formule de l'EN 14491, indicatif : étude ATEX obligatoire |
| Surface d'évents, silo tampon | 1,99 m² | ≥ 1,66 m² | conforme | 50 m³, Kst 150, 0,3 bar de pression réduite, forme compacte | formule de l'EN 14491, indicatif : étude ATEX obligatoire |

## Électricité

| Vérification | Valeur | Limite | Résultat | Base | Source |
|---|---:|---:|---|---|---|
| Charge d'un transformateur de 1 600 kVA | 79,8 % | ≤ 85,0 % | conforme | 1175 kW absorbés, cos φ 0,92 ; transformateur à prévoir, non dessiné | calcul |

## Non vérifié

Fatigue, vibrations et vitesses critiques des arbres, assemblages boulonnés, tenue des pieds au séisme et au vent, fondations, sélectivité électrique, acoustique, risques machine (EN ISO 12100). Le petit matériel dessiné (vis, goussets, câbles) est représentatif : il n'est pas dimensionné.
