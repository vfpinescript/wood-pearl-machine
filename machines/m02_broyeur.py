"""2. Broyeur-calibreur à marteaux. Origine : bord gauche, axe y."""
import math
from common.bilan import prix
from common.forme import Machine


def construire(cfg, d):
    kw = d["kw_broyeur"]
    m = Machine("broyeur", "Broyeur-calibreur", 2, role="Broie la farine très finement, pour que les billes tiennent", masse_kg=2600, kw=kw + 1.1,
                kw_absorbe=cfg["essai"]["energie_broyage_kwh_t"] * d["a"]["farine"] / d["nb_broyeurs_installes"], origine="Chine ou Europe", prix_keur=prix(45, 120, kw / 132),
                specs={"Finesse visée": f"{cfg['essai']['finesse_broyage_um']:g} µm en moyenne, tout sous 500 µm", "Capacité": f"{cfg['broyeur']['capacite_t_h']:g} t/h", "Moteur principal": f"{kw:g} kW",
                       "Rotor": f"Ø {cfg['broyeur']['diametre_rotor']} mm à {cfg['broyeur']['vitesse_tr_min']} tr/min, soit {math.pi * cfg['broyeur']['diametre_rotor'] / 1000 * cfg['broyeur']['vitesse_tr_min'] / 60:.0f} m/s en bout de marteaux, variateur",
                       "Marche": f"{d['nb_broyeurs']} en service, {d['nb_broyeurs_installes'] - d['nb_broyeurs']} de secours",
                       "Protection": "séparateur magnétique, piège à pierres, évent sans flamme"})
    m.boite("Socle antivibratoire", 0, 2150, -600, 600, 60, 260, "chassis")
    for x in (100, 1050, 1950):
        for y in (-480, 480):
            m.cyl("Plot antivibratoire", (x, y, 0), "z", 75, 60, "noir")
    with m.enveloppe():
        m.cyl("Chambre de broyage", (130, 0, 850), "x", 560, 720, "capot")
        m.boite("Bâti de chambre", 130, 850, -520, 520, 260, 850)
    with m.mobile("rotor", (0, 0, 850), "x", 160):
        m.cyl("Arbre de rotor", (120, 0, 850), "x", 70, 760, "acier")
        for i in range(6):
            m.cyl("Disque porte-marteaux", (190 + i * 118, 0, 850), "x", 330, 16, "acier")
        for i in range(5):
            for k in range(8):
                a = math.pi * k / 4 + i * .35
                m.barre("Marteau", (250 + i * 118, 300 * math.cos(a), 850 + 300 * math.sin(a)), (250 + i * 118, 500 * math.cos(a), 850 + 500 * math.sin(a)), 60, 14, "inox")
    for k in range(9):                                         # grille fine sous le rotor
        a = math.pi * (1.08 + .84 * k / 8)
        m.boite("Barre de grille", 150, 830, 530 * math.cos(a) - 8, 530 * math.cos(a) + 8, 850 + 530 * math.sin(a) - 8, 850 + 530 * math.sin(a) + 8, "acier")
    m.effet("chute", p=[490, 0, 1900], p1=[490, 0, 500], l=420, m="farine", dans=1)
    for x in (110, 850):
        with m.enveloppe():
            m.cyl("Flasque", (x, 0, 850), "x", 600, 30, "etape2")
        for k in range(24):
            a = math.pi * (k + .5) / 12
            m.vis_hexa((x - (0 if x < 500 else 0) + (30 if x > 500 else 0), 578 * math.cos(a), 850 + 578 * math.sin(a)), "x" if x > 500 else "-x", 16)
    m.trappe((490, -520, 560), "-y", 480, 420, "Porte de visite")
    m.cyl("Palier", (880, 0, 850), "x", 130, 120, "sombre")
    m.accouplement((1000, 0, 850), (1240, 0, 850), 120)
    with m.enveloppe():
        m.boite("Capot d'accouplement", 1000, 1240, -210, 210, 560, 1110, "capot")
    m.boite("Chaise moteur", 1240, 2120, -300, 300, 260, 600, "chassis")
    r, _ = m.taille_moteur(kw)
    m.moteur((1240, 0, 850), "x", kw)
    m.tremie("Trémie d'alimentation", (170, 810, -420, 420), 2350, (290, 690, -230, 230), 1900)
    m.boite("Séparateur magnétique", 250, 730, -270, 270, 1640, 1900, "gris")
    m.vanne_rotative((250, 0, 1510), "x", 150, 440, 1.1)
    m.capteur("temperature", (900, 130, 860), "y")
    m.capteur("temperature", (300, 520, 600), "y")
    m.capteur("niveau", (700, -420, 2230), "-y")
    m.capteur("rotation", (980, 0, 980), "z")
    m.boite("Goulotte d'entrée", 330, 650, -160, 160, 1300, 1640, "etape2")
    m.event_sans_flamme(490, 400, 1240, 170)
    m.boite("Piquage d'évent", 380, 600, 290, 510, 1100, 1240, "etape2")
    m.boite("Goulotte de sortie", 250, 730, -250, 250, 0, 260, "acier")
    m.conduit("Piquage d'aspiration", [(215, -250, 1150), (215, -560, 1150), (215, -560, 1500)], 75)
    m.panneau_ex(1650, -330, 380, c=240)
    # détails : nervures, graissage, bornes de terre, conduites, vis de socle
    with m.menu():
        for x in (290, 490, 690):
            m.tour("Virole de renfort", (x - 6, 0, 850), "x", [(0, 561), (0, 582), (12, 582), (12, 561), (0, 561)], "capot", n=48)
        for x in (110, 870):
            for s in (-1, 1):
                m.boite("Oreille de levage", x - 8, x + 18, s * 330 - 40, s * 330 + 40, 1330, 1440, "sombre")
        m.cyl("Couvercle de palier", (1000, 0, 850), "x", 105, 10, "acier")
        m.cyl("Graisseur", (940, 0, 980), "z", 7, 26, "cuivre")
        m.boite("Barrette de terre", 60, 120, -612, -600, 120, 160, "cuivre")
        for y in (-600, 600):
            m.boite("Aile de socle", 0, 2150, y - (0 if y > 0 else 14), y + (14 if y > 0 else 0), 246, 260, "chassis")
    m.flexible("Tresse de terre", [(90, -606, 140), (60, -640, 90), (20, -640, 30), (-60, -640, 4)], 5, "cuivre")
    for x in (1290, 1680, 2060):
        for y in (-270, 270):
            m.vis_hexa((x, y, 600), "z", 20, 14)
    for x in (100, 1050, 1950):
        for y in (-480, 480):
            m.vis_hexa((x, y, 260), "z", 20, 20)
    for a in range(8):
        t = 2 * math.pi * (a + .5) / 8
        m.vis_hexa((1000, 112 * math.cos(t), 850 + 112 * math.sin(t)), "x", 10)
    m.collerette(330, 650, -160, 160, 1300, -1)
    m.collerette(250, 730, -270, 270, 1640, 1)
    m.tuyau("Graissage centralisé", [(1900, 420, 300), (1900, 420, 700), (940, 420, 700), (940, 130, 850)], 7, "cuivre", False)
    m.boite("Pompe de graissage", 1840, 1980, 360, 480, 260, 420, "sombre")
    m.cyl("Réservoir de graisse", (1910, 420, 420), "z", 45, 160, "poly")
    m.aru(2060, -540)
    m.atex(20, 200, 780, -400, 400, 450, 1250)
    m.atex(22, 0, 1000, -750, 750, 0, 2500)
    m.ports.update(entree=(490, 0, 2350), sortie=(490, 0, 0), asp=(215, -560, 1500))
    return m
