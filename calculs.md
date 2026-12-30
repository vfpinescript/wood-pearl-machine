# Bilans matière, eau et énergie

Fichier généré par `python build.py` depuis `essai.yaml` et `config.yaml`. Ne pas le modifier à la main.

Régime nominal : 5 t/h. Capacité des machines : 7 t/h au minimum. À 5 t/h, il faut 5 000 h de marche par an pour 25 000 t.

Procédé : granulation par croissance sur assiettes, puis séchage sur bande et enrobage à sec.

## À confirmer par l'essai sur assiette

| Valeur | Aujourd'hui | Type | Source |
|---|---:|---|---|
| Densité en vrac des billes finies | 0,28 kg/L | étude | déduite de billes de pin de 452 kg/m³ (Yandapalli et Mani, 2014) et d'un vrac rempli à 62 % |
| Humidité des billes à la sortie des assiettes | 40 % | hypothèse | à mesurer ; des essais sur compost travaillent entre 52 et 61 % |
| Billes bonnes à la sortie des assiettes | 70 % | hypothèse | à mesurer ; les fabricants annoncent plus de 90 %, mais pour des engrais et une plage de tailles plus large |
| Billes trop petites, renvoyées aux assiettes | 20 % | hypothèse | à mesurer |
| Billes trop grosses, broyées puis renvoyées au mélangeur | 10 % | hypothèse | à mesurer |
| Débit réel d'une assiette de 4,5 m (billes mouillées, tout-venant) | 5,5 t/h | catalogue | moitié d'un débit de catalogue d'environ 11 t/h pour des engrais, car le bois est plus léger |
| Chaleur par kg d'eau évaporée, sans récupération | 1,25 kWh/kg | hypothèse | bilan d'air à 90 °C ; Swiss Combi annonce 0,75 à 1 kWh/kg pour ses sécheurs |
| Finesse du broyage (taille moyenne) | 150 µm | étude | 135 µm donne les billes les plus solides, 225 µm reste bon (Yandapalli et Mani, 2014) |
| Énergie de broyage fin | 60 kWh/t | hypothèse | à mesurer avec la vraie farine à 19 % d'humidité |
| Dose de liant, sur matière sèche | 2 % | hypothèse | déduite d'une solution à 5 % d'amidon, optimum de l'étude |
| Concentration de la solution de liant | 5 % | étude | 5 % d'amidon de maïs, optimum de l'étude (Yandapalli et Mani, 2014) |
| Liant de granulation | amidon | étude | l'étude utilise de l'amidon de maïs ; la gomme guar reste à essayer |
| Eau évaporée par m² de bande et par heure | 20 kg/h/m² | hypothèse | à mesurer en séchant un lit de vraies billes |

Ces valeurs sont dans `essai.yaml`. Après un changement, `python build.py` recalcule tout.

## Bilan matière (t/h)

| | 5 t/h | 6 t/h | 7 t/h |
|---|---:|---:|---:|
| Farine livrée | 5,26 | 6,31 | 7,36 |
| Pertes | 0,026 | 0,032 | 0,037 |
| Liant | 0,087 | 0,104 | 0,122 |
| Eau ajoutée | 1,99 | 2,39 | 2,79 |
| Fines sèches recyclées au mélangeur | 0,196 | 0,235 | 0,274 |
| Grosses billes broyées, recyclées au mélangeur | 1,07 | 1,29 | 1,50 |
| Petites billes recyclées aux assiettes | 2,14 | 2,57 | 3,00 |
| Sortie du mélangeur | 7,35 | 8,82 | 10,30 |
| Sortie des assiettes, tout-venant | 10,72 | 12,87 | 15,01 |
| Billes mouillées vers le sécheur | 7,51 | 9,01 | 10,51 |
| **Eau évaporée** | 2,61 | 3,13 | 3,66 |
| Sortie du sécheur | 4,90 | 5,88 | 6,85 |
| Billes sèches conformes | 4,70 | 5,64 | 6,58 |
| Gomme guar | 0,100 | 0,120 | 0,140 |
| Zéolite | 0,150 | 0,180 | 0,210 |
| Eau de brumisation | 0,050 | 0,060 | 0,070 |
| **Produit fini** | 5,00 | 6,00 | 7,00 |

Contrôle à 5 t/h : farine − pertes + liant + eau ajoutée − eau évaporée + enrobage + brumisation = 5,000 t/h.

**Taux de recyclage : 43 %** du débit utile. Les assiettes et le crible traitent donc 1,43 fois le débit de billes bonnes.

## Bilan d'eau (t/h)

| | 5 t/h | 6 t/h | 7 t/h |
|---|---:|---:|---:|
| Eau de la farine | 1,00 | 1,20 | 1,40 |
| Eau et solution de liant au mélangeur | 0,77 | 0,92 | 1,07 |
| Eau et solution de liant sur les assiettes | 1,23 | 1,47 | 1,72 |
| Eau évaporée au sécheur | 2,61 | 3,13 | 3,66 |
| Eau dans le produit sec | 0,38 | 0,45 | 0,53 |

Solution de liant : 1 738 L/h à 5 % d'amidon, à 5 t/h.

## Séchage et chaleur

| Humidité | Récupération | Eau évaporée, 5 / 6 t/h | Chaleur, 5 / 6 t/h (MW) | Chaudière pour 7 t/h (MW) | Bois à 5 t/h (t/h) | Bois par an (t) | Maximum sans chaudière (t/h) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 35 % | avec | 2,0 / 2,4 | 1,83 / 2,20 | 1,50 | 0,22 | 1 090 | 3,3 |
| 35 % | sans | 2,0 / 2,4 | 2,54 / 3,05 | 2,75 | 0,46 | 2 322 | 2,4 |
| **40 %** | **avec** | **2,6 / 3,1** | **2,35 / 2,82** | **2,50** | **0,40** | **1 990** | **2,6** |
| 40 % | sans | 2,6 / 3,1 | 3,26 / 3,92 | 3,75 | 0,71 | 3 571 | 1,8 |
| 45 % | avec | 3,3 / 4,0 | 2,96 / 3,56 | 3,25 | 0,61 | 3 052 | 2,0 |
| 45 % | sans | 3,3 / 4,0 | 4,12 / 4,94 | 5,25 | 1,01 | 5 047 | 1,5 |
| 50 % | avec | 4,1 / 4,9 | 3,70 / 4,44 | 4,50 | 0,87 | 4 327 | 1,6 |
| 50 % | sans | 4,1 / 4,9 | 5,14 / 6,17 | 6,75 | 1,36 | 6 818 | 1,2 |

En gras : le réglage actuel. Bois par an pour 25 000 t de produit. La cogénération (1,2 MW, à confirmer) fournit toujours la première part de la chaleur.

- **Récupération de chaleur :** 0,90 kWh par kg d'eau évaporée, contre 1,25 sans. Recirculation de 40 % de l'air, échangeur à 50 % d'efficacité (hypothèses).
- **Chaudière installée :** 2,50 MW, marge de 10 % comprise. Sans récupération, il faudrait 3,75 MW.
- **Réserve :** place, dalle et raccordements pour 6,0 MW, soit le cas à 50 % d'humidité, même sans récupération.
- **Sécheur :** 5 étages de 11,5 × 3,2 m, soit 184 m². Premier étage de croûtage : 40 mm de billes, air à 60 °C. Séjour : environ 40 min.
- **Air :** 208 840 m³/h à travers les bandes à 7 t/h, dont 125 304 d'air neuf.
- **Pourquoi une bande :** les billes mouillées sont fragiles. Un lit fluidisé ou un tambour les brasserait et les casserait ; sur une bande, elles restent immobiles pendant que la croûte se forme.

## Conditionnement et vente au volume

| | 5 t/h | 6 t/h | 7 t/h |
|---|---:|---:|---:|
| Boîtes par minute | 29,8 | 35,7 | 41,7 |
| Colis par heure | 595 | 714 | 833 |
| Palettes par heure | 10,6 | 12,8 | 14,9 |

- **Boîte :** 10 L, soit environ 2,8 kg à 0,28 kg/L. **Colis :** 3 boîtes, 8,4 kg.
- **Palette :** 56 colis en 14 couches, 1,98 m de haut, 470 kg de produit.
- **Camion :** 33 palettes, soit 16,3 t. Environ 8 camions par jour en marche continue.
- **Marge des doseuses :** 2 lignes de 25 boîtes/min pour 30 nécessaires à 5 t/h, soit 68 %. À 7 t/h, il reste 20 %.
- **Volume de la boîte :** 10,01 L à l'intérieur avec un carton de 1,5 mm : tout juste 10 L.

| | Valeur |
|---|---:|
| Litres par heure, à 5 t/h | 17 857 |
| Litres par an, en 5 000 h | 89,3 millions |
| Boîtes de 10 L par an | 8,93 millions |
| Palettes par an | 53 146 |
| Camions de produit fini par an | 1 610 |
| Produit pour ces boîtes, à 0,28 kg/L | 25 000 t |
| Produit pour ces boîtes, à 0,50 kg/L | 44 643 t |
| **Farine de bois économisée par an** | **20 656 t** |

La vente au volume suppose que l'étiquette annonce des litres. Une bille plus légère absorbe aussi moins de liquide par litre : à vérifier pendant l'essai.

## Ce qui limite la ligne

| Étape | Maximum (t/h) | Base du calcul |
|---|---:|---|
| Chaleur, sans la chaudière | (2,6) | 1,2 MW, valeur à confirmer |
| Conditionnement, une ligne arrêtée | (4,0) | 1 ligne sur 2 |
| Assiettes, une arrêtée | (5,1) | 2 assiettes |
| Sécheur, surface de bande | **7,0** | 184 m² |
| Mélangeur | 7,5 | débit demandé au fabricant |
| Refroidisseur | 7,5 | débit demandé au fabricant |
| Enrobeuse et doseurs | 7,5 | débit demandé au fabricant |
| Crible des billes mouillées | 7,5 | débit demandé au fabricant |
| Broyeurs, un en panne | (7,6) | 4 × 2 t/h |
| Assiettes granulatrices | 7,7 | 3 × 5,5 t/h, à prouver par l'essai |
| Chaleur, cogénération et chaudière | 7,9 | 1,2 + 2,50 MW |
| Palettiseurs | 8,1 | 2 × 480 colis/h |
| Tamis final | 8,2 | 8,0 t/h entrants |
| Formeuses de boîtes | 8,4 | 2 × 25 boîtes/min de 2,8 kg |
| Doseuses | 8,4 | 2 × 25 boîtes/min de 2,8 kg |
| Regroupeuses | 8,4 | 2 × 500 colis/h |
| Broyeurs, tous en marche | 9,5 | 5 × 2 t/h |
| Banderoleuses | 18,8 | 2 × 20 palettes/h |

En gras : ce qui limite la ligne. Entre parenthèses : cas particulier, qui ne limite pas la marche normale.

**Maximum de la ligne : 7,0 t/h**, limité par : sécheur, surface de bande. Limite suivante : mélangeur, 7,5 t/h.

Les vis, élévateurs et bandes ne sont pas dans ce tableau : leur débit doit être vérifié par le fabricant.

## Dimensionnement

- Broyeurs : 4 en service et 1 de secours, de 2 t/h et 132 kW, pour 7,36 t/h de farine à 150 µm.
- Assiettes : 3 de 4,5 m, 574 kg de billes chacune, séjour d'environ 10 min.
- Refroidisseur : 4,5 m³. Enrobeuse : tambour de 9,9 m³.
- Stockage amont : 126 t, soit 765 m³ pour 24 h. Environ 8 livraisons de 90 m³ par jour. Silo tampon : 1,6 h.
- Boîtes à plat : 16 palettes, soit 18 h. Silo de bois : 80 m³, soit environ 48 h.
- Aspiration : 37 900 m³/h, 379 m² de filtre, ventilateur de 55 kW.
- Étincelles à l'entrée du filtre : 7,6 m entre détection et injection. À 20 m/s, il en faut au moins 6,0 pour un temps de réaction de 300 ms.

## Budget

Prix des machines : **4,5 à 10,4 M€**. Estimation sans devis, avec le stockage amont de 24 h. Transport, montage, génie civil et bâtiment exclus.

## Électricité

| Machine | Quantité | Installée (kW) | Absorbée (kW) |
|---|---:|---:|---:|
| Fosse de réception des camions | 1 | 7,5 | 5,2 |
| Stockage amont de farine (24 h) | 1 | 22,0 | 15,4 |
| Silo tampon et vis d'extraction | 1 | 9,5 | 6,6 |
| Broyeur-calibreur | 5 | 665,5 | 441,7 |
| Mélangeur-humidificateur | 1 | 34,4 | 24,1 |
| Préparation du liant et de l'eau | 1 | 16,5 | 11,5 |
| Assiette granulatrice | 3 | 183,6 | 128,5 |
| Crible des billes mouillées et broyeur de recyclage | 1 | 17,5 | 12,2 |
| Sécheur à bande à plusieurs étages | 1 | 159,0 | 125,4 |
| Refroidisseur à contre-courant | 1 | 17,6 | 12,3 |
| Tamis vibrant final | 1 | 11,0 | 7,7 |
| Enrobeuse à tambour | 1 | 14,8 | 10,4 |
| Stockage et vidange des big bags | 1 | 7,4 | 5,2 |
| Formeuse de boîtes | 2 | 7,0 | 4,9 |
| Doseuse et fermeuse de boîtes | 2 | 21,0 | 14,7 |
| Regroupeuse | 2 | 11,0 | 7,7 |
| Palettiseur à portique | 2 | 24,0 | 16,8 |
| Banderoleuse | 2 | 6,0 | 4,2 |
| Laboratoire de contrôle qualité | 1 | 3,0 | 2,1 |
| Salle de contrôle | 1 | 4,0 | 2,8 |
| Armoires électriques et compresseur | 1 | 22,0 | 15,4 |
| Groupe d'extinction et centrale | 1 | 5,5 | 0,4 |
| Filtre à manches et ventilateur | 1 | 56,9 | 46,8 |
| Silo de chutes de bois | 1 | 5,5 | 3,8 |
| Chaudière biomasse d'appoint | 1 | 38,0 | 26,6 |
| Centrale d'air et récupération de chaleur | 1 | 148,0 | 118,4 |
| Réseau d'eau chaude | 1 | 11,0 | 7,7 |
| Détection d'étincelles et extinction | 1 | 0,5 | 0,3 |
| Réseaux et éclairage du hall | 1 | 9,6 | 9,6 |
| Convoyeurs, vis et élévateurs | 43 | 124,0 | 86,8 |
| **Total** | | **1 663** | **1 175** |

Consommation : environ 168 kWh par tonne à 7 t/h. La puissance absorbée est une estimation (70 % de la puissance installée quand elle n'est pas calculée).

## Presses à rouleaux, à l'essai

Gardées dans le modèle, masquées par défaut. Elles forment des lentilles et non des billes. Maximum calculé : 7,2 t/h, non prouvé pour du bois.

## Limites

Bilan simplifié, à l'équilibre, sans courbe de séchage. Les ratios viennent de `essai.yaml` et `config.yaml` : ce sont des hypothèses à valider par essai ou par un fournisseur.
