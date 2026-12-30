"""6. Refroidisseur à contre-courant avec cyclone. Origine : bord gauche, axe y."""
from common.bilan import moteur
from common.forme import Machine


def construire(cfg, d):
    h = round(1220 * (d["ratio_aux"] - 1))          # cuve plus haute pour garder le temps de séjour
    kw = moteur(9.5 * d["ratio_aux"])
    m = Machine("refroidisseur", "Refroidisseur à contre-courant", 6, role="Ramène les billes près de la température ambiante", masse_kg=2600, kw=kw + 2.2,
                origine="Chine ou Europe", prix_keur=(28, 78),
                specs={"Débit": f"{max(d['aux'][v]['sortie_secheur'] for v in 'ac'):.1f} t/h", "Air": f"{d['aspiration']['refroidisseur']} m³/h", "Ventilateur": f"{kw:g} kW",
                       "Objectif": "sortie à moins de 10 °C au-dessus de l'ambiante"})
    m.chassis(0, 1900, -950, 950, 0, 1500, 120)
    m.tremie("Trémie de sortie", (60, 1840, -890, 890), 1500, (700, 1200, -250, 250), 820)
    m.boite("Grille d'extraction", 0, 1900, -950, 950, 1500, 1680, "sombre")
    m.boite("Cuve de refroidissement", 40, 1860, -910, 910, 1680, 2900 + h)
    m.boite("Hublot", 500, 1400, -922, -910, 1850, 2700 + h, "poly")
    m.boite("Billes visibles", 510, 1390, -912, -905, 1860, 2400 + h, "billes")
    m.tremie("Capot", (450, 1450, -450, 450), 3350 + h, (40, 1860, -910, 910), 2900 + h, "capot")
    m.cyl("Vanne rotative", (650, 0, 3500 + h), "x", 190, 600, "acier")
    m.boite("Bride d'entrée", 700, 1200, -230, 230, 3350 + h, 3780 + h, "etape2")
    m.moteur((1250, 0, 3500 + h), "x", 1.1, "Moteur de vanne")
    m.boite("Volets d'air", -30, 0, -700, 700, 1080, 1420, "gris")
    m.cyl("Vérin de grille", (950, 950, 1590), "y", 50, 300, "sombre")
    # cyclone et ventilateur côté fond
    m.cyl("Cyclone", (500, 1650, 2300), "z", 380, 800, "acier")
    m.cyl("Cône de cyclone", (500, 1650, 1200), "z", 120, 1100, "acier", r2=380)
    m.cyl("Vanne de cyclone", (350, 1650, 1080), "x", 130, 300, "sombre")
    m.boite("Bac à fines", 200, 800, 1350, 1950, 0, 850, "gris")
    m.conduit("Conduit d'air", [(500, 440, 3130 + h), (500, 1000, 3130 + h), (500, 1300, 2950)], 170)
    for x in (100, 860):
        m.boite("Support de cyclone", x, x + 60, 1620, 1680, 0, 2400, "chassis")
    m.boite("Socle de ventilateur", 1050, 1900, 1200, 2050, 0, 300, "chassis")
    m.cyl("Volute de ventilateur", (1250, 1650, 800), "x", 430, 260, "etape")
    m.moteur((1510, 1650, 800), "x", kw, "Moteur de ventilateur")
    m.conduit("Conduit d'air", [(500, 1650, 3100), (500, 1650, 3300), (950, 1650, 3300), (950, 1650, 800), (1250, 1650, 800)], 140)
    m.boite("Couloir vibrant", 700, 2100, -260, 260, 620, 800, "acier")
    m.moteur((1000, 0, 620), "-z", 1.1, "Moteur vibrant")
    m.aru(100, -1080)
    m.panneau_ex(230, -915, 2350, c=240)
    m.atex(22, 40, 1860, -910, 910, 1680, 3350 + h)
    m.ports.update(entree=(950, 0, 3780 + h), sortie=(2030, 0, 620), asp=(1380, 1650, 1230))
    return m
