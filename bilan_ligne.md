# Bilan de la ligne, étape par étape

Fichier généré par `python build.py` depuis `essai.yaml` et `config.yaml`. Ne pas le modifier à la main.

**S** : vient d'une source. **C** : calculé. **H** : hypothèse. Un débit calculé à partir d'hypothèses reste incertain.

## À savoir avant tout achat

> **Le sécheur dessiné est probablement trop petit.** La maquette suppose des billes à 40 % d'humidité à la sortie des assiettes. Les sources sur des matières proches donnent 52 à 58 %.
> À 55 %, la ligne dessinée ne ferait que **3,7 t/h**, limitée par : sécheur, surface de bande.
> Pour 5 t/h, il faudrait 256 m² de bande et 4,7 MW ; pour 7 t/h, 358 m² et 6,5 MW.
> Installé aujourd'hui : 187 m² et 3,7 MW. **La maquette n'a pas été changée :** c'est l'essai qui doit trancher.

## 1. Humidité et température, billes à 40 %

Mêmes valeurs à 5 et 7 t/h.

| Étape | Humidité | | Température | |
|---|---:|---|---:|---|
| Réception et silos amont | 19 % | H | 15 °C | H |
| Silo tampon | 19 % | H | 15 °C | H |
| Farine broyée | 19 % | H | 30 °C | C |
| Fines du tamis final, recyclées | 7 % | H | 30 °C | H |
| Grosses billes broyées, recyclées | 40 % | H | 28 °C | H |
| Sortie du mélangeur | 30 % | H | 35 °C | C |
| Sortie des assiettes, tout-venant | 40 % | H | 30 °C | H |
| Petites billes, retour aux assiettes | 40 % | H | 28 °C | H |
| Bonnes billes, entrée du sécheur | 40 % | H | 28 °C | H |
| Après le premier étage du sécheur | 35,4 % | C | 40 °C | H |
| Sortie du sécheur | 7 % | H | 58 °C | H |
| Sortie de l'échangeur à plaques | 7 % | H | 30 °C | H |
| Après le tamis final | 7 % | H | 30 °C | H |
| Produit enrobé, en boîtes | 8 % | C | 25 °C | H |

La température de la farine broyée est un maximum : l'air de l'EcoPulser en emporte une partie. L'humidité après le premier étage suppose la même évaporation à chaque étage.

## 2. Débits

| Étape | 5 t/h : t/h | m³/h | 7 t/h : t/h | m³/h |
|---|---:|---:|---:|---:|
| Réception et silos amont | 5,20 | 31,5 | 7,28 | 44,1 |
| Silo tampon | 5,20 | 31,5 | 7,28 | 44,1 |
| Farine broyée | 5,20 | 18,6 | 7,28 | 26,0 |
| Fines du tamis final, recyclées | 0,19 | 0,7 | 0,27 | 1,0 |
| Grosses billes broyées, recyclées | 1,06 | 3,0 | 1,49 | 4,2 |
| Sortie du mélangeur | 7,28 | 20,8 | 10,19 | 29,1 |
| Sortie des assiettes, tout-venant | 10,61 | 24,4 | 14,85 | 34,2 |
| Petites billes, retour aux assiettes | 2,12 | 4,9 | 2,97 | 6,8 |
| Bonnes billes, entrée du sécheur | 7,43 | 17,1 | 10,40 | 24,0 |
| Après le premier étage du sécheur | 6,90 | 17,1 | 9,66 | 24,0 |
| Sortie du sécheur | 4,79 | 17,1 | 6,71 | 24,0 |
| Sortie de l'échangeur à plaques | 4,79 | 17,1 | 6,71 | 24,0 |
| Après le tamis final | 4,60 | 16,4 | 6,44 | 23,0 |
| Produit enrobé, en boîtes | 5,00 | 17,9 | 7,00 | 25,0 |

Débits **C**. Densités : farine 165 kg/m³ (H), farine broyée 280 kg/m³ (S : 272 à 331 pour du pin broyé), mélange humide 350 kg/m³ (H), billes 280 kg/m³ (S).

## 3. Eau ajoutée et évaporée

| Étape | 5 t/h | 7 t/h | |
|---|---:|---:|---|
| Mélangeur : eau et solution de liant | + 761 L/h | + 1 066 L/h | C |
| Assiettes : eau et solution pulvérisées | + 1 213 L/h | + 1 698 L/h | C |
| Sécheur : eau évaporée | − 2 635 L/h | − 3 690 L/h | C |
| Enrobeuse : brouillard | + 50 L/h | + 70 L/h | C |

La solution de liant, à 5 %, compte pour 1 720 L/h à 5 t/h. Elle est comprise dans les deux premières lignes.

## 4. Chaleur

| | 5 t/h | 7 t/h | |
|---|---:|---:|---|
| Chaleur du séchage | 2 342 kW | 3 279 kW | C |
| Cuisson et eau tiède du liant | 90 kW | 126 kW | C |
| Reprise aux billes par l'échangeur à plaques | − 60 kW | − 83 kW | C |
| Fournie par la cogénération | 1 200 kW | 1 200 kW | C |
| Fournie par la chaudière | 1 232 kW | 2 205 kW | C |
| Bois brûlé | 395 kg/h | 719 kg/h | C |
| Air à travers les bandes | 150 560 m³/h | 210 784 m³/h | C |

0,90 kWh par kg d'eau évaporée, récupération comprise (**H**). Le gain de l'échangeur à plaques est déjà déduit de la chaleur du séchage. Bois brûlé : pour le séchage seulement.

## 5. Électricité absorbée

| Étape | Installée | 5 t/h | 7 t/h |
|---|---:|---:|---:|
| Réception et silos | 39 kW | 23 kW | 27 kW |
| Broyage | 176 kW | 53 kW | 64 kW |
| Mélange et liant | 51 kW | 30 kW | 36 kW |
| Assiettes et crible | 201 kW | 117 kW | 141 kW |
| Séchage, air et chaudière | 362 kW | 234 kW | 282 kW |
| Échangeur à plaques | 6 kW | 3 kW | 4 kW |
| Tamis final | 11 kW | 6 kW | 8 kW |
| Enrobage et big bags | 22 kW | 13 kW | 16 kW |
| Mise en boîtes | 28 kW | 16 kW | 20 kW |
| Mise en caisse | 15 kW | 9 kW | 10 kW |
| Palettisation et film | 30 kW | 17 kW | 21 kW |
| Convoyeurs, vis et élévateurs | 131 kW | 76 kW | 92 kW |
| Filtre et sécurité | 53 kW | 32 kW | 39 kW |
| Stockage, chargement, air comprimé, salle | 82 kW | 36 kW | 44 kW |
| Laboratoire | 3 kW | 2 kW | 2 kW |
| **Total** | **1 209 kW** | **667 kW** | **805 kW** |

Soit 133 kWh par tonne à 5 t/h et 115 à 7 t/h. **H** : 70 % de la puissance installée quand elle n'est pas calculée ; 40 % de la consommation est supposée fixe, le reste suit le débit.

## 6. Et si les billes sortent plus humides ?

L'eau ajoutée sur les assiettes doit ensuite être évaporée. C'est la valeur qui change le plus la ligne.

| Humidité des billes | Vides remplis d'eau | Eau évaporée à 5 t/h | Bande pour 5 / 7 t/h | Chaleur pour 5 / 7 t/h | Maximum des machines dessinées |
|---:|---:|---:|---:|---:|---|
| **40 %** | 38 % | 2,6 t/h | 132 / 184 m² | 2,4 / 3,4 MW | **7,1 t/h** (sécheur, surface de bande) |
| 45 % | 47 % | 3,3 t/h | 166 / 232 m² | 3,0 / 4,3 MW | 5,6 t/h (sécheur, surface de bande) |
| 50 % | 57 % | 4,1 t/h | 206 / 288 m² | 3,8 / 5,3 MW | 4,5 t/h (sécheur, surface de bande) |
| **55 %** | 70 % | 5,1 t/h | 256 / 358 m² | 4,7 / 6,5 MW | **3,7 t/h** (sécheur, surface de bande) |
| 60 % | 86 % | 6,3 t/h | 317 / 444 m² | 5,8 / 8,1 MW | 2,9 t/h (sécheur, surface de bande) |

En gras : l'hypothèse de la maquette (40 %) et le cas probable (55 %). Tout est **C**, à partir de 20 kg d'eau par heure et par m² (**H**).

### Machines dessinées, face au cas probable (55 %)

| Machine | Nécessaire à 5 t/h | Nécessaire à 7 t/h | Dessiné | Verdict |
|---|---:|---:|---:|---|
| Mélangeur | 9,3 t/h | 13,0 t/h | 10,9 t/h | trop petit au-dessus de 5 t/h |
| Assiettes | 14,1 t/h | 19,8 t/h | 16,5 t/h | trop petit au-dessus de 5 t/h |
| Eau pulvérisée sur les assiettes | 2,1 t/h | 2,9 t/h | 1,8 t/h | **trop petit dès 5 t/h** |
| Crible des billes mouillées | 14,1 t/h | 19,8 t/h | 15,9 t/h | trop petit au-dessus de 5 t/h |
| Bande du sécheur | 256 m² | 358 m² | 187 m² | **trop petit dès 5 t/h** |
| Air du sécheur | 292 milliers de m³/h | 409 milliers de m³/h | 211 milliers de m³/h | **trop petit dès 5 t/h** |
| Chaleur | 4,7 MW | 6,5 MW | 3,7 MW | **trop petit dès 5 t/h** |

### Chaque étape, si les billes sont à 55 %

Ce qu'il faudrait faire passer dans des machines assez grandes (**C**).

| Étape | Humidité | 5 t/h : t/h | m³/h | 7 t/h : t/h | m³/h |
|---|---:|---:|---:|---:|---:|
| Réception et silos amont | 19 % | 5,20 | 31,5 | 7,28 | 44,1 |
| Silo tampon | 19 % | 5,20 | 31,5 | 7,28 | 44,1 |
| Farine broyée | 19 % | 5,20 | 18,6 | 7,28 | 26,0 |
| Fines du tamis final, recyclées | 7 % | 0,19 | 0,7 | 0,27 | 1,0 |
| Grosses billes broyées, recyclées | 55 % | 1,41 | 4,0 | 1,98 | 5,7 |
| Sortie du mélangeur | 45 % | 9,26 | 26,5 | 12,96 | 37,0 |
| Sortie des assiettes, tout-venant | 55 % | 14,15 | 24,4 | 19,81 | 34,2 |
| Petites billes, retour aux assiettes | 55 % | 2,83 | 4,9 | 3,96 | 6,8 |
| Bonnes billes, entrée du sécheur | 55 % | 9,90 | 17,1 | 13,86 | 24,0 |
| Après le premier étage du sécheur | 50 % | 8,88 | 17,1 | 12,43 | 24,0 |
| Sortie du sécheur | 7 % | 4,79 | 17,1 | 6,71 | 24,0 |
| Sortie de l'échangeur à plaques | 7 % | 4,79 | 17,1 | 6,71 | 24,0 |
| Après le tamis final | 7 % | 4,60 | 16,4 | 6,44 | 23,0 |
| Produit enrobé, en boîtes | 8 % | 5,00 | 17,9 | 7,00 | 25,0 |

La réserve prévue pour une chaudière de 6 MW couvrirait la chaleur. Ce qui manque, c'est la bande du sécheur et son air.

### Trois réponses possibles

1. **Garder le sécheur et accepter moins de débit** : environ 3,7 t/h à 55 %.
2. **Agrandir le séchage** : environ 1,4 fois la surface actuelle pour 5 t/h, 1,9 fois pour 7 t/h. Il faudrait revoir le hall.
3. **Mouiller moins** : farine un peu plus grosse, liant plus concentré, mélange préparé plus sec. Seul l'essai dira si les billes se forment encore.

Ne pas commander le sécheur avant la fin de l'essai sur assiette et du test de séchage.
