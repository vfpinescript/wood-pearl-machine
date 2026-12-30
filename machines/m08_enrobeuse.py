"""8. Enrobeuse à tambour rotatif, avec doseurs de gomme guar et de zéolite. Origine : bord gauche, axe y."""
import math
from common.bilan import moteur, prix
from common.forme import Machine


def construire(cfg, d):
    p, x = cfg["produit"], d["x"]
    V = d["enrobeuse_m3"]                                    # volume du tambour
    R = min(950, max(600, round((V * 1e9 / math.pi / 4.4) ** (1 / 3) / 10) * 10))
    L = max(2800, round(V * 1e9 / (math.pi * R * R) / 100) * 100)
    if L > 4600:
        raise ValueError("Tambour d'enrobage trop long : réduire capacite.auxiliaires_t_h ou prévoir deux enrobeuses")
    kw = moteur(1.1 * V)
    m = Machine("enrobeuse", "Enrobeuse à tambour", 8, role="Dépose à froid la gomme guar et la zéolite, toujours après le séchage", masse_kg=round(1800 + 280 * V, -2), kw=kw + 3.8, origine="Europe ou Chine", prix_keur=prix(60, 150, V / 9),
                specs={"Tambour": f"Ø {2 * R / 1000:.2f} × {L / 1000:g} m, incliné de 2°", "Débit": f"{cfg['capacite']['auxiliaires_t_h']:g} t/h, soit {d['m3_h']:.0f} m³/h de billes légères", "Gomme guar": f"{x['guar'] * 1000:.0f} kg/h ({p['guar'] * 100:g} %)",
                       "Zéolite": f"{x['zeolite'] * 1000:.0f} kg/h ({p['zeolite'] * 100:g} %)", "Brumisation": f"{x['brumisation'] * 1000:.0f} L/h d'eau pour l'adhérence (hypothèse)", "Séjour": "environ 4 min", "Doseurs": "alimentés depuis les big bags"})
    x0, z0 = 720, R + 760
    dz = math.sqrt((R + 185) ** 2 - 470 ** 2) - 10            # galets tangents aux bandages
    a = math.radians(2)
    ax = (math.cos(a), 0, -math.sin(a))
    P = lambda t: (x0 + t * ax[0], 0, z0 + t * ax[2])
    with m.mobile("tambour", P(0), ax, 9):
        with m.enveloppe():
            m.anneau("Virole de tambour", P(0), ax, R, R - 10, L, "etape")
        for t in (L * .2, L * .77):
            m.anneau("Bandage", P(t), ax, R + 55, R - 2, 130, "inox")
        m.anneau("Couronne d'entraînement", P(L * .47), ax, R + 40, R - 2, 90, "sombre")
        for k in range(24):
            t = 2 * math.pi * k / 24
            q = P(L * .47)
            m.cyl("Dent de couronne", (q[0], (R + 42) * math.cos(t), q[2] + (R + 42) * math.sin(t)), ax, 16, 90, "sombre")
        for k in range(8):
            t = math.pi * k / 4
            q, s = P(60), P(L - 60)
            m.barre("Releveur", (q[0], (R - 45) * math.cos(t), q[2] + (R - 45) * math.sin(t)), (s[0], (R - 45) * math.cos(t), s[2] + (R - 45) * math.sin(t)), 14, 70, "inox")
    m.effet("tambour", p=list(P(60)), p1=list(P(L - 60)), R=R - 20, f=.18, tr=9, m="billes", poudre=1)
    for t in (L * .2, L * .77):
        q = P(t)
        for s in (-1, 1):
            m.cyl("Galet", (q[0], s * 470, q[2] - dz), ax, 130, 130, "sombre")
            m.boite("Palier de galet", q[0] - 80, q[0] + 210, s * 470 - 110, s * 470 + 110, 400, q[2] - dz - 60, "chassis")
    with m.enveloppe():
        m.anneau("Carter de couronne", P(L * .47 - 40), ax, R + 110, R + 60, 170, "capot")
    xs = P(L)[0]
    m.boite("Châssis", 500, xs + 130, -680, -560, 200, 400, "chassis")
    m.boite("Châssis", 500, xs + 130, 560, 680, 200, 400, "chassis")
    for x_ in (520, x0 + L * .25, x0 + L * .68, xs - 240):
        m.boite("Traverse", x_, x_ + 120, -560, 560, 220, 380, "chassis")
        for y in (-680, 560):
            m.boite("Pied", x_, x_ + 120, y, y + 120, 0, 200, "chassis")
            m.capteur("pesage", (x_ + 60, y + (0 if y < 0 else 120), 120), "-y" if y < 0 else "y") if x_ in (520, xs - 240) else None
    xm = P(L * .47)[0]
    with m.enveloppe():
        m.boite("Carter de pignon", xm - 110, xm + 190, -R - 290, -R - 20, 400, 1000, "capot")
    m.reducteur((xm + 190, -R - 170, 720), "x", 170)
    m.moteur((xm + 420, -R - 170, 720), "x", kw)
    m.boite("Console moteur", xm - 90, xm + 1300, -R - 330, -680, 330, 400, "chassis")
    with m.enveloppe():
        m.boite("Caisson d'entrée", 50, x0 + 40, -R + 60, R - 60, 700, z0 + R - 20, "capot")
        m.boite("Caisson de sortie", xs - 40, xs + 420, -R - 60, R + 60, 560, z0 + R - 60, "capot")
    m.boite("Pied de caisson", 100, 600, -500, 500, 0, 700, "chassis")
    m.boite("Entrée des billes", 130, 480, -260, 260, z0 + R - 20, z0 + R + 230, "acier")
    for y in (-R - 20, R - 80):
        m.boite("Pied de caisson", xs + 20, xs + 380, y, y + 100, 0, 560, "chassis")
    m.tremie("Goulotte de sortie", (xs, xs + 380, -400, 400), 560, (xs + 60, xs + 320, -160, 160), 420, "acier")
    m.trappe((xs + 420, 0, 1400), "x", 560, 560, "Porte de visite")
    m.trappe((50, 0, 1200), "-x", 480, 480)
    # brumisation
    m.tuyau("Rampe de brumisation", [(250, 150, z0 + 350), (x0 + 1500, 150, z0 + 300)], 22, "eau", False)
    for k in range(5):
        m.buse((x0 + 200 + k * 260, 150, z0 + 290), (0, -.4, -1), 45, R * .9)
    m.cyl("Cuve d'eau", (250, -R - 350, 0), "z", 220, 800, "eau")
    m.boite("Pompe de brumisation", 420, 700, -R - 460, -R - 240, 0, 260, "sombre")
    m.tuyau("Tuyau d'eau", [(250, -R - 350, 780), (250, -R - 350, z0 + 300), (250, -R + 60, z0 + 300)], 20, "eau", False)
    # doseurs pondéraux, alimentés par aspiration depuis les big bags
    yd = R + 300
    for i, (nom, larg) in enumerate((("gomme guar", 700), ("zéolite", 900))):
        xx = 60 + i * 1080
        m.chassis(xx, xx + larg, yd, yd + larg, 0, 1650, 70)
        m.tremie(f"Trémie de {nom}", (xx, xx + larg, yd, yd + larg), 2500, (xx + larg / 2 - 130, xx + larg / 2 + 130, yd + larg / 2 - 130, yd + larg / 2 + 130), 1800, "inox")
        yc, xc = yd + larg / 2, xx + larg / 2
        m.boite("Couvercle de trémie", xx - 10, xx + larg + 10, yd - 10, yd + larg + 10, 2500, 2540, "etape")
        m.cyl(f"Récepteur à vide de {nom}", (xc, yc, 2540), "z", 210, 420, "inox")
        m.cyl("Tête filtrante", (xc, yc, 2960), "z", 225, 160, "capot")
        m.capteur("niveau", (xx + larg - 90, yc, 2540), "z")
        m.capteur("pesage", (xx + larg, yd + 60, 1580), "x")
        m.ports["guar" if i == 0 else "zeolite"] = (xc, yc, 3120)
        m.boite("Doseur pondéral", xc - 170, xc + 170, yc - 200, yc + 200, 1600, 1800, "etape2")
        m.moteur((xc, yc + 200, 1700), "y", 0.37, "Moteur de doseur")
        if i:
            m.tube(f"Vis de {nom}", (xc, yc - 200, 1690), (xc, yd - 150, 1690), 60, "acier")
            m.tube(f"Vis de {nom}", (xc, yd - 150, 1690), (420, yd - 150, 1690), 60, "acier")
            m.tube(f"Vis de {nom}", (420, yd - 150, 1690), (420, R - 80, 1690), 60, "acier")
        else:
            m.tube(f"Vis de {nom}", (xc - 100, yc - 200, 1690), (xc - 100, R - 80, 1690), 50, "acier")
    m.passerelle(60, 2040, yd + 960, yd + 1660, 1500, "NOE")
    m.echelle(1050, yd + 1720, 0, 2550, vers="y", crinoline=False)
    m.cyl("Piquage d'aspiration", (xs + 200, 0, z0 + R - 60), "z", 100, 300, "conduit")
    m.registre((xs + 200, 0, z0 + R + 120), "z", 100)
    for y in (-R - 250, R + 235):
        if y > 0:
            continue
        m.boite("Garde de tambour", x0 + 60, xm - 160, -R - 190, -R - 175, 1000, z0 + 300, "poly")
        m.boite("Garde de tambour", xm + 240, xs - 60, -R - 400, -R - 385, 1100, z0 + 300, "poly")
    m.capteur("temperature", (xs + 420, 300, 900), "x")
    m.panneautage("x", xs + 420, -R - 60, R + 60, 560, z0 + R - 60, 2, 2, 50, 5, "sombre", 240)
    m.panneautage("-x", 50, -R + 60, R - 60, 700, z0 + R - 20, 2, 2, 50, 5, "sombre", 240)
    for f_, y_ in (("-y", -R - 60), ("y", R + 60)):
        m.panneautage(f_, y_, xs - 40, xs + 420, 560, z0 + R - 60, 1, 2, 44, 5, "sombre", 200)
    for t in (L * .2, L * .77):                                   # butées, graissage et vis des paliers de galets
        q = P(t)
        for s in (-1, 1):
            z_ = q[2] - dz - 60
            with m.menu():
                m.cyl("Axe de galet", (q[0] - 80, s * 470, q[2] - dz), ax, 34, 290, "acier")
                m.boite("Chapeau de palier", q[0] - 78, q[0] - 18, s * 470 - 70, s * 470 + 70, z_, z_ + 130, "sombre")
                m.boite("Chapeau de palier", q[0] + 140, q[0] + 200, s * 470 - 70, s * 470 + 70, z_, z_ + 130, "sombre")
            for dx in (-48, 170):
                for dy in (-52, 52):
                    m.vis_hexa((q[0] + dx, s * 470 + dy, z_ + 130), "z", 14)
    m.collerette(130, 480, -260, 260, z0 + R + 230, -1)
    m.tuyau("Air comprimé de brumisation", [(250, 260, z0 + 420), (x0 + 1500, 260, z0 + 370)], 12, "air", False)
    m.armoire(xs - 900, -R - 850, larg=500, h=1600)
    m.aru(900, -R - 550)
    m.panneau_ex(380, -R + 55, 1300, c=280)
    m.atex(20, 80, 1900, yd + 20, yd + 850, 1810, 2500)
    m.atex(22, 0, 2100, yd - 150, yd + 1100, 1300, 3400)
    m.atex(22, 50, xs + 420, -R, R, 560, z0 + R)
    m.ports.update(entree=(300, 0, z0 + R + 230), sortie=(xs + 190, 0, 420), asp=(xs + 200, 0, z0 + R + 240))
    return m
