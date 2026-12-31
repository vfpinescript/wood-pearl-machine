# Ligne Wood Pearl : sommaire

Fichier généré par `python build.py`. Étude de concept, non certifiée.

| | |
|---|---|
| Débit | 5 t/h en marche normale, 7,0 t/h au maximum calculé (limite : sécheur, surface de bande) |
| Production | 25 000 t par an, en 5 000 h de marche |
| Produit | billes de 7,5 mm, 8 % d'humidité, 0,28 kg/L, 2 % de gomme guar, 3 % de zéolite |
| Boîte | 10 L, environ 2,8 kg (392 × 196 × 137 mm) |
| Caisse et palette | 3 boîtes par caisse ; 48 caisses et 403 kg par palette ; 33 palettes par camion |
| Cadence à 5 t/h | 30 boîtes par minute, 12,4 palettes par heure |
| Vente au volume | 89 millions de litres et 8,9 millions de boîtes par an |
| Bois économisé | 20 656 t de farine par an, par rapport à 0,50 kg/L pour les mêmes boîtes |
| Chaleur à 5 t/h | 2,32 MW avec récupération, 3,26 MW sans |
| Chaudière biomasse | 2,50 MW, 0,39 t/h de bois, environ 1 937 t par an |
| Sans la chaudière | 2,6 t/h au maximum |
| Bâtiment | hall de 56 × 24 × 10 m, chaufferie dehors |
| Électricité | 1 209 kW installés, 805 kW absorbés à 7 t/h |
| Prix des machines | 5,5 à 12,4 M€, estimation sans devis |

## Parcours de la matière

1. **Réception :** fosse, deux silos (24 h), silo tampon.
2. **Broyage :** 2 EcoPulser Twin (ondes de choc). Un seul suffit au débit. Finesse visée : 150 µm, à prouver.
3. **Mélange humide :** eau et amidon, avec les billes et les fines recyclées.
4. **Granulation :** 3 assiettes de 4,5 m. Les billes grossissent en roulant.
5. **Classement :** 70 % de billes bonnes ; les petites retournent aux assiettes, les grosses sont broyées.
6. **Séchage :** 184 m² de bande sur 5 étages, de 40 % à 8 %.
7. **Refroidissement** entre des plaques à eau ; l'eau chaude préchauffe l'air du sécheur. Puis tamis final.
8. **Enrobage à sec** de gomme guar et de zéolite.
9. **Conditionnement :** 2 lignes identiques, de la formeuse à la banderoleuse.
10. **Stockage et chargement automatiques** : 118 places, transstockeur, camion chargé d'un coup. Aucun chariot.

## À confirmer par l'essai sur assiette

> **Encadré.** Toute la ligne dépend de ces valeurs. Elles sont dans `essai.yaml` ; après l'essai, les corriger puis lancer `python build.py`.
>
> | Valeur | Aujourd'hui | Type | Source |
> |---|---:|---|---|
> | Densité en vrac des billes finies | 0,28 kg/L | étude | déduite de billes de pin de 452 kg/m³ (Yandapalli et Mani, 2014) et d'un vrac rempli à 62 % |
> | Humidité des billes à la sortie des assiettes | 40 % | hypothèse | à mesurer ; des essais sur compost travaillent entre 52 et 61 % |
> | Billes bonnes à la sortie des assiettes | 70 % | hypothèse | à mesurer ; les fabricants annoncent plus de 90 %, mais pour des engrais et une plage de tailles plus large |
> | Billes trop petites, renvoyées aux assiettes | 20 % | hypothèse | à mesurer |
> | Billes trop grosses, broyées puis renvoyées au mélangeur | 10 % | hypothèse | à mesurer |
> | Débit réel d'une assiette de 4,5 m (billes mouillées, tout-venant) | 5,5 t/h | catalogue | moitié d'un débit de catalogue d'environ 11 t/h pour des engrais, car le bois est plus léger |
> | Chaleur par kg d'eau évaporée, sans récupération | 1,25 kWh/kg | hypothèse | bilan d'air à 90 °C ; Swiss Combi annonce 0,75 à 1 kWh/kg pour ses sécheurs |
> | Finesse du broyage (taille moyenne) | 150 µm | étude | 135 µm donne les billes les plus solides, 225 µm reste bon (Yandapalli et Mani, 2014). Le fabricant de l'EcoPulser ne garantit pas cette finesse |
> | Énergie de broyage | 8,8 kWh/t | catalogue | fiche EcoPulser Twin : 88 kW pour 10 t/h, sur couche de surface de panneaux. Un broyeur à marteaux demandait 60 kWh/t (hypothèse) pour 150 µm |
> | Dose de liant, sur matière sèche | 2 % | hypothèse | déduite d'une solution à 5 % d'amidon, optimum de l'étude |
> | Concentration de la solution de liant | 5 % | étude | 5 % d'amidon de maïs, optimum de l'étude (Yandapalli et Mani, 2014) |
> | Liant de granulation | amidon | étude | l'étude utilise de l'amidon de maïs ; la gomme guar reste à essayer |
> | Eau évaporée par m² de bande et par heure | 20 kg/h/m² | hypothèse | à mesurer en séchant un lit de vraies billes |

## Ce qui limite la ligne

| Étape | Maximum (t/h) | Base du calcul |
|---|---:|---|
| Chaleur, sans la chaudière | (2,6) | 1,2 MW, valeur à confirmer |
| Conditionnement, une ligne arrêtée | (4,0) | 1 ligne sur 2 |
| Assiettes, une arrêtée | (5,1) | 2 assiettes |
| Sécheur, surface de bande | **7,0** | 184 m² |
| Mélangeur | 7,5 | débit demandé au fabricant |
| Enrobeuse et doseurs | 7,5 | débit demandé au fabricant |
| Crible des billes mouillées | 7,5 | débit demandé au fabricant |
| Échangeur à plaques | 7,6 | 826 m² de plaques, conduction à mesurer |
| Assiettes granulatrices | 7,7 | 3 × 5,5 t/h, à prouver par l'essai |
| Chaleur, cogénération et chaudière | 8,0 | 1,2 + 2,50 MW |
| Palettiseurs | 8,1 | 2 × 480 colis/h |
| Tamis final | 8,2 | 8,0 t/h entrants |
| Formeuses de boîtes | 8,4 | 2 × 25 boîtes/min de 2,8 kg |
| Doseuses | 8,4 | 2 × 25 boîtes/min de 2,8 kg |
| Mise en caisse | 8,4 | 2 × 500 colis/h |
| Broyeurs, un en panne | (9,5) | 1 × 10,0 t/h |
| Stockage automatique des palettes | 13,9 | 34 palettes/h, en entrée et en sortie |
| Banderoleuses | 16,1 | 2 × 20 palettes/h |
| Broyeurs, tous en marche | 19,0 | 2 × 10,0 t/h, débit de la fiche, finesse non garantie |

En gras : ce qui limite la ligne. Entre parenthèses : cas particulier, qui ne limite pas la marche normale.

**Maximum de la ligne : 7,0 t/h**, limité par : sécheur, surface de bande. Limite suivante : mélangeur, 7,5 t/h.

## Sécurité

Aspiration centrale et filtre extérieur avec évents, clapets anti-explosion, détection d'étincelles et extinction, zones ATEX, garde-corps, arrêts d'urgence, allées d'au moins 1 m. Le broyage fin rend la poussière plus explosive : l'étude ATEX est à refaire pour cette finesse.

## À régler avant tout achat

1. Essai sur assiette avec la vraie farine : humidité, densité, solidité et classement.
2. Essai de l'EcoPulser avec la vraie farine, à 19 % d'humidité : finesse obtenue et énergie.
3. Chiffres réels de la cogénération.
4. Essai de séchage sur un lit de billes mouillées.
5. Permis et émissions de la chaudière.
6. Étude ATEX par un spécialiste.
7. Devis des fabricants.
