"""4a. Presse à rouleaux à double cylindre, moules hémisphériques, avec tambour d'ébavurage dessous.
Origine : bord gauche, axe y. Les alvéoles sont trop nombreuses pour être dessinées sur les rouleaux :
la fonction detail_moule modélise un segment réel, à l'échelle."""
import math
import cadquery as cq
from common.forme import Machine


def construire(cfg, d):
    p, dia = cfg["formation"]["presse"], cfg["produit"]["diametre_bille_mm"]
    R, W, kw = p["diametre_rouleau"] / 2, p["largeur_rouleau"], d["kw_presse"]
    par_tour = int(math.pi * 2 * R / p["pas_alveoles"])
    m = Machine("presse", "Presse à rouleaux (à l'essai)", 4, role="Comprime la farine entre deux cylindres à alvéoles", masse_kg=9500,
                kw=kw + 11 + 5.5 + 1.5, kw_absorbe=d["p"]["melange"] * p["energie_kwh_t"] / p["nombre"] + 8, origine="Chine ou Europe", prix_keur=(90, 260),
                specs={"Billes": f"{dia:g} mm, " + f"{d['billes_s'] / p['nombre']:,.0f}".replace(",", "\u00a0") + " par seconde et par presse",
                       "Rouleaux": f"Ø {2 * R:.0f} × {W} mm, {d['tr_min_rouleau']:.0f} tr/min",
                       "Alvéoles": f"{d['alveoles_par_rang']} × {par_tour} par rouleau", "Moteur principal": f"{kw:g} kW",
                       "À valider": "essai de pressage sans liant à 18 à 20 % d'humidité"})
    x0 = 330                                   # début de la table des rouleaux
    zr = 1900
    for a, b in ((100, 260), (x0 + W + 70, x0 + W + 230)):
        for y0, y1 in ((-900, -760), (760, 900)):
            m.boite("Montant de bâti", a, b, y0, y1, 0, 2500, "etape")
        m.boite("Traverse haute de bâti", a, b, -900, 900, 2360, 2560)
        m.boite("Traverse basse de bâti", a, b, -900, 900, 1300, 1480)
    for s in (-1, 1):
        y = s * (R + 0.5)
        m.cyl("Rouleau à alvéoles", (x0, y, zr), "x", R, W, "inox")
        n = 12
        for i in range(n + 1):                 # rainures symbolisant les rangées d'alvéoles
            m.cyl("Rangée d'alvéoles", (x0 + (W - 8) * i / n, y, zr), "x", R + 1, 8, "sombre")
        m.cyl("Arbre de rouleau", (60, y, zr), "x", 95, W + 620, "acier")
        for a in (100, x0 + W + 70):
            m.boite("Palier de rouleau", a - 5, a + 165, y - 190, y + 190, zr - 190, zr + 190, "etape2")
        m.cyl("Vérin hydraulique", (180, s * 700, zr), "y" if s > 0 else "-y", 90, 330, "sombre")
        m.cyl("Vérin hydraulique", (x0 + W + 150, s * 700, zr), "y" if s > 0 else "-y", 90, 330, "sombre")
        m.boite("Carter transparent", x0 - 60, x0 + W + 60, s * 760, s * 772, 1500, 2340, "poly")
    m.tremie("Trémie de gavage", (x0 - 60, x0 + W + 60, -480, 480), 3500, (x0 + 60, x0 + W - 60, -110, 110), 2700)
    m.boite("Gaveur", x0 + 50, x0 + W - 50, -130, 130, 2330, 2700, "capot")
    m.boite("Support de gaveur", 100, x0 + W + 230, -330, -200, 2560, 2660, "chassis")
    m.boite("Support de gaveur", 100, x0 + W + 230, 200, 330, 2560, 2660, "chassis")
    m.moteur((x0 + W - 20, 0, 2830), "x", 5.5, "Moteur de gavage")
    # transmission
    xg = x0 + W + 330
    m.boite("Réducteur à deux sorties", xg, xg + 420, -520, 520, 1500, 2300, "sombre")
    m.boite("Carter de transmission", xg - 95, xg, -560, 560, 1480, 2320, "capot")
    r, l = m.taille_moteur(kw)
    m.boite("Plateforme moteur", xg - 40, xg + 560 + l, -560, 560, 1300, 1420, "chassis")
    for x in (xg + 430, xg + 460 + l):
        for y in (-560, 460):
            m.boite("Pied de plateforme", x, x + 100, y, y + 100, 0, 1300, "chassis")
    m.boite("Carter d'accouplement", xg + 420, xg + 560, -180, 180, 1720, 2080, "capot")
    m.moteur((xg + 560, 0, zr), "x", kw)
    m.boite("Berceau moteur", xg + 620, xg + 420 + l, -240, 240, 1420, zr - r + 40, "chassis")
    m.boite("Centrale hydraulique", 1500, 2100, -900, -450, 0, 560, "gris")
    m.moteur((1800, -680, 560), "z", 1.5, "Moteur hydraulique")
    # descente et tambour d'ébavurage : les bavures tombent dans le caniveau
    m.tremie("Goulotte sous rouleaux", (x0, x0 + W, -260, 260), 1290, (x0 + 60, x0 + 360, -130, 130), 960, "etape2")
    m.cyl("Tambour d'ébavurage", (420, 0, 700), "x", 290, 1750, "inox")
    for x in (420, 1000, 1580, 2130):
        m.cyl("Bandage", (x, 0, 700), "x", 310, 40, "sombre")
    m.tremie("Couloir vibrant des bavures", (460, 2100, -330, 330), 390, (600, 1000, -120, 120), 0, "acier")
    m.boite("Carter de tambour", 380, 2200, -345, -335, 380, 1010, "poly")
    m.boite("Carter de tambour", 380, 2200, 335, 345, 380, 1010, "poly")
    m.barre("Goulotte des billes", (2170, 0, 560), (3040, 0, 520), 420, 150, "etape")
    m.moteur((2170, 0, 800), "x", 1.5, "Moteur du tambour")
    m.passerelle(100, 1700, 960, 1660, 1900, "NEO")
    m.echelle(1500, 1720, 0, 2900, vers="y", crinoline=False)
    m.cyl("Piquage d'aspiration", (x0 + 80, -340, 3500), "z", 90, 250, "conduit")
    m.panneau_ex(x0 + W / 2, -910, 2200, c=240)
    m.aru(180, -1000)
    m.atex(20, x0, x0 + W, -120, 120, 2350, 3450)
    m.atex(21, x0 - 50, x0 + W + 50, -700, 700, 1500, 2300)
    m.atex(22, 0, 2700, -950, 950, 0, 3700)
    m.ports.update(entree=(x0 + W / 2, 0, 3500), sortie=(3020, 0, 440), bavures=(800, 0, 0), asp=(x0 + 80, -340, 3750))
    return m


def detail_moule(cfg, d):
    """Segment de rouleau de 90 × 70 mm, avec ses alvéoles hémisphériques réelles et quelques billes."""
    p, dia = cfg["formation"]["presse"], cfg["produit"]["diametre_bille_mm"]
    R, pas = p["diametre_rouleau"] / 2, p["pas_alveoles"]
    m = Machine("detail_moule", "Détail du moule (segment de rouleau)", 4, role="Alvéoles hémisphériques à l'échelle réelle",
                specs={"Alvéole": f"demi-sphère Ø {dia:g} mm", "Pas": f"{pas:g} mm", "Paroi entre alvéoles": f"{pas - dia:.1f} mm"})
    m.fiche["prix_keur"] = (0, 0)
    nx, na = 10, 8
    ang = pas / R
    larg, demi = nx * pas, na * ang / 2
    sect = (cq.Workplane("YZ").moveTo(-(R - 25) * math.sin(demi), (R - 25) * math.cos(demi))
            .lineTo(-R * math.sin(demi), R * math.cos(demi)).threePointArc((0, R), (R * math.sin(demi), R * math.cos(demi)))
            .lineTo((R - 25) * math.sin(demi), (R - 25) * math.cos(demi)).threePointArc((0, R - 25), (-(R - 25) * math.sin(demi), (R - 25) * math.cos(demi)))
            .close().extrude(larg)).translate((0, 0, -R + 25)).val()
    outils = []
    for i in range(nx):
        for j in range(na):
            a = (j - (na - 1) / 2) * ang
            c = cq.Vector((i + .5) * pas, R * math.sin(a), R * math.cos(a) - R + 25)
            outils.append(cq.Solid.makeSphere(dia / 2, c, angleDegrees1=-90))
            if (i, j) in ((7, 2), (8, 4), (6, 5), (8, 1)):
                m.ajoute("Bille", cq.Solid.makeSphere(dia / 2 * .98, c, angleDegrees1=-90), "billes")
    m.ajoute("Segment de rouleau", sect.cut(*outils), "inox")
    for i, (x, y) in enumerate(((100, -12), (109, -3), (101, 6), (112, 12), (118, -9))):
        m.ajoute("Bille", cq.Solid.makeSphere(dia / 2, cq.Vector(x, y, dia / 2), angleDegrees1=-90), "billes")
    return m
