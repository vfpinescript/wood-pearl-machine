# Ligne de production Wood Pearl

Modèle 3D paramétrique d'une ligne de litière pour chat en billes de farine de bois (5 t/h en marche normale, 7 t/h au maximum). Les billes sont formées par croissance sur des assiettes granulatrices.
**Étude de concept, non certifiée pour la fabrication.**

## Voir le modèle

```
open viewer/index.html
```

La page est autonome : ni serveur, ni connexion Internet. Il faut un navigateur récent (Safari 16.4 ou plus, Chrome, Edge, Firefox 113 ou plus).

**« Suivre la farine »** lance une visite guidée : la caméra accompagne un lot du camion de livraison au camion de départ. Lecture, pause, vitesse de ×1 à ×50, étape précédente ou suivante, barre de progression par étape et vue embarquée. Faire glisser l'image rend la main ; « Reprendre la caméra » revient à la visite. Au clavier : espace, flèches et Échap.

Une machine touchée, ou choisie dans la nomenclature, affiche sa fiche technique. Les autres boutons :

- **Vue éclatée** : après « Isoler la machine », un curseur écarte les pièces ; les capots montent pour montrer l'intérieur.
- **Nom des pièces** : toucher une pièce affiche son nom, sa matière et ses dimensions.
- **Vue en coupe** : les carters deviennent transparents.
- **Animations** : assiettes, tambours, vis, bandes, pulvérisation, mise en caisse, palettiseurs, transstockeur et chargement du camion. Elles sont coupées au départ si l'appareil demande moins de mouvement.
- **Parcours matière** : trace en tirets bleus le chemin de la farine jusqu'au camion.
- **Plan coté** : vue de dessus à l'échelle, avec une grille de 1 m et la réserve de chaudière en pointillés. L'échelle suppose un écran à 96 points par pouce : pour mesurer, se fier à la barre d'échelle.
- **Presses à l'essai** : l'ancienne variante, masquée par défaut.

Le petit matériel n'est dessiné que de près, et la qualité baisse seule si l'image saccade. Les billes sont agrandies pour être visibles.

## Installer sur Mac

Il faut macOS 12 ou plus récent et Python 3.11 à 3.14.

1. Vérifier que CadQuery fonctionne : `bash verif_mac.sh`. Le résultat attendu est `RESULTAT : OK`.
   Si Python manque : `brew install python@3.12`.
2. Installer dans le dossier du projet :

```
cd wood-pearl-machine        # ou wood_pearl_machine, si le projet vient du zip
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Ce modèle a été construit et testé sous Linux, **pas encore sur un Mac**. Tous les paquets nécessaires existent pour Apple Silicon.

## Régénérer

| Commande | Effet |
|---|---|
| `python build.py` | Tout refaire : exports, visualiseur, nomenclature, bilans, schéma (environ 3 minutes sur la machine d'essai) |
| `python build.py --rapide` | Pareil, sans les fichiers STEP |
| `python calculs.py` | Seulement `calculs.md` |
| `python assembly.py` | Liste des machines et de leurs positions |
| `pytest tests` | Tous les tests (environ 5 minutes, après `build.py`) |

**Après les essais, modifier seulement `essai.yaml`**, puis lancer `python build.py` : recette, coûts, réglages des machines, bilans, chaleur, chaudière, sécheur, conditionnement, palettes, prix, nomenclature, fiche d'achat et visualiseur sont recalculés. Les autres réglages sont dans `config.yaml`.

## Contenu

| Élément | Rôle |
|---|---|
| `essai.yaml` | Recette, prix, propriétés visées et valeurs à confirmer par les essais, avec leur source |
| `recette.md` | Recette retenue, deux replis, coûts et sources |
| `bilan_ligne.md` | Humidité, température, débits, chaleur et électricité à chaque étape, à 5 et 7 t/h |
| `parametres_machines.yaml` | Une fiche de réglage par machine (généré) |
| `plan_essais.md`, `fiche_essais.csv` | Essais à faire et fiche à remplir |
| `config.yaml` | Tous les autres paramètres |
| `machines/` | Un fichier par machine |
| `assembly.py` | Implantation et convoyeurs |
| `common/` | Formes, bilans, exports, contrôles, chapitres de la visite (`suivi.py`) |
| `exports/step`, `stl`, `glb` | Chaque machine, et `ligne_complete` (variante et mode choisis dans `config.yaml`) |
| `viewer/index.html` | Visualiseur |
| `bom.csv` | Nomenclature (séparateur : point-virgule) |
| `SOMMAIRE.md` | La ligne en une page |
| `calculs.md` | Bilans matière, eau et chaleur, vente au volume, limites de la ligne, budget |
| `verifications.md` | Calculs d'ingénierie : chaque machine comparée à une limite usuelle |
| `rendus/` | Images photoréalistes, et les scripts Blender qui les font |
| `fiche_achat.md` | Besoins par machine, pour la recherche de fournisseurs |
| `process_flow.svg` | Schéma du procédé |

STEP et STL sont en millimètres, GLB en mètres. Le petit matériel (vis, goussets, câbles, étiquettes) n'est que dans le visualiseur et dans le GLB de chaque machine : il alourdirait les fichiers STEP et STL.

## Refaire les images

```
python rendus/scene.py                 # avec l'environnement du projet
pip install bpy pillow                 # Blender sans interface, dans un autre environnement Python 3.13
python rendus/rendu.py                 # toutes les vues, environ 10 minutes chacune sur 4 cœurs
python rendus/rendu.py 2_allee --essai # une petite image de contrôle
```

Sur GitHub, `exports/step/ligne_complete.step` (plus de 100 Mo) est remplacé par `ligne_complete.step.zip`. Le décompresser au même endroit, ou lancer `python build.py`, avant `pytest tests`.

## Points à régler avant d'aller plus loin

1. **Humidité des billes.** La maquette suppose 40 % à la sortie des assiettes ; les sources sur des matières proches donnent 52 à 58 %. À 55 %, le sécheur dessiné limiterait la ligne à 3,7 t/h. Voir `bilan_ligne.md`. Rien n'a été changé dans la maquette avant l'essai.

   **Essai sur assiette.** Toute la ligne dépend de l'humidité, de la densité, de la solidité et du classement des billes. Les valeurs actuelles viennent d'une étude de laboratoire, de catalogues d'engrais ou d'hypothèses : voir le tableau de `calculs.md`.
2. **Séchage.** C'est le premier poste d'énergie. La récupération de chaleur suppose un échangeur qui ne s'encrasse pas avec la poussière et la condensation.
3. **Cogénération.** 1,2 MW et 90 °C sont des valeurs par défaut.
4. **Chaudière.** Permis, émissions, distance aux silos et au filtre : à étudier. La place d'une chaudière de 6 MW est réservée.
5. **Broyage.** L'EcoPulser est conçu pour produire la couche de surface de panneaux. Son fabricant ne garantit pas 150 µm et demande de tamiser la partie fine : il faut un essai avec la vraie farine à 19 % d'humidité. Si la finesse demandait 60 kWh/t, les deux machines limiteraient la ligne à 2,8 t/h.
6. **Boîte et caisse.** La caisse de trois boîtes garde 600 × 400 mm hors tout pour la palette Europe. Les boîtes font donc 392 × 196 × 137 mm, toujours pour 10 L et presque sans marge.
7. **Explosion.** Le broyage fin rend la poussière plus explosive. Zones, évents, zone interdite et détection d'étincelles sont indicatifs : un spécialiste ATEX doit les calculer.
8. **Couleurs de sécurité.** Dans la maquette, les panneaux Ex sont en noir et blanc et les boîtiers d'arrêt d'urgence en blanc. Sur site, ils doivent être jaunes.
9. **Transformateur.** 1 600 kVA, ni dessiné, ni chiffré. Les EcoPulser consomment beaucoup moins, mais garder cette taille tant que l'essai de broyage n'est pas fait.
10. **Caisses à plat.** Environ 29 palettes par jour de marche continue. Leur réserve n'est pas dessinée.
11. **Fournitures.** Le stockage et le chargement des palettes finies sont automatiques. Les palettes de cartons, les big bags et les bobines arrivent encore au transpalette ou au gerbeur, par le second quai.
12. **Équipements du bâtiment.** Sprinklers, robinets d'incendie, atelier et chauffage sont dessinés mais pas chiffrés.

## Hypothèses

**Procédé**
- Farine à 19 % d'humidité et 165 kg/m³, broyée à 150 µm en moyenne (à prouver avec l'EcoPulser). Mélange à 30 % d'humidité, puis assiettes.
- Billes de 7,5 mm, sorties du sécheur à 7 % pour obtenir 8 % dans la boîte. 4 % de fines au tamis final, 0,5 % de pertes.
- Le vrac mouillé est calculé sans retrait des billes au séchage.
- Enrobage : 4 % de gomme guar, 3 % de zéolite et 1 % d'eau en brouillard.

**Énergie**
- Chaleur utile de 0,75 kWh par kg d'eau. Le reste part avec l'air rejeté : la recirculation (40 %) et l'échangeur (50 %) en récupèrent 70 %.
- Refroidisseur à plaques : billes de 58 à 30 °C, eau de 20 à 45 °C. L'eau préchauffe l'air neuf du sécheur. À 5 t/h elle reprend 60 kW, dont 30 kW de gain net, soit environ 1 % de la chaleur du séchage.
- Bois de chaudière à 30 % d'humidité et 3,4 kWh/kg, rendement de 85 %.
- Puissance absorbée : 70 % de la puissance installée si elle n'est pas calculée.

**Capacité**
- Le tableau « Ce qui limite la ligne » de `calculs.md` donne le débit maximal de chaque étape. Les cadences demandées aux fabricants sont dans `config.yaml`, sous `cadences`.
- Deux lignes de conditionnement identiques. Une seule tient environ 4 t/h.
- Deux EcoPulser Twin : un seul suffit au débit de la fiche. Le filtre est dimensionné pour les deux en marche.
- Stockage automatique de 118 palettes, soit 9,5 h. Transstockeur : environ 34 palettes/h rangées et autant sorties. Vitesses usuelles, sans devis.
- Option : `formation.assiettes.tambour_arrondisseur: true` ajoute un tambour qui lisse les billes avant le sécheur.

**Implantation**
- Allées d'au moins 1 m entre machines, passerelles comprises. Les élévateurs et convoyeurs qui relient les machines occupent une partie de certains passages : il faut contourner.
- Les billes refroidies reviennent vers le conditionnement par une bande suspendue au-dessus de l'allée centrale.
- Carton de 1,5 mm. Cour de chargement 1,2 m plus bas que le hall.

**Consommables, sécurité et contrôle**
- Boîtes livrées pliées à plat (588 × 333 mm), en piles de 1,5 m sur palettes Europe : 16 emplacements.
- Big bags de 500 kg de guar et de 1 000 kg de zéolite, un sac en cours et quatre en réserve. Transfert vers les doseurs par aspiration.
- Étincelles : 0,3 s entre la détection et l'arrivée de l'eau. La distance dans le conduit du filtre en découle. Réserve d'eau de 800 L.
- Laboratoire : un prélèvement par heure.

**Coûts, masses et fournisseurs**
- Les prix, masses et puissances de `bom.csv` sont des ordres de grandeur estimés, sans devis ni source de fournisseur. Ils suivent la taille des machines et excluent transport, montage, génie civil, bâtiment et électricité de puissance.

## Limites du modèle

- Formes et encombrements réalistes, mais ni intérieur des moteurs, ni plans d'atelier. La visserie dessinée est représentative : elle n'est pas dimensionnée.
- Dans la visite, les durées de séjour viennent des calculs ; les températures sont des estimations.
- La fluidité n'a pas été mesurée sur un Mac.
- Les alvéoles ne sont pas dessinées sur les rouleaux (environ 16 000 par rouleau). `detail_moule` en montre un segment réel.
- Aucun calcul de résistance, de bruit, de ventilation du hall ou de fondations.
- Changer la capacité modifie le nombre et la taille des machines, mais pas leur position. Si une machine grandit trop, `pytest tests` signale le chevauchement : ajuster alors `implantation` dans `config.yaml`.
- Le modèle prévoit 2 silos amont et 2 quais.
