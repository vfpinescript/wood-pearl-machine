"""6. Refroidisseur à contre-courant avec cyclone. Origine : bord gauche, axe y."""
import math
from common.bilan import moteur, prix
from common.forme import Machine


def construire(cfg, d):
    x, X = d["x"], cfg["capacite"]["auxiliaires_t_h"]
    V = d["refroidisseur_m3"]
    a = 1000                                              # demi-côté de la cuve
    h = max(900, round(V * 1e9 / (4 * a * a) + 250, -1))
    kw = moteur(11 * X / 7)
    m = Machine("refroidisseur", "Refroidisseur à contre-courant", 6, role="Ramène les billes sèches près de la température ambiante", masse_kg=round(2300 + 300 * V, -2), kw=kw + 2.6,
                origine="Europe ou Chine", prix_keur=prix(35, 90, V / 2),
                specs={"Débit": f"{x['sortie_secheur']:.1f} t/h, soit {d['m3_h']:.0f} m³/h", "Volume de la cuve": f"{V:.1f} m³, 10 min de séjour", "Air": f"{d['aspiration']['refroidisseur']} m³/h", "Ventilateur": f"{kw:g} kW",
                       "Température": "de 55 °C à moins de 10 °C au-dessus de l'ambiante"})
    m.chassis(0, 2 * a + 80, -a - 40, a + 40, 0, 1500, 120)
    m.tremie("Trémie de sortie", (60, 2 * a + 20, -a + 20, a - 20), 1500, (a - 200, a + 280, -250, 250), 820)
    with m.mobile("grille", (0, 0, 0), "x", 0, type="vibre", v=.6, amp=25):
        for i in range(12):
            m.boite("Lame de grille d'extraction", 60 + i * (2 * a / 12), 60 + i * (2 * a / 12) + 90, -a + 30, a - 30, 1560, 1620, "acier")
    m.boite("Cadre de grille", 0, 2 * a + 80, -a - 40, -a + 10, 1500, 1690, "sombre")
    m.boite("Cadre de grille", 0, 2 * a + 80, a - 10, a + 40, 1500, 1690, "sombre")
    with m.enveloppe():
        m.boite("Cuve de refroidissement", 40, 2 * a + 40, -a, a, 1690, 1690 + h)
        m.tremie("Capot", (a - 460, a + 540, -450, 450), 1690 + h + 500, (40, 2 * a + 40, -a, a), 1690 + h, "capot")
    m.boite("Lit de billes", 70, 2 * a + 10, -a + 30, a - 30, 1640, 1640 + h * .7, "billes")
    m.effet("couche", p=[100, 0, 1645 + h * .7], p1=[2 * a - 20, 0, 1645 + h * .7], l=2 * a - 120, h=40, v=0.01, m="billes", dense=1)
    zt = 1690 + h + 500
    m.boite("Hublot", 500, 1500, -a - 12, -a, 1690 + h * .15, 1690 + h * .85, "poly")
    m.trappe((1750, -a, 1690 + h * .5), "-y", 340, 420)
    m.vanne_rotative((a - 280, 0, zt + 150), "x", 190, 620, 1.1)
    m.boite("Bride d'entrée", a - 230, a + 310, -230, 230, zt + 340, zt + 440, "etape2")
    m.boite("Boîte d'entrée", a - 200, a + 280, -210, 210, zt + 20, zt + 340, "etape2")
    m.transparent("Boîte d'entrée")
    with m.mobile("repartiteur", (a + 40, 0, zt - 200), "z", 12):
        m.barre("Bras répartiteur", (a - 560, 0, zt - 420), (a + 640, 0, zt - 420), 60, 40, "inox")
    for k in range(5):
        m.boite("Volets d'air", -30, 0, -700, 700, 1080 + k * 75, 1130 + k * 75, "gris")
    m.cyl("Vérin de grille", (a, a + 40, 1590), "y", 50, 300, "sombre")
    for z, g in ((1690 + h * .8, "niveau"), (1690 + h * .4, "niveau"), (1690 + h * .6, "temperature")):
        m.capteur(g, (300 if g == "niveau" else 420, -a, z), "-y")
    m.capteur("temperature", (a + 40, -250, 900), "-y")
    # cyclone et ventilateur côté fond
    yc = a + 800
    m.cyl("Cyclone", (500, yc, 2400), "z", 420, 900, "acier")
    m.cyl("Cône de cyclone", (500, yc, 1200), "z", 120, 1200, "acier", r2=420)
    m.vanne_rotative((350, yc, 1080), "x", 120, 300, 0.37, "Vanne de cyclone")
    m.boite("Bac à fines", 200, 800, yc - 300, yc + 300, 0, 850, "gris")
    m.conduit("Conduit d'air", [(a - 460 + 60, 400, zt - 60), (500, 1100, zt - 60), (500, yc - 350, 3050)], 180)
    for x_ in (60, 880):
        m.boite("Support de cyclone", x_, x_ + 60, yc - 30, yc + 30, 0, 2500, "chassis")
    m.boite("Socle de ventilateur", 1050, 2000, yc - 450, yc + 400, 0, 300, "chassis")
    m.ventilateur((1530, yc, 800), "-x", 460, 280, "etape", pieds=300)
    m.moteur((1530, yc, 800), "x", kw, "Moteur de ventilateur")
    m.conduit("Conduit d'air", [(500, yc, 3300), (500, yc, 3520), (980, yc, 3520), (980, yc, 800), (1250, yc, 800)], 150)
    m.registre((980, yc, 2100), "z", 150)
    m.boite("Couloir vibrant", a - 250, 2 * a + 250, -260, 260, 620, 800, "acier")
    m.moteur((a + 100, 0, 620), "-z", 1.1, "Moteur vibrant")
    m.armoire(1900, -a - 700, larg=500, h=1600)
    for f_, p_ in (("-y", -a), ("y", a)):
        m.panneautage(f_, p_, 40, 2 * a + 40, 1690, 1690 + h, 3, 1, 50, 5, "etape2", 240)
    for f_, p_ in (("-x", 40), ("x", 2 * a + 40)):
        m.panneautage(f_, p_, -a, a, 1690, 1690 + h, 3, 1, 50, 5, "etape2", 240)
    for k in range(4):
        m.hublot_rond((560 + k * 290, -a - 12, 1690 + h * .92), "-y", 55) if h > 1500 else None
    with m.menu():
        for y in (-a - 46, a + 40):
            for x in range(200, 2 * a, 300):
                m.boite("Équerre de cadre", x - 6, x + 6, y - 24 if y < 0 else y, y if y < 0 else y + 24, 1510, 1680, "etape2")
        for z in (2400, 3290):
            m.tour("Virole de cyclone", (500, yc, z), "z", [(0, 419), (0, 446), (14, 446), (14, 419), (0, 419)], "etape2", n=40)
    for k in range(12):
        t = 2 * math.pi * k / 12
        m.vis_hexa((500 + 433 * math.cos(t), yc + 433 * math.sin(t), 2414), "z", 12)
    m.capteur("temperature", (2 * a + 40, 300, 1690 + h * .7), "x")
    m.aru(100, -a - 200)
    m.panneau_ex(230, -a - 5, 1690 + h * .5, c=240)
    m.atex(22, 40, 2 * a + 40, -a, a, 1690, zt)
    m.ports.update(entree=(a + 40, 0, zt + 440), sortie=(2 * a + 180, 0, 620), asp=(1390, yc, 1260))
    return m
