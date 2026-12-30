"""5. Sécheur à bande à plusieurs étages, avec zone de croûtage douce en haut et recirculation d'air. Origine : bord gauche, axe y."""
import math
from common.bilan import prix, sechage
from common.forme import Machine

PAS, Z0 = 1050, 750


def hauteur(cfg):
    return Z0 + cfg["secheur"]["nombre_etages"] * PAS + 300


def construire(cfg, d):
    s, e = cfg["secheur"], cfg["essai"]
    n, lb, L = s["nombre_etages"], s["largeur_bande"], d["secheur_long_bande"]
    nom = d["n"]
    ch = sechage(cfg, nom)
    kwv = d["kw_ventil_secheur"]
    m = Machine("secheur", "Sécheur à bande à plusieurs étages", 5, role="Croûte puis sèche les billes mouillées, sans les brasser", masse_kg=round(d["secheur_surface"] * 330, -2),
                kw=2.2 * n + 4 * kwv, kw_absorbe=n * 1.4 + 4 * kwv * .8, origine="Europe", prix_keur=prix(700, 1500, d["secheur_surface"] / 185),
                specs={"Bandes": f"{n} étages de {L / 1000:g} × {lb / 1000:g} m, soit {d['secheur_surface']:.0f} m²", "Étage 1, croûtage": f"couche de {s['couche_croutage_mm']} mm, air à {s['temperature_croutage']} °C, vitesse d'air réduite",
                       "Étages suivants": f"couche de {s['couche_mm']} mm, air à {cfg['cogeneration']['temperature_air']} °C", "Eau évaporée": f"{nom['eau_evaporee'] * 1000:.0f} kg/h à {cfg['capacite']['nominale_t_h']:g} t/h, {d['a']['eau_evaporee'] * 1000:.0f} kg/h à {cfg['capacite']['mecanique_t_h']:g} t/h",
                       "Humidité": f"de {e['humidite_billes_mouillees'] * 100:g} % à {cfg['produit']['humidite_sortie_secheur'] * 100:g} %", "Chaleur": f"{ch['kw'] / 1000:.2f} MW à {cfg['capacite']['nominale_t_h']:g} t/h, avec récupération",
                       "Air à travers les bandes": f"{ch['air_m3_h']:.0f} m³/h, dont {s['part_recirculee'] * 100:.0f} % recirculés" if s["recuperation"] else f"{ch['air_m3_h']:.0f} m³/h", "Extraction": f"2 ventilateurs Ø {2 * d['gaines']['extraction'] / 1000:.2f} m", "Séjour": f"environ {d['sejour_secheur_min']:.0f} min"})
    X = L + 1700
    e_ = lb / 2 + 200
    H = hauteur(cfg)
    m.longueur, m.demi, m.haut = X, e_, H
    m.chassis(100, X - 100, -e_, e_, 0, Z0, 150, nx=6, bas=False)
    m.boite("Plancher de caisson", 100, X - 100, -e_, e_, Z0, Z0 + 60, "etape2")
    # façade : une travée sur deux vitrée ; tout le caisson est transparent en vue en coupe
    k = round(L / 1250)
    w = (X - 200) / k
    with m.enveloppe():
        m.boite("Toit isolé", 60, X - 60, -e_ - 40, e_ + 40, H, H + 120, "capot")
        m.boite("Paroi arrière isolée", 100, X - 100, e_ - 60, e_, Z0 + 60, H)
        for x in (100, X - 160):
            m.boite("Paroi d'extrémité", x, x + 60, -e_, e_ - 60, Z0 + 60, H)
        for i in range(k):
            x = 100 + i * w
            if i % 2:
                for j, (za, zb) in enumerate(((Z0 + 70, Z0 + (H - Z0) / 2 - 15), (Z0 + (H - Z0) / 2 + 15, H - 10))):
                    m.boite("Porte de visite isolée", x + 95, x + w - 5, -e_, -e_ + 60, za, zb)
    for i in range(k + 1):
        x = min(100 + i * w, X - 190)
        m.boite("Montant de façade", x, x + 90, -e_ - 6, -e_ + 60, Z0 + 60, H, "etape2")
    for i in range(k):
        x = 100 + i * w
        zm = Z0 + (H - Z0) / 2
        if i % 2:
            for z in (Z0 + (H - Z0) * .25, Z0 + (H - Z0) * .75):
                m.boite("Barre de fermeture", x + w - 150, x + w - 118, -e_ - 40, -e_, z - 350, z + 350, "acier")
                m.cyl("Poignée", (x + w - 134, -e_ - 30, z), "-y", 20, 70, "noir")
                for dz in (-600, 600):
                    m.boite("Charnière", x + 92, x + 150, -e_ - 30, -e_, z + dz - 50, z + dz + 50, "sombre")
        else:
            m.boite("Porte vitrée", x + 95, x + w - 5, -e_, -e_ + 12, Z0 + 70, H - 10, "poly")
            m.boite("Traverse de porte vitrée", x + 95, x + w - 5, -e_ - 4, -e_ + 30, zm - 40, zm + 40, "etape2")
    # étages, le premier en haut
    v = L / 1000 / (d["sejour_secheur_min"] * 60 / n)
    for i in range(n):
        z = Z0 + 560 + (n - 1 - i) * PAS
        droite = i % 2 == 0
        xa, xb = (450, 450 + L) if droite else (X - 450 - L, X - 450)
        ep = s["couche_croutage_mm"] if i == 0 else s["couche_mm"]
        with m.defile(f"bande{i}", (1 if droite else -1, 0, 0), max(.02, v * 6)):
            m.boite("Bande perforée", xa, xb, -lb / 2, lb / 2, z - 8, z + 8, "inox")
            m.boite("Couche de billes", xa + 60, xb - 20, -lb / 2 + 60, lb / 2 - 60, z + 8, z + 8 + ep, "humide" if i < 2 else "billes")
        with m.defile(f"retour{i}", (-1 if droite else 1, 0, 0), max(.02, v * 6)):
            m.boite("Brin de retour", xa, xb, -lb / 2, lb / 2, z - 230, z - 216, "inox")
        for x in (xa, xb):
            with m.mobile(f"tambour{i}{'a' if x == xa else 'b'}", (x, 0, z - 111), (0, 1 if droite else -1, 0), 4):
                m.cyl("Tambour de bande", (x, -lb / 2, z - 111), "y", 105, lb, "sombre")
                for a in range(6):
                    t = math.pi * a / 3
                    m.boite("Barre de tambour", x + 105 * math.cos(t) - 8, x + 105 * math.cos(t) + 8, -lb / 2, lb / 2, z - 111 + 105 * math.sin(t) - 8, z - 111 + 105 * math.sin(t) + 8, "acier")
        for q in range(1, int(L / 1000)):
            x = xa + q * L / int(L / 1000)
            m.cyl("Rouleau porteur", (x, -lb / 2, z - 40), "y", 30, lb, "acier")
        m.effet("couche", p=[xa + 60 if droite else xb - 60, 0, z + 8 + ep], p1=[xb - 20 if droite else xa + 20, 0, z + 8 + ep], l=lb - 160, h=26, v=v * 6, m="humide" if i < 2 else "billes", dense=1)
        for y in (-lb / 2 - 60, lb / 2 + 20):
            m.boite("Longeron de bande", xa, xb, y, y + 40, z - 150, z + 8 + ep + 30, "chassis")
        for q in range(int(L / 2300)):                       # caissons de soufflage sous la bande
            x = xa + 700 + q * 2300
            m.boite("Caisson de soufflage", x, x + 1300, -lb / 2 + 40, lb / 2 - 40, z - 200, z - 70, "galva2")
        xm = xb if droite else xa
        with m.enveloppe():
            m.boite("Carter de transmission", xm - 170, xm + 170, e_, e_ + 120, z - 280, z + 60, "capot")
        m.reducteur((xm, e_ + 120, z - 111), "y", 130)
        m.moteur((xm, e_ + 290, z - 111), "y", 2.2, "Motoréducteur de bande")
        if i < n - 1:                                         # tôle de transfert d'un étage à l'autre
            xx = xb + 60 if droite else xa - 60
            m.barre("Tôle de transfert", (xx, 0, z - 20), (xx - (190 if droite else -190), 0, z - PAS + 190), lb - 80, 10, "inox")
        m.capteur("temperature", (X * (.3 if i % 2 else .62), -e_, z + 330), "-y")
        m.capteur("humidite", (X * (.36 if i % 2 else .68), -e_, z + 330), "-y")
    # entrée : trémie, répartiteur oscillant et râteau d'égalisation
    m.boite("Trémie d'entrée", 250, 850, -lb / 2, lb / 2, H + 120, H + 330, "etape")
    m.boite("Bride d'entrée", 330, 770, -260, 260, H + 330, H + 620, "etape2")
    with m.mobile("repartiteur", (550, 0, H - 120), "x", 0, type="oscille", a=28, v=.25):
        m.barre("Goulotte répartitrice", (550, -120, H + 60), (550, 0, H - 260), 300, 260, "inox")
    z1 = Z0 + 560 + (n - 1) * PAS
    with m.mobile("rateau", (1150, 0, z1 + 150), "y", 25):
        m.cyl("Rouleau égaliseur", (1150, -lb / 2 + 40, z1 + 8 + s["couche_croutage_mm"] + 95), "y", 60, lb - 80, "inox")
        for a in range(4):
            t = math.pi * a / 2
            m.boite("Lame d'égalisation", 1150 + 70 * math.cos(t) - 6, 1150 + 70 * math.cos(t) + 6, -lb / 2 + 40, lb / 2 - 40, z1 + 143 + 70 * math.sin(t) - 6, z1 + 143 + 70 * math.sin(t) + 6, "inox")
    m.boite("Cloison de la zone de croûtage", 100, X - 100, -e_ + 70, e_ - 70, z1 - 330, z1 - 316, "etape2")
    # soufflage : collecteur et quatre ventilateurs à l'arrière
    xc = X / 2
    with m.enveloppe():
        m.boite("Collecteur d'air chaud", 900, X, e_ + 480, e_ + 1100, Z0 + 250, H - 700, "calorifuge")
    for i in range(4):
        x = 1500 + i * (X - 3000) / 3
        m.boite("Manche de soufflage", x - 350, x + 350, e_, e_ + 480, Z0 + 500, H - 900, "calorifuge")
        m.boite("Registre de réglage", x - 370, x + 370, e_ + 210, e_ + 300, Z0 + 480, H - 880, "gris")
    m.capteur("temperature", (xc + 760, e_ + 1100, H - 1500), "y")
    m.capteur("pression", (xc - 760, e_ + 1100, H - 1500), "y")
    # extraction de l'air humide en toiture
    m.extractions = []
    rv = d["gaines"]["extraction"]
    for x in (X * .42, X * .80):
        m.boite("Caisson d'extraction", x - rv - 100, x + rv + 100, -rv - 100, rv + 100, H + 120, H + 620, "acier")
        with m.enveloppe():
            m.cyl("Virole de ventilateur", (x, 0, H + 620), "z", rv, 420, "acier")
        with m.mobile(f"helice{x:.0f}", (x, 0, H + 820), "z", 60):
            m.cyl("Moyeu d'hélice", (x, 0, H + 740), "z", 130, 180, "sombre")
            for a in range(7):
                t = 2 * math.pi * a / 7
                m.barre("Pale d'hélice", (x + 120 * math.cos(t), 120 * math.sin(t), H + 830), (x + (rv - 25) * math.cos(t), (rv - 25) * math.sin(t), H + 830), 16, 170, "sombre")
        m.boite("Support de moteur", x + rv - 20, x + rv + 160, -160, 160, H + 620, H + 760, "chassis")
        m.moteur((x + rv + 5, 0, H + 920), "x", kwv, "Moteur d'extraction")
        m.extractions.append((x, 0, H + 1040))
        m.capteur("humidite", (x - rv - 100, 300, H + 400), "-x")
    m.boite("Sortie des billes", X - 420, X + 150, -350, 350, 400, Z0 + 30, "acier")
    m.vanne_rotative((X - 60, -260, 560), "y", 130, 520, 0.75)
    # accès : passerelles sur deux niveaux, toit et échelle
    for z in (2100, 4200):
        if z < H - 1500:
            m.passerelle(2400, X - 900, -e_ - 1000, -e_ - 120, z, "SEO" if z > 3000 else "SE", pieds=z < 3000, z_sol=0)
    for x in (2400, 2400 + (X - 3380) / 2, X - 980):
        if H > 5700:
            m.boite("Pied de passerelle", x, x + 80, -e_ - 1000, -e_ - 920, 2100, 4040, "chassis")
    m.escalier(2400, -e_ - 1000, -e_ - 120, 2100)
    m.echelle(X - 950, -e_ - 560, 2100, 5300, vers="-x", crinoline=False)
    m.garde_corps([(300, -e_ + 60), (X - 200, -e_ + 60), (X - 200, e_ - 60)], H + 120)
    m.echelle(X + 90, e_ - 500, 0, H + 1200, vers="x")
    m.armoire(X - 700, -e_ - 700, larg=600)
    m.aru(300, -e_ - 300)
    m.panneau_ex(250, -e_ - 10, 2500, c=280)
    m.plaque((X - 145, -e_ - 8, 1500), (0, -1, 0), 220)
    # caisson : couvre-joints vissés, poutres de levage, joints de porte, hublots éclairés, gouttes d'huile
    m.panneautage("y", e_, 100, X - 100, Z0 + 60, H, k, 4, 60, 4, "etape2", 300)
    for f_, x_ in (("-x", 100), ("x", X - 100)):
        m.panneautage(f_, x_, -e_, e_, Z0 + 60, H, 3, n, 60, 4, "etape2", 300)
    m.panneautage("z", H + 120, 60, X - 60, -e_ - 40, e_ + 40, k, 2, 60, 4, "sombre", 320)
    m.rang_vis((130, -e_ - 40, H + 60), (X - 130, -e_ - 40, H + 60), "-y", 300, 10)
    for i in range(1, k, 2):
        x = 100 + i * w
        for z in (Z0 + (H - Z0) * .25, Z0 + (H - Z0) * .75):
            m.hublot_rond((x + w * .42, -e_, z + 380), "-y", 95)
            with m.menu():
                m.boite("Étiquette de porte", x + w * .42 - 90, x + w * .42 + 90, -e_ - 4, -e_, z - 40, z + 40, "blanc")
                m.boite("Repère de porte", x + w * .42 - 70, x + w * .42 - 10, -e_ - 5, -e_ - 4, z - 14, z + 18, "noir")
                m.boite("Texte de porte", x + w * .42 + 4, x + w * .42 + 74, -e_ - 5, -e_ - 4, z - 4, z + 4, "noir")
    with m.menu():
        for i in range(k + 1):
            x = min(100 + i * w, X - 190) + 45
            m.boite("Oreille de levage", x - 10, x + 10, -e_ - 20, -e_ + 60, H + 120, H + 200, "sombre")
        for i in range(0, k, 2):                                  # petits bois des portes vitrées
            x = 100 + i * w
            for a_ in (x + 95, x + w - 35):
                m.boite("Cadre de porte vitrée", a_, a_ + 30, -e_ - 6, -e_ + 14, Z0 + 70, H - 10, "etape2")
            m.boite("Poignée de porte vitrée", x + w - 60, x + w - 45, -e_ - 60, -e_ - 44, Z0 + 900, Z0 + 1300, "noir")
    for x in [100 + (X - 350) * i / 5 + 75 for i in range(6)]:
        for y in (-e_ + 75, e_ - 75):
            m.gousset((x + 75, y, Z0 - 150), (1, 0, 0), (0, 0, -1), 240, 12)
            m.gousset((x - 75, y, Z0 - 150), (-1, 0, 0), (0, 0, -1), 240, 12)
    m.panneautage("y", e_ + 1100, 900, X - 2700, Z0 + 250, H - 700, 6, 2, 50, 4, "galva2", 300)
    m.chemin_cables([(500, e_ + 1180, H - 420), (X - 3200, e_ + 1180, H - 420)], 200)
    for i in range(n):
        z = Z0 + 560 + (n - 1 - i) * PAS
        for x_ in ((X - 450) if i % 2 == 0 else 450,):
            with m.menu():
                m.boite("Coffret local", x_ - 420, x_ - 260, e_ + 4, e_ + 90, z - 260, z - 40, "blanc")
                m.cyl("Voyant", (x_ - 340, e_ + 90, z - 90), "y", 11, 10, "vert")
                m.boite("Vis de réglage de bande", x_ + 200, x_ + 420, e_ + 6, e_ + 40, z - 135, z - 95, "acier")
    m.atex(22, 100, X - 100, -e_, e_, Z0 + 60, H)
    m.ports.update(entree=(550, 0, H + 620), sortie=(X + 20, 0, 400), air_chaud=(xc, e_ + 1100, H - 1500))
    m.fiche["specs"]["Hauteur"] = f"{H / 1000:.1f} m sans les ventilateurs"
    return m
