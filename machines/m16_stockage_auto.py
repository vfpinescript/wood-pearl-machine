"""16. Stockage automatique des palettes et chargement des camions, sans chariot : rayonnage, transstockeur, convoyeurs, navette, plateau de chargement et clôture. Coordonnées du hall."""
import math
import numpy as np
from common.bilan import palettes_par_camion, prix
from common.colisage import dessin_palette
from common.forme import Machine
from machines.m11_palettiseur import ZP

PROF = 1200          # profondeur d'un rang : la palette est rangée par son petit côté
JEU = 100            # entre le rang et la palette
Z_PLATEAU = 150      # plateau de chargement, presque au niveau du plancher de remorque


class Geo:
    """Cotes partagées par les machines, les trajets et l'animation du visualiseur."""

    def __init__(self, cfg, d, quai):
        s, h, p, I = cfg["stockage_auto"], cfg["hall"], cfg["emballage"]["palette"], cfg["implantation"]
        self.x0, self.trav, self.niv = I["rayonnage"], h["travees_rayonnage"], h["niveaux_rayonnage"]
        self.pas, self.lt = p["largeur"] + 100, 3 * (p["largeur"] + 100) + 100
        self.x1 = self.x0 + self.trav * self.lt + 100
        self.pz = d["stockage"]["pas"]
        self.zm = ZP + (self.niv - 1) * self.pz + p["hauteur_chargee"] + 330       # haut du rayonnage : le rail haut passe au-dessus d'une palette levée
        self.axe = s["y_axe"]
        self.rangs = {"s": self.axe - s["allee"] / 2 - PROF / 2, "n": self.axe + s["allee"] / 2 + PROF / 2}       # axe des palettes de chaque rang
        self.quai = quai
        self.xt = 34950                                    # convoyeur transversal, au bout des deux lignes
        self.xr = self.xt + 1400                           # table tournante d'entrée
        self.entree = (self.x0 - 560, self.rangs["n"], ZP)      # poste de prise, devant le rang
        self.depose = (self.x(1), self.rangs["s"], ZP)
        self.places = [(self.x(6), self.rangs["n"], self.z(2)), (self.x(8), self.rangs["s"], self.z(1))]           # deux places laissées à l'animation
        self.xp = I["chargeur"]                            # début du plateau
        self.xn = self.xp - 1050                           # navette
        self.voies = [quai + k * 820 for k in (-1, 0, 1)]
        self.fin = self.xp + 11 * 1210 + 90

    def x(self, i):
        return self.x0 + 100 + (i // 3) * self.lt + (i % 3 + .5) * self.pas

    def z(self, k):
        return ZP + k * self.pz

    def x_plateau(self, rang):
        """Axe de la palette du rang donné (0 = premier rang chargé, au fond du camion)."""
        return self.fin - 45 - 605 - 1210 * rang


class _Tourne:
    """Dessine dans une machine en tournant tout d'un quart de tour autour de (x, y, z)."""

    def __init__(self, m, x, y, z):
        self.m, self.x, self.y, self.z = m, x, y, z

    def boite(self, nom, x0, x1, y0, y1, z0, z1, coul):
        self.m.boite(nom, self.x - y1, self.x - y0, self.y + x0, self.y + x1, self.z + z0, self.z + z1, coul)


def rayonnage(cfg, d, g):
    """Deux rangs de part et d'autre de l'allée, et le transstockeur."""
    s, h, p, st = cfg["stockage_auto"], cfg["hall"], cfg["emballage"]["palette"], d["stockage"]
    haut = g.z(g.niv - 1) + p["hauteur_chargee"]
    if haut > h["hauteur"] - 900:
        raise ValueError("Le stockage automatique dépasse la hauteur du hall : réduire hall.niveaux_rayonnage")
    m = Machine("stockage_palettes", "Stockage automatique des palettes", 14, role="Range les palettes filmées et les sort pour le camion, sans chariot ni opérateur", origine="Europe", masse_kg=26000, kw=24.0, kw_absorbe=11.0, prix_keur=(380, 750),
                specs={"Places": f"{st['places']} palettes, 2 rangs de {g.trav * 3} sur {g.niv} niveaux", "Autonomie": f"{st['autonomie_h']:.0f} h de production", "Cadence": f"environ {st['cycles_h']:.0f} palettes/h rangées et autant sorties", "Besoin": f"{d['n']['palettes_h']:.1f} palettes/h à {cfg['capacite']['nominale_t_h']:g} t/h",
                       "Transstockeur": f"un mât, fourches télescopiques, {s['vitesse_m_s']:g} m/s en marche et {s['levage_m_s']:g} m/s en levage", "Allée": f"{s['allee'] / 1000:.2f} m, interdite aux personnes".replace(".", ","), "Prix": "estimation sans devis, rayonnage et logiciel compris"})
    zm = g.zm                                              # haut des échelles
    rng = np.random.default_rng(11)
    prises = {("s", 0, 0), ("s", 1, 0), ("n", 6, 2), ("s", 8, 1)}
    for r, yc in g.rangs.items():
        ya, yb = yc - PROF / 2, yc + PROF / 2
        dos = yb if r == "n" else ya                       # côté opposé à l'allée
        for t in range(g.trav + 1):
            x = g.x0 + t * g.lt
            for y in (ya + 80, yb - 180):
                m.boite("Échelle de rayonnage", x, x + 100, y, y + 100, 0, zm, "galva2")
                m.platine(x + 50, y + 50, 0, 180, 10, 16, 2)
                with m.menu():
                    for z in np.arange(150, zm - 100, 150):
                        m.boite("Perforation de montant", x + 30, x + 70, y - 1.5, y + 101.5, float(z), float(z) + 26, "sombre")
            for i, z in enumerate(range(260, int(zm - 200), 900)):
                m.boite("Entretoise", x + 30, x + 70, ya + 180, yb - 180, z, z + 50, "galva2")
                m.barre("Diagonale d'échelle", (x + 50, ya + 180, z + 40 + (820 if i % 2 else 0)), (x + 50, yb - 180, z + 40 + (0 if i % 2 else 820)), 30, 30, "galva2") if z + 900 < zm - 100 else None
        for k in range(g.niv):
            z = g.z(k)
            for y in (ya + 90, yb - 170):
                for t in range(g.trav):
                    a = g.x0 + t * g.lt + 100
                    if k == 0 and (r, t) == ("s", 0):
                        b0, b1 = a + 2 * g.pas, a + 3 * g.pas              # place du convoyeur de sortie
                        m.boite("Lisse de rayonnage", b0, b1, y, y + 80, z - 130, z, "acier")
                        m.boite("Pied de lisse", b0, b0 + 80, y, y + 80, 0, z - 130, "galva2")
                        continue
                    m.boite("Lisse de rayonnage", a, a + 3 * g.pas, y, y + 80, z - 130, z, "acier")
                    with m.menu():
                        for q in (a + 4, a + 3 * g.pas - 18):
                            m.boite("Sabot de lisse", q, q + 14, y - 6, y + 86, z - 190, z + 20, "acier")
            for i in range(g.trav * 3):
                with m.menu():
                    m.boite("Butée de palette", g.x(i) - 60, g.x(i) + 60, dos - (30 if r == "n" else 0), dos + (0 if r == "n" else 30), z + 60, z + 110, "secu")
                    m.boite("Code de place", g.x(i) - 50, g.x(i) + 50, (ya + 86 if r == "n" else yb - 90), (ya + 90 if r == "n" else yb - 86), z - 100, z - 40, "blanc")
                if (r, i, k) in prises or rng.random() < .20:
                    continue
                dessin_palette(_Tourne(m, g.x(i), yc, z), cfg, 0, 0, 0, detail=False)
        for t in range(g.trav):                            # croix de contreventement au dos
            if t % 2 == 0:
                a, b = g.x0 + t * g.lt + 100, g.x0 + (t + 1) * g.lt
                for z0 in (300, zm / 2):
                    m.barre("Contreventement de rayonnage", (a, dos + (10 if r == "n" else -10), z0), (b, dos + (10 if r == "n" else -10), z0 + zm / 2 - 400), 8, 40, "galva2")
                    m.barre("Contreventement de rayonnage", (b, dos + (18 if r == "n" else -18), z0), (a, dos + (18 if r == "n" else -18), z0 + zm / 2 - 400), 8, 40, "galva2")
    for t in range(g.trav + 1):                            # entretoises de tête entre les deux rangs, elles portent le rail haut
        x = g.x0 + t * g.lt + 50
        m.boite("Portique de tête", x - 40, x + 40, g.rangs["s"] - PROF / 2, g.rangs["n"] + PROF / 2, zm, zm + 80, "galva2")
        m.boite("Support de rail haut", x - 30, x + 30, g.axe - 60, g.axe + 60, zm - 30, zm, "sombre")
    # ---------- transstockeur : dessiné devant le poste d'entrée ----------
    Y, X = g.axe, g.entree[0]
    ra, rb = X - 1700, g.x(g.trav * 3 - 1) + 1000
    m.boite("Rail au sol", ra, rb, Y - 45, Y + 45, 20, 130, "acier")
    x = ra + 100
    while x < rb:
        m.boite("Selle de rail", x - 110, x + 110, Y - 130, Y + 130, 0, 20, "sombre")
        for dy in (-90, 90):
            m.vis_hexa((x, Y + dy, 20), "z", 16)
        x += 700
    m.boite("Rail haut", ra, rb, Y - 30, Y + 30, zm - 130, zm - 30, "acier")
    for x, sg in ((ra, 1), (rb, -1)):
        m.boite("Butoir hydraulique", x - 60, x + 60, Y - 170, Y + 170, 0, 420, "secu")
        m.cyl("Tige de butoir", (x + sg * 60, Y, 300), "x" if sg > 0 else "-x", 45, 80, "inox")
    m.boite("Rail d'alimentation électrique", ra, rb, Y + 480, Y + 510, 160, 240, "secu")
    zt = zm - 160                                          # haut du mât
    with m.mobile("chassis", (0, 0, 0), "x", 0, type="robot", part="x"):
        m.boite("Embase de transstockeur", X - 1550, X + 900, Y - 130, Y + 130, 170, 420, "capot")
        for a in (X - 1330, X + 680):
            m.cyl("Galet de roulement", (a, Y - 40, 300), "y", 172, 80, "acier")
            m.boite("Carter de galet", a - 200, a + 200, Y - 170, Y + 170, 260, 480, "capot")
            for s_ in (-1, 1):
                m.cyl("Galet de guidage", (a, Y + s_ * 95, 60), "z", 45, 60, "noir")
        m.moteur((X - 1330, Y + 170, 330), "y", 7.5, "Moteur de translation")
        m.boite("Mât de transstockeur", X - 1060, X - 700, Y - 190, Y + 190, 420, zt, "capot")
        for z in range(1200, int(zt - 300), 1100):
            for s_ in (-1, 1):
                m.boite("Raidisseur de mât", X - 1070, X - 690, Y + s_ * 190 - 6, Y + s_ * 190 + 6, z, z + 90, "sombre")
        for s_ in (-1, 1):
            m.boite("Glissière de mât", X - 700, X - 660, Y + s_ * 120 - 25, Y + s_ * 120 + 25, 460, zt - 60, "acier")
            m.cyl("Galet de tête", (X - 880, Y + s_ * 62, zt + 60), "z", 30, 60, "noir")
            m.cyl("Câble de levage", (X - 620, Y + s_ * 60, 900), "z", 9, zt - 900, "acier")
        m.boite("Tête de mât", X - 1100, X - 560, Y - 200, Y + 200, zt - 60, zt + 40, "sombre")
        m.cyl("Poulie de levage", (X - 620, Y - 90, zt - 150), "y", 130, 180, "sombre")
        m.boite("Treuil de levage", X - 1500, X - 1070, Y - 260, Y + 200, 900, 1420, "etape2")
        m.moteur((X - 1290, Y + 200, 1160), "y", 11, "Moteur de levage")
        m.boite("Armoire embarquée", X - 1540, X - 1080, Y - 300, Y + 300, 1600, 3000, "etape")
        m.boite("Porte d'armoire", X - 1548, X - 1540, Y - 280, Y + 280, 1630, 2970, "etape2")
        m.echelle(X - 1072, Y, 3050, zt - 200, vers="-x", crinoline=False)
        m.boite("Patin d'alimentation", X - 700, X - 500, Y + 300, Y + 480, 170, 260, "noir")
        with m.menu():
            for k, c_ in enumerate(("vert", "secu", "arret")):
                m.cyl("Feu de transstockeur", (X - 1310, Y - 200, 3000 + k * 62), "z", 34, 58, c_)
    with m.mobile("nacelle", (0, 0, 0), "x", 0, type="robot", part="z"):
        z = ZP
        for s_ in (-1, 1):
            m.boite("Bras de nacelle", X - 640, X + 470, Y + s_ * 520 - 40, Y + s_ * 520 + 40, z - 240, z - 110, "etape2")
        m.boite("Cadre de nacelle", X - 660, X - 520, Y - 560, Y + 560, z - 240, z + 1150, "etape2")
        m.boite("Traverse de nacelle", X + 390, X + 470, Y - 480, Y + 480, z - 240, z - 110, "etape2")
        for zz in (z - 120, z + 950):
            for s_ in (-1, 1):
                m.cyl("Galet de nacelle", (X - 660, Y + s_ * 120, zz), "x", 48, 60, "noir")
        for x in (X - 235, X + 235):
            m.boite("Glissière fixe de fourche", x - 85, x + 85, Y - 600, Y + 600, z - 105, z - 62, "sombre")
        m.moteur((X, Y - 420, z - 240), "-z", 1.5, "Moteur de fourches")
    with m.mobile("fourche_1", (0, 0, 0), "x", 0, type="robot", part="y1"):
        for x in (X - 235, X + 235):
            m.boite("Fourche télescopique, étage moyen", x - 70, x + 70, Y - 590, Y + 590, z - 62, z - 34, "acier")
    with m.mobile("fourche_2", (0, 0, 0), "x", 0, type="robot", part="y2"):
        for x in (X - 235, X + 235):
            m.boite("Fourche télescopique, étage haut", x - 60, x + 60, Y - 580, Y + 580, z - 34, z - 4, "inox")
    m.armoire(g.xt + 780, g.rangs["n"] + 1250, larg=700)
    m.aru(g.x1 + 250, g.rangs["n"])
    m.capteur("presence", (g.x0, g.rangs["n"] - PROF / 2 + 130, ZP + 90), "-x")
    m.emplacements = st["places"]
    return m


def _chaines(m, x0, x1, y0, y1, z, axe, n=3):
    """Convoyeur à chaînes : la palette y avance par son grand côté. axe : sens de marche."""
    a0, a1, e0, e1 = (x0, x1, y0, y1) if axe == "x" else (y0, y1, x0, x1)
    b = lambda nom, a, a_, e, e_, z0, z1, c: m.boite(nom, *((a, a_, e, e_) if axe == "x" else (e, e_, a, a_)), z0, z1, c)
    for i in range(n):
        e = e0 + 90 + (e1 - e0 - 180) * i / (n - 1)
        b("Poutre à chaîne", a0, a1, e - 45, e + 45, z - 170, z - 30, "etape2")
        with m.defile(f"chaine{len(m.mobiles)}", (1, 0, 0) if axe == "x" else (0, 1, 0), .2):
            b("Chaîne porteuse", a0 + 20, a1 - 20, e - 16, e + 16, z - 30, z, "sombre")
        for a in (a0 + 60, a1 - 120):
            b("Pied de convoyeur", a, a + 60, e - 30, e + 30, 0, z - 170, "chassis")
            c = (a + 30, e) if axe == "x" else (e, a + 30)
            m.platine(*c, 0, 140, 10, 12, 2)
    for a in (a0 + 160, a1 - 220):
        b("Traverse de convoyeur", a, a + 60, e0 + 60, e1 - 60, z - 250, z - 180, "chassis")
    k = max(2, int((a1 - a0) / 1300))
    for i in range(k):
        a = a0 + 100 + (a1 - a0 - 200) * i / (k - 1)
        q = (a, e0 - 6, z - 110) if axe == "x" else (e0 - 6, a, z - 110)
        m.capteur("presence", q, "-y" if axe == "x" else "-x")


def _table_tournante(m, x, y, z, larg=900):
    """Table tournante à rouleaux : elle oriente la palette par son petit côté."""
    m.cyl("Socle de table tournante", (x, y, 0), "z", 480, 90, "chassis")
    m.tour("Couronne d'orientation", (x, y, 90), "z", [(0, 330), (0, 430), (60, 430), (60, 330), (0, 330)], "acier", n=48)
    m.boite("Plateau de table tournante", x - 600, x + 600, y - larg / 2, y + larg / 2, 150, z - 120, "etape2")
    for s in (-1, 1):
        m.boite("Rive de table tournante", x - 600, x + 600, y + s * larg / 2 - 25, y + s * larg / 2 + 25, z - 120, z - 5, "etape")
    for i in range(7):
        m.cyl("Rouleau à palettes", (x - 520 + i * 173, y - larg / 2 + 30, z - 44), "y", 42, larg - 60, "acier")
    m.moteur((x + 430, y - 250, 40), "x", 0.55, "Moteur d'orientation")


def convoyage(cfg, d, g, lignes):
    """Des banderoleuses au rayonnage, puis du rayonnage à la navette du quai."""
    m = Machine("convoyage_palettes", "Convoyeurs de palettes", 12, role="Réunit les deux lignes, oriente les palettes, les donne au transstockeur et les reprend pour le camion")
    y0, y1 = min(lignes) - 620, max(lignes) + 620
    ye = g.rangs["n"]
    _chaines(m, g.xt - 600, g.xt + 600, y0, y1, ZP, "y")
    for k, y in enumerate(lignes):                         # rouleaux escamotables : passent la palette des rouleaux aux chaînes
        for i in range(6):
            m.cyl("Rouleau de transfert", (g.xt - 480 + i * 192, y - 330, ZP - 46), "y", 34, 660, "acier")
        m.boite("Table élévatrice de transfert", g.xt - 520, g.xt + 520, y - 300, y + 300, ZP - 330, ZP - 262, "sombre")
    for i in range(6):
        m.cyl("Rouleau de transfert", (g.xt - 480 + i * 192, ye - 330, ZP - 46), "y", 34, 660, "acier")
    m.moteur((g.xt + 330, y0, ZP - 110), "-y", 2.2)
    _table_tournante(m, g.xr, ye, ZP)
    _chaines(m, g.xr + 640, g.entree[0] + 440, ye - 610, ye + 610, ZP, "x")
    m.moteur((g.xr + 1000, ye + 610, ZP - 110), "y", 1.5)
    # sortie : rouleaux vers l'avant, table tournante, rouleaux vers la navette
    xs, ys = g.depose[0], g.rangs["s"]
    yb = g.quai + 780
    for s in (-1, 1):
        m.boite("Rive de convoyeur à palettes", xs + s * 430 - 25, xs + s * 430 + 25, yb, ys + 600, ZP - 130, ZP - 5, "etape")
        for y in (yb + 80, (yb + ys) / 2 + 300, ys + 480):
            m.boite("Pied de convoyeur", xs + s * 430 - 30, xs + s * 430 + 30, y - 30, y + 30, 0, ZP - 130, "chassis")
            m.platine(xs + s * 430, y, 0, 140, 10, 12, 2)
    n = int((ys + 600 - yb) / 180)
    for i in range(n):
        y = yb + 60 + i * (ys + 480 - yb) / (n - 1)
        with m.mobile(f"rs{i}", (xs, y, ZP - 44), "x", 50):
            m.cyl("Rouleau à palettes", (xs - 400, y, ZP - 44), "x", 42, 800, "acier")
    m.moteur((xs + 455, yb + 500, ZP - 80), "x", 1.1)
    _table_tournante(m, xs, g.quai, ZP)
    xa, xb = xs + 740, g.xn - 720
    for s in (-1, 1) if xb - xa > 200 else ():
        m.boite("Rive de convoyeur à palettes", xa, xb, g.quai + s * 455 - 25, g.quai + s * 455 + 25, ZP - 130, ZP - 5, "etape")
        m.boite("Pied de convoyeur", (xa + xb) / 2 - 30, (xa + xb) / 2 + 30, g.quai + s * 455 - 30, g.quai + s * 455 + 30, 0, ZP - 130, "chassis")
    for i in range(max(0, int((xb - xa) / 180))):
        m.cyl("Rouleau à palettes", (xa + 80 + i * 180, g.quai - 430, ZP - 44), "y", 42, 860, "acier")
    # barrières immatérielles aux entrées et armoire
    for y in lignes:
        for s in (-1, 1):
            m.boite("Barrière immatérielle", g.xt - 760, g.xt - 700, y + s * 640 - 40, y + s * 640 + 40, 0, 1900, "gris")
            with m.menu():
                m.boite("Fenêtre de barrière", g.xt - 764, g.xt - 760, y + s * 640 - 16, y + s * 640 + 16, 250, 1800, "noir")
    m.fiche.update(kw=9.0, origine="Europe", prix_keur=(90, 180), masse_kg=5200, specs={"Entrée": "deux lignes, transfert rouleaux et chaînes, table tournante", "Sortie": "rouleaux, table tournante, navette", "Hauteur": f"{ZP} mm"})
    return m


def chargeur(cfg, d, g):
    """Navette à trois voies et plateau de chargement à patins : 33 palettes poussées d'un coup dans une remorque standard."""
    s, n = cfg["stockage_auto"], palettes_par_camion(cfg)
    m = Machine("chargeur", "Chargement automatique du camion", 14, role="Prépare le chargement sur trois files, puis le dépose d'un coup dans la remorque", origine="Europe", masse_kg=9500, kw=22.0, kw_absorbe=5.0, prix_keur=(250, 480),
                specs={"Charge": f"{n} palettes Europe, petit côté en avant, trois de front", "Durée": f"environ {s['chargement_min']} min par camion, d'après des fabricants", "Préparation": f"{d['stockage']['preparation_min']:.0f} min par le transstockeur, pendant la production", "Remorque": "standard, sans équipement",
                       "Principe": "longs patins glissés sous les palettes", "Prix": "estimation, sans devis"})
    x0, x1, yq = g.xp, g.fin, g.quai
    # plateau : six poutres fixes, patins mobiles entre elles
    for v in g.voies:
        for dy in (-365, 0, 365):                          # sous les semelles des palettes
            m.boite("Poutre de plateau", x0, x1, v + dy - 38, v + dy + 38, 40, Z_PLATEAU - 2, "etape2")
        with m.mobile("patins", (0, 0, 0), "x", 0, type="robot", part="patins"):
            for dy in (-182, 182):
                m.boite("Patin de chargement", x0 + 60, x1 - 60, v + dy - 75, v + dy + 75, 70, 118, "acier")
                m.boite("Nez de patin", x1 - 60, x1 - 10, v + dy - 60, v + dy + 60, 74, 104, "secu")
                for i in range(12):
                    m.cyl("Galet de patin", (x0 + 400 + i * 1120, v + dy - 60, 74), "y", 26, 120, "noir")
    with m.mobile("patins", (0, 0, 0), "x", 0, type="robot", part="patins"):
        m.boite("Traverse des patins", x0 - 10, x0 + 60, yq - 1240, yq + 1240, 60, 150, "capot")
    for i in range(8):
        x = x0 + 150 + i * (x1 - x0 - 300) / 7
        m.boite("Traverse de plateau", x - 40, x + 40, yq - 1290, yq + 1290, 0, 40, "chassis")
    for s_ in (-1, 1):
        m.boite("Guide latéral", x0, x1 - 200, yq + s_ * 1300 - 20, yq + s_ * 1300 + 20, 40, 330, "secu")
        m.rang_vis((x0 + 200, yq + s_ * 1322, 200), (x1 - 400, yq + s_ * 1322, 200), "y" if s_ > 0 else "-y", 900, 14)
    m.boite("Chaîne d'entraînement", x0, x1, yq - 1275, yq - 1245, 60, 100, "sombre")
    m.moteur((x0 + 500, yq - 1470, 180), "-x", 15, "Moteur des patins")
    m.boite("Tôle de liaison au quai", x1, x1 + 260, yq - 1200, yq + 1200, 30, 50, "chassis")
    for s_ in (-1, 1):                                     # portique de mesure : position de la remorque
        m.boite("Montant de mesure", x1 - 160, x1 - 60, yq + s_ * 1275 - 45, yq + s_ * 1275 + 45, 0, 2900, "etape2")
        m.boite("Capteur de position de remorque", x1 - 60, x1 - 20, yq + s_ * 1275 - 40, yq + s_ * 1275 + 40, 1200, 1340, "capot")
    m.boite("Traverse de mesure", x1 - 160, x1 - 60, yq - 1230, yq + 1230, 2800, 2900, "etape2")
    # navette transversale : table élévatrice à rouleaux, elle descend du convoyeur au plateau
    xn = g.xn
    for s_ in (-1, 1):
        m.boite("Rail de navette", xn + s_ * 420 - 30, xn + s_ * 420 + 30, yq - 1320, yq + 1320, 0, 40, "acier")
    with m.mobile("navette", (0, 0, 0), "x", 0, type="robot", part="navette"):
        m.boite("Châssis de navette", xn - 600, xn + 600, yq - 400, yq + 400, 50, 110, "capot")
        for a in (-420, 420):
            for b in (-300, 300):
                m.cyl("Galet de navette", (xn + a - 25, yq + b, 80), "x", 40, 50, "noir")
    with m.mobile("navette_z", (0, 0, 0), "x", 0, type="robot", part="navette_z"):
        m.boite("Table de navette", xn - 610, xn + 610, yq - 410, yq + 410, ZP - 130, ZP - 100, "etape2")
        for s_ in (-1, 1):
            m.boite("Rive de navette", xn - 610, xn + 610, yq + s_ * 415 - 20, yq + s_ * 415 + 20, ZP - 130, ZP - 5, "etape")
            m.barre("Ciseau de navette", (xn - 480, yq + s_ * 330, 250), (xn + 480, yq + s_ * 330, 120), 20, 45, "sombre")
        for i in range(7):
            m.cyl("Rouleau à palettes", (xn - 520 + i * 173, yq - 380, ZP - 44), "y", 42, 760, "acier")
    m.armoire(g.xt + 2050, yq - 900, larg=700)
    m.aru(x0 + 1500, yq - 1560)
    m.capteur("presence", (x0 + 60, yq + 1200, 200), "-x")
    return m


def cloture(cfg, d, g, lignes, L):
    """Clôture de toute la zone automatique, avec portes verrouillées."""
    m = Machine("cloture_palettes", "Clôture de la zone automatique", 14, role="Interdit l'accès au transstockeur, aux convoyeurs et au plateau de chargement", origine="Europe", masse_kg=1500, prix_keur=(15, 35),
                specs={"Hauteur": "2,1 m", "Portes": "3, verrouillées : ouvrir une porte arrête la zone", "Passage des palettes": "barrières immatérielles"})
    yn, ys, yb = g.rangs["n"] + PROF / 2 + 320, g.quai - 1850, g.quai + 1760
    xo, xe, xc = g.xt - 730, g.x1 + 750, g.xt + 1650
    y0, y1 = min(lignes) - 760, max(lignes) + 760
    fin = L - 300
    trace = [((xo, y0), (xc, y0)), ((xc, y0), (xc, ys)), ((xc, ys), (fin, ys)), ((xo, y1), (xc, y1)), ((xc, y1), (xc, yn)), ((xc, yn), (xe, yn)), ((xe, yn), (xe, yb)), ((xe, yb), (fin, yb)), ((xo, min(lignes) + 760), (xo, max(lignes) - 760))]
    m.portes = []
    for i, ((xa, ya), (xb, yb_)) in enumerate(trace):
        l = math.hypot(xb - xa, yb_ - ya)
        n = max(1, round(l / 1500))
        for k in range(n + 1):
            x, y = xa + (xb - xa) * k / n, ya + (yb_ - ya) * k / n
            m.boite("Poteau de clôture", x - 30, x + 30, y - 30, y + 30, 0, 2100, "sombre")
            m.platine(x, y, 0, 130, 10, 12, 2)
        for z in (150, 1100, 2060):
            m.barre("Lisse de clôture", (xa, ya, z), (xb, yb_, z), 30, 40, "sombre")
        m.boite("Panneau de clôture", min(xa, xb) - 3, max(xa, xb) + 3, min(ya, yb_) - 3, max(ya, yb_) + 3, 150, 2060, "grille")
        if i in (2, 5, 6):                                 # portes de service
            k = n // 2
            x, y = xa + (xb - xa) * (k + .5) / n, ya + (yb_ - ya) * (k + .5) / n
            ex, ey = (1, 0) if abs(xb - xa) > 1 else (0, 1)
            m.boite("Serrure de sécurité", x + ex * 640 - 45, x + ex * 640 + 45, y + ey * 640 - 45, y + ey * 640 + 45, 1000, 1220, "secu")
            m.boite("Poignée de porte", x + ex * 560 - (14 if ex else 70), x + ex * 560 + (14 if ex else 70), y + ey * 560 - (14 if ey else 70), y + ey * 560 + (14 if ey else 70), 980, 1180, "noir")
            if ex:
                s = -1 if i == 2 else 1
                with m.menu():
                    m.boite("Panneau d'interdiction", x - 200, x + 60, y + s * 8, y + s * 14, 1500, 1760, "blanc")
                    m.anneau("Pictogramme d'interdiction", (x - 70, y + s * 14, 1650), "y" if s > 0 else "-y", 82, 66, 3, "arret")
                    m.boite("Texte de panneau", x - 160, x + 20, y + s * 14, y + s * 16, 1525, 1540, "noir")
    m.boite("Poste de réarmement", xc - 420, xc - 300, y0 - 80, y0 - 34, 1100, 1350, "gris")
    with m.menu():
        for k, c in enumerate(("blanc", "vert", "arret")):
            m.cyl("Bouton de réarmement", (xc - 360, y0 - 80, 1160 + k * 70), "-y", 18, 14, c)
    return m


def animation(cfg, g, lignes, ban_x):
    """Données du visualiseur : points (x, y, z, angle en degrés) des trajets de palettes."""
    ye = g.entree[1]
    L = cfg["hall"]["longueur"]
    entrees = [[(ban_x + 900, y, ZP, 0), (g.xt, y, ZP, 0), (g.xt, ye, ZP, 0), (g.xr - 250, ye, ZP, 0), (g.xr + 250, ye, ZP, 90), (*g.entree, 90)] for y in lignes]
    sortie = [(*g.depose, 90), (g.depose[0], g.quai + 250, ZP, 90), (g.depose[0] + 60, g.quai, ZP, 0), (g.xn, g.quai, ZP, 0)]
    return dict(axe=g.axe, repos=g.entree[0], zp=ZP, entrees=entrees, prise=list(g.entree), depose=list(g.depose), places=[list(p) for p in g.places], sortie=sortie, navette=g.xn, quai=g.quai, voies=g.voies, plateau=Z_PLATEAU,
                rangs=[g.x_plateau(k) for k in range(11)], camion=[L + 600 + 13200 + 150 - 620 - 1210 * k for k in range(11)], n=palettes_par_camion(cfg))
