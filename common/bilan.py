"""Bilans matière, eau et énergie, et dimensionnement qui en découle."""
import math
from common.config import deriver

MOTEURS = [0.37, 0.55, 0.75, 1.1, 1.5, 2.2, 3, 4, 5.5, 7.5, 11, 15, 18.5, 22, 30, 37, 45, 55, 75, 90, 110, 132, 160, 200, 250]


def moteur(kw):
    """Puissance normalisée immédiatement supérieure."""
    for m in MOTEURS:
        if m >= kw - 1e-9:
            return m
    return math.ceil(kw / 10) * 10


def prix(bas, haut, ratio=1.0, n=0.65):
    """Prix en k€ d'une machine de taille ratio fois celle estimée (loi d'échelle usuelle)."""
    k = ratio ** n
    a = lambda v: int(round(v * k / 5) * 5) if v * k >= 50 else int(round(v * k))
    return a(bas), a(haut)


def matiere(cfg, produit_t_h, variante=None, humidite=None):
    """Débits en t/h pour un débit donné de produit fini. humidite : celle des billes mouillées, si elle diffère de essai.yaml."""
    v = variante or cfg["formation"]["variante"]
    p, f, pr, e = cfg["produit"], cfg["farine"], cfg["procede"], cfg["essai"]
    hs, hf = p["humidite_sortie_secheur"], f["humidite"]
    guar, zeo, brume = (produit_t_h * p[k] for k in ("guar", "zeolite", "brumisation_eau"))
    billes = produit_t_h - guar - zeo - brume            # billes sèches conformes
    sec_ok = billes * (1 - hs)                             # matière sèche vendue
    ff = pr["fines_tamis_final"]
    sec = sec_ok / (1 - ff)                                # matière sèche qui traverse le sécheur
    fines = (sec - sec_ok) / (1 - hs)
    neuf = sec_ok / (1 - pr["pertes"])                     # matière sèche neuve : bois et liant
    r = dict(variante=v, produit=produit_t_h, guar=guar, zeolite=zeo, brumisation=brume, billes=billes, fines=fines,
             sortie_secheur=sec / (1 - hs), sec_secheur=sec, sec_ok=sec_ok)
    if v == "p":                                           # presses à rouleaux : ni eau, ni liant ajoutés
        farine = neuf / (1 - hf)
        eau = sec_ok * hf / (1 - hf) + fines * hs
        t = cfg["formation"]["presse"]["bavures"]
        r.update(liant=0.0, solution=0.0, concentration=0.0, eau_ajoutee=0.0, eau_melangeur=0.0, eau_assiettes=0.0, petites=0.0, grosses=(sec + eau) * t / (1 - t))
        entree = sec + eau
        r["melange"] = r["entree_formation"] = r["sortie_formation"] = entree + r["grosses"]
    else:
        w = humidite or e["humidite_billes_mouillees"]
        liant = neuf * e["dosage_liant"]
        farine = (neuf - liant) / (1 - hf)
        entree = sec / (1 - w)                             # billes mouillées bonnes
        eau_farine = farine * hf * (1 - pr["pertes"])
        eau_ajoutee = entree * w - eau_farine - fines * hs
        c = max(e["concentration_solution"], liant / (liant + eau_ajoutee))        # la solution ne peut pas apporter plus d'eau qu'il n'en faut
        solution = liant / c
        sortie = entree / e["part_bonnes"]
        petites, grosses = sortie * e["part_petites"], sortie * e["part_grosses"]
        # mélangeur : amené à l'humidité visée ; le reste de l'eau est pulvérisé sur les assiettes
        sec_m = sec + grosses * (1 - w)
        eau_m = eau_farine + fines * hs + grosses * w
        eau_mel = min(max(0.0, sec_m * pr["humidite_melange"] / (1 - pr["humidite_melange"]) - eau_m), eau_ajoutee)
        r.update(liant=liant, solution=solution, concentration=c, eau_ajoutee=eau_ajoutee, eau_melangeur=eau_mel, eau_assiettes=eau_ajoutee - eau_mel, petites=petites, grosses=grosses,
                 melange=sec_m + eau_m + eau_mel, entree_formation=sortie - (eau_ajoutee - eau_mel), sortie_formation=sortie, humidite_melange=(eau_m + eau_mel) / (sec_m + eau_m + eau_mel))
    litres = produit_t_h * 1000 / p["densite_vrac_kg_l"]
    b = cfg["emballage"]
    r.update(farine=farine, pertes=farine * pr["pertes"], entree_secheur=entree, humidite_entree_secheur=1 - sec / entree, eau_evaporee=entree - r["sortie_secheur"],
             recyclage=(r["petites"] + r["grosses"]) / entree, farine_m3_h=farine * 1000 / f["densite_kg_m3"], litres_h=litres,
             boites_min=litres / b["boite"]["volume_l"] / 60, colis_h=litres / b["boite"]["volume_l"] / b["boites_par_colis"])
    r["palettes_h"] = r["colis_h"] / b["palette"]["colis"]
    r["camions_jour"] = r["palettes_h"] * 24 / palettes_par_camion(cfg)
    return r


def palettes_par_camion(cfg):
    b = cfg["emballage"]
    return min(b["camion"]["palettes"], int(b["camion"]["charge_max_kg"] // (b["palette"]["masse_kg"] + b["palette"]["tare_kg"])))


def kwh_par_kg(cfg, recuperation=None):
    """Chaleur par kg d'eau. Sans récupération : essai.yaml. Avec : seule la part perdue dans l'air rejeté diminue.

    La part « utile » est la chaleur de vaporisation, avec 5 % de pertes (0,75 kWh/kg). Le reste part avec l'air humide ;
    la recirculation réduit ce débit d'air et l'échangeur en reprend une partie.
    """
    s, q = cfg["secheur"], cfg["essai"]["kwh_par_kg_eau"]
    if not (s["recuperation"] if recuperation is None else recuperation):
        return q
    utile = min(q, 0.75)
    return utile + (q - utile) * (1 - s["part_recirculee"]) * (1 - s["efficacite_echangeur"])


def chaleur_billes(cfg, m, recuperation=None):
    """(chaleur donnée par les billes à l'eau, gain net au séchage) en kW.

    L'eau préchauffe l'air neuf avant l'échangeur d'air. Celui-ci voit un air moins froid et récupère donc moins : seule la part qu'il n'aurait pas reprise est gagnée.
    """
    r, s = cfg["refroidisseur"], cfg["secheur"]
    q = m["sortie_secheur"] / 3.6 * r["chaleur_massique"] * (r["temperature_entree"] - r["temperature_sortie"])
    rec = s["recuperation"] if recuperation is None else recuperation
    return (q, q * (1 - s["efficacite_echangeur"])) if rec else (q, 0.0)


def sechage(cfg, m, recuperation=None):
    """Chaleur, air et bois nécessaires au séchage, l'eau chaude du refroidisseur déduite."""
    s, c, b = cfg["secheur"], cfg["cogeneration"], cfg["chaudiere"]
    kw = m["eau_evaporee"] * 1000 * kwh_par_kg(cfg, recuperation) - chaleur_billes(cfg, m, recuperation)[1]
    cogen = min(kw, c["puissance_mw"] * 1000)
    appoint = kw - cogen
    air = m["eau_evaporee"] * 1000 / s["absorption_kg_kg"]                    # kg/h d'air à travers les bandes
    rho = 353 / (273 + c["temperature_air"])
    rec = s["recuperation"] if recuperation is None else recuperation
    return dict(kw=kw, cogen=cogen, appoint=appoint, bois_t_h=appoint / b["rendement"] / b["pci_kwh_kg"] / 1000, air_m3_h=air / rho,
                air_neuf_m3_h=air / rho * (1 - s["part_recirculee"] if rec else 1), surface_m2=m["eau_evaporee"] * 1000 / cfg["essai"]["evaporation_kg_h_m2"],
                taux_cogeneration=kw / (c["puissance_mw"] * 1000))


def bois_an(cfg, humidite=None, recuperation=None):
    P = cfg["capacite"]["nominale_t_h"]
    return sechage(cfg, matiere(cfg, P, "g", humidite), recuperation)["bois_t_h"] * cfg["capacite"]["production_annuelle_t"] / P


def chaudiere_kw(cfg, humidite=None, recuperation=None, marge=None):
    """Puissance utile d'une chaudière qui complète la cogénération à la capacité mécanique, au pas de 250 kW."""
    a = sechage(cfg, matiere(cfg, cfg["capacite"]["mecanique_t_h"], "g", humidite), recuperation)["appoint"]
    return math.ceil(a * (1 + (cfg["chaudiere"]["marge"] if marge is None else marge)) / 250 - 1e-9) * 250


def debit_max_chaleur(cfg, kw, humidite=None, recuperation=None, variante="g"):
    """Débit de produit permis par une puissance de chaleur donnée, en t/h."""
    return kw / sechage(cfg, matiere(cfg, 1.0, variante, humidite), recuperation)["kw"]


def vente_volume(cfg):
    """Vente au volume : litres, boîtes et bois économisé par rapport à la densité de référence."""
    c, e = cfg["capacite"], cfg["emballage"]
    n = matiere(cfg, c["nominale_t_h"], "g")
    h = c["production_annuelle_t"] / c["nominale_t_h"]
    boites = n["boites_min"] * 60 * h
    ref = boites * e["boite"]["volume_l"] * cfg["produit"]["densite_reference_kg_l"] / 1000      # t de produit pour les mêmes boîtes
    par_t = n["farine"] / n["produit"]                                                          # t de farine par t de produit
    return dict(heures=h, litres_h=n["litres_h"], litres_an=n["litres_h"] * h, boites_an=boites, colis_an=boites / e["boites_par_colis"], palettes_an=n["palettes_h"] * h,
                camions_an=n["palettes_h"] * h / palettes_par_camion(cfg), produit_t=c["production_annuelle_t"], produit_ref_t=ref, farine_t=c["production_annuelle_t"] * par_t,
                farine_ref_t=ref * par_t, economie_t=(ref - c["production_annuelle_t"]) * par_t)


def capacite_broyeur(cfg):
    """Débit d'un broyeur, en t/h : celui de la fiche, ou moins si l'énergie mesurée à l'essai est plus forte."""
    b = cfg["broyeur"]
    return min(b["capacite_t_h"], b["puissance_kw"] / cfg["essai"]["energie_broyage_kwh_t"])


def echangeur_plaques(cfg, m):
    """Surface et volume de l'échangeur à plaques pour le débit m. Conduction dans un lit qui descend entre deux plaques froides."""
    r = cfg["refroidisseur"]
    q = chaleur_billes(cfg, m)[0]
    h = math.pi ** 2 / 4 * r["conductivite_vrac"] / (r["ecart_plaques"] / 2000) * 0.85            # W/m²/K ; 15 % retirés pour le contact
    a, b = r["temperature_entree"] - r["eau_sortie"], r["temperature_sortie"] - r["eau_entree"]   # contre-courant
    dt = (a - b) / math.log(a / b) if abs(a - b) > 1e-6 else a
    A = q * 1000 / h / dt
    pas, cote = (r["ecart_plaques"] + r["epaisseur_plaque"]) / 1000, r["cote"] / 1000
    n = int(cote / pas)                                                                          # plaques
    haut = math.ceil(A / (2 * n * (cote - .1)) * 20) / 20                                         # au pas de 50 mm
    return dict(kw=q, h=h, dt=dt, surface_m2=A, plaques=n, hauteur=haut * 1000, surface_dessinee=2 * n * (cote - .1) * haut, volume_billes=n * r["ecart_plaques"] / 1000 * (cote - .1) * haut, eau_m3_h=q / 4.19 / (r["eau_sortie"] - r["eau_entree"]) * 3.6)


def dimensionner(cfg):
    """Tailles et puissances des machines, à la capacité mécanique."""
    deriver(cfg)
    e, P, X = cfg["essai"], cfg["capacite"]["mecanique_t_h"], cfg["capacite"]["auxiliaires_t_h"]
    a = matiere(cfg, P, "g")
    d = {"a": a, "n": matiere(cfg, cfg["capacite"]["nominale_t_h"], "g"), "x": matiere(cfg, X, "g"), "p": matiere(cfg, P, "p")}
    rho = e["densite_vrac_kg_l"]
    d["capacite_broyeur"] = capacite_broyeur(cfg)
    d["nb_broyeurs"] = math.ceil(a["farine"] / d["capacite_broyeur"] - 1e-9)                      # nécessaires
    d["nb_broyeurs_installes"] = cfg["broyeur"]["nombre"]
    d["kw_broyeur"] = cfg["broyeur"]["puissance_kw"]

    # Assiettes
    s, n = cfg["formation"]["assiettes"], cfg["formation"]["assiettes"]["nombre"]
    d["dens_mouillee_kg_m3"] = rho * 1000 * 0.92 / (1 - e["humidite_billes_mouillees"])           # vrac mouillé, sans retrait au séchage
    vol = math.pi / 4 * (s["diametre"] / 1000) ** 2 * s["rebord"] / 1000 * s["remplissage"]
    d["charge_assiette_kg"] = vol * d["dens_mouillee_kg_m3"]
    d["sejour_assiette_min"] = d["charge_assiette_kg"] / (d["n"]["sortie_formation"] * 1000 / n) * 60
    # Presses, variante à l'essai
    q, dia = cfg["formation"]["presse"], cfg["produit"]["diametre_bille_mm"]
    dens_bille = q["densite_vrac_kg_l"] / cfg["produit"]["compacite_vrac"]
    masse = math.pi / 6 * (dia / 100) ** 3 * dens_bille
    d["billes_s"] = d["p"]["sortie_secheur"] * 1000 / masse / 3600
    d["alveoles_par_rang"] = int(q["largeur_rouleau"] * 0.96 / q["pas_alveoles"])
    d["vitesse_rouleau_m_s"] = d["billes_s"] / q["nombre"] / d["alveoles_par_rang"] / q["remplissage"] * q["pas_alveoles"] / 1000
    d["tr_min_rouleau"] = d["vitesse_rouleau_m_s"] / (math.pi * q["diametre_rouleau"] / 1000) * 60
    d["kw_presse"] = moteur(d["p"]["melange"] * q["energie_kwh_t"] / q["nombre"])

    # Sécheur et chaleur
    s = cfg["secheur"]
    sa = sechage(cfg, a)
    larg = s["largeur_bande"] / 1000
    long_etage = math.ceil(sa["surface_m2"] / s["nombre_etages"] / larg * 2 - 1e-9) / 2           # au demi-mètre
    d["secheur_long_bande"] = long_etage * 1000
    d["secheur_surface"] = long_etage * larg * s["nombre_etages"]
    d["secheur_air"], d["secheur_air_neuf"] = sa["air_m3_h"], sa["air_neuf_m3_h"]
    v, t = s["vitesse_gaines_m_s"], lambda T: (273 + T) / (273 + cfg["cogeneration"]["temperature_air"])
    rayon = lambda q: math.ceil(math.sqrt(q / 3600 / v / math.pi) * 1000 / 25 - 1e-9) * 25            # mm, au pas de 25
    humide = sa["air_m3_h"] * t(s["temperature_sortie"])
    rec = s["part_recirculee"] if s["recuperation"] else 0.0
    d["gaines"] = dict(haut=1500, larg=math.ceil(sa["air_m3_h"] / 3600 / v / 1.5 * 20 - 1e-9) * 50, extraction=rayon(humide / 2), echangeur=rayon(humide * (1 - rec)), recircule=rayon(humide * max(rec, .1)),
                       cheminee=rayon(humide * (1 - rec) * t(30) / t(s["temperature_sortie"])), humide_m3_h=humide)
    d["kw_ventil_secheur"] = moteur(sa["air_m3_h"] / 3600 * 1500 / 0.68 / 1000 / 4)               # quatre ventilateurs
    etage = long_etage * larg
    charge = etage * (s["couche_croutage_mm"] + (s["nombre_etages"] - 1) * s["couche_mm"]) / 1000 * d["dens_mouillee_kg_m3"] * 0.8
    d["sejour_secheur_min"] = charge / (d["n"]["entree_secheur"] * 1000) * 60
    d["chaudiere_kw"] = chaudiere_kw(cfg)
    d["chaudiere_sans_kw"] = chaudiere_kw(cfg, recuperation=False)
    d["reserve_kw"] = chaudiere_kw(cfg, cfg["chaudiere"]["reserve_humidite"], False, 0.0)
    nom = sechage(cfg, d["n"])
    d["bois_t_h"] = nom["bois_t_h"]
    d["silo_bois_m3"] = max(20, math.ceil(nom["bois_t_h"] * 1000 / cfg["chaudiere"]["densite_bois_kg_m3"] * cfg["chaudiere"]["autonomie_silo_h"] / 10) * 10)

    # Stockages, au débit nominal
    n = d["n"]
    d["amont_t"] = n["farine"] * cfg["stockage_amont"]["autonomie_h"]
    d["amont_m3"] = d["amont_t"] * 1000 / cfg["farine"]["densite_kg_m3"]
    d["tampon_h"] = cfg["silo_tampon"]["volume_m3"] / n["farine_m3_h"]
    d["camions_jour"] = n["farine"] * 24 / (90 * cfg["farine"]["densite_kg_m3"] / 1000)
    c, b, q = cfg["magasin_cartons"], cfg["emballage"]["boite"], cfg["emballage"]["palette"]
    Lp, lp = b["longueur"] + b["largeur"], b["hauteur"] + b["largeur"]                           # boîte pliée à plat
    par_pal = int(q["longueur"] // Lp) * int(q["largeur"] // lp) * int(c["hauteur_pile"] / (2 * b["epaisseur_carton"]))
    npal = c["palettes_par_niveau"] * c["niveaux"]
    d["cartons"] = dict(par_palette=par_pal, palettes=npal, autonomie_h=par_pal * npal / (n["boites_min"] * 60))
    q = cfg["emballage"]["colis"]                       # caisses livrées à plat, deux piles sur une palette de 1 200 × 1 000 mm
    par = 2 * int(c["hauteur_pile"] / (2 * q["epaisseur_carton"]))
    d["caisses"] = dict(a_plat=(q["longueur"] + q["largeur"], q["hauteur"] + q["largeur"], 2 * q["epaisseur_carton"]), par_palette=par, palettes_jour=n["colis_h"] * 24 / par, an=n["colis_h"] * cfg["capacite"]["production_annuelle_t"] / n["produit"])
    d["stockage"] = stockage_auto(cfg, d)
    bb = cfg["big_bags"]
    d["big_bags"] = dict(guar_h=bb["guar_kg"] / (n["guar"] * 1000), zeolite_h=bb["zeolite_kg"] / (n["zeolite"] * 1000))

    # Volumes de billes finies, à la capacité des auxiliaires
    d["m3_h"] = d["x"]["produit"] / rho
    d["ratio_volume"] = d["m3_h"] / 12.0                 # les premières formes étaient dessinées pour 6 t/h à 0,50 kg/L
    # Refroidisseur : échangeur à plaques ; enrobeuse : 4 min, 18 % de remplissage
    d["echangeur"] = echangeur_plaques(cfg, d["x"])
    d["refroidisseur_m3"] = d["echangeur"]["volume_billes"]
    d["enrobeuse_m3"] = d["m3_h"] * 4 / 60 / 0.18

    # Aspiration : débits par point, en m³/h
    d["aspiration"] = {"broyeurs": cfg["broyeur"]["air_m3_h"] * cfg["broyeur"]["nombre"], "melangeur": 1000, "formation": 2500, "refroidisseur": cfg["refroidisseur"]["air_balayage_m3_h"], "tamis": 3000, "enrobeuse": 2000,
                       "remplissage": 1500 * cfg["cadences"]["lignes"], "elevateurs et vis": 3000}
    q = sum(d["aspiration"].values())
    d["aspiration_m3_h"] = q
    d["filtre_m2"] = q / cfg["aspiration"]["charge_filtre_m3_h_m2"]
    d["kw_aspiration"] = moteur(q / 3600 * 3500 / 0.70 / 1000)
    d["conduit_principal_mm"] = 1000 * math.sqrt(4 * q / 3600 / cfg["aspiration"]["vitesse_conduits_m_s"] / math.pi)
    return d


def stockage_auto(cfg, d):
    """Places et cadence du transstockeur, en cycles doubles (une palette rangée et une sortie)."""
    s, h, p = cfg["stockage_auto"], cfg["hall"], cfg["emballage"]["palette"]
    n, t, pas = h["niveaux_rayonnage"], h["travees_rayonnage"], p["hauteur_chargee"] + 230
    long = t * (3 * (p["largeur"] + 100) + 100) / 1000
    trajet = max(2 / 3 * long / s["vitesse_m_s"], 2 / 3 * (n - 1) * pas / 1000 / s["levage_m_s"]) + 4        # s, avec les accélérations
    cycle = 4 * s["temps_fourches_s"] + 3 * trajet + s["temps_mort_s"]
    places = 2 * n * t * 3 - 2                                                                   # moins le poste d'entrée et celui de sortie
    return dict(pas=pas, places=places, cycle_s=cycle, cycles_h=3600 / cycle, autonomie_h=places / d["n"]["palettes_h"], preparation_min=palettes_par_camion(cfg) * cycle / 60)


def boite(cfg):
    """Volume intérieur réel de la boîte, comparé au volume vendu."""
    b = cfg["emballage"]["boite"]
    e = b["epaisseur_carton"]
    aire = (b["longueur"] - 2 * e) * (b["largeur"] - 2 * e)
    inter = aire * (b["hauteur"] - 2 * e) / 1e6
    return dict(exterieur_l=b["longueur"] * b["largeur"] * b["hauteur"] / 1e6, interieur_l=inter, besoin_l=b["volume_l"], hauteur_mini_mm=b["volume_l"] * 1e6 / aire + 2 * e)


def tambour_enrobage(d):
    """Rayon et longueur du tambour de l'enrobeuse, en mm."""
    V = d["enrobeuse_m3"]
    R = min(950, max(600, round((V * 1e9 / math.pi / 4.4) ** (1 / 3) / 10) * 10))
    return R, max(2800, round(V * 1e9 / (math.pi * R * R) / 100) * 100)


def vitesse_critique(diametre_m, inclinaison_deg=90):
    """Vitesse à laquelle les billes restent collées au rebord, en tr/min."""
    return 42.3 / math.sqrt(diametre_m) * math.sqrt(math.sin(math.radians(inclinaison_deg)))


HUMIDITE_POUDRES = {"guar": 0.10, "zeolite": 0.06}             # hypothèses, valeurs usuelles des fiches
T_CUISSON, T_MAINTIEN = 95, 60                                 # solution de liant, °C


def humidite_produit(cfg):
    """Humidité du produit fini : les billes, la brume et les poudres."""
    p = cfg["produit"]
    billes = 1 - p["guar"] - p["zeolite"] - p["brumisation_eau"]
    return billes * p["humidite_sortie_secheur"] + p["brumisation_eau"] + sum(p[k] * h for k, h in HUMIDITE_POUDRES.items())


def chaleur_liant(cfg, m):
    """kW pour cuire une solution mère à 15 % puis la diluer à l'eau tiède : elle part à 60 °C."""
    return m["solution"] * 1000 * 4.19 * (T_MAINTIEN - cfg["secheur"]["temperature_ambiante"]) / 3600


def temperatures(cfg, m):
    """Température de la matière à chaque étape, en °C. Seules celles du broyage et du mélange sont calculées."""
    Ta, e = cfg["secheur"]["temperature_ambiante"], cfg["essai"]
    broyee = Ta + e["energie_broyage_kwh_t"] * 3.6 / 2.1       # toute l'énergie reste dans la farine, 2,1 kJ/kg/K : un maximum
    hf, hm = cfg["farine"]["humidite"], cfg["procede"]["humidite_melange"]
    cp = lambda masse, h, T: (masse * ((1 - h) * 1.5 + h * 4.19), T)
    flux = [cp(m["farine"], hf, broyee), cp(m["fines"], cfg["produit"]["humidite_sortie_secheur"], 30), cp(m["grosses"], e["humidite_billes_mouillees"], 28), cp(m["eau_melangeur"], 1, T_MAINTIEN)]
    return dict(ambiante=Ta, broyee=broyee, melange=sum(c * t for c, t in flux) / sum(c for c, _ in flux), assiette=30, crible=28, secheur=cfg["refroidisseur"]["temperature_entree"], froide=cfg["refroidisseur"]["temperature_sortie"], fini=25)


def bandes(cfg, m):
    """Vitesse de chaque étage du sécheur, en m/min, et temps de séjour total, en min."""
    s, d_ = cfg["secheur"], cfg["essai"]["densite_vrac_kg_l"] * 1000
    vol = m["sortie_secheur"] * 1000 / d_ / 60                  # m³/min, sans retrait au séchage
    v = lambda couche: vol / (s["largeur_bande"] / 1000 * 0.8 * couche / 1000)
    return v(s["couche_croutage_mm"]), v(s["couche_mm"])


def part_electricite(charge):
    """Part de la puissance absorbée à pleine charge : 40 % fixe, le reste suit le débit (hypothèse)."""
    return .4 + .6 * charge


def saturation(cfg, w, squelette=1500):
    """Part des vides d'une bille remplie d'eau, pour une humidité w. squelette : masse volumique des fibres, kg/m³."""
    sec = cfg["essai"]["densite_vrac_kg_l"] * 1000 / cfg["produit"]["compacite_vrac"] * 0.92
    return sec * w / (1 - w) / 1000 / (1 - sec / squelette)


def cout(cfg, kwh_t):
    """Coût des ingrédients et de l'énergie, en € par tonne de produit fini : [(nom, kg/t, €/t)]. kwh_t : électricité par tonne."""
    m, e = matiere(cfg, 1.0, "g"), cfg["essai"]
    P = cfg["capacite"]["nominale_t_h"]
    a, f = e["part_anas_lin"], m["farine"]
    liant = e[{"amidon": "prix_amidon_eur_kg", "farine_mais": "prix_farine_mais_eur_kg", "guar": "prix_guar_eur_kg"}[e["liant"]]]
    L = [("Farine de bois", f * (1 - a) * 1000, f * (1 - a) * e["prix_bois_eur_t"])]
    if a:
        L.append(("Anas de lin", f * a * 1000, f * a * e["prix_anas_eur_t"]))
    L += [("Liant", m["liant"] * 1000, m["liant"] * 1000 * liant), ("Gomme guar", m["guar"] * 1000, m["guar"] * 1000 * e["prix_guar_eur_kg"]), ("Zéolite", m["zeolite"] * 1000, m["zeolite"] * 1000 * e["prix_zeolite_eur_kg"])]
    b = sechage(cfg, matiere(cfg, P, "g"))["bois_t_h"] / P
    return L, [("Bois de la chaudière", b * 1000, b * e["prix_bois_energie_eur_t"]), ("Électricité", kwh_t, kwh_t * e["prix_electricite_eur_kwh"])]


def limites(cfg, d, variante="g"):
    """Débit maximal de produit fini permis par chaque étape, du plus faible au plus fort.

    Renvoie [(étape, t/h, base du calcul, normal)]. normal = False pour les lignes « si… », qui ne limitent pas la ligne actuelle.
    """
    m, e, c, X, E = matiere(cfg, 1.0, variante), cfg["emballage"], cfg["cadences"], cfg["capacite"]["auxiliaires_t_h"], cfg["essai"]
    n = lambda v, k=0: f"{v:.{k}f}".replace(".", ",")
    kg, nl = e["boite"]["masse_kg"], c["lignes"]
    colis, br, nb = e["colis"]["masse_kg"] / 1000, d["capacite_broyeur"], d["nb_broyeurs_installes"]
    cog, ch = cfg["cogeneration"]["puissance_mw"] * 1000, d["chaudiere_kw"]
    q = lambda k: debit_max_chaleur(cfg, k, variante=variante)
    par = f"{nl} × "
    r = [("Broyeurs, tous en marche", nb * br / m["farine"], f"{nb} × {n(br, 1)} t/h, débit de la fiche, finesse non garantie", True), ("Broyeurs, un en panne", (nb - 1) * br / m["farine"], f"{nb - 1} × {n(br, 1)} t/h", False),
         ("Mélangeur", X, "débit demandé au fabricant", True), ("Échangeur à plaques", X * d["echangeur"]["surface_dessinee"] / d["echangeur"]["surface_m2"], f"{n(d['echangeur']['surface_dessinee'])} m² de plaques, conduction à mesurer", True), ("Enrobeuse et doseurs", X, "débit demandé au fabricant", True),
         ("Sécheur, surface de bande", d["secheur_surface"] / sechage(cfg, m)["surface_m2"], f"{n(d['secheur_surface'])} m²", True),
         ("Chaleur, cogénération et chaudière", q(cog + ch), f"{n(cog / 1000, 1)} + {n(ch / 1000, 2)} MW", True), ("Chaleur, sans la chaudière", q(cog), f"{n(cog / 1000, 1)} MW, valeur à confirmer", False),
         ("Tamis final", cfg["tamis"]["capacite_t_h"] / m["sortie_secheur"], f"{n(cfg['tamis']['capacite_t_h'], 1)} t/h entrants", True),
         ("Formeuses de boîtes", nl * c["formeuse_boites_min"] * 60 * kg / 1000, par + f"{c['formeuse_boites_min']:g} boîtes/min de {n(kg, 1)} kg", True),
         ("Doseuses", nl * c["doseuse_boites_min"] * 60 * kg / 1000, par + f"{c['doseuse_boites_min']:g} boîtes/min de {n(kg, 1)} kg", True),
         ("Mise en caisse", nl * c["regroupeuse_colis_h"] * colis, par + f"{c['regroupeuse_colis_h']} colis/h", True), ("Palettiseurs", nl * c["palettiseur_colis_h"] * colis, par + f"{c['palettiseur_colis_h']} colis/h", True),
         ("Banderoleuses", nl * c["banderoleuse_palettes_h"] * colis * e["palette"]["colis"], par + f"{c['banderoleuse_palettes_h']} palettes/h", True),
         ("Stockage automatique des palettes", d["stockage"]["cycles_h"] * colis * e["palette"]["colis"], f"{d['stockage']['cycles_h']:.0f} palettes/h, en entrée et en sortie", True),
         ("Conditionnement, une ligne arrêtée", (nl - 1) * c["palettiseur_colis_h"] * colis, f"{nl - 1} ligne sur {nl}", False)]
    if variante == "g":
        s = cfg["formation"]["assiettes"]
        r += [("Assiettes granulatrices", s["nombre"] * E["capacite_assiette_t_h"] / m["sortie_formation"], f"{s['nombre']} × {n(E['capacite_assiette_t_h'], 1)} t/h, à prouver par l'essai", True),
              ("Assiettes, une arrêtée", (s["nombre"] - 1) * E["capacite_assiette_t_h"] / m["sortie_formation"], f"{s['nombre'] - 1} assiettes", False),
              ("Crible des billes mouillées", X, "débit demandé au fabricant", True)]
    else:
        s = cfg["formation"]["presse"]
        r.append(("Presses à rouleaux, puissance", s["nombre"] * d["kw_presse"] / s["energie_kwh_t"] / m["melange"], f"{s['nombre']} × {d['kw_presse']:g} kW, non prouvé", True))
    return sorted(r, key=lambda t: t[1])


def maximum(cfg, d, variante="g"):
    """(débit maximal de la ligne, étapes qui le fixent, étape suivante, son débit)."""
    l = [x for x in limites(cfg, d, variante) if x[3]]
    v = l[0][1]
    suite = next(x for x in l if x[1] >= v + 0.005)
    return v, [x[0] for x in l if x[1] < v + 0.005], suite[0], suite[1]
