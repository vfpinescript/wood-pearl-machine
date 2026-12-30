"""8b. Stockage et vidange des big bags de gomme guar et de zéolite, reliés aux doseurs de l'enrobeuse."""
import cadquery as cq
from cadquery import Solid, Vector
from common.forme import Machine


def _sac(m, x, y, z, c=950, h=1200, matiere="bigbag"):
    """Big bag plein, posé en (x, y, z), avec ses quatre sangles et son étiquette."""
    f = cq.Workplane().box(c, c, h, centered=(True, True, False)).edges("|Z").fillet(170).faces("<Z or >Z").edges().fillet(70)
    m.ajoute("Big bag", f.val().translate(Vector(x, y, z)), matiere)
    for s in (-1, 1):
        for t in (-1, 1):
            a = c / 2 - 150
            m.barre("Sangle", (x + s * a, y + t * a, z + h - 60), (x + s * (a - 60), y + t * (a - 60), z + h + 230), 60, 10, "gris")
    m.boite("Étiquette", x - 130, x + 130, y + c / 2 - 2, y + c / 2 + 4, z + h * .55, z + h * .55 + 190, "blanc")


def construire(cfg, d):
    """Deux stations de vidange et une réserve de quatre sacs. Origine : bord gauche, mur avant (y = 0)."""
    b, s = cfg["big_bags"], d["big_bags"]
    m = Machine("big_bags", "Stockage et vidange des big bags", 8, role="Alimente les doseurs de l'enrobeuse en gomme guar et en zéolite", masse_kg=2100, kw=7.4, origine="Europe",
                prix_keur=(35, 80), specs={"Gomme guar": f"big bag de {b['guar_kg']} kg, soit {s['guar_h']:.1f} h", "Zéolite": f"big bag de {b['zeolite_kg']} kg, soit {s['zeolite_h']:.1f} h",
                                          "Réserve": f"{b['reserve']} sacs sur palettier, en plus des 2 en cours", "Transfert": "aspiration vers les doseurs, 2 × 2,2 kW",
                                          "Autonomies": f"calculées à {cfg['capacite']['nominale_t_h']:g} t/h", "Levage": "palan électrique 1,5 t par station"})
    # réserve : 2 colonnes × 2 niveaux
    y0, prof, hn, w = 250, 1250, 1950, 2300
    for x in (0, w - 80):
        for y in (y0, y0 + prof - 80):
            m.boite("Montant de palettier", x, x + 80, y, y + 80, 0, hn + 900, "galva2")
        for z in (300, 1100, 1900, 2600):
            m.boite("Entretoise", x + 25, x + 55, y0 + 80, y0 + prof - 80, z, z + 40, "galva2")
    for y in (y0 + 10, y0 + prof - 60):
        m.boite("Lisse de palettier", 80, w - 80, y, y + 50, hn - 120, hn, "acier")
    from common.colisage import dessin_palette_vide
    nb = 0
    for j in range(2):
        for i in range(2):
            if nb >= b["reserve"]:
                break
            nb += 1
            x, y = 80 + (w - 160) * (i + .5) / 2, y0 + prof / 2
            dessin_palette_vide(m, cfg, x, y, j * hn, tourne=True)
            _sac(m, x, y, j * hn + cfg["emballage"]["palette"]["hauteur"], h=1100)
    # stations de vidange
    c = 1400
    for k, nom in enumerate(("guar", "zeolite")):
        x0 = w + 150 + k * (c + 150)
        xm, ym, H = x0 + c / 2, 1000, 3500
        for x in (x0, x0 + c - 90):
            for y in (ym - c / 2, ym + c / 2 - 90):
                m.boite("Montant de station", x, x + 90, y, y + 90, 0, H, "etape")
        for z in (1080, H - 90):
            for y in (ym - c / 2, ym + c / 2 - 90):
                m.boite("Traverse de station", x0 + 90, x0 + c - 90, y, y + 90, z, z + 90, "etape")
            for x in (x0, x0 + c - 90):
                m.boite("Traverse de station", x, x + 90, ym - c / 2 + 90, ym + c / 2 - 90, z, z + 90, "etape")
        m.boite("Monorail de palan", xm - 50, xm + 50, ym - c / 2, ym + c / 2 + 180, H, H + 150, "etape2")
        m.boite("Palan électrique", xm - 130, xm + 130, ym - 160, ym + 160, H - 240, H, "capot")
        m.boite("Croix de levage", xm - 520, xm + 520, ym - 40, ym + 40, 2830, 2890, "sombre")
        m.boite("Croix de levage", xm - 40, xm + 40, ym - 520, ym + 520, 2830, 2890, "sombre")
        m.cyl("Câble de palan", (xm, ym, 2890), "z", 12, H - 240 - 2890, "noir")
        m.boite("Table vibrante", x0 + 90, x0 + c - 90, ym - c / 2 + 90, ym + c / 2 - 90, 1170, 1210, "acier")
        _sac(m, xm, ym, 1212, h=1300)
        m.cyl("Manchon d'étanchéité", (xm, ym, 1000), "z", 230, 170, "capot")
        m.capteur("pesage", (x0 + 45, ym - c / 2, 2700), "-y")
        m.capteur("niveau", (xm + 300, ym - 330, 900), "-y")
        m.trappe((xm, ym + c / 2 + 2, 700), "y", 380, 300)
        m.tremie("Trémie de vidange", (xm - 420, xm + 420, ym - 420, ym + 420), 1000, (xm - 120, xm + 120, ym - 120, ym + 120), 520, "inox")
        m.boite("Boîte d'aspiration", xm - 130, xm + 130, ym - 130, ym + 130, 330, 520, "etape2")
        m.boite("Pompe à vide", x0 + 120, x0 + 420, ym - 520, ym - 180, 0, 520, "gris")
        with m.menu():
            for a in range(6):
                m.boite("Ouïe de pompe", x0 + 150, x0 + 390, ym - 526, ym - 520, 120 + a * 45, 142 + a * 45, "sombre")
            for sx in (x0, x0 + c - 90):
                for sy in (ym - c / 2, ym + c / 2 - 90):
                    for z_ in (1080, H - 90):
                        m.boite("Équerre de station", sx - 5, sx + 95, sy - 5, sy + 95, z_ - 60, z_, "etape2")
            m.anneau("Crochet de palan", (xm, ym - 12, 2925), "y", 55, 34, 24, "secu")
            m.boite("Boîte à boutons", xm + 330, xm + 400, ym + 380, ym + 440, 1450, 1650, "secu")
        m.flexible("Câble de commande", [(xm + 130, ym + 60, H - 160), (xm + 300, ym + 300, H - 400), (xm + 365, ym + 410, 2300), (xm + 365, ym + 410, 1650)], 9)
        for sx in (x0 + 45, x0 + c - 45):
            for sy in (ym - c / 2 + 45, ym + c / 2 - 45):
                m.platine(sx, sy, 0, 190, 14, 14)
        m.panneau_ex(xm, ym + c / 2 + 2, 1290, face="y", c=170)
        m.atex(20, xm - 400, xm + 400, ym - 400, ym + 400, 340, 1000)
        m.atex(22, x0, x0 + c, ym - c / 2, ym + c / 2, 0, 2600)
        m.ports[nom] = (xm, ym + 130, 425)
    m.aru(w + 75, 1740, face="y")
    return m


def transfert(cfg, d, ident, nom, p0, p1, z, y_montee):
    """Tuyauterie d'aspiration entre une station de vidange et un doseur de l'enrobeuse."""
    from machines.m12_convoyeurs import pneumatique, suspente
    pts = [p0, (p0[0], y_montee, p0[2]), (p0[0], y_montee, z), (p1[0], y_montee, z), (p1[0], p1[1], z), p1]
    m = pneumatique(ident, nom, pts, 38, "Amène la poudre au doseur par aspiration")
    suspente(m, p1[0], y_montee + 912, z + 40)
    return m
