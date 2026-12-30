"""Recalcule calculs.md depuis config.yaml. Usage : python calculs.py"""
import math
import os
from common import bilan
from common.config import RACINE, charger


def fr(v, n=2):
    return f"{v:,.{n}f}".replace(",", " ").replace(".", ",")


def electricite(cfg, ligne, variante=None):
    """Puissances par machine pour la configuration choisie : [(nom, quantité, installé, absorbé)]."""
    t, liens = {}, [0.0, 0.0, 0]
    for p in ligne.presents(variante):
        f = p.m.fiche
        ab = f["kw"] * 0.7 if f["kw_absorbe"] is None else f["kw_absorbe"]
        ab = min(ab, f["kw"])
        if p.liaison:
            liens[0] += f["kw"]
            liens[1] += ab
            liens[2] += bool(f["kw"])
        elif f["kw"]:
            e = t.setdefault(p.m.nom, [0, 0.0, 0.0])
            e[0] += 1
            e[1] += f["kw"]
            e[2] += ab
    t["Convoyeurs, vis et élévateurs"] = [liens[2], liens[0], liens[1]]
    return [(k, *v) for k, v in t.items()]


def budget(ligne, variante=None):
    """Prix des machines pour une variante, avec le stockage amont de 24 h : (bas, haut) en k€."""
    f = [p.m.fiche["prix_keur"] for p in ligne.presents(variante, "silos")]
    return sum(x[0] for x in f), sum(x[1] for x in f)


def tableau_limites(cfg, d):
    """Tableau « ce qui limite la ligne » pour les trois variantes, et la conclusion de chacune."""
    l = {v: bilan.limites(cfg, d, v) for v in "abc"}
    mx = {v: bilan.maximum(cfg, d, v) for v in "abc"}
    ordre, base = {}, {}
    for v in "abc":
        for nom, x, b, normal in l[v]:
            ordre[nom] = min(ordre.get(nom, 99), x)
            base.setdefault(nom, b)
    val = {v: {x[0]: (x[1], x[3]) for x in l[v]} for v in "abc"}

    def case(v, nom):
        if nom not in val[v]:
            return "–"
        x, normal = val[v][nom]
        return f"**{fr(x, 1)}**" if nom in mx[v][1] else fr(x, 1) if normal else f"({fr(x, 1)})"
    L = ["| Étape | a, presses à rouleaux | b, extrusion | c, granulation | Base du calcul |", "|---|---:|---:|---:|---|"]
    L += [f"| {nom} | {case('a', nom)} | {case('b', nom)} | {case('c', nom)} | {base[nom]} |" for nom in sorted(ordre, key=ordre.get)]
    L += ["", "Débit maximal de produit fini, en t/h. En gras : ce qui limite la variante. Entre parenthèses : cas particulier, qui ne limite pas la marche normale.", ""]
    for v, n in (("a", "Presses à rouleaux"), ("b", "Extrusion"), ("c", "Granulation")):
        x, noms, suite, y = mx[v]
        L.append(f"- **Variante {v} : {fr(x, 1)} t/h.** Limite : {', '.join(noms).lower()}. Limite suivante : {suite.lower()}, {fr(y, 1)} t/h.")
    L += ["", "Pour la variante c, le débit des presses à granuler vient de deux fabricants : [Yuf](https://yufpelletmill.com/250kw-XGJ850-wood-pellet-machine) annonce 4 à 4,5 t/h pour 280 kW, et "
          "[Jinzhao](https://woodpelletsmachinery.com/blog/industrial-ring-die-wood-pellet-mill-1-5-2-t-h-vs-3-4-t-h-what-actually-changes-447269.html) indique 1,1 t/h à 17 % d'humidité au lieu de 1,8 t/h à 11 %.",
          "Le débit des presses à rouleaux et des sphéroniseurs n'est confirmé par aucun fabricant pour du bois. Les vis, élévateurs et bandes ne sont pas dans ce tableau."]
    return L


def rediger(cfg, ligne):
    d, c = ligne.d, cfg["capacite"]
    et = next(p.m for p in ligne.poses if p.m.ident == "detection_etincelles")
    va, tr = cfg["aspiration"]["vitesse_conduits_m_s"], cfg["etincelles"]["temps_reaction_s"]
    P = (c["nominale_t_h"], c["mecanique_t_h"])
    m = {(v, p): bilan.matiere(cfg, p, v) for v in "abc" for p in P}
    s = {k: bilan.sechage(cfg, x) for k, x in m.items()}
    col = [(v, p) for v in "abc" for p in P]
    L = ["# Bilan matière et énergie", "", "Fichier généré par `python calculs.py` depuis `config.yaml`. Ne pas le modifier à la main.", "",
         f"Régime nominal : {P[0]:g} t/h. Capacité mécanique : {P[1]:g} t/h. À {P[0]:g} t/h, il faut {fr(c['production_annuelle_t'] / P[0], 0)} h de marche par an pour {fr(c['production_annuelle_t'], 0)} t.", "",
         "- **Variante a** : presses à rouleaux, sans réhumidification.", f"- **Variante b** : extrusion et sphéronisation, pâte à {cfg['formation']['b_extrusion']['humidite_pate'] * 100:.0f} % d'humidité.", f"- **Variante c** : presses à granuler à filière annulaire, puis sphéronisation, avec {cfg['formation']['c_granulation']['fines_tamis'] * 100:.0f} % de fines au tamis.", "",
         "## Bilan matière (t/h)", "", "| Flux | " + " | ".join(f"{v}, {p:g} t/h" for v, p in col) + " |", "|---|" + "---:|" * len(col)]
    for nom, k in (("Farine livrée", "farine"), ("Pertes", "pertes"), ("Fines recyclées du tamis", "fines"), ("Bavures recyclées des presses", "bavures"), ("Eau ajoutée", "eau_ajoutee"),
                   ("Entrée formation des billes", "formation"), ("Entrée sécheur", "entree_secheur"), ("**Eau évaporée**", "eau_evaporee"), ("Sortie sécheur", "sortie_secheur"),
                   ("Billes conformes", "billes"), ("Gomme guar", "guar"), ("Zéolite", "zeolite"), ("Eau de brumisation", "brumisation"), ("**Produit fini**", "produit")):
        L.append(f"| {nom} | " + " | ".join(fr(m[k2][k], 3 if m[k2][k] < 0.2 else 2) for k2 in col) + " |")
    L.append("| Humidité à l'entrée du sécheur | " + " | ".join(fr(m[k]["humidite_entree_secheur"] * 100, 1) + " %" for k in col) + " |")
    x = m[("a", P[0])]
    ferm = x["farine"] - x["pertes"] - x["eau_evaporee"] + x["guar"] + x["zeolite"] + x["brumisation"]
    L += ["", f"Contrôle à {P[0]:g} t/h, variante a : farine − pertes − eau évaporée + enrobage + brumisation = {fr(ferm, 3)} t/h.", "",
          "## Emballage", "", "| | " + " | ".join(f"{p:g} t/h" for p in P) + " |", "|---|---:|---:|"]
    for nom, k, n in (("Boîtes par minute", "boites_min", 1), ("Colis par heure", "colis_h", 0), ("Palettes par heure", "palettes_h", 1)):
        L.append(f"| {nom} | " + " | ".join(fr(m[("a", p)][k], n) for p in P) + " |")
    q, g = d["cartons"], d["big_bags"]
    L += ["", "Réserves, au débit nominal :", "", f"- Boîtes à plat : {q['palettes']} palettes de {fr(q['par_palette'], 0)} boîtes, soit {fr(q['autonomie_h'], 0)} h.",
          f"- Gomme guar : un big bag de {cfg['big_bags']['guar_kg']} kg dure {fr(g['guar_h'], 1)} h. Zéolite : un big bag de {fr(cfg['big_bags']['zeolite_kg'], 0)} kg dure {fr(g['zeolite_h'], 1)} h."]
    b = bilan.boite(cfg)
    e = cfg["emballage"]
    if b["masse_max_kg"] < e["boite"]["masse_kg"]:
        L += ["", f"**Volume de la boîte : à corriger.** {e['boite']['longueur']} × {e['boite']['largeur']} × {e['boite']['hauteur']} mm font {fr(b['exterieur_l'], 1)} L à l'extérieur, mais environ {fr(b['interieur_l'], 1)} L à l'intérieur "
              f"avec un carton de {fr(e['boite']['epaisseur_carton'], 1)} mm. Il faut {fr(b['besoin_l'], 1)} L pour {e['boite']['masse_kg']:g} kg à {fr(cfg['produit']['densite_vrac_kg_l'], 2)} kg/L. "
              f"La boîte contiendrait donc au plus {fr(b['masse_max_kg'], 1)} kg. Solutions : hauteur d'au moins {b['hauteur_mini_mm']:.0f} mm, ou billes tassées à {fr(e['boite']['masse_kg'] / b['interieur_l'], 2)} kg/L.", ""]
    else:
        import copy
        c3 = copy.deepcopy(cfg)
        c3["emballage"]["boite"]["epaisseur_carton"] = 3.0
        L += ["", f"**Volume de la boîte : suffisant, mais sans marge.** {e['boite']['longueur']} × {e['boite']['largeur']} × {e['boite']['hauteur']} mm font {fr(b['exterieur_l'], 1)} L à l'extérieur et {fr(b['interieur_l'], 2)} L à l'intérieur "
              f"avec un carton de {fr(e['boite']['epaisseur_carton'], 1)} mm, soit {fr(b['masse_max_kg'], 2)} kg à {fr(cfg['produit']['densite_vrac_kg_l'], 2)} kg/L. "
              f"Avec un carton de 3 mm, il faudrait {math.ceil(bilan.boite(c3)['hauteur_mini_mm'])} mm de haut. Fixer la hauteur finale après avoir choisi le carton et mesuré la densité des billes.", ""]
    L += [
          "## Séchage", "", "| | " + " | ".join(f"{v}, {p:g} t/h" for v, p in col) + " |", "|---|" + "---:|" * len(col),
          "| Puissance thermique (MW) | " + " | ".join(fr(s[k]["kw"] / 1000) for k in col) + " |",
          f"| Part de la cogénération ({fr(cfg['cogeneration']['puissance_mw'], 1)} MW) | " + " | ".join(f"{s[k]['taux_cogeneration'] * 100:.0f} %" for k in col) + " |",
          "| Air chaud (m³/h) | " + " | ".join(fr(s[k]["air_m3_h"], 0) for k in col) + " |",
          "| Surface de bande nécessaire (m²) | " + " | ".join(fr(s[k]["surface_m2"], 0) for k in col) + " |", "",
          f"Sécheur modélisé : {fr(d['secheur_surface'], 1)} m², pour {fr(s[('a', P[1])]['surface_m2'], 0)} m² nécessaires en variante a. Hypothèse : {fr(cfg['secheur']['consommation_kwh_kg_eau'], 2)} kWh par kg d'eau et air à {cfg['cogeneration']['temperature_air']} °C.", ""]
    for v in "abc":
        q = bilan.debit_max(cfg, v, d["secheur_surface"])
        L.append(f"- Variante {v} : la chaleur permet {fr(q['chaleur'], 1)} t/h de produit, la bande {fr(q['bande'], 1)} t/h. Limite réelle : **{fr(min(q.values()), 1)} t/h**.")
    lim = min(bilan.debit_max(cfg, "b", d["secheur_surface"]).values())
    if lim < P[0]:
        L += ["", f"> **La variante b n'atteint pas {P[0]:g} t/h avec cette installation.** Il faudrait environ {fr(s[('b', P[0])]['kw'] / 1000, 1)} MW de chaleur et {fr(s[('b', P[0])]['surface_m2'], 0)} m² de bande."]
    L += ["", "## Ce qui limite la ligne", ""] + tableau_limites(cfg, d) + ["", "## Dimensionnement", "",
          f"- Broyeurs : {d['nb_broyeurs']} en service et {cfg['broyeur']['secours']} de secours, de {cfg['broyeur']['capacite_t_h']:g} t/h, pour {fr(m[('a', P[1])]['farine'])} t/h de farine.",
          f"- Mélangeur, refroidisseur, enrobeuse et doseurs : dimensionnés pour {c['auxiliaires_t_h']:g} t/h de produit fini.",
          f"- Presses à rouleaux : {cfg['formation']['a_presse']['nombre']} unités, {fr(d['billes_s'], 0)} billes par seconde au total, rouleaux à {fr(d['tr_min_rouleau'], 0)} tr/min ({fr(d['vitesse_rouleau_m_s'])} m/s).",
          f"- Densité visée d'une bille : {fr(d['densite_bille'])}, contre {fr(cfg['farine']['densite_kg_m3'] / 1000)} pour la farine en vrac.",
          f"- Sphéroniseurs (variantes b et c) : {d['nb_spheroniseurs']} disques de {cfg['formation']['b_extrusion']['diametre_disque']} mm.",
          f"- Séjour dans le sécheur : environ {d['residence_min']:.0f} min, à confirmer par essai.",
          f"- Stockage amont : {fr(d['amont_t'], 0)} t, soit {fr(d['amont_m3'], 0)} m³ pour {cfg['stockage_amont']['autonomie_h']} h. Livraisons : environ {fr(d['camions_jour'], 0)} camions de 90 m³ par jour.",
          f"- Silo tampon : {cfg['silo_tampon']['volume_m3']} m³, soit {fr(d['tampon_h'], 1)} h d'autonomie.",
          f"- Aspiration : {fr(d['aspiration_m3_h'], 0)} m³/h, {fr(d['filtre_m2'], 0)} m² de filtre, ventilateur de {d['kw_aspiration']:g} kW.",
          f"- Étincelles à l'entrée du filtre : {fr(et.distance_filtre_m, 1)} m entre détection et injection. À {va:g} m/s, il en faut au moins {fr(va * tr, 1)} pour un temps de réaction de {fr(tr * 1000, 0)} ms.", "",
          "## Budget et puissance par variante", "", "| | a | b | c |", "|---|---:|---:|---:|",
          "| Prix des machines (M€) | " + " | ".join("{} à {}".format(*(fr(x / 1000, 1) for x in budget(ligne, v))) for v in "abc") + " |",
          "| Puissance installée (kW) | " + " | ".join(fr(sum(x[2] for x in electricite(cfg, ligne, v)), 0) for v in "abc") + " |",
          "| Puissance absorbée (kW) | " + " | ".join(fr(sum(x[3] for x in electricite(cfg, ligne, v)), 0) for v in "abc") + " |", "",
          "Prix estimés, sans devis, avec le stockage amont de 24 h. Transport, montage, génie civil et bâtiment exclus. Puissances absorbées estimées à la capacité mécanique.", "",
          f"## Électricité (variante {cfg['formation']['variante']})", "", "| Machine | Quantité | Installée (kW) | Absorbée (kW) |", "|---|---:|---:|---:|"]
    el = electricite(cfg, ligne)
    for n, q, i, a in el:
        L.append(f"| {n} | {q} | {fr(i, 1)} | {fr(a, 1)} |")
    ti, ta = sum(r[2] for r in el), sum(r[3] for r in el)
    L += [f"| **Total** | | **{fr(ti, 0)}** | **{fr(ta, 0)}** |", "",
          f"Consommation : environ {fr(ta / P[1], 0)} kWh par tonne à {P[1]:g} t/h. La puissance absorbée est une estimation (70 % de la puissance installée quand elle n'est pas calculée).", "",
          "## Limites", "", "Bilan simplifié, à l'équilibre, sans pertes thermiques détaillées ni courbe de séchage. Les ratios viennent de `config.yaml` et sont des hypothèses à valider par essai ou par un fournisseur.", ""]
    return "\n".join(L)


def sommaire(cfg, ligne):
    """SOMMAIRE.md : la ligne en une page."""
    d, c, e, h = ligne.d, cfg["capacite"], cfg["emballage"], cfg["hall"]
    P, v = c["nominale_t_h"], cfg["formation"]["variante"]
    m = bilan.matiere(cfg, P, "a")
    s = bilan.sechage(cfg, m)
    el = electricite(cfg, ligne, "a")
    mx = {k: bilan.maximum(cfg, d, k) for k in "abc"}
    bu = {k: "{} à {} M€".format(*(fr(x / 1000, 1) for x in budget(ligne, k))) for k in "abc"}
    b, p = e["boite"], cfg["produit"]
    F = cfg["formation"]["c_granulation"]
    return "\n".join([
        "# Ligne Wood Pearl : sommaire", "", "Fichier généré par `python build.py`. Étude de concept, non certifiée.", "", "| | |", "|---|---|",
        f"| Débit | {P:g} t/h en marche normale, {fr(mx['a'][0], 1)} t/h au maximum calculé (à prouver par un essai de pressage) |",
        f"| Production | {fr(c['production_annuelle_t'], 0)} t par an, en {fr(c['production_annuelle_t'] / P, 0)} h de marche |",
        f"| Produit | billes de {fr(p['diametre_bille_mm'], 1)} mm, {p['humidite_sortie_secheur'] * 100:g} % d'humidité, {p['guar'] * 100:g} % de gomme guar, {p['zeolite'] * 100:g} % de zéolite |",
        f"| Emballage | boîte de {b['masse_kg']:g} kg ({b['longueur']} × {b['largeur']} × {b['hauteur']} mm), colis de {e['boites_par_colis']} boîtes, palette de {e['palette']['colis_par_couche'] * e['palette']['couches']} colis ({e['palette']['masse_kg']} kg) |",
        f"| Cadence à {P:g} t/h | {fr(m['boites_min'] * 60, 0)} boîtes et {fr(m['palettes_h'], 1)} palettes par heure |",
        f"| Bâtiment | hall de {h['longueur'] / 1000:g} × {h['largeur'] / 1000:g} × {h['hauteur'] / 1000:g} m, deux rangées, deux quais |",
        f"| Électricité | {fr(sum(x[2] for x in el), 0)} kW installés, {fr(sum(x[3] for x in el), 0)} kW absorbés à {c['mecanique_t_h']:g} t/h |",
        f"| Chaleur | {fr(s['kw'] / 1000)} MW, soit {s['taux_cogeneration'] * 100:.0f} % de la cogénération supposée ({fr(cfg['cogeneration']['puissance_mw'], 1)} MW) |",
        f"| Prix des machines | {bu['a']}, estimation sans devis |", "", "## Parcours de la matière", "",
        f"1. **Réception :** deux silos ({cfg['stockage_amont']['autonomie_h']} h), puis un silo tampon.",
        f"2. **Broyage :** {d['nb_broyeurs']} broyeurs de {cfg['broyeur']['capacite_t_h']:g} t/h en service, {cfg['broyeur']['secours']} de secours.",
        f"3. **Mélange** avec les fines et les bavures recyclées, dimensionné pour {c['auxiliaires_t_h']:g} t/h.",
        "4. **Formation des billes**, selon la variante ci-dessous.", f"5. **Séchage** sur {fr(d['secheur_surface'], 0)} m² de bande, à l'air de la cogénération ({cfg['cogeneration']['temperature_air']} °C).",
        f"6. **Refroidissement** ({c['auxiliaires_t_h']:g} t/h), puis retour au début de la rangée avant.", f"7. **Tamisage** ({cfg['tamis']['capacite_t_h']:g} t/h entrants), avec retour des fines au mélangeur.",
        f"8. **Enrobage** de gomme guar et de zéolite ({c['auxiliaires_t_h']:g} t/h), depuis des big bags.",
        f"9. **Mise en boîtes :** formeuse, doseuse et fermeuse à {cfg['cadences']['doseuse_boites_min']} boîtes/min.",
        f"10. **Fin de ligne :** regroupeuse et palettiseur à {cfg['cadences']['palettiseur_colis_h']} colis/h, banderoleuse, stockage, camion.", "", "## Les trois variantes", "",
        "| | a, presses à rouleaux | b, extrusion | c, granulation |", "|---|---|---|---|",
        "| Débit maximal | " + " | ".join(f"**{fr(mx[k][0], 1)} t/h**" for k in "abc") + " |", "| Ce qui limite | " + " | ".join(", ".join(mx[k][1]).lower() for k in "abc") + " |",
        "| Prix des machines | " + " | ".join(bu[k] for k in "abc") + " |",
        "| Puissance installée | " + " | ".join(fr(sum(x[2] for x in electricite(cfg, ligne, k)), 0) + " kW" for k in "abc") + " |",
        f"| Point faible | tenue des billes sans liant, non prouvée | farine à mouiller, beaucoup de chaleur | farine trop humide : {round((1 - F['facteur_humidite']) * 100)} % de débit en moins |", "",
        "## Sécurité", "", "Aspiration centrale et filtre extérieur avec évents, détection d'étincelles et extinction, zones ATEX, garde-corps, arrêts d'urgence, allées d'au moins 1 m.", "", "## À régler avant tout achat", "",
        "1. Essai de pressage avec la vraie farine, pour les variantes a et c.", "2. Chiffres réels de la cogénération.", "3. Épaisseur du carton, qui fixe la hauteur de la boîte.", "4. Étude ATEX par un spécialiste.", "5. Devis des fabricants.", ""])


if __name__ == "__main__":
    from assembly import Ligne
    cfg = charger()
    with open(os.path.join(RACINE, "calculs.md"), "w", encoding="utf-8") as f:
        f.write(rediger(cfg, Ligne(cfg)))
    print("calculs.md mis à jour")
