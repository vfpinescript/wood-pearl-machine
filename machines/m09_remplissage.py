"""9. Remplissage : doseuse pondérale à deux têtes et fermeuse. Origine : bord gauche, axe y."""
from common.bilan import boite
from common.colisage import dessin_boite
from common.forme import Machine

Z = 850     # hauteur du convoyeur à boîtes
LONG = 4500


def convoyeur_rouleaux(m, x0, x1, larg, z, coul="etape2", pas=200):
    """Convoyeur à rouleaux, axe x, centré sur y = 0."""
    for s in (-1, 1):
        m.boite("Rive de convoyeur", x0, x1, s * larg / 2 - 25, s * larg / 2 + 25, z - 90, z + 30, coul)
        m.boite("Guide", x0, x1, s * (larg / 2) - 10, s * (larg / 2) + 10, z + 80, z + 110, "acier")
    n = max(2, int((x1 - x0) / pas))
    for i in range(n):
        m.cyl("Rouleau", (x0 + (i + .5) * (x1 - x0) / n, -larg / 2, z - 28), "y", 25, larg, "acier")
    k = max(2, round((x1 - x0) / 1500) + 1)
    for i in range(k):
        x = x0 + 40 + (x1 - x0 - 140) * i / (k - 1)
        for s in (-1, 1):
            m.boite("Pied de convoyeur", x, x + 60, s * larg / 2 - 30, s * larg / 2 + 30, 0, z - 90, "chassis")


def construire(cfg, d):
    b = cfg["emballage"]["boite"]
    c, plein = cfg["cadences"], boite(cfg)["masse_max_kg"] >= b["masse_kg"]
    nt = c["doseuse_tetes"]
    m = Machine("remplissage", "Remplissage des boîtes", 9, role="Remplit, pèse et ferme les boîtes", masse_kg=3200, kw=10.5, origine="Chine ou Europe",
                prix_keur=(85, 190), specs={"Cadence": f"{c['doseuse_boites_min']:g} boîtes/min maximum, {d['a']['boites_min']:.0f} nécessaires", "Boîte": f"{b['longueur']} × {b['largeur']} × {b['hauteur']} mm, {b['masse_kg']:g} kg",
                                            "Pesage": f"{nt} têtes, {c['doseuse_boites_min'] / nt:g} boîtes/min chacune, ou {nt} doseuses", "Postes": "doseuse pondérale, fermeuse à colle",
                                            "Attention": "remplissage au ras de la boîte, voir calculs.md" if plein else "boîte trop petite, voir calculs.md",
                                            "À vérifier": "les doseuses courantes plafonnent vers 12 pesées/min par tête"})
    larg = b["longueur"] + 60
    convoyeur_rouleaux(m, 0, LONG, larg, Z)
    # doseuse
    xd = 1300
    m.chassis(xd - 750, xd + 750, -700, 700, 0, 2900, 90, bas=False)
    m.tremie("Trémie tampon de billes", (xd - 600, xd + 600, -600, 600), 4150, (xd - 450, xd + 450, -180, 180), 3150)
    m.boite("Trémie tampon de billes", xd - 600, xd + 600, -600, 600, 4150, 4300)
    m.boite("Hublot de niveau", xd - 200, xd + 200, -606, -600, 4160, 4290, "sombre")
    m.boite("Platine de dosage", xd - 700, xd + 700, -650, 650, 2900, 2960, "etape2")
    for s in (-1, 1):
        x = xd + s * 300
        m.boite("Vanne de dosage", x - 130, x + 130, -170, 170, 2960, 3150, "sombre")
        m.boite("Trémie peseuse", x - 210, x + 210, -260, 260, 2150, 2700, "inox")
        m.tremie("Cône de peseuse", (x - 210, x + 210, -260, 260), 2150, (x - 75, x + 75, -120, 120), 1750, "inox")
        for y in (-310, 310):
            m.boite("Peson", x - 40, x + 40, y - 50, y + 50, 2640, 2720, "gris")
        m.boite("Bec de remplissage", x - 70, x + 70, -115, 115, 1080, 1750, "etape2")
        dessin_boite(m, cfg, x, 0, Z, ouverte=True)
    for y in (-700, 688):
        m.boite("Capot transparent", xd - 660, xd + 660, y, y + 12, 1000, 2100, "poly")
    m.cyl("Piquage d'aspiration", (xd - 480, 450, 4300), "z", 90, 260, "conduit")
    # fermeuse
    m.boite("Bâti de fermeuse", 2900, 4000, -520, -300, 0, 1700, "etape2")
    m.boite("Bâti de fermeuse", 2900, 4000, 300, 520, 0, 1700, "etape2")
    m.boite("Pont de fermeuse", 2900, 4000, -520, 520, 1700, 1850, "capot")
    m.boite("Tête d'encollage", 3050, 3300, -200, 200, 1150, 1700, "sombre")
    m.boite("Presse-rabats", 3450, 3950, -180, 180, 1010, 1080, "acier")
    m.cyl("Vérin de rabats", (3700, 0, 1080), "z", 50, 620, "acier")
    m.boite("Réservoir de colle", 2950, 3400, -150, 150, 1850, 2100, "gris")
    m.moteur((4000, 420, 500), "x", 1.1)
    for x in (180, 450, 2150, 2500, 3150, 3700, 4250):
        dessin_boite(m, cfg, x, 0, Z, ouverte=2000 < x < 2900)
    m.armoire(2150, -900)
    m.aru(250, -850)
    m.aru(4200, 700, face="y")
    m.panneau_ex(xd, -610, 3850, c=260)
    m.atex(21, xd - 600, xd + 600, -600, 600, 3150, 4300)
    m.atex(22, xd - 900, xd + 900, -800, 800, 950, 4900)
    m.ports.update(entree=(xd, 0, 4300), sortie=(LONG, 0, Z), asp=(xd - 480, 450, 4560))
    return m
