"""13. Aspiration centrale : filtre à manches extérieur, ventilateur et réseau de conduits."""
import math
from common.bilan import prix
from common.forme import Machine
from machines.m12_convoyeurs import suspente


def filtre(cfg, d):
    """Filtre à manches. Origine : bord gauche ; évents côté +y, vers la zone interdite."""
    A = d["filtre_m2"]
    m = Machine("filtre", "Filtre à manches et ventilateur", 13, role="Capte les poussières de toute la ligne", masse_kg=round(15 * A, -2), kw=d["kw_aspiration"] + 1.9,
                kw_absorbe=d["kw_aspiration"] * .85, origine="Europe", prix_keur=prix(60, 140, A / 320),
                specs={"Débit": f"{d['aspiration_m3_h']} m³/h", "Surface filtrante": f"{A:.0f} m²", "Ventilateur": f"{d['kw_aspiration']:g} kW, côté air propre",
                       "Sécurité": "évents d'explosion vers une zone interdite, clapet anti-retour, écluse rotative"})
    L, l = 3600, 2400
    m.chassis(0, L, -l / 2, l / 2, 0, 2500, 140, nx=3)
    with m.enveloppe():
        m.boite("Caisson à manches", 0, L, -l / 2, l / 2, 2500, 6300)
        m.boite("Plénum d'air propre", 0, L, -l / 2, l / 2, 6300, 7000, "capot")
    for i in range(12):
        for j in range(8):
            m.cyl("Manche filtrante", (200 + i * (L - 400) / 11, -l / 2 + 200 + j * (l - 400) / 7, 2800), "z", 75, 3450, "blanc")
    for i in range(12):
        m.tube("Rampe de décolmatage", (200 + i * (L - 400) / 11, -l / 2 + 60, 6650), (200 + i * (L - 400) / 11, l / 2 - 120, 6650), 24, "air")
    m.capteur("pression", (L * .3, -l / 2, 4000), "-y")
    m.capteur("temperature", (L * .6, -l / 2, 6500), "-y")
    m.capteur("niveau", (L * .55, -500, 1800), "-y")
    m.trappe((L * .75, -l / 2, 3400), "-y", 600, 900)
    for x in range(3):
        m.boite("Raidisseur", L * (x + 1) / 4 - 40, L * (x + 1) / 4 + 40, -l / 2 - 60, l / 2 + 60, 2500, 7000, "etape2")
    m.tremie("Trémie à poussières", (0, L, -l / 2, l / 2), 2500, (200, L - 200, -450, 450), 1150, "etape2")
    for y_ in (-225, 225):                                    # auge à deux vis : la poussière de bois ne coule pas sur une pente douce
        m.cyl("Auge à vis de trémie", (200, y_, 1060), "x", 225, L - 400, "etape2")
        with m.menu():
            m.cyl("Palier d'extrémité", (L - 200, y_, 1060), "x", 90, 60, "sombre")
    m.moteur((200, -225, 1060), "-x", 1.5, "Moteur de vis de trémie")
    m.vanne_rotative((L / 2 - 200, 0, 1000), "x", 190, 400, 1.1, "Écluse rotative")
    m.boite("Benne à poussières", L / 2 - 600, L / 2 + 600, -550, 550, 0, 780, "gris")
    for i in range(3):
        for z in (3300, 5000):
            m.event(L * (2 * i + 1) / 6, l / 2, z, "y", 820, 1100)
    m.cyl("Réservoir d'air comprimé", (200, -l / 2 - 170, 6650), "x", 110, L - 400, "gris")
    m.passerelle(-900, 0, -l / 2, l / 2, 6300, "NO", pieds=False)
    for y in (-l / 2, l / 2 - 80):
        m.barre("Bracon", (-850, y + 40, 6140), (0, y + 40, 5300), 60, 60, "chassis")
    m.echelle(-450, -l / 2 - 40, 0, 7400, vers="-y")
    # ventilateur et cheminée
    xv = L + 1000
    m.boite("Socle de ventilateur", xv - 500, xv + 1700, -700, 700, 0, 350, "beton")
    m.ventilateur((xv, 230, 1150), "-y", 720, 460, "etape", pieds=350)
    m.moteur((xv, 230, 1150), "y", d["kw_aspiration"])
    m.conduit("Conduit d'air propre", [(L, 0, 6650), (xv, 0, 6650), (xv, 0, 1800)], 330)
    # passerelle de décolmatage, électrovannes, raidisseurs et visserie du caisson
    for i in range(12):
        x = 200 + i * (L - 400) / 11
        with m.menu():
            m.cyl("Électrovanne de décolmatage", (x, -l / 2 - 170, 6760), "z", 38, 70, "sombre")
            m.boite("Bobine d'électrovanne", x - 22, x + 22, -l / 2 - 192, -l / 2 - 148, 6830, 6890, "noir")
            m.tube("Flexible de décolmatage", (x, -l / 2 - 60, 6650), (x, -l / 2, 6650), 22, "noir")
    for face, y_ in (("-y", -l / 2), ("y", l / 2)):
        m.panneautage(face, y_, 0, L, 2500, 6300, 4, 3, 60, 4, "etape2", 280)
        m.panneautage(face, y_, 0, L, 6300, 7000, 4, 1, 50, 4, "sombre", 280)
    for face, x_ in (("-x", 0), ("x", L)):
        m.panneautage(face, x_, -l / 2, l / 2, 2500, 7000, 2, 4, 60, 4, "etape2", 280)
    m.panneautage("z", 7000, 0, L, -l / 2, l / 2, 4, 2, 60, 4, "sombre", 300)
    for i in range(4):                                            # trappes de toit pour changer les manches
        m.trappe((L * (i + .5) / 4, 0, 7004), "z", 640, 1500, "Trappe de manches", "etape2")
    m.garde_corps([(0, -l / 2 + 40), (L - 40, -l / 2 + 40), (L - 40, l / 2 - 40), (0, l / 2 - 40)], 7000)
    m.chemin_cables([(L + 80, -l / 2 - 60, 200), (L + 80, -l / 2 - 60, 6400)], 120)
    m.boite("Silencieux", xv + 700, xv + 1500, -400, 400, 1300, 2700, "acier")
    m.boite("Refoulement", xv + 400, xv + 1100, -200, 200, 1350, 1750, "etape2")
    m.cyl("Cheminée", (xv + 1100, 0, 2700), "z", 320, 5800, "conduit")
    m.panneau_ex(-10 + 600, -l / 2 - 65, 3000, c=420)
    m.panneau_ex(L - 500, l / 2 + 5, 2700, face="y", c=300)
    m.aru(L + 200, -l / 2 - 200)
    m.atex(20, 60, L - 60, -l / 2 + 60, l / 2 - 60, 1200, 6250)
    m.atex(22, L / 2 - 1100, L / 2 + 1100, -1000, 1000, 0, 1500)
    m.ports.update(entree=(1350, -l / 2, 5600))
    return m


def reseau(cfg, d, prises, x_filtre, p_filtre):
    """Conduit principal suspendu, avec une descente par machine. prises : liste de (point, m³/h). Coordonnées du hall."""
    v = cfg["aspiration"]["vitesse_conduits_m_s"]
    diam = lambda q: max(100.0, 1000 * math.sqrt(4 * q / 3600 / v / math.pi))
    m = Machine("reseau_aspiration", "Réseau d'aspiration", 13, role="Relie chaque point de poussière au filtre", masse_kg=2800, origine="Europe", prix_keur=(35, 80))
    m.aspiration = True
    y, z = cfg["hall"]["y_transfert"] + 900, cfg["hall"]["hauteur"] - 1500
    pr = sorted(prises, key=lambda t: t[0][0])
    # conduit principal, dont le diamètre augmente vers la sortie x_filtre
    for cote in (-1, 1):
        g = [t for t in pr if (t[0][0] - x_filtre) * cote > 0]
        g.sort(key=lambda t: -abs(t[0][0] - x_filtre))
        q = 0
        for i, (p, dq) in enumerate(g):
            q += dq
            x1 = g[i + 1][0][0] if i + 1 < len(g) else x_filtre
            if abs(x1 - p[0]) > 5:
                m.tube("Conduit principal", (p[0], y, z), (x1, y, z), diam(q) / 2, "conduit")
    total = min(sum(t[1] for t in pr), d["aspiration_m3_h"])      # le broyeur de secours remplace un autre broyeur
    R = diam(total) / 2
    for p, dq in pr:
        r = diam(dq) / 2
        m.conduit("Descente d'aspiration", [p, (p[0], p[1], z), (p[0], y, z)], r)
        m.registre((p[0], p[1], p[2] + (z - p[2]) * .35), "z", r)
        m.cyl("Clapet anti-explosion", (p[0], p[1], p[2] + (z - p[2]) * .6), "z", r + 55, 190, "event")
        m.cyl("Bride de clapet", (p[0], p[1], p[2] + (z - p[2]) * .6 - 20), "z", r + 75, 20, "sombre")
        m.cyl("Bride de clapet", (p[0], p[1], p[2] + (z - p[2]) * .6 + 190), "z", r + 75, 20, "sombre")
    H = cfg["hall"]["largeur"]
    xf, yf, zf = p_filtre
    m.conduit("Conduit vers le filtre", [(x_filtre, y, z), (x_filtre, H + 900, z), (x_filtre, H + 900, zf), (xf, H + 900, zf), (xf, yf, zf)], R)
    m.boite("Clapet anti-retour d'explosion", x_filtre - R - 60, x_filtre + R + 60, H - 1000, H - 550, z - R - 60, z + R + 60, "event")
    xs = [t[0][0] for t in pr]
    x = min(xs) + 1500
    while x < max(xs):
        suspente(m, x, y, z + R + 8)
        with m.menu():
            m.anneau("Collier de suspension", (x - 25, y, z), "x", R + 10, R - 2, 50, "galva2")
        x += 5000
    m.fiche["specs"] = {"Débit total": f"{total:.0f} m³/h", "Points captés": f"{len(pr)}", "Vitesse": f"{v} m/s", "Conduit principal": f"Ø {2 * R:.0f} mm à la sortie"}
    m.rayon, m.z_conduit = R, z
    return m
