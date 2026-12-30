# Ligne de production Wood Pearl

Modèle 3D paramétrique d'une ligne de litière pour chat en billes de farine de bois (5 t/h, 6 t/h mécanique).
**Étude de concept, non certifiée pour la fabrication.**

## Voir le modèle

```
open viewer/index.html
```

La page est autonome : ni serveur, ni connexion Internet. Il faut un navigateur récent (Safari 16.4 ou plus, Chrome, Edge, Firefox 113 ou plus).
Une machine touchée, ou choisie dans la nomenclature, affiche sa fiche technique. Les boutons changent la variante de formation des billes, l'arrivée de la farine et l'affichage : bâtiment, aspiration, zones ATEX, flux animé, arêtes, couleurs par étape.
« Parcours matière » trace en tirets bleus le chemin de la farine jusqu'au camion.
Avec « Bâtiment », les parois situées entre l'œil et la ligne s'effacent. « Plan coté » montre la vue de dessus à l'échelle, avec une grille de 1 m. L'échelle affichée suppose un écran à 96 points par pouce : pour mesurer, se fier à la barre d'échelle.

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
| `python build.py` | Tout refaire : exports, visualiseur, nomenclature, bilans, schéma (moins d'une minute sur la machine d'essai) |
| `python build.py --rapide` | Pareil, sans les fichiers STEP |
| `python calculs.py` | Seulement `calculs.md` |
| `python assembly.py` | Liste des machines et de leurs positions |
| `pytest tests` | Tous les tests (environ 3 minutes, après `build.py`) |

Tous les réglages sont dans `config.yaml`. Relancer `python build.py` après une modification.

## Contenu

| Élément | Rôle |
|---|---|
| `config.yaml` | Paramètres |
| `machines/` | Un fichier par machine |
| `assembly.py` | Implantation et convoyeurs |
| `common/` | Formes, bilans, exports, contrôles |
| `exports/step`, `stl`, `glb` | Chaque machine, et `ligne_complete` (variante et mode choisis dans `config.yaml`) |
| `viewer/index.html` | Visualiseur, avec les trois variantes |
| `bom.csv` | Nomenclature (séparateur : point-virgule) |
| `SOMMAIRE.md` | La ligne en une page |
| `calculs.md` | Bilan matière et énergie, limites de la ligne, budget |
| `fiche_achat.md` | Besoins par machine, pour la recherche de fournisseurs |
| `process_flow.svg` | Schéma du procédé |

STEP et STL sont en millimètres, GLB en mètres.

Sur GitHub, `exports/step/ligne_complete.step` (plus de 100 Mo) est remplacé par `ligne_complete.step.zip`. Le décompresser au même endroit, ou lancer `python build.py`, avant `pytest tests`.

## Points à régler avant d'aller plus loin

1. **Tenue des billes.** Rien ne prouve qu'une farine à 18-20 % d'humidité, sans liant, donne des billes solides de 7-8 mm. Un essai chez un fabricant de presses est nécessaire avant tout achat.
2. **Boîte sans marge.** À 131 mm de haut, la boîte contient tout juste 5 kg, avec un carton de 1,5 mm et des billes à 0,50 kg/L. Avec un carton plus épais ou des billes plus légères, il faut l'agrandir. Voir `calculs.md`.
3. **Variantes b et c.** Aucune n'atteint 5 t/h avec cette installation. La b demande une réhumidification et beaucoup plus de chaleur. La c perd environ 39 % de son débit parce que la farine est trop humide pour une presse à granuler.
4. **Cogénération.** 1,2 MW et 90 °C sont des valeurs par défaut.
5. **Explosion.** Le classement des zones, la surface des évents, la taille de la zone interdite et la détection d'étincelles sont indicatifs. Un spécialiste ATEX doit les calculer.
6. **Couleurs de sécurité.** La maquette est volontairement sobre : les panneaux Ex y sont en noir et blanc et les boîtiers d'arrêt d'urgence en blanc. Sur site, ils doivent être jaunes, comme l'exigent les règles de signalisation.

## Hypothèses

**Procédé**
- Farine à 19 % d'humidité et 165 kg/m³. Billes de 7,5 mm, sorties du sécheur à 8 %.
- Compacité du vrac de 62 %, donc une bille de densité 0,81.
- 8 % de fines au tamis, 10 % de bavures sous les presses, 0,5 % de pertes.
- 1 % d'eau en brouillard pour faire adhérer la guar et la zéolite. Cette étape n'était pas demandée.
- Pâte à 35 % d'humidité pour la variante b. Sphéroniseurs de 150 kg par cycle de 5 min.

- Variante c : 4,0 t/h par presse avec du bois sec, réduits à 61 % avec la farine à 18 %, d'après deux fabricants (liens dans `calculs.md`). 12 % de fines au tamis. L'arrondi de granulés de bois n'a été trouvé chez aucun fabricant.
- Sphéroniseurs : 1,8 t/h par disque de 1,2 m. C'est bien plus que les modèles pharmaceutiques (0,1 à 0,3 t/h) et moins que les polisseurs d'engrais (3 à 5 t/h).

**Énergie**
- Séchage : 1,25 kWh par kg d'eau évaporée, 20 kg/h d'eau par m² de bande.
- Broyage : 18 kWh/t. Pressage : 30 kWh/t. Extrusion : 15 kWh/t.
- Puissance absorbée : 70 % de la puissance installée si elle n'est pas calculée.

**Capacité**
- Le tableau « Ce qui limite la ligne » de `calculs.md` donne le débit maximal de chaque étape. Les cadences demandées aux fabricants sont dans `config.yaml`, sous `cadences`.
- Tamis : 2,1 t/h de billes par m² de grille.
- Mélangeur, refroidisseur, enrobeuse et doseurs : 7 t/h (`capacite.auxiliaires_t_h`). Le reste est dimensionné pour 6 t/h.
- Un 5e broyeur de secours est installé. Le filtre est dimensionné pour quatre broyeurs en marche.
- Un emplacement vide est marqué au sol pour une 3e presse (variante a). Ses convoyeurs ne sont pas modélisés.

**Implantation**
- Allées d'au moins 1 m entre machines, passerelles comprises. Les élévateurs et convoyeurs qui relient les machines occupent une partie de certains passages : il faut contourner.
- Les billes refroidies reviennent au début de la rangée avant par une bande suspendue.
- Carton de 1,5 mm. Cour de chargement 1,2 m plus bas que le hall.

**Consommables, sécurité et contrôle**
- Boîtes livrées pliées à plat (600 × 325 mm), en piles de 1,5 m sur palettes Europe : 10 emplacements.
- Big bags de 500 kg de guar et de 1 000 kg de zéolite, un sac en cours et quatre en réserve. Transfert vers les doseurs par aspiration.
- Étincelles : 0,3 s entre la détection et l'arrivée de l'eau. La distance dans le conduit du filtre en découle. Réserve d'eau de 800 L.
- Laboratoire : un prélèvement par heure.

**Coûts, masses et fournisseurs**
- Les prix, masses et puissances de `bom.csv` sont des ordres de grandeur estimés, sans devis ni source de fournisseur. Ils excluent transport, montage, génie civil, bâtiment et électricité de puissance.

## Limites du modèle

- Formes et encombrements réalistes, mais pas de visserie, de tôlerie ni de plans d'atelier.
- Les alvéoles ne sont pas dessinées sur les rouleaux (environ 16 000 par rouleau). `detail_moule` en montre un segment réel.
- Aucun calcul de résistance, de bruit, de ventilation du hall ou de fondations.
- Changer la capacité modifie le nombre et la taille des machines, mais pas leur position. Si une machine grandit trop, `pytest tests` signale le chevauchement : ajuster alors `implantation` dans `config.yaml`.
- Le modèle prévoit 2 silos amont et 2 quais.
