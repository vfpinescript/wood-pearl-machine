"""9a. Magasin de boîtes livrées à plat et formeuse de boîtes, avant le remplissage."""
from common.colisage import dessin_boite, dessin_palette_vide
from common.forme import Machine
from machines.m09_remplissage import Z, convoyeur_rouleaux


def boite_a_plat(cfg):
    """Dimensions d'une boîte américaine (FEFCO 0201) collée et pliée à plat, en mm."""
    b = cfg["emballage"]["boite"]
    return b["longueur"] + b["largeur"], b["hauteur"] + b["largeur"], 2 * b["epaisseur_carton"]


def magasin(cfg, d):
    """Palettier de palettes de boîtes à plat, contre le mur avant. Origine : bord gauche, mur."""
    c, p, s = cfg["magasin_cartons"], cfg["emballage"]["palette"], d["cartons"]
    n, niv = c["palettes_par_niveau"], c["niveaux"]
    L, l, e = boite_a_plat(cfg)
    m = Machine("magasin_cartons", "Magasin de boîtes à plat", 9, role="Réserve de boîtes livrées à plat, sur palettes", masse_kg=620, origine="Europe", prix_keur=(3, 8),
                specs={"Emplacements": f"{s['palettes']} palettes Europe, {niv} niveaux", "Boîte à plat": f"{L} × {l} × {e:g} mm, type FEFCO 0201",
                       "Contenu": f"{s['par_palette']} boîtes par palette", "Autonomie": f"{s['autonomie_h']:.0f} h à {cfg['capacite']['nominale_t_h']:g} t/h",
                       "Manutention": "gerbeur ou transpalette"})
    pas, prof, h = p["largeur"] + 110, 1100, c["hauteur_pile"] + p["hauteur"] + 250
    Lt = n * pas + 80
    k = max(1, round(n / 3))
    y0 = 200
    for i in range(k + 1):
        x = (Lt - 80) * i / k
        for y in (y0, y0 + prof - 80):
            m.boite("Montant de palettier", x, x + 80, y, y + 80, 0, h * (niv - 1) + 1000, "galva2")
        for z in range(250, int(h * (niv - 1) + 900), 700):
            m.boite("Entretoise", x + 25, x + 55, y0 + 80, y0 + prof - 80, z, z + 40, "galva2")
    for j in range(niv):
        z = j * h
        if j:
            for y in (y0 + 10, y0 + prof - 60):
                m.boite("Lisse de palettier", 80, Lt - 80, y, y + 50, z - 110, z, "acier")
        for i in range(n):
            x, y = 40 + (i + .5) * pas, y0 + p["longueur"] / 2 - 50
            dessin_palette_vide(m, cfg, x, y, z, tourne=True)
            pleine = not (j == niv - 1 and i == n - 1)
            hp = c["hauteur_pile"] if pleine else c["hauteur_pile"] * .45
            for a in (-1, 1):
                for b in (-1, 1):
                    zz = z + p["hauteur"]
                    for q in range(5):      # paquets cerclés
                        m.boite("Paquet de boîtes à plat", x + a * (l / 2 + 4) - l / 2, x + a * (l / 2 + 4) + l / 2, y + b * (L / 2 - 2) - L / 2 + 4, y + b * (L / 2 - 2) + L / 2 - 4,
                                zz + hp * q / 5 + 2, zz + hp * (q + 1) / 5 - 2, "carton" if (q + i) % 2 else "carton2")
    return m


def formeuse(cfg, d):
    """Formeuse automatique : prend une boîte à plat, l'ouvre, plie et colle le fond. Origine : bord gauche, axe y."""
    b = cfg["emballage"]["boite"]
    L, l, e = boite_a_plat(cfg)
    m = Machine("formeuse", "Formeuse de boîtes", 9, role="Ouvre les boîtes livrées à plat, plie et colle le fond", masse_kg=950, kw=3.5, origine="Chine ou Europe", prix_keur=(25, 70),
                specs={"Cadence": f"{cfg['cadences']['formeuse_boites_min']:g} boîtes/min par ligne, {d['n']['boites_min'] / cfg['cadences']['lignes']:.0f} nécessaires à {cfg['capacite']['nominale_t_h']:g} t/h", "Boîte": f"{b['longueur']} × {b['largeur']} × {b['hauteur']} mm",
                       "Magasin de bord": "environ 150 boîtes à plat", "Fermeture du fond": "colle thermofusible"})
    X = 1700
    m.boite("Bâti", 0, X, -480, 480, 120, 700, "etape")
    for x in (60, X - 140):
        for y in (-440, 360):
            m.boite("Pied réglable", x, x + 80, y, y + 80, 0, 120, "sombre")
    for x in (620, 1140):
        m.boite("Porte de bâti", x - 480, x + 20, -486, -480, 180, 640, "etape2")
    for x in (0, X - 70):
        for y in (-480, 410):
            m.boite("Montant", x, x + 70, y, y + 70, 700, 2000, "etape")
    m.boite("Capot supérieur", -20, X + 20, -500, 500, 2000, 2180, "capot")
    for y in (-476, 466):
        m.boite("Porte transparente", 70, X - 70, y, y + 10, 720, 1990, "poly")
    m.boite("Traverse de porte", 70, X - 70, -480, -440, 1330, 1370, "etape2")
    m.boite("Table de formage", 60, X, -330, 330, 740, Z - 5, "inox")
    m.boite("Guide de sortie", 900, X, -b["longueur"] / 2 - 30, -b["longueur"] / 2 - 10, Z, Z + 90, "acier")
    m.boite("Guide de sortie", 900, X, b["longueur"] / 2 + 10, b["longueur"] / 2 + 30, Z, Z + 90, "acier")
    m.boite("Poutre des ventouses", 200, 1200, -60, 60, 1720, 1800, "acier")
    with m.mobile("ventouses", (0, 0, 0), "z", 0, type="vibre", v=.4, amp=110):
        m.boite("Bras de ventouses", 420, 500, -40, 40, 1260, 1900, "acier")
        for y in (-110, 110):
            m.cyl("Ventouse", (460, y, 1230), "z", 32, 50, "noir")
        m.boite("Porte-ventouses", 430, 490, -140, 140, 1275, 1305, "sombre")
    m.capteur("presence", (300, -330, Z + 60), "-y")
    m.trappe((380, 480, 420), "y", 420, 420)
    dessin_boite(m, cfg, 460, 0, Z, ouverte=False)
    dessin_boite(m, cfg, 1000, 0, Z)
    dessin_boite(m, cfg, 1420, 0, Z)
    m.boite("Fondoir de colle", 1250, 1560, 180, 420, 1000, 1350, "gris")
    # magasin incliné de boîtes à plat, chargé côté mur
    m.boite("Table du magasin", 120, 820, -1250, -480, 620, 660, "acier")
    for x in (140, 740):
        m.boite("Pied du magasin", x, x + 60, -1230, -1170, 0, 620, "chassis")
        m.boite("Guide du magasin", x - 10, x + 10, -1250, -480, 660, 1000, "acier")
    for i in range(12):
        m.boite("Boîte à plat", 460 - L / 2 + 10, 460 + L / 2 - 10, -1230 + i * 60, -1230 + i * 60 + 52, 662, 662 + l, "carton" if i % 2 else "carton2")
    m.armoire(950, -760, larg=450, h=1700)
    m.panneautage("z", 2180, -20, X + 20, -500, 500, 2, 2, 40, 4, "sombre", 220)
    with m.menu():
        for y in (-486, 476):
            for x in (90, X - 130):
                for z in (760, 1920):
                    m.boite("Charnière de porte", x, x + 40, y - 8, y + 18, z, z + 60, "inox")
            m.boite("Poignée de porte", X / 2 - 70, X / 2 + 70, y - (30 if y < 0 else 0), y + (0 if y < 0 else 40), 1240, 1262, "noir")
            m.boite("Contacteur de sécurité", X / 2 - 40, X / 2 + 40, y - 14, y + 24, 1950, 1995, "secu")
        for y in (-160, 160):
            m.cyl("Vérin de pliage", (1050, y, 1150), "z", 24, 320, "inox")
            m.cyl("Tige de pliage", (1050, y, 1000), "z", 9, 160, "acier")
            m.boite("Plieur de rabat", 960, 1140, y - 50, y + 50, 990, 1002, "inox")
        for i in range(6):
            m.cyl("Rouleau de sortie", (1160 + i * 90, -200, Z - 28), "y", 18, 400, "acier")
        m.boite("Poussoir de magasin", 250, 690, -1262, -1240, 700, 1040, "sombre")
        for x in (300, 640):
            m.cyl("Guide de poussoir", (x, -1250, 690), "y", 11, 760, "acier")
    m.flexible("Flexible de vide", [(460, 0, 1900), (560, 120, 1960), (760, 220, 1880), (900, 420, 1700)], 11)
    m.flexible("Flexible chauffant de colle", [(1400, 260, 1350), (1300, 120, 1500), (1180, 40, 1400), (1120, 0, 1100)], 12)
    m.aru(X - 90, 640, face="y")
    m.ports.update(entree=(460, -900, 660), sortie=(X, 0, Z))
    return m
