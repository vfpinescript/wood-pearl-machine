"""17. Équipements du bâtiment : salle de contrôle, chemins de câbles, éclairage, extincteurs, eau, liant et air comprimé."""
import math
from common.forme import Machine


def salle_controle(cfg, d):
    """Salle vitrée avec pupitre et écrans. Origine : bord gauche, mur avant (y = 0)."""
    L, P, H = 5400, 2050, 2700
    m = Machine("salle_controle", "Salle de contrôle", 14, role="Conduite et surveillance de toute la ligne", masse_kg=2600, kw=4.0, origine="Europe", prix_keur=(45, 110),
                specs={"Surface": f"{L * P / 1e6:.1f} m²", "Équipement": "pupitre, 6 écrans, automate de supervision", "Alarmes": "étincelles, températures, niveaux, arrêts d'urgence", "Postes": "2"})
    y0, y1 = 100, P
    m.boite("Plancher technique", 0, L, y0, y1, 0, 60, "gris")
    n = 5
    for i in range(n + 1):
        x = min(max(L * i / n - 30, 0), L - 60)
        m.boite("Montant de cloison", x, x + 60, y1 - 60, y1, 60, H, "etape")
    for x in (0, L - 60):
        m.boite("Montant de cloison", x, x + 60, y0, y0 + 60, 60, H, "etape")
        m.boite("Soubassement", x + 10, x + 50, y0 + 60, y1 - 60, 60, 1000, "etape")
        m.boite("Vitrage", x + 24, x + 36, y0 + 60, y1 - 60, 1000, H - 60, "poly")
        m.boite("Lisse haute", x, x + 60, y0 + 60, y1 - 60, H - 60, H, "etape")
    m.boite("Lisse haute", 60, L - 60, y1 - 60, y1, H - 60, H, "etape")
    for i in range(n):
        a, b = L * i / n + 30, L * (i + 1) / n - 30
        if i == n - 1:
            m.boite("Porte vitrée", a + 10, b - 10, y1 - 40, y1 - 28, 70, 2100, "poly")
            m.boite("Cadre de porte", a, b, y1 - 55, y1 - 5, 2100, 2160, "capot")
            m.boite("Poignée", a + 95, a + 120, y1, y1 + 45, 950, 1150, "acier")
        else:
            m.boite("Soubassement", a, b, y1 - 50, y1 - 10, 60, 900, "etape")
            m.boite("Vitrage", a, b, y1 - 36, y1 - 24, 900, H - 60, "poly")
    with m.enveloppe():
        m.boite("Plafond", 0, L, y0, y1, H, H + 80, "etape")
    # pupitre et écrans, tournés vers la ligne
    m.boite("Pupitre", 500, 3900, 1180, 1780, 700, 760, "sombre")
    for x in (520, 1650, 2750, 3840):
        m.boite("Pied de pupitre", x, x + 40, 1230, 1740, 60, 700, "etape2")
    m.boite("Bandeau de pupitre", 500, 3900, 1740, 1780, 760, 860, "capot")
    for i in range(4):
        x = 640 + i * 800
        m.boite("Pied d'écran", x + 290, x + 350, 1600, 1660, 760, 900, "sombre")
        m.boite("Écran de conduite", x, x + 640, 1620, 1650, 900, 1270, "sombre")
        m.boite("Image de synoptique", x + 15, x + 625, 1612, 1620, 915, 1255, "ecran")
        for k in range(4):
            m.boite("Tracé de synoptique", x + 50 + k * 145, x + 150 + k * 145, 1608, 1612, 960 + (k * 53) % 120, 990 + (k * 53) % 120 + 60, "lampe" if k % 2 else "eau")
        m.boite("Clavier", x + 100, x + 540, 1290, 1430, 760, 780, "noir")
    for i in range(2):
        m.boite("Grand écran mural", 700 + i * 1700, 2250 + i * 1700, y0 + 10, y0 + 60, 1500, 2350, "sombre")
        m.boite("Image de supervision", 720 + i * 1700, 2230 + i * 1700, y0 + 60, y0 + 66, 1520, 2330, "ecran")
        for k in range(6):
            m.boite("Courbe de supervision", 780 + i * 1700 + k * 230, 960 + i * 1700 + k * 230, y0 + 66, y0 + 70, 1650 + (k * 137) % 420, 1668 + (k * 137) % 420, "lampe")
        x = 1500 + i * 1500
        m.cyl("Fauteuil, assise", (x, 900, 480), "z", 250, 80, "noir")
        m.boite("Fauteuil, dossier", x - 220, x + 220, 640, 700, 600, 1150, "noir")
        m.cyl("Fauteuil, pied", (x, 900, 110), "z", 30, 370, "acier")
        for a in range(5):
            t = 2 * math.pi * a / 5
            m.tube("Fauteuil, branche", (x, 900, 110), (x + 280 * math.cos(t), 900 + 280 * math.sin(t), 90), 18, "acier")
    m.cyl("Arrêt d'urgence général", (3700, 1500, 760), "z", 45, 60, "arret")
    for i in range(2):
        m.boite("Baie d'automate", 4250, 4900, 150 + i * 620, 740 + i * 620, 60, 2100, "sombre")
        for k in range(8):
            m.boite("Module d'automate", 4242, 4250, 210 + i * 620, 680 + i * 620, 400 + k * 190, 540 + k * 190, "etape2")
    for i in range(3):
        m.boite("Luminaire", 700 + i * 1600, 1700 + i * 1600, 900, 1050, H - 40, H, "lampe")
    m.aru(4600, P + 80, 1250, face="y", poteau=False)
    return m


def reseaux(cfg, d, l):
    """Chemins de câbles, éclairage, eau, liant, air comprimé et extincteurs. Coordonnées du hall. l : points utiles fournis par l'implantation."""
    h = cfg["hall"]
    L, W, H = h["longueur"], h["largeur"], h["hauteur"]
    m = Machine("reseaux", "Réseaux et éclairage du hall", 14, role="Distribue l'électricité, l'eau, le liant et l'air comprimé", masse_kg=9500, kw=9.6, kw_absorbe=9.6, origine="Local", prix_keur=(180, 420),
                specs={"Éclairage": "48 projecteurs LED de 200 W, IP65, zone 22", "Câbles": "chemins galvanisés, reliés à la terre", "Air comprimé": "7 bar, boucle Ø 60", "Eau": "Ø 50, compteur général", "Liant": "Ø 40, calorifugé, à 60 °C"})
    m.aspiration = False
    # chemins de câbles : trois lignes et descentes vers les machines
    zc = 5250
    y1, ya, yb = h["y_procede"], h["y_ligne_1"], h["y_ligne_2"]
    lignes = [((1000, W - 450, zc), (L - 20200, W - 450, zc)), ((1000, 2350, 4850), (L - 19500, 2350, 4850)), ((11500, (ya + yb) / 2, 5650), (min(L - 19500, cfg["implantation"]["rayonnage"] - 3300), (ya + yb) / 2, 5650))]
    for a, b in lignes:
        m.chemin_cables([a, b], 400, "haut")
        n = int((b[0] - a[0]) / 3500)
        for i in range(n + 1):
            x = a[0] + 400 + i * (b[0] - a[0] - 800) / n
            if a[1] > W - 1000:
                m.boite("Console de chemin de câbles", x - 25, x + 25, a[1] - 220, W, a[2] - 60, a[2], "galva2", "haut")
            else:
                for s in (-1, 1):
                    m.boite("Suspente de chemin de câbles", x - 10, x + 10, a[1] + s * 215 - 10, a[1] + s * 215 + 10, a[2] - 40, H - 300, "acier")
                m.boite("Berceau de chemin de câbles", x - 20, x + 20, a[1] - 225, a[1] + 225, a[2] - 50, a[2], "galva2", "haut")
    for x, y, z in l["descentes"]:
        m.chemin_cables([(x, y, z), (x, y, 4850 if y < 3500 else zc)], 100)
    # éclairage : projecteurs suspendus
    for i in range(12):
        for j in range(4):
            x, y = L * (i + .5) / 12, W * (j + .5) / 4
            m.boite("Projecteur LED", x - 190, x + 190, y - 150, y + 150, H - 700, H - 620, "sombre", "haut")
            m.boite("Diffuseur de projecteur", x - 170, x + 170, y - 130, y + 130, H - 712, H - 700, "lampe", "haut")
            for k in range(6):
                m.boite("Ailette de projecteur", x - 175 + k * 62, x - 165 + k * 62, y - 140, y + 140, H - 620, H - 570, "sombre", "haut")
            m.boite("Suspente de projecteur", x - 5, x + 5, y - 5, y + 5, H - 620, H - 60, "acier", "haut")
    # eau et liant : de la station vers le mélangeur et les assiettes
    for nom, z, y, coul, src, cons in (("Tuyauterie d'eau", 4700, W - 700, "eau", l["eau"], l["conso_eau"]), ("Tuyauterie de liant", 4480, W - 860, "liant", l["liant"], l["conso_liant"])):
        r = 28
        xs = [src[0]] + [c[0] for c in cons]
        m.tuyau(nom, [src, (src[0], y, src[2]), (src[0], y, z)], r, coul)
        m.tuyau(nom, [(min(xs) - 60, y, z), (max(xs) + 60, y, z)], r, coul)
        for cx, cy, cz in cons:
            m.tuyau(nom, [(cx, y, z), (cx, cy, z), (cx, cy, cz)], 20, coul, False)
            m.vanne((cx, (y + cy) / 2, z), "y", 20)
    # air comprimé : boucle le long du mur avant, piquages vers le conditionnement et le filtre
    x0, xa = l["air"][0], l["air"][1]
    m.tuyau("Air comprimé", [(x0, 300, 2300), (x0, 300, 5100), (min(xa) - 300, 300, 5100)], 30, "air")
    for x in xa:
        m.tuyau("Air comprimé", [(x, 300, 5100), (x, l["air_y"], 5100), (x, l["air_y"], 2350)], 16, "air", False)
        m.cyl("Filtre régulateur d'air", (x, l["air_y"], 2150), "z", 38, 200, "capot")
    # extincteurs avec panneau
    for x, y, face in l["extincteurs"]:
        s = {"y": 1, "-y": -1}.get(face, 0)
        t = {"x": 1, "-x": -1}.get(face, 0)
        m.cyl("Extincteur", (x + t * 110, y + s * 110, 450), "z", 85, 480, "arret")
        m.cyl("Tête d'extincteur", (x + t * 110, y + s * 110, 930), "z", 30, 90, "noir")
        m.boite("Support d'extincteur", x - (8 if t else 110), x + (8 if t else 110), y - (8 if s else 110), y + (8 if s else 110), 420, 1100, "blanc")
        m.boite("Panneau d'extincteur", x - (6 if t else 130), x + (6 if t else 130), y - (6 if s else 130), y + (6 if s else 130), 1900, 2160, "arret")
    return m
