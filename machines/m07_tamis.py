"""7. Tamis final des billes sèches, sur plateforme, avec retour pneumatique des fines. Origine : bord gauche, axe y."""
import math
import cadquery as cq
from common.bilan import prix
from common.forme import Machine


def construire(cfg, d):
    dia, t, rho = cfg["produit"]["diametre_bille_mm"], cfg["tamis"], cfg["essai"]["densite_vrac_kg_l"]
    vol = t["capacite_t_h"] / rho
    surf = vol / t["charge_m3_h_m2"]
    b = min(1100, max(600, math.ceil(math.sqrt(surf / 1.55) * 1000 / 2 / 20) * 20))
    L = max(2300, math.ceil(surf / (2 * b) * 1e6 / 100) * 100)
    if L > 3700:
        raise ValueError("Tamis final trop grand pour sa plateforme : réduire tamis.capacite_t_h ou prévoir deux tamis")
    m = Machine("tamis", "Tamis vibrant final", 7, role="Sépare les billes sèches conformes des fines et des amas", masse_kg=round(1600 + 170 * surf, -2), kw=11.0, origine="Europe ou Chine", prix_keur=prix(35, 90, surf / 5),
                specs={"Débit": f"{t['capacite_t_h']:g} t/h au maximum, soit {vol:.0f} m³/h", "Surface d'une grille": f"{L * 2 * b / 1e6:.1f} m²", "Grilles": f"{dia + 1.5:g} mm puis {dia - 1.5:g} mm",
                       "Fines renvoyées": f"{d['n']['fines'] * 1000:.0f} kg/h vers le mélangeur (hypothèse {cfg['procede']['fines_tamis_final'] * 100:.0f} %)", "Retour": "transport pneumatique, 7,5 kW"})
    Z, X = 2950, L + 650
    P = max(1300, b + 420)
    m.passerelle(0, X, -P, P, Z, "NSOE")
    m.escalier(X - 850, P, P + 750, Z)
    m.boite("Palier d'escalier", X - 850, X, P, P + 750, Z - 40, Z, "caillebotis")
    m.boite("Pied de palier", X - 80, X, P + 670, P + 750, 0, Z - 40, "chassis")
    m.garde_corps([(X - 850, P + 730), (X - 20, P + 730), (X - 20, P)], Z)
    def pose(nom, x0, x1, y0, y1, z0, z1, c, env=False):
        s = cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).rotate((L / 2, 0, Z + 600), (L / 2, 1, Z + 600), 4).val()
        m.ajoute(nom, s, c)
        m.pieces[-1].env = env
    xb = 200 + L
    with m.mobile("caisse", (0, 0, 0), "z", 0, type="vibre", v=9):
        pose("Fond de caisse", 200, xb, -b, b, Z + 330, Z + 370, "etape")
        for y in (-b - 40, b):
            pose("Flanc de caisse", 200, xb, y, y + 40, Z + 370, Z + 850, "capot", True)
        pose("Paroi arrière", 200, 240, -b, b, Z + 370, Z + 850, "etape", True)
        pose("Grille des fines", 240, xb, -b, b, Z + 540, Z + 552, "inox")
        pose("Grille des amas", 240, xb - 150, -b, b, Z + 720, Z + 732, "inox")
        for i in range(int(L / 260)):
            pose("Traverse de grille", 260 + i * 260, 290 + i * 260, -b, b, Z + 690, Z + 720, "etape2")
            pose("Traverse de grille", 260 + i * 260, 290 + i * 260, -b, b, Z + 510, Z + 540, "etape2")
        pose("Billes sur la grille", 320, xb - 180, -b + 40, b - 40, Z + 733, Z + 758, "billes")
        pose("Capot souple", 200, xb - 150, -b - 40, b + 40, Z + 850, Z + 890, "poly", True)
    m.effet("couche", p=[330, 0, Z + 790], p1=[xb - 180, 0, Z + 600], l=2 * b - 100, h=40, v=0.25, m="billes", saute=1)
    for x in (450, L - 100):
        for y in (-b - 170, b + 170):
            m.boite("Console de ressort", x - 90, x + 90, y - 90, y + 90, Z, Z + 180, "chassis")
            m.cyl("Ressort", (x, y, Z + 180), "z", 55, 230, "sombre")
            for k in range(5):
                m.cyl("Spire de ressort", (x, y, Z + 192 + k * 44), "z", 63, 16, "acier")
        m.boite("Traverse de caisse", x - 50, x + 50, -b - 230, b + 230, Z + 410, Z + 450, "etape2")
    for s in (-1, 1):
        m.moteur((L / 2, s * (b + 60), Z + 620), "y" if s > 0 else "-y", 1.1, "Moteur vibrant")
    m.boite("Manchette d'entrée", 480, 880, -300, 300, Z + 960, Z + 1250, "acier")
    m.boite("Soufflet d'entrée", 500, 860, -280, 280, Z + 890, Z + 960, "noir")
    m.boite("Bec des billes", xb - 10, xb + 450, -250, 250, Z + 230, Z + 340, "acier")
    # fines : trémie sous la caisse, vanne rotative, éjecteur
    xf = max(1400, L - 1500)                                  # fente longue : les parois restent à plus de 55°
    m.tremie("Trémie des fines", (500, L - 400, -b + 140, b - 140), Z - 170, (1000, xf, -150, 150), 1150, "etape2")
    m.boite("Manchette des fines", 700, L - 600, -400, 400, Z - 170, Z + 320, "etape2")
    m.vanne_rotative((1000, 0, 1000), "x", 150, xf - 1000, 0.75)
    m.boite("Éjecteur pneumatique", 1080, 1320, -160, 160, 650, 860, "acier")
    m.boite("Surpresseur de retour des fines", 150, 750, -500, 100, 0, 700, "gris")
    m.trappe((450, -500, 360), "-y", 380, 380, "Capot de surpresseur", "gris")
    m.conduit("Conduit d'air", [(750, -100, 750), (900, 0, 750), (1080, 0, 750)], 60)
    m.boite("Goulotte des amas", xb - 100, xb + 150, -b - 260, -b - 40, 900, Z + 500, "etape2")
    m.boite("Bac à amas", xb - 350, xb + 300, -b - 420, -b + 60, 0, 850, "gris")
    m.cyl("Piquage d'aspiration", (L * .7, 0, Z + 860), "z", 110, 300, "conduit")
    m.registre((L * .7, 0, Z + 1060), "z", 110)
    m.capteur("niveau", (1600, -b + 160, Z - 400), "-y")
    m.capteur("rotation", (1200, 0, 850), "-y")
    m.capteur("temperature", (xb + 200, -250, Z + 290), "-y")
    m.armoire(X - 900, -P - 350, larg=500, h=1600) if P < 1500 else m.aru(400, -P - 150)
    m.aru(X - 100, -P - 150)
    m.panneau_ex(1450, -P - 5, Z + 480, c=300)
    for y in (-b - 40, b + 40):                                   # raidisseurs, grenouillères et vis de caisse
        f_ = "-y" if y < 0 else "y"
        for i in range(int(L / 420)):
            x = 330 + i * 420
            dz = (L / 2 - x) * math.tan(math.radians(4))
            with m.menu():
                m.boite("Raidisseur de caisse", x - 10, x + 10, min(y, y + (-34 if y < 0 else 34)), max(y, y + (-34 if y < 0 else 34)), Z + 400 + dz, Z + 830 + dz, "capot")
                m.boite("Grenouillère", x + 180, x + 215, min(y, y + (-26 if y < 0 else 26)), max(y, y + (-26 if y < 0 else 26)), Z + 760 + dz, Z + 880 + dz, "inox")
            m.vis_hexa((x + 90, y, Z + 545 + dz), f_, 12)
            m.vis_hexa((x + 90, y, Z + 725 + dz), f_, 12)
    m.collerette(480, 880, -300, 300, Z + 1250, -1)
    m.collerette(700, L - 600, -400, 400, Z - 170, 1)
    with m.menu():
        for k in range(3):
            m.boite("Pli de soufflet", 492, 868, -288, 288, Z + 898 + k * 21, Z + 906 + k * 21, "sombre")
    m.atex(21, 200, xb, -b, b, Z + 330, Z + 1000)
    m.atex(22, 0, X, -P, P, 600, Z + 1900)
    m.ports.update(entree=(680, 0, Z + 1250), sortie=(xb + 400, 0, Z + 260), fines=(1320, 0, 755), asp=(L * .7, 0, Z + 1160))
    return m
