"""13. Aspiration centrale : filtre à manches extérieur, ventilateur et réseau de conduits."""
import math
from common.forme import Machine


def filtre(cfg, d):
    """Filtre à manches. Origine : bord gauche ; évents côté +y, vers la zone interdite."""
    A = d["filtre_m2"]
    m = Machine("filtre", "Filtre à manches et ventilateur", 13, role="Capte les poussières de toute la ligne", masse_kg=5200, kw=d["kw_aspiration"] + 1.9,
                kw_absorbe=d["kw_aspiration"] * .85, origine="Europe", prix_keur=(60, 140),
                specs={"Débit": f"{d['aspiration_m3_h']} m³/h", "Surface filtrante": f"{A:.0f} m²", "Ventilateur": f"{d['kw_aspiration']:g} kW, côté air propre",
                       "Sécurité": "évents d'explosion vers une zone interdite, clapet anti-retour, écluse rotative"})
    L, l = 3600, 2400
    m.chassis(0, L, -l / 2, l / 2, 0, 2500, 140, nx=3)
    m.boite("Caisson à manches", 0, L, -l / 2, l / 2, 2500, 6300)
    m.boite("Plénum d'air propre", 0, L, -l / 2, l / 2, 6300, 7000, "capot")
    for x in range(3):
        m.boite("Raidisseur", L * (x + 1) / 4 - 40, L * (x + 1) / 4 + 40, -l / 2 - 60, l / 2 + 60, 2500, 7000, "etape2")
    m.tremie("Trémie à poussières", (0, L, -l / 2, l / 2), 2500, (L / 2 - 300, L / 2 + 300, -200, 200), 1150, "etape2")
    m.cyl("Écluse rotative", (L / 2 - 200, 0, 1000), "x", 190, 400, "sombre")
    m.moteur((L / 2 + 200, 0, 1000), "x", 1.1, "Moteur d'écluse")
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
    m.cyl("Volute de ventilateur", (xv, -230, 1150), "y", 720, 460, "etape")
    m.moteur((xv, 230, 1150), "y", d["kw_aspiration"])
    m.conduit("Conduit d'air propre", [(L, 0, 6650), (xv, 0, 6650), (xv, 0, 1800)], 330)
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
    y, z = 11150, 6900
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
        m.cyl("Registre de réglage", (p[0], p[1], (p[2] + z) / 2), "z", r + 30, 60, "gris")
    H = cfg["hall"]["largeur"]
    xf, yf, zf = p_filtre
    m.conduit("Conduit vers le filtre", [(x_filtre, y, z), (x_filtre, H + 900, z), (x_filtre, H + 900, zf), (xf, H + 900, zf), (xf, yf, zf)], R)
    m.boite("Clapet anti-retour d'explosion", x_filtre - R - 60, x_filtre + R + 60, H - 1000, H - 550, z - R - 60, z + R + 60, "event")
    xs = [t[0][0] for t in pr]
    x = min(xs) + 1500
    while x < max(xs):
        m.boite("Suspente", x - 12, x + 12, y - 12, y + 12, z, 7600, "acier")
        x += 5000
    m.fiche["specs"] = {"Débit total": f"{total:.0f} m³/h", "Points captés": f"{len(pr)}", "Vitesse": f"{v} m/s", "Conduit principal": f"Ø {2 * R:.0f} mm à la sortie"}
    m.rayon, m.z_conduit = R, z
    return m


def air_chaud(cfg, d, p):
    """Conduit d'air chaud entre la cogénération existante et le sécheur. p = bride du sécheur, coordonnées du hall."""
    c = cfg["cogeneration"]
    m = Machine("air_chaud", "Arrivée d'air chaud de la cogénération", 5, role="Raccord en attente vers la cogénération existante", masse_kg=900, origine="Europe", prix_keur=(15, 40),
                specs={"Air": f"{d['secheur_air']:.0f} m³/h à {c['temperature_air']} °C (capacité mécanique)", "Puissance disponible": f"{c['puissance_mw']:g} MW (valeur par défaut)",
                       "À confirmer": "chiffres réels de la cogénération"})
    x, y, z = p
    H = cfg["hall"]["largeur"]
    m.conduit("Conduit d'air chaud calorifugé", [(x, y, z), (x, H + 2600, z)], 480, "calorifuge")
    m.anneau("Bride en attente", (x, H + 2600, z), "y", 580, 480, 50, "sombre")
    m.boite("Registre d'isolement", x - 560, x + 560, H + 900, H + 1200, z - 560, z + 560, "gris")
    m.moteur((x + 560, H + 1050, z), "x", 0.37, "Servomoteur")
    for yy in (H + 700, H + 2100):
        for s in (-1, 1):
            m.boite("Support de conduit", x + s * 420 - 50, x + s * 420 + 50, yy, yy + 100, 0, z - 230, "chassis")
        m.boite("Berceau de conduit", x - 470, x + 470, yy, yy + 100, z - 560, z - 470, "chassis")
    return m


def cheminees(cfg, d, pts, r):
    """Rejets d'air humide du sécheur, à travers la toiture."""
    m = Machine("cheminees", "Cheminées d'air humide du sécheur", 5, role="Rejette l'air humide au-dessus du toit", masse_kg=600, origine="Europe", prix_keur=(8, 20),
                specs={"Rejet": "à 2 m au-dessus de la toiture", "À vérifier": "dépoussiérage et autorisation de rejet"})
    h = cfg["hall"]["hauteur"] + 2300
    for x, y, z in pts:
        m.cyl("Cheminée", (x, y, z), "z", r, h - z, "conduit")
        m.cyl("Chapeau de cheminée", (x, y, h + 250), "z", r * 1.5, 220, "conduit", r2=60)
        for s in ((r, 0), (-r, 0), (0, r), (0, -r)):
            m.boite("Patte", x + s[0] * .95 - 12, x + s[0] * .95 + 12, y + s[1] * .95 - 12, y + s[1] * .95 + 12, h - 60, h + 260, "acier")
    return m
