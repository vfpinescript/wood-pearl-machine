"""2. Broyeur EcoPulser Twin (Pallmann / Siempelkamp) : broyage par ondes de choc, sans contact. Cotes de la fiche du fabricant, formes d'après sa photo.

Origine : bord gauche, axe y. Moitié gauche mobile sur rails (elle s'ouvre pour l'entretien), moitié droite fixe avec l'auge à deux vis.
"""
import math
from common.bilan import prix
from common.forme import Machine

XR = 2525                    # milieu des rotors
AXES_Z = (800, 1740)         # axes du rotor bas et du rotor haut


def _tole(m, nom, x0, x1, y, z0, z1, trous, e=12, coul="etape"):
    """Tôle verticale (plan xz) à fenêtres rectangulaires : trous = [(x0, x1, z0, z1)], rangés de gauche à droite."""
    x = x0
    for a, b, c, d in trous:
        m.boite(nom, x, a, y, y + e, z0, z1, coul)
        m.boite(nom, a, b, y, y + e, z0, c, coul)
        m.boite(nom, a, b, y, y + e, d, z1, coul)
        x = b
    m.boite(nom, x, x1, y, y + e, z0, z1, coul)


def _chapelle(m, x, l, z0, z1, larg=60):
    """Arceau peint de la photo : deux montants coudés et une traverse. l : demi-largeur."""
    for s in (-1, 1):
        m.boite("Arceau, montant", x, x + larg, s * l - 45, s * l + 45, z0, z1 - 160, "etape")
        m.barre("Arceau, coude", (x + larg / 2, s * l, z1 - 185), (x + larg / 2, s * (l - 170), z1 - 20), 90, larg, "etape")
        m.boite("Arceau, semelle", x - 50, x + larg + 50, s * l - 75, s * l + 75, z0, z0 + 16, "etape2")
        for dx in (-30, larg + 30):
            for dy in (-50, 50):
                m.vis_hexa((x + dx, s * l + dy, z0 + 16), "z", 14)
    m.boite("Arceau, traverse", x, x + larg, -l + 190, l - 190, z1 - 70, z1, "etape")


def construire(cfg, d):
    q, e = cfg["broyeur"], cfg["essai"]
    kw, nb = q["puissance_kw"], d["nb_broyeurs_installes"]
    L, W, H = q["longueur"], q["largeur"] / 2, q["hauteur"]
    m = Machine("broyeur", "Broyeur EcoPulser Twin", 2, role="Réduit le bois par ondes de choc, entre des couronnes d'ailettes qui tournent en sens contraire, sans couteaux ni marteaux", masse_kg=q["masse_kg"], kw=kw,
                kw_absorbe=e["energie_broyage_kwh_t"] * d["a"]["farine"] / nb, origine="Pallmann / Siempelkamp, Allemagne", prix_keur=prix(200, 450),
                specs={"Modèle": f"{q['modele']}, fiche du fabricant", "Débit de la fiche": f"{q['capacite_t_h']:g} t/h au total sur bois sec, partie fine à séparer par tamisage", "Puissance": f"{kw:g} kW, soit quatre moteurs de {kw / 4:g} kW", "Rotors": f"{q['vitesse_tr_min']} tr/min (de 2 800 à 3 500), deux paires en sens contraire",
                       "Dimensions": f"{L} × {q['largeur']} × {H} mm", "Entrée": "morceaux de 55 mm au plus", "Marche": f"{d['nb_broyeurs']} suffit au débit, {nb - d['nb_broyeurs']} en secours", "Air": f"{q['air_m3_h']} m³/h, hypothèse",
                       "À prouver": f"la finesse de {e['finesse_broyage_um']:g} µm n'est pas garantie par le fabricant ; essai avec la vraie farine", "Prix": "estimation, sans devis"})
    # ---------- skid ----------
    for y in (-560, 440):
        m.boite("Longeron de skid", 60, L - 60, y, y + 120, 40, 180, "gris")
        m.boite("Rail de la moitié mobile", 80, 2300, y + 40, y + 80, 180, 204, "acier")
    for x in (60, 1200, 2300, 3500, L - 220):
        m.boite("Traverse de skid", x, x + 160, -440, 440, 50, 170, "gris")
    for x in (150, 1750, 3400, L - 270):
        for s in (-1, 1):
            m.boite("Patte de skid", x, x + 160, s * 610 - 50, s * 610 + 50, 0, 24, "gris")
            m.boite("Joue de patte", x + 70, x + 90, s * 600 - 40, s * 600 + 40, 24, 150, "gris")
            for dx in (30, 130):
                m.vis_hexa((x + dx, s * 630, 24), "z", 20)
    # ---------- bâtis des deux moitiés ----------
    zp = 1290                                                     # plan des moteurs du haut
    bas = {-1: (170, 2230), 1: (2820, L - 90)}
    for s, (x0, x1) in bas.items():
        fen = [(x0 + 330, x0 + 980, 420, 1130), (x0 + 1120, x1 - 190, 420, 1130)]
        for y in (-600, 588):
            with m.enveloppe():
                _tole(m, "Flanc de bâti", x0, x1, y, 206, zp, fen)
        xb = x0 if s < 0 else x1 - 14
        m.boite("Fond de bâti", xb, xb + 14, -588, 588, 206, zp, "etape")
        m.boite("Plancher de bâti", x0, x1, -588, 588, 206, 226, "etape2")
        m.boite("Table des moteurs", x0 - (40 if s < 0 else 0), x1 + (40 if s > 0 else 0), -625, 625, zp, zp + 24, "etape")
        m.rang_vis((x0 + 60, -606, zp - 40), (x1 - 60, -606, zp - 40), "-y", 340, 12)
        m.rang_vis((x0 + 60, 606, zp - 40), (x1 - 60, 606, zp - 40), "y", 340, 12)
    m.boite("Bec de bâti", 40, 170, -560, 560, 226, 700, "etape2")
    m.boite("Vérin d'ouverture", 500, 1500, -60, 60, 90, 170, "sombre")
    m.cyl("Tige de vérin d'ouverture", (1500, 0, 130), "x", 26, 780, "inox")
    # ---------- carter des rotors ----------
    for k, z in enumerate(AXES_Z):
        with m.enveloppe():
            m.tour("Virole de rotor", (XR - 230, 0, z), "x", [(0, 478), (0, 500), (460, 500), (460, 478), (0, 478)], "etape", n=64)
        for x, sg in ((XR - 250, -1), (XR + 230, 1)):
            with m.enveloppe():
                m.tour("Flasque de rotor", (x, 0, z), "x", [(0, 150), (0, 545), (20, 545), (20, 150), (0, 150)], "etape", n=8)
            for a in range(16):
                t = math.pi * (a + .5) / 8
                m.vis_hexa((x if sg < 0 else x + 20, 488 * math.cos(t), z + 488 * math.sin(t)), "x" if sg > 0 else "-x", 14)
        # couronnes d'ailettes emboîtées : deux portées par le rotor de gauche, deux par celui de droite
        for s, rayons in ((-1, (430, 300)), (1, (365, 235))):
            sens = s * (1 if k else -1)
            with m.mobile(f"rotor_{'h' if k else 'b'}_{'g' if s < 0 else 'd'}", (XR, 0, z), "x", 150 * sens):
                m.cyl("Disque de rotor", (XR + s * 175 - 12, 0, z), "x", 445 if s < 0 else 380, 24, "acier")
                for r in rayons:
                    n = max(14, round(2 * math.pi * r / 92))
                    m.tour("Cercle d'ailettes", (XR - s * 128 - 8, 0, z), "x", [(0, r - 17), (0, r + 17), (16, r + 17), (16, r - 17), (0, r - 17)], "sombre", n=48)
                    for i in range(n):
                        t = 2 * math.pi * i / n
                        c, w = (r * math.cos(t), r * math.sin(t)), (-math.sin(t), math.cos(t))
                        m.prisme("Ailette profilée", [(XR - s * 120, c[0] + a * w[0] + b * math.cos(t), z + c[1] + a * w[1] + b * math.sin(t)) for a, b in ((-27, 0), (-6, 9), (18, 5), (27, 0), (18, -5), (-6, -9))], (s * 283, 0, 0), "inox")
        # arbres, paliers, accouplements sous carter ajouré jaune et moteurs
        for s in (-1, 1):
            a = XR + s * 175
            m.tube("Arbre de rotor", (a, 0, z), (XR + s * 1180, 0, z), 45, "acier")
            x0, x1 = sorted((XR + s * 330, XR + s * 860))
            if s > 0:
                x0 = XR + 470                                     # place de la goulotte d'alimentation
            m.cyl("Boîtier de paliers", (x0, 0, z), "x", 122, x1 - x0, "etape2")
            for x in (x0 + 10, (x0 + x1) / 2, x1 - 40):
                m.tour("Nervure de paliers", (x, 0, z), "x", [(0, 121), (0, 146), (26, 146), (26, 121), (0, 121)], "etape2", n=40)
            m.boite("Berceau de paliers", x0, x1, -150, 150, z - 300 if k == 0 else zp + 24, z - 95, "etape2")
            c0, c1 = sorted((XR + s * 880, XR + s * 1200))
            m.cyl("Carter d'accouplement ajouré", (c0, 0, z), "x", 150, c1 - c0, "secu")
            with m.menu():
                for i in range(9):                                # perforations du carter
                    for j in range(18):
                        t = 2 * math.pi * (j + .5 * (i % 2)) / 18
                        if -.55 < math.sin(t):
                            m.cyl("Perforation de carter", (c0 + 25 + i * (c1 - c0 - 50) / 8, 150 * math.cos(t), z + 150 * math.sin(t)), (0, math.cos(t), math.sin(t)), 9, 1.2, "noir", n=6)
            m.moteur((XR + s * 1210, 0, z), "x" if s > 0 else "-x", kw / 4, "Moteur de rotor")
            r, l = m.taille_moteur(kw / 4)
            p0, p1 = sorted((XR + s * 1260, XR + s * (1210 + l * .75)))
            m.boite("Chaise de moteur", p0, p1, -190, 190, (226 if k == 0 else zp + 24), z - r - 4, "etape2")
        # vérins bleus de serrage et contrefiches de la moitié mobile
        for y in (-1, 1):
            m.barre("Contrefiche de flasque", (XR - 1050, y * 430, z - (260 if k else 300)), (XR - 260, y * 380, z + 210), 40, 60, "etape")
            c = (XR - 255, y * 520, z + (260 if k else -200))
            m.cyl("Vérin de serrage", (c[0] - 260, c[1], c[2]), "x", 38, 200, "capot")
            m.cyl("Tige de serrage", (c[0] - 60, c[1], c[2]), "x", 17, 320, "inox")
            m.boite("Chape de serrage", c[0] - 290, c[0] - 255, c[1] - 45, c[1] + 45, c[2] - 45, c[2] + 45, "etape2")
        m.capteur("temperature", (XR + 700, -122, z), "-y")
    m.capteur("rotation", (XR - 700, -122, AXES_Z[1]), "-y")
    for x in (XR - 250, XR + 230):                                # tôles pleines entre les deux rotors
        with m.enveloppe():
            m.boite("Voile de carter", x, x + 20, -545, 545, AXES_Z[0] + 200, AXES_Z[1] - 200, "etape")
            m.boite("Voile de carter", x, x + 20, -470, 470, 206, AXES_Z[0] - 300, "etape")
    with m.enveloppe():
        for y in (-545, 527):
            m.boite("Joue de carter", XR - 230, XR + 230, y, y + 18, 900, 1640, "etape")
    # sortie commune sous les rotors
    with m.enveloppe():
        m.tremie("Goulotte de sortie", (XR - 230, XR + 230, -430, 430), 420, (XR - 200, XR + 200, -160, 160), 0, "etape2")
    m.effet("chute", p=[XR, 0, 460], p1=[XR, 0, 20], l=300, m="farine", dans=1)
    m.effet("chute", p=[XR, 0, AXES_Z[1] - 150], p1=[XR, 0, AXES_Z[0] + 150], l=420, m="farine", dans=1)
    # ---------- alimentation : auge à deux vis, goulotte vers le centre des rotors ----------
    xa, xf, zb, zh = 2790, 4560, H - 560, H
    for y in (-420, 408):
        with m.enveloppe():
            m.boite("Paroi d'auge", xa, xf, y, y + 12, zb, zh, "etape")
    for x in (xa, 3390, xf - 12):
        m.boite("Voile d'auge", x, x + 12, -408, 408, zb, zh if x != 3390 else zb + 330, "etape")
    m.boite("Fond d'auge", xa + 330, xf, -408, 408, zb, zb + 12, "etape")
    for y in (-432, 400):
        m.boite("Bord d'auge", xa - 20, xf + 20, y, y + 32, zh - 8, zh, "etape")
        m.rang_vis((xa + 40, y + 16, zh), (xf - 40, y + 16, zh), "z", 220, 10)
    for i, y in enumerate((-190, 190)):
        z = zb + 210
        with m.mobile(f"vis_{i}", (xa, y, z), "x", 34 * (1 if i else -1)):
            m.cyl("Âme de vis d'alimentation", (xa + 40, y, z), "x", 95, xf - xa + 60, "gris")
            for j in range(15):
                x = xa + 90 + (j * 82 if j < 5 else 410 + (j - 5) * 128)
                t = j * 1.7
                k_ = 1 / math.sqrt(1 + .10)
                m.cyl("Spire de vis d'alimentation", (min(x, xf - 40), y, z), (k_, .316 * k_ * math.cos(t), .316 * k_ * math.sin(t)), 172, 9, "gris")
        m.boite("Boîte de palier de vis", xa - 90, xa, y - 95, y + 95, z - 95, z + 95, "etape")
        m.reducteur((xf + 210, y, z), "-x", 190, nom="Réducteur de vis")
    m.boite("Plaque des motoréducteurs", xf + 12, xf + 32, -470, 470, zb - 20, zh, "etape")
    for y in (-190, 190):
        m.cyl("Motoréducteur de vis", (xf + 210, y, zb + 210), "x", 88, L - xf - 210 - 20, "blanc")
        m.cyl("Capot de motoréducteur", (L - 20, y, zb + 210), "x", 74, 20, "gris")
    m.boite("Matière dans l'auge", xa + 340, xf - 20, -400, 400, zb + 14, zb + 230, "bois")
    m.boite("Aimant d'auge", 3420, 3560, -400, 400, zh - 190, zh - 60, "sombre")
    m.boite("Manchette souple", xa + 14, xa + 330, -330, 330, zb - 70, zb, "noir")
    with m.enveloppe():
        m.tremie("Goulotte d'alimentation du haut", (xa + 14, xa + 330, -330, 330), zb - 70, (xa - 25, xa + 150, -130, 130), AXES_Z[1] - 120, "etape")
        for s in (-1, 1):                                         # la seconde moitié contourne l'axe haut et alimente le rotor bas
            m.barre("Goulotte d'alimentation du bas", (xa + 95, s * 300, AXES_Z[1] + 330), (xa + 95, s * 300, AXES_Z[0] + 260), 150, 190, "etape")
            m.barre("Goulotte d'alimentation du bas", (xa + 95, s * 300, AXES_Z[0] + 280), (xa + 60, s * 60, AXES_Z[0] - 20), 170, 150, "etape")
    m.effet("couche", p=[xf - 60, 0, zb + 235], p1=[xa + 360, 0, zb + 235], l=700, h=50, v=.15, m="farine", dense=1)
    m.effet("chute", p=[xa + 170, 0, zb + 60], p1=[xa + 60, 0, AXES_Z[1]], l=300, m="farine", dans=1)
    for x in (3560, 4470):
        _chapelle(m, x, 640, 60, zb, 70)
    for x in (260, 2060):                                         # potence de levage au-dessus de la moitié mobile
        _chapelle(m, x, 560, zp + 24, 2360, 60)
    m.boite("Poutre de levage", 230, 2150, -35, 35, 2360, 2440, "etape")
    for x in (900, 1500):
        m.boite("Chariot de palan", x, x + 140, -60, 60, 2300, 2364, "etape2")
    m.cyl("Crochet de palan", (970, 0, 2190), "z", 16, 110, "acier")
    # ---------- pupitre de commande ----------
    m.boite("Pupitre de commande", 4080, 4560, -W + 6, -W + 190, 1500, 1980, "gris")
    m.boite("Écran", 4180, 4400, -W + 2, -W + 6, 1700, 1880, "ecran")
    with m.menu():
        for i in range(5):
            m.cyl("Bouton de commande", (4200 + i * 65, -W, 1600), "-y", 13, 12, ("blanc", "vert", "blanc", "blanc", "arret")[i])
        m.boite("Équerre de pupitre", 4200, 4440, -W + 190, -590, 1560, 1590, "etape2")
        m.boite("Équerre de pupitre", 4200, 4440, -W + 190, -590, 1890, 1920, "etape2")
        for x in (420, 1900, 3000, 4600):                         # charnières et poignées des fenêtres
            m.boite("Poignée de fenêtre", x, x + 100, -616, -600, 700, 722, "noir")
    m.flexible("Câble de pupitre", [(4300, -W + 100, 1500), (4300, -700, 1380), (4200, -560, 1330)], 14)
    for s, x in ((-1, 1000), (1, 3900)):
        m.flexible("Câble de moteur", [(x, 260, zp + 60), (x + s * 120, 420, zp + 40), (x + s * 160, 560, zp + 30), (x + s * 160, 620, 900)], 13)
    m.cyl("Piquage d'aspiration", (XR - 60, 250, AXES_Z[1] + 440), "z", 170, 250, "conduit")
    m.event_sans_flamme(XR - 60, -240, AXES_Z[1] + 440, 130)
    m.trappe((700, -604, 760), "-y", 420, 420)
    m.aru(XR + 100, -W + 135)
    m.panneau_ex(1650, -610, 300, c=220)
    m.atex(20, XR - 230, XR + 230, -470, 470, 330, AXES_Z[1] + 470)
    m.atex(22, 1500, 3700, -W, W, 0, H + 200)
    m.ports.update(entree=(4150, 0, H), sortie=(XR, 0, 0), asp=(XR - 60, 250, AXES_Z[1] + 690))
    return m
