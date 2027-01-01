"""Vérifications d'ingénierie : chaque valeur calculée est comparée à une limite usuelle, fixée avant de voir le résultat. Écrit verifications.md.

Une vérification qui échoue se corrige en changeant la machine, jamais en déplaçant la limite.
"""
import math
from common.bilan import boite, palettes_par_camion, vitesse_critique

MIN, MAX = "min", "max"
G = 9.81


def debits(d):
    """Débit volumique de chaque convoyeur, en m³/h, à la capacité mécanique. Réception : un camion de 90 m³ à l'heure."""
    a, w, sec = d["a"], d["dens_mouillee_kg_m3"] / 1000, d["m3_h"] * d["a"]["produit"] / d["x"]["produit"]
    farine, mel = a["farine_m3_h"], 0.35                       # t/m³ du mélange humide, hypothèse
    bon = a["entree_secheur"] / w
    r = {k: 90.0 for k in ("elev_reception", "vis_reception", "vis_repartition", "vis_silos")}
    r.update({k: farine for k in ("elev_tampon", "convoyeur_amont", "convoyeur_pellets", "elev_broyeurs", "vis_broyeurs", "elev_melangeur")})
    r.update(vis_melange=a["melange"] / mel, elev_formation=a["entree_formation"] / mel, bande_alimentation=a["entree_formation"] / mel, bande_collecte=a["sortie_formation"] / w,
             bande_collecte_2=a["sortie_formation"] / w, z_crible=a["sortie_formation"] / w, z_secheur_g=bon, bande_petites_2=a["petites"] / w, bande_grosses_2=a["grosses"] / mel, vis_recyclage=a["grosses"] / mel,
             z_refroidisseur=sec, z_transfert=sec, bande_transfert_1=sec, bande_transfert_2=sec, bande_transfert_3=sec, z_remplissage=sec, bande_ligne_2=sec / 2)
    return r


def verifier(ligne):
    """Liste de (domaine, vérification, valeur, limite, unité, sens, base, source)."""
    cfg, d = ligne.cfg, ligne.d
    M = {p.m.ident: p.m for p in ligne.poses}
    r = []
    v = lambda *a: r.append(a)
    # ---------- assiettes ----------
    s = cfg["formation"]["assiettes"]
    D, b = s["diametre"] / 1000, math.radians(s["inclinaison"])
    nc = vitesse_critique(D, s["inclinaison"])
    v("Assiettes", "Vitesse, part de la vitesse critique", s["vitesse_tr_min"] / nc * 100, 75, "%", MAX, f"au-delà, les billes collent au rebord ; vitesse critique {nc:.1f} tr/min", "usage des granulateurs à assiette")
    v("Assiettes", "Vitesse, part de la vitesse critique (mini)", s["vitesse_tr_min"] / nc * 100, 45, "%", MIN, "en dessous, les billes glissent sans rouler", "usage des granulateurs à assiette")
    w = s["vitesse_tr_min"] * math.pi / 30
    P = 2 * d["charge_assiette_kg"] * G * math.sin(b) * .6 * D / 2 * w / 1000 / .85
    v("Assiettes", "Puissance pour soulever une charge double", P, s["puissance_kw"] * .8, "kW", MAX, "charge doublée (croûte collée), bras de levier 0,6 R, rendement 0,85 ; racleurs non comptés", "calcul")
    # ---------- broyage ----------
    q, e_ = cfg["broyeur"], cfg["essai"]["energie_broyage_kwh_t"]
    v("Broyage", "Débit d'un seul EcoPulser", d["capacite_broyeur"], d["a"]["farine"], "t/h", MIN, "débit total de la fiche, pour la couche de surface de panneaux ; **ne prouve pas la finesse**", "fiche du fabricant")
    v("Broyage", "Charge des moteurs, une machine seule", d["a"]["farine"] * e_ / d["kw_broyeur"] * 100, 95, "%", MAX, f"{e_:g} kWh/t ; à {d['nb_broyeurs_installes'] * d['kw_broyeur'] * .95 / d['a']['farine']:.0f} kWh/t mesurés, les deux machines ne suffiraient plus".replace(".", ","), "essai.yaml")
    v("Broyage", "Vitesse des rotors", q["vitesse_tr_min"], 3500, "tr/min", MAX, "plage de 2 800 à 3 500 tr/min", "fiche du fabricant")
    e_, r_ = d["echangeur"], cfg["refroidisseur"]
    # ---------- refroidisseur à plaques ----------
    v("Échangeur à plaques", "Surface de plaques", e_["surface_dessinee"], e_["surface_m2"], "m²", MIN, f"{e_['kw']:.0f} kW, {e_['h']:.1f} W/m²/K, écart moyen de {e_['dt']:.1f} °C, au débit des auxiliaires".replace(".", ","), "calcul de conduction ; conductivité du lit à mesurer")
    v("Échangeur à plaques", "Passage entre plaques, en diamètres de bille", r_["ecart_plaques"] / cfg["produit"]["diametre_bille_mm"], 3.5, "fois", MIN, "les billes ne doivent pas former de voûte ; plage courante de 20 à 40 mm", "usage des échangeurs à plaques pour vrac")
    v("Échangeur à plaques", "Vitesse de descente des billes", e_["hauteur"] / 1000 / (e_["volume_billes"] / d["m3_h"] * 60), 0.4, "m/min", MAX, "lit serré, sans frottement fort", "environ 0,3 m/min pour les pellets de bois, d'après un fabricant")
    v("Échangeur à plaques", "Eau dans les tubes DN 50", e_["eau_m3_h"] / 3600 / (math.pi * .027 ** 2), 1.5, "m/s", MAX, f"{e_['eau_m3_h']:.1f} m³/h".replace(".", ","), "calcul")
    # ---------- convoyeurs ----------
    Q = debits(d)
    for i, q_ in Q.items():
        m = M.get(i)
        if m is None:
            continue
        if hasattr(m, "spire"):
            dia = 2 * m.spire / 1000
            n = q_ / (math.pi / 4 * dia ** 2 * dia * 60 * .45)
            v("Convoyeurs", f"{m.nom} : vitesse nécessaire", n, 110 if dia < .35 else 95, "tr/min", MAX, f"{q_:.0f} m³/h, Ø {dia * 1000:.0f} mm, remplissage 45 %, pas égal au diamètre", "usage des vis pour poudres légères")
        elif hasattr(m, "elev"):
            e = m.elev
            c = e["godet"][0] * e["godet"][1] * e["godet"][2] / 1e9 * .7 * .65 / (e["pas"] / 1000) * e["v"] * 3600
            v("Convoyeurs", f"{m.nom} : capacité", c, q_, "m³/h", MIN, f"godets de {e['godet'][1]} mm tous les {e['pas']} mm, remplis à 65 %, {e['v']:g} m/s".replace(".", ","), "calcul")
            v("Convoyeurs", f"{m.nom} : vitesse", e["v"], 1.0, "m/s", MAX, "faible risque d'étincelle jusqu'à 1 m/s", "usage ATEX, à confirmer par le spécialiste")
        elif hasattr(m, "tapis"):
            b_ = .9 * m.tapis / 1000 - .05
            v("Convoyeurs", f"{m.nom} : vitesse nécessaire", q_ / 3600 / (b_ ** 2 / 4 * math.tan(math.radians(20))), 1.2, "m/s", MAX, f"{q_:.0f} m³/h, bande plate de {m.tapis} mm, talus dynamique de 20°", "calcul")
    # ---------- air et chaleur ----------
    g, sec = d["gaines"], cfg["secheur"]
    vm = sec["vitesse_gaines_m_s"]
    rond = lambda q, ray: q / 3600 / (math.pi * (ray / 1000) ** 2)
    rec = sec["part_recirculee"] if sec["recuperation"] else 0
    for nom, vit in (("Gaine d'air chaud", d["secheur_air"] / 3600 / (g["larg"] * g["haut"] / 1e6)), ("Extraction d'air humide, chaque gaine", rond(g["humide_m3_h"] / 2, g["extraction"])),
                     ("Air humide vers l'échangeur", rond(g["humide_m3_h"] * (1 - rec), g["echangeur"])), ("Air recirculé", rond(g["humide_m3_h"] * rec, g["recircule"]))):
        v("Air et chaleur", nom, vit, vm, "m/s", MAX, "perte de charge et bruit", "usage en ventilation industrielle")
    v("Air et chaleur", "Air à travers les bandes du sécheur", d["secheur_air"] / 3600 / d["secheur_surface"] * 1.0, 0.8, "m/s", MAX, "les billes ne doivent pas se soulever", "calcul, air réparti sur toute la surface")
    kw = d["chaudiere_kw"]
    fum = kw / cfg["chaudiere"]["rendement"] / cfg["chaudiere"]["pci_kwh_kg"] * 9.5 / (353 / 433)
    v("Air et chaleur", "Fumées dans la cheminée", rond(fum, 330), 15, "m/s", MAX, f"{fum:.0f} m³/h à 160 °C, 9,5 kg de fumées par kg de bois", "calcul")
    v("Air et chaleur", "Eau chaude de la chaudière", kw / (4.19 * 25) / 960 / (math.pi * .085 ** 2), 2.0, "m/s", MAX, "écart de 25 °C entre départ et retour, tube de 170 mm", "calcul")
    # ---------- écoulement des poudres ----------
    for m in M.values():
        for nom, ang, haut in getattr(m, "pentes", []):
            fin = m.ident in ("filtre", "enrobeuse", "big_bags", "station_liant", "tamis", "chaudiere") and "billes" not in nom
            if haut > 200:
                v("Écoulement", f"{m.nom} : {nom[0].lower() + nom[1:]}", ang, 55 if fin else 40, "°", MIN, "pente de la paroi la moins raide ; " + ("poudre" if fin else "billes"), "usage des trémies")
    # ---------- structure et manutention ----------
    I, E_, q_, l = 364e4, 210000, 2.5e-3 * 440, 3000
    v("Structure", "Flèche d'une rive de passerelle", 5 * q_ * l ** 4 / 384 / E_ / I, l / 200, "mm", MAX, "UPN 120, portée 3 m, 250 kg/m²", "EN 1993, EN ISO 14122")
    p, h = cfg["emballage"]["palette"], cfg["hall"]
    pied = (h["niveaux_rayonnage"] - 1) * 3 * (p["masse_kg"] + p["tare_kg"]) / 2 * 1.1
    v("Structure", "Pression sous un pied de rayonnage", pied * G / 170 ** 2, 8, "MPa", MAX, f"{pied:.0f} kg par pied, platine de 170 mm, dalle C25/30", "EN 1992")
    st, s_, g_ = d["stockage"], cfg["stockage_auto"], ligne.geo
    v("Manutention", "Palettes rangées et sorties par le transstockeur", st["cycles_h"] * .85, d["a"]["palettes_h"], "par h", MIN, f"cycle double de {st['cycle_s']:.0f} s, taux de marche de 85 %", "calcul simplifié")
    v("Manutention", "Largeur de l'allée du transstockeur", s_["allee"], p["longueur"] + 2 * 100, "mm", MIN, "palette de 1 200 mm en travers et 100 mm de jeu de chaque côté", "usage des transstockeurs")
    v("Manutention", "Hauteur libre sous plafond", h["hauteur"] - (g_.zm + 80), 500, "mm", MIN, "du haut du rayonnage à la charpente ; sprinklers et éclairage à contourner", "à confirmer avec l'assureur")
    v("Manutention", "Jeu sous le rail haut, palette levée au dernier niveau", g_.zm - 130 - (g_.z(g_.niv - 1) + 90 + p["hauteur_chargee"]), 100, "mm", MIN, "palette soulevée de 90 mm par les fourches", "calcul")
    v("Manutention", "Préparation d'un camion par le transstockeur", st["preparation_min"], palettes_par_camion(cfg) / d["a"]["palettes_h"] * 60 * .85, "min", MAX, "doit être plus courte que la production d'un camion", "calcul")
    v("Manutention", "Longueur du plateau de chargement", g_.fin - g_.xp, 11 * p["longueur"], "mm", MIN, "33 palettes : 11 rangs de 3", "calcul")
    v("Emballage", "Jeu en longueur dans la caisse", cfg["emballage"]["colis"]["longueur"] - 2 * cfg["emballage"]["colis"]["epaisseur_carton"] - 3 * cfg["emballage"]["boite"]["largeur"], 3, "mm", MIN, "trois boîtes côte à côte", "calcul")
    v("Emballage", "Volume intérieur d'une boîte", boite(cfg)["interieur_l"], cfg["emballage"]["boite"]["volume_l"], "L", MIN, "carton de 1,5 mm", "calcul")
    # ---------- explosion : ordre de grandeur ----------
    B = (3.264e-5 * 9 * 150 * .3 ** -.569) * 1.0
    r_, rt = cfg["stockage_amont"]["diametre"] / 2000, cfg["silo_tampon"]["diametre"] / 2000
    for nom, V, A in (("filtre à manches", 3.6 * 2.4 * 3.8, 6 * .82 * 1.10), ("un silo amont", d["amont_m3"] / cfg["stockage_amont"]["nombre_silos"], 4 * (2 * .19 * r_ + .06) ** 2), ("silo tampon", cfg["silo_tampon"]["volume_m3"], 4 * (2 * .19 * rt + .06) ** 2)):
        v("Explosion", f"Surface d'évents, {nom}", A, B * V ** .753, "m²", MIN, f"{V:.0f} m³, Kst 150, 0,3 bar de pression réduite, forme compacte", "formule de l'EN 14491, indicatif : étude ATEX obligatoire")
    # ---------- électricité ----------
    from calculs import electricite
    abs_kw = sum(x[3] for x in electricite(cfg, ligne, "g"))
    v("Électricité", "Charge d'un transformateur de 1 600 kVA", abs_kw / .92 / 1600 * 100, 85, "%", MAX, f"{abs_kw:.0f} kW absorbés, cos φ 0,92 ; transformateur à prévoir, non dessiné", "calcul")
    return r


def ok(x):
    return x[2] <= x[3] + 1e-9 if x[5] == MAX else x[2] >= x[3] - 1e-9


def marge(x):
    return (x[3] - x[2]) / x[3] * 100 if x[5] == MAX else (x[2] - x[3]) / x[3] * 100


def rediger(ligne):
    R = verifier(ligne)
    n = lambda x: (f"{x:.0f}" if abs(x) >= 100 else f"{x:.1f}" if abs(x) >= 10 else f"{x:.2f}").replace(".", ",")
    mauvais = [x for x in R if not ok(x)]
    t = ["# Vérifications", "", f"{len(R)} vérifications à {ligne.cfg['capacite']['mecanique_t_h']:g} t/h, dont **{len(mauvais)} échec{'s' if len(mauvais) > 1 else ''}**. Fichier généré par `python build.py`.",
         "", "Chaque valeur est comparée à une limite usuelle. Si l'une échoue, il faut changer la machine, pas la limite. Ce sont des calculs de concept : ils ne remplacent ni le fabricant, ni un bureau d'études.", ""]
    serres = sorted((x for x in R if ok(x) and marge(x) < 10), key=marge)
    if serres:
        t += ["**Marges inférieures à 10 %** : " + " ; ".join(f"{x[1][0].lower() + x[1][1:]} ({n(marge(x))} %)" for x in serres) + ".", ""]
    dom = None
    for x in R:
        if x[0] != dom:
            dom = x[0]
            t += [f"## {dom}", "", "| Vérification | Valeur | Limite | Résultat | Base | Source |", "|---|---:|---:|---|---|---|"]
        t.append(f"| {x[1]} | {n(x[2])} {x[4]} | {'≤' if x[5] == MAX else '≥'} {n(x[3])} {x[4]} | {'conforme' if ok(x) else '**échec**'} | {x[6]} | {x[7]} |")
        if x is R[-1] or R[R.index(x) + 1][0] != dom:
            t.append("")
    t += ["## Non vérifié", "", "**Finesse de broyage** : le fabricant de l'EcoPulser ne publie pas de taille de sortie et demande de tamiser la partie fine. **Condensation** sur les plaques froides : l'air sec de balayage est prévu, son débit est une hypothèse. **Tenue au feu** du stockage automatique : sprinklers dans les rangs à étudier avec l'assureur.", "", "Fatigue, vibrations et vitesses critiques des arbres, assemblages boulonnés, tenue des pieds au séisme et au vent, fondations, sélectivité électrique, acoustique, risques machine (EN ISO 12100). Le petit matériel dessiné (vis, goussets, câbles) est représentatif : il n'est pas dimensionné.", ""]
    return "\n".join(t)
