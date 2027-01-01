"""Recalcule calculs.md depuis config.yaml et essai.yaml. Usage : python calculs.py"""
import math
import os
from common import bilan
from common.config import LIANTS, RACINE, charger


def fr(v, n=2):
    return f"{v:,.{n}f}".replace(",", " ").replace(".", ",")


def electricite(cfg, ligne, variante=None):
    """Puissances par machine pour la configuration choisie : [(nom, quantité, installé, absorbé)]."""
    t, liens = {}, [0.0, 0.0, 0]
    for p in ligne.presents(variante):
        f = p.m.fiche
        ab = f["kw"] * 0.7 if f["kw_absorbe"] is None else f["kw_absorbe"]
        ab = min(ab, f["kw"])
        if p.liaison and p.m.etape == 12:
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


def de(liant):
    return LIANTS[liant][1]


def budget(ligne, variante=None):
    """Prix des machines pour une variante, avec le stockage amont de 24 h : (bas, haut) en k€."""
    f = [p.m.fiche["prix_keur"] for p in ligne.presents(variante, "silos")]
    return sum(x[0] for x in f), sum(x[1] for x in f)


def valeur(x):
    """Valeur d'un paramètre d'essai, mise en forme."""
    v, u = x["valeur"], x["unite"]
    if isinstance(v, str):
        return v
    if u == "%":
        return f"{v * 100:.4g} %".replace(".", ",")
    return f"{str(v).replace('.', ',')} {u}".strip()


def tableau_essai(cfg):
    """Valeurs à confirmer par les essais, avec leur source actuelle. La recette et les prix sont dans recette.md."""
    L = ["| Valeur | Aujourd'hui | Type | Source |", "|---|---:|---|---|"]
    return L + [f"| {x['nom']} | {valeur(x)} | {x['type']} | {x['source']} |" for x in cfg["essai_sources"].values() if x["groupe"] not in ("recette", "prix")]


def tableau_limites(cfg, d, variantes="g"):
    """Tableau « ce qui limite la ligne »."""
    L = []
    for v in variantes:
        mx, noms, suite, y = bilan.maximum(cfg, d, v)
        L += ["| Étape | Maximum (t/h) | Base du calcul |", "|---|---:|---|"]
        for nom, x, base, normal in bilan.limites(cfg, d, v):
            L.append(f"| {nom} | {'**' + fr(x, 1) + '**' if nom in noms else fr(x, 1) if normal else '(' + fr(x, 1) + ')'} | {base} |")
        L += ["", "En gras : ce qui limite la ligne. Entre parenthèses : cas particulier, qui ne limite pas la marche normale.", "",
              f"**Maximum de la ligne : {fr(mx, 1)} t/h**, limité par : {', '.join(noms).lower()}. Limite suivante : {suite.lower()}, {fr(y, 1)} t/h."]
    return L


def tableau_chaleur(cfg):
    """Chaleur, chaudière et bois, avec et sans récupération, pour chaque humidité comparée."""
    c = cfg["capacite"]
    P, X = c["nominale_t_h"], 6
    L = [f"| Humidité | Récupération | Eau évaporée, {P:g} / {X} t/h | Chaleur, {P:g} / {X} t/h (MW) | Chaudière pour {c['mecanique_t_h']:g} t/h (MW) | Bois à {P:g} t/h (t/h) | Bois par an (t) | Maximum sans chaudière (t/h) |", "|---:|---|---:|---:|---:|---:|---:|---:|"]
    ref = cfg["essai"]["humidite_billes_mouillees"]
    for h in sorted({*cfg["procede"]["humidites_comparees"], ref}):
        for r in (True, False):
            a, b = (bilan.sechage(cfg, bilan.matiere(cfg, p, "g", h), r) for p in (P, X))
            ea, eb = (bilan.matiere(cfg, p, "g", h)["eau_evaporee"] for p in (P, X))
            g = "**" if h == ref and r else ""
            cel = [f"{h * 100:g} %", "avec" if r else "sans", f"{fr(ea, 1)} / {fr(eb, 1)}", f"{fr(a['kw'] / 1000, 2)} / {fr(b['kw'] / 1000, 2)}", fr(bilan.chaudiere_kw(cfg, h, r) / 1000, 2), fr(a["bois_t_h"], 2), fr(bilan.bois_an(cfg, h, r), 0),
                   fr(bilan.debit_max_chaleur(cfg, cfg["cogeneration"]["puissance_mw"] * 1000, h, r), 1)]
            L.append("| " + " | ".join(f"{g}{x}{g}" for x in cel) + " |")
    return L


def tableau_volume(cfg):
    v, ref = bilan.vente_volume(cfg), cfg["produit"]["densite_reference_kg_l"]
    return ["| | Valeur |", "|---|---:|", f"| Litres par heure, à {cfg['capacite']['nominale_t_h']:g} t/h | {fr(v['litres_h'], 0)} |", f"| Litres par an, en {fr(v['heures'], 0)} h | {fr(v['litres_an'] / 1e6, 1)} millions |", f"| Boîtes de {cfg['emballage']['boite']['volume_l']:g} L par an | {fr(v['boites_an'] / 1e6, 2)} millions |",
            f"| Palettes par an | {fr(v['palettes_an'], 0)} |", f"| Camions de produit fini par an | {fr(v['camions_an'], 0)} |", f"| Produit pour ces boîtes, à {fr(cfg['essai']['densite_vrac_kg_l'], 2)} kg/L | {fr(v['produit_t'], 0)} t |",
            f"| Produit pour ces boîtes, à {fr(ref, 2)} kg/L | {fr(v['produit_ref_t'], 0)} t |", f"| **Farine de bois économisée par an** | **{fr(v['economie_t'], 0)} t** |"]


def rediger(cfg, ligne):
    d, c, e, b = ligne.d, cfg["capacite"], cfg["essai"], cfg["emballage"]
    et = next(p.m for p in ligne.poses if p.m.ident == "detection_etincelles")
    va, tr = cfg["aspiration"]["vitesse_conduits_m_s"], cfg["etincelles"]["temps_reaction_s"]
    P = (c["nominale_t_h"], 6.0, c["mecanique_t_h"])
    m = {p: bilan.matiere(cfg, p, "g") for p in P}
    s = {p: bilan.sechage(cfg, m[p]) for p in P}
    tete = lambda: ["| | " + " | ".join(f"{p:g} t/h" for p in P) + " |", "|---|" + "---:|" * len(P)]
    rang = lambda nom, f, n=2: f"| {nom} | " + " | ".join(fr(f(p), n) for p in P) + " |"
    L = ["# Bilans matière, eau et énergie", "", "Fichier généré par `python build.py` depuis `essai.yaml` et `config.yaml`. Ne pas le modifier à la main.", "",
         f"Régime nominal : {P[0]:g} t/h. Capacité des machines : {P[2]:g} t/h au minimum. À {P[0]:g} t/h, il faut {fr(c['production_annuelle_t'] / P[0], 0)} h de marche par an pour {fr(c['production_annuelle_t'], 0)} t.", "",
         "Procédé : granulation par croissance sur assiettes, puis séchage sur bande et enrobage à sec.", "", "## À confirmer par l'essai sur assiette", "", *tableau_essai(cfg), "", "Ces valeurs sont dans `essai.yaml`. Après un changement, `python build.py` recalcule tout.", "",
         "## Bilan matière (t/h)", "", *tete()]
    for nom, k in (("Farine livrée", "farine"), ("Pertes", "pertes"), ("Liant", "liant"), ("Eau ajoutée", "eau_ajoutee"), ("Fines sèches recyclées au mélangeur", "fines"), ("Grosses billes broyées, recyclées au mélangeur", "grosses"), ("Petites billes recyclées aux assiettes", "petites"),
                   ("Sortie du mélangeur", "melange"), ("Sortie des assiettes, tout-venant", "sortie_formation"), ("Billes mouillées vers le sécheur", "entree_secheur"), ("**Eau évaporée**", "eau_evaporee"), ("Sortie du sécheur", "sortie_secheur"), ("Billes sèches conformes", "billes"),
                   ("Gomme guar", "guar"), ("Zéolite", "zeolite"), ("Eau de brumisation", "brumisation"), ("**Produit fini**", "produit")):
        L.append(rang(nom, lambda p: m[p][k], 3 if m[P[0]][k] < 0.2 else 2))
    x = m[P[0]]
    ferm = x["farine"] - x["pertes"] + x["liant"] + x["eau_ajoutee"] - x["eau_evaporee"] + x["guar"] + x["zeolite"] + x["brumisation"]
    L += ["", f"Contrôle à {P[0]:g} t/h : farine − pertes + liant + eau ajoutée − eau évaporée + enrobage + brumisation = {fr(ferm, 3)} t/h.", "",
          f"**Taux de recyclage : {x['recyclage'] * 100:.0f} %** du débit utile. Les assiettes et le crible traitent donc {fr(1 + x['recyclage'], 2)} fois le débit de billes bonnes.", "",
          "## Bilan d'eau (t/h)", "", *tete(), rang("Eau de la farine", lambda p: m[p]["farine"] * cfg["farine"]["humidite"]), rang("Eau et solution de liant au mélangeur", lambda p: m[p]["eau_melangeur"]), rang("Eau et solution de liant sur les assiettes", lambda p: m[p]["eau_assiettes"]),
          rang("Eau évaporée au sécheur", lambda p: m[p]["eau_evaporee"]), rang("Eau dans le produit sec", lambda p: m[p]["billes"] * cfg["produit"]["humidite_sortie_secheur"]), "",
          f"Solution de liant : {fr(x['solution'] * 1000, 0)} L/h à {x['concentration'] * 100:.0f} % {de(e['liant'])}, à {P[0]:g} t/h.", "",
          "## Séchage et chaleur", "", *tableau_chaleur(cfg), "", f"En gras : le réglage actuel. Bois par an pour {fr(c['production_annuelle_t'], 0)} t de produit. La cogénération ({fr(cfg['cogeneration']['puissance_mw'], 1)} MW, à confirmer) fournit toujours la première part de la chaleur.", "",
          f"- **Récupération de chaleur :** {fr(bilan.kwh_par_kg(cfg, True), 2)} kWh par kg d'eau évaporée, contre {fr(bilan.kwh_par_kg(cfg, False), 2)} sans. Recirculation de {cfg['secheur']['part_recirculee'] * 100:.0f} % de l'air, échangeur à {cfg['secheur']['efficacite_echangeur'] * 100:.0f} % d'efficacité (hypothèses).",
          f"- **Chaudière installée :** {fr(d['chaudiere_kw'] / 1000, 2)} MW, marge de {cfg['chaudiere']['marge'] * 100:.0f} % comprise. Sans récupération, il faudrait {fr(d['chaudiere_sans_kw'] / 1000, 2)} MW.",
          f"- **Réserve :** place, dalle et raccordements pour {fr(d['reserve_kw'] / 1000, 1)} MW, soit le cas à {cfg['chaudiere']['reserve_humidite'] * 100:.0f} % d'humidité, même sans récupération.",
          f"- **Sécheur :** {cfg['secheur']['nombre_etages']} étages de {fr(d['secheur_long_bande'] / 1000, 1)} × {fr(cfg['secheur']['largeur_bande'] / 1000, 1)} m, soit {fr(d['secheur_surface'], 0)} m². Premier étage de croûtage : {cfg['secheur']['couche_croutage_mm']} mm de billes, air à {cfg['secheur']['temperature_croutage']} °C. Séjour : environ {d['sejour_secheur_min']:.0f} min.",
          f"- **Air :** {fr(d['secheur_air'], 0)} m³/h à travers les bandes à {P[2]:g} t/h, dont {fr(d['secheur_air_neuf'], 0)} d'air neuf.",
          "- **Pourquoi une bande :** les billes mouillées sont fragiles. Un lit fluidisé ou un tambour les brasserait et les casserait ; sur une bande, elles restent immobiles pendant que la croûte se forme.", "",
          "## Conditionnement et vente au volume", "", *tete(), rang("Boîtes par minute", lambda p: m[p]["boites_min"], 1), rang("Caisses par heure", lambda p: m[p]["colis_h"], 0), rang("Palettes par heure", lambda p: m[p]["palettes_h"], 1), "",
          f"- **Boîte :** {b['boite']['volume_l']:g} L, soit environ {fr(b['boite']['masse_kg'], 1)} kg à {fr(e['densite_vrac_kg_l'], 2)} kg/L. **Caisse :** {b['boites_par_colis']} boîtes, {b['colis']['longueur']} × {b['colis']['largeur']} × {b['colis']['hauteur']} mm, {fr(b['colis']['masse_kg'], 1)} kg.",
          f"- **Palette :** {b['palette']['colis']} caisses en {b['palette']['couches']} couches, {fr(b['palette']['hauteur_chargee'] / 1000, 2)} m de haut, {fr(b['palette']['masse_kg'], 0)} kg de produit.",
          f"- **Camion :** {bilan.palettes_par_camion(cfg)} palettes, soit {fr(bilan.palettes_par_camion(cfg) * (b['palette']['masse_kg'] + b['palette']['tare_kg']) / 1000, 1)} t. Environ {fr(m[P[0]]['camions_jour'], 0)} camions par jour en marche continue.",
          f"- **Marge des doseuses :** {cfg['cadences']['lignes']} lignes de {cfg['cadences']['doseuse_boites_min']} boîtes/min pour {fr(m[P[0]]['boites_min'], 0)} nécessaires à {P[0]:g} t/h, soit {(cfg['cadences']['lignes'] * cfg['cadences']['doseuse_boites_min'] / m[P[0]]['boites_min'] - 1) * 100:.0f} %. À {P[2]:g} t/h, il reste {(cfg['cadences']['lignes'] * cfg['cadences']['doseuse_boites_min'] / m[P[2]]['boites_min'] - 1) * 100:.0f} %.",
          f"- **Volume de la boîte :** {fr(bilan.boite(cfg)['interieur_l'], 2)} L à l'intérieur avec un carton de {fr(b['boite']['epaisseur_carton'], 1)} mm : tout juste {b['boite']['volume_l']:g} L.", "", *tableau_volume(cfg), "",
          "La vente au volume suppose que l'étiquette annonce des litres. Une bille plus légère absorbe aussi moins de liquide par litre : à vérifier pendant l'essai.", "",
          "## Ce qui limite la ligne", "", *tableau_limites(cfg, d), "", "Les vis, élévateurs et bandes ne sont pas dans ce tableau : leur débit doit être vérifié par le fabricant.", "", "## Dimensionnement", "",
          f"- Broyeurs : {d['nb_broyeurs_installes']} EcoPulser Twin de {cfg['broyeur']['capacite_t_h']:g} t/h (débit de la fiche) et {d['kw_broyeur']:g} kW, pour {fr(m[P[2]]['farine'])} t/h de farine. Un seul suffit au débit. **La finesse de {e['finesse_broyage_um']:g} µm n'est pas garantie** : la fiche vise la couche de surface de panneaux, à tamiser ensuite.",
          f"- Si l'essai donnait 60 kWh/t pour cette finesse, les deux machines limiteraient la ligne à {fr(2 * d['kw_broyeur'] / 60 / m[P[2]]['farine'] * P[2], 1)} t/h.",
          f"- Assiettes : {cfg['formation']['assiettes']['nombre']} de {fr(cfg['formation']['assiettes']['diametre'] / 1000, 1)} m, {fr(d['charge_assiette_kg'], 0)} kg de billes chacune, séjour d'environ {d['sejour_assiette_min']:.0f} min.",
          f"- Échangeur à plaques : {fr(d['echangeur']['surface_dessinee'], 0)} m², {fr(d['refroidisseur_m3'], 1)} m³ de billes. À {P[0]:g} t/h, l'eau reprend {fr(bilan.chaleur_billes(cfg, m[P[0]])[0], 0)} kW, dont {fr(bilan.chaleur_billes(cfg, m[P[0]])[1], 0)} kW de gain net au séchage, soit {fr(bilan.chaleur_billes(cfg, m[P[0]])[1] / s[P[0]]['kw'] * 100, 1)} % de sa chaleur.",
          f"- Stockage automatique : {d['stockage']['places']} places, soit {fr(d['stockage']['autonomie_h'], 1)} h ; environ {fr(d['stockage']['cycles_h'], 0)} palettes/h rangées et autant sorties, pour {fr(m[P[2]]['palettes_h'], 1)} nécessaires à {P[2]:g} t/h.",
          f"- Caisses de trois boîtes : {fr(d['caisses']['an'] / 1e6, 2)} millions par an, soit environ {fr(d['caisses']['palettes_jour'], 0)} palettes de caisses à plat par jour de marche continue. Leur réserve n'est pas dessinée.",
          f"- Enrobeuse : tambour de {fr(d['enrobeuse_m3'], 1)} m³.",
          f"- Stockage amont : {fr(d['amont_t'], 0)} t, soit {fr(d['amont_m3'], 0)} m³ pour {cfg['stockage_amont']['autonomie_h']} h. Environ {fr(d['camions_jour'], 0)} livraisons de 90 m³ par jour. Silo tampon : {fr(d['tampon_h'], 1)} h.",
          f"- Boîtes à plat : {d['cartons']['palettes']} palettes, soit {fr(d['cartons']['autonomie_h'], 0)} h. Silo de bois : {d['silo_bois_m3']} m³, soit environ {cfg['chaudiere']['autonomie_silo_h']} h.",
          f"- Aspiration : {fr(d['aspiration_m3_h'], 0)} m³/h, {fr(d['filtre_m2'], 0)} m² de filtre, ventilateur de {d['kw_aspiration']:g} kW.",
          f"- Étincelles à l'entrée du filtre : {fr(et.distance_filtre_m, 1)} m entre détection et injection. À {va:g} m/s, il en faut au moins {fr(va * tr, 1)} pour un temps de réaction de {fr(tr * 1000, 0)} ms.", "",
          "## Budget", "", "Prix des machines : **{} à {} M€**.".format(*(fr(v / 1000, 1) for v in budget(ligne, "g"))) + " Estimation sans devis, avec le stockage amont de 24 h. Transport, montage, génie civil et bâtiment exclus.", "",
          "## Électricité", "", "| Machine | Quantité | Installée (kW) | Absorbée (kW) |", "|---|---:|---:|---:|"]
    el = electricite(cfg, ligne, "g")
    L += [f"| {n} | {q} | {fr(i, 1)} | {fr(a, 1)} |" for n, q, i, a in el]
    ti, ta = sum(r[2] for r in el), sum(r[3] for r in el)
    pp, _, _, _ = bilan.maximum(cfg, d, "p")
    L += [f"| **Total** | | **{fr(ti, 0)}** | **{fr(ta, 0)}** |", "", f"Consommation : environ {fr(ta / P[2], 0)} kWh par tonne à {P[2]:g} t/h. La puissance absorbée est une estimation (70 % de la puissance installée quand elle n'est pas calculée).", "",
          "## Presses à rouleaux, à l'essai", "", f"Gardées dans le modèle, masquées par défaut. Elles forment des lentilles et non des billes. Maximum calculé : {fr(pp, 1)} t/h, non prouvé pour du bois.", "",
          "## Limites", "", "Bilan simplifié, à l'équilibre, sans courbe de séchage. Les ratios viennent de `essai.yaml` et `config.yaml` : ce sont des hypothèses à valider par essai ou par un fournisseur.", ""]
    return "\n".join(L)


def sommaire(cfg, ligne):
    """SOMMAIRE.md : la ligne en une page."""
    d, c, e, h, E = ligne.d, cfg["capacite"], cfg["emballage"], cfg["hall"], cfg["essai"]
    P = c["nominale_t_h"]
    m, p = d["n"], cfg["produit"]
    s = bilan.sechage(cfg, m)
    el = electricite(cfg, ligne, "g")
    mx, noms, *_ = bilan.maximum(cfg, d, "g")
    v = bilan.vente_volume(cfg)
    b, a = e["boite"], cfg["formation"]["assiettes"]
    cog = cfg["cogeneration"]["puissance_mw"] * 1000
    from common.bilan_ligne import debit_possible
    w = E["humidite_probable"]
    y, qui = debit_possible(cfg, d, w)
    alerte = [f"> **Attention :** ces chiffres supposent des billes à {E['humidite_billes_mouillees'] * 100:g} % d'humidité à la sortie des assiettes. Elles seront sans doute plus proches de {w * 100:.0f} %. La ligne dessinée ne ferait alors que **{fr(y, 1)} t/h** (limite : {qui.lower()}). Voir `bilan_ligne.md`.", ""] if y < mx - .05 else []
    return "\n".join([
        "# Ligne Wood Pearl : sommaire", "", "Fichier généré par `python build.py`. Étude de concept, non certifiée.", "", *alerte, "| | |", "|---|---|",
        f"| Débit | {P:g} t/h en marche normale, {fr(mx, 1)} t/h au maximum calculé (limite : {', '.join(noms).lower()}) |", f"| Production | {fr(c['production_annuelle_t'], 0)} t par an, en {fr(v['heures'], 0)} h de marche |",
        f"| Produit | billes de {fr(p['diametre_bille_mm'], 1)} mm, {fr(bilan.humidite_produit(cfg) * 100, 0)} % d'humidité en boîte, {fr(E['densite_vrac_kg_l'], 2)} kg/L |", f"| Recette | farine de bois, {valeur(dict(valeur=E['dosage_liant'], unite='%'))} de liant ({LIANTS[E['liant']][0]}), {valeur(dict(valeur=p['guar'], unite='%'))} de gomme guar, {valeur(dict(valeur=p['zeolite'], unite='%'))} de zéolite ; détails dans `recette.md` |",
        f"| Boîte | {b['volume_l']:g} L, environ {fr(b['masse_kg'], 1)} kg ({b['longueur']} × {b['largeur']} × {b['hauteur']} mm) |", f"| Caisse et palette | {e['boites_par_colis']} boîtes par caisse ; {e['palette']['colis']} caisses et {fr(e['palette']['masse_kg'], 0)} kg par palette ; {bilan.palettes_par_camion(cfg)} palettes par camion |",
        f"| Cadence à {P:g} t/h | {fr(m['boites_min'], 0)} boîtes par minute, {fr(m['palettes_h'], 1)} palettes par heure |", f"| Vente au volume | {fr(v['litres_an'] / 1e6, 0)} millions de litres et {fr(v['boites_an'] / 1e6, 1)} millions de boîtes par an |",
        f"| Bois économisé | {fr(v['economie_t'], 0)} t de farine par an, par rapport à {fr(p['densite_reference_kg_l'], 2)} kg/L pour les mêmes boîtes |", f"| Chaleur à {P:g} t/h | {fr(s['kw'] / 1000)} MW avec récupération, {fr(bilan.sechage(cfg, m, False)['kw'] / 1000)} MW sans |",
        f"| Chaudière biomasse | {fr(d['chaudiere_kw'] / 1000, 2)} MW, {fr(d['bois_t_h'], 2)} t/h de bois, environ {fr(bilan.bois_an(cfg), 0)} t par an |", f"| Sans la chaudière | {fr(bilan.debit_max_chaleur(cfg, cog), 1)} t/h au maximum |", f"| Bâtiment | hall de {h['longueur'] / 1000:g} × {h['largeur'] / 1000:g} × {h['hauteur'] / 1000:g} m, chaufferie dehors |",
        f"| Électricité | {fr(sum(x[2] for x in el), 0)} kW installés, {fr(sum(x[3] for x in el), 0)} kW absorbés à {c['mecanique_t_h']:g} t/h |", "| Prix des machines | {} à {} M€, estimation sans devis |".format(*(fr(x / 1000, 1) for x in budget(ligne, "g"))), "",
        "## Parcours de la matière", "", f"1. **Réception :** fosse, deux silos ({cfg['stockage_amont']['autonomie_h']} h), silo tampon.", f"2. **Broyage :** {d['nb_broyeurs_installes']} EcoPulser Twin (ondes de choc). Un seul suffit au débit. Finesse visée : {E['finesse_broyage_um']:g} µm, à prouver.",
        f"3. **Mélange humide :** eau et {LIANTS[E['liant']][0]}, avec les billes et les fines recyclées.", f"4. **Granulation :** {a['nombre']} assiettes de {fr(a['diametre'] / 1000, 1)} m. Les billes grossissent en roulant.", f"5. **Classement :** {E['part_bonnes'] * 100:.0f} % de billes bonnes ; les petites retournent aux assiettes, les grosses sont broyées.",
        f"6. **Séchage :** {fr(d['secheur_surface'], 0)} m² de bande sur {cfg['secheur']['nombre_etages']} étages, de {E['humidite_billes_mouillees'] * 100:g} % à {p['humidite_sortie_secheur'] * 100:g} %.", "7. **Refroidissement** entre des plaques à eau ; l'eau chaude préchauffe l'air du sécheur. Puis tamis final.", "8. **Enrobage à sec** de gomme guar et de zéolite.",
        f"9. **Conditionnement :** {cfg['cadences']['lignes']} lignes identiques, de la formeuse à la banderoleuse.", f"10. **Stockage et chargement automatiques** : {d['stockage']['places']} places, transstockeur, camion chargé d'un coup. Aucun chariot.", "", "## À confirmer par l'essai sur assiette", "",
        "> **Encadré.** Toute la ligne dépend de ces valeurs. Elles sont dans `essai.yaml` ; après l'essai, les corriger puis lancer `python build.py`.", ">", *("> " + l for l in tableau_essai(cfg)), "", "## Ce qui limite la ligne", "", *tableau_limites(cfg, d), "",
        "## Sécurité", "", "Aspiration centrale et filtre extérieur avec évents, clapets anti-explosion, détection d'étincelles et extinction, zones ATEX, garde-corps, arrêts d'urgence, allées d'au moins 1 m. Le broyage fin rend la poussière plus explosive : l'étude ATEX est à refaire pour cette finesse.", "",
        "## Documents", "", "- `recette.md` : recette, replis, coûts et sources.", "- `bilan_ligne.md` : humidité, température, débits, chaleur et électricité à chaque étape.", "- `parametres_machines.yaml` : réglages de départ de chaque machine.", "- `plan_essais.md` et `fiche_essais.csv` : essais à faire et fiche à remplir.", "",
        "## À régler avant tout achat", "", "1. Essai sur assiette avec la vraie farine : humidité, densité, solidité et classement.", "2. Essai de l'EcoPulser avec la vraie farine, à 19 % d'humidité : finesse obtenue et énergie.", "3. Chiffres réels de la cogénération.", "4. Essai de séchage sur un lit de billes mouillées.", "5. Permis et émissions de la chaudière.", "6. Étude ATEX par un spécialiste.", "7. Devis des fabricants.", ""])


if __name__ == "__main__":
    from assembly import Ligne
    c = charger()
    with open(os.path.join(RACINE, "calculs.md"), "w", encoding="utf-8") as f:
        f.write(rediger(c, Ligne(c)))
