"""3. Mélangeur continu à double arbre, avec dosage d'eau ou de liant. Origine : bord gauche, axe y."""
import math
from common.bilan import moteur
from common.forme import Machine


def construire(cfg, d):
    x, k = d["aux"], math.sqrt(d["ratio_aux"])       # section des auges proportionnelle au débit
    e, kw = x["b"]["eau_ajoutee"], moteur(20 * d["ratio_aux"])
    r0, w = round(350 * k), round(620 * k)
    m = Machine("melangeur", "Mélangeur-doseur", 3, role="Mélange farine, fines recyclées et liant éventuel", masse_kg=round(2600 * d["ratio_aux"], -2), kw=kw + 2.2,
                origine="Chine ou Europe", prix_keur=(35, 90),
                specs={"Débit": f"{x['a']['melange']:.1f} t/h (variante a), {x['b']['melange']:.1f} t/h (b), {x['c']['melange']:.1f} t/h (c)", "Type": "double arbre à pales, continu",
                       "Eau ajoutée": f"aucune en variantes a et c, {e:.1f} t/h en variante b", "Moteur": f"{kw:g} kW, dosage 2,2 kW"})
    m.chassis(150, 3100, -600, 600, 0, 1150, 100, nx=3)
    for y in (-r0 + 80, r0 - 80):
        m.cyl("Auge de mélange", (300, y, 1500), "x", r0, 2650)
    m.boite("Haut d'auge", 300, 2950, -w, w, 1500, 1900)
    m.boite("Couvercle", 280, 2970, -w - 30, w + 30, 1900, 1940, "capot")
    for x in (900, 1900):
        m.boite("Trappe de visite", x, x + 550, -500, -120, 1940, 1970, "inox")
    m.boite("Hublot", 700, 2500, -w - 12, -w - 2, 1600, 1840, "sombre")
    m.boite("Réducteur", 40, 300, -420, 420, 1220, 1780, "sombre")
    r, l = m.taille_moteur(kw)
    m.boite("Console moteur", 60, 700, 560, 1000, 1000, 1080, "chassis")
    m.moteur((80, 780, 1080 + r), "x", kw)
    m.boite("Carter de transmission", 10, 90, 380, 980, 1150, 1650, "capot")
    m.boite("Entrée farine", 420, 860, -220, 220, 1940, 2350, "etape2")
    # cyclone de réception des fines recyclées
    m.cyl("Cyclone des fines", (1500, 200, 2750), "z", 260, 450, "acier")
    m.cyl("Cône de cyclone", (1500, 200, 2200), "z", 90, 550, "acier", r2=260)
    m.cyl("Pied de cyclone", (1500, 200, 1940), "z", 90, 260, "acier")
    # groupe de dosage liquide
    m.boite("Bac de rétention", 1500, 2900, -1500, -800, 0, 220, "chassis")
    m.cyl("Cuve d'eau ou de liant", (2350, -1150, 220), "z", 310, 1050, "gris")
    m.boite("Pompe doseuse", 1600, 1900, -1300, -1000, 220, 560, "inox")
    m.moteur((1750, -1150, 560), "z", 2.2, "Moteur de pompe")
    m.conduit("Tuyau de dosage", [(1900, -900, 420), (1950, -720, 420), (1950, -720, 2060), (1950, 0, 2060)], 25, "gris")
    m.cyl("Rampe de pulvérisation", (1500, 0, 2060), "x", 30, 1100, "gris")
    for x in (1600, 2000, 2400):
        m.cyl("Buse", (x, 0, 1940), "z", 22, 120, "gris")
    m.boite("Goulotte de sortie", 2550, 2900, -200, 200, 800, 1200, "acier")
    m.passerelle(300, 3000, 1150, 1950, 1100, "NE")
    m.escalier(300, 1150, 1950, 1100)
    m.cyl("Piquage d'aspiration", (2700, 300, 1940), "z", 80, 350, "conduit")
    m.armoire(500, -1050, larg=600)
    m.panneau_ex(1000, -w - 35, 1500, c=220)
    m.atex(20, 320, 2930, -560, 560, 1300, 1880)
    m.atex(22, 0, 3200, -900, 1000, 900, 3300)
    m.ports.update(entree=(640, 0, 2350), fines=(1500, 460, 3050), sortie=(2725, 0, 800), asp=(2700, 300, 2290))
    return m
