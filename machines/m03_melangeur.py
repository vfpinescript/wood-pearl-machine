"""3. Mélangeur continu à double arbre, avec dosage d'eau ou de liant. Origine : bord gauche, axe y."""
import math
from common.forme import Machine


def construire(cfg, d):
    v = cfg["formation"]["variante"]
    e = d["b"]["eau_ajoutee"]
    m = Machine("melangeur", "Mélangeur-doseur", 3, role="Mélange farine, fines recyclées et liant éventuel", masse_kg=2600, kw=24.2,
                origine="Chine ou Europe", prix_keur=(30, 80),
                specs={"Débit": f"{d['a']['melange']:.1f} t/h (variante a), {d['b']['melange']:.1f} t/h (variante b)", "Type": "double arbre à pales, continu",
                       "Eau ajoutée": f"aucune en variante a, {e:.1f} t/h en variante b", "Moteur": "22 kW, dosage 2,2 kW"})
    m.chassis(150, 3100, -600, 600, 0, 1150, 100, nx=3)
    for y in (-270, 270):
        m.cyl("Auge de mélange", (300, y, 1500), "x", 350, 2650)
    m.boite("Haut d'auge", 300, 2950, -620, 620, 1500, 1900)
    m.boite("Couvercle", 280, 2970, -650, 650, 1900, 1940, "capot")
    for x in (900, 1900):
        m.boite("Trappe de visite", x, x + 550, -500, -120, 1940, 1970, "inox")
    m.boite("Hublot", 700, 2500, -632, -622, 1600, 1840, "sombre")
    m.boite("Réducteur", 40, 300, -420, 420, 1220, 1780, "sombre")
    r, l = m.taille_moteur(22)
    m.boite("Console moteur", 60, 700, 560, 1000, 1000, 1080, "chassis")
    m.moteur((80, 780, 1080 + r), "x", 22)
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
    m.panneau_ex(1000, -655, 1500, c=220)
    m.atex(20, 320, 2930, -560, 560, 1300, 1880)
    m.atex(22, 0, 3200, -900, 1000, 900, 3300)
    m.ports.update(entree=(640, 0, 2350), fines=(1500, 460, 3050), sortie=(2725, 0, 800), asp=(2700, 300, 2290))
    return m
