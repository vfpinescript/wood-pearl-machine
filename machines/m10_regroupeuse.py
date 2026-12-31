"""10. Encaisseuse : forme une caisse, y dépose trois boîtes côte à côte et la ferme. Origine : bord gauche, axe y."""
import math
from common.colisage import dessin_boite, dessin_caisse, dessin_colis
from common.forme import Machine
from machines.m09_remplissage import Z, convoi, convoyeur_rouleaux


def construire(cfg, d):
    e = cfg["emballage"]
    c, b, n = e["colis"], e["boite"], e["boites_par_colis"]
    par_h = d["n"]["colis_h"] / cfg["cadences"]["lignes"]
    LP, HP, ep = d["caisses"]["a_plat"]
    xm0, xm1 = 1240, 2440                                  # magasin de caisses à plat
    stock = int((xm1 - xm0) / ep)
    m = Machine("regroupeuse", "Encaisseuse", 10, role=f"Forme une caisse, y emboîte {n} boîtes côte à côte et la ferme", masse_kg=2300, kw=7.5, origine="Europe ou Chine", prix_keur=(70, 160),
                specs={"Cadence": f"{cfg['cadences']['regroupeuse_colis_h']} caisses/h par ligne, {par_h:.0f} nécessaires à {cfg['capacite']['nominale_t_h']:g} t/h", "Caisse": f"{c['longueur']} × {c['largeur']} × {c['hauteur']} mm hors tout, {n} boîtes, {c['masse_kg']:.1f} kg de produit",
                       "Carton": f"{c['epaisseur_carton']:g} mm, caisse américaine livrée à plat ({LP} × {HP} mm)", "Magasin": f"{stock} caisses à plat, soit {stock / par_h * 60:.0f} min", "Fermeture": "rabats collés à chaud", "Consommation": f"environ {d['caisses']['palettes_jour']:.0f} palettes de caisses à plat par jour pour les deux lignes"})
    larg, L = c["largeur"] + 60, 2500
    convoyeur_rouleaux(m, 0, L, larg, Z)
    xg, xc = 560, 1400                                     # groupe de trois boîtes, caisse ouverte
    pas = b["largeur"] + 1
    # ---------- bâti et capots ----------
    H = 2150
    for x in (240, 1080, 2300):
        for y in (-520, 440):
            m.boite("Montant", x, x + 80, y, y + 80, 0, H, "chassis")
            m.platine(x + 40, y + 40, 0, 170, 12, 14)
    for y in (-520, 440):
        m.boite("Longeron haut", 240, 2380, y, y + 80, H, H + 80, "chassis")
    for x in (240, 1080, 2300):
        m.boite("Traverse haute", x, x + 80, -440, 440, H, H + 80, "chassis")
    m.boite("Toit", 220, 2400, -540, 540, H + 80, H + 110, "capot")
    for a, z in ((320, 1080), (1160, 2300)):
        m.boite("Capot transparent", a, z, -520, -508, 1010, H - 20, "poly")
        m.boite("Soubassement", a, z, -520, -508, 100, 740)
    m.boite("Capot transparent", 320, 1080, 508, 520, 1010, H - 20, "poly")
    m.boite("Soubassement", 320, 1080, 508, 520, 100, 740)
    # ---------- groupage : butée et trois boîtes serrées ----------
    m.boite("Butée de groupage", xg + 1.5 * pas + 4, xg + 1.5 * pas + 16, -150, 150, Z + 5, Z + 120, "inox")
    m.cyl("Vérin de butée", (xg + 1.5 * pas + 10, 0, Z - 210), "z", 26, 180, "inox")
    # ---------- portique de dépose : la pince prend le groupe et le descend dans la caisse ----------
    for y in (-330, 270):
        m.boite("Rail de dépose", 330, 1960, y, y + 60, 1930, 2000, "sombre")
        m.rang_vis((380, y + 30, 2000), (1900, y + 30, 2000), "z", 300, 10)
    with m.mobile("depose_x", (0, 0, 0), (1, 0, 0), 0, type="depose", part="x", dx=xc - xg, dz=290, c=5.0):
        m.boite("Chariot de dépose", xg - 200, xg + 200, -350, 350, 2000, 2060, "etape2")
        m.moteur((xg + 200, -200, 2030), "x", 0.75, "Moteur de dépose")
    with m.mobile("depose_z", (0, 0, 0), (1, 0, 0), 0, type="depose", part="z", dx=xc - xg, dz=290, c=5.0):
        m.boite("Mât de dépose", xg - 60, xg + 60, -60, 60, 1330, 2110, "acier")
        m.boite("Plateau à ventouses", xg - 285, xg + 285, -175, 175, 1290, 1330, "etape2")
        for i in range(n):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    x, y = xg + (i - 1) * pas + sx * 45, sy * 110
                    m.cyl("Tige de ventouse", (x, y, Z + b["hauteur"] + 304), "z", 9, 1290 - Z - b["hauteur"] - 304 if 1290 > Z + b["hauteur"] + 304 else 10, "inox")
                    m.cyl("Ventouse", (x, y, Z + b["hauteur"] + 290), "z", 26, 16, "noir")
    with m.mobile("depose_b", (0, 0, 0), (1, 0, 0), 0, type="depose", part="b", dx=xc - xg, dz=290, c=5.0):
        for i in range(n):                                 # groupe tenu par les ventouses
            dessin_boite(m, cfg, xg + (i - 1) * pas, 0, Z + 290)
    # ---------- formeuse : magasin de caisses à plat, bras à ventouses, volets de fond ----------
    y0, z0 = 560, 780
    m.boite("Table du magasin", xm0 - 40, xm1 + 20, y0, y0 + LP + 40, z0 - 40, z0, "etape2")
    for x in (xm0 + 20, xm1 - 80):
        for y in (y0 + 40, y0 + LP - 60):
            m.boite("Pied de magasin", x, x + 60, y, y + 60, 0, z0 - 40, "chassis")
            m.platine(x + 30, y + 30, 0, 130, 10, 10, 2)
    k = 0
    x = xm0 + 90
    while x < xm1 - 30:                                    # paquets de 10 caisses debout
        m.boite("Caisses à plat", x, x + 10 * ep - 2, y0 + 20, y0 + 20 + LP, z0, z0 + HP, "carton" if k % 2 else "carton2")
        x, k = x + 10 * ep, k + 1
    for y in (y0 + 2, y0 + LP + 26):
        m.boite("Guide de magasin", xm0, xm1, y, y + 12, z0 + 60, z0 + 110, "acier")
    m.boite("Poussoir de magasin", xm1 - 26, xm1 - 6, y0 + 250, y0 + 800, z0 + 10, z0 + 380, "etape2")
    with m.mobile("bras", (xm0 - 30, y0 + 80, 0), "z", 0, type="oscille", a=38, v=.2):
        m.boite("Bras de prise de caisse", xm0 - 50, xm0 - 20, y0 + 60, y0 + 560, z0 + 200, z0 + 260, "etape2")
        for y in (y0 + 160, y0 + 340, y0 + 520):
            m.cyl("Ventouse", (xm0 - 20, y, z0 + 230), "x", 24, 40, "noir")
    m.cyl("Pivot de bras", (xm0 - 35, y0 + 80, z0 - 40), "z", 26, 420, "sombre")
    m.moteur((xm0 - 35, y0 + 80, z0 - 40), "-z", 0.55, "Moteur de bras")
    # ---------- fermeture : plieurs, colle, presse ----------
    m.boite("Pont de collage", 1760, 1880, -300, 300, 1330, 1420, "etape2")
    for y in (-300, 260):
        m.boite("Pied de pont de collage", 1780, 1860, y, y + 40, Z + 30, 1330, "etape2")
    with m.menu():
        for y in (-120, -40, 40, 120):
            m.cyl("Buse de colle", (1820, y, 1240), "z", 11, 90, "cuivre")
    for s in (-1, 1):
        m.barre("Plieur de rabat", (1660, s * 330, Z + 330), (2000, s * 120, Z + c["hauteur"] + 14), 40, 6, "inox")
    m.boite("Presse-rabats", 1960, 2280, -190, 190, Z + c["hauteur"] + 8, Z + c["hauteur"] + 26, "acier")
    for x in (2030, 2210):
        m.cyl("Vérin de presse", (x, 0, Z + c["hauteur"] + 26), "z", 24, 460, "inox")
    m.boite("Pont de presse", 1980, 2260, -440, 440, Z + c["hauteur"] + 486, Z + c["hauteur"] + 546, "etape2")
    m.boite("Réservoir de colle", 1700, 1960, -420, -200, H + 110, H + 360, "gris")
    m.flexible("Flexible chauffant de colle", [(1830, -300, H + 180), (1950, -480, H + 60), (1880, -420, 1700), (1820, -200, 1420)], 13)
    # ---------- boîtes et caisses ----------
    with m.mobile("convoi", (0, 0, 0), "z", 0, type="statique"):
        dessin_boite(m, cfg, 110, 0, Z)
        for i in range(n):
            dessin_boite(m, cfg, xg + (i - 1) * pas, 0, Z)
        for i in range(n):
            dessin_boite(m, cfg, xc + (i - 1) * pas, 0, Z + 2 * c["epaisseur_carton"])
        dessin_colis(m, cfg, 2120, 0, Z)
    dessin_caisse(m, cfg, xc, 0, Z, pleine=False)
    convoi(m, cfg, 0, xg + 100, 0, Z)
    convoi(m, cfg, 1800, L, 0, Z, 3)
    for x, t in ((xg, "presence"), (xc, "presence"), (2350, "presence")):
        m.capteur(t, (x, -230, Z + 60), "-y")
    m.capteur("temperature", (1830, -310, H + 360), "z")
    m.trappe((700, 520, 420), "y", 500, 420)
    m.moteur((1300, -250, 480), "-y", 1.5)
    m.panneautage("z", H + 110, 220, 2400, -540, 540, 2, 1, 40, 4, "sombre", 220)
    for x in (280, 1120, 2340):
        for y, s in ((-480, 1), (480, -1)):
            m.gousset((x, y + s * 40, H), (0, s, 0), (0, 0, -1), 150, 10)
    with m.menu():
        for a in (420, 960, 1260, 2180):
            m.boite("Charnière de capot", a - 25, a + 25, -528, -512, H - 60, H - 20, "inox")
        for a in (640, 1660):
            m.boite("Poignée de capot", a, a + 140, -544, -520, 1300, 1322, "noir")
        m.boite("Chaîne porte-câbles", 420, 1500, 350, 400, 2010, 2060, "noir")
        m.boite("Ilot d'électrovannes", 900, 1060, 440, 500, 1500, 1700, "sombre")
        for i in range(5):
            m.cyl("Raccord pneumatique", (920 + i * 30, 440, 1600), "-y", 8, 18, "capot")
    m.flexible("Flexible d'air", [(980, 420, 1600), (900, 330, 1800), (760, 200, 1900), (xg, 80, 1950)], 6, "capot")
    m.aru(350, -680)
    m.armoire(60, 700, face="y", h=1700, larg=450)
    m.ports.update(entree=(0, 0, Z), sortie=(L, 0, Z))
    return m
