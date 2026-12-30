"""18. Équipements du bâtiment dessinés avec le hall : sécurité, atelier, recharge du chariot, sprinklers, chauffage, signalisation. Non chiffrés."""
import math
from common.forme import AXES, Vector

PAROI = {"y": "murav", "-y": "murar", "x": "murg", "-x": "murd"}


def _panneau(m, x, y, z, face, larg=260, haut=260, fond="vert", picto="fuite", calque="corps"):
    """Panneau mural avec pictogramme simplifié."""
    d = AXES[face]
    u = Vector(-d.y, d.x, 0)
    def dalle(nom, a0, a1, b0, b1, e0, e1, c):
        p, q = Vector(x, y, z) + u * a0 + d * e0, Vector(x, y, z) + u * a1 + d * e1
        m.boite(nom, p.x, q.x, p.y, q.y, z + b0, z + b1, c, calque)
    dalle("Panneau de signalisation", -larg / 2, larg / 2, -haut / 2, haut / 2, 0, 6, fond)
    with m.menu():
        k = haut / 260
        if picto == "fuite":                                      # silhouette qui court, porte et flèche
            dalle("Pictogramme", larg * .18, larg * .40, -90 * k, 90 * k, 6, 8, "blanc")
            dalle("Pictogramme", -larg * .08, 0, 40 * k, 68 * k, 6, 8, "blanc")
            for a, b, c, e in ((-.04, 36, -.06, -20), (-.06, -20, .02, -80), (-.06, -20, -.18, -70), (-.04, 26, .10, 6), (-.04, 26, -.16, 2)):
                p, q = Vector(x, y, z) + u * (larg * a) + Vector(0, 0, b * k) + d * 8, Vector(x, y, z) + u * (larg * c) + Vector(0, 0, e * k) + d * 8
                m.tube("Pictogramme", p.toTuple(), q.toTuple(), 9 * k, "blanc", n=6)
        elif picto == "croix":
            dalle("Pictogramme", -larg * .12, larg * .12, -haut * .36, haut * .36, 6, 8, "blanc")
            dalle("Pictogramme", -larg * .36, larg * .36, -haut * .12, haut * .12, 6, 8, "blanc")
        elif picto == "texte":
            for i, l in enumerate((.36, .28, .33)):
                dalle("Texte de panneau", -larg * .38, larg * (l - .02 * i), haut * (.22 - .24 * i) - 8, haut * (.22 - .24 * i) + 8, 6, 8, "noir" if fond in ("blanc", "secu") else "blanc")
        elif picto == "epi":                                      # disque bleu d'obligation : casque, lunettes, protections
            c = Vector(x, y, z) + d * 6
            m.cyl("Pictogramme", c.toTuple(), face, larg * .40, 2, "capot")
            m.cyl("Pictogramme", (c + d * 2).toTuple(), face, larg * .15, 2, "blanc")
            dalle("Pictogramme", -larg * .22, larg * .22, haut * .10, haut * .16, 8, 11, "blanc")


def _borne(m, x, y, h=1000):
    m.cyl("Borne de protection", (x, y, 0), "z", 80, h, "secu")
    with m.menu():
        m.cyl("Coiffe de borne", (x, y, h), "z", 80, 26, "secu", r2=52)
        for z in (350, 650):
            m.cyl("Bande de borne", (x, y, z), "z", 81, 110, "noir")
    m.platine(x, y, 0, 260, 14, 18)


def atelier(m, x0, W):
    """Établi, panneau d'outils, perceuse, rayonnage de pièces et armoire à produits, contre le mur arrière."""
    y1 = W - 60
    b = lambda nom, a0, a1, p0, p1, z0, z1, c: m.boite(nom, x0 + a0, x0 + a1, y1 - p1, y1 - p0, z0, z1, c)
    b("Plateau d'établi", 0, 2200, 0, 750, 840, 890, "bois")
    for a in (40, 1100, 2090):
        for p in (60, 640):
            b("Pied d'établi", a, a + 70, p, p + 70, 0, 840, "etape2")
    b("Caisson à tiroirs", 1200, 1700, 60, 700, 90, 830, "capot")
    b("Tablette d'établi", 110, 1100, 100, 640, 240, 262, "acier")
    b("Panneau d'outils", 0, 2200, 0, 24, 1050, 1950, "perfo")
    with m.menu():
        for k in range(5):
            b("Façade de tiroir", 1212, 1688, 700, 712, 110 + k * 144, 240 + k * 144, "capot")
            b("Poignée de tiroir", 1350, 1550, 712, 730, 200 + k * 144, 214 + k * 144, "acier")
        for k in range(9):                                        # clés accrochées, de la plus grande à la plus petite
            l = 330 - k * 26
            b("Clé mixte", 120 + k * 80, 138 + k * 80, 24, 32, 1850 - l, 1850, "inox")
            m.cyl("Tête de clé", (x0 + 129 + k * 80, y1 - 32, 1850 - l), "y", 22 - k, 8, "inox")
        for k in range(4):
            b("Tournevis, lame", 960 + k * 60, 968 + k * 60, 24, 32, 1560, 1720, "acier")
            m.cyl("Tournevis, manche", (x0 + 964 + k * 60, y1 - 34, 1720), "z", 15, 110, "arret" if k % 2 else "noir")
        for k in range(3):
            b("Bac à bec", 1300 + k * 280, 1560 + k * 280, 24, 230, 1090, 1230, "arret" if k == 1 else "capot")
            b("Marteau, manche", 1360 + k * 120, 1382 + k * 120, 24, 44, 1480, 1800, "bois")
            b("Marteau, tête", 1320 + k * 120, 1422 + k * 120, 20, 50, 1790, 1836, "sombre")
        b("Étau, corps", 260, 420, 640, 860, 890, 1010, "sombre")
        b("Étau, mors", 230, 450, 700, 730, 1010, 1070, "acier")
        b("Étau, mors", 230, 450, 790, 820, 1010, 1070, "acier")
        m.cyl("Étau, vis", (x0 + 340, y1 - 860, 950), "-y", 16, 130, "acier")
        m.tube("Étau, levier", (x0 + 240, y1 - 985, 950), (x0 + 440, y1 - 985, 950), 7, "acier")
        m.boite("Caisse à outils", x0 + 780, x0 + 1220, y1 - 560, y1 - 330, 890, 1080, "arret")
        b("Réglette d'établi", 200, 2000, 60, 130, 2020, 2060, "lampe")
    a = 2500                                                      # perceuse à colonne
    m.boite("Socle de perceuse", x0 + a, x0 + a + 420, y1 - 640, y1 - 60, 0, 90, "sombre")
    m.cyl("Colonne de perceuse", (x0 + a + 210, y1 - 200, 90), "z", 48, 1560, "acier")
    b("Tête de perceuse", a + 70, a + 350, 90, 560, 1380, 1700, "etape2")
    b("Table de perceuse", a + 40, a + 380, 240, 600, 860, 900, "acier")
    with m.menu():
        m.cyl("Mandrin", (x0 + a + 210, y1 - 470, 1290), "z", 28, 90, "acier")
        m.cyl("Foret", (x0 + a + 210, y1 - 470, 1150), "z", 6, 140, "sombre")
        for k in range(3):
            t = 2 * math.pi * k / 3
            m.tube("Cabestan", (x0 + a + 350, y1 - 450, 1500), (x0 + a + 390, y1 - 450 + 150 * math.cos(t), 1500 + 150 * math.sin(t)), 8, "acier")
        b("Capot de courroie", a + 60, a + 360, 80, 600, 1700, 1770, "secu")
    a = 3180                                                      # rayonnage de pièces de rechange
    for q in (a, a + 1160):
        for p in (40, 480):
            b("Montant d'étagère", q, q + 40, p, p + 40, 0, 2000, "capot")
    for k in range(5):
        z = 120 + k * 450
        b("Tablette d'étagère", a, a + 1200, 40, 520, z, z + 24, "galva")
        with m.menu():
            if k in (1, 2):
                for i in range(6):
                    b("Bac à pièces", a + 60 + i * 185, a + 225 + i * 185, 120, 510, z + 24, z + 184, ("capot", "arret", "secu", "vert")[(i + k) % 4])
            elif k == 0:
                m.moteur((x0 + a + 120, y1 - 280, z + 24 + 92), "x", 1.5, "Moteur de rechange")
                b("Caisse de rechange", a + 640, a + 1120, 90, 480, z + 24, z + 320, "bois")
            elif k == 3:
                for i in range(4):
                    m.tour("Roulement de rechange", (x0 + a + 180 + i * 260, y1 - 280, z + 24), "z", [(0, 45), (0, 100), (52, 100), (52, 45), (0, 45)], "inox")
            else:
                b("Rouleau de bande", a + 100, a + 1050, 120, 440, z + 24, z + 70, "bande")
    a = 4500
    b("Armoire à produits inflammables", a, a + 600, 40, 560, 60, 1900, "secu")
    with m.menu():
        b("Joint d'armoire", a + 296, a + 304, 560, 564, 80, 1880, "noir")
        b("Poignée d'armoire", a + 320, a + 345, 560, 590, 900, 1060, "noir")
    _panneau(m, x0 + a + 300, y1 - 566, 1550, "-y", 240, 160, "blanc", "texte")
    m.operateur(x0 + 1500, y1 - 1150, 0, cap=92, bras=1)


def recharge(m, L, y):
    """Poste de recharge du chariot, transpalette et pile de palettes vides, contre le mur droit."""
    m.boite("Chargeur de batterie", L - 420, L - 60, y - 300, y + 300, 900, 1650, "etape")
    m.boite("Console de chargeur", L - 400, L - 60, y - 280, y + 280, 860, 900, "chassis")
    with m.menu():
        m.boite("Écran de chargeur", L - 426, L - 420, y - 160, y + 160, 1330, 1520, "ecran")
        for k in range(7):
            m.boite("Ouïe de chargeur", L - 426, L - 420, y - 220, y + 220, 950 + k * 34, 966 + k * 34, "sombre")
        m.boite("Support de câble", L - 480, L - 420, y + 180, y + 240, 1240, 1300, "secu")
        for x in (L - 340, L - 140):
            m.boite("Pied de chargeur", x, x + 50, y - 25, y + 25, 0, 860, "chassis")
    m.flexible("Câble de charge", [(L - 300, y - 200, 900), (L - 420, y - 260, 560), (L - 560, y - 60, 330), (L - 560, y + 160, 700), (L - 460, y + 210, 1230)], 17)
    with m.sur("murd"):
        _panneau(m, L - 6, y, 2150, "-x", 420, 300, "blanc", "texte")
    for a in (-1250, 1250):
        _borne(m, L - 1500, y + a, 900)
    # transpalette manuel
    x, q = L - 2700, y - 250
    for s in (-1, 1):
        m.boite("Fourche de transpalette", x - 1150, x, q + s * 190 - 75, q + s * 190 + 75, 70, 130, "arret")
    m.boite("Bloc hydraulique", x, x + 260, q - 265, q + 265, 70, 480, "arret")
    with m.menu():
        m.cyl("Pompe de transpalette", (x + 200, q, 200), "z", 55, 380, "sombre")
        for s in (-1, 1):
            m.cyl("Roue de transpalette", (x + 200, q + s * 60 - 25, 90), "y", 88, 50, "noir")
            m.cyl("Galet de transpalette", (x - 1000, q + s * 190 - 40, 41), "y", 40, 80, "noir")
        m.tube("Timon", (x + 210, q, 560), (x + 420, q, 1220), 20, "sombre")
        m.tour("Poignée de timon", (x + 440, q - 12, 1290), "y", [(0, 80), (0, 104), (24, 104), (24, 80), (0, 80)], "noir")


def securite(m, cfg, secours_g, secours_f, q):
    """Sorties, douche et lave-yeux, robinets d'incendie, alarmes, secours, protections de poteaux, passage piéton."""
    h = cfg["hall"]
    L, W, H = h["longueur"], h["largeur"], h["hauteur"]
    g, f = sum(secours_g) / 2, sum(secours_f) / 2
    for x, y, face in ((62, g, "x"), (f, W - 62, "-y")):
        d = AXES[face]
        _panneau(m, x, y, 2480, face, 560, 260)
        with m.menu():
            c = Vector(x, y, 2680) + d * 30
            m.boite("Bloc d'éclairage de secours", c.x - (30 if d.x else 180), c.x + (30 if d.x else 180), c.y - (30 if d.y else 180), c.y + (30 if d.y else 180), 2650, 2740, "lampe")
        for s in (-1, 1):                                         # zone à laisser libre devant la porte
            u = Vector(-d.y, d.x, 0)
            p, r = Vector(x, y, 0) + u * (s * 760 - 40), Vector(x, y, 0) + u * (s * 760 + 40) + d * 1300
            m.boite("Marquage de sortie", p.x, r.x, p.y, r.y, 0, 5, "vert", "sol")
    # porte de secours : vantail, cadre, ferme-porte
    with m.menu():
        for s in (-1, 1):
            m.boite("Cadre de porte de secours", -12, 24, g + s * 670 - 30, g + s * 670 + 30, 0, 2290, "sombre")
            m.boite("Cadre de porte de secours", f + s * 670 - 30, f + s * 670 + 30, W - 24, W + 12, 0, 2290, "sombre")
        m.boite("Ferme-porte", -8, 60, g - 420, g - 120, 2130, 2200, "acier")
        m.boite("Ferme-porte", f - 420, f - 120, W - 60, W + 8, 2130, 2200, "acier")
    # douche de sécurité et lave-yeux
    x, y = 30200, W - 420
    m.tube("Colonne de douche", (x, y, 0), (x, y, 2350), 24, "vert")
    m.tube("Bras de douche", (x, y, 2350), (x, y - 420, 2350), 20, "vert")
    m.cyl("Pomme de douche", (x, y - 420, 2270), "z", 130, 60, "inox", r2=40)
    m.tour("Vasque de lave-yeux", (x, y - 260, 900), "z", [(0, 0), (0, 60), (90, 170), (100, 170), (12, 50), (12, 0)], "inox")
    m.tube("Bras de lave-yeux", (x, y, 940), (x, y - 200, 940), 16, "vert")
    with m.menu():
        m.boite("Palette de lave-yeux", x + 170, x + 270, y - 310, y - 210, 930, 945, "secu")
        m.barre("Tirette de douche", (x + 160, y - 420, 2300), (x + 160, y - 420, 1700), 8, 8, "acier")
        m.platine(x, y, 0, 220, 12, 14)
    m.boite("Bac de douche", x - 500, x + 500, y - 900, y + 80, 0, 24, "caillebotis")
    _panneau(m, x, W - 4, 2700, "-y", 260, 260, "vert", "croix")
    # robinets d'incendie armés, déclencheurs, premiers secours
    for x, y, face in ((33200, W - 2, "-y"), (20400, 2, "y"), (L - 2, 16800, "-x"), (2, 10200, "x")):
        with m.sur(PAROI[face]):
            d = AXES[face]
            P = Vector(x, y, 1350)
            u = Vector(-d.y, d.x, 0)
            a, b = P - u * 360 - Vector(0, 0, 360), P + u * 360 + d * 240 + Vector(0, 0, 360)
            m.boite("Robinet d'incendie armé", a.x, b.x, a.y, b.y, a.z, b.z, "arret")
            with m.menu():
                m.tour("Dévidoir", (P + d * 240).toTuple(), face, [(0, 90), (0, 290), (16, 290), (16, 90), (0, 90)], "blanc")
                m.tour("Tuyau enroulé", (P + d * 256).toTuple(), face, [(0, 110), (0, 268), (30, 268), (30, 110), (0, 110)], "noir")
                m.cyl("Moyeu de dévidoir", (P + d * 240).toTuple(), face, 90, 56, "arret")
            _panneau(m, x, y, 1980, face, 240, 240, "arret", "texte")
            c = P + u * 620 + Vector(0, 0, 60)
            with m.menu():
                a, b = c - u * 55 - Vector(0, 0, 55), c + u * 55 + d * 50 + Vector(0, 0, 55)
                m.boite("Déclencheur manuel", a.x, b.x, a.y, b.y, a.z, b.z, "arret")
                m.cyl("Sirène", (c + Vector(0, 0, 1050)).toTuple(), face, 55, 90, "arret")
    with m.sur("murar"):
        m.boite("Armoire de premiers secours", 27000, 27460, W - 220, W - 4, 1350, 1850, "blanc")
        _panneau(m, 27230, W - 222, 1600, "-y", 240, 240, "vert", "croix")
        m.boite("Défibrillateur", 27620, 27960, W - 200, W - 4, 1400, 1800, "blanc")
        _panneau(m, 27790, W - 202, 1600, "-y", 200, 200, "vert", "croix")
    for x, y, face in ((2, 9100, "x"), (31800, W - 2, "-y"), (L - 2, 10600, "-x")):
        with m.sur(PAROI[face]):
            _panneau(m, x, y, 2100, face, 420, 420, "blanc", "epi")
    # protections de poteaux et bornes des quais
    for y in q:
        for s in (-1, 1):
            _borne(m, L - 480, y + s * 1850)
    # passage piéton en travers de l'allée centrale, et chemin piéton
    yb = h["y_transfert"] - 900
    for i in range(6):
        m.boite("Passage piéton", 24450 + i * 280, 24450 + i * 280 + 150, yb + 40, yb + 1760, 0, 5, "blanc", "sol")
    for x in (2300, 15400, 44500):                                # zones de stockage interdit
        m.boite("Marquage au sol", x, x + 80, yb + 260, yb + 1540, 0, 4, "blanc", "sol") if x > 40000 else None


def plafond(m, cfg):
    """Sprinklers, aérothermes, haut-parleurs, caméras, exutoires de fumée. Calque « haut » ou « toit »."""
    h = cfg["hall"]
    L, W, H = h["longueur"], h["largeur"], h["hauteur"]
    zs = H - 260
    m.tube("Collecteur de sprinklers", (600, W - 900, zs), (L - 600, W - 900, zs), 57, "arret", "haut")
    m.tube("Colonne de sprinklers", (700, W - 240, 0), (700, W - 240, zs), 57, "arret", "haut")
    m.coude("Coude de sprinklers", (700, W - 240, zs - 140), (0, 0, 1), (0, -1, 0), 140, 57, "arret", "haut")
    n = 14
    for i in range(n):
        x = L * (i + .5) / n
        m.tube("Antenne de sprinklers", (x, 700, zs), (x, W - 900, zs), 22, "arret", "haut", n=10)
        for j in range(8):
            y = 1200 + j * 2950
            m.tube("Montée de sprinkler", (x, y, zs), (x, y, zs + 70), 11, "arret", "haut", n=6)
            m.cyl("Tête de sprinkler", (x, y, zs + 70), "z", 9, 34, "cuivre", calque="haut", n=8)
            m.cyl("Déflecteur de sprinkler", (x, y, zs + 104), "z", 21, 3, "cuivre", calque="haut", n=10)
        for y in (3500, 11000, 18500):
            m.tube("Suspente de sprinklers", (x, y, zs + 20), (x, y, H + 60), 6, "acier", "haut", n=6)
    # poste de contrôle au pied de la colonne
    m.cyl("Clapet d'alarme de sprinklers", (700, W - 240, 900), "z", 105, 260, "arret")
    with m.menu():
        m.tour("Volant de vanne d'arrêt", (700, W - 400, 1500), "-y", [(0, 130), (0, 152), (20, 152), (20, 130), (0, 130)], "arret")
        m.cyl("Tige de vanne d'arrêt", (700, W - 240, 1500), "-y", 14, 170, "acier")
        m.cyl("Manomètre", (700, W - 345, 1250), "-y", 48, 22, "blanc")
        m.cyl("Gong hydraulique", (560, W - 240, 2200), "-y", 110, 45, "arret")
    # aérothermes sur les murs longs
    for x, y, s in ((9000, W - 40, -1), (34600, W - 40, -1), (52500, W - 40, -1), (13000, 40, 1), (37000, 40, 1)):
        z = 6700 if s < 0 else 5900
        m.boite("Aérotherme", x - 450, x + 450, min(y, y + s * 560), max(y, y + s * 560), z, z + 860, "blanc", "murar" if s < 0 else "murav")
        for k in range(9):
            m.boite("Lame d'aérotherme", x - 400, x + 400, min(y + s * 560, y + s * 600), max(y + s * 560, y + s * 600), z + 60 + k * 86, z + 74 + k * 86, "etape2", "murar" if s < 0 else "murav")
        for t in (-330, 330):
            m.barre("Console d'aérotherme", (x + t, y, z - 30), (x + t, y + s * 600, z - 30), 50, 50, "chassis", "murar" if s < 0 else "murav")
    # caméras et haut-parleurs
    for x, y, s in ((5400, W - 160, -1), (27400, W - 160, -1), (48200, W - 160, -1), (8200, 160, 1), (36200, 160, 1)):
        with m.sur("murar" if s < 0 else "murav"):
            m.boite("Support de caméra", x - 30, x + 30, min(y, y - s * 160), max(y, y - s * 160), 4560, 4600, "blanc")
            m.cyl("Caméra", (x, y, 4600), "-z", 62, 70, "blanc")
            m.cyl("Dôme de caméra", (x, y, 4530), "-z", 52, 36, "ecran", r2=22)
    # exutoires de fumée et bandes éclairantes en toiture
    for i in range(6):
        x = L * (i + .5) / 6
        for y in (W * .30, W * .70):
            m.boite("Costière de lanterneau", x - 900, x + 900, y - 1250, y + 1250, H + 960, H + 1180, "blanc", "toit")
            m.boite("Lanterneau de désenfumage", x - 860, x + 860, y - 1210, y + 1210, H + 1180, H + 1260, "lampe", "toit")
            m.boite("Jour de lanterneau", x - 840, x + 840, y - 1190, y + 1190, H + 868, H + 879, "lampe", "toit")
