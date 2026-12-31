"""5b. Chaleur : centrale d'air avec récupération, chaudière biomasse, silo de chutes de bois, et réserve pour une chaudière plus grosse. Tout est dehors."""
import math
import cadquery as cq
from cadquery import Solid, Vector
from common.bilan import chaleur_billes, kwh_par_kg, prix, sechage
from common.forme import Machine


def _kw(v):
    return f"{v / 1000:.2f} MW"


def centrale_air(cfg, d):
    """Air neuf → filtre → échangeur → mélange avec l'air recirculé → batteries → ventilateurs. Origine : bord gauche, face vers le hall à y = 0, machine vers +y."""
    s, a = cfg["secheur"], sechage(cfg, d["a"])
    kwv = d["kw_ventil_secheur"]
    L, P, H = 10500, 2900, 3300
    g = d["gaines"]
    XD, XH, XR, XC, YC = 8900, 3450, 5050, 1900, 2050          # départ, air humide, air recirculé, cheminée
    m = Machine("centrale_air", "Centrale d'air et récupération de chaleur", 5, role="Préchauffe l'air neuf avec l'air humide du sécheur, puis le chauffe avec la cogénération et la chaudière", masse_kg=14500, kw=4 * kwv, kw_absorbe=4 * kwv * .8,
                origine="Europe", prix_keur=prix(220, 480, a["air_m3_h"] / 209000),
                specs={"Air soufflé": f"{a['air_m3_h']:.0f} m³/h à {cfg['cogeneration']['temperature_air']} °C", "Air neuf": f"{a['air_neuf_m3_h']:.0f} m³/h", "Air recirculé": f"{s['part_recirculee'] * 100:.0f} %",
                       "Préchauffage": f"eau chaude des billes, {chaleur_billes(cfg, d['n'])[0]:.0f} kW à {cfg['capacite']['nominale_t_h']:g} t/h", "Échangeur": f"air-air, à plaques, efficacité {s['efficacite_echangeur'] * 100:.0f} %, lavable", "Chaleur par kg d'eau": f"{kwh_par_kg(cfg, True):.2f} kWh, contre {kwh_par_kg(cfg, False):.2f} sans récupération",
                       "Batterie 1": f"cogénération, {_kw(cfg['cogeneration']['puissance_mw'] * 1000)}", "Batterie 2": f"chaudière, {_kw(d['chaudiere_kw'])}", "À surveiller": "condensation et poussière collante dans l'échangeur"})
    m.boite("Dalle de centrale", -400, L + 400, -200, P + 500, -60, 60, "beton")
    m.boite("Châssis de centrale", 0, L, 0, P, 60, 260, "chassis")
    sections = (("Filtres d'air neuf", 0, 1500), ("Échangeur de récupération", 1500, 4300), ("Chambre de mélange", 4300, 5400), ("Batteries de chauffage", 5400, 7400), ("Ventilateurs de soufflage", 7400, L))
    with m.enveloppe():
        for i, (nom, x0, x1) in enumerate(sections):
            m.boite("Panneau isolé, façade", x0 + 20, x1 - 20, -50, 0, 260, H, "etape")
            m.boite("Panneau isolé, arrière", x0 + 20, x1 - 20, P, P + 50, 260, H, "etape")
            m.boite("Panneau isolé, toit", x0 + 20, x1 - 20, -50, P + 50, H, H + 60, "capot")
        m.boite("Panneau isolé, extrémité", L, L + 50, -50, P + 50, 260, H, "etape")
    for _, x0, x1 in sections:
        for x in (x0, x1 - 40):
            for y in (-60, P):
                m.boite("Montant de centrale", x, x + 40, y, y + 60, 260, H + 60, "etape2")
    for i, (nom, x0, x1) in enumerate(sections):
        m.trappe(((x0 + x1) / 2, P + 50, 1400), "y", min(700, x1 - x0 - 300), 1500, "Porte d'inspection", "etape2")
        m.boite("Étiquette de section", x0 + 100, x0 + 500, P + 50, P + 56, 2700, 2850, "blanc")
    # filtres et grille d'air neuf
    for k in range(14):
        m.boite("Lame de prise d'air", -60, 0, 100, P - 100, 420 + k * 200, 450 + k * 200, "galva2")
    for i in range(4):
        for j in range(4):
            m.boite("Filtre à poches", 500, 1100, 80 + i * 690, 740 + i * 690, 300 + j * 740, 1000 + j * 740, "blanc")
    # batterie de préchauffage de l'air neuf, alimentée par l'eau chaude du refroidisseur à plaques
    m.boite("Batterie d'eau chaude des billes", 1210, 1390, 130, P - 130, 320, H - 120, "acier")
    for k in range(16):
        m.boite("Ailette de batterie", 1196, 1404, 150 + k * 163, 162 + k * 163, 340, H - 140, "galva2")
    m.eau_billes = {}
    for nom, x, z in (("chaude", 1250, H - 420), ("froide", 1350, 700)):
        m.cyl("Collecteur de batterie", (x, -260, z), "y", 45, 390, "calorifuge" if nom == "chaude" else "eau")
        m.bride((x, -270, z), "y", 34, 20)
        m.eau_billes[nom] = (x, -280, z)
    # échangeur à plaques : paquets de plaques minces
    for k in range(34):
        m.boite("Plaque d'échangeur", 1850 + k * 62, 1860 + k * 62, 150, P - 150, 420, H - 180, "inox")
    m.boite("Cadre d'échangeur", 1780, 1850, 100, P - 100, 320, H - 80, "acier")
    m.boite("Cadre d'échangeur", 3950, 4020, 100, P - 100, 320, H - 80, "acier")
    m.tuyau("Purge des condensats", [(2900, P + 120, 200), (2900, P + 320, 200)], 40, "eau", False)
    m.capteur("temperature", (1700, P + 50, 2600), "y")
    m.capteur("temperature", (4600, P + 50, 2600), "y")
    # registre de mélange et batteries
    for k in range(9):
        with m.mobile(f"lame{k}", (4850, P / 2, 480 + k * 310), "y", 0, type="oscille", a=20, v=.05):
            m.boite("Lame de registre", 4840, 4860, 120, P - 120, 350 + k * 310, 610 + k * 310, "acier")
    m.ports_eau = {}
    for i, (nom, coul) in enumerate((("Batterie de la cogénération", "acier"), ("Batterie de la chaudière", "acier"))):
        x = 5650 + i * 850
        m.boite(nom, x, x + 420, 130, P - 130, 320, H - 120, coul)
        for k in range(16):
            m.boite("Ailette de batterie", x - 14, x + 434, 130 + 20 + k * 163, 130 + 32 + k * 163, 340, H - 140, "galva2")
        for z in (600, H - 500):
            m.cyl("Collecteur de batterie", (x + 210, P - 130, z), "y", 90, 330, "sombre")
            m.bride((x + 210, P + 200, z), "y", 80, 25)
        m.ports_eau[i] = (x + 210, P + 225, 600)
        m.vanne((x + 210, P + 150, H - 500), "y", 60, "Vanne trois voies")
    # quatre roues libres
    for i in range(2):
        for j in range(2):
            y, z = 780 + i * 1330, 950 + j * 1450
            with m.enveloppe():
                m.anneau("Pavillon de ventilateur", (8050, y, z), "x", 640, 560, 160, "sombre")
            with m.mobile(f"roue{i}{j}", (8350, y, z), "x", 90):
                m.cyl("Moyeu de roue", (8210, y, z), "x", 120, 330, "acier")
                for a in range(9):
                    t = 2 * math.pi * a / 9
                    m.tube("Pale de roue", (8370, y + 330 * math.cos(t), z + 330 * math.sin(t)), (8370, y + 540 * math.cos(t + .35), z + 540 * math.sin(t + .35)), 26, "etape2")
            m.moteur((8560, y, z), "x", kwv, "Moteur de soufflage")
    m.capteur("temperature", (9600, P + 50, 2400), "y")
    m.capteur("debit", (9900, P + 50, 1500), "y")
    m.boite("Départ d'air chaud", XD - g["larg"] / 2, XD + g["larg"] / 2, 1450 - g["haut"] / 2, 1450 + g["haut"] / 2, H + 60, H + 260, "calorifuge")
    m.cyl("Arrivée d'air humide", (XH, 900, H + 60), "z", g["echangeur"], 200, "calorifuge")
    m.cyl("Retour d'air recirculé", (XR, 900, H + 60), "z", g["recircule"], 200, "calorifuge")
    # rejet de l'air humide refroidi
    zc = cfg["hall"]["hauteur"] + 2800
    rc = g["cheminee"]
    m.cyl("Cheminée d'air humide", (XC, YC, H + 60), "z", rc, zc - H, "conduit")
    m.cyl("Chapeau de cheminée", (XC, YC, zc + 420), "z", rc * 1.35, 300, "conduit", r2=90)
    for a in range(4):
        t = math.pi / 4 + a * math.pi / 2
        m.boite("Patte", XC + (rc - 20) * math.cos(t) - 12, XC + (rc - 20) * math.cos(t) + 12, YC + (rc - 20) * math.sin(t) - 12, YC + (rc - 20) * math.sin(t) + 12, zc, zc + 430, "acier")
    m.boite("Silencieux de rejet", XC - rc - 150, XC + rc + 150, YC - rc - 150, YC + rc + 150, 9400, 11200, "acier")
    m.armoire(L - 1000, P + 700, face="y", larg=700)
    for _, x0, x1 in sections:                                    # assemblage vissé des panneaux, pieds et étiquettes de flux
        for f_, y_ in (("-y", -50), ("y", P + 50)):
            m.panneautage(f_, y_, x0 + 20, x1 - 20, 260, H, max(1, round((x1 - x0) / 1400)), 1, 46, 4, "etape2", 300)
        m.panneautage("z", H + 60, x0 + 20, x1 - 20, -50, P + 50, max(1, round((x1 - x0) / 1400)), 2, 50, 4, "sombre", 340)
        m.trappe(((x0 + x1) / 2, -50, 1400), "-y", min(620, x1 - x0 - 400), 1200, "Porte d'inspection", "etape2")
        m.hublot_rond(((x0 + x1) / 2, P + 80, 1850), "y", 90)
        for x in (x0 + 80, x1 - 80):
            for y in (80, P - 80):
                m.platine(x, y - (170 if y < P / 2 else -170), 60, 160, 14, 16, 2)
    m.panneautage("x", L + 50, -50, P + 50, 260, H, 2, 1, 46, 4, "etape2", 300)
    for x, y, r_ in ((XH, 900, g["echangeur"]), (XR, 900, g["recircule"])):
        m.bride((x, y, H + 235), "z", r_, 24, 16, "galva2")
    for f_, p_, a_ in (("-y", YC, XC), ("y", YC, XC), ("-x", XC, YC), ("x", XC, YC)):
        m.panneautage(f_, p_ + (rc + 150) * (1 if len(f_) == 1 else -1), a_ - rc - 150, a_ + rc + 150, 9400, 11200, 2, 2, 60, 4, "galva2", 260)
    for z in range(3600, int(zc), 1500):                          # viroles et haubans de la cheminée d'air
        if not 9200 < z < 11400:
            m.bride((XC, YC, z), "z", rc, 20, 12, "galva2")
    m.chemin_cables([(200, P + 260, 2550), (L - 1100, P + 260, 2550)], 200)
    m.tuyau("Évacuation des condensats", [(2900, P + 320, 200), (2900, P + 420, 200), (4600, P + 420, 120)], 32, "eau")
    m.aru(400, P + 500, face="y")
    m.ports.update(depart=(XD, 1450, H + 260), humide=(XH, 900, H + 260), recircule=(XR, 900, H + 260))
    return m


def chaudiere(cfg, d):
    """Chaudière biomasse à grille mobile. Origine : bord gauche, axe y. Bois à gauche, fumées à droite."""
    c, kw = cfg["chaudiere"], d["chaudiere_kw"]
    q = (kw / 2500) ** (1 / 3)
    L, l, h = 5200 * q, 1350 * q, 3700 * q
    m = Machine("chaudiere", "Chaudière biomasse d'appoint", 5, role="Complète la chaleur de la cogénération en brûlant des chutes de bois de Delhez Bois", masse_kg=round(26000 * q ** 3, -2), kw=round(38 * kw / 2500, 1), origine="Europe",
                prix_keur=prix(550, 1150, kw / 2500),
                specs={"Puissance utile": _kw(kw), "Dimensionnement": f"billes à {cfg['essai']['humidite_billes_mouillees'] * 100:g} %, {cfg['capacite']['mecanique_t_h']:g} t/h, avec récupération, marge {c['marge'] * 100:.0f} %", "Sans récupération": f"il faudrait {_kw(d['chaudiere_sans_kw'])}",
                       "Bois brûlé": f"{d['bois_t_h']:.2f} t/h à {cfg['capacite']['nominale_t_h']:g} t/h de produit", "Combustible": f"chutes à environ 30 % d'humidité, {c['pci_kwh_kg']:g} kWh/kg", "Rendement": f"{c['rendement'] * 100:.0f} %", "Eau chaude": "105 °C vers la centrale d'air",
                       "Fumées": "multicyclone, cheminée de 14 m", "À vérifier": "permis, émissions et distance au filtre et aux silos"})
    m.boite("Dalle de chaufferie", -1700, L + 3700, -l - 1100, l + 1100, -60, 80, "beton")
    m.boite("Socle de foyer", 0, L, -l, l, 80, 420, "sombre")
    with m.enveloppe():
        m.boite("Foyer isolé", 0, L * .55, -l, l, 420, h * .72, "etape")
        m.cyl("Corps de chaudière", (0, 0, h * .72 + l * .15), "x", l * .92, L, "etape")
        m.boite("Habillage", 0, L, -l - 30, l + 30, h * .52, h * .60, "capot")
    m.boite("Braise sur la grille", 250, L * .5, -l + 200, l - 200, 860, 930, "plaquettes")
    for i in range(12):
        with m.mobile(f"grille{i}", (0, 0, 0), (1, 0, 0), 0, type="vibre", v=1 + i % 2, amp=40):
            m.boite("Barreau de grille mobile", 260 + i * L * .02, 260 + i * L * .04 + 80, -l + 180, l - 180, 780 - i * 12, 830 - i * 12, "sombre")
    for i in range(18):
        a = 2 * math.pi * i / 18
        m.tube("Tube de fumée", (L * .1, l * .55 * math.cos(a), h * .78 + l * .5 * math.sin(a)), (L * .97, l * .55 * math.cos(a), h * .78 + l * .5 * math.sin(a)), 38, "acier")
    m.boite("Porte de foyer", -90, 0, -480, 480, 650, 1500, "sombre")
    m.cyl("Hublot de flamme", (-90, 0, 1250), "-x", 90, 30, "lampe")
    m.boite("Boîte à fumées", L, L + 420, -l * .8, l * .8, h * .55, h * 1.02, "etape2")
    m.trappe((L + 420, 0, h * .8), "x", 900, 800, "Porte de ramonage", "etape2")
    # alimentation, air, cendres
    m.boite("Sas d'alimentation à coupe-feu", -900, 0, 560, 1160, 700, 1500, "etape2")
    m.moteur((-460, 1160, 1100), "y", 4)
    for y in (-l - 420, l + 420):
        m.boite("Ventilateur d'air de combustion", L * .3, L * .3 + 520, y - 260, y + 260, 80, 760, "etape2")
        m.moteur((L * .3 + 520, y, 420), "x", 5.5)
        m.conduit("Gaine d'air de combustion", [(L * .3 + 260, y, 760), (L * .3 + 260, y, 1100), (L * .3 + 260, (l - 40) * (1 if y > 0 else -1), 1100)], 120, "galva")
    m.boite("Bac à cendres", L * .1, L * .1 + 1100, -l - 1000, -l - 80, 80, 700, "gris")
    m.tube("Vis de décendrage", (L * .3, -l * .5, 330), (L * .1 + 550, -l - 540, 780), 80, "acier")
    # soupapes, manomètres, passerelle
    for x in (L * .55, L * .7):
        m.cyl("Soupape de sûreté", (x, 0, h * .72 + l * 1.05), "z", 40, 260, "sombre")
        m.boite("Chapeau de soupape", x - 60, x + 60, -60, 60, h * .72 + l * 1.05 + 260, h * .72 + l * 1.05 + 330, "arret")
    m.capteur("pression", (L * .4, 0, h * .72 + l * 1.06), "z")
    m.capteur("temperature", (L * .48, 0, h * .72 + l * 1.06), "z")
    m.passerelle(300, L, l + 60, l + 860, h * .55, "NEO")
    m.echelle(150, l + 460, 80, h * .55 + 1100, vers="-x", crinoline=False)
    # multicyclone, ventilateur de tirage, cheminée
    xf = L + 1500
    m.conduit("Carneau", [(L + 420, 0, h * .85), (xf, 0, h * .85)], 330, "calorifuge")
    m.boite("Multicyclone", xf - 520, xf + 520, -620, 620, h * .55, h * 1.05, "etape")
    m.tremie("Trémie de multicyclone", (xf - 520, xf + 520, -620, 620), h * .55, (xf - 130, xf + 130, -130, 130), 900, "etape2")
    m.vanne_rotative((xf - 160, 0, 780), "x", 110, 320, 0.37)
    m.boite("Bac à cendres volantes", xf - 350, xf + 350, -350, 350, 80, 560, "gris")
    for x in (xf - 500, xf + 420):
        for y in (-600, 520):
            m.boite("Pied de multicyclone", x, x + 80, y, y + 80, 80, h * .55, "chassis")
    xc = L + 3000
    m.conduit("Carneau", [(xf + 520, 0, h * .9), (xc - 700, 0, h * .9), (xc - 700, 0, 900)], 280, "calorifuge")
    m.ventilateur((xc - 700, 190, 700), "-y", 460, 420, "etape2", "Ventilateur de tirage", pieds=80)
    m.moteur((xc - 700, 190, 700), "y", 18.5)
    m.conduit("Carneau", [(xc - 500, 0, 1050), (xc, 0, 1050)], 260, "calorifuge")
    m.cyl("Cheminée de la chaudière", (xc, 0, 80), "z", 330, 14000, "inox")
    m.cyl("Embase de cheminée", (xc, 0, 80), "z", 560, 60, "chassis")
    for z in (4500, 9000):
        m.anneau("Collier de haubanage", (xc, 0, z), "z", 420, 325, 70, "sombre")
    m.echelle(xc, -380, 80, 13500, vers="-y")
    for z in (3000, 3120):
        m.capteur("temperature", (xc + 330, 0, z), "x") if z == 3000 else m.capteur("debit", (xc - 330, 0, z), "-x")
    m.armoire(L * .55, -l - 850, larg=700)
    # chaudronnerie : viroles, trous de poing, brides, échelons, lignes de purge et d'alarme
    yc_, zc_ = 0, h * .72 + l * .15
    with m.menu():
        for t in (.02, .25, .5, .75, .97):
            m.tour("Virole de calorifuge", (L * t, yc_, zc_), "x", [(0, l * .92 + 1), (0, l * .92 + 9), (46, l * .92 + 9), (46, l * .92 + 1), (0, l * .92 + 1)], "galva2", n=64)
        m.boite("Plaque du constructeur", L * .3, L * .3 + 420, -l - 36, -l - 30, h * .53, h * .59, "inox")
    m.panneautage("-y", -l, 0, L * .55, 420, h * .52, 3, 1, 60, 5, "etape2", 260)
    m.panneautage("y", l, 0, L * .55, 420, h * .52, 3, 1, 60, 5, "etape2", 260)
    m.panneautage("-x", 0, -l, l, 420, h * .72, 2, 1, 70, 5, "etape2", 220)
    for y in (-l * .62, l * .62):
        m.hublot_rond((0, y, 1250), "-x", 80)
    for i in range(3):
        m.piquage((L * (.62 + .1 * i), -l * .58, zc_ + l * .72), (0, -.62, .78), 55, "Trou de poing", 110, "etape2")
    for x in (L * .12, L * .86):                                  # crochets de levage et pieds
        with m.menu():
            m.boite("Oreille de levage", x - 14, x + 14, -70, 70, zc_ + l * .9, zc_ + l * .9 + 150, "sombre")
    m.tuyau("Ligne de soupape", [(L * .55, 0, h * .72 + l * 1.05 + 330), (L * .55, 0, h * .72 + l * 1.05 + 700), (L * .55, l + 950, h * .72 + l * 1.05 + 700), (L * .55, l + 950, 300)], 30, "acier")
    m.tuyau("Purge de chaudière", [(L * .8, -l * .3, 420), (L * .8, -l - 120, 420), (L * .8, -l - 120, 120)], 24, "acier")
    m.vanne((L * .8, -l + 40, 420), "y", 24, "Vanne de purge")
    m.tuyau("Arrivée d'eau d'appoint", [(L + 300, l + 300, 90), (L + 300, l + 300, 1700), (L * .92, l + 300, 1700), (L * .92, l * .5, 1700)], 22, "eau")
    for z in range(1500, 14000, 1500):
        m.bride((xc, 0, z), "z", 330, 16, 12, "inox")
    m.panneautage("-y", -620, xf - 520, xf + 520, h * .55, h * 1.05, 2, 1, 50, 5, "etape2", 200)
    m.panneautage("x", xf + 520, -620, 620, h * .55, h * 1.05, 2, 1, 50, 5, "etape2", 200)
    m.aru(-700, -l - 700)
    # ballon tampon et pompes d'eau chaude
    m.ports.update(bois=(-450, 860, 1500), depart=(L * .62, l * .6, h * .72 + l * .87), retour=(L * .3, l * .6, h * .72 + l * .87), cheminee=(xc, 0, 14080))
    m.larg_utile = L + 3700
    return m


def silo_bois(cfg, d):
    """Silo de plaquettes à fond racleur, sous abri. Origine : bord gauche, axe y."""
    V = d["silo_bois_m3"]
    L, l = 6000, 3800
    h = V * 1e9 / (L - 200) / (l - 200) / .85
    m = Machine("silo_bois", "Silo de chutes de bois", 5, role="Réserve de plaquettes pour la chaudière", masse_kg=7500, kw=5.5, origine="Europe", prix_keur=prix(60, 130, V / 80),
                specs={"Volume": f"{V} m³", "Autonomie": f"environ {cfg['chaudiere']['autonomie_silo_h']} h à {cfg['capacite']['nominale_t_h']:g} t/h de produit", "Extraction": "fond racleur hydraulique", "Sécurité": "sprinkler, sonde de température, coupe-feu sur la vis"})
    m.boite("Dalle de silo", -300, L + 700, -l / 2 - 400, l / 2 + 400, -60, 80, "beton")
    z0 = 700
    with m.enveloppe():
        for y in (-l / 2, l / 2 - 60):
            m.boite("Paroi de silo", 0, L, y, y + 60, z0, z0 + h, "bardage")
        for x in (0, L - 60):
            m.boite("Paroi de silo", x, x + 60, -l / 2 + 60, l / 2 - 60, z0, z0 + h, "bardage")
    for i in range(7):
        x = i * (L - 100) / 6
        for y in (-l / 2 - 90, l / 2):
            m.boite("Raidisseur de silo", x, x + 100, y, y + 90, 80, z0 + h, "chassis")
    m.boite("Fond de silo", 0, L, -l / 2, l / 2, z0 - 60, z0, "chassis")
    m.boite("Plaquettes de bois", 80, L - 80, -l / 2 + 80, l / 2 - 80, z0 + 90, z0 + h * .72, "plaquettes")
    for i in range(3):
        with m.mobile(f"racleur{i}", (0, 0, 0), (1, 0, 0), 0, type="vibre", v=.12, amp=350):
            for k in range(6):
                m.boite("Échelle racleuse", 500 + k * 900, 620 + k * 900, -l / 2 + 150 + i * 1200, -l / 2 + 1200 + i * 1200, z0 + 5, z0 + 80, "sombre")
        m.cyl("Vérin de racleur", (-900, -l / 2 + 680 + i * 1200, z0 + 40), "x", 60, 900, "gris")
    m.boite("Toit de silo", -200, L + 200, -l / 2 - 300, l / 2 + 300, z0 + h + 900, z0 + h + 980, "bardage")
    for x in (-150, L + 50):
        for y in (-l / 2 - 250, l / 2 + 150):
            m.boite("Poteau d'abri", x, x + 100, y, y + 100, 80, z0 + h + 900, "chassis")
    for y_, f_ in ((-l / 2 - 90, "-y"), (l / 2 + 90, "y")):
        for i in range(7):
            m.rang_vis((i * (L - 100) / 6 + 50, y_, 300), (i * (L - 100) / 6 + 50, y_, z0 + h - 200), f_, 420, 16)
    for i in range(7):
        with m.menu():
            m.barre("Chevron d'abri", (i * (L + 200) / 6 - 100, -l / 2 - 250, z0 + h + 860), (i * (L + 200) / 6 - 100, l / 2 + 250, z0 + h + 860), 60, 80, "chassis")
    m.echelle(-160, 0, 80, z0 + h + 800, vers="-x", crinoline=False)
    m.boite("Fosse de reprise", L, L + 520, -l / 2 + 200, l / 2 - 200, 80, z0 + 200, "etape2")
    m.tuyau("Rampe de sprinkler", [(200, 0, z0 + h + 300), (L - 200, 0, z0 + h + 300)], 30, "eau", False)
    m.capteur("niveau", (L * .3, -l / 2 - 90, z0 + h - 200), "-y")
    m.capteur("temperature", (L * .7, -l / 2 - 90, z0 + h * .4), "-y")
    m.armoire(L * .4, -l / 2 - 550, larg=500, h=1500)
    m.aru(-500, -l / 2 - 200)
    m.ports.update(sortie=(L + 540, l / 2 - 450, z0 - 80))
    return m


def reserve(cfg, d, x_ch):
    """Place d'une chaudière plus grosse : dalle, cheminée et raccordements en attente, en pointillés. Origine : bord gauche, axe y."""
    kw = d["reserve_kw"]
    q = (kw / 2500) ** (1 / 3)
    L, l = 5200 * q + 5400, 1350 * q + 1100
    m = Machine("reserve_chaudiere", "Réserve pour une chaudière plus grosse", 5, role="Place gardée libre, si l'essai montre que les billes sont plus humides", prix_keur=(15, 40), origine="Local",
                specs={"Puissance possible": f"{_kw(kw)} utiles", "Cas couvert": f"billes à {cfg['chaudiere']['reserve_humidite'] * 100:.0f} %, {cfg['capacite']['mecanique_t_h']:g} t/h, même sans récupération de chaleur", "Emprise": f"{L / 1000:.1f} × {2 * l / 1000:.1f} m", "Prévu dès maintenant": "dalle, massif de cheminée, brides en attente",
                       "Hauteur à garder libre": f"{3700 * q / 1000 + 1:.1f} m"})
    def pointille(p0, p1, ferme=False, larg=90, pas=600):
        a, b = Vector(*p0, 0), Vector(*p1, 0)
        n = max(2, round((b - a).Length / pas))
        for i in range(n):
            u, v = a + (b - a) * (i / n), a + (b - a) * ((i + .6) / n)
            m.boite("Pointillé de réserve", min(u.x, v.x) - larg / 2, max(u.x, v.x) + larg / 2, min(u.y, v.y) - larg / 2, max(u.y, v.y) + larg / 2, 80, 88, "reserve")
    m.boite("Dalle de réserve", 0, L, -l, l, -60, 80, "beton")
    for a, b in (((60, -l + 60), (L - 60, -l + 60)), ((60, l - 60), (L - 60, l - 60)), ((60, -l + 60), (60, l - 60)), ((L - 60, -l + 60), (L - 60, l - 60))):
        pointille(a, b)
    # silhouette au sol du corps de chaudière
    b = 1350 * q
    for a_, c_ in (((900, -b * .8), (5200 * q, -b * .8)), ((900, b * .8), (5200 * q, b * .8)), ((900, -b * .8), (900, b * .8)), ((5200 * q, -b * .8), (5200 * q, b * .8))):
        pointille(a_, c_, larg=50, pas=420)
    xc = L - 900
    m.cyl("Massif de cheminée", (xc, 0, 80), "z", 750, 160, "beton")
    for k in range(12):
        a = 2 * math.pi * k / 12
        m.cyl("Tige d'ancrage", (xc + 620 * math.cos(a), 620 * math.sin(a), 240), "z", 18, 160, "acier")
    for i, y in enumerate((-500, -150)):
        m.tuyau("Raccordement en attente", [(L * .45 + i * 420, -l + 250, 85), (L * .45 + i * 420, -l + 250, 750)], 85, "calorifuge", False)
        m.cyl("Bride pleine", (L * .45 + i * 420, -l + 250, 750), "z", 125, 30, "sombre")
    m.ports.update(attente=(L * .45, -l + 250, 400))
    m.dims = [L, 2 * l, 3700 * q + 1000]
    return m
