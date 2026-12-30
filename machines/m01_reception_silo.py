"""1. Réception, stockage amont (24 h) et silo tampon avec vis d'extraction. Tout est à l'extérieur."""
import math
from cadquery import Solid, Vector
from common.forme import Machine

X_ELEVATEUR = -1450     # axe de l'élévateur des broyeurs, contre le mur gauche


def _silo(m, x, y, r, z0, z1, toit):
    """Virole, viroles de renfort, toit conique, garde-corps de toit et évents."""
    with m.enveloppe():
        m.anneau("Virole de silo", (x, y, z0), "z", r, r - 14, z1 - z0, "galva")
    n = max(2, round((z1 - z0) / 1500))
    for i in range(n + 1):
        m.anneau("Cercle de renfort", (x, y, z0 + (z1 - z0 - 60) * i / n), "z", r + 35, r - 10, 60, "galva2")
    m.cyl("Toit conique", (x, y, z1), "z", r, toit, "acier", r2=r * 0.28)
    with m.menu():                                                # viroles soudées, joints verticaux décalés, nervures de toit, trou d'homme
        nv = max(2, round((z1 - z0) / 1500))
        for i in range(nv):
            za, zb = z0 + (z1 - z0) * i / nv, z0 + (z1 - z0) * (i + 1) / nv
            for k in range(6):
                a = 2 * math.pi * (k + (i % 2) * .5) / 6
                m.boite("Joint de virole", x + (r + 1) * math.cos(a) - 9, x + (r + 1) * math.cos(a) + 9, y + (r + 1) * math.sin(a) - 9, y + (r + 1) * math.sin(a) + 9, za + 30, zb - 30, "galva2")
        for k in range(16):
            a = 2 * math.pi * k / 16
            m.barre("Nervure de toit", (x + r * math.cos(a), y + r * math.sin(a), z1 + 12), (x + r * .28 * math.cos(a), y + r * .28 * math.sin(a), z1 + toit + 12), 40, 24, "galva2")
    for k in range(24):
        a = 2 * math.pi * k / 24
        m.vis_hexa((x + (r + 22) * math.cos(a), y + (r + 22) * math.sin(a), z1 - 2), "z", 16)
    m.piquage((x - r * .12, y - r * .12, z1 + toit + 60), "z", r * .07, "Trou d'homme", 140, "galva2")
    m.cyl("Platine de toit", (x, y, z1 + toit), "z", r * 0.28, 60, "acier")


def _event_toit(m, x, y, r, z1, toit, n):
    """Évents posés sur le toit, à mi-pente."""
    for i in range(n):
        a = 2 * math.pi * i / n + math.pi / n
        rr = r * 0.66
        z = z1 + toit * (r - rr) / (r * 0.72)
        px, py = x + rr * math.cos(a), y + rr * math.sin(a)
        c = r * 0.19
        m.boite("Rehausse d'évent", px - c, px + c, py - c, py + c, z - toit * .3, z + 130, "acier")
        m.event(px, py, z + 130, "z", 2 * c + 60, 2 * c + 60)


def fosse(cfg, d):
    """Trémie de déchargement des camions. Origine : bord gauche, axe y."""
    m = Machine("fosse_reception", "Fosse de réception des camions", 1, role="Déchargement de la farine livrée en vrac",
                masse_kg=4500, kw=7.5, origine="Europe", prix_keur=(50, 100),
                specs={"Livraisons": f"environ {d['camions_jour']:.0f} camions de 90 m³ par jour", "Extraction": "transporteur à chaîne"})
    m.boite("Dalle de réception", 0, 5200, -2600, 2600, 0, 60, "beton")
    m.boite("Cadre de trémie", 500, 4300, -1900, 1900, 60, 160, "chassis")
    m.boite("Fond de trémie", 620, 4180, -1780, 1780, 100, 120, "noir")
    for i in range(18):
        m.boite("Grille de trémie", 640 + i * 200, 670 + i * 200, -1780, 1780, 120, 175, "caillebotis")
    for y in (-1900, 1900):
        m.boite("Bavette anti-poussière", 500, 4300, y - 40, y + 40, 160, 1500)
        for x in (500, 2400, 4220):
            m.boite("Poteau", x, x + 80, y - 60, y + 60, 60, 2900, "chassis")
    m.boite("Hotte de captage", 460, 4340, -1960, 1960, 2900, 3050)
    for y in (-1300, 1300):
        m.boite("Butée de camion", 180, 330, y - 350, y + 350, 60, 260, "noir")
    m.boite("Carter d'extracteur", 4300, 5000, -350, 350, 60, 760)
    m.moteur((4700, 350, 450), "y", 7.5)
    m.panneautage("-y", -1960, 460, 4340, 2900, 3050, 4, 1, 40, 4, "etape2", 300)
    m.rang_vis((560, -1850, 160), (4240, -1850, 160), "z", 400, 16)
    m.rang_vis((560, 1850, 160), (4240, 1850, 160), "z", 400, 16)
    for y in (-1900, 1900):
        for x in (540, 2440, 4260):
            m.platine(x, y, 60, 220, 14, 16)
    with m.menu():
        for y in (-1980, 1980):
            m.boite("Bande réfléchissante", 500, 4300, y - 4, y + 4, 1380, 1470, "secu")
        m.boite("Feu de quai", 340, 460, -2140, -2020, 2000, 2360, "sombre")
        m.cyl("Feu vert", (340, -2080, 2100), "-x", 45, 12, "vert")
        m.cyl("Feu rouge", (340, -2080, 2260), "-x", 45, 12, "arret")
    m.aru(5000, -2200)
    m.panneau_ex(2400, -1960, 2300)
    m.atex(21, 500, 4300, -1900, 1900, 160, 1500)
    m.atex(22, -800, 5100, -2700, 2700, 0, 2900)
    m.capteur("niveau", (3600, -1900, 900), "-y")
    m.capteur("presence", (300, -2100, 700), "x")
    m.trappe((4650, -350, 420), "-y", 420, 420)
    with m.mobile("chaine", (0, 0, 0), (1, 0, 0), 0, type="vibre", v=.2, amp=300):
        for i in range(7):
            m.boite("Barrette d'extracteur", 800 + i * 480, 860 + i * 480, -1500, 1500, 124, 160, "acier")
    m.effet("chute", p=[2400, 0, 2300], p1=[2400, 0, 180], l=2600, m="farine")
    m.ports.update(sortie=(5000, 0, 420), entree=(2400, 0, 1200))
    return m


def stockage_amont(cfg, d):
    """Deux silos à fond plat avec extraction rotative. Origine : axe commun des silos."""
    sa = cfg["stockage_amont"]
    n, r = sa["nombre_silos"], sa["diametre"] / 2
    v = d["amont_m3"] / n
    h = v * 1e9 / (math.pi * r * r)
    ecart = r + 750
    z0 = 1700
    m = Machine("stockage_amont", "Stockage amont de farine (24 h)", 1, role="Réserve de farine avant le silo tampon",
                masse_kg=round(n * (2 * math.pi * r * h * 5 + math.pi * r * r * 14) / 1e9 * 7850 * 1.35, -2), kw=n * 11.0,
                origine="Europe", prix_keur=(350, 700),
                specs={"Volume utile": f"{d['amont_m3']:.0f} m³ ({n} × {v:.0f} m³)", "Contenance": f"{d['amont_t']:.0f} t",
                       "Autonomie": f"{sa['autonomie_h']} h à {cfg['capacite']['nominale_t_h']:g} t/h", "Extraction": "vis rotative sur fond plat",
                       "Sécurité": "évents en toiture, sondes de température"})
    for s in (-1, 1):
        y = s * ecart
        m.cyl("Jupe de silo", (0, y, 0), "z", r - 60, z0, "beton")
        m.cyl("Farine dans le silo", (0, y, z0 + 30), "z", r - 60, h * .7, "billes")
        with m.mobile(f"extracteur{s}", (0, y, 0), "z", 1.5):
            m.tube("Bras extracteur", (0, y, z0 + 60), (r - 300, y, z0 + 60), 120, "acier")
        m.trappe((0, y - (r - 60) if s < 0 else y + r - 60, 900), "-y" if s < 0 else "y", 700, 900)
        m.capteur("niveau", (r * .3, y, z0 + h + 1000), "z")
        _silo(m, 0, y, r, z0, z0 + h, 1300)
        _event_toit(m, 0, y, r, z0 + h, 1300, 4)
        zt = z0 + h + 1360
        m.boite("Goulotte de sortie", -300, 300, s * 330, s * 950, 700, 1500, "acier")
        m.moteur((0, s * (ecart + r - 80), 900), "y" if s > 0 else "-y", 11)
        m.echelle(-(r + 260), y, 0, z0 + h + 1100)
        rr = r - 120
        pts = [(rr * math.cos(a), y + rr * math.sin(a)) for a in [2 * math.pi * k / 14 for k in range(14)]]
        m.garde_corps(pts, z0 + h + 30, ferme=True)
        for k in (1, 2, 3):
            m.cyl("Sonde de température", (r * .5, y + s * r * .86, z0 + h * k / 4), "y" if s > 0 else "-y", 45, 200, "gris")
        m.panneau_ex(-r * .75, -abs(y) - r * .66 - 40 if s < 0 else y - r * .66 - 40, 2300, c=420)
        m.atex(20, -r * .7, r * .7, y - r * .7, y + r * .7, z0 + 20, z0 + h)
        m.atex(22, -r * .8, r * .8, y - r * .8, y + r * .8, z0 + h + 100, z0 + h + 3000)
        m.ports[f"entree{1 if s < 0 else 2}"] = (0, y, zt)
    m.aru(r + 350, -1500, face="x")
    m.ports["sortie"] = (0, 0, 700)
    m.fiche["specs"]["Hauteur"] = f"{(z0 + h + 1360) / 1000:.1f} m"
    m.hauteur_entree = z0 + h + 1360
    return m


def liaison_pellets(cfg, d):
    """Remplace le stockage amont : raccord sur une ligne de pellets existante."""
    m = Machine("liaison_pellets", "Raccord à la ligne de pellets existante", 1, role="Prélève la farine en continu sur une ligne existante",
                masse_kg=900, kw=2.2, origine="Europe", prix_keur=(20, 45),
                specs={"Débit": f"{d['a']['farine']:.1f} t/h ({d['a']['farine_m3_h']:.0f} m³/h)", "À vérifier": "surplus de farine disponible sur la ligne"})
    m.boite("Trémie de raccordement", 0, 1200, -500, 500, 2200, 3300)
    m.anneau("Bride de raccordement", (-60, 0, 2750), "x", 430, 300, 60, "gris")
    m.cyl("Conduit d'arrivée", (-700, 0, 2750), "x", 300, 640, "conduit")
    m.chassis(0, 1200, -500, 500, 0, 2200, 100)
    m.boite("Vanne de dérivation", 350, 850, -700, -500, 2500, 3000, "gris")
    m.tremie("Trémie basse", (100, 1100, -400, 400), 2200, (400, 800, -200, 200), 1500)
    m.aru(1500, -900)
    m.ports["sortie"] = (600, 0, 1500)
    m.atex(22, -800, 1700, -1000, 1000, 1300, 3700)
    return m


def silo_tampon(cfg, d):
    """Silo tampon sur pieds, vis d'extraction. Origine : axe du silo."""
    s = cfg["silo_tampon"]
    r, rb = s["diametre"] / 2, 260
    lv = X_ELEVATEUR - 320 - cfg["implantation"]["silo_tampon"]     # la vis va jusqu'à l'élévateur
    zc0, hc = 1400, (r - rb) * math.tan(math.radians(62))
    vc = math.pi * hc / 3 * (r * r + r * rb + rb * rb)
    h = (s["volume_m3"] * 1e9 - vc) / (math.pi * r * r)
    z1 = zc0 + hc
    m = Machine("silo_tampon", "Silo tampon et vis d'extraction", 1, role="Régule l'alimentation des broyeurs",
                masse_kg=6800, kw=9.5, origine="Europe", prix_keur=(70, 130),
                specs={"Volume": f"{s['volume_m3']} m³", "Autonomie": f"{d['tampon_h'] * 60:.0f} min à {cfg['capacite']['nominale_t_h']:g} t/h",
                       "Extraction": "dévoûteur 4 kW + vis 5,5 kW", "Sécurité": "4 évents en toiture, niveau haut et bas"})
    with m.enveloppe():
        m.ajoute("Cône de silo", Solid.makeCone(rb, r, hc, Vector(0, 0, zc0)), "galva")
    m.cyl("Farine dans le silo", (0, 0, z1), "z", r - 40, h * .6, "billes")
    m.ajoute("Farine dans le cône", Solid.makeCone(rb - 20, r - 40, hc - 20, Vector(0, 0, zc0 + 15)), "billes")
    _silo(m, 0, 0, r, z1, z1 + h, 700)
    _event_toit(m, 0, 0, r, z1 + h, 700, 4)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        x, y = (r + 60) * math.cos(a), (r + 60) * math.sin(a)
        m.boite("Pied de silo", x - 90, x + 90, y - 90, y + 90, 0, z1 + 900, "chassis")
        m.boite("Platine", x - 200, x + 200, y - 200, y + 200, 0, 25, "chassis")
        for a_ in (-150, 150):
            for b_ in (-150, 150):
                m.vis_hexa((x + a_, y + b_, 25), "z", 24, 30)
    c = (r + 60) * math.cos(math.pi / 4)
    for z in (900, z1 - 200):
        for t in (-c, c):
            m.barre("Ceinture", (-c, t, z), (c, t, z), 90, 120, "chassis")
            m.barre("Ceinture", (t, -c, z), (t, c, z), 90, 120, "chassis")
    m.cyl("Dévoûteur", (0, 0, 1050), "z", 330, 350, "acier")
    m.moteur((0, -330, 1220), "-y", 4)
    with m.enveloppe():
        m.cyl("Vis d'extraction", (-500, 0, 850), "x", 190, 500 + lv, "acier")
    with m.mobile("vis", (0, 0, 850), "x", 40):
        m.cyl("Arbre de vis", (-490, 0, 850), "x", 40, 480 + lv, "acier")
        for i in range(int((lv + 400) / 210)):
            t = i * 2.1
            m.cyl("Spire de vis", (-400 + i * 210, 0, 850), (.92, .39 * math.cos(t), .39 * math.sin(t)), 165, 7, "acier")
    m.cyl("Bride", (lv - 40, 0, 850), "x", 225, 40, "etape2")
    if lv > 3000:
        m.boite("Support de vis", lv - 700, lv - 620, -60, 60, 0, 670, "chassis")
    m.boite("Trémie de vis", -260, 260, -200, 200, 880, 1060, "acier")
    m.moteur((-500, 0, 850), "-x", 5.5)
    m.echelle(-(r + 260), 0, 0, z1 + h + 1100)
    rr = r - 90
    m.garde_corps([(rr * math.cos(a), rr * math.sin(a)) for a in [2 * math.pi * k / 10 for k in range(10)]], z1 + h + 30, ferme=True)
    for z in (z1 + 300, z1 + h - 300):
        m.cyl("Sonde de niveau", (r * .7, -r * .7, z), (1, -1, 0), 50, 260, "gris")
    m.cyl("Filtre d'évent", (60, 420, z1 + h + 760), "z", 180, 500, "blanc")
    m.panneau_ex(0, -r - 60, z1 + 1200, c=420)
    m.aru(1300, -2100)
    m.atex(20, -r * .7, r * .7, -r * .7, r * .7, z1, z1 + h)
    m.atex(22, -r, r, -r, r, z1 + h + 100, z1 + h + 2400)
    m.ports.update(entree=(200, 0, z1 + h + 760), sortie=(lv, 0, 850))
    m.fiche["specs"]["Hauteur"] = f"{(z1 + h + 760) / 1000:.1f} m"
    return m
