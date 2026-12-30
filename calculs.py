"""Recalcule calculs.md depuis config.yaml. Usage : python calculs.py"""
import math
import os
from common import bilan
from common.config import RACINE, charger


def fr(v, n=2):
    return f"{v:,.{n}f}".replace(",", " ").replace(".", ",")


def electricite(cfg, ligne):
    """Puissances par machine pour la configuration choisie : [(nom, quantité, installé, absorbé)]."""
    t, liens = {}, [0.0, 0.0, 0]
    for p in ligne.presents():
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


def rediger(cfg, ligne):
    d, c = ligne.d, cfg["capacite"]
    et = next(p.m for p in ligne.poses if p.m.ident == "detection_etincelles")
    va, tr = cfg["aspiration"]["vitesse_conduits_m_s"], cfg["etincelles"]["temps_reaction_s"]
    P = (c["nominale_t_h"], c["mecanique_t_h"])
    m = {(v, p): bilan.matiere(cfg, p, v) for v in "ab" for p in P}
    s = {k: bilan.sechage(cfg, x) for k, x in m.items()}
    col = [("a", P[0]), ("a", P[1]), ("b", P[0]), ("b", P[1])]
    L = ["# Bilan matière et énergie", "", "Fichier généré par `python calculs.py` depuis `config.yaml`. Ne pas le modifier à la main.", "",
         f"Régime nominal : {P[0]:g} t/h. Capacité mécanique : {P[1]:g} t/h. À {P[0]:g} t/h, il faut {fr(c['production_annuelle_t'] / P[0], 0)} h de marche par an pour {fr(c['production_annuelle_t'], 0)} t.", "",
         "- **Variante a** : presses à rouleaux, sans réhumidification.", f"- **Variante b** : extrusion et sphéronisation, pâte à {cfg['formation']['b_extrusion']['humidite_pate'] * 100:.0f} % d'humidité.", "",
         "## Bilan matière (t/h)", "", "| Flux | " + " | ".join(f"{v}, {p:g} t/h" for v, p in col) + " |", "|---|" + "---:|" * 4]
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
          "## Séchage", "", "| | " + " | ".join(f"{v}, {p:g} t/h" for v, p in col) + " |", "|---|" + "---:|" * 4,
          "| Puissance thermique (MW) | " + " | ".join(fr(s[k]["kw"] / 1000) for k in col) + " |",
          f"| Part de la cogénération ({fr(cfg['cogeneration']['puissance_mw'], 1)} MW) | " + " | ".join(f"{s[k]['taux_cogeneration'] * 100:.0f} %" for k in col) + " |",
          "| Air chaud (m³/h) | " + " | ".join(fr(s[k]["air_m3_h"], 0) for k in col) + " |",
          "| Surface de bande nécessaire (m²) | " + " | ".join(fr(s[k]["surface_m2"], 0) for k in col) + " |", "",
          f"Sécheur modélisé : {fr(d['secheur_surface'], 1)} m², pour {fr(s[('a', P[1])]['surface_m2'], 0)} m² nécessaires en variante a. Hypothèse : {fr(cfg['secheur']['consommation_kwh_kg_eau'], 2)} kWh par kg d'eau et air à {cfg['cogeneration']['temperature_air']} °C.", ""]
    for v in "ab":
        q = bilan.debit_max(cfg, v, d["secheur_surface"])
        L.append(f"- Variante {v} : la chaleur permet {fr(q['chaleur'], 1)} t/h de produit, la bande {fr(q['bande'], 1)} t/h. Limite réelle : **{fr(min(q.values()), 1)} t/h**.")
    lim = min(bilan.debit_max(cfg, "b", d["secheur_surface"]).values())
    if lim < P[0]:
        L += ["", f"> **La variante b n'atteint pas {P[0]:g} t/h avec cette installation.** Il faudrait environ {fr(s[('b', P[0])]['kw'] / 1000, 1)} MW de chaleur et {fr(s[('b', P[0])]['surface_m2'], 0)} m² de bande."]
    L += ["", "## Ce qui limite la ligne (variante a)", "", "Débit maximal de produit fini permis par chaque étape.", "", "| Étape | Maximum (t/h) | Base du calcul |", "|---|---:|---|"]
    lim = bilan.limites(cfg, d)
    marche = [x for x in lim if "panne" not in x[0] and "3e" not in x[0]]
    mini = marche[0][1]
    for nom, v, base in lim:
        L.append(f"| {nom} | {'**' if v < mini + 0.005 and 'panne' not in nom else ''}{fr(v, 1)}{'**' if v < mini + 0.005 and 'panne' not in nom else ''} | {base} |")
    goulots = [x[0].lower() for x in marche if x[1] < mini + 0.005]
    suite = next(x for x in marche if x[1] >= mini + 0.005)
    L += ["", f"**Maximum de la ligne : {fr(mini, 1)} t/h**, limité par : {', '.join(goulots)}. Limite suivante : {suite[0].lower()}, {fr(suite[1], 1)} t/h.",
          "Les vis, élévateurs et bandes ne sont pas dans ce tableau : leur débit doit être vérifié par le fabricant.", "", "## Dimensionnement", "",
          f"- Broyeurs : {d['nb_broyeurs']} unités de {cfg['broyeur']['capacite_t_h']:g} t/h pour {fr(m[('a', P[1])]['farine'])} t/h de farine.",
          f"- Presses : {cfg['formation']['a_presse']['nombre']} unités, {fr(d['billes_s'], 0)} billes par seconde au total, rouleaux à {fr(d['tr_min_rouleau'], 0)} tr/min ({fr(d['vitesse_rouleau_m_s'])} m/s).",
          f"- Densité visée d'une bille : {fr(d['densite_bille'])}, contre {fr(cfg['farine']['densite_kg_m3'] / 1000)} pour la farine en vrac.",
          f"- Sphéroniseurs (variante b) : {d['nb_spheroniseurs']} disques de {cfg['formation']['b_extrusion']['diametre_disque']} mm.",
          f"- Séjour dans le sécheur : environ {d['residence_min']:.0f} min, à confirmer par essai.",
          f"- Stockage amont : {fr(d['amont_t'], 0)} t, soit {fr(d['amont_m3'], 0)} m³ pour {cfg['stockage_amont']['autonomie_h']} h. Livraisons : environ {fr(d['camions_jour'], 0)} camions de 90 m³ par jour.",
          f"- Silo tampon : {cfg['silo_tampon']['volume_m3']} m³, soit {fr(d['tampon_h'], 1)} h d'autonomie.",
          f"- Aspiration : {fr(d['aspiration_m3_h'], 0)} m³/h, {fr(d['filtre_m2'], 0)} m² de filtre, ventilateur de {d['kw_aspiration']:g} kW.",
          f"- Étincelles à l'entrée du filtre : {fr(et.distance_filtre_m, 1)} m entre détection et injection. À {va:g} m/s, il en faut au moins {fr(va * tr, 1)} pour un temps de réaction de {fr(tr * 1000, 0)} ms.", "",
          f"## Électricité (variante {cfg['formation']['variante']})", "", "| Machine | Quantité | Installée (kW) | Absorbée (kW) |", "|---|---:|---:|---:|"]
    el = electricite(cfg, ligne)
    for n, q, i, a in el:
        L.append(f"| {n} | {q} | {fr(i, 1)} | {fr(a, 1)} |")
    ti, ta = sum(r[2] for r in el), sum(r[3] for r in el)
    L += [f"| **Total** | | **{fr(ti, 0)}** | **{fr(ta, 0)}** |", "",
          f"Consommation : environ {fr(ta / P[1], 0)} kWh par tonne à {P[1]:g} t/h. La puissance absorbée est une estimation (70 % de la puissance installée quand elle n'est pas calculée).", "",
          "## Limites", "", "Bilan simplifié, à l'équilibre, sans pertes thermiques détaillées ni courbe de séchage. Les ratios viennent de `config.yaml` et sont des hypothèses à valider par essai ou par un fournisseur.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    from assembly import Ligne
    cfg = charger()
    with open(os.path.join(RACINE, "calculs.md"), "w", encoding="utf-8") as f:
        f.write(rediger(cfg, Ligne(cfg)))
    print("calculs.md mis à jour")
