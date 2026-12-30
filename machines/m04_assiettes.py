"""4. Assiette granulatrice inclinée, avec son alimentation pesée. Origine : axe de l'assiette. Le bord bas est côté allée (-y)."""
import math
from cadquery import Solid, Vector
from common.bilan import prix
from common.forme import Machine

Z_AXE = 2950          # hauteur du centre du fond
Y_COLLECTE = -2420    # axe de la bande de collecte, sous le bord bas
Z_ENTREE = 6150


def construire(cfg, d):
    s, e, n = cfg["formation"]["assiettes"], cfg["essai"], d["n"]
    R, H, al, tr, nb = s["diametre"] / 2, s["rebord"], s["inclinaison"], s["vitesse_tr_min"], s["nombre"]
    m = Machine("assiette", "Assiette granulatrice", 4, role="Fait grossir les billes par roulement, avec l'eau et le liant pulvérisés", masse_kg=round(14500 * (R / 2250) ** 2, -2), kw=s["puissance_kw"] + 6.2,
                origine="Europe ou Chine", prix_keur=prix(90, 260, (R / 2250) ** 2),
                specs={"Assiette": f"Ø {2 * R / 1000:.1f} m, rebord {H} mm", "Inclinaison": f"{al:g}°, réglable de 45 à 55°", "Vitesse": f"{tr:g} tr/min, variable",
                       "Débit de sortie": f"{e['capacite_assiette_t_h']:g} t/h au maximum, {n['sortie_formation'] / nb:.1f} t/h à {cfg['capacite']['nominale_t_h']:g} t/h de produit", "Charge en billes": f"{d['charge_assiette_kg']:.0f} kg",
                       "Séjour": f"environ {d['sejour_assiette_min']:.0f} min", "Eau pulvérisée": f"{n['eau_assiettes'] * 1000 / nb:.0f} L/h, liant compris", "Classement à la sortie": f"{e['part_bonnes'] * 100:.0f} % bonnes, {e['part_petites'] * 100:.0f} % petites, {e['part_grosses'] * 100:.0f} % grosses",
                       "Moteur principal": f"{s['puissance_kw']:g} kW", "À confirmer": "tous les débits, par l'essai sur assiette"})
    # ---------- partie inclinée, dessinée à plat : z = axe de l'assiette, +y = haut de la pente ----------
    a = Machine("_a", "", 4)
    with a.mobile("assiette", (0, 0, 0), "z", tr):
        a.cyl("Fond d'assiette", (0, 0, 0), "z", R, 22, "acier")
        a.cyl("Revêtement anti-adhérent", (0, 0, 22), "z", R - 20, 6, "inox")
        a.anneau("Rebord d'assiette", (0, 0, 22), "z", R, R - 16, H, "acier")
        for z in (60, H * .5, H - 40):
            a.anneau("Cercle de rebord", (0, 0, z), "z", R + 45, R - 2, 34, "etape2")
        for k in range(24):
            t = 2 * math.pi * k / 24
            a.barre("Raidisseur de rebord", ((R + 18) * math.cos(t), (R + 18) * math.sin(t), 60), ((R + 18) * math.cos(t), (R + 18) * math.sin(t), H - 20), 14, 40, "etape2")
        for k in range(12):
            t = 2 * math.pi * (k + .5) / 12
            a.barre("Nervure de fond", (520 * math.cos(t), 520 * math.sin(t), -70), ((R - 60) * math.cos(t), (R - 60) * math.sin(t), -70), 22, 140, "etape2")
        a.anneau("Couronne dentée", (0, 0, -300), "z", 820, 700, 120, "sombre")
        for k in range(36):
            t = 2 * math.pi * k / 36
            a.cyl("Dent de couronne", (828 * math.cos(t), 828 * math.sin(t), -300), "z", 20, 120, "sombre")
        a.cyl("Moyeu", (0, 0, -300), "z", 480, 300, "etape2")
    a.cyl("Couronne d'orientation", (0, 0, -420), "z", 640, 120, "acier")
    a.boite("Platine d'entraînement", -1100, 1100, -900, 1050, -500, -420, "chassis")
    for x in (-900, 0, 900):
        a.boite("Nervure de platine", x - 20, x + 20, -880, 1030, -640, -500, "chassis")
    # pignon, réducteur et moteur derrière la platine
    with a.mobile("pignon", (0, 960, 0), (0, 0, -1), tr * 7):
        a.cyl("Pignon", (0, 960, -310), "z", 130, 140, "acier")
        for k in range(10):
            t = 2 * math.pi * k / 10
            a.cyl("Dent de pignon", (132 * math.cos(t), 960 + 132 * math.sin(t), -310), "z", 18, 140, "acier")
    with a.enveloppe():
        a.boite("Carter de pignon", -260, 260, 760, 1210, -420, -140, "capot")
    a.boite("Réducteur planétaire", -260, 260, 700, 1220, -860, -500, "sombre")
    for k in range(4):
        a.boite("Nervure de réducteur", -270, 270, 690, 1230, -830 + k * 80, -815 + k * 80, "sombre")
    r, l = a.taille_moteur(s["puissance_kw"])
    l = 780
    a.moteur((0, 960, -860), "-z", s["puissance_kw"])
    a.bride((0, 960, -872), "z", r * .9, 24, 8)
    # portique fixe des racleurs, au-dessus de l'assiette
    z = H + 260
    for x in (-R * .52, R * .52):
        a.boite("Poutre de portique", x - 60, x + 60, -R * .35, R + 330, z, z + 140, "chassis")
        a.boite("Montant de portique", x - 60, x + 60, R + 210, R + 330, -500, z, "chassis")
    a.boite("Traverse de portique", -R * .52, R * .52, R * .62, R * .62 + 110, z, z + 140, "chassis")
    a.boite("Traverse de portique", -R * .52, R * .52, -60, 50, z, z + 140, "chassis")
    a.boite("Traverse basse de portique", -R * .52, R * .52, R + 220, R + 320, -500, -400, "chassis")
    for i in range(5):                                        # racleurs de fond, en éventail dans la moitié haute
        x, y = -R * .50 + i * R * .25, R * (.62 if i % 2 else .02) + (0 if i % 2 else 0)
        a.boite("Tige de racleur", x - 22, x + 22, y + 20, y + 64, 60, z, "acier")
        a.barre("Lame de racleur", (x - 170, y - 50, 90), (x + 170, y + 90, 90), 14, 110, "inox")
        a.boite("Réglage de racleur", x - 45, x + 45, y, y + 84, z + 140, z + 200, "sombre")
    a.barre("Racleur de rebord", (R * .78, R * .52, 380), (R * .93, R * .22, 380), 14, H - 160, "inox")
    a.tube("Bras de racleur de rebord", (R * .52, R * .62, z + 40), (R * .84, R * .40, 700), 28, "acier")
    # rampes d'eau et de liant
    for (x0, y0), (x1, y1), nom, coul in (((-R * .72, R * .10), (-R * .05, R * .48), "Rampe d'eau", "eau"), ((-R * .40, -R * .30), (R * .32, R * .10), "Rampe de liant", "liant")):
        zz = H + 90
        a.tuyau(nom, [(x0, y0, zz), (x1, y1, zz)], 22, coul, False)
        a.tube("Suspente de rampe", ((x0 + x1) / 2, (y0 + y1) / 2, zz), ((x0 + x1) / 2, (y0 + y1) / 2, z + 20), 12, "acier")
        for i in range(5):
            t = (i + .5) / 5
            a.buse((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, zz - 40), (0, 0, -1), 42, H - 60)
    a.capteur("humidite", (R * .30, R * .60, H + 80), "z", "Capteur d'humidité infrarouge")
    lit = Solid.makeCylinder(R - 24, H * .30, Vector(0, 0, 29))
    b_ = Solid.makeBox(3 * R, 2 * R, H, Vector(-1.5 * R, -2 * R - R * .22, 0)).rotate(Vector(0, 0, 0), Vector(0, 0, 1), 28)
    a.ajoute("Lit de billes", lit.intersect(b_), "humide")
    a.effet("assiette", p=[0, 0, 28], n=[0, 0, 1], v=[0, 1, 0], R=R - 30, H=H, f=s["remplissage"], tr=tr, dia=cfg["produit"]["diametre_bille_mm"])
    with a.enveloppe():                                       # hotte de captage sur le haut de l'assiette
        a.boite("Hotte d'aspiration", -R * .45, R * .45, R * .70, R + 200, z + 150, z + 190, "etape")
        a.boite("Jupe de hotte", -R * .45, R * .45, R + 170, R + 200, H - 100, z + 150, "etape")
    with a.menu():                                            # visserie, cordons et câblage de la partie inclinée
        for k in range(48):
            t = 2 * math.pi * (k + .5) / 48
            a.cyl("Vis de revêtement", ((R - 90) * math.cos(t), (R - 90) * math.sin(t), 28), "z", 11, 4, "acier", n=6, plat=True)
        for k in range(24):
            t = 2 * math.pi * (k + .5) / 24
            a.cyl("Vis de couronne", (590 * math.cos(t), 590 * math.sin(t), -432), "-z", 13, 14, "acier", n=6, plat=True)
        for x in (-1080, 1080):
            a.boite("Raidisseur de platine", x - 14, x + 14, -900, 1050, -560, -420, "chassis")
        a.boite("Coffret de jonction", -1090, -900, 200, 460, -640, -510, "blanc")
    for q_ in a.pieces[-75:]:
        if q_.nom == "Vis de revêtement":
            q_.anim = "assiette"
    for x in (-1000, -500, 500, 1000):
        for y in (-820, 980):
            a.vis_hexa((x, y, -420), "z", 20)
    for x in (-R * .52, R * .52):
        a.gousset((x, R + 210, z), (0, -1, 0), (0, 0, -1), 260, 10)
        for y in (R * .62 + 55, -5):
            a.vis_hexa((x, y - 40, z + 140), "z", 16)
            a.vis_hexa((x, y + 40, z + 140), "z", 16)
    m.incorpore(a, al, (0, 0, Z_AXE))
    # ---------- parties fixes ----------
    c, sn = math.cos(math.radians(al)), math.sin(math.radians(al))
    W = lambda y, z: (y * c - z * sn, Z_AXE + y * sn + z * c)     # (y, z) incliné → (y, z) du hall
    for x in (-1000, 880):                                    # chaise : deux flasques, pivot et vérin de réglage
        y0, z0 = W(-780, -500)
        y1, z1 = W(900, -500)
        m.boite("Semelle de chaise", x - 60, x + 180, -300, 2350, 0, 40, "chassis")
        m.barre("Montant avant de chaise", (x + 60, y0 + 40, 40), (x + 60, y0 + 40, z0 + 60), 200, 200, "chassis")
        m.barre("Montant arrière de chaise", (x + 60, 2200, 40), (x + 60, y1 + 60, z1 - 60), 180, 180, "chassis")
        m.barre("Contreventement de chaise", (x + 60, y0 + 100, 500), (x + 60, 2120, 300), 90, 120, "chassis")
        m.cyl("Palier de pivot", (x - 20, y0 + 40, z0 + 60), "x", 120, 160, "sombre")
        for y in (-200, 1000, 2250):
            for dx in (-30, 150):
                m.cyl("Cheville d'ancrage", (x + dx, y, 40), "z", 16, 40, "acier")
    y1, z1 = W(300, -640)
    m.tube("Vérin d'inclinaison", (0, 2150, 300), (0, y1, z1), 62, "gris")
    m.tube("Tige de vérin", (0, (2150 + y1) / 2, (300 + z1) / 2), (0, y1, z1), 34, "inox")
    m.boite("Pied de vérin", -140, 140, 2020, 2280, 40, 330, "chassis")
    # goulotte de déversement sous le bord bas
    yl, zl = W(-R, H)
    with m.enveloppe():
        m.tremie("Goulotte de déversement", (-1250, 1250, Y_COLLECTE - 330, yl + 330), zl - 60, (-420, 420, Y_COLLECTE - 170, Y_COLLECTE + 170), 800, "inox", ouverte=True)
    m.boite("Pied de goulotte", -1290, -1230, Y_COLLECTE - 330, Y_COLLECTE - 270, 0, zl - 60, "chassis")
    m.boite("Pied de goulotte", 1230, 1290, Y_COLLECTE - 330, Y_COLLECTE - 270, 0, zl - 60, "chassis")
    m.effet("chute", p=[0, yl - 40, zl], p1=[0, Y_COLLECTE, 640], l=1300, m="humide")
    # alimentation pesée : trémie sur pesons, bande doseuse, goulotte vers l'assiette
    m.tremie("Trémie d'alimentation pesée", (-520, 520, -420, 420), Z_ENTREE, (-330, 330, -230, 230), 5640, "etape")
    m.boite("Rehausse de trémie", -520, 520, -420, 420, Z_ENTREE, Z_ENTREE + 60, "etape2")
    for x in (-620, 540):
        for y in (-460, 380):
            m.boite("Suspente de doseur", x, x + 80, y, y + 80, 5300, 9600 if cfg["hall"]["hauteur"] >= 10000 else cfg["hall"]["hauteur"] - 400, "chassis")
    m.boite("Cadre de doseur", -620, 620, -460, 460, 5880, 5960, "chassis")
    for x in (-560, 560):
        m.capteur("pesage", (x, -460, 5920), "-y")
    m.boite("Châssis de bande doseuse", -700, 700, -330, -290, 5360, 5620, "etape2")
    m.boite("Châssis de bande doseuse", -700, 700, 290, 330, 5360, 5620, "etape2")
    with m.defile("bande_doseuse", (1, 0, 0), .12):
        m.boite("Bande doseuse", -640, 640, -270, 270, 5590, 5600, "bande")
    for x in (-640, 640):
        with m.mobile(f"rouleau{x}", (x, 0, 5500), "y", 20):
            m.cyl("Rouleau de bande", (x, -280, 5500), "y", 88, 560, "acier")
    m.boite("Couche de mélange", -620, 640, -210, 210, 5601, 5650, "humide")
    m.moteur((-640, 330, 5500), "y", 1.1, "Motoréducteur de bande doseuse")
    m.capteur("presence", (300, -330, 5560), "-y")
    ys, zs = W(R * .22, H * .75)
    with m.enveloppe():
        m.tremie("Goulotte d'alimentation", (560, 900, -260, 260), 5480, (380, 720, ys - 170, ys + 170), zs, "acier", ouverte=True)
        m.boite("Tête de goulotte", 560, 900, -300, 300, 5480, 5760, "acier")
    m.effet("chute", p=[730, 0, 5560], p1=[550, ys, zs - 300], l=260, m="humide")
    # tuyauteries, accès, commande
    yh, zh = W(R + 260, H + 330)
    m.tuyau("Arrivée d'eau", [(-1500, 2650, 4700), (-1500, 2650, 5150), (-1500, 700, 5150)], 22, "eau", False)
    m.tuyau("Arrivée de liant", [(-1320, 2650, 4700), (-1320, 2650, 5000), (-1320, 300, 5000)], 22, "liant", False)
    m.tube("Flexible de rampe d'eau", (-1500, 700, 5150), (-900, W(R * .3, H + 90)[0], W(R * .3, H + 90)[1]), 14, "noir")
    m.tube("Flexible de rampe de liant", (-1320, 300, 5000), (-100, W(-R * .1, H + 90)[0], W(-R * .1, H + 90)[1]), 14, "noir")
    m.cyl("Piquage d'aspiration", (0, yh, zh - 100), "z", 110, 400, "conduit")
    m.passerelle(-900, 900, 2420, 3020, 2000, "NO", pieds=True)
    m.echelle(1010, 2720, 0, 3000, vers="x", crinoline=False)
    m.armoire(1500, -3020, larg=560, h=1700)
    m.aru(-1750, -2900)
    # chaise : goussets, échelle graduée d'inclinaison, groupe hydraulique, supports de goulotte, câblage
    for x in (-1000, 880):
        with m.menu():
            for y in (-300, 700, 1700):
                m.boite("Raidisseur de semelle", x - 62, x + 182, y + 60, y + 72, 40, 130, "chassis")
        m.gousset((x + 60, 2110, 40), (0, -1, 0), (0, 0, 1), 260, 12)
        m.gousset((x + 60, W(-780, -500)[0] + 140, 40), (0, 1, 0), (0, 0, 1), 260, 12)
    with m.menu():
        for k in range(9):
            t = math.radians(40 + k * 2.5)
            m.barre("Graduation d'inclinaison", (1070, -620 * math.cos(t) * .6, Z_AXE - 900 + 300 * math.sin(t)), (1070, -680 * math.cos(t) * .6, Z_AXE - 900 + 330 * math.sin(t)), 4, 5, "noir")
    m.flexible("Flexible hydraulique", [(60, 2150, 420), (260, 2260, 700), (200, 2050, 1250), (40, (2150 + y1) / 2, (300 + z1) / 2)], 13)
    m.flexible("Câble de moteur principal", [(-300, W(960, -1150)[0], W(960, -1150)[1]), (-700, 2300, 1300), (-900, 2300, 500), (-930, 2260, 60)], 16)
    for x in (-1250, 1250):
        with m.menu():
            m.boite("Rive de goulotte", x - 14, x + 14, Y_COLLECTE - 330, yl + 330, zl - 70, zl - 50, "inox")
    m.rang_vis((-1200, Y_COLLECTE - 338, zl - 75), (1200, Y_COLLECTE - 338, zl - 75), "-y", 240, 10)
    m.atex(22, -R, R, -2300, 1700, 1200, 5200)
    m.ports.update(entree=(0, 0, Z_ENTREE + 60), sortie=(0, Y_COLLECTE, 800), asp=(0, yh, zh + 300), eau=(-1500, 2650, 4700), liant=(-1320, 2650, 4700))
    return m
