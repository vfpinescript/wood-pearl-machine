"""4b. Extrudeuse à filière, puis sphéroniseurs à disque tournant. Origine : bord gauche, axe y."""
import math
from common.forme import Machine


def extrudeuse(cfg, d):
    p, dia = cfg["formation"]["b_extrusion"], cfg["produit"]["diametre_bille_mm"]
    kw = d["kw_extrudeuse"]
    m = Machine("extrudeuse", "Extrudeuse à filière (variante b)", 4, role="Pousse la pâte humide à travers une filière et la coupe", masse_kg=3800,
                kw=kw + 7, kw_absorbe=d["b"]["formation"] * p["energie_kwh_t"] / p["nombre_extrudeuses"] + 4, origine="Chine ou Europe", prix_keur=(60, 180),
                specs={"Filière": f"trous de {dia:g} mm", "Débit": f"{d['b']['formation'] / p['nombre_extrudeuses']:.1f} t/h de pâte", "Moteur principal": f"{kw:g} kW",
                       "Attention": f"demande une pâte à {p['humidite_pate'] * 100:.0f} % d'humidité, donc une réhumidification"})
    m.boite("Bâti", 0, 2700, -450, 450, 120, 700, "chassis")
    for x in (80, 1300, 2540):
        for y in (-380, 300):
            m.boite("Pied", x, x + 80, y, y + 80, 0, 120, "noir")
    r, l = m.taille_moteur(kw)
    m.boite("Chaise moteur", 40, 40 + l * .85, -260, 260, 700, 1150 - r + 30, "chassis")
    m.moteur((60 + l, 0, 1150), "-x", kw)
    xg = 60 + l
    m.boite("Carter d'accouplement", xg, xg + 130, -200, 200, 900, 1400, "capot")
    m.boite("Réducteur", xg + 130, xg + 500, -330, 330, 700, 1550, "sombre")
    xb = xg + 500
    m.cyl("Fourreau d'extrusion", (xb, 0, 1150), "x", 240, 1000)
    for i in range(4):
        m.cyl("Bride de fourreau", (xb + 20 + i * 310, 0, 1150), "x", 285, 40, "etape2")
    m.boite("Support de fourreau", xb + 150, xb + 850, -180, 180, 700, 950, "chassis")
    xi = xb + 250
    m.tremie("Trémie de gavage", (xi - 330, xi + 330, -430, 430), 3000, (xi - 160, xi + 160, -160, 160), 2200)
    m.boite("Gaveur vertical", xi - 150, xi + 150, -150, 150, 1350, 2200, "etape2")
    m.moteur((xi - 150, 0, 2000), "-x", 5.5, "Moteur de gavage")
    xf = xb + 1000
    m.cyl("Porte-filière", (xf, 0, 1150), "x", 330, 110, "sombre")
    m.cyl("Filière", (xf + 110, 0, 1150), "x", 280, 25, "inox")
    for k, rr in enumerate((70, 130, 190, 240)):
        for i in range(8 * (k + 1)):
            a = 2 * math.pi * i / (8 * (k + 1))
            m.cyl("Trou de filière", (xf + 134, rr * math.cos(a), 1150 + rr * math.sin(a)), "x", dia * 1.0, 3, "noir")
    m.boite("Capot de coupe", xf + 110, xf + 420, -370, 370, 760, 1530, "poly")
    m.cyl("Arbre de coupe", (xf + 150, 0, 1150), "x", 30, 280, "acier")
    m.moteur((xf + 425, 0, 1150), "x", 1.5, "Moteur de coupe")
    m.tremie("Goulotte de sortie", (xf + 120, xf + 420, -300, 300), 760, (xf + 170, xf + 370, -150, 150), 480, "etape2")
    m.cyl("Piquage d'aspiration", (xi + 200, -300, 3000), "z", 80, 250, "conduit")
    m.aru(1200, -560)
    m.panneau_ex(xi, -440, 2700, c=220)
    m.atex(22, xi - 500, xi + 500, -600, 600, 2100, 3300)
    m.ports.update(entree=(xi, 0, 3000), sortie=(xf + 270, 0, 480), asp=(xi + 200, -300, 3250))
    return m


def spheroniseurs(cfg, d):
    """Groupe de sphéroniseurs, sur deux colonnes, avec convoyeur de collecte central."""
    p = cfg["formation"]["b_extrusion"]
    n, D = d["nb_spheroniseurs"], p["diametre_disque"]
    m = Machine("spheroniseurs", f"Groupe de {n} sphéroniseurs (variantes b et c)", 4, role="Arrondit la pâte ou les granulés sur un disque strié tournant",
                masse_kg=950 * n + 900, kw=11.0 * n + 3, kw_absorbe=6.5 * n + 2, origine="Chine ou Europe", prix_keur=(25 * n, 60 * n),
                specs={"Disques": f"{n} × Ø {D} mm", "Capacité": f"{d['capacite_spheroniseur']:.1f} t/h par disque (hypothèse)",
                       "Cycle": f"{p['charge_kg']} kg en {p['cycle_min']} min", "À valider": "débit et arrondi sur du bois : aucune référence trouvée"})
    nl = math.ceil(n / 2)
    pasy = D + 380
    prof = nl * pasy
    r = D / 2
    xc = (r + 130, 3 * r + 130 + 420)
    for k in range(n):
        x, y = xc[k % 2], (k // 2 - (nl - 1) / 2) * pasy
        m.boite("Socle de sphéroniseur", x - r * .8, x + r * .8, y - r * .8, y + r * .8, 0, 750, "etape2")
        m.anneau("Cuve de sphéronisation", (x, y, 850), "z", r + 25, r, 480)
        m.cyl("Fond de cuve", (x, y, 750), "z", r + 25, 100)
        m.cyl("Disque strié tournant", (x, y, 860), "z", r - 6, 40, "inox")
        for i in range(-4, 5):
            c = i * r / 5
            w = math.sqrt((r - 20) ** 2 - c * c)
            m.boite("Strie", x - w, x + w, y + c - 5, y + c + 5, 900, 910, "sombre")
            m.boite("Strie", x + c - 5, x + c + 5, y - w, y + w, 900, 910, "sombre")
        m.anneau("Billes en rotation", (x, y, 905), "z", r - 8, r * .55, 90, "billes")
        m.boite("Trappe du moteur 11 kW", x - 250, x + 250, y - r * .8 - 20, y - r * .8, 150, 600, "sombre")
        s = 1 if x < xc[1] else -1
        m.boite("Vanne de vidange", x + s * r, x + s * (r + 190), y - 140, y + 140, 600, 950, "acier")
        m.boite("Goulotte de charge", x - 110, x + 110, y - 110, y + 110, 1500, 1960, "acier")
        m.boite("Grille de protection", x - r, x + r, y - r, y + r, 1335, 1350, "poly")
    xm = (xc[0] + xc[1]) / 2
    y0, y1 = -prof / 2 + 100, prof / 2 - 100
    m.boite("Bande de collecte", xm - 170, xm + 170, y0, y1, 330, 380, "bande")
    for s in (-1, 1):
        m.boite("Joue de collecte", xm + s * 170, xm + s * 195, y0, y1, 280, 480, "acier")
    m.boite("Bande de répartition", xc[0] - 180, xc[1] + 180, -170, 170, 2150, 2200, "bande")
    for x in xc:
        m.boite("Bande de répartition", x - 160, x + 160, y0 + 200, y1 - 200, 1990, 2040, "bande")
        for s in (-1, 1):
            m.boite("Joue de répartition", x + s * 160, x + s * 185, y0 + 200, y1 - 200, 1960, 2140, "etape")
    for y in (y0, y1 - 80):
        for x in (0, xc[1] + r + 60):
            m.boite("Portique", x, x + 80, y, y + 80, 0, 2140, "chassis")
        m.boite("Traverse de portique", 0, xc[1] + r + 140, y, y + 80, 2140, 2220, "chassis")
    m.boite("Capot de répartition", xc[0] - 200, xc[1] + 200, -200, 200, 2200, 2420, "etape2")
    m.boite("Bande de sortie", xm, xc[1] + r + 330, -160, 160, 200, 250, "bande")
    m.moteur((xm, y0, 355), "-y", 1.5, "Moteur de collecte")
    m.armoire(xc[1] - 300, y0 - 500)
    m.ports.update(entree=(xc[0] - 60, 0, 2420), sortie=(xc[1] + r + 250, 0, 250))
    return m
