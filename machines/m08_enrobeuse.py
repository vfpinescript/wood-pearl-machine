"""8. Enrobeuse à tambour rotatif, avec doseurs de gomme guar et de zéolite. Origine : bord gauche, axe y."""
import math
from common.bilan import moteur
from common.forme import Machine


def construire(cfg, d):
    p, b = cfg["produit"], d["aux"]["a"]
    R = round(700 * math.sqrt(d["ratio_aux"]) / 10) * 10          # même longueur, tambour plus gros
    if R > 770:
        raise ValueError("Tambour trop gros pour son châssis : réduire capacite.auxiliaires_t_h")
    kw = moteur(6.5 * d["ratio_aux"])
    m = Machine("enrobeuse", "Enrobeuse à tambour", 8, role="Dépose à froid la gomme guar et la zéolite", masse_kg=3500, kw=kw + 3.8, origine="Chine ou Europe",
                prix_keur=(40, 100), specs={"Tambour": f"Ø {2 * R / 1000:.1f} × 3,4 m, incliné de 2°", "Gomme guar": f"{b['guar'] * 1000:.0f} kg/h ({p['guar'] * 100:g} %)",
                                          "Zéolite": f"{b['zeolite'] * 1000:.0f} kg/h ({p['zeolite'] * 100:g} %)",
                                          "Brumisation": f"{b['brumisation'] * 1000:.0f} L/h d'eau pour l'adhérence (hypothèse)", "Doseurs": "alimentés depuis les big bags", "Débits": f"donnés pour {cfg['capacite']['auxiliaires_t_h']:g} t/h de produit fini"})
    x0, L, z0 = 720, 3400, 1420
    dz = math.sqrt((R + 185) ** 2 - 470 ** 2) - 10          # galets tangents aux bandages
    a = math.radians(2)
    ax = (math.cos(a), 0, -math.sin(a))
    P = lambda t: (x0 + t * ax[0], 0, z0 + t * ax[2])
    m.cyl("Tambour", P(0), ax, R, L)
    for t in (700, 2600):
        m.cyl("Bandage", P(t), ax, R + 55, 130, "inox")
        for s in (-1, 1):
            q = P(t)
            m.cyl("Galet", (q[0], s * 470, q[2] - dz), ax, 130, 130, "sombre")
            m.boite("Palier de galet", q[0] - 80, q[0] + 210, s * 470 - 110, s * 470 + 110, 400, q[2] - dz - 60, "chassis")
    m.cyl("Couronne d'entraînement", P(1600), ax, R + 40, 90, "sombre")
    m.anneau("Carter de couronne", P(1560), ax, R + 110, R + 60, 170, "capot")
    m.boite("Châssis", 500, 4250, -680, -560, 200, 400, "chassis")
    m.boite("Châssis", 500, 4250, 560, 680, 200, 400, "chassis")
    for x in (520, 1550, 3000, 3880):
        m.boite("Traverse", x, x + 120, -560, 560, 220, 380, "chassis")
        for y in (-680, 560):
            m.boite("Pied", x, x + 120, y, y + 120, 0, 200, "chassis")
    m.boite("Carter de pignon", 2230, 2530, -980, -700, 400, 1000, "capot")
    m.moteur((2530, -840, 720), "x", kw)
    m.boite("Console moteur", 2250, 3150, -980, -680, 330, 400, "chassis")
    m.boite("Caisson d'entrée", 50, x0 + 40, -620, 620, 700, 2150, "capot")
    m.boite("Pied de caisson", 100, 600, -500, 500, 0, 700, "chassis")
    m.boite("Entrée des billes", 130, 480, -260, 260, 2150, 2400, "acier")
    xs = P(L)[0]
    m.boite("Caisson de sortie", xs - 40, xs + 420, -780, 780, 560, 2050, "capot")
    m.boite("Pied de caisson", xs + 20, xs + 380, -700, -600, 0, 560, "chassis")
    m.boite("Pied de caisson", xs + 20, xs + 380, 600, 700, 0, 560, "chassis")
    m.tremie("Goulotte de sortie", (xs, xs + 380, -400, 400), 560, (xs + 60, xs + 320, -160, 160), 420, "acier")
    m.boite("Porte de visite", xs + 420, xs + 435, -300, 300, 1100, 1700, "inox")
    m.cyl("Rampe de brumisation", (250, 150, 1750), "x", 22, 1200, "gris")
    m.cyl("Cuve d'eau", (250, -1000, 0), "z", 220, 800, "gris")
    m.conduit("Tuyau d'eau", [(250, -1000, 780), (250, -1000, 1750), (250, -560, 1750)], 20, "gris")
    # doseurs pondéraux, alimentés par aspiration depuis les big bags
    for i, (nom, larg, coul) in enumerate((("gomme guar", 700, "inox"), ("zéolite", 900, "inox"))):
        x = 60 + i * 1080
        m.chassis(x, x + larg, 1000, 1000 + larg, 0, 1650, 70)
        m.tremie(f"Trémie de {nom}", (x, x + larg, 1000, 1000 + larg), 2500, (x + larg / 2 - 130, x + larg / 2 + 130, 1000 + larg / 2 - 130, 1000 + larg / 2 + 130), 1800, coul)
        yc, xc = 1000 + larg / 2, x + larg / 2
        m.boite("Couvercle de trémie", x - 10, x + larg + 10, 990, 1010 + larg, 2500, 2540, "etape")
        m.cyl(f"Récepteur à vide de {nom}", (xc, yc, 2540), "z", 210, 420, "inox")
        m.cyl("Tête filtrante", (xc, yc, 2960), "z", 225, 160, "capot")
        m.ports["guar" if i == 0 else "zeolite"] = (xc, yc, 3120)
        m.boite("Doseur pondéral", xc - 170, xc + 170, yc - 200, yc + 200, 1600, 1800, "etape2")
        m.moteur((xc, yc + 200, 1700), "y", 0.37, "Moteur de doseur")
        if i:
            m.tube(f"Vis de {nom}", (xc, yc - 200, 1690), (xc, 850, 1690), 60, "acier")
            m.tube(f"Vis de {nom}", (xc, 850, 1690), (420, 850, 1690), 60, "acier")
            m.tube(f"Vis de {nom}", (420, 850, 1690), (420, 620, 1690), 60, "acier")
        else:
            m.tube(f"Vis de {nom}", (xc - 100, yc - 200, 1690), (xc - 100, 620, 1690), 50, "acier")
    m.passerelle(60, 2040, 2000, 2700, 1500, "NOE")
    m.echelle(1050, 2760, 0, 2550, vers="y", crinoline=False)
    m.cyl("Piquage d'aspiration", (xs + 200, 0, 2050), "z", 100, 300, "conduit")
    m.boite("Garde de tambour", x0 + 60, xs - 60, -905, -890, 1000, 1900, "poly")
    m.boite("Garde de tambour", x0 + 60, xs - 60, 890, 905, 1000, 1500, "poly")
    for x in (x0 + 60, xs - 120):
        for y in (-890, 850):
            m.boite("Montant de garde", x, x + 60, y, y + 40, 0, 1900 if y < 0 else 1500, "chassis")
    m.aru(3700, -1000)
    m.panneau_ex(380, -630, 1300, c=280)
    m.atex(20, 80, 1900, 1020, 1850, 1810, 2500)
    m.atex(22, 0, 2100, 850, 2100, 1300, 3400)
    m.atex(22, 50, xs + 420, -780, 780, 560, 2150)
    m.ports.update(entree=(300, 0, 2400), sortie=(xs + 190, 0, 420), asp=(xs + 200, 0, 2350))
    return m
