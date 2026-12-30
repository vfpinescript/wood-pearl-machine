"""7. Tamis vibrant à deux étages, sur plateforme, avec retour pneumatique des fines. Origine : bord gauche, axe y."""
import math
import cadquery as cq
from common.forme import Machine


def construire(cfg, d):
    dia, t = cfg["produit"]["diametre_bille_mm"], cfg["tamis"]
    surf = t["capacite_t_h"] / t["charge_t_h_m2"]          # surface utile d'une grille, 2,21 m de long
    b = max(500, math.ceil((surf / 2.21 / 2 * 1000 + 40) / 20) * 20)     # demi-largeur de la caisse
    if b > 940:
        raise ValueError("Tamis trop large pour sa plateforme : réduire tamis.capacite_t_h ou prévoir deux tamis")
    m = Machine("tamis", "Tamis vibrant", 7, role="Sépare les billes conformes des fines et des amas", masse_kg=2700, kw=9.0, origine="Chine ou Europe",
                prix_keur=(25, 65), specs={"Débit": f"{t['capacite_t_h']:g} t/h au maximum, {d['a']['sortie_secheur']:.1f} t/h nécessaires", "Surface d'une grille": f"{2.21 * (2 * b - 80) / 1000:.1f} m²", "Grilles": f"{dia + 1.5:g} mm puis {dia - 1.5:g} mm",
                                          "Fines renvoyées": f"{d['a']['fines'] * 1000:.0f} kg/h vers le mélangeur (hypothèse {cfg['procede']['fines_tamis'] * 100:.0f} %)",
                                          "Retour": "transport pneumatique, 7,5 kW"})
    Z = 2300
    m.passerelle(0, 2900, -1300, 1300, Z, "NSOE", z_sol=0)
    m.escalier(2050, 1300, 2050, Z)
    m.boite("Palier d'escalier", 2050, 2900, 1300, 2050, Z - 40, Z, "caillebotis")
    m.boite("Pied de palier", 2820, 2900, 1970, 2050, 0, Z - 40, "chassis")
    m.garde_corps([(2050, 2030), (2880, 2030), (2880, 1300)], Z)
    # caisse inclinée de 4°
    def pose(nom, x0, x1, y0, y1, z0, z1, c):
        s = cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0)).rotate((1400, 0, Z + 600), (1400, 1, Z + 600), 4).val()
        m.ajoute(nom, s, c)
    pose("Fond de caisse", 300, 2550, -b, b, Z + 330, Z + 370, "etape")
    for y in (-b, b - 40):
        pose("Flanc de caisse", 300, 2550, y, y + 40, Z + 370, Z + 850, "capot")
    pose("Paroi arrière", 300, 340, -b + 40, b - 40, Z + 370, Z + 850, "etape")
    pose("Grille des fines", 340, 2550, -b + 40, b - 40, Z + 540, Z + 552, "inox")
    pose("Grille des amas", 340, 2400, -b + 40, b - 40, Z + 720, Z + 732, "inox")
    pose("Billes sur la grille", 420, 2380, -b + 60, b - 60, Z + 733, Z + 760, "billes")
    pose("Capot souple", 300, 2400, -b, b, Z + 850, Z + 890, "poly")
    for x in (480, 2250):
        for y in (-b - 100, b + 100):
            m.boite("Console de ressort", x - 90, x + 90, y - 90, y + 90, Z, Z + 180, "chassis")
            m.cyl("Ressort", (x, y, Z + 180), "z", 55, 230, "sombre")
            m.boite("Appui de ressort", x - 80, x + 80, min(y, y * (b - 12) / (b + 100)), max(y, y * (b - 12) / (b + 100)), Z + 400, Z + 450, "etape2")
    for s in (-1, 1):
        m.moteur((1300, s * b, Z + 620), "y" if s > 0 else "-y", 0.75, "Moteur vibrant")
    m.boite("Manchette d'entrée", 480, 880, -300, 300, Z + 960, Z + 1250, "acier")
    m.boite("Bec des billes", 2540, 3000, -250, 250, Z + 270, Z + 380, "acier")
    # fines : trémie sous la caisse, vanne rotative, éjecteur
    m.tremie("Trémie des fines", (500, 1900, -560, 560), Z - 170, (1050, 1350, -150, 150), 1150, "etape2")
    m.boite("Manchette des fines", 700, 1700, -400, 400, Z - 170, Z + 320, "etape2")
    m.cyl("Vanne rotative", (1000, 0, 1000), "x", 150, 400, "sombre")
    m.moteur((1400, 0, 1000), "x", 0.75, "Moteur de vanne")
    m.boite("Éjecteur pneumatique", 1080, 1320, -160, 160, 650, 860, "acier")
    m.boite("Surpresseur de retour des fines", 150, 750, -500, 100, 0, 700, "gris")
    m.conduit("Conduit d'air", [(750, -100, 750), (900, 0, 750), (1080, 0, 750)], 60)
    m.boite("Goulotte des amas", 2450, 2700, -b - 260, -b - 20, 900, Z + 560, "etape2")
    m.boite("Bac à amas", 2150, 2800, -1250, -700, 0, 850, "gris")
    m.cyl("Piquage d'aspiration", (1800, 0, Z + 860), "z", 100, 300, "conduit")
    m.panneau_ex(1450, -1300, Z + 480, c=300)
    m.aru(2800, -1450)
    m.atex(21, 300, 2550, -b, b, Z + 330, Z + 1000)
    m.atex(22, 0, 2900, -1300, 1300, 600, Z + 1900)
    m.ports.update(entree=(680, 0, Z + 1250), sortie=(2950, 0, Z + 300), fines=(1320, 0, 755), asp=(1800, 0, Z + 1160))
    return m
