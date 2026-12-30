"""10. Regroupeuse : assemble les boîtes en colis et les cercle. Origine : bord gauche, axe y."""
from common.colisage import dessin_boite, dessin_colis
from common.forme import Machine
from machines.m09_remplissage import Z, convoi, convoyeur_rouleaux


def construire(cfg, d):
    c, n = cfg["emballage"]["colis"], cfg["emballage"]["boites_par_colis"]
    m = Machine("regroupeuse", "Regroupeuse", 10, role=f"Réunit {n} boîtes côte à côte en un colis", masse_kg=1400, kw=5.5, origine="Chine ou Europe",
                prix_keur=(35, 90), specs={"Cadence": f"{cfg['cadences']['regroupeuse_colis_h']} colis/h par ligne, {d['n']['colis_h'] / cfg['cadences']['lignes']:.0f} nécessaires à {cfg['capacite']['nominale_t_h']:g} t/h",
                                          "Colis": f"{c['longueur']} × {c['largeur']} × {c['hauteur']} mm, {c['masse_kg']:.1f} kg", "Maintien": "banderole papier ou film"})
    larg = c["largeur"] + 60
    convoyeur_rouleaux(m, 0, 2500, larg, Z)
    for x in (550, 2020):
        for y in (-500, 420):
            m.boite("Montant", x, x + 80, y, y + 80, 0, 1900, "chassis")
    m.boite("Toit", 550, 2100, -500, 500, 1900, 2000, "capot")
    for y in (-500, 488):
        m.boite("Capot transparent", 630, 2020, y, y + 12, 780, 1880, "poly")
        m.boite("Soubassement", 630, 2020, y, y + 12, 100, 740)
    with m.mobile("poussoir", (0, 0, 0), (1, 0, 0), 0, type="vibre", v=.25, amp=90):
        m.boite("Poussoir de groupage", 700, 730, -160, 160, Z + 20, Z + 140, "inox")
    m.boite("Rail de poussoir", 640, 1500, -40, 40, 1300, 1380, "sombre")
    m.boite("Bras de poussoir", 700, 740, -40, 40, Z + 140, 1300, "sombre")
    m.boite("Arche de banderolage", 1560, 1660, -400, -310, Z - 60, 1500, "etape2")
    m.boite("Arche de banderolage", 1560, 1660, 310, 400, Z - 60, 1500, "etape2")
    m.boite("Arche de banderolage", 1560, 1660, -400, 400, 1500, 1600, "etape2")
    with m.mobile("bobine", (1610, 620, 1200), "y", 12):
        m.cyl("Bobine de banderole", (1610, 620, 1200), "y", 210, 110, "blanc")
    m.capteur("presence", (900, -230, Z + 60), "-y")
    m.capteur("presence", (1500, -230, Z + 60), "-y")
    m.trappe((1320, 500, 420), "y", 600, 420)
    m.boite("Support de bobine", 1570, 1650, 500, 620, 300, 1250, "chassis")
    bl = cfg["emballage"]["boite"]["largeur"]
    with m.mobile("convoi", (0, 0, 0), "z", 0, type="statique"):
        dessin_boite(m, cfg, 150, 0, Z)
        dessin_boite(m, cfg, 440, 0, Z)
        dessin_colis(m, cfg, 730 + n * bl / 2 + 5, 0, Z)
        dessin_colis(m, cfg, 2120, 0, Z)
    convoi(m, cfg, 0, 900, 0, Z)
    convoi(m, cfg, 1500, 2500, 0, Z, 3)
    m.moteur((1300, -250, 480), "-y", 1.5)
    m.aru(350, -650)
    m.armoire(2050, 780, face="y", h=1700, larg=450)
    m.ports.update(entree=(0, 0, Z), sortie=(2500, 0, Z))
    return m
