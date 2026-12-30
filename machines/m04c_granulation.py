"""4c. Presse à granuler à filière annulaire verticale (variante c). Origine : bord gauche, axe y."""
from common.forme import Machine


def construire(cfg, d, ports):
    """ports : mêmes raccords que l'extrudeuse, pour partager les convoyeurs et les sphéroniseurs."""
    p, dia = cfg["formation"]["c_granulation"], cfg["produit"]["diametre_bille_mm"]
    kw, f = p["puissance_kw"], p["facteur_humidite"]
    n = lambda v: f"{v:.1f}".replace(".", ",")
    m = Machine("granuleuse", "Presse à granuler à filière annulaire (variante c)", 4, role="Presse la farine à travers une filière annulaire et coupe les granulés courts", masse_kg=13200,
                kw=kw + 7.5, kw_absorbe=kw * .9 + 5, origine="Chine ou Europe", prix_keur=(60, 300),
                specs={"Filière": f"annulaire, trous de {dia:g} mm, granulés coupés à {dia:g} mm environ", "Débit annoncé": f"{n(p['debit_sec_t_h'])} t/h avec du bois à 10-12 % d'humidité",
                       "Débit retenu": f"{n(p['debit_sec_t_h'] * f)} t/h avec la farine à 18 %, soit {round((1 - f) * 100)} % de moins", "Moteur principal": f"{kw:g} kW",
                       "À valider": "essai avec la vraie farine : débit, tenue et arrondi des granulés"})
    (xi, _, ze), (xs, _, zs), (xa, ya, za) = ports["entree"], ports["sortie"], ports["asp"]
    m.boite("Bâti", 0, xi + 620, -560, 560, 100, 420, "chassis")
    for x in (60, xi - 300, xi + 500):
        for y in (-540, 440):
            m.boite("Pied", x, x + 100, y, y + 100, 0, 100, "noir")
    r, l = m.taille_moteur(kw)
    l = min(l, xi - 720)
    zm = 420 + r + 60
    m.boite("Chaise moteur", 60, 40 + l * .85, -r * .8, r * .8, 420, 420 + r * .45, "chassis")
    m.cyl("Moteur principal", (40, 0, zm), "x", r, l, "moteur")
    m.boite("Boîte à bornes", 40 + l * .35, 40 + l * .65, -170, 170, zm + r - 20, zm + r + 170, "sombre")
    m.boite("Carter d'accouplement", 40 + l, xi - 560, -230, 230, 480, zm + 240, "capot")
    m.boite("Réducteur à renvoi d'angle", xi - 560, xi + 560, -520, 520, 420, 1180, "etape2")
    m.cyl("Chambre de granulation", (xi, 0, 1180), "z", 600, 620)
    m.cyl("Couvercle de chambre", (xi, 0, 1800), "z", 640, 60, "capot")
    m.anneau("Filière annulaire", (xi, 0, 1330), "z", 612, 598, 330, "inox")
    m.boite("Porte de filière", xi - 260, xi + 260, -640, -590, 1260, 1740, "inox")
    m.cyl("Poignée", (xi + 190, -640, 1500), "-y", 22, 80, "noir")
    m.tremie("Trémie de gavage", (xi - 330, xi + 330, -430, 430), ze, (xi - 170, xi + 170, -170, 170), 2350)
    m.boite("Gaveur vertical", xi - 160, xi + 160, -160, 160, 1860, 2350, "etape2")
    m.moteur((xi - 160, 0, 2120), "-x", 5.5, "Moteur de gavage")
    m.boite("Couloir des granulés", xi + 560, xs + 200, -210, 210, 860, 1180, "acier")
    m.tremie("Goulotte de sortie", (xs - 200, xs + 200, -210, 210), 860, (xs - 100, xs + 100, -150, 150), zs, "etape2")
    m.boite("Radiateur d'huile", xi - 500, xi + 100, 600, 760, 450, 1000, "gris")
    m.cyl("Piquage d'aspiration", (xa, ya, za - 250), "z", 80, 250, "conduit")
    m.aru(xi - 700, -700)
    m.panneau_ex(xi, -440, ze - 300, c=220)
    m.atex(21, xi - 150, xi + 150, -150, 150, 1870, ze)
    m.atex(22, xi - 700, xi + 700, -700, 700, 1100, ze + 300)
    m.ports.update(ports)
    return m
