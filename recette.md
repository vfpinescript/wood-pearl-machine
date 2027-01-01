# Recette de Wood Pearl

Fichier généré par `python build.py` depuis `essai.yaml`. Ne pas le modifier à la main.

Chaque chiffre est marqué **S** (vient d'une source), **C** (calculé) ou **H** (hypothèse). Les numéros entre crochets renvoient aux sources, en bas de page.

## En bref

- **Recette en service : recette retenue.** Farine de bois, 2 % de liant (amidon de maïs), 4 % de gomme guar et 3 % de zéolite.
- **Coût des ingrédients :** environ 232 €/t de produit fini, soit 0,65 € par boîte de 10 L. La gomme guar en fait 36 %.
- **Point le plus risqué :** des billes de 7,5 mm laissent de grands vides. L'urine peut descendre au fond du bac avant que la guar ne gonfle. Aucune source ne montre de bonnes mottes avec des billes aussi grosses.
- **Rien n'est encore mesuré sur de vraies billes Wood Pearl.** Les essais sont dans `plan_essais.md`.

## 1. Ce que disent les sources

### Litières végétales qui agglomèrent

- **La guar est l'agglomérant le plus courant.** Les doses publiées vont de 1 à 8 % en enrobage : 2 à 4 % préférés [[7]](https://patents.justia.com/patent/6662749), 3,98 % dans une formule standard [[5]](https://patents.justia.com/patent/20190274274), 3 à 8 % [[4]](https://patents.google.com/patent/US11134653B2/en). **S**
- **Dans la masse, il en faut plus :** 10 à 15 % de guar seule, d'après un brevet sur des fibres de bois [[6]](https://patents.google.com/patent/US7124710B2/en). D'où notre choix de l'enrobage. **S**
- **Tofu, pois et maïs :** la guar est mélangée dans la masse, jusqu'à 10 %, avec beaucoup d'amidon [[10]](https://patents.google.com/patent/CN111512976A/en) [[11]](https://patents.google.com/patent/CN116171868A/en). **S**
- **Un peu d'huile aide la poudre à tenir.** Dans un brevet, 3,3 % d'huile minérale divisent la poussière par deux (0,007 % contre 0,016 %) [[5]](https://patents.justia.com/patent/20190274274). Nous commençons par de l'eau, plus simple et sûre si le chat l'avale. **S**
- **La guar fine gonfle plus vite** [[14]](https://doi.org/10.1016/j.carbpol.2005.11.032). Elle absorbe environ 12 à 15 fois son poids d'eau [[15]](https://pubmed.ncbi.nlm.nih.gov/28801094). **S**

### Zéolite contre l'ammoniac

- Elle capte l'ammonium dans l'eau : 87 à 98 %, avec des grains de 0,25 à 0,5 mm comme de 2 à 2,8 mm [[17]](https://rsnz.onlinelibrary.wiley.com/doi/10.1080/00288233.1998.9513328). **S**
- Dans une litière de volaille, l'effet est plus faible : 8 % de zéolite réduisent l'ammoniac de 20 %, 11 % de 33 % [[18]](https://pmc.ncbi.nlm.nih.gov/articles/PMC11577238). **S**
- Un fournisseur conseille 5 à 10 % dans une litière pour chat [[20]](https://kmizeolite.net/en/applications/home-pet/cat-litter-additive). C'est un argument de vente. **S**
- L'odeur typique de l'urine de chat vient surtout d'un composé soufré, pas de l'ammoniac [[19]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10812172). La zéolite n'y suffit pas. **S**
- **Notre avis :** à 3 %, l'effet sera modeste. Le premier moyen contre l'odeur reste une motte solide, enlevée chaque jour. Si les essais ne montrent rien, il faut enlever la zéolite plutôt que payer pour un argument vide. **H**

### Granulation de farine de bois sur assiette

- **Farine :** 135 µm donne les billes les plus denses et les plus solides ; la conclusion retient 225 µm et 5 % d'amidon [[1]](https://doi.org/10.13031/trans.57.10421). **S**
- **Liant :** solution d'amidon de 2,5 à 7,5 %, la meilleure à 5 % [[1]](https://doi.org/10.13031/trans.57.10421). **S**
- **Rendement au laboratoire :** 66 à 90 %, assiette à 45° et 50 tr/min [[1]](https://doi.org/10.13031/trans.57.10421). **S**
- **Cuisson de l'amidon de maïs :** il gonfle entre 64 et 77 °C, et ses grains ne disparaissent tous qu'à 95 °C [[16]](https://pmc.ncbi.nlm.nih.gov/articles/PMC5813053). L'étude sur le pin préparait sa solution à 60 °C. Nous conseillons 95 °C, puis un maintien à 60 °C. **S**
- **Humidité des billes :** la valeur de l'étude est dans un tableau payant, que nous n'avons pas lu. Sur du compost, il faut 52 à 58 % [[2]](https://doi.org/10.1016/j.powtec.2019.05.074). Sur du minerai de fer, les vides doivent être presque pleins d'eau [[3]](https://sciencedirect.com/science/article/pii/S003259100600338X). **S**
- À 40 %, l'eau ne remplirait que 38 % des vides de nos billes ; à 55 %, 70 %. **Les 40 % de la maquette sont donc sans doute trop bas.** Conséquences dans `bilan_ligne.md`. **C**

### Chats : préférences et sécurité

- **Texture :** dans un essai, l'argile agglomérante a été utilisée 258 fois, le bois agglomérant 152 fois et le papier 66 fois [[22]](https://pmc.ncbi.nlm.nih.gov/articles/PMC12169895). Une autre étude trouve aussi une préférence pour l'argile [[23]](https://journal.iaabcfoundation.org/evaluating-litter-substrate-preferences-in-a-population-of-cats). Les grains fins plaisent plus que les gros granulés. **S**
- **Conséquence :** les billes de 7 à 8 mm partent avec un handicap. Il faut les comparer à des billes de 3 à 5 mm, avec de vrais chats. **H**
- **Parfum :** aucun. Les chats éliminent mal les huiles essentielles ; pin, arbre à thé, agrumes, menthe, cannelle et gaulthérie sont cités [[24]](https://merckvetmanual.com/toxicology/toxicoses-from-household-hazards/toxicoses-from-essential-oils-in-animals) [[25]](https://petpoisonhelpline.com/uncategorized/essential-oils-cats). **S**
- **Bois :** préférer un bois peu résineux, bien séché, non traité, sans colle ni peinture. Faire doser les terpènes sur le produit fini. **H**
- **Guar avalée :** l'EFSA la juge sûre pour le chat jusqu'à 32 100 mg par kg d'aliment complet [[12]](https://doi.org/10.2903/j.efsa.2026.10241). Un chat qui avale quelques billes reste très en dessous. **S**
- **Zéolite avalée :** la clinoptilolite 1g568 est sûre jusqu'à 10 000 mg/kg d'aliment. Mais sa poudre peut rendre les ouvriers allergiques, par la peau et les poumons [[13]](https://doi.org/10.2903/j.efsa.2025.9364). **S**
- **Poussière de bois :** cancérogène pour les travailleurs, limite de 1 mg/m³ en France [[27]](https://inrs.fr/dam/inrs/CataloguePapier/ED/TI-ED-978.pdf). À vérifier pour le pays du site. **S**

## 2. Propriétés visées

| Propriété | Cible | Type | D'où vient la cible |
|---|---:|---|---|
| Diamètre des billes | 7 à 8 mm | demande du client | essai de comparaison à 3 à 5 mm |
| Humidité dans la boîte | 8 % | C | billes sorties à 7 % du sécheur, puis eau d'enrobage |
| Densité en vrac | 0,28 kg/L | S | déduite de billes de pin de 452 kg/m³ (Yandapalli et Mani, 2014) et d'un vrac rempli à 62 % |
| Absorption d'eau | ≥ 1,8 mL/g | H | des granulés de pin sont donnés à 1,8 g/g par un fabricant de litière ; les anas de lin broyés absorbent 2,9 à 3,1 mL/g d'eau (US 5488930) [[28]](https://greenpetcare.com.cn/The-Secret-of-Water-Absorption-of-Various-Cat-Litters_1822.html) [[8]](https://patents.justia.com/patent/5488930) |
| Solidité des mottes après 1 h | ≥ 95 % | S | 96,6 % pour la formule standard du brevet US 2019/0274274, 98 % pour une argile [[5]](https://patents.justia.com/patent/20190274274) |
| Solidité des mottes après 24 h | ≥ 90 % | H | aucune valeur publiée trouvée pour le bois et la guar à 24 h  |
| Liquide qui atteint le fond du bac | ≤ 10 % | H | des billes de 7,5 mm laissent de grands vides ; risque principal face aux litières fines  |
| Force d'écrasement d'une bille sèche | ≥ 20 N | H | environ 4 fois la charge d'une patte de chat de 5 kg posée sur une dizaine de billes  |
| Billes intactes après brassage | ≥ 95 % | S | objectif de 95 % pour une litière en granulés (étude sur le genévrier, 2023) [[21]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10221899) |
| Poussière dégagée au versement | ≤ 0,01 % | S | 0,007 % pour la formule standard du brevet US 2019/0274274, 0,002 % pour une argile [[5]](https://patents.justia.com/patent/20190274274) |
| Ammoniac au-dessus de la litière, avec de l'urine vieillie | ≤ 16 ppm | S | après 4 h : 16 ppm pour des granulés de bois du commerce, 0 pour des granulés de genévrier (étude de 2023) [[21]](https://pmc.ncbi.nlm.nih.gov/articles/PMC10221899) |

Absorption : les vides d'une bille peuvent contenir au plus 1,5 mL d'eau par gramme, plus environ 0,5 mL/g pris par la guar (**C**). La cible est donc possible, sans grande réserve.

## 3. Les trois recettes

Parts sur la matière sèche du produit fini (**C**, à partir des doses de `essai.yaml`) :

| Ingrédient | Recette retenue | Repli économique | Repli plus agglomérant |
|---|---:|---:|---:|
| Farine de bois | 91,2 % | 92,9 % | 89,2 % |
| Liant de granulation | 1,9 % (amidon de maïs) | 2,6 % (farine de maïs) | 1,8 % (amidon de maïs) |
| Gomme guar | 3,9 % | 2,4 % | 5,9 % |
| Zéolite | 3,1 % | 2 % | 3,1 % |
| Eau d'enrobage, % du produit | 1 % | 1 % | 1,5 % |
| Humidité dans la boîte | 8 % | 8 % | 8,5 % |

### Où et comment ajouter chaque ingrédient

| Ingrédient | Où | Qualité et taille de grain | À 5 t/h |
|---|---|---|---:|
| Farine de bois | mélangeur | propre, non traitée, peu résineuse ; 150 µm en moyenne (S), tout sous 500 µm (H) | 5,20 t/h |
| Amidon de maïs | solution à 5 % : une partie au mélangeur, le reste pulvérisé sur les assiettes | alimentaire, natif ; cuit à 95 °C | 86 kg/h |
| Gomme guar | enrobeuse, à sec, **après le séchage** | alimentaire E 412, 200 mesh (sous 75 µm), 3 500 à 5 000 mPa·s à 1 % (H) | 200 kg/h |
| Zéolite | enrobeuse, avec la guar | clinoptilolite 1g568, qualité aliment pour animaux ; 50 à 200 µm pour tenir sur la bille (H) | 150 kg/h |
| Eau | brouillard dans l'enrobeuse, **avant** la poudre | eau potable | 50 L/h |

- **Pourquoi la guar après le séchage :** mouillée sur l'assiette, elle gonflerait trop tôt et collerait les billes entre elles. **H**
- **Couche de guar :** 38 µm environ sur une bille de 7,5 mm. Une bille de 4 mm a 1,9 fois plus de surface par kilo : à dose égale, sa couche est plus mince, mais les vides entre billes sont plus petits. **C**
- **Repli économique :** moins de guar et de zéolite. La farine de maïs remplace l'amidon, pour une économie minime : c'est la guar qui compte.
- **Repli plus agglomérant :** 6 % de guar, sans nouvelle machine. Autre piste, seulement si cela échoue : 3 à 4 % de guar et 1 % de CMC ou de xanthane alimentaires ; il faut alors un troisième doseur.

### Variantes gardées ouvertes

- **Farine de maïs à la place de l'amidon :** environ 1,35 fois la dose, car elle contient près de 75 % d'amidon (H). Elle contient aussi un peu de matière grasse, qui peut rancir : surveiller l'odeur après un mois.
- **Anas de lin, 10 à 20 % :** broyés, ils absorbent 2,9 à 3,1 mL/g d'eau [[8]](https://patents.justia.com/patent/5488930). Mais leur surface repousse l'eau [[9]](https://patents.google.com/patent/US6612258B2) et leurs fibres peuvent gêner le broyage et la formation des billes. À broyer avec le bois. Pour calculer : `part_anas_lin: 0.10`.

## 4. Coûts

En € par tonne de produit fini. Tous les prix sont des hypothèses, à remplacer par des devis dans `essai.yaml` : farine de bois 120 €/t [[34]](https://orelnienergie.com/2026/11/06/prix-combustibles-bois-etude-ademe), amidon 0,65 €/kg [[32]](https://app.indexbox.io/indicators/110812/956), farine de maïs 0,45 €/kg [[33]](https://terensis.io/margin-calls/2026-W49/maize-for-native-corn-starch), guar 2,10 €/kg [[29]](https://bdguar.com/guar-gum-price-list-2026) [[30]](https://hylixchem.com/hydrocolloid-price-trends-2026), zéolite 0,40 €/kg [[31]](https://indexbox.io/store/europe-zeolite-powders-market-analysis-forecast-size-trends-and-insights), anas 250 €/t [[35]](https://dubois-ostiches.be/fr/chevaux_litieres.html).

| | Recette retenue | Repli économique | Repli plus agglomérant |
|---|---:|---:|---:|
| Farine de bois | 125 | 127 | 121 |
| Liant | 11 | 11 | 11 |
| Gomme guar | 84 | 52 | 126 |
| Zéolite | 12 | 8 | 12 |
| **Ingrédients** | **232** | **199** | **270** |
| Bois de la chaudière | 8 | 8 | 7 |
| Électricité | 16 | 16 | 16 |
| **Ingrédients et énergie** | **256** | **222** | **293** |
| Ingrédients, par boîte (€) | 0,65 | 0,56 | 0,76 |

Non compris : cartons, palettes, film, main-d'œuvre, entretien, machines et transport. La chaleur de la cogénération est comptée gratuite, à confirmer. Un changement de 0,50 €/kg sur la guar déplace le coût de 20 €/t.

## 5. Règles à respecter

1. **Aucun parfum**, aucune huile essentielle, aucun colorant.
2. **Ingrédients alimentaires ou autorisés en alimentation animale**, avec certificat par lot.
3. **Aucune promesse anti-puces, antibactérienne, antifongique ou antiparasitaire.** Le produit deviendrait un produit biocide ou un article traité, avec autorisation ou étiquetage obligatoire [[26]](https://ecologie.gouv.fr/sites/default/files/documents/FichePratique_etiquetage_biocides_articles_traites.pdf). « Limite les odeurs » est possible si un essai le prouve.
4. **Ne pas écrire « se jette aux toilettes » ni « compostable »** sans essai ni vérification des règles locales.
5. **Protéger les ouvriers** des poussières de bois et de zéolite : doseurs fermés, aspiration, mesures d'air.

## 6. Brevets à faire vérifier

Nous avons lu ces textes pour leurs doses. Seul un conseil en brevets peut dire si Wood Pearl est libre de les utiliser en Europe.

- **US 11134653 B2** : en vigueur aux États-Unis, sans doute jusqu'en 2039 [[4]](https://patents.google.com/patent/US11134653B2/en). Il couvre de la biomasse densifiée, un agent qui colle, de la guar, de la bentonite et de la zéolite. Notre recette n'a ni bentonite ni parfum, mais d'autres points se ressemblent.
- **US 2019/0274274** : demande qui revendique guar, huile et tensioactif sur des granulés pressés puis broyés [[5]](https://patents.justia.com/patent/20190274274). Son statut reste à vérifier. À relire avant tout essai avec de l'huile.
- **US 7124710 et US 6662749** : déposés avant 2006, donc probablement expirés [[6]](https://patents.google.com/patent/US7124710B2/en) [[7]](https://patents.justia.com/patent/6662749).
- Chercher aussi les équivalents européens et la demande US 2025/0344666.

## Sources

1. [Yandapalli et Mani, 2014, granulation de farine de pin sur assiette](https://doi.org/10.13031/trans.57.10421) – résumé et extraits seulement, article payant.
2. [Mangwandi et Rooney, 2019, granulation de compost en tambour](https://doi.org/10.1016/j.powtec.2019.05.074) – résumé et extraits seulement.
3. [Forsmo et al., 2006, eau dans les boulettes de minerai de fer](https://sciencedirect.com/science/article/pii/S003259100600338X) – extraits seulement.
4. [US 11134653 B2, litière de biomasse enrobée de guar et de bentonite](https://patents.google.com/patent/US11134653B2/en) – texte consulté.
5. [US 2019/0274274, granulés de papier ou de sciure enrobés de guar](https://patents.justia.com/patent/20190274274) – texte consulté.
6. [US 7124710 B2, litière de fibres de bois avec guar et CMC](https://patents.google.com/patent/US7124710B2/en) – texte consulté.
7. [US 6662749, granulés de cellulose enrobés de guar](https://patents.justia.com/patent/6662749) – texte consulté.
8. [US 5488930, litière d'anas de lin](https://patents.justia.com/patent/5488930) – texte consulté.
9. [US 6612258, litière d'anas de lin pour chevaux](https://patents.google.com/patent/US6612258B2) – extraits seulement.
10. [CN 111512976 A, litière de tofu et zéolite](https://patents.google.com/patent/CN111512976A/en) – extraits seulement.
11. [CN 116171868 A, litière de pois et de maïs](https://patents.google.com/patent/CN116171868A/en) – extraits seulement.
12. [EFSA, 2026, sécurité de la gomme guar chez l'animal](https://doi.org/10.2903/j.efsa.2026.10241) – passages utiles lus.
13. [EFSA, 2025, sécurité de la clinoptilolite 1g568](https://doi.org/10.2903/j.efsa.2025.9364) – résumé.
14. [Wang, Ellis et Ross-Murphy, 2006, finesse et vitesse d'hydratation de la guar](https://doi.org/10.1016/j.carbpol.2005.11.032) – extraits seulement.
15. [Eau absorbée par la gomme guar](https://pubmed.ncbi.nlm.nih.gov/28801094) – résumé.
16. [Cuisson des amidons de blé, de riz et de maïs, 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5813053) – extraits seulement.
17. [Zéolites naturelles de Nouvelle-Zélande et ammonium, 1998](https://rsnz.onlinelibrary.wiley.com/doi/10.1080/00288233.1998.9513328) – résumé, eaux usées.
18. [Poudel et al., 2024, additifs contre l'ammoniac dans une litière de volaille](https://pmc.ncbi.nlm.nih.gov/articles/PMC11577238) – texte consulté.
19. [Odeurs d'urine de chat et zéolites, 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10812172) – texte consulté.
20. [KMI Zeolite, clinoptilolite pour litière](https://kmizeolite.net/en/applications/home-pet/cat-litter-additive) – page d'un vendeur.
21. [Litière en granulés de genévrier, 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10221899) – passages utiles lus.
22. [Préférences de chats entre argile, bois et papier, 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12169895) – texte consulté.
23. [Préférences de chats d'un refuge, IAABC Foundation Journal](https://journal.iaabcfoundation.org/evaluating-litter-substrate-preferences-in-a-population-of-cats) – texte consulté, petit échantillon.
24. [Merck Veterinary Manual, huiles essentielles](https://merckvetmanual.com/toxicology/toxicoses-from-household-hazards/toxicoses-from-essential-oils-in-animals) – extraits seulement.
25. [Pet Poison Helpline, huiles essentielles et chats](https://petpoisonhelpline.com/uncategorized/essential-oils-cats) – extraits seulement.
26. [Ministère de l'Écologie, produit biocide ou article traité](https://ecologie.gouv.fr/sites/default/files/documents/FichePratique_etiquetage_biocides_articles_traites.pdf) – extraits seulement.
27. [INRS, poussières de bois, TI-ED 978](https://inrs.fr/dam/inrs/CataloguePapier/ED/TI-ED-978.pdf) – extraits seulement.
28. [Green Pet Care, eau absorbée par type de litière](https://greenpetcare.com.cn/The-Secret-of-Water-Absorption-of-Various-Cat-Litters_1822.html) – page d'un vendeur, méthode non donnée.
29. [B.D. Guar, prix 2026 de la gomme guar](https://bdguar.com/guar-gum-price-list-2026) – page d'un vendeur.
30. [HylixChem, prix des gommes en 2026](https://hylixchem.com/hydrocolloid-price-trends-2026) – page d'un vendeur.
31. [IndexBox, poudres de zéolite en Europe](https://indexbox.io/store/europe-zeolite-powders-market-analysis-forecast-size-trends-and-insights) – extraits seulement.
32. [IndexBox, prix de l'amidon de maïs dans l'Union européenne](https://app.indexbox.io/indicators/110812/956) – extraits seulement.
33. [Terensis, prix du maïs Euronext](https://terensis.io/margin-calls/2026-W49/maize-for-native-corn-starch) – extraits seulement.
34. [Prix des combustibles bois, enquête ADEME 2025](https://orelnienergie.com/2026/11/06/prix-combustibles-bois-etude-ademe) – article qui résume l'enquête.
35. [Dubois, anas de lin en ballots](https://dubois-ostiches.be/fr/chevaux_litieres.html) – prix public d'un revendeur.

« Extraits seulement » : nous avons lu les passages fournis par le moteur de recherche, pas le texte entier.
