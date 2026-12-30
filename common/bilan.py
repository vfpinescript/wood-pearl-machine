"""Bilans matière et énergie, et dimensionnement qui en découle."""
import math

MOTEURS = [0.37, 0.55, 0.75, 1.1, 1.5, 2.2, 3, 4, 5.5, 7.5, 11, 15, 18.5, 22, 30, 37, 45, 55, 75, 90, 110, 132, 160, 200, 250]


def moteur(kw):
    """Puissance normalisée immédiatement supérieure."""
    for m in MOTEURS:
        if m >= kw - 1e-9:
            return m
    return math.ceil(kw / 10) * 10


def matiere(cfg, produit_t_h, variante=None):
    """Débits en t/h pour un débit donné de produit fini."""
    v = variante or cfg["formation"]["variante"]
    p, f, pr = cfg["produit"], cfg["farine"], cfg["procede"]
    hs, hf = p["humidite_sortie_secheur"], f["humidite"]
    guar, zeo, brume = (produit_t_h * p[k] for k in ("guar", "zeolite", "brumisation_eau"))
    billes = produit_t_h - guar - zeo - brume          # billes sèches conformes
    sec = billes * (1 - hs)                              # matière sèche utile
    farine = sec / (1 - pr["pertes"]) / (1 - hf)
    pertes = farine * pr["pertes"]                       # perdue avec l'humidité de la farine
    farine_utile = farine - pertes
    taux_fines = cfg["formation"]["c_granulation"]["fines_tamis"] if v == "c" else pr["fines_tamis"]
    sortie_secheur = billes / (1 - taux_fines)
    fines = sortie_secheur - billes
    melange_sec = farine_utile * (1 - hf) + fines * (1 - hs)
    melange_eau = farine_utile * hf + fines * hs
    if v == "b":
        hp = cfg["formation"]["b_extrusion"]["humidite_pate"]
        eau_ajoutee = max(0.0, melange_sec * hp / (1 - hp) - melange_eau)
        bavures = 0.0
    elif v == "c":
        eau_ajoutee = bavures = 0.0
    else:
        eau_ajoutee = 0.0
        t = pr["bavures_presse"]
        bavures = (melange_sec + melange_eau) * t / (1 - t)
    entree_secheur = melange_sec + melange_eau + eau_ajoutee
    evap = entree_secheur - sortie_secheur
    return dict(
        variante=v, produit=produit_t_h, farine=farine, pertes=pertes, fines=fines, bavures=bavures,
        eau_ajoutee=eau_ajoutee, melange=entree_secheur + bavures, formation=entree_secheur + bavures,
        entree_secheur=entree_secheur, humidite_entree_secheur=(melange_eau + eau_ajoutee) / entree_secheur,
        eau_evaporee=evap, sortie_secheur=sortie_secheur, billes=billes, guar=guar, zeolite=zeo, brumisation=brume,
        farine_m3_h=farine * 1000 / f["densite_kg_m3"],
        boites_min=produit_t_h * 1000 / cfg["emballage"]["boite"]["masse_kg"] / 60,
        colis_h=produit_t_h * 1000 / cfg["emballage"]["colis"]["masse_kg"],
        palettes_h=produit_t_h * 1000 / cfg["emballage"]["palette"]["masse_kg"],
    )


def sechage(cfg, m):
    """Chaleur et air nécessaires au séchage."""
    s, c = cfg["secheur"], cfg["cogeneration"]
    kw = m["eau_evaporee"] * 1000 * s["consommation_kwh_kg_eau"]
    dt = c["temperature_air"] - s["temperature_ambiante"]
    air_kg_s = kw / (1.01 * dt)
    rho = 353 / (273 + c["temperature_air"])
    return dict(kw=kw, air_kg_s=air_kg_s, air_m3_h=air_kg_s / rho * 3600,
                surface_m2=m["eau_evaporee"] * 1000 / s["evaporation_kg_h_m2"],
                taux_cogeneration=kw / (c["puissance_mw"] * 1000))


def debit_max(cfg, variante, surface_m2):
    """Débit de produit permis par la chaleur disponible et par la surface du sécheur, en t/h."""
    m = matiere(cfg, 1.0, variante)
    s = sechage(cfg, m)
    chaleur = cfg["cogeneration"]["puissance_mw"] * 1000 / s["kw"]
    return dict(chaleur=chaleur, bande=surface_m2 / s["surface_m2"])


def dimensionner(cfg):
    """Tailles et puissances des machines, à la capacité mécanique."""
    P = cfg["capacite"]["mecanique_t_h"]
    a, b = matiere(cfg, P, "a"), matiere(cfg, P, "b")
    d = {"a": a, "b": b, "c": matiere(cfg, P, "c")}
    X = cfg["capacite"]["auxiliaires_t_h"]
    d["aux"] = {v: matiere(cfg, X, v) for v in "abc"}
    d["ratio_aux"] = X / 6.0                          # les formes de base sont dessinées pour 6 t/h
    d["nb_broyeurs"] = math.ceil(a["farine"] / cfg["broyeur"]["capacite_t_h"] - 1e-9)
    d["nb_broyeurs_installes"] = d["nb_broyeurs"] + cfg["broyeur"]["secours"]
    d["kw_broyeur"] = moteur(cfg["broyeur"]["capacite_t_h"] * cfg["broyeur"]["energie_kwh_t"] * 1.15)

    # Presses : vitesse des rouleaux nécessaire
    pa = cfg["formation"]["a_presse"]
    dia = cfg["produit"]["diametre_bille_mm"]
    dens_bille = cfg["produit"]["densite_vrac_kg_l"] / cfg["produit"]["compacite_vrac"]
    d["densite_bille"] = dens_bille
    masse_bille_kg = math.pi / 6 * (dia / 100) ** 3 * dens_bille
    billes_s = a["sortie_secheur"] * 1000 / masse_bille_kg / 3600
    par_rang = int(pa["largeur_rouleau"] * 0.96 / pa["pas_alveoles"])
    rangs_s = billes_s / pa["nombre"] / par_rang / pa["remplissage"]
    d["billes_s"] = billes_s
    d["alveoles_par_rang"] = par_rang
    d["vitesse_rouleau_m_s"] = rangs_s * pa["pas_alveoles"] / 1000
    d["tr_min_rouleau"] = d["vitesse_rouleau_m_s"] / (math.pi * pa["diametre_rouleau"] / 1000) * 60
    d["kw_presse"] = moteur(a["formation"] * pa["energie_kwh_t"] / pa["nombre"])

    pb = cfg["formation"]["b_extrusion"]
    d["kw_extrudeuse"] = moteur(b["formation"] * pb["energie_kwh_t"] / pb["nombre_extrudeuses"])
    cap = pb["charge_kg"] * 60 / pb["cycle_min"] / 1000
    d["capacite_spheroniseur"] = cap
    d["nb_spheroniseurs"] = math.ceil(b["formation"] / cap - 1e-9)

    # Sécheur : dimensionné pour la variante a
    s = cfg["secheur"]
    sa = sechage(cfg, a)
    larg = s["largeur_bande"] / 1000
    besoin = max(sa["surface_m2"], s["surface_mini_m2"])
    long_etage = math.ceil(besoin / s["nombre_etages"] / larg * 2 - 1e-9) / 2   # au demi-mètre
    d["secheur_long_bande"] = long_etage * 1000
    d["secheur_surface"] = long_etage * larg * s["nombre_etages"]
    d["secheur_air"] = sa["air_m3_h"]
    d["kw_ventil_secheur"] = moteur(sa["air_m3_h"] / 3600 * 1500 / 0.65 / 1000 / 2)
    d["residence_min"] = d["secheur_surface"] * 0.15 * 500 / (a["entree_secheur"] * 1000) * 60  # couche de 150 mm

    # Stockages, dimensionnés au débit nominal
    n = matiere(cfg, cfg["capacite"]["nominale_t_h"], "a")
    d["amont_t"] = n["farine"] * cfg["stockage_amont"]["autonomie_h"]
    d["amont_m3"] = d["amont_t"] * 1000 / cfg["farine"]["densite_kg_m3"]
    d["tampon_h"] = cfg["silo_tampon"]["volume_m3"] / n["farine_m3_h"]
    d["camions_jour"] = n["farine"] * 24 / (90 * cfg["farine"]["densite_kg_m3"] / 1000)

    # Consommables : boîtes à plat et big bags, au débit nominal
    c, b, q = cfg["magasin_cartons"], cfg["emballage"]["boite"], cfg["emballage"]["palette"]
    Lp, lp = b["longueur"] + b["largeur"], b["hauteur"] + b["largeur"]     # boîte pliée à plat
    pile = int(q["longueur"] // Lp) * int(q["largeur"] // lp)
    par_pal = pile * int(c["hauteur_pile"] / (2 * b["epaisseur_carton"]))
    npal = c["palettes_par_niveau"] * c["niveaux"]
    d["cartons"] = dict(par_palette=par_pal, palettes=npal, autonomie_h=par_pal * npal / (n["boites_min"] * 60))
    bb = cfg["big_bags"]
    d["big_bags"] = dict(guar_h=bb["guar_kg"] / (n["guar"] * 1000), zeolite_h=bb["zeolite_kg"] / (n["zeolite"] * 1000))

    # Aspiration : débits par point, en m³/h
    d["aspiration"] = {"broyeurs": 3000 * d["nb_broyeurs"], "melangeur": 1000, "formation": 3000,
                       "refroidisseur": int(round(7500 * d["ratio_aux"], -2)), "tamis": 2000, "enrobeuse": 1500, "remplissage": 2000,
                       "elevateurs et vis": 3000}
    q = sum(d["aspiration"].values())
    d["aspiration_m3_h"] = q
    d["filtre_m2"] = q / cfg["aspiration"]["charge_filtre_m3_h_m2"]
    d["kw_aspiration"] = moteur(q / 3600 * 3500 / 0.70 / 1000)
    d["conduit_principal_mm"] = 1000 * math.sqrt(4 * q / 3600 / cfg["aspiration"]["vitesse_conduits_m_s"] / math.pi)
    return d


def limites(cfg, d, variante="a"):
    """Débit maximal de produit fini permis par chaque étape, du plus faible au plus fort.

    Renvoie [(étape, t/h, base du calcul, normal)]. normal = False pour les lignes « si… », qui ne limitent pas la ligne actuelle.
    """
    m, e, c, X = matiere(cfg, 1.0, variante), cfg["emballage"], cfg["cadences"], cfg["capacite"]["auxiliaires_t_h"]
    kg = min(e["boite"]["masse_kg"], boite(cfg)["masse_max_kg"])       # masse réellement logeable
    n = lambda v, k=0: f"{v:.{k}f}".replace(".", ",")
    colis, br, nb = kg * e["boites_par_colis"] / 1000, cfg["broyeur"]["capacite_t_h"], d["nb_broyeurs_installes"]
    par_pal = e["palette"]["colis_par_couche"] * e["palette"]["couches"]
    q = debit_max(cfg, variante, d["secheur_surface"])
    r = [("Mélangeur", X, "débit demandé au fabricant", True), ("Refroidisseur", X, "débit demandé au fabricant", True), ("Enrobeuse et doseurs", X, "débit demandé au fabricant", True),
         ("Formeuse de boîtes", c["formeuse_boites_min"] * 60 * kg / 1000, f"{c['formeuse_boites_min']:g} boîtes/min de {n(kg, 1)} kg", True),
         ("Doseuse", c["doseuse_boites_min"] * 60 * kg / 1000, f"{c['doseuse_boites_min']:g} boîtes/min de {n(kg, 1)} kg", True),
         ("Regroupeuse", c["regroupeuse_colis_h"] * colis, f"{c['regroupeuse_colis_h']} colis/h", True),
         ("Palettiseur", c["palettiseur_colis_h"] * colis, f"{c['palettiseur_colis_h']} colis/h, soit {n(c['palettiseur_colis_h'] / par_pal, 1)} palettes/h", True),
         ("Banderoleuse", c["banderoleuse_palettes_h"] * colis * par_pal, f"{c['banderoleuse_palettes_h']} palettes/h", True),
         ("Tamis", cfg["tamis"]["capacite_t_h"] / m["sortie_secheur"], f"{n(cfg['tamis']['capacite_t_h'], 1)} t/h entrants", True),
         ("Sécheur, surface de bande", q["bande"], f"{n(d['secheur_surface'], 1)} m²", True),
         ("Sécheur, chaleur de la cogénération", q["chaleur"], f"{n(cfg['cogeneration']['puissance_mw'], 1)} MW, valeur à confirmer", True),
         ("Broyeurs", nb * br / m["farine"], f"{nb} × {br:g} t/h, tous en marche", True),
         ("Broyeurs, un en panne", (nb - 1) * br / m["farine"], f"{nb - 1} × {br:g} t/h", False)]
    F = cfg["formation"]
    if variante == "a":
        p = F["a_presse"]
        t = d["kw_presse"] / p["energie_kwh_t"] / m["formation"]
        r += [("Presses à rouleaux, puissance", p["nombre"] * t, f"{p['nombre']} × {d['kw_presse']:g} kW, non prouvé sans essai", True),
              ("Presses à rouleaux, avec la 3e", (p["nombre"] + 1) * t, "si elle est installée, non prouvé sans essai", False)]
    else:
        r.append(("Sphéroniseurs", d["nb_spheroniseurs"] * d["capacite_spheroniseur"] / m["formation"], f"{d['nb_spheroniseurs']} × {n(d['capacite_spheroniseur'], 1)} t/h, hypothèse à prouver", True))
    if variante == "b":
        p = F["b_extrusion"]
        r.append(("Extrudeuses, puissance", p["nombre_extrudeuses"] * d["kw_extrudeuse"] / p["energie_kwh_t"] / m["formation"], f"{p['nombre_extrudeuses']} × {d['kw_extrudeuse']:g} kW", True))
    if variante == "c":
        p = F["c_granulation"]
        sec = m["formation"] * (1 - m["humidite_entree_secheur"]) / (1 - p["humidite_sechee"])      # même matière sèche, à l'humidité visée
        r += [("Presses à granuler", p["nombre"] * p["debit_sec_t_h"] * p["facteur_humidite"] / m["formation"], f"{p['nombre']} × {n(p['debit_sec_t_h'] * p['facteur_humidite'], 1)} t/h avec la farine à {n(m['humidite_entree_secheur'] * 100)} %", True),
              ("Presses à granuler, farine séchée avant", p["nombre"] * p["debit_sec_t_h"] / sec, f"{p['nombre']} × {n(p['debit_sec_t_h'], 1)} t/h si la farine arrive à {n(p['humidite_sechee'] * 100)} %", False)]
    return sorted(r, key=lambda t: t[1])


def maximum(cfg, d, variante="a"):
    """(débit maximal de la ligne, étapes qui le fixent, étape suivante, son débit)."""
    l = [x for x in limites(cfg, d, variante) if x[3]]
    v = l[0][1]
    suite = next(x for x in l if x[1] >= v + 0.005)
    return v, [x[0] for x in l if x[1] < v + 0.005], suite[0], suite[1]


def boite(cfg):
    """Volume intérieur réel de la boîte, comparé au volume des billes."""
    b = cfg["emballage"]["boite"]
    e = b["epaisseur_carton"]
    inter = (b["longueur"] - 2 * e) * (b["largeur"] - 2 * e) * (b["hauteur"] - 2 * e) / 1e6
    besoin = b["masse_kg"] / cfg["produit"]["densite_vrac_kg_l"]
    h = besoin * 1e6 / ((b["longueur"] - 2 * e) * (b["largeur"] - 2 * e)) + 2 * e
    return dict(exterieur_l=b["longueur"] * b["largeur"] * b["hauteur"] / 1e6, interieur_l=inter, besoin_l=besoin,
                masse_max_kg=inter * cfg["produit"]["densite_vrac_kg_l"], hauteur_mini_mm=h)
