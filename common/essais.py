"""plan_essais.md et fiche_essais.csv : essais à faire, mesures, et lignes de essai.yaml à remplir."""
import csv
import io
import itertools
import random
from common import bilan
from common.config import LIANTS


def essais(cfg):
    """Tous les essais : [(code, série, réglages)]. L'ordre de la série B est tiré au sort, toujours le même."""
    from calculs import fr
    e = cfg["essai"]
    w, al, liant = e["humidite_probable"] * 100, e["assiette_inclinaison_deg"], LIANTS[e["liant"]][1]
    base = dict(humidite="W", inclinaison=f"{al:g}°", vitesse="65 %", dose=f"{fr(e['dosage_liant'] * 100, 0)} % {liant}", recette="bois seul")
    R = [(f"A{i}", "A", dict(base, humidite=f"{h} %")) for i, h in enumerate((40, 45, 50, 55, 60, 65), 1)]
    B = []
    for a, b, c in itertools.product((-1, 1), repeat=3):       # 2^(4-1) : la dose est réglée sur le produit des trois autres
        B.append(dict(base, humidite="W − 4 points" if a < 0 else "W + 4 points", inclinaison="45°" if b < 0 else "51°", vitesse="55 %" if c < 0 else "75 %", dose=f"{1 if a * b * c < 0 else 3} % {liant}"))
    random.Random(7).shuffle(B)
    for i in (0, 5, 10):                                          # trois essais identiques au centre : ils donnent la dispersion
        B.insert(i, dict(base))
    R += [(f"B{i}", "B", b) for i, b in enumerate(B, 1)]
    for i, (k, v) in enumerate((("dose", "2,7 % de farine de maïs"), ("dose", "1 % de gomme guar, solution à 1 %"), ("recette", "bois et 10 % d'anas de lin"), ("recette", "bois et 20 % d'anas de lin"), ("recette", "farine à 225 µm"), ("recette", "billes de 3 à 5 mm")), 1):
        R.append((f"C{i}", "C", dict(base, **{k: v})))
    return R + [(f"F{i}", "F", dict(base, recette="meilleur réglage, 2 h de marche avec recyclage")) for i in (1, 2, 3)]


def sechages(cfg):
    L = [dict(air1=a, air=b, couche=c) for a, b, c in itertools.product((60, 75), (90, 110), (60, 120))]
    random.Random(3).shuffle(L)
    L.insert(4, dict(air1=60, air=90, couche=90))
    return [(f"D{i}", x) for i, x in enumerate(L, 1)]


def enrobages(cfg):
    L = [(g, 3, "1 % d'eau") for g in (0, 2, 3, 4, 6)] + [(4, z, "1 % d'eau") for z in (0, 6)] + [(4, 3, x) for x in ("2 % d'eau", "0,5 % d'eau", "2 % d'huile de colza alimentaire")]
    return [(f"E{i}", *x) for i, x in enumerate(L, 1)]


MESURES = [("Humidité des billes, %", "3 échantillons de 50 g, étuve à 105 °C, 24 h"), ("Part de bonnes, petites et grosses billes, %", "tamis de 6,5 et 8,5 mm, sur 2 kg"), ("Masse dans l'assiette, kg", "assiette arrêtée, vidée et pesée"), ("Débit, kg/h", "sortie pesée pendant 10 min, une fois le régime stable"),
           ("Densité en vrac, kg/L", "récipient de 10 L, rempli sans tasser, arasé ; billes séchées"), ("Chute des billes mouillées", "10 billes lâchées de 50 cm jusqu'à la casse ; noter le nombre de chutes"), ("Écrasement des billes sèches, N", "30 billes, une par une, entre deux plaques")]


def lignes_yaml(cfg):
    """Les lignes de essai.yaml que les essais doivent remplir."""
    return [(k, v) for k, v in cfg["essai_sources"].items() if k != "recette"]


def fiche_csv(cfg):
    """fiche_essais.csv : à ouvrir dans un tableur, une ligne par essai."""
    f = io.StringIO()
    w = csv.writer(f, delimiter=";", lineterminator="\n")
    vide = lambda n: [""] * n
    w.writerow(["ESSAIS SUR ASSIETTE"])
    w.writerow(["Essai", "Date", "Humidité visée", "Inclinaison", "Vitesse (% critique)", "Liant", "Matière", "Vitesse réelle (tr/min)", "Débit de farine (kg/h)", "Débit d'eau et de liant (L/h)", "Humidité mesurée (%)", "Petites (%)", "Bonnes (%)", "Grosses (%)", "Masse dans l'assiette (kg)", "Débit de billes (kg/h)", "Densité en vrac sèche (kg/L)", "Chutes avant casse", "Écrasement (N)", "Remarques et photos"])
    for c, _, r in essais(cfg):
        w.writerow([c, "", r["humidite"], r["inclinaison"], r["vitesse"], r["dose"], r["recette"], *vide(13)])
    w.writerow([])
    w.writerow(["SÉCHAGE"])
    w.writerow(["Essai", "Date", "Air au début (°C)", "Air ensuite (°C)", "Épaisseur (mm)", "Humidité de départ (%)", "Humidité finale (%)", "Durée (min)", "Eau évaporée (kg/h/m²)", "Écart haut-bas (points)", "Billes intactes (%)", "Écrasement (N)", "Chaleur (kWh/kg d'eau)", "Remarques"])
    for c, r in sechages(cfg):
        w.writerow([c, "", r["air1"], r["air"], r["couche"], *vide(9)])
    w.writerow([])
    w.writerow(["ENROBAGE"])
    w.writerow(["Essai", "Date", "Guar (%)", "Zéolite (%)", "Fixation", "Poudre tombée (% de la dose)", "Motte 1 h (%)", "Motte 24 h (%)", "Liquide au fond (%)", "Absorption (mL/g)", "Poussière (%)", "Ammoniac (ppm)", "Remarques"])
    for c, g, z, x in enrobages(cfg):
        w.writerow([c, "", g, z, x, *vide(8)])
    w.writerow([])
    w.writerow(["À RECOPIER DANS ESSAI.YAML"])
    w.writerow(["Ligne", "Nom", "Unité dans le fichier", "Valeur actuelle", "Valeur mesurée", "Essais utilisés"])
    for k, v in lignes_yaml(cfg):
        w.writerow([k, v["nom"], "part de 1 (0,40 pour 40 %)" if v["unite"] == "%" else v["unite"], v["valeur"], "", ""])
    for k, v in cfg["proprietes"].items():
        w.writerow([f"proprietes / {k} / mesure", v["nom"], "part de 1 (0,95 pour 95 %)" if v["unite"] == "%" else v["unite"], "" if v["mesure"] is None else v["mesure"], "", ""])
    return f.getvalue()


def rediger(cfg, ligne):
    from calculs import fr, valeur
    e, d = cfg["essai"], ligne.d
    A, a = essais(cfg), cfg["formation"]["assiettes"]
    D, E = sechages(cfg), enrobages(cfg)
    nc = lambda m: bilan.vitesse_critique(m, a["inclinaison"])
    ks = {s: [x for x in A if x[1] == s] for s in "ABCF"}
    masse = 40 * (len(A) - 3) + 3 * 250
    from common.bilan_ligne import debit_possible
    w = e["humidite_billes_mouillees"]
    while debit_possible(cfg, d, w)[0] >= cfg["capacite"]["nominale_t_h"] and w < .7:
        w += .001
    L = ["# Plan d'essais", "", "Fichier généré par `python build.py`. La même fiche existe pour un tableur : `fiche_essais.csv`.", "", "**But :** remplacer les hypothèses de `essai.yaml` par des mesures. Après les essais, on recopie les valeurs, on lance `python build.py`, et toute la ligne se recalcule.", "",
         "## En bref", "", f"- **{len(A)} essais sur assiette**, {len(D)} de séchage et {len(E)} d'enrobage, après un essai de broyage.", f"- **Farine à prévoir :** environ {fr(masse / 1000 + .5, 1)} t, broyée en une seule fois pour que tous les essais soient comparables (**H** : 40 kg par essai, 250 kg pour chaque essai long).",
         f"- **La question qui décide :** à quelle humidité les billes se forment-elles ? Au-dessus de {w * 100:.0f} %, le sécheur dessiné ne tient plus {cfg['capacite']['nominale_t_h']:g} t/h (**C**).", "",
         "## Ordre des essais", "", "| Étape | Où | Essais | Réponse attendue |", "|---|---|---:|---|", f"| 0. Broyage | fabricant de l'EcoPulser | 3 | finesse et énergie, sur la vraie farine à {cfg['farine']['humidite'] * 100:g} % |",
         f"| A. Chercher l'eau | fabricant d'assiettes | {len(ks['A'])} | l'humidité W où les billes se forment |", f"| B. Régler l'assiette | fabricant d'assiettes | {len(ks['B'])} | effet de l'eau, de l'inclinaison, de la vitesse et du liant |", f"| C. Comparer les matières | fabricant d'assiettes | {len(ks['C'])} | maïs, guar, lin, farine plus grosse, petites billes |",
         f"| F. Confirmer | fabricant d'assiettes | {len(ks['F'])} | régime stable pendant 2 h, avec recyclage |", f"| D. Sécher | fabricant de sécheurs | {len(D)} | eau évaporée par m², fentes |", f"| E. Enrober | laboratoire | {len(E)} | mottes, poudre perdue, odeur |", "| G. Faire tester par des chats | foyers ou refuge, avec un vétérinaire | 1 | billes de 7 à 8 mm contre 3 à 5 mm |", "",
         "Les essais C partent de la recette du centre de la série B. Une matière est changée à la fois.", "", "## 0. Broyage", "", "Trois débits : 50, 75 et 100 % de la fiche. Mesurer la taille (D10, D50, D90), l'énergie en kWh/t, la température et l'humidité de sortie, le débit d'air. Demander aussi un test d'explosion sur la poussière obtenue (Kst, Pmax, énergie d'inflammation).", "",
         "## A, B, C et F. Assiette", "", f"- **Assiette d'essai :** 1 m de diamètre ou plus. Garder le même angle, et le même % de vitesse critique. Repères à {a['inclinaison']:g}° : 65 % font {fr(.65 * nc(1), 0)} tr/min pour 1 m, et {fr(.65 * nc(a['diametre'] / 1000), 1)} tr/min pour {fr(a['diametre'] / 1000, 1)} m (**C**).",
         "- **Rebord :** même rapport au diamètre que la grande assiette, soit " + f"{a['rebord'] / a['diametre'] * 1000:.0f} mm pour 1 m (**C**).", "- **W** est la meilleure humidité trouvée dans la série A. Si rien ne se forme à 65 %, arrêter et revoir la farine ou le liant.",
         "- **Avant de mesurer,** attendre trois temps de séjour, soit environ 30 min de marche stable.", "- **Série B :** 8 essais croisés et 3 essais identiques. Ces trois-là montrent la dispersion normale : un effet plus petit que cette dispersion ne compte pas. L'ordre est tiré au sort ; ne pas le changer.",
         "- Ce plan montre l'effet de chaque réglage seul. Les effets combinés de deux réglages se confondent par paires : les vérifier avec les essais F.", "", "| Essai | Humidité | Inclinaison | Vitesse | Liant | Matière |", "|---|---|---|---|---|---|"]
    L += [f"| {c} | {r['humidite']} | {r['inclinaison']} | {r['vitesse']} | {r['dose']} | {r['recette']} |" for c, _, r in A]
    L += ["", "### À mesurer à chaque essai", "", "| Mesure | Méthode |", "|---|---|", *(f"| {x} | {y} |" for x, y in MESURES), "", "## D. Séchage", "", "Billes du meilleur réglage, transportées en bacs fermés et séchées le jour même. Air à travers le lit, peser toutes les 5 min jusqu'à 7 % d'humidité.", "",
          "| Essai | Air, 10 premières minutes | Air ensuite | Épaisseur du lit |", "|---|---:|---:|---:|", *(f"| {c} | {r['air1']} °C | {r['air']} °C | {r['couche']} mm |" for c, r in D), "",
          f"L'essai D5 est le réglage de la maquette. La valeur à retenir pour `evaporation_kg_h_m2` : eau perdue ÷ surface ÷ temps total. La maquette suppose {e['evaporation_kg_h_m2']:g}.", "", "## E. Enrobage et propriétés du produit", "", "Lots de 2 kg de billes séchées, dans un petit tambour, 4 min.", "", "| Essai | Guar | Zéolite | Fixation |", "|---|---:|---:|---|",
          *(f"| {c} | {g} % | {z} % | {x} |" for c, g, z, x in E), "", "Refaire E4 avec les billes de 3 à 5 mm de l'essai C6 : c'est la comparaison la plus importante pour les mottes. E10 (huile) demande d'abord l'avis d'un conseil en brevets.", "", "| Propriété | Méthode | Cible |", "|---|---|---:|"]
    L += [f"| {v['nom']} | {v['methode']} | {'≥' if v['sens'] == 'min' else '≤'} {valeur(dict(valeur=v['cible'], unite=v['unite']))} |" for v in cfg["proprietes"].values()]
    L += ["", "Comparer chaque fois avec deux litières du commerce : une argile agglomérante et un granulé de bois. Cinq mesures par lot pour les mottes.", "", "## G. Essai avec des chats", "", "Seulement après les tests de laboratoire. Au moins 20 chats, deux bacs identiques, 14 jours, côtés échangés à mi-parcours. Compter les passages et peser l'urine. Ne jamais supprimer la litière habituelle : un chat qui se retient peut tomber malade. Protocole à valider par un vétérinaire.", "",
          "## Décider", "", "| Résultat | Décision |", "|---|---|", f"| Billes formées sous {w * 100:.0f} % d'humidité | garder le sécheur dessiné |", f"| Billes formées entre {w * 100:.0f} et 60 % | agrandir le séchage ou accepter moins de débit : voir `bilan_ligne.md` |", "| Rien de solide sous 65 % | revoir la finesse, puis le liant ; sinon abandonner l'assiette |",
          f"| Moins de {e['part_bonnes'] * 100 - 15:.0f} % de bonnes billes dans les essais F | assiettes et crible trop petits : refaire les bilans |", "| Mottes à moins de 90 % après 24 h avec 4 % de guar | essayer 6 %, puis les billes de 3 à 5 mm |", "| Liquide au fond du bac au-dessus de 10 % | passer aux petites billes |", "| Aucun effet de la zéolite entre E4, E6 et E7 | l'enlever de la recette |", "",
          "## Fiche à remplir : essais", "", "| Essai | Humidité mesurée | Petites | Bonnes | Grosses | Masse (kg) | Débit (kg/h) | Densité (kg/L) | Écrasement (N) |", "|---|---|---|---|---|---|---|---|---|", *(f"| {c} | | | | | | | | |" for c, *_ in A), "",
          "| Essai | Durée (min) | Eau évaporée (kg/h/m²) | Écart haut-bas | Billes intactes | Écrasement (N) |", "|---|---|---|---|---|---|", *(f"| {c} | | | | | |" for c, _ in D), "", "| Essai | Poudre tombée | Motte 1 h | Motte 24 h | Liquide au fond | Absorption | Poussière | Ammoniac |", "|---|---|---|---|---|---|---|---|", *(f"| {x[0]} | | | | | | | |" for x in E), "",
          "## Fiche à remplir : valeurs pour `essai.yaml`", "", "Une ligne par valeur du fichier, dans le même ordre. Écrire ensuite `type: essai`.", "", "| Ligne | Ce que c'est | Aujourd'hui | Comment mesurer | Mesuré |", "|---|---|---:|---|---|"]
    L += [f"| `{k}` | {v['nom']} | {valeur(v)} | {v['mesure']} | |" for k, v in lignes_yaml(cfg)]
    L += [f"| `proprietes: {k}: mesure` | {v['nom']} | {'–' if v['mesure'] is None else valeur(dict(valeur=v['mesure'], unite=v['unite']))} | {v['methode']} | |" for k, v in cfg["proprietes"].items()]
    L += ["", "Dans le fichier, les pourcentages s'écrivent en part de 1 : 0.55 pour 55 %.", ""]
    return "\n".join(L)
