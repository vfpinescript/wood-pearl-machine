"""Chapitres du mode « Suivre la farine » : temps réels tirés des bilans, état de la matière et cadrage de la caméra.

Le lot suivi est la farine nécessaire pour remplir une palette.
"""
import math
from common import bilan


def _long(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) / 1000


def chapitres(cfg, ligne):
    d, n, e, T = ligne.d, ligne.d["n"], cfg["essai"], ligne.troncons
    hs, w, hf = cfg["produit"]["humidite_sortie_secheur"], e["humidite_billes_mouillees"], cfg["farine"]["humidite"]
    dia, pal, nl = cfg["produit"]["diametre_bille_mm"], cfg["emballage"]["palette"], cfg["cadences"]["lignes"]
    lot = pal["masse_kg"]
    k = lambda flux: lot * flux / n["produit"]                   # masse du lot quand toute la ligne porte ce débit
    m_far, m_mel, m_hum, m_sec, m_fin = k(n["farine"]), k(n["entree_secheur"] * (1 - w) / (1 - cfg["procede"]["humidite_melange"])), k(n["entree_secheur"]), k(n["sortie_secheur"]), lot
    dq = n["sortie_formation"] / cfg["formation"]["assiettes"]["nombre"]
    bv = lambda t, v: max(5.0, _long(T[t]) / v)                  # durée d'un transfert à la vitesse v (m/s)
    emplac = next(p.m for p in ligne.poses if p.m.ident == "stockage_palettes").emplacements
    Ta, Th, Tc = cfg["secheur"]["temperature_ambiante"], cfg["secheur"]["temperature_croutage"], cfg["cogeneration"]["temperature_air"]
    Tb = bilan.temperatures(cfg, n)["broyee"]
    Ts = 58                                                       # billes à la sortie du sécheur (estimation)
    fin = cfg["refroidisseur"]["temperature_sortie"]
    # (tronçon, durée réelle en s, durée dans la visite en s, humidité, température, diamètre, masse, débit, forme, caméra)
    # caméra : direction (x, haut, vers l'avant), distance au début, au milieu et à la fin, en m
    ch = []

    def chapitre(nom, texte, *plans):
        ch.append(dict(nom=nom, texte=texte, plans=[p for p in plans if p]))

    def plan(t, s, v, hum, tem, di, ma, q, forme, cam, **o):
        d2 = lambda x: list(x) if isinstance(x, (list, tuple)) else [x, x]
        return dict(t=t, s=round(s, 1), v=v, h=d2(hum), c=d2(tem), dia=d2(di), kg=[round(x, 1) for x in d2(ma)], q=round(q, 2), f=forme, cam=cam, **o)
    f0, far = 0.4, n["farine"]
    fine = e["finesse_broyage_um"] / 1000
    chapitre("Livraison", "Le camion vide la farine dans la fosse. Un élévateur la monte aux silos.",
             plan("fosse", 600, 12, hf, Ta, f0, m_far, far, "farine", [[.75, .5, 1], 13, 9, 6]), plan("elev_reception", bv("elev_reception", .9), 13, hf, Ta, f0, m_far, far, "farine", [[-.6, .35, 1], 8, 13, 10]))
    chapitre("Silos", f"La farine attend dans les silos, qui tiennent {cfg['stockage_amont']['autonomie_h']} h de production.",
             plan("silo", cfg["stockage_amont"]["autonomie_h"] * 3600, 10, hf, Ta, f0, m_far, far, "farine", [[-.5, .35, 1], 11, 13, 9]), plan("vers_tampon", bv("vers_tampon", .5), 11, hf, Ta, f0, m_far, far, "farine", [[-.2, .3, 1], 8, 12, 9]))
    chapitre("Silo tampon", "Il lisse le débit avant les broyeurs.", plan("tampon", d["tampon_h"] * 3600, 8, hf, Ta, f0, m_far, far, "farine", [[.5, .3, 1], 8, 9, 7]))
    chapitre("Broyage", f"L'EcoPulser éclate les fibres par ondes de choc, sans les toucher. Finesse visée : {e['finesse_broyage_um']:g} µm, à prouver par un essai.",
             plan("vers_broyeur", bv("vers_broyeur", .6), 10, hf, Ta, f0, m_far, far, "farine", [[.35, .5, 1], 9, 8, 4.5]), plan("broyeur", 15, 9, [hf, hf], [Ta, Tb], [f0, fine], m_far, far / d["nb_broyeurs_installes"], "farine", [[-.45, .42, 1], 4, 2.6, 3]))
    chapitre("Mélange", "Deux arbres à pales mêlent la farine, les fines et les billes recyclées, puis l'eau et le liant.",
             plan("vers_melangeur", bv("vers_melangeur", .6), 9, hf, Tb, fine, m_far, far, "farine", [[.1, .5, 1], 5, 7, 5]),
             plan("melangeur", 150, 13, [hf, cfg["procede"]["humidite_melange"]], [Tb, 35], fine, [m_far, m_mel], n["melange"], "mélange humide", [[-.2, .55, 1], 4.5, 3.4, 4]))
    chapitre("Granulation", f"Dans l'assiette, les billes roulent et grossissent en {d['sejour_assiette_min']:.0f} minutes environ.",
             plan("vers_assiette", bv("vers_assiette", .6), 13, cfg["procede"]["humidite_melange"], 33, fine, m_mel, n["entree_formation"], "mélange humide", [[.25, .4, 1], 6, 9, 6.5]),
             plan("assiette", d["sejour_assiette_min"] * 60, 30, [cfg["procede"]["humidite_melange"], w], [33, 30], [1, dia], [m_mel, m_hum], dq, "bille humide", [[.12, .7, 1], 7, 4.8, 5.4], tour=1))
    chapitre("Classement", f"{e['part_bonnes'] * 100:.0f} % des billes ont la bonne taille. Les petites retournent aux assiettes, les grosses sont broyées.",
             plan("vers_crible", bv("vers_crible", .5), 12, w, 29, dia, m_hum, n["sortie_formation"], "bille humide", [[.3, .45, 1], 5, 7, 5]), plan("crible", 40, 9, w, 28, dia, m_hum, n["sortie_formation"], "bille humide", [[.2, .55, 1], 4.6, 3.4, 4]))
    chapitre("Séchage", f"{cfg['secheur']['nombre_etages']} étages : une croûte se forme en haut, à air doux, puis les billes sèchent jusqu'à {hs * 100:.0f} %.",
             plan("vers_secheur", bv("vers_secheur", .45), 9, w, 28, dia, m_hum, n["entree_secheur"], "bille humide", [[-.3, .35, 1], 6, 9, 7]),
             plan("secheur", d["sejour_secheur_min"] * 60, 40, [w, hs], [28, Ts], dia, [m_hum, m_sec], n["entree_secheur"], "bille sèche", [[.12, .22, 1], 7.5, 6.2, 7.5], seche=1))
    chapitre("Refroidissement", "Les billes descendent entre des plaques pleines d'eau. L'eau repart chaude vers le séchage.",
             plan("vers_refroidisseur", bv("vers_refroidisseur", .45), 7, hs, Ts, dia, m_sec, n["sortie_secheur"], "bille sèche", [[.2, .4, 1], 6, 7, 5]),
             plan("refroidisseur", d["refroidisseur_m3"] * 1000 / n["litres_h"] * 3600, 10, hs, [Ts, fin], dia, m_sec, n["sortie_secheur"], "bille sèche", [[-.35, .4, 1], 5, 4, 4.5]))
    chapitre("Tamis final", "Les billes traversent le hall, puis perdent leurs dernières poussières.",
             plan("retour", bv("retour", .5), 17, hs, fin, dia, m_sec, n["sortie_secheur"], "bille sèche", [[.35, .55, 1], 8, 12, 8]), plan("tamis", 40, 8, hs, fin, dia, [m_sec, k(n["billes"])], n["sortie_secheur"], "bille sèche", [[-.2, .65, 1], 5, 3.6, 4]))
    chapitre("Enrobage", "Un brouillard d'eau fixe la gomme guar et la zéolite sur les billes sèches.",
             plan("enrobeuse", d["enrobeuse_m3"] * .18 * 1000 / n["litres_h"] * 3600, 16, hs, fin, dia, [k(n["billes"]), m_fin], n["produit"], "bille enrobée", [[-.25, .45, 1], 5.5, 4, 4.6]))
    b, c = cfg["emballage"]["boite"], cfg["emballage"]["colis"]
    par = n["produit"] / nl
    chapitre("Mise en boîtes", f"Chaque boîte reçoit {b['volume_l']:g} litres, soit environ {str(round(b['masse_kg'], 1)).replace('.', ',')} kg.",
             plan("vers_doseuse", bv("vers_doseuse", .45), 10, hs, fin, dia, m_fin, n["produit"], "bille enrobée", [[.1, .45, 1], 5, 7, 5]), plan("doseuse", 150, 14, hs, fin, dia, m_fin, par, "boîte", [[-.45, .55, 1], 4.4, 3.2, 3.6], depuis=.35, avant="bille enrobée"))
    chapitre("Mise en caisse", f"{cfg['emballage']['boites_par_colis']} boîtes entrent dans une caisse de {b['volume_l'] * cfg['emballage']['boites_par_colis']:g} litres.",
             plan("regroupeuse", 45, 9, hs, fin, dia, m_fin, par, "caisse", [[.2, .5, 1], 4, 3.2, 3.6], depuis=.45, avant="boîte"))
    chapitre("Palettisation", f"Le portique empile {pal['colis']} caisses, en {pal['couches']} couches.",
             plan("palettiseur", 3600 / (n["palettes_h"] / nl), 16, hs, fin, dia, m_fin, par, "palette", [[.45, .55, 1], 5, 4.6, 5.5], depuis=.85, avant="caisse"))
    chapitre("Banderolage", "La palette tourne et le film la maintient.", plan("banderoleuse", 130, 11, hs, fin, dia, m_fin, par, "palette", [[.3, .4, 1], 6, 5, 6], arret=[.25, .8, round((T["banderoleuse"][1][0] - T["banderoleuse"][0][0]) / (T["banderoleuse"][2][0] - T["banderoleuse"][0][0]), 3)], rotation=1))
    chapitre("Stockage", "Le transstockeur range la palette, sans chariot ni opérateur.", plan("stockage", emplac / n["palettes_h"] / 2 * 3600, 24, hs, fin, dia, m_fin, n["produit"], "palette", [[-.55, .5, 1], 8, 9, 9], caps=[0, 0, 0, 0, 90, 90, 90, 90, 90, 90, 90], robot=[6, 10]))
    chapitre("Chargement", "Le camion se remplit d'un coup : 33 palettes glissent ensemble dans la remorque.".replace("33", str(ligne.auto["n"])), plan("chargement", d["stockage"]["preparation_min"] * 30 + cfg["stockage_auto"]["chargement_min"] * 60, 30, hs, fin, dia, m_fin, n["produit"], "palette", [[-.35, .5, 1], 9, 9, 13],
             caps=[90, 90, 90, 90, 90, 90, 90, 0, 0, 0, 0, 0, 0, 0], robot=[0, 4], nav=[8, 10], pousse=[11, 12], rang=10))
    for x in ch:
        for a in (" kg", " litres", " h ", " µm", " %", " minutes"):
            x["texte"] = x["texte"].replace(a, "\u00a0" + a[1:])
        for p in x["plans"]:
            p["pts"] = [[round(float(a)) for a in q] for q in T[p["t"]]]
    return dict(lot=round(lot), chapitres=ch, note="Temps réels calculés ; températures estimées")
