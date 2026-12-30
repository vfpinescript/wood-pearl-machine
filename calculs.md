# Bilan matière et énergie

Fichier généré par `python calculs.py` depuis `config.yaml`. Ne pas le modifier à la main.

Régime nominal : 5 t/h. Capacité mécanique : 6 t/h. À 5 t/h, il faut 5 000 h de marche par an pour 25 000 t.

- **Variante a** : presses à rouleaux, sans réhumidification.
- **Variante b** : extrusion et sphéronisation, pâte à 35 % d'humidité.

## Bilan matière (t/h)

| Flux | a, 5 t/h | a, 6 t/h | b, 5 t/h | b, 6 t/h |
|---|---:|---:|---:|---:|
| Farine livrée | 5,37 | 6,44 | 5,37 | 6,44 |
| Pertes | 0,027 | 0,032 | 0,027 | 0,032 |
| Fines recyclées du tamis | 0,41 | 0,49 | 0,41 | 0,49 |
| Bavures recyclées des presses | 0,64 | 0,77 | 0,000 | 0,000 |
| Eau ajoutée | 0,000 | 0,000 | 1,48 | 1,78 |
| Entrée formation des billes | 6,39 | 7,66 | 7,23 | 8,68 |
| Entrée sécheur | 5,75 | 6,90 | 7,23 | 8,68 |
| **Eau évaporée** | 0,64 | 0,77 | 2,12 | 2,55 |
| Sortie sécheur | 5,11 | 6,13 | 5,11 | 6,13 |
| Billes conformes | 4,70 | 5,64 | 4,70 | 5,64 |
| Gomme guar | 0,100 | 0,120 | 0,100 | 0,120 |
| Zéolite | 0,150 | 0,180 | 0,150 | 0,180 |
| Eau de brumisation | 0,050 | 0,060 | 0,050 | 0,060 |
| **Produit fini** | 5,00 | 6,00 | 5,00 | 6,00 |
| Humidité à l'entrée du sécheur | 18,2 % | 18,2 % | 35,0 % | 35,0 % |

Contrôle à 5 t/h, variante a : farine − pertes − eau évaporée + enrobage + brumisation = 5,000 t/h.

## Emballage

| | 5 t/h | 6 t/h |
|---|---:|---:|
| Boîtes par minute | 16,7 | 20,0 |
| Colis par heure | 333 | 400 |
| Palettes par heure | 6,4 | 7,7 |

Réserves, au débit nominal :

- Boîtes à plat : 10 palettes de 2 000 boîtes, soit 20 h.
- Gomme guar : un big bag de 500 kg dure 5,0 h. Zéolite : un big bag de 1 000 kg dure 6,7 h.

**Volume de la boîte : suffisant, mais sans marge.** 400 × 200 × 131 mm font 10,5 L à l'extérieur et 10,01 L à l'intérieur avec un carton de 1,5 mm, soit 5,01 kg à 0,50 kg/L. Avec un carton de 3 mm, il faudrait 137 mm de haut. Fixer la hauteur finale après avoir choisi le carton et mesuré la densité des billes.

## Séchage

| | a, 5 t/h | a, 6 t/h | b, 5 t/h | b, 6 t/h |
|---|---:|---:|---:|---:|
| Puissance thermique (MW) | 0,80 | 0,96 | 2,65 | 3,18 |
| Part de la cogénération (1,2 MW) | 66 % | 80 % | 221 % | 265 % |
| Air chaud (m³/h) | 38 991 | 46 790 | 129 635 | 155 562 |
| Surface de bande nécessaire (m²) | 32 | 38 | 106 | 127 |

Sécheur modélisé : 45,0 m², pour 38 m² nécessaires en variante a. Hypothèse : 1,25 kWh par kg d'eau et air à 90 °C.

- Variante a : la chaleur permet 7,5 t/h de produit, la bande 7,1 t/h. Limite réelle : **7,1 t/h**.
- Variante b : la chaleur permet 2,3 t/h de produit, la bande 2,1 t/h. Limite réelle : **2,1 t/h**.

> **La variante b n'atteint pas 5 t/h avec cette installation.** Il faudrait environ 2,7 MW de chaleur et 106 m² de bande.

## Ce qui limite la ligne (variante a)

Débit maximal de produit fini permis par chaque étape.

| Étape | Maximum (t/h) | Base du calcul |
|---|---:|---|
| Broyeurs, un en panne | 5,6 | 3 × 2 t/h, sans broyeur de secours |
| Mélangeur | **6,0** | débit demandé au fabricant |
| Refroidisseur | **6,0** | débit demandé au fabricant |
| Enrobeuse et doseurs | **6,0** | débit demandé au fabricant |
| Presses, puissance | 6,9 | 2 × 132 kW, non prouvé sans essai |
| Sécheur, surface de bande | 7,1 | 45,0 m² |
| Regroupeuse | 7,2 | 480 colis/h |
| Palettiseur | 7,2 | 480 colis/h, soit 9,2 palettes/h |
| Broyeurs | 7,5 | 4 × 2 t/h, tous en marche |
| Broyeurs, un en panne, avec le secours | 7,5 | si le 5e broyeur est installé |
| Formeuse de boîtes | 7,5 | 25 boîtes/min de 5,0 kg |
| Doseuse | 7,5 | 25 boîtes/min de 5,0 kg |
| Sécheur, chaleur de la cogénération | 7,5 | 1,2 MW, valeur à confirmer |
| Tamis | 7,8 | 8,0 t/h entrants |
| Presses, puissance, avec la 3e | 10,3 | si la 3e presse est installée, non prouvé sans essai |
| Banderoleuse | 15,6 | 20 palettes/h |

**Maximum de la ligne : 6,0 t/h**, limité par : mélangeur, refroidisseur, enrobeuse et doseurs. Limite suivante : presses, puissance, 6,9 t/h.
Les vis, élévateurs et bandes ne sont pas dans ce tableau : leur débit doit être vérifié par le fabricant.

## Dimensionnement

- Broyeurs : 4 unités de 2 t/h pour 6,44 t/h de farine.
- Presses : 2 unités, 9 559 billes par seconde au total, rouleaux à 21 tr/min (0,71 m/s).
- Densité visée d'une bille : 0,81, contre 0,17 pour la farine en vrac.
- Sphéroniseurs (variante b) : 5 disques de 1200 mm.
- Séjour dans le sécheur : environ 29 min, à confirmer par essai.
- Stockage amont : 129 t, soit 780 m³ pour 24 h. Livraisons : environ 9 camions de 90 m³ par jour.
- Silo tampon : 50 m³, soit 1,5 h d'autonomie.
- Aspiration : 32 000 m³/h, 320 m² de filtre, ventilateur de 45 kW.
- Étincelles à l'entrée du filtre : 6,4 m entre détection et injection. À 20 m/s, il en faut au moins 6,0 pour un temps de réaction de 300 ms.

## Électricité (variante a)

| Machine | Quantité | Installée (kW) | Absorbée (kW) |
|---|---:|---:|---:|
| Fosse de réception des camions | 1 | 7,5 | 5,2 |
| Stockage amont de farine (24 h) | 1 | 22,0 | 15,4 |
| Silo tampon et vis d'extraction | 1 | 9,5 | 6,6 |
| Broyeur-calibreur | 4 | 184,4 | 72,0 |
| Mélangeur-doseur | 1 | 24,2 | 16,9 |
| Presse à rouleaux (variante a) | 2 | 300,0 | 245,9 |
| Sécheur à bande | 1 | 64,5 | 51,0 |
| Refroidisseur à contre-courant | 1 | 13,2 | 9,2 |
| Tamis vibrant | 1 | 9,0 | 6,3 |
| Enrobeuse à tambour | 1 | 11,3 | 7,9 |
| Stockage et vidange des big bags | 1 | 7,4 | 5,2 |
| Formeuse de boîtes | 1 | 3,5 | 2,4 |
| Remplissage des boîtes | 1 | 10,5 | 7,3 |
| Regroupeuse | 1 | 5,5 | 3,8 |
| Palettiseur à portique | 1 | 12,0 | 8,4 |
| Banderoleuse | 1 | 3,0 | 2,1 |
| Laboratoire de contrôle qualité | 1 | 3,0 | 2,1 |
| Armoires électriques et compresseur | 1 | 22,0 | 15,4 |
| Groupe d'extinction et centrale | 1 | 5,5 | 0,4 |
| Filtre à manches et ventilateur | 1 | 46,9 | 38,2 |
| Convoyeurs, vis et élévateurs | 30 | 98,0 | 68,6 |
| **Total** | | **863** | **591** |

Consommation : environ 98 kWh par tonne à 6 t/h. La puissance absorbée est une estimation (70 % de la puissance installée quand elle n'est pas calculée).

## Limites

Bilan simplifié, à l'équilibre, sans pertes thermiques détaillées ni courbe de séchage. Les ratios viennent de `config.yaml` et sont des hypothèses à valider par essai ou par un fournisseur.
