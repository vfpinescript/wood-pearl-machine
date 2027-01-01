# Plan d'essais

Fichier généré par `python build.py`. La même fiche existe pour un tableur : `fiche_essais.csv`.

**But :** remplacer les hypothèses de `essai.yaml` par des mesures. Après les essais, on recopie les valeurs, on lance `python build.py`, et toute la ligne se recalcule.

## En bref

- **26 essais sur assiette**, 9 de séchage et 10 d'enrobage, après un essai de broyage.
- **Farine à prévoir :** environ 2,2 t, broyée en une seule fois pour que tous les essais soient comparables (**H** : 40 kg par essai, 250 kg pour chaque essai long).
- **La question qui décide :** à quelle humidité les billes se forment-elles ? Au-dessus de 48 %, le sécheur dessiné ne tient plus 5 t/h (**C**).

## Ordre des essais

| Étape | Où | Essais | Réponse attendue |
|---|---|---:|---|
| 0. Broyage | fabricant de l'EcoPulser | 3 | finesse et énergie, sur la vraie farine à 19 % |
| A. Chercher l'eau | fabricant d'assiettes | 6 | l'humidité W où les billes se forment |
| B. Régler l'assiette | fabricant d'assiettes | 11 | effet de l'eau, de l'inclinaison, de la vitesse et du liant |
| C. Comparer les matières | fabricant d'assiettes | 6 | maïs, guar, lin, farine plus grosse, petites billes |
| F. Confirmer | fabricant d'assiettes | 3 | régime stable pendant 2 h, avec recyclage |
| D. Sécher | fabricant de sécheurs | 9 | eau évaporée par m², fentes |
| E. Enrober | laboratoire | 10 | mottes, poudre perdue, odeur |
| G. Faire tester par des chats | foyers ou refuge, avec un vétérinaire | 1 | billes de 7 à 8 mm contre 3 à 5 mm |

Les essais C partent de la recette du centre de la série B. Une matière est changée à la fois.

## 0. Broyage

Trois débits : 50, 75 et 100 % de la fiche. Mesurer la taille (D10, D50, D90), l'énergie en kWh/t, la température et l'humidité de sortie, le débit d'air. Demander aussi un test d'explosion sur la poussière obtenue (Kst, Pmax, énergie d'inflammation).

## A, B, C et F. Assiette

- **Assiette d'essai :** 1 m de diamètre ou plus. Garder le même angle, et le même % de vitesse critique. Repères à 48° : 65 % font 24 tr/min pour 1 m, et 11,2 tr/min pour 4,5 m (**C**).
- **Rebord :** même rapport au diamètre que la grande assiette, soit 156 mm pour 1 m (**C**).
- **W** est la meilleure humidité trouvée dans la série A. Si rien ne se forme à 65 %, arrêter et revoir la farine ou le liant.
- **Avant de mesurer,** attendre trois temps de séjour, soit environ 30 min de marche stable.
- **Série B :** 8 essais croisés et 3 essais identiques. Ces trois-là montrent la dispersion normale : un effet plus petit que cette dispersion ne compte pas. L'ordre est tiré au sort ; ne pas le changer.
- Ce plan montre l'effet de chaque réglage seul. Les effets combinés de deux réglages se confondent par paires : les vérifier avec les essais F.

| Essai | Humidité | Inclinaison | Vitesse | Liant | Matière |
|---|---|---|---|---|---|
| A1 | 40 % | 48° | 65 % | 2 % d'amidon | bois seul |
| A2 | 45 % | 48° | 65 % | 2 % d'amidon | bois seul |
| A3 | 50 % | 48° | 65 % | 2 % d'amidon | bois seul |
| A4 | 55 % | 48° | 65 % | 2 % d'amidon | bois seul |
| A5 | 60 % | 48° | 65 % | 2 % d'amidon | bois seul |
| A6 | 65 % | 48° | 65 % | 2 % d'amidon | bois seul |
| B1 | W | 48° | 65 % | 2 % d'amidon | bois seul |
| B2 | W + 4 points | 51° | 55 % | 1 % d'amidon | bois seul |
| B3 | W + 4 points | 51° | 75 % | 3 % d'amidon | bois seul |
| B4 | W − 4 points | 51° | 55 % | 3 % d'amidon | bois seul |
| B5 | W + 4 points | 45° | 55 % | 3 % d'amidon | bois seul |
| B6 | W | 48° | 65 % | 2 % d'amidon | bois seul |
| B7 | W − 4 points | 45° | 55 % | 1 % d'amidon | bois seul |
| B8 | W − 4 points | 51° | 75 % | 1 % d'amidon | bois seul |
| B9 | W − 4 points | 45° | 75 % | 3 % d'amidon | bois seul |
| B10 | W + 4 points | 45° | 75 % | 1 % d'amidon | bois seul |
| B11 | W | 48° | 65 % | 2 % d'amidon | bois seul |
| C1 | W | 48° | 65 % | 2,7 % de farine de maïs | bois seul |
| C2 | W | 48° | 65 % | 1 % de gomme guar, solution à 1 % | bois seul |
| C3 | W | 48° | 65 % | 2 % d'amidon | bois et 10 % d'anas de lin |
| C4 | W | 48° | 65 % | 2 % d'amidon | bois et 20 % d'anas de lin |
| C5 | W | 48° | 65 % | 2 % d'amidon | farine à 225 µm |
| C6 | W | 48° | 65 % | 2 % d'amidon | billes de 3 à 5 mm |
| F1 | W | 48° | 65 % | 2 % d'amidon | meilleur réglage, 2 h de marche avec recyclage |
| F2 | W | 48° | 65 % | 2 % d'amidon | meilleur réglage, 2 h de marche avec recyclage |
| F3 | W | 48° | 65 % | 2 % d'amidon | meilleur réglage, 2 h de marche avec recyclage |

### À mesurer à chaque essai

| Mesure | Méthode |
|---|---|
| Humidité des billes, % | 3 échantillons de 50 g, étuve à 105 °C, 24 h |
| Part de bonnes, petites et grosses billes, % | tamis de 6,5 et 8,5 mm, sur 2 kg |
| Masse dans l'assiette, kg | assiette arrêtée, vidée et pesée |
| Débit, kg/h | sortie pesée pendant 10 min, une fois le régime stable |
| Densité en vrac, kg/L | récipient de 10 L, rempli sans tasser, arasé ; billes séchées |
| Chute des billes mouillées | 10 billes lâchées de 50 cm jusqu'à la casse ; noter le nombre de chutes |
| Écrasement des billes sèches, N | 30 billes, une par une, entre deux plaques |

## D. Séchage

Billes du meilleur réglage, transportées en bacs fermés et séchées le jour même. Air à travers le lit, peser toutes les 5 min jusqu'à 7 % d'humidité.

| Essai | Air, 10 premières minutes | Air ensuite | Épaisseur du lit |
|---|---:|---:|---:|
| D1 | 60 °C | 90 °C | 60 mm |
| D2 | 75 °C | 90 °C | 120 mm |
| D3 | 75 °C | 110 °C | 120 mm |
| D4 | 60 °C | 110 °C | 60 mm |
| D5 | 60 °C | 90 °C | 90 mm |
| D6 | 60 °C | 90 °C | 120 mm |
| D7 | 75 °C | 110 °C | 60 mm |
| D8 | 75 °C | 90 °C | 60 mm |
| D9 | 60 °C | 110 °C | 120 mm |

L'essai D5 est le réglage de la maquette. La valeur à retenir pour `evaporation_kg_h_m2` : eau perdue ÷ surface ÷ temps total. La maquette suppose 20.

## E. Enrobage et propriétés du produit

Lots de 2 kg de billes séchées, dans un petit tambour, 4 min.

| Essai | Guar | Zéolite | Fixation |
|---|---:|---:|---|
| E1 | 0 % | 3 % | 1 % d'eau |
| E2 | 2 % | 3 % | 1 % d'eau |
| E3 | 3 % | 3 % | 1 % d'eau |
| E4 | 4 % | 3 % | 1 % d'eau |
| E5 | 6 % | 3 % | 1 % d'eau |
| E6 | 4 % | 0 % | 1 % d'eau |
| E7 | 4 % | 6 % | 1 % d'eau |
| E8 | 4 % | 3 % | 2 % d'eau |
| E9 | 4 % | 3 % | 0,5 % d'eau |
| E10 | 4 % | 3 % | 2 % d'huile de colza alimentaire |

Refaire E4 avec les billes de 3 à 5 mm de l'essai C6 : c'est la comparaison la plus importante pour les mottes. E10 (huile) demande d'abord l'avis d'un conseil en brevets.

| Propriété | Méthode | Cible |
|---|---|---:|
| Absorption d'eau | immersion puis égouttage, esprit de la norme NF V 19-002 | ≥ 1,8 mL/g |
| Solidité des mottes après 1 h | 25 mL d'eau salée à 0,9 % ; chute de 25 cm sur un tamis de 19 mm ; masse restante | ≥ 95 % |
| Solidité des mottes après 24 h | même méthode, motte laissée 24 h dans la litière | ≥ 90 % |
| Liquide qui atteint le fond du bac | papier pesé sous 7 cm de litière, 25 mL versés | ≤ 10 % |
| Force d'écrasement d'une bille sèche | 30 billes écrasées une par une entre deux plaques | ≥ 20 N |
| Billes intactes après brassage | 500 g, 10 min à 50 tr/min en caisson tournant | ≥ 95 % |
| Poussière dégagée au versement | versement dans une colonne de 50 cm, poussière aspirée et pesée sur un filtre | ≤ 0,01 % |
| Ammoniac au-dessus de la litière, avec de l'urine vieillie | flacon fermé de 500 mL, 4 h, tube détecteur d'ammoniac | ≤ 16 ppm |

Comparer chaque fois avec deux litières du commerce : une argile agglomérante et un granulé de bois. Cinq mesures par lot pour les mottes.

## G. Essai avec des chats

Seulement après les tests de laboratoire. Au moins 20 chats, deux bacs identiques, 14 jours, côtés échangés à mi-parcours. Compter les passages et peser l'urine. Ne jamais supprimer la litière habituelle : un chat qui se retient peut tomber malade. Protocole à valider par un vétérinaire.

## Décider

| Résultat | Décision |
|---|---|
| Billes formées sous 48 % d'humidité | garder le sécheur dessiné |
| Billes formées entre 48 et 60 % | agrandir le séchage ou accepter moins de débit : voir `bilan_ligne.md` |
| Rien de solide sous 65 % | revoir la finesse, puis le liant ; sinon abandonner l'assiette |
| Moins de 55 % de bonnes billes dans les essais F | assiettes et crible trop petits : refaire les bilans |
| Mottes à moins de 90 % après 24 h avec 4 % de guar | essayer 6 %, puis les billes de 3 à 5 mm |
| Liquide au fond du bac au-dessus de 10 % | passer aux petites billes |
| Aucun effet de la zéolite entre E4, E6 et E7 | l'enlever de la recette |

## Fiche à remplir : essais

| Essai | Humidité mesurée | Petites | Bonnes | Grosses | Masse (kg) | Débit (kg/h) | Densité (kg/L) | Écrasement (N) |
|---|---|---|---|---|---|---|---|---|
| A1 | | | | | | | | |
| A2 | | | | | | | | |
| A3 | | | | | | | | |
| A4 | | | | | | | | |
| A5 | | | | | | | | |
| A6 | | | | | | | | |
| B1 | | | | | | | | |
| B2 | | | | | | | | |
| B3 | | | | | | | | |
| B4 | | | | | | | | |
| B5 | | | | | | | | |
| B6 | | | | | | | | |
| B7 | | | | | | | | |
| B8 | | | | | | | | |
| B9 | | | | | | | | |
| B10 | | | | | | | | |
| B11 | | | | | | | | |
| C1 | | | | | | | | |
| C2 | | | | | | | | |
| C3 | | | | | | | | |
| C4 | | | | | | | | |
| C5 | | | | | | | | |
| C6 | | | | | | | | |
| F1 | | | | | | | | |
| F2 | | | | | | | | |
| F3 | | | | | | | | |

| Essai | Durée (min) | Eau évaporée (kg/h/m²) | Écart haut-bas | Billes intactes | Écrasement (N) |
|---|---|---|---|---|---|
| D1 | | | | | |
| D2 | | | | | |
| D3 | | | | | |
| D4 | | | | | |
| D5 | | | | | |
| D6 | | | | | |
| D7 | | | | | |
| D8 | | | | | |
| D9 | | | | | |

| Essai | Poudre tombée | Motte 1 h | Motte 24 h | Liquide au fond | Absorption | Poussière | Ammoniac |
|---|---|---|---|---|---|---|---|
| E1 | | | | | | | |
| E2 | | | | | | | |
| E3 | | | | | | | |
| E4 | | | | | | | |
| E5 | | | | | | | |
| E6 | | | | | | | |
| E7 | | | | | | | |
| E8 | | | | | | | |
| E9 | | | | | | | |
| E10 | | | | | | | |

## Fiche à remplir : valeurs pour `essai.yaml`

Une ligne par valeur du fichier, dans le même ordre. Écrire ensuite `type: essai`.

| Ligne | Ce que c'est | Aujourd'hui | Comment mesurer | Mesuré |
|---|---|---:|---|---|
| `liant` | Liant de granulation (amidon, farine_mais ou guar) | amidon | essais C1 et C2 | |
| `dosage_liant` | Dose de liant, sur matière sèche | 2 % | masse de liant sec sur masse de farine sèche | |
| `concentration_solution` | Concentration de la solution de liant | 5 % | pesée de l'amidon et de l'eau | |
| `guar` | Gomme guar, en enrobage à sec | 4 % | essais E1 à E5, solidité des mottes | |
| `zeolite` | Zéolite (clinoptilolite), en enrobage à sec | 3 % | essais E4, E6 et E7, ammoniac | |
| `brumisation_eau` | Eau pulvérisée dans l'enrobeuse pour fixer la poudre | 1 % | essais E4, E8 et E9, poudre tombée au tamis | |
| `part_anas_lin` | Anas de lin, part de la matière première | 0 % | essais C3 et C4 | |
| `densite_vrac_kg_l` | Densité en vrac des billes finies | 0,28 kg/L | récipient de 10 L rempli, arasé et pesé, 5 fois | |
| `humidite_billes_mouillees` | Humidité des billes à la sortie des assiettes, utilisée pour dimensionner la maquette | 40 % | étuve à 105 °C pendant 24 h, 3 échantillons par essai | |
| `humidite_probable` | Humidité probable des billes, utilisée pour le deuxième cas de bilan_ligne.md | 55 % | même mesure ; mettre ici la valeur la plus haute relevée | |
| `part_bonnes` | Billes bonnes à la sortie des assiettes | 70 % | tamis de 6,5 et 8,5 mm, masse de chaque part | |
| `part_petites` | Billes trop petites, renvoyées aux assiettes | 20 % | même mesure ; le total des trois parts doit faire 100 % | |
| `part_grosses` | Billes trop grosses, broyées puis renvoyées au mélangeur | 10 % | même mesure | |
| `capacite_assiette_t_h` | Débit réel d'une assiette de 4,5 m (billes mouillées, tout-venant) | 5,5 t/h | débit de l'assiette d'essai, multiplié par le rapport des surfaces | |
| `humidite_melange` | Humidité à la sortie du mélangeur | 30 % | étuve ou humidimètre en ligne | |
| `assiette_inclinaison_deg` | Inclinaison des assiettes | 48 ° | rapporteur sur l'assiette, au meilleur essai | |
| `assiette_vitesse_tr_min` | Vitesse des assiettes | 11 tr/min | compte-tours ; convertir en % de la vitesse critique, puis pour 4,5 m | |
| `assiette_remplissage` | Part du volume de l'assiette occupée par les billes | 12 % | masse de billes dans l'assiette arrêtée | |
| `finesse_broyage_um` | Finesse du broyage (taille moyenne) | 150 µm | tamisage ou granulomètre laser, D10, D50 et D90 | |
| `energie_broyage_kwh_t` | Énergie de broyage | 8,8 kWh/t | compteur électrique et masse broyée | |
| `kwh_par_kg_eau` | Chaleur par kg d'eau évaporée, sans récupération | 1,25 kWh/kg | débit et températures de l'air, masse d'eau perdue | |
| `evaporation_kg_h_m2` | Eau évaporée par m² de bande et par heure | 20 kg/h/m² | perte de masse du lit, divisée par le temps et la surface | |
| `humidite_sortie_secheur` | Humidité des billes à la sortie du sécheur | 7 % | étuve à 105 °C | |
| `temperature_croutage` | Air du premier étage du sécheur | 60 °C | essais D ; fentes et poussière après séchage | |
| `couche_sechage_mm` | Épaisseur des billes sur les étages 2 à 5 | 90 mm | essais D ; écart d'humidité entre le haut et le bas du lit | |
| `prix_bois_eur_t` | Farine de bois à 19 % d'humidité | 120 €/t | devis ou prix interne de Delhez Bois | |
| `prix_anas_eur_t` | Anas de lin en vrac | 250 €/t | devis d'un teilleur | |
| `prix_amidon_eur_kg` | Amidon de maïs natif | 0,65 €/kg | devis | |
| `prix_farine_mais_eur_kg` | Farine de maïs | 0,45 €/kg | devis | |
| `prix_guar_eur_kg` | Gomme guar alimentaire | 2,1 €/kg | devis, avec un contrat d'un an | |
| `prix_zeolite_eur_kg` | Clinoptilolite, qualité aliment pour animaux | 0,4 €/kg | devis | |
| `prix_bois_energie_eur_t` | Chutes de bois pour la chaudière | 95 €/t | prix interne | |
| `prix_electricite_eur_kwh` | Électricité | 0,12 €/kWh | facture | |
| `proprietes: absorption_ml_g: mesure` | Absorption d'eau | – | immersion puis égouttage, esprit de la norme NF V 19-002 | |
| `proprietes: mottes_1h: mesure` | Solidité des mottes après 1 h | – | 25 mL d'eau salée à 0,9 % ; chute de 25 cm sur un tamis de 19 mm ; masse restante | |
| `proprietes: mottes_24h: mesure` | Solidité des mottes après 24 h | – | même méthode, motte laissée 24 h dans la litière | |
| `proprietes: mouille_fond: mesure` | Liquide qui atteint le fond du bac | – | papier pesé sous 7 cm de litière, 25 mL versés | |
| `proprietes: ecrasement_n: mesure` | Force d'écrasement d'une bille sèche | – | 30 billes écrasées une par une entre deux plaques | |
| `proprietes: durabilite: mesure` | Billes intactes après brassage | – | 500 g, 10 min à 50 tr/min en caisson tournant | |
| `proprietes: poussiere: mesure` | Poussière dégagée au versement | – | versement dans une colonne de 50 cm, poussière aspirée et pesée sur un filtre | |
| `proprietes: ammoniac_ppm: mesure` | Ammoniac au-dessus de la litière, avec de l'urine vieillie | – | flacon fermé de 500 mL, 4 h, tube détecteur d'ammoniac | |

Dans le fichier, les pourcentages s'écrivent en part de 1 : 0.55 pour 55 %.
