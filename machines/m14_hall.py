"""14. Hall paramétrique, quais, rayonnages, utilités et zones extérieures. Coordonnées du hall."""
import cadquery as cq
from cadquery import Solid, Vector
from common.colisage import dessin_palette
from common.bilan import palettes_par_camion
from common.forme import Machine


def quais(cfg):
    """Axes y des deux quais, dans l'axe des allées du rayonnage."""
    return [3050, 8700]


def portes_secours(cfg):
    """Ouvertures dans le mur gauche (y0, y1) et dans le mur arrière (x0, x1)."""
    return (12300, 13600), (24600, 25900)


Z_MURET = 1000      # soubassement en béton, toujours visible ; le bardage au-dessus est un calque à part


def _bardage(m, calque, x0, x1, y0, y1, z0, z1, trous=()):
    """Bardage nervuré vertical, au pas de 500 mm. Un des deux côtés (x ou y) est l'épaisseur."""
    long_x = x1 - x0 > y1 - y0
    a0, a1, e0, e1 = (x0, x1, y0, y1) if long_x else (y0, y1, x0, x1)
    n = round((a1 - a0) / 500)
    p = (a1 - a0) / n
    prof = []
    for i in range(n):
        a = a0 + i * p
        prof += [(a, e0 + 45), (a + p * .30, e0 + 45), (a + p * .38, e0), (a + p * .92, e0)]
    prof += [(a1, e0 + 45), (a1, e1), (a0, e1)]
    w = cq.Wire.makePolygon([Vector(q, e, z0) if long_x else Vector(e, q, z0) for q, e in prof], close=True)
    s = Solid.extrudeLinear(w, [], Vector(0, 0, z1 - z0))
    if s.Volume() < 0:
        s = Solid.extrudeLinear(cq.Wire.makePolygon([Vector(q, e, z0) if long_x else Vector(e, q, z0) for q, e in reversed(prof)], close=True), [], Vector(0, 0, z1 - z0))
    if trous:
        s = s.cut(*trous)
    m.ajoute("Bardage", s, "bardage", calque)


def _poteau(m, x, y, H, calque):
    """Poteau en H (HEA 260), âme selon y."""
    for s in (-1, 1):
        m.boite("Poteau de hall, semelle", x - 130, x + 130, y + s * 118 - 12, y + s * 118 + 12, 0, H, "chassis", calque)
    m.boite("Poteau de hall, âme", x - 7, x + 7, y - 106, y + 106, 0, H, "chassis", calque)


def hall(cfg, d, caniveaux):
    h = cfg["hall"]
    L, W, H = h["longueur"], h["largeur"], h["hauteur"]
    m = Machine("hall", "Hall de production", 14, role="Bâtiment paramétrique", origine="Local",
                specs={"Dimensions": f"{L / 1000:g} × {W / 1000:g} m, {H / 1000:g} m sous plafond", "Quais": "2", "Enveloppe": "soubassement béton, bardage acier gris clair"})
    dalle = Solid.makeBox(L + 400, W + 400, 500, Vector(-200, -200, -500))
    trous = [Solid.makeBox(x1 - x0, y1 - y0, 460, Vector(x0, y0, -460 + 1)) for x0, x1, y0, y1 in caniveaux]
    m.ajoute("Dalle", dalle.cut(*[t.fuse(t.translate(Vector(0, 0, 20))) for t in trous]) if trous else dalle, "beton", "sol")
    n = round(L / 5000)
    for i in range(1, n):                       # joints sciés de la dalle
        x = i * L / n
        m.boite("Joint de dalle", x - 5, x + 5, 0, W, 0, 1.5, "joint", "sol")
    for i in range(1, round(W / 5000)):
        y = i * W / round(W / 5000)
        m.boite("Joint de dalle", 0, L, y - 5, y + 5, 0, 1.5, "joint", "sol")
    for i in range(n + 1):
        x = i * L / n
        _poteau(m, x, -150, H, "murav")
        _poteau(m, x, W + 150, H, "murar")
        m.boite("Ferme de toiture, membrure", x - 70, x + 70, -150, W + 150, H + 60, H + 180, "chassis", "toit")
        m.boite("Ferme de toiture, membrure", x - 70, x + 70, -150, W + 150, H + 620, H + 740, "chassis", "toit")
        k = round(W / 2500)
        for j in range(k):
            y0, y1 = W * j / k, W * (j + 1) / k
            m.barre("Ferme de toiture, diagonale", (x, y0, H + (120 if j % 2 else 680)), (x, y1, H + (680 if j % 2 else 120)), 70, 70, "chassis", "toit")
    for j in range(round(W / 2500) + 1):
        y = W * j / round(W / 2500)
        m.boite("Panne", 0, L, y - 35, y + 35, H + 740, H + 880, "galva2", "toit")
    m.boite("Toiture", -120, L + 120, -300, W + 300, H + 880, H + 960, "bardage", "toit")
    q = quais(cfg)
    zm = Z_MURET
    portes = [Solid.makeBox(600, 3000, 3220, Vector(L - 300, y - 1500, -1)) for y in q]
    secours_g, secours_f = portes_secours(cfg)
    t = 160
    # soubassement : fini en béton, 200 mm seulement en façade pour laisser voir la ligne
    m.boite("Soubassement avant", -t, L + t, -t, 0, 0, 200, "beton")
    for a, b in ((0, secours_g[0]), (secours_g[1], W)):
        m.boite("Soubassement gauche", -t, 0, a, b, 0, zm, "beton")
    for a, b in ((-t, secours_f[0]), (secours_f[1], L + t)):
        m.boite("Soubassement arrière", a, b, W, W + t, 0, zm, "beton")
    ys = [0] + [v for y in q for v in (y - 1580, y + 1580)] + [W]
    for a, b in zip(ys[::2], ys[1::2]):
        m.boite("Soubassement droit", L, L + t, a, b, 0, zm, "beton")
    _bardage(m, "murav", -t, L + t, -t, 0, 200, H + 880)
    _bardage(m, "murar", -t, L + t, W, W + t, zm, H + 880, [Solid.makeBox(secours_f[1] - secours_f[0], 600, 2260, Vector(secours_f[0], W - 200, -1))])
    _bardage(m, "murg", -t, 0, 0, W, zm, H + 880, [Solid.makeBox(600, secours_g[1] - secours_g[0], 2260, Vector(-300, secours_g[0], -1))])
    _bardage(m, "murd", L, L + t, 0, W, zm, H + 880, portes)
    for y in q:
        for s in (-1, 1):
            m.boite("Jambage de quai", L - 30, L + t + 20, y + s * 1540 - 40, y + s * 1540 + 40, 0, 3280, "sombre")
            m.boite("Sas d'étanchéité", L + t, L + t + 420, y + s * 1420 - 140, y + s * 1420 + 140, 0, 3200, "noir")
            m.boite("Butoir de quai", L + t, L + t + 120, y + s * 900 - 120, y + s * 900 + 120, -420, -60, "noir")
        m.boite("Linteau de quai", L - 30, L + t + 20, y - 1580, y + 1580, 3200, 3320, "sombre")
        m.boite("Sas d'étanchéité, dessus", L + t, L + t + 420, y - 1560, y + 1560, 2850, 3300, "noir")
        m.boite("Coffre de porte sectionnelle", L - 330, L - 30, y - 1500, y + 1500, 3380, 3700, "etape")
        m.boite("Niveleur de quai", L - 1900, L + t, y - 1000, y + 1000, 0, 14, "chassis", "sol")
    # marquages au sol
    def ligne(x0, x1, y0, y1, c="secu"):
        m.boite("Marquage au sol", x0, x1, y0, y1, 0, 5, c, "sol")
    yb, yh = h["y_transfert"] - 900, h["y_transfert"] + 900
    ligne(600, L - 2600, yb - 100, yb)
    ligne(600, L - 2600, yh, yh + 100)
    xr = cfg["implantation"]["rayonnage"]
    ligne(xr - 2700, xr - 2600, 2400, yb - 100)
    for q_ in q:                              # chemin du chariot vers les quais
        for s_ in (-1250, 1150):
            ligne(xr + 200, L - 2100, q_ + s_, q_ + s_ + 100)
    for i in range(9):     # flèches du flux dans l'allée centrale
        x = 2500 + i * 5600
        for y in (yb + 450,):
            ligne(x, x + 900, y - 50, y + 50, "blanc")
            f = cq.Face.makeFromWires(cq.Wire.makePolygon([Vector(x + 900, y - 220, 0), Vector(x + 1350, y, 0), Vector(x + 900, y + 220, 0)], close=True))
            m.ajoute("Flèche de flux", Solid.extrudeLinear(f, Vector(0, 0, 5)), "blanc", "sol")
    for x, y in ((8300, 13300), (19700, 13500), (26700, 2550), (12000, 2300), (33900, 12600)):
        m.operateur(x, y)
    # portes de secours
    for x0, x1, y0, y1 in ((-60, -10, *secours_g), (*secours_f, W + 10, W + 60)):
        m.boite("Porte de secours", x0, x1, y0, y1, 0, 2240, "porte")
    m.boite("Barre antipanique", -10, 60, secours_g[0] + 150, secours_g[1] - 150, 1000, 1050, "acier")
    m.boite("Barre antipanique", secours_f[0] + 150, secours_f[1] - 150, W - 60, W + 10, 1000, 1050, "acier")
    m.hors_liste = True
    return m


class _Tourne:
    """Dessine dans une machine en tournant tout d'un quart de tour autour de (x, y, z)."""

    def __init__(self, m, x, y, z):
        self.m, self.x, self.y, self.z = m, x, y, z

    def boite(self, nom, x0, x1, y0, y1, z0, z1, coul):
        self.m.boite(nom, self.x - y1, self.x - y0, self.y + x0, self.y + x1, self.z + z0, self.z + z1, coul)


def stockage(cfg, d):
    """Rayonnages à palettes devant les quais, chariot élévateur."""
    h, p = cfg["hall"], cfg["emballage"]["palette"]
    x0 = cfg["implantation"]["rayonnage"]
    n_niv = h["niveaux_rayonnage"]
    hp = p["hauteur"] + p["couches"] * cfg["emballage"]["colis"]["hauteur"]
    pas_z = hp + 280
    if pas_z * n_niv > h["hauteur"] - 600:
        raise ValueError("Les rayonnages dépassent la hauteur du hall : réduire hall.niveaux_rayonnage")
    pas = p["largeur"] + 100
    par_travee, trav = 3, h["travees_rayonnage"]
    lt = par_travee * pas + 100
    m = Machine("stockage_palettes", "Stockage des palettes", 14, role="Attente avant chargement", origine="Local", prix_keur=(8, 18), masse_kg=3200)
    prof = p["longueur"]
    rangs = [300, 4600, 4600 + prof + 150]
    nb = plein = 0
    for r, y0 in enumerate(rangs):
        for t in range(trav + 1):
            x = x0 + t * lt
            for y in (y0 + 80, y0 + prof - 180):
                m.boite("Échelle de rayonnage", x, x + 100, y, y + 100, 0, pas_z * (n_niv - 1) + 900, "galva2")
            for z in range(300, int(pas_z * (n_niv - 1) + 800), 900):
                m.boite("Entretoise", x + 30, x + 70, y0 + 180, y0 + prof - 180, z, z + 50, "galva2")
        for k in range(n_niv):
            z = k * pas_z
            if k:
                for y in (y0 + 90, y0 + prof - 170):
                    m.boite("Lisse de rayonnage", x0 + 100, x0 + trav * lt, y, y + 80, z - 130, z, "acier")
            for i in range(trav * par_travee):
                nb += 1
                if (i * 3 + 2 * k + r * 2) % 7 in (3, 5) or (k == n_niv - 1 and i > 6 and r != 1):
                    continue
                plein += 1
                x = x0 + 100 + (i // par_travee) * lt + (i % par_travee + .5) * pas
                dessin_palette(_Tourne(m, x, y0 + prof / 2, z), cfg, 0, 0, 0, detail=False)
        m.boite("Protection de rayonnage", x0 - 160, x0 - 60, y0 + 50, y0 + prof - 50, 0, 400, "sombre")
    m.fiche["specs"] = {"Emplacements": f"{nb} palettes", "Autonomie": f"{nb / d['n']['palettes_h']:.0f} h de production", "Niveaux": f"{n_niv}", "Chargement": f"{palettes_par_camion(cfg)} palettes par camion, soit {palettes_par_camion(cfg) * (p['masse_kg'] + p['tare_kg']) / 1000:.1f} t", "Camions": f"environ {d['n']['camions_jour']:.0f} par jour en marche continue"}
    m.emplacements = nb
    return m


def chariot(cfg, d):
    """Chariot électrique à contrepoids de 2,5 t. Face avant du tablier en x = 0, fourches vers -x."""
    m = Machine("chariot", "Chariot élévateur", 14, role="Transfert des palettes", masse_kg=4300, origine="Europe", prix_keur=(25, 45),
                specs={"Capacité": "2,5 t à 500 mm", "Type": "électrique à contrepoids", "Fourches": "1 150 mm"})

    def profil(nom, pts, demi, coul, conge=0, y=0):
        f = cq.Workplane("XZ").polyline(pts).close().extrude(demi, both=True)
        if conge:
            f = f.edges("|Y").fillet(conge)
        m.ajoute(nom, f.val().translate(Vector(0, y, 0)), coul)

    profil("Châssis", [(330, 300), (330, 640), (800, 640), (960, 480), (1180, 480), (1180, 200), (760, 200), (700, 300)], 560, "sombre", 30)
    profil("Capot de batterie", [(1120, 330), (1120, 960), (1200, 1030), (1880, 1030), (1880, 330)], 545, "etape", 35)
    cp = cq.Workplane("XZ").polyline([(1800, 300), (1800, 1000), (1900, 1060), (2200, 1030), (2390, 860), (2400, 420), (2300, 300)]).close().extrude(575, both=True)
    plan = cq.Workplane().box(900, 1150, 1200, centered=False).translate((1510, -575, 200)).edges("|Z and >X").fillet(170)
    m.ajoute("Contrepoids", cp.edges("|Y").fillet(45).intersect(plan).val(), "sombre")
    for s in (-1, 1):
        for x, r, w, dy in ((480, 330, 225, 465), (2010, 265, 185, 455)):
            y = s * dy - w / 2
            m.cyl("Bandage", (x, y, r), "y", r, w, "noir")
            m.cyl("Jante", (x, y + (w - 8 if s > 0 else 0) - (0 if s > 0 else 6), r), "y", r * .56, 14, "etape2")
            m.cyl("Moyeu", (x, y + (w if s > 0 else -26), r), "y", r * .2, 26, "sombre")
        # toit de protection
        m.barre("Montant avant de toit", (600, s * 505, 640), (850, s * 480, 2110), 50, 70, "sombre")
        m.barre("Montant arrière de toit", (1960, s * 480, 1000), (1840, s * 480, 2110), 50, 70, "sombre")
        m.barre("Longeron de toit", (800, s * 480, 2140), (1900, s * 480, 2140), 60, 60, "sombre")
        # mât duplex
        m.boite("Mât, montant extérieur", 90, 230, s * 360 - 40, s * 360 + 40, 90, 2180, "sombre")
        m.boite("Mât, montant intérieur", 105, 215, s * 285 - 30, s * 285 + 30, 100, 2150, "chassis")
        m.cyl("Vérin de levage", (160, s * 215, 130), "z", 32, 1750, "acier")
        m.barre("Vérin d'inclinaison", (240, s * 330, 560), (620, s * 330, 520), 60, 60, "acier")
        # fourches en L
        m.boite("Fourche, talon", 0, 45, s * 250 - 60, s * 250 + 60, 60, 640, "sombre")
        m.pieces[-1].anim = "leve"
        f = cq.Workplane("XZ").polyline([(45, 60), (-1150, 60), (-1150, 72), (-700, 105), (45, 105)]).close().extrude(60, both=True)
        m.ajoute("Fourche", f.val().translate(Vector(0, s * 250, 0)), "sombre")
        m.pieces[-1].anim = "leve"
    for x in range(6):
        m.boite("Barreau de toit", 850 + x * 185, 880 + x * 185, -450, 450, 2130, 2160, "sombre")
    n0 = len(m.pieces)
    for z in (140, 560):
        m.boite("Tablier", 45, 95, -500, 500, z, z + 90, "sombre")
    m.boite("Dosseret, traverse", 50, 80, -500, 500, 1180, 1215, "sombre")
    for i in range(7):
        y = -485 + i * 970 / 6
        m.boite("Dosseret, barreau", 52, 78, y - 12, y + 12, 650, 1180, "sombre")
    for p_ in m.pieces[n0:]:
        p_.anim = "leve"
    m.mobiles["leve"] = dict(p=[0, 0, 0], axe=[0, 0, 1], tr=0, type="leve")
    m.boite("Mât, traverse", 90, 230, -400, 400, 2100, 2180, "sombre")
    m.boite("Mât, traverse", 90, 230, -400, 400, 1050, 1120, "sombre")
    siege = cq.Workplane().box(480, 480, 130, centered=(True, True, False)).edges().fillet(40).val()
    m.ajoute("Siège", siege.translate(Vector(1440, 0, 1030)), "noir")
    dos = cq.Workplane().box(110, 460, 560, centered=(True, True, False)).edges().fillet(40).val().rotate(Vector(0, 0, 0), Vector(0, 1, 0), 10)
    m.ajoute("Dossier", dos.translate(Vector(1690, 0, 1090)), "noir")
    m.boite("Tableau de bord", 620, 780, -260, 260, 640, 1050, "sombre")
    m.tube("Colonne de direction", (780, 0, 1000), (960, 0, 1180), 28, "sombre")
    m.anneau("Volant", (955, 0, 1175), (.7, 0, .7), 165, 143, 22, "noir")
    m.boite("Feu arrière", 1880, 1930, -420, -360, 2050, 2110, "blanc")
    return m


def camion_livraison(cfg, d):
    """Semi-remorque à fond mouvant qui vide la farine dans la fosse. Origine : arrière de la remorque, axe y ; elle s'étend vers -x."""
    m = Machine("camion_livraison", "Camion de livraison de farine", 1, role="Vide 90 m³ de farine par un fond mouvant", origine="Transporteur", specs={"Volume": "90 m³", "Livraisons": f"environ {d['camions_jour']:.0f} par jour en marche continue"})
    L, zp = 13200, 1250
    with m.enveloppe():
        for y in (-1275, 1235):
            m.boite("Paroi de remorque", -L, 0, y, y + 40, zp, 4000, "etape")
        m.boite("Face avant de remorque", -L, -L + 40, -1235, 1235, zp, 4000, "etape")
        for k in range(1, 22):
            for y in (-1290, 1270):
                m.boite("Raidisseur de remorque", -k * 600 - 25, -k * 600 + 25, y, y + 20, zp, 4000, "etape2")
    m.boite("Bâche", -L, 0, -1290, 1290, 4000, 4030, "sombre")
    m.pieces[-1].env = True
    m.boite("Plancher de remorque", -L, 0, -1235, 1235, zp - 130, zp, "sombre")
    for i in range(16):
        with m.mobile("lames_a" if i % 2 else "lames_b", (0, 0, 0), (1, 0, 0), 0, type="vibre", v=.12, amp=90):
            m.boite("Lame de fond mouvant", -L + 150, -120, -1200 + i * 150, -1070 + i * 150, zp, zp + 12, "acier")
    m.tremie("Farine dans la remorque", (-L + 60, -5200, -1230, 1230), 3300, (-L + 60, -1100, -1230, 1230), zp + 14, "billes")
    for y in (-1345, 1305):                                   # portes rabattues contre les parois
        m.boite("Porte arrière ouverte", -1220, -20, y, y + 40, zp, 3950, "etape2")
    for s in (-1, 1):
        m.boite("Longeron de châssis", -L + 300, -300, s * 450 - 60, s * 450 + 60, zp - 430, zp - 130, "sombre")
        for k in range(3):
            x = -2300 - k * 1310
            m.cyl("Pneu", (x, s * 1060 - 190, 500), "y", 500, 380, "noir")
            m.cyl("Jante", (x, s * 1060 + (175 if s > 0 else -195), 500), "y", 270, 20, "acier")
        m.boite("Barre latérale", -L + 3600, -6300, s * 1200 - 20, s * 1200 + 20, 480, 860, "acier")
        for x in (-L - 1500, -L + 900, -L + 2200):
            m.cyl("Pneu", (x, s * 1010 - 170, 500), "y", 500, 340, "noir")
            m.cyl("Jante", (x, s * 1010 + (155 if s > 0 else -175), 500), "y", 270, 20, "acier")
    x = -L - 550                                              # tracteur
    m.boite("Châssis de tracteur", x - 1900, -L + 2900, -450, 450, 620, 960, "sombre")
    m.boite("Cabine", x - 2150, x - 150, -1240, 1240, 900, 3350, "capot")
    m.boite("Pare-brise", x - 2165, x - 2150, -1100, 1100, 1900, 2850, "ecran")
    for s in (-1, 1):
        m.boite("Vitre de cabine", x - 1900, x - 900, s * 1246 - 5, s * 1246 + 5, 1950, 2750, "ecran")
        m.boite("Rétroviseur", x - 2300, x - 2200, s * 1400 - 90, s * 1400 + 90, 1900, 2500, "noir")
        m.boite("Phare", x - 2165, x - 2150, s * 950 - 180, s * 950 + 180, 1000, 1180, "lampe")
        m.cyl("Réservoir", (-L + 100, s * 900, 760), "x", 290, 900, "acier")
    m.boite("Calandre", x - 2165, x - 2150, -600, 600, 1250, 1750, "sombre")
    m.boite("Déflecteur", x - 1500, x - 150, -1100, 1100, 3350, 3850, "capot")
    m.effet("chute", p=[60, 0, 2300], p1=[900, 0, 300], l=2200, m="farine")
    m.hors_liste = True
    return m


def utilites(cfg, d):
    """Armoires électriques et compresseur, le long du mur avant. Origine : bord gauche, mur."""
    m = Machine("utilites", "Armoires électriques et compresseur", 14, role="Distribution électrique, automate, air comprimé", masse_kg=3100, kw=22, origine="Europe",
                prix_keur=(120, 260), specs={"Compresseur": "22 kW", "Automate": "supervision de toute la ligne", "Arrêt général": "coupe toute la ligne"})
    for i in range(6):
        m.boite("Armoire électrique", i * 850, i * 850 + 830, 0, 600, 100, 2100, "etape")
        m.boite("Socle d'armoire", i * 850, i * 850 + 830, 0, 580, 0, 100, "sombre")
        m.cyl("Poignée d'armoire", (i * 850 + 740, 600, 1100), "y", 20, 60, "noir")
        m.boite("Porte d'armoire", i * 850 + 25, i * 850 + 805, 600, 612, 140, 2060, "etape")
        m.plaque((i * 850 + 220, 612, 1950), (0, 1, 0), 220)
        for k in range(3):
            m.cyl("Voyant", (i * 850 + 420 + k * 70, 612, 1940), "y", 16, 16, "lampe")
        m.cyl("Sectionneur", (i * 850 + 640, 612, 1500), "y", 40, 34, "noir")
        for k in range(7):
            m.boite("Grille d'aération", i * 850 + 200, i * 850 + 640, 612, 618, 220 + k * 32, 236 + k * 32, "sombre")
    m.boite("Écran de supervision", 900, 1600, 600, 625, 1250, 1700, "sombre")
    m.boite("Boîtier d'arrêt général", 2000, 2200, 600, 640, 1250, 1500, "blanc")
    m.cyl("Arrêt d'urgence général", (2100, 640, 1375), "y", 60, 60, "arret")
    m.boite("Compresseur", 5500, 6900, 0, 900, 0, 1500, "etape")
    m.boite("Capot de compresseur", 5480, 6920, 0, 920, 1500, 1560, "capot")
    m.boite("Grille de compresseur", 5700, 6300, 900, 912, 300, 1100, "sombre")
    m.cyl("Réservoir d'air", (7300, 450, 100), "z", 330, 1700, "gris")
    m.capteur("pression", (7300, 780, 1500), "y")
    m.cyl("Soupape de sûreté", (7300, 450, 1800), "z", 25, 140, "inox")
    m.boite("Sécheur d'air", 6350, 6850, 912, 1000, 300, 1100, "etape2")
    for s in (-1, 1):
        m.boite("Pied de réservoir", 7300 + s * 200 - 30, 7300 + s * 200 + 30, 420, 480, 0, 120, "gris")
    return m


def exterieur(cfg, d, zones, emprise_ext):
    """Sol extérieur, zones interdites devant les évents, clôtures et semi-remorque. zones : (x0, x1, y0, y1)."""
    m = Machine("exterieur", "Zones extérieures", 14, role="Zones interdites en face des évents, clôturées", origine="Local", prix_keur=(5, 15),
                specs={"Accès": "interdit pendant la production", "Zone d'évent": "à calculer selon les normes EN 14491 et EN 14797"})
    L, q = cfg["hall"]["longueur"], quais(cfg)
    x0, x1, y0, y1 = emprise_ext
    base = -1450                                # la cour des quais est 1,2 m plus bas que le hall
    sol = Solid.makeBox(x1 - x0, y1 - y0, -60 - base, Vector(x0, y0, base))
    yc0, yc1 = q[0] - 2300, q[-1] + 2300
    sol = sol.cut(Solid.makeBox(x1 - L, yc1 - yc0, 1400, Vector(L + 200, yc0, -1250)))
    m.ajoute("Sol extérieur", sol, "sol_ext", "sol")
    m.boite("Mur de soutènement", L + 200, L + 260, yc0, yc1, -1250, -60, "beton", "sol")
    for y in (yc0, yc1):
        m.boite("Muret de cour", L + 200, x1, y - 60, y + 60, -1250, 0, "beton", "sol")
    for y in q:
        for s in (-1, 1):
            m.boite("Guide de roues", L + 1200, L + 8000, y + s * 1420 - 60, y + s * 1420 + 60, -1250, -1080, "secu", "sol")
    for x0, x1, y0, y1 in zones:
        for a, b, c, e in ((x0, x1, y0, y0 + 120), (x0, x1, y1 - 120, y1), (x0, x0 + 120, y0, y1), (x1 - 120, x1, y0, y1)):
            m.boite("Marquage de zone interdite", a, b, c, e, -60, -52, "secu", "sol")
        f = Solid.makeBox(x1 - x0, y1 - y0, 40, Vector(x0, y0, -70))
        k = x0 - (y1 - y0) + 700
        while k < x1:
            b = cq.Workplane().polyline([(k, y0), (k + 110, y0), (k + 110 + y1 - y0, y1), (k + y1 - y0, y1)]).close().extrude(8).translate((0, 0, -61)).val()
            r = b.intersect(f)
            if r.Volume() > 1:
                m.ajoute("Hachures de zone interdite", r, "secu", "sol")
            k += 1500

        def cote(xa, ya, xb, yb):
            n = max(1, round((abs(xb - xa) + abs(yb - ya)) / 2500))
            for i in range(n + 1):
                x, y = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
                m.boite("Poteau de clôture", x - 30, x + 30, y - 30, y + 30, -60, 1900, "galva2")
            for z in (80, 950, 1860):
                m.barre("Lisse de clôture", (xa, ya, z), (xb, yb, z), 30, 40, "galva2")
            m.boite("Grillage de clôture", min(xa, xb) - 3, max(xa, xb) + 3, min(ya, yb) - 3, max(ya, yb) + 3, 80, 1860, "poly")
        cote(x0, y0, x0, y1), cote(x0, y1, x1, y1), cote(x1, y1, x1, y0)
    # semi-remorque de 13,6 m à quai, plancher au niveau du hall
    x, y, zs = L + 600, q[0], -1250
    with m.enveloppe():
        for nom, a, b, c, e, f, g in (("Semi-remorque, caisse, côté", 0, 13600, -1275, -1245, 0, 2720), ("Semi-remorque, caisse, côté", 0, 13600, 1245, 1275, 0, 2720), ("Semi-remorque, caisse, toit", 0, 13600, -1245, 1245, 2690, 2720),
                                      ("Semi-remorque, caisse, fond", 13570, 13600, -1245, 1245, 0, 2690)):
            m.boite(nom, x + a, x + b, y + c, y + e, f, g, "blanc")
    m.effet("camion", p=[x + 150, y, 0], n=palettes_par_camion(cfg))
    m.boite("Semi-remorque, plancher", x, x + 13600, y - 1270, y + 1270, -130, 0, "sombre")
    with m.enveloppe():
        for s in (-1, 1):
            m.boite("Semi-remorque, bandeau", x + 200, x + 13400, y + s * 1278 - 4, y + s * 1278 + 4, 60, 260, "etape2")
            for k in range(1, 17):
                m.boite("Semi-remorque, nervure", x + k * 800 - 15, x + k * 800 + 15, y + s * 1279 - 5, y + s * 1279 + 5, 0, 2700, "etape")
    for s in (-1, 1):
        m.boite("Longeron de châssis", x + 300, x + 13200, y + s * 450 - 60, y + s * 450 + 60, -430, -130, "sombre")
        for k in range(3):
            m.cyl("Pneu", (x + 2600 + k * 1310, y + s * 1060 - 190, zs + 500), "y", 500, 380, "noir")
            m.cyl("Jante", (x + 2600 + k * 1310, y + s * 1060 + (175 if s > 0 else -195), zs + 500), "y", 270, 20, "acier")
        m.boite("Béquille", x + 10700, x + 10840, y + s * 700 - 60, y + s * 700 + 60, zs, -130, "chassis")
        m.boite("Barre latérale", x + 6600, x + 10300, y + s * 1200 - 20, y + s * 1200 + 20, -800, -400, "acier")
    for k in range(3):
        m.cyl("Essieu", (x + 2600 + k * 1310, y - 900, zs + 500), "y", 70, 1800, "sombre")
    m.hors_liste = True
    return m
