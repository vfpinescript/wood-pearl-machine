"""3b. Préparation de la solution de liant (amidon ou gomme guar) et arrivée d'eau. Origine : bord gauche, mur arrière à y = 0, machine vers -y."""
import math
from common.bilan import prix
from common.config import LIANTS
from common.forme import Machine


def construire(cfg, d):
    n, e = d["n"], cfg["essai"]
    h_ = 1.0                                                  # une cuvée par heure, deux cuves
    v = n["solution"] * h_ * 1.25
    r = max(450, min(760, round((v * 1e9 / math.pi / 1.7) ** (1 / 3), -1)))
    h = v * 1e9 / (math.pi * r * r)
    m = Machine("station_liant", "Préparation du liant et de l'eau", 3, role="Dissout le liant dans l'eau chaude et alimente le mélangeur et les assiettes", masse_kg=2400, kw=16.5, origine="Europe",
                prix_keur=prix(60, 140, v / 2.2),
                specs={"Liant": f"{LIANTS[e['liant']][0]}, {n['liant'] * 1000:.0f} kg/h", "Solution": f"{n['solution'] * 1000:.0f} L/h à {n['concentration'] * 100:.0f} %", "Cuves": f"2 × {v:.1f} m³, une cuvée par heure",
                       "Eau totale ajoutée": f"{n['eau_ajoutee'] * 1000:.0f} L/h", "Chauffage": "cuisson à 95 °C d'une solution à 15 %, puis dilution et maintien à 60 °C ; eau de la chaudière", "Débits": f"calculés à {cfg['capacite']['nominale_t_h']:g} t/h"})
    L = 2 * (2 * r + 300) + 2100
    m.boite("Bac de rétention", 0, L, -2 * r - 420, -60, 0, 140, "beton")
    y = -r - 230
    z0 = 700
    for i in range(2):
        x = r + 130 + i * (2 * r + 300)
        for a in (.8, 2.35, 3.95, 5.5):
            m.cyl("Pied de cuve", (x + (r - 60) * math.cos(a), y + (r - 60) * math.sin(a), 140), "z", 40, z0 - 140, "inox")
        with m.enveloppe():
            m.cyl("Cuve de préparation" if i == 0 else "Cuve tampon", (x, y, z0), "z", r, h, "inox")
            m.cyl("Fond de cuve", (x, y, z0 - 160), "z", 120, 160, "inox", r2=r)
            m.cyl("Couvercle de cuve", (x, y, z0 + h), "z", r + 20, 40, "inox")
        m.cyl("Solution de liant", (x, y, z0 + 10), "z", r - 12, h * .8, "liant")
        with m.mobile(f"agitateur{i}", (x, y, z0), "z", 60 if i == 0 else 25):
            m.cyl("Arbre d'agitateur", (x, y, z0 + 60), "z", 24, h, "inox")
            for z in (z0 + 120, z0 + h * .5):
                for a in (0, math.pi / 2):
                    m.barre("Pale d'agitateur", (x - r * .6 * math.cos(a), y - r * .6 * math.sin(a), z), (x + r * .6 * math.cos(a), y + r * .6 * math.sin(a), z), 16, 90, "inox")
        m.boite("Support d'agitateur", x - 140, x + 140, y - 140, y + 140, z0 + h + 40, z0 + h + 120, "etape2")
        m.moteur((x, y, z0 + h + 120), "z", 3 if i == 0 else 1.5, "Moteur d'agitateur")
        m.capteur("niveau", (x + r * .5, y - r * .5, z0 + h + 40), "z")
        m.capteur("temperature", (x, y - r, z0 + 300), "-y")
        m.trappe((x - r * .45, y - r * .35, z0 + h + 40), "z", 260, 260)
        for a in (.35, 2.7, 4.7):                                 # piquages, sangles de calorifuge, trop-plein
            m.piquage((x + (r - 4) * math.cos(a), y + (r - 4) * math.sin(a), z0 + h * .82), (math.cos(a), math.sin(a), 0), 28, "Piquage de cuve", 80)
        with m.menu():
            for z in (z0 + 20, z0 + h * .5, z0 + h - 30):
                m.tour("Cerclage de cuve", (x, y, z), "z", [(0, r + 1), (0, r + 7), (26, r + 7), (26, r + 1), (0, r + 1)], "acier", n=56)
            m.cyl("Tube de niveau", (x - r * .7, y - r * .74, z0 + 60), "z", 11, h - 140, "poly")
        for a in range(12):
            t = 2 * math.pi * (a + .5) / 12
            m.vis_hexa((x + (r + 8) * math.cos(t), y + (r + 8) * math.sin(t), z0 + h + 40), "z", 12)
        m.tuyau("Vidange de cuve", [(x, y, z0 - 170), (x, y, 330), (x, -110 if i else y + r * .5, 330)], 30, "inox", False)
    # poudre de liant : trémie et vis doseuse au-dessus de la première cuve
    x = 2 * (2 * r + 300) + 500
    m.chassis(x - 420, x + 420, y - 420, y + 420, 140, 1500, 70)
    m.tremie("Trémie de liant en poudre", (x - 420, x + 420, y - 420, y + 420), 2150, (x - 130, x + 130, y - 130, y + 130), 1500, "inox")
    m.boite("Capot de vide-sac", x - 430, x + 430, y - 430, y + 430, 2150, 2550, "capot")
    m.trappe((x, y - 430, 2350), "-y", 560, 260, "Porte de vide-sac")
    m.capteur("pesage", (x - 380, y - 420, 1440), "-y")
    xt = r + 130 + (2 * r + 300)
    m.tube("Vis doseuse de liant", (x, y, 1420), (xt + r * .3, y + 60, z0 + h + 330), 70, "acier")
    m.moteur((x, y + 60, 1420), "y", 0.75, "Moteur de vis doseuse")
    # groupe de pompes
    x += 760
    for i, (nom, kw) in enumerate((("Pompe d'eau", 4), ("Pompe de liant", 4), ("Pompe de transfert", 2.2))):
        yy = -300 - i * 420
        m.boite("Socle de pompe", x - 240, x + 640, yy - 130, yy + 130, 140, 260, "chassis")
        m.cyl(nom, (x - 160, yy, 390), "x", 120, 170, "capot")
        m.accouplement((x + 10, yy, 390), (x + 150, yy, 390), 45)
        m.moteur((x + 150, yy, 390), "x", kw, "Moteur de pompe")
        m.tuyau("Tuyau de refoulement", [(x - 80, yy, 510), (x - 80, yy, 1500 + i * 160), (x - 80, -110, 1500 + i * 160)], 26, ("eau", "liant", "liant")[i], False)
        m.vanne((x - 80, yy + 90 if i else yy + 100, 1500 + i * 160), "y", 26)
        m.capteur("pression", (x - 54, yy, 900), "x")
    m.boite("Réchauffeur à plaques", x + 150, x + 520, -1650, -1430, 260, 1000, "inox")
    m.boite("Filtre et disconnecteur d'eau", x + 100, x + 560, -180, -80, 1200, 1500, "eau")
    m.armoire(x + 40, -2 * r - 620 if r < 640 else -1950, larg=500, h=1700)
    m.aru(200, -2 * r - 560)
    m.ports.update(eau=(x - 80, -110, 1500), liant=(x - 80, -110, 1660))
    return m
