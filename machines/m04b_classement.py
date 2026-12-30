"""4b. Crible des billes mouillées sur plateforme, broyeur de recyclage dessous, et tambour d'arrondissage en option. Origine : bord gauche, axe y."""
import math
import cadquery as cq
from common.bilan import moteur, prix
from common.forme import Machine


def crible(cfg, d):
    dia, e, x, t = cfg["produit"]["diametre_bille_mm"], cfg["essai"], d["x"], cfg["tamis"]
    vol = x["sortie_formation"] * 1000 / d["dens_mouillee_kg_m3"]
    surf = vol / t["charge_humide_m3_h_m2"]
    L = 2300
    b = min(1100, max(600, math.ceil(surf / L * 1000 / 2 / 20) * 20))          # demi-largeur ; deux étages de grilles au besoin
    m = Machine("crible", "Crible des billes mouillées et broyeur de recyclage", 4, role="Garde les billes de 7 à 8 mm, renvoie les petites aux assiettes et broie les grosses", masse_kg=5200, kw=17.5, origine="Europe",
                prix_keur=prix(70, 170, surf / 7),
                specs={"Débit": f"{x['sortie_formation']:.1f} t/h de billes mouillées, soit {vol:.0f} m³/h", "Grilles": f"{dia + 1:g} mm puis {dia - 1:g} mm, à fils autonettoyants", "Surface d'une grille": f"{L * 2 * b / 1e6:.1f} m²",
                       "Bonnes": f"{d['n']['entree_secheur']:.1f} t/h, vers le sécheur", "Trop petites": f"{d['n']['petites']:.1f} t/h, vers les assiettes", "Trop grosses": f"{d['n']['grosses']:.1f} t/h, broyées puis renvoyées au mélangeur",
                       "Débits": f"calculés à {cfg['capacite']['nominale_t_h']:g} t/h de produit fini"})
    Z = 3000
    m.passerelle(0, 2800, -b - 750, b + 550, Z, "NSOE")
    m.echelle(500, -b - 830, 0, Z + 1100, vers="-y", crinoline=True)
    # caisse vibrante inclinée
    def pose(nom, x0, x1, y0, y1, z0, z1, c, env=False):
        s = cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).rotate((1300, 0, Z + 700), (1300, 1, Z + 700), 8).val()
        m.ajoute(nom, s, c)
        m.pieces[-1].env = env
    with m.mobile("caisse", (0, 0, 0), "z", 0, type="vibre", v=9):
        for y in (-b - 40, b):
            pose("Flanc de caisse", 150, 2500, y, y + 40, Z + 380, Z + 980, "capot", True)
        pose("Paroi arrière", 150, 190, -b, b, Z + 380, Z + 980, "etape", True)
        pose("Capot de crible", 150, 2500, -b - 40, b + 40, Z + 985, Z + 1005, "poly", True)
        for zz, nom in ((Z + 800, "Grille des grosses billes"), (Z + 560, "Grille des petites billes")):
            pose(nom, 190, 2490, -b, b, zz, zz + 10, "inox")
            for i in range(10):
                pose("Traverse de grille", 200 + i * 235, 230 + i * 235, -b, b, zz - 40, zz, "etape2")
        pose("Fond de caisse", 190, 2300, -b, b, Z + 380, Z + 395, "etape")
        pose("Billes sur la grille", 260, 2450, -b + 40, b - 40, Z + 811, Z + 835, "humide")
        for xx in (420, 2230):
            pose("Traverse de caisse", xx - 50, xx + 50, -b - 90, b + 90, Z + 430, Z + 520, "etape2")
    m.effet("couche", p=[250, 0, Z + 990], p1=[2430, 0, Z + 690], l=2 * b - 100, h=40, v=0.25, m="humide", saute=1)
    for xx in (420, 2230):
        for y in (-b - 170, b + 170):
            m.boite("Console de ressort", xx - 90, xx + 90, y - 90, y + 90, Z, Z + 200, "chassis")
            m.cyl("Ressort", (xx, y, Z + 200), "z", 58, 230, "sombre")
            for k in range(5):
                m.cyl("Spire de ressort", (xx, y, Z + 212 + k * 44), "z", 66, 16, "acier")
    for s in (-1, 1):
        m.moteur((1250, s * (b + 60), Z + 640), "y" if s > 0 else "-y", 1.5, "Moteur vibrant")
    m.boite("Manchette d'entrée", 350, 750, -280, 280, Z + 1200, Z + 1560, "acier")
    m.boite("Soufflet d'entrée", 370, 730, -260, 260, Z + 1080, Z + 1200, "noir")
    # goulottes : bonnes au centre droit, petites vers l'arrière, grosses vers le broyeur
    with m.enveloppe():
        m.tremie("Goulotte des bonnes billes", (2460, 2790, -b, b), Z + 560, (2350, 2650, -200, 200), 760, "inox")
        m.tremie("Trémie des petites billes", (260, 2250, -b, b), Z + 330, (500, 860, b - 60, b + 300), 1050, "etape2")
        m.boite("Goulotte des grosses billes", 2500, 2800, -b - 360, -b, Z + 420, Z + 980, "etape2")
        m.tremie("Descente des grosses billes", (2500, 2800, -b - 360, -b), Z + 420, (1650, 2050, -b - 160, -b + 240), 2250, "etape2")
    # broyeur de recyclage à deux rouleaux dentés
    yb = -b + 40
    with m.enveloppe():
        m.boite("Carter de broyeur de recyclage", 1450, 2250, yb - 420, yb + 420, 1550, 2250, "etape")
    for s in (-1, 1):
        with m.mobile(f"rouleau_dente{s}", (0, yb + s * 165, 1880), (s, 0, 0), 40):
            m.cyl("Rouleau denté", (1500, yb + s * 165, 1880), "x", 135, 700, "acier")
            for i in range(7):
                for k in range(8):
                    a = math.pi * k / 4 + i * .4
                    m.boite("Dent de broyeur", 1540 + i * 95, 1570 + i * 95, yb + s * 165 + 145 * math.cos(a) - 14, yb + s * 165 + 145 * math.cos(a) + 14, 1880 + 145 * math.sin(a) - 14, 1880 + 145 * math.sin(a) + 14, "sombre")
    m.chassis(1450, 2250, yb - 420, yb + 420, 0, 1550, 90)
    m.reducteur((1450, yb - 165, 1880), "-x", 200)
    m.moteur((1200, yb - 165, 1880), "-x", 11, "Moteur de broyeur")
    m.trappe((1850, yb - 420, 1900), "-y", 420, 380)
    m.tremie("Trémie de sortie du broyeur", (1500, 2200, yb - 360, yb + 360), 1550, (1700, 2000, yb - 130, yb + 130), 1000, "etape2")
    m.capteur("rotation", (1450, yb + 300, 1880), "-x")
    m.capteur("niveau", (680, b + 320, 1500), "y")
    m.capteur("humidite", (2500, -210, 1150), "-y")
    m.armoire(400, -b - 1300, larg=600)
    for y in (-b - 40, b + 40):
        f_ = "-y" if y < 0 else "y"
        for i in range(5):
            x = 330 + i * 420
            dz = (1300 - x) * math.tan(math.radians(8))
            with m.menu():
                m.boite("Raidisseur de caisse", x - 10, x + 10, min(y, y + (-34 if y < 0 else 34)), max(y, y + (-34 if y < 0 else 34)), Z + 420 + dz, Z + 950 + dz, "capot")
                m.boite("Grenouillère", x + 180, x + 215, min(y, y + (-26 if y < 0 else 26)), max(y, y + (-26 if y < 0 else 26)), Z + 880 + dz, Z + 1000 + dz, "inox")
            m.vis_hexa((x + 90, y, Z + 560 + dz), f_, 12)
            m.vis_hexa((x + 90, y, Z + 800 + dz), f_, 12)
    m.panneautage("-y", yb - 420, 1450, 2250, 1550, 2250, 2, 1, 44, 5, "etape2", 170)
    m.panneautage("x", 2250, yb - 420, yb + 420, 1550, 2250, 2, 1, 44, 5, "etape2", 170)
    m.collerette(350, 750, -280, 280, Z + 1560, -1)
    with m.menu():
        for k in range(4):
            m.boite("Pli de soufflet", 362, 738, -268, 268, Z + 1092 + k * 26, Z + 1100 + k * 26, "sombre")
    m.aru(2650, -b - 1150)
    m.cyl("Piquage d'aspiration", (1700, 0, Z + 1000), "z", 100, 320, "conduit")
    m.atex(22, 0, 2800, -b - 750, b + 550, 700, Z + 1900)
    m.ports.update(entree=(550, 0, Z + 1560), bonnes=(2500, 0, 760), petites=(680, b + 120, 1050), grosses=(1850, yb, 1000), asp=(1700, 0, Z + 1320))
    return m


def tambour_arrondisseur(cfg, d, z0=0):
    """Option : tambour court qui lisse les billes mouillées, posé au-dessus de l'entrée du sécheur. Origine : axe de sortie (à gauche), z = 0 au toit du sécheur."""
    R, L = 600, 2600
    m = Machine("tambour_arrondisseur", "Tambour d'arrondissage", 4, role="Lisse la surface des billes avant le séchage", masse_kg=1900, kw=5.9, origine="Europe", prix_keur=(35, 80),
                specs={"Tambour": f"Ø {2 * R / 1000:g} × {L / 1000:g} m, incliné de 2°", "Séjour": "environ 1 min", "Débit": f"{d['x']['entree_secheur']:.1f} t/h de billes mouillées", "Option": "formation.assiettes.tambour_arrondisseur"})
    z = R + 420
    with m.mobile("tambour", (0, 0, z), "x", 12):
        with m.enveloppe():
            m.anneau("Virole de tambour", (150, 0, z), "x", R, R - 10, L, "inox")
        for x in (500, 2200):
            m.anneau("Bandage", (150 + x, 0, z), "x", R + 45, R - 2, 90, "acier")
        for k in range(6):
            a = math.pi * k / 3
            m.boite("Releveur", 170, 130 + L, (R - 40) * math.cos(a) - 10, (R - 40) * math.cos(a) + 10, z + (R - 40) * math.sin(a) - 10, z + (R - 40) * math.sin(a) + 10, "inox")
    m.effet("tambour", p=[170, 0, z], p1=[130 + L, 0, z], R=R - 20, f=.14, tr=12, m="humide")
    for x in (700, 2395):
        for s in (-1, 1):
            m.cyl("Galet", (x - 50, s * 420, z - math.sqrt((R + 155) ** 2 - 420 ** 2)), "x", 105, 100, "sombre")
            m.boite("Palier de galet", x - 90, x + 90, s * 420 - 90, s * 420 + 90, 60, z - math.sqrt((R + 155) ** 2 - 420 ** 2) - 60, "chassis")
        m.boite("Traverse", x - 70, x + 70, -620, 620, 0, 60, "chassis")
    m.moteur((900, -520, 330), "x", 5.5)
    m.boite("Caisson d'entrée", 100 + L, 480 + L, -R, R, 380, z + R + 80, "capot")
    m.boite("Caisson de sortie", -220, 190, -R, R, 0, z + R + 60, "capot")
    m.transparent("Caisson")
    m.ports.update(entree=(290 + L, 0, z + R + 80), sortie=(0, 0, 0))
    if not z0:
        return m
    h = Machine(m.ident, m.nom, 4)
    h.fiche = m.fiche
    h.incorpore(m, 0, (0, 0, z0))
    h.ports = {k: (a, b, c + z0) for k, (a, b, c) in m.ports.items()}
    return h
