"""11. Palettiseur à portique et banderoleuse. Origine : bord gauche, axe y."""
import math
from common.colisage import dessin_colis, dessin_palette, dessin_palette_vide
from common.forme import Machine
from machines.m09_remplissage import Z, convoi, convoyeur_rouleaux

ZP = 400    # hauteur du convoyeur à palettes


def _convoyeur_palettes(m, x0, x1, y=0):
    for s in (-1, 1):
        m.boite("Rive de convoyeur à palettes", x0, x1, y + s * 480 - 40, y + s * 480 + 40, ZP - 170, ZP - 10, "etape2")
        for x in (x0 + 60, x1 - 160):
            m.boite("Pied", x, x + 100, y + s * 480 - 40, y + s * 480 + 40, 0, ZP - 170, "chassis")
    n = int((x1 - x0) / 190)
    for i in range(n):
        m.cyl("Rouleau à palettes", (x0 + (i + .5) * (x1 - x0) / n, y - 440, ZP - 42), "y", 42, 880, "acier")


def construire(cfg, d):
    p = cfg["emballage"]["palette"]
    m = Machine("palettiseur", "Palettiseur à portique", 11, role="Empile les colis sur palette Europe", masse_kg=4800, kw=12.0, origine="Europe (Chine possible)",
                prix_keur=(90, 220), specs={"Palette": f"{p['longueur']} × {p['largeur']} mm, {p['colis_par_couche']} colis × {p['couches']} couches, soit {p['colis']} colis", "Masse d'une palette": f"{p['masse_kg']:.0f} kg de produit, {p['hauteur_chargee'] / 1000:.2f} m de haut",
                                           "Cadence": f"{cfg['cadences']['palettiseur_colis_h']} colis/h par ligne, soit {cfg['cadences']['palettiseur_colis_h'] / p['colis']:.1f} palettes/h", "Besoin": f"{d['n']['palettes_h'] / cfg['cadences']['lignes']:.1f} palettes/h par ligne à {cfg['capacite']['nominale_t_h']:g} t/h", "Accès": "enceinte grillagée, porte verrouillée, barrières immatérielles"})
    xp, L = 2650, 4000
    zmax = ZP + p["hauteur"] + p["couches"] * cfg["emballage"]["colis"]["hauteur"]
    H = zmax + 1250
    convoyeur_rouleaux(m, 0, 1250, cfg["emballage"]["colis"]["largeur"] + 60, Z)
    with m.mobile("convoi", (0, 0, 0), "z", 0, type="statique"):
        dessin_colis(m, cfg, 380, 0, Z)
        dessin_colis(m, cfg, 1000, 0, Z)
    convoi(m, cfg, 300, 1000, 0, Z, 3)
    _convoyeur_palettes(m, 1500, L)
    n0 = len(m.pieces)
    with m.mobile("pile", (0, 0, 0), "z", 0, type="statique"):
        dessin_palette(m, cfg, xp, 0, ZP, couches=max(1, p["couches"] // 2))
    for q in m.pieces[n0:]:
        if q.matiere == "bois":
            q.anim = None
    # portique
    for x in (1350, 3750):
        for y in (-1250, 1130):
            m.boite("Colonne de portique", x, x + 120, y, y + 120, 0, H)
    for x in (1350, 3750):
        m.boite("Poutre de portique", x, x + 120, -1250, 1250, H, H + 180, "capot")
    for y in (-1230, 1110):
        m.boite("Rail de portique", 1350, 3870, y, y + 120, H + 180, H + 280, "sombre")
    with m.mobile("pont", (0, 0, 0), "z", 0, type="palettiseur", part="pont"):
        m.boite("Pont mobile", xp - 180, xp + 180, -1250, 1250, H + 280, H + 480, "etape2")
        for y in (-1200, 1080):
            m.boite("Galet de pont", xp - 240, xp + 240, y, y + 120, H + 240, H + 330, "sombre")
        m.moteur((xp + 180, -900, H + 380), "x", 2.2, "Moteur de pont")
    zc = ZP + p["hauteur"] + max(1, p["couches"] // 2) * cfg["emballage"]["colis"]["hauteur"] + 450
    with m.mobile("chariot", (0, 0, 0), "z", 0, type="palettiseur", part="chariot"):
        m.boite("Chariot", xp - 260, xp + 260, -250, 250, H + 200, H + 560, "sombre")
        m.moteur((xp + 260, 0, H + 380), "x", 3, "Moteur de chariot")
    with m.mobile("mat", (0, 0, 0), "z", 0, type="palettiseur", part="mat"):
        m.boite("Mât vertical", xp - 90, xp + 90, -90, 90, zc + 300, zc + 300 + H + 560 - zc + 700, "acier")
        m.boite("Pince à colis", xp - 330, xp + 330, -230, 230, zc + 160, zc + 300, "etape2")
        for s in (-1, 1):
            m.boite("Mors de pince", xp - 300, xp + 300, s * 215 - 12, s * 215 + 12, zc - 60, zc + 160, "sombre")
    with m.mobile("colis", (0, 0, 0), "z", 0, type="palettiseur", part="colis"):
        dessin_colis(m, cfg, xp, 0, zc - 10)
    cc = cfg["emballage"]["colis"]
    m.effet("pile", p=[xp, 0, ZP + p["hauteur"]], prise=[1000, 0, Z], n=[2, 2, p["couches"]], c=[cc["longueur"], cc["largeur"], cc["hauteur"]], z=zc - 10, x=xp)
    for x in (250, 700):
        m.capteur("presence", (x, -230, Z + 60), "-y")
    m.capteur("pesage", (xp, -520, 300), "-y")
    m.chemin_cables([(1410, -1190, H + 200), (3810, -1190, H + 200)], 120)
    # magasin de palettes vides
    for i in range(8):
        dessin_palette_vide(m, cfg, xp, 1130 + 400 + 40, 150 + i * (p["hauteur"] + 4))
    m.boite("Socle du magasin", xp - 620, xp + 620, 1160, 1990, 0, 150, "chassis")
    for x in (xp - 680, xp + 620):
        m.boite("Montant du magasin", x, x + 60, 1500, 1640, 0, 1750, "etape2")
    # enceinte
    def grille(x0, y0, x1, y1):
        n = max(1, round((abs(x1 - x0) + abs(y1 - y0)) / 1300))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            m.boite("Poteau de clôture", x - 30, x + 30, y - 30, y + 30, 0, 2100, "sombre")
        for z in (150, 1100, 2060):
            m.barre("Lisse de clôture", (x0, y0, z), (x1, y1, z), 30, 40, "sombre")
        m.boite("Panneau de clôture", min(x0, x1) - 3, max(x0, x1) + 3, min(y0, y1) - 3, max(y0, y1) + 3, 150, 2060, "poly")
    y0, y1 = -1700, 2100
    grille(1000, y0, L - 60, y0)
    grille(1000, y1, L - 60, y1)
    grille(1000, y0, 1000, -420)
    grille(1000, 420, 1000, y1)
    grille(L - 60, y0, L - 60, -620)
    grille(L - 60, 620, L - 60, y1)
    for s in (-1, 1):
        m.boite("Barrière immatérielle", L - 20, L + 40, s * 700 - 40, s * 700 + 40, 0, 2000, "gris")
    m.armoire(200, -1000)
    m.aru(1500, y0 - 90)
    m.ports.update(entree=(0, 0, Z), sortie=(L, 0, ZP))
    return m


def banderoleuse(cfg, d):
    p = cfg["emballage"]["palette"]
    m = Machine("banderoleuse", "Banderoleuse", 11, role="Filme la palette terminée", masse_kg=1100, kw=3.0, origine="Europe ou Chine", prix_keur=(10, 35),
                specs={"Cadence": f"{cfg['cadences']['banderoleuse_palettes_h']} palettes/h par ligne", "Hauteur filmée": f"{p['hauteur_chargee'] / 1000:.2f} m", "Masse filmée": f"{p['masse_kg'] + p['tare_kg']:.0f} kg, palette comprise"})
    _convoyeur_palettes(m, 0, 2100)
    x = 1050
    with m.mobile("plateau", (x, 0, 0), "z", 9):
        m.cyl("Couronne tournante", (x, 0, ZP - 230), "z", 760, 50, "sombre")
        for k in range(8):
            a = math.pi * k / 4
            m.boite("Repère de couronne", x + 700 * math.cos(a) - 25, x + 700 * math.cos(a) + 25, 700 * math.sin(a) - 25, 700 * math.sin(a) + 25, ZP - 180, ZP - 172, "acier")
    with m.mobile("charge", (x, 0, 0), "z", 9, type="charge"):
        H = dessin_palette(m, cfg, x, 0, ZP, film=True)
    m.boite("Mât", x - 140, x + 140, 1000, 1220, 0, H + 350, "etape")
    m.boite("Socle de mât", x - 350, x + 350, 850, 1300, 0, 120, "chassis")
    with m.mobile("porte_bobine", (0, 0, 0), "z", 0, type="vibre", v=.04, amp=520):
        m.boite("Chariot porte-bobine", x - 160, x + 160, 820, 1000, 1000, 1550, "capot")
        m.cyl("Bobine de film", (x, 790, 1020), "z", 60, 510, "blanc")
    m.moteur((x, 1220, 500), "y", 1.5)
    m.capteur("presence", (300, -520, 300), "-y")
    m.trappe((x, 1220, 1300), "y", 200, 420)
    m.aru(200, -800)
    m.ports.update(entree=(0, 0, ZP), sortie=(2100, 0, ZP))
    return m
