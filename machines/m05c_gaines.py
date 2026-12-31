"""5c. Gaines d'air du sécheur et réseau d'eau chaude. Coordonnées du hall."""
from common.bilan import chaleur_billes, kwh_par_kg, prix
from common.forme import Machine


def gaines(cfg, d, sec, cen, W):
    """Air chaud soufflé, air humide extrait et part recirculée, entre le sécheur et la centrale d'air."""
    s, g_ = cfg["secheur"], d["gaines"]
    m = Machine("gaines_secheur", "Gaines d'air du sécheur", 5, role="Amène l'air chaud et ramène l'air humide à la centrale, dont une partie est réutilisée", masse_kg=4200, origine="Europe", prix_keur=prix(70, 160, d["secheur_air"] / 209000),
                specs={"Air soufflé": f"{d['secheur_air']:.0f} m³/h à la capacité mécanique", "Air recirculé": f"{s['part_recirculee'] * 100:.0f} %" if s["recuperation"] else "aucun", "Section": f"air chaud {g_['larg']} × {g_['haut']} mm, air humide Ø {2 * g_['extraction']} mm, à {s['vitesse_gaines_m_s']:g} m/s au plus", "Isolation": "laine de roche, tôle d'aluminium",
                       "Chaleur par kg d'eau": f"{kwh_par_kg(cfg):.2f} kWh"})
    dep, hum, rec, ac = cen.port("depart"), cen.port("humide"), cen.port("recircule"), sec.port("air_chaud")
    g = d["gaines"]
    re_, rh, rr = g["extraction"], g["echangeur"], g["recircule"]
    m.gaine_rect("Gaine d'air chaud", [dep, (dep[0], dep[1], ac[2]), (dep[0], ac[1], ac[2])], g["larg"], g["haut"])
    m.collerette(dep[0] - g["larg"] / 2 - 20, dep[0] + g["larg"] / 2 + 20, dep[1] - g["haut"] / 2 - 20, dep[1] + g["haut"] / 2 + 20, dep[2] + 10, 1)
    ex = [(x + sec.x, sec.y, z) for x, _, z in sec.m.extractions]
    zz, yc = ex[0][2] + re_ + 150, sec.y + 2350
    for x, y, z in ex:
        m.conduit("Gaine d'air humide", [(x, y, z), (x, y, zz), (x, yc, zz)], re_, "calorifuge")
    xs = [p[0] for p in ex] + [hum[0], rec[0]]
    m.tube("Collecteur d'air humide", (min(xs), yc, zz), (max(xs), yc, zz), re_ + 15, "calorifuge")
    m.conduit("Gaine d'air humide vers l'échangeur", [(hum[0], yc, zz), (hum[0], hum[1], zz), hum], rh, "calorifuge")
    m.conduit("Gaine d'air recirculé", [(rec[0], yc, zz), (rec[0], rec[1], zz), rec], rr, "calorifuge")
    for x, y, z, r, axe in ((hum[0], W - 1200, zz, rh, "y"), (rec[0], W - 1200, zz, rr, "y")):
        m.registre((x, y, z), axe, r, "Registre motorisé")
        m.boite("Servomoteur de registre", x - 90, x + 90, y - 60, y + 60, z + r + 25, z + r + 200, "capot")
    m.capteur("humidite", (hum[0] - rh, W - 1900, zz), "-x")
    m.capteur("temperature", (dep[0] - g["larg"] / 2, W - 1500, ac[2]), "-x")
    for x, y, z, r in ((hum[0], W + 600, zz, rh), (rec[0], W + 600, zz, rr), (dep[0], W + 500, ac[2], g["haut"] / 2)):
        b = g["larg"] / 2 if x == dep[0] else r
        m.boite("Solin de traversée de mur", x - b - 90, x + b + 90, W + 170, W + 200, z - r - 90, z + r + 90, "acier")
    for x in (min(xs) + 700, max(xs) - 700):
        for y in (yc - re_ - 60, yc + re_ + 36):
            m.boite("Suspente de gaine", x - 12, x + 12, y, y + 24, zz - re_ - 30, cfg["hall"]["hauteur"] - 400, "acier")
        m.boite("Berceau de gaine", x - 40, x + 40, yc - re_ - 60, yc + re_ + 60, zz - re_ - 70, zz - re_ - 20, "chassis")
    m.effet("air", pts=[list(dep), [dep[0], dep[1], ac[2]], [dep[0], ac[1], ac[2]]])
    return m


def eau_chaude(cfg, d, chd, cen, res):
    """Départ et retour d'eau chaude entre la chaudière et la centrale, et raccord en attente vers la cogénération existante."""
    m = Machine("eau_chaude", "Réseau d'eau chaude", 5, role="Porte la chaleur de la chaudière et de la cogénération à la centrale d'air", masse_kg=1500, kw=11, origine="Europe", prix_keur=(35, 90),
                specs={"Chaudière": "départ 105 °C, retour 80 °C", "Cogénération": f"{cfg['cogeneration']['puissance_mw']:g} MW, raccord en attente vers l'installation existante", "Pompes": "2 × 5,5 kW, à vitesse variable", "À confirmer": "chiffres réels de la cogénération"})
    a, b, c, e = chd.port("depart"), chd.port("retour"), cen.m.ports_eau[1], cen.m.ports_eau[0]
    H = 3300
    for i, (p, z, nom) in enumerate(((a, H - 500, "Départ d'eau chaude"), (b, 600, "Retour d'eau chaude"))):
        x, y = c[0] + cen.x, c[1] + cen.y
        y2, zz = y + 700 + i * 260, 4700 + i * 260
        m.tuyau(nom, [p, (p[0], p[1], zz), (p[0], y2, zz), (x, y2, zz), (x, y2, z), (x, y, z)], 85, "calorifuge")
        x, y3 = e[0] + cen.x, e[1] + cen.y
        m.tuyau(("Départ" if i == 0 else "Retour") + " de la cogénération", [(x, y3, z), (x, y3 + 2600 + i * 350, z)], 85, "calorifuge")
        m.vanne((x, y3 + 1500, z), "y", 85)
        m.boite("Étiquette : vers la cogénération", x - 170, x + 170, y3 + 2620 + i * 350, y3 + 2626 + i * 350, z - 60, z + 60, "blanc")
        m.boite("Support de tuyauterie", x - 60, x + 60, y3 + 2000, y3 + 2100, 60, z - 90, "chassis")
        xm = chd.x + chd.m.larg_utile * .86
        m.boite("Poteau de tuyauterie", xm - 60, xm + 60, y2 - 60, y2 + 60, 60, zz - 90, "chassis")
        xp = chd.x + 7600
        m.boite("Socle de pompe", xp - 200, xp + 500, y2 - 150 + i * 600, y2 + 150 + i * 600, 80, 240, "chassis")
        m.cyl("Pompe d'eau chaude", (xp - 100, y2 + i * 600, 400), "x", 130, 200, "capot")
        m.moteur((xp + 110, y2 + i * 600, 400), "x", 5.5, "Moteur de pompe")
    return m


def eau_billes(cfg, d, ref, cen, W):
    """Boucle d'eau entre le refroidisseur à plaques et la batterie de préchauffage de la centrale d'air."""
    q, net = chaleur_billes(cfg, d["n"])
    r = cfg["refroidisseur"]
    m = Machine("eau_billes", "Boucle d'eau chaude des billes", 5, role="Porte la chaleur des billes, prise par le refroidisseur à plaques, à l'air neuf du séchage", masse_kg=420, origine="Europe", prix_keur=(12, 30),
                specs={"Chaleur": f"{q:.0f} kW à {cfg['capacite']['nominale_t_h']:g} t/h", "Gain net au séchage": f"{net:.0f} kW, car l'échangeur d'air récupère un peu moins", "Eau": f"aller {r['eau_sortie']} °C, retour {r['eau_entree']} °C, {d['echangeur']['eau_m3_h']:.1f} m³/h", "Tube": "DN 50, calorifugé"})
    c, f = [(x + cen.x, y + cen.y, z) for x, y, z in (cen.m.eau_billes["chaude"], cen.m.eau_billes["froide"])]
    ec, pp = ref.port("eau_chaude"), ref.port("pompe")
    xm, zc, zf = ref.x + ref.m.ports["pompe"][0] + 330, c[2], c[2] - 350
    ym = W + 620
    m.tuyau("Eau chaude vers la centrale d'air", [ec, (ec[0], ec[1] + 330, ec[2]), (xm, ec[1] + 330, ec[2]), (xm, ec[1] + 330, zc), (xm, ym, zc), (c[0], ym, zc), c], 30, "calorifuge")
    m.tuyau("Retour d'eau froide", [(f[0], f[1], f[2]), (f[0], ym - 160, f[2]), (f[0], ym - 160, zf), (xm - 160, ym - 160, zf), (xm - 160, pp[1], zf), (xm - 160, pp[1], pp[2]), pp], 30, "eau")
    for x, z in ((xm, zc), (xm - 160, zf)):
        m.boite("Solin de traversée de mur", x - 80, x + 80, W + 170, W + 200, z - 80, z + 80, "acier")
    x = min(c[0], f[0]) + 1500
    while x < xm - 400:                                    # consoles sur le mur
        m.barre("Console de tuyauterie", (x, W + 165, zf - 60), (x, ym + 60, zf - 60), 50, 50, "chassis")
        m.barre("Potelet de console", (x, ym, zf - 60), (x, ym, zc - 34), 40, 40, "chassis")
        x += 2500
    m.vanne((xm, W - 900, zc), "y", 30)
    return m
