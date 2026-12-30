"""2. Broyeur-calibreur à marteaux. Origine : bord gauche, axe y."""
from common.forme import Machine


def construire(cfg, d):
    kw = d["kw_broyeur"]
    m = Machine("broyeur", "Broyeur-calibreur", 2, role="Affine et calibre la farine", masse_kg=1900, kw=kw + 1.1,
                kw_absorbe=cfg["broyeur"]["energie_kwh_t"] * d["a"]["farine"] / d["nb_broyeurs_installes"], origine="Chine ou Europe", prix_keur=(20, 60),
                specs={"Capacité": f"{cfg['broyeur']['capacite_t_h']:g} t/h", "Moteur principal": f"{kw:g} kW",
                       "Marche": f"{d['nb_broyeurs']} en service, {d['nb_broyeurs_installes'] - d['nb_broyeurs']} de secours",
                       "Protection": "séparateur magnétique, piège à pierres, évent sans flamme"})
    m.boite("Socle antivibratoire", 0, 2150, -600, 600, 60, 260, "chassis")
    for x in (100, 1050, 1950):
        for y in (-480, 480):
            m.cyl("Plot antivibratoire", (x, y, 0), "z", 75, 60, "noir")
    m.cyl("Chambre de broyage", (130, 0, 850), "x", 560, 720, "capot")
    m.boite("Bâti de chambre", 130, 850, -520, 520, 260, 850)
    for x in (110, 850):
        m.cyl("Flasque", (x, 0, 850), "x", 600, 30, "etape2")
    m.boite("Porte de visite", 230, 750, -545, -515, 420, 1000, "inox")
    m.cyl("Poignée", (490, -545, 700), "-y", 25, 90, "noir")
    m.cyl("Palier", (880, 0, 850), "x", 130, 120, "sombre")
    m.boite("Carter d'accouplement", 1000, 1240, -210, 210, 560, 1110, "capot")
    m.boite("Chaise moteur", 1240, 2120, -300, 300, 260, 600, "chassis")
    r, _ = m.taille_moteur(kw)
    m.moteur((1240, 0, 850), "x", kw)
    m.tremie("Trémie d'alimentation", (170, 810, -420, 420), 2350, (290, 690, -230, 230), 1900)
    m.boite("Séparateur magnétique", 250, 730, -270, 270, 1640, 1900, "gris")
    m.cyl("Vanne rotative", (250, 0, 1510), "x", 150, 480, "acier")
    m.moteur((730, 0, 1510), "x", 1.1, "Moteur de vanne")
    m.boite("Goulotte d'entrée", 330, 650, -160, 160, 1300, 1640, "etape2")
    m.event_sans_flamme(490, 400, 1240, 170)
    m.boite("Piquage d'évent", 380, 600, 290, 510, 1100, 1240, "etape2")
    m.boite("Goulotte de sortie", 250, 730, -250, 250, 0, 260, "acier")
    m.conduit("Piquage d'aspiration", [(215, -250, 1150), (215, -560, 1150), (215, -560, 1500)], 75)
    m.panneau_ex(1650, -330, 380, c=240)
    m.aru(2060, -540)
    m.atex(20, 200, 780, -400, 400, 450, 1250)
    m.atex(22, 0, 1000, -750, 750, 0, 2500)
    m.ports.update(entree=(490, 0, 2350), sortie=(490, 0, 0), asp=(215, -560, 1500))
    return m
