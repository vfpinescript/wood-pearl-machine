"""9. Remplissage : doseuse pondérale à deux têtes et fermeuse. Origine : bord gauche, axe y."""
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
        with m.mobile(f"rouleau{len(m.mobiles)}", (x0 + (i + .5) * (x1 - x0) / n, 0, z - 28), "y", 60):
            m.cyl("Rouleau", (x0 + (i + .5) * (x1 - x0) / n, -larg / 2, z - 28), "y", 25, larg, "acier")
    k = max(2, round((x1 - x0) / 1500) + 1)
    for i in range(k):
        x = x0 + 40 + (x1 - x0 - 140) * i / (k - 1)
        for s in (-1, 1):
            m.boite("Pied de convoyeur", x, x + 60, s * larg / 2 - 30, s * larg / 2 + 30, 0, z - 90, "chassis")


def convoi(m, cfg, x0, x1, y, z, n=1):
    """Boîtes (n = 1) ou colis (n = 3) qui défilent sur un convoyeur, dessinés par le visualiseur."""
    b = cfg["emballage"]["boite"]
    m.effet("convoi", p=[x0, y, z], p1=[x1, y, z], c=[b["largeur"], b["longueur"], b["hauteur"]], n=n, pas=430 if n == 1 else 1290, v=.11)


def construire(cfg, d):
    b = cfg["emballage"]["boite"]
    c = cfg["cadences"]
    nt, nl = c["doseuse_tetes"], c["lignes"]
    need = d["n"]["boites_min"] / nl
    m = Machine("remplissage", "Doseuse et fermeuse de boîtes", 9, role="Dose 10 litres de billes par boîte, contrôle le poids et ferme la boîte", masse_kg=3200, kw=10.5, origine="Europe ou Chine",
                prix_keur=(85, 190), specs={"Cadence": f"{c['doseuse_boites_min']:g} boîtes/min par ligne", "Besoin": f"{need:.0f} boîtes/min par ligne à {cfg['capacite']['nominale_t_h']:g} t/h, soit {(c['doseuse_boites_min'] / need - 1) * 100:.0f} % de marge",
                                            "Dose": f"{b['volume_l']:g} L, environ {b['masse_kg']:.1f} kg", "Dosage": f"{nt} têtes volumétriques de {c['doseuse_boites_min'] / nt:g} boîtes/min, avec pesée de contrôle", "Boîte": f"{b['longueur']} × {b['largeur']} × {b['hauteur']} mm",
                                            "Postes": "doseuse, tassement par vibration, fermeuse à colle", "À vérifier": "les doseuses courantes plafonnent vers 12 doses/min par tête"})
    larg = b["longueur"] + 60
    convoyeur_rouleaux(m, 0, LONG, larg, Z)
    # doseuse
    xd = 1300
    m.chassis(xd - 750, xd + 750, -700, 700, 0, 2900, 90, bas=False)
    with m.enveloppe():
        m.tremie("Trémie tampon de billes", (xd - 600, xd + 600, -600, 600), 4150, (xd - 450, xd + 450, -180, 180), 3150)
    with m.enveloppe():
        m.boite("Trémie tampon de billes", xd - 600, xd + 600, -600, 600, 4150, 4300)
    m.tremie("Billes dans la trémie", (xd - 520, xd + 520, -500, 500), 3950, (xd - 430, xd + 430, -160, 160), 3180, "billes")
    m.boite("Hublot de niveau", xd - 200, xd + 200, -606, -600, 4160, 4290, "sombre")
    m.boite("Platine de dosage", xd - 700, xd + 700, -650, 650, 2900, 2960, "etape2")
    for s in (-1, 1):
        x = xd + s * 300
        m.boite("Vanne de dosage", x - 130, x + 130, -170, 170, 2960, 3150, "sombre")
        with m.enveloppe():
            m.boite("Doseur de 10 litres", x - 210, x + 210, -260, 260, 2150, 2700, "inox")
        m.boite("Billes dans le doseur", x - 190, x + 190, -240, 240, 2160, 2450, "billes")
        with m.enveloppe():
            m.tremie("Cône de doseur", (x - 210, x + 210, -260, 260), 2150, (x - 75, x + 75, -120, 120), 1750, "inox")
        for y in (-310, 310):
            m.capteur("pesage", (x, y - 50 if y < 0 else y + 50, 2680), "-y" if y < 0 else "y")
        m.boite("Bec de remplissage", x - 70, x + 70, -115, 115, 1080, 1750, "etape2")
        dessin_boite(m, cfg, x, 0, Z, ouverte=True)
        m.effet("chute", p=[x, 0, 1750], p1=[x, 0, 1000], l=110, m="billes", dans=1)
        m.moteur((x + s * 130, 0, 3050), "x" if s > 0 else "-x", 0.37, "Vérin rotatif de vanne")
    m.boite("Table vibrante de tassement", xd + 760, xd + 1180, -230, 230, Z - 220, Z - 110, "etape2")
    m.moteur((xd + 970, 0, Z - 220), "-z", 0.37, "Vibreur")
    m.capteur("presence", (xd - 300, -250, Z + 60), "-y")
    m.capteur("presence", (xd + 300, -250, Z + 60), "-y")
    m.capteur("niveau", (xd + 420, -600, 4220), "-y")
    m.trappe((xd, 600, 4225), "y", 500, 100)
    for y in (-700, 688):
        m.boite("Capot transparent", xd - 660, xd + 660, y, y + 12, 1000, 2100, "poly")
    m.cyl("Piquage d'aspiration", (xd - 480, 450, 4300), "z", 90, 260, "conduit")
    # fermeuse
    m.boite("Bâti de fermeuse", 2900, 4000, -520, -300, 0, 1700, "etape2")
    m.boite("Bâti de fermeuse", 2900, 4000, 300, 520, 0, 1700, "etape2")
    m.boite("Pont de fermeuse", 2900, 4000, -520, 520, 1700, 1850, "capot")
    m.trappe((3450, -520, 900), "-y", 700, 700)
    m.capteur("temperature", (3180, 150, 1960), "y")
    m.boite("Tête d'encollage", 3050, 3300, -200, 200, 1150, 1700, "sombre")
    m.boite("Presse-rabats", 3450, 3950, -180, 180, 1010, 1080, "acier")
    m.cyl("Vérin de rabats", (3700, 0, 1080), "z", 50, 620, "acier")
    m.boite("Réservoir de colle", 2950, 3400, -150, 150, 1850, 2100, "gris")
    m.moteur((4000, 420, 500), "x", 1.1)
    with m.mobile("convoi", (0, 0, 0), "z", 0, type="statique"):
        for x in (180, 450, 2150, 2500, 3150, 3700, 4250):
            dessin_boite(m, cfg, x, 0, Z, ouverte=2000 < x < 2900)
    convoi(m, cfg, 0, xd - 620, 0, Z)
    convoi(m, cfg, xd + 620, LONG, 0, Z)
    m.armoire(2150, -900)
    m.aru(250, -850)
    m.aru(4200, 700, face="y")
    m.panneau_ex(xd, -610, 3850, c=260)
    m.atex(21, xd - 600, xd + 600, -600, 600, 3150, 4300)
    m.atex(22, xd - 900, xd + 900, -800, 800, 950, 4900)
    m.ports.update(entree=(xd, 0, 4300), sortie=(LONG, 0, Z), asp=(xd - 480, 450, 4560))
    return m
