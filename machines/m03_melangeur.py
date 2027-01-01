"""3. Mélangeur-humidificateur continu à double arbre : farine, fines, recyclage, eau et liant. Origine : bord gauche, axe y."""
import math
from common.bilan import moteur, prix
from common.config import LIANTS
from common.forme import Machine


def construire(cfg, d):
    x, e = d["x"], cfg["essai"]
    ratio = x["melange"] / 7.7                                 # la forme de base était dessinée pour 7,7 t/h
    k = math.sqrt(ratio)
    r0, w, kw = round(350 * k), round(620 * k), moteur(20 * ratio)
    m = Machine("melangeur", "Mélangeur-humidificateur", 3, role="Mélange la farine, les fines et les billes recyclées, puis ajoute l'eau et le liant", masse_kg=round(2900 * ratio, -2), kw=kw + 4.4,
                origine="Europe", prix_keur=prix(60, 140, ratio),
                specs={"Débit": f"{x['melange']:.1f} t/h", "Type": "double arbre à pales, continu", "Humidité à la sortie": f"{x['humidite_melange'] * 100:.0f} %",
                       "Solution de liant": f"{x['solution'] * 1000:.0f} L/h, à {x['concentration'] * 100:.0f} % {LIANTS[e['liant']][1]}", "Eau ajoutée ici": f"{x['eau_melangeur'] * 1000:.0f} L/h, liant compris",
                       "Moteur": f"{kw:g} kW", "Régulation": "humidité mesurée en ligne, eau dosée par débitmètre"})
    m.chassis(150, 3100, -w + 20, w - 20, 0, 1500 - r0, 100, nx=4)
    for x_ in (150, 3000):
        for y in (-w + 70, w - 70):
            m.boite("Platine de pied", x_ - 40, x_ + 140, y - 90, y + 90, 0, 14, "chassis")
            m.capteur("pesage", (x_ + 50, y, 1500 - r0 - 130), "-y" if y < 0 else "y")
    with m.enveloppe():
        for y in (-r0 + 80, r0 - 80):
            m.cyl("Auge de mélange", (300, y, 1500), "x", r0, 2650)
        m.boite("Haut d'auge", 300, 2950, -w, w, 1500, 1900)
        m.boite("Couvercle", 280, 2970, -w - 30, w + 30, 1900, 1940, "capot")
    # arbres à pales contrarotatifs
    for s, y in ((1, -r0 + 80), (-1, r0 - 80)):
        with m.mobile("arbre_a" if s > 0 else "arbre_b", (0, y, 1500), (s, 0, 0), 45):
            m.cyl("Arbre de mélange", (120, y, 1500), "x", 62, 2990, "acier")
            for i in range(13):
                a = i * 1.05 * s + (0 if s > 0 else .5)
                xx = 420 + i * 192
                for b in (a, a + math.pi):
                    c, sn = math.cos(b), math.sin(b)
                    m.tube("Bras de pale", (xx, y, 1500), (xx, y + c * r0 * .72, 1500 + sn * r0 * .72), 20, "acier")
                    m.barre("Pale", (xx - 62, y + c * r0 * .84 - sn * 26, 1500 + sn * r0 * .84 + c * 26), (xx + 62, y + c * r0 * .84 + sn * 26, 1500 + sn * r0 * .84 - c * 26), 14, r0 * .26, "inox")
    m.effet("couche", p=[330, 0, 1500 - r0 * .25], p1=[2920, 0, 1500 - r0 * .25], l=2 * w - 160, h=r0 * .7, v=0.03, m="humide", agite=1)
    for y in (-r0 + 80, r0 - 80):
        m.cyl("Palier", (2950, y, 1500), "x", 110, 110, "sombre")
        m.cyl("Palier", (190, y, 1500), "x", 110, 110, "sombre")
    m.boite("Boîte d'engrenages", -60, 190, -w + 60, w - 60, 1500 - r0 * .8, 1500 + r0 * .8, "sombre")
    r, l = m.taille_moteur(kw)
    m.boite("Console moteur", 60, 260 + l, w + 40, w + 120 + 2 * r, 1000, 1060, "chassis")
    m.moteur((120, w + 80 + r, 1060 + r), "x", kw)
    m.boite("Carter de transmission", -20, 100, w - 200, w + 120 + 2 * r, 1120, 1700, "capot")
    for xx in (900, 2050):
        m.trappe((xx, -w * .55, 1940), "z", 460, 380)
    with m.enveloppe():
        m.trappe((1600, -w, 1700), "-y", 1500, 230, "Hublot de contrôle", "poly")
    m.boite("Entrée farine", 420, 860, -220, 220, 1940, 2350, "etape2")
    m.bride((640, 0, 2320), "z", 190, 30)
    m.boite("Entrée du recyclage", 1920, 2280, 60, 460, 1940, 2500, "etape2")
    # cyclone de réception des fines sèches
    m.cyl("Cyclone des fines", (1500, 200, 2750), "z", 260, 450, "acier")
    m.cyl("Cône de cyclone", (1500, 200, 2320), "z", 90, 430, "acier", r2=260)
    m.vanne_rotative((1380, 200, 2130), "x", 110, 240, 0.37, "Vanne de cyclone")
    m.boite("Pied de cyclone", 1410, 1590, 110, 290, 1940, 2030, "acier")
    # rampes d'eau et de liant dans le couvercle
    for y, nom, coul in ((-260, "Rampe d'eau", "eau"), (120, "Rampe de liant", "liant")):
        m.tuyau(nom, [(980, y, 2075), (2850, y, 2075)], 24, coul)
        for i in range(6):
            xx = 1080 + i * 300
            if 1880 < xx < 2320 and y > 0 or 1330 < xx < 1680 and y > 0:
                continue
            m.tube("Piquage de rampe", (xx, y, 2075), (xx, y, 1935), 13, coul)
            m.buse((xx, y, 1890), (0, 0, -1), 50, 380)
    # régulation d'eau, côté allée
    m.boite("Panneau de régulation d'eau", 3080, 3140, -w - 20, -w + 780, 700, 1700, "galva2")
    for i, (z, coul) in enumerate(((1500, "eau"), (1150, "liant"))):
        m.tuyau("Ligne de dosage", [(3190, -w + 20, z), (3190, -w + 740, z)], 24, coul, False)
        m.cyl("Débitmètre", (3190, -w + 180, z), "y", 52, 150, "capot")
        m.cyl("Électrovanne proportionnelle", (3190, -w + 440, z), "y", 44, 110, "sombre")
        m.boite("Actionneur de vanne", 3150, 3230, -w + 460, -w + 540, z + 40, z + 170, "capot")
    m.boite("Goulotte de sortie", 2550, 2900, -200, 200, 800, 1500 - r0 + 40, "acier")
    m.capteur("humidite", (2550, 0, 960), "-x")
    m.capteur("temperature", (2700, -w, 1580), "-y")
    m.capteur("niveau", (1250, w, 1780), "y")
    m.capteur("rotation", (2990, -r0 + 80, 1640), "z")
    m.passerelle(300, 2900, -w - 1000, -w - 160, 1100, "SE")
    m.escalier(300, -w - 1000, -w - 160, 1100)
    m.cyl("Piquage d'aspiration", (2700, 300, 1940), "z", 80, 350, "conduit")
    m.registre((2700, 300, 2140), "z", 80)
    m.armoire(3300, -w - 700, larg=600)
    m.panneau_ex(1000, -w - 35, 1960, c=220)
    # berceaux sous l'auge, brides de couvercle, vis, vérins de trappe et câblage
    m.panneautage("-y", -w, 300, 2950, 1500, 1900, 5, 1, 44, 5, "etape2", 200)
    m.panneautage("y", w, 300, 2950, 1500, 1900, 5, 1, 44, 5, "etape2", 200)
    for y in (-w - 12, w + 12):
        m.rang_vis((320, y, 1940), (2930, y, 1940), "z", 180, 12)
    for xx in (520, 1300, 2080, 2860):
        for y in (-r0 + 80, r0 - 80):
            with m.menu():
                m.tour("Cerce d'auge", (xx - 7, y, 1500), "x", [(0, r0 + 1), (0, r0 + 34), (14, r0 + 34), (14, r0 + 1), (0, r0 + 1)], "etape2", n=48)
    for y in (-r0 + 80, r0 - 80):
        with m.menu():
            m.cyl("Presse-garniture", (2930, y, 1500), "x", 135, 20, "acier")
            m.cyl("Bout d'arbre", (3060, y, 1500), "x", 50, 60, "acier")
            m.cyl("Graisseur", (3010, y, 1610), "z", 7, 26, "cuivre")
        for k in range(6):
            t = math.pi * (k + .5) / 3
            m.vis_hexa((3060, y + 88 * math.cos(t), 1500 + 88 * math.sin(t)), "x", 14)
    for yy in (-w + 110, w - 110):
        m.rang_vis((-60, yy, 1500 - r0 * .6), (-60, yy, 1500 + r0 * .6), "-x", 130, 14)
    with m.menu():
        m.boite("Coffret de raccordement", 3142, 3260, -w + 800, -w + 1060, 900, 1300, "blanc")
    for z in (1500, 1150):
        m.flexible("Câble de débitmètre", [(3190, -w + 255, z + 50), (3230, -w + 420, z + 110), (3230, -w + 700, z - 60), (3200, -w + 860, 1290)], 6)
    m.collerette(420, 860, -220, 220, 1940, 1)
    m.collerette(1920, 2280, 60, 460, 1940, 1)
    m.atex(21, 320, 2930, -w + 40, w - 40, 1300, 1880)
    m.atex(22, 0, 3200, -900, 1000, 900, 3300)
    m.ports.update(entree=(640, 0, 2350), fines=(1500, 460, 3050), recyclage=(2100, 260, 2500), sortie=(2725, 0, 800), asp=(2700, 300, 2290), eau=(3190, -w + 740, 1500), liant=(3190, -w + 740, 1150))
    return m
