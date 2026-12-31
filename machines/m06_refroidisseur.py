"""6. Refroidisseur à plaques : les billes descendent entre des plaques creuses parcourues par de l'eau, qui repart chaude vers le séchage. Origine : bord gauche, axe y."""
import math
from common.bilan import chaleur_billes, prix
from common.forme import Machine


def construire(cfg, d):
    r, x, e = cfg["refroidisseur"], d["x"], d["echangeur"]
    a = r["cote"] / 2                                     # demi-côté du corps
    nb = 3                                                # paquets de plaques superposés
    hp, vide = e["hauteur"] / nb, 170                     # hauteur d'un paquet, vide entre deux paquets
    q, net = chaleur_billes(cfg, d["n"])
    kg = e["surface_dessinee"] / 2 * 2 * .0015 * 7900      # deux tôles de 1,5 mm par plaque
    m = Machine("refroidisseur", "Échangeur à plaques (refroidisseur)", 6, role="Refroidit les billes sèches avec de l'eau, et envoie l'eau chaude au séchage", masse_kg=round(3200 + kg, -2), kw=6.0, kw_absorbe=4.0,
                origine="Europe ou Canada", prix_keur=prix(140, 320, e["surface_dessinee"] / 800),
                specs={"Débit": f"{x['sortie_secheur']:.1f} t/h, soit {d['m3_h']:.0f} m³/h", "Billes": f"de {r['temperature_entree']} à {r['temperature_sortie']} °C", "Eau": f"de {r['eau_entree']} à {r['eau_sortie']} °C, {e['eau_m3_h']:.1f} m³/h en circuit fermé",
                       "Plaques": f"{e['plaques']} × {nb}, {e['surface_dessinee']:.0f} m², espacées de {r['ecart_plaques']} mm", "Chaleur reprise": f"{q:.0f} kW à {cfg['capacite']['nominale_t_h']:g} t/h, dont {net:.0f} kW de gain net au séchage",
                       "Air sec": f"{r['air_balayage_m3_h']} m³/h, contre la condensation", "Pas de": "gros ventilateur ni de cyclone", "À mesurer": "conduction dans le lit de billes ; elle fixe la surface"})
    zt0 = 820
    zb = 1810                                              # bas du premier paquet
    zh = zb + nb * hp + (nb - 1) * vide                    # haut du dernier
    m.chassis(0, 2 * a, -a, a, 0, 1580, 140)
    with m.enveloppe():
        m.tremie("Trémie de sortie", (40, 2 * a - 40, -a + 40, a - 40), 1580, (a - 200, a + 280, -250, 250), zt0)
        m.boite("Caisson d'extraction", 20, 2 * a - 20, -a + 20, a - 20, 1580, zb - 30, "etape2")
    # extracteur à grille mobile : règle la descente sur toute la section
    with m.mobile("grille", (0, 0, 0), "y", 0, type="vibre", v=.5, amp=28):
        for i in range(14):
            y = -a + 90 + i * (2 * a - 180) / 13
            m.boite("Barreau d'extracteur", 70, 2 * a - 70, y - 38, y + 38, 1650, 1674, "acier")
    m.cyl("Vérin d'extracteur", (a, -a - 240, 1662), "y", 48, 270, "sombre")
    m.boite("Support de vérin", a - 70, a + 70, -a - 240, -a + 20, 1590, 1614, "chassis")
    pas = (2 * a - 100) / e["plaques"]
    for k in range(nb):
        z0 = zb + k * (hp + vide)
        with m.enveloppe():
            for y in (-a, a - 6):
                m.boite("Tôle de paquet", 0, 2 * a, y, y + 6, z0 - 20, z0 + hp + 20, "etape")
            m.boite("Tôle de paquet", 0, 6, -a + 6, a - 6, z0 - 20, z0 + hp + 20, "etape")
            m.boite("Tôle de paquet", 2 * a - 6, 2 * a, -a + 6, a - 6, z0 - 20, z0 + hp + 20, "etape")
            if k < nb - 1:
                for f in ((0, 2 * a, -a + 30, -a + 40), (0, 2 * a, a - 40, a - 30), (30, 40, -a + 40, a - 40), (2 * a - 40, 2 * a - 30, -a + 40, a - 40)):
                    m.boite("Virole entre paquets", *f, z0 + hp + 20, z0 + hp + vide - 20, "etape2")
        for i in range(e["plaques"]):                      # plaques creuses, soudées par points
            y = -a + 50 + (i + .5) * pas
            m.boite("Plaque creuse à eau", 50, 2 * a - 50, y - r["epaisseur_plaque"] / 2, y + r["epaisseur_plaque"] / 2, z0, z0 + hp, "inox")
        for y in (-a - 34, a):                             # cadres boulonnés
            for z in (z0 - 20, z0 + hp - 10):
                m.boite("Cadre de paquet", -34, 2 * a + 34, y, y + 34, z, z + 30, "etape2")
            m.rang_vis((60, y + 17, z0 + hp + 20), (2 * a - 60, y + 17, z0 + hp + 20), "z", 260, 14)
        for x_ in (-34, 2 * a):
            for z in (z0 - 20, z0 + hp - 10):
                m.boite("Cadre de paquet", x_, x_ + 34, -a, a, z, z + 30, "etape2")
        for i in range(1, 4):                              # raidisseurs
            for y in (-a - 26, a):
                m.boite("Raidisseur de paquet", i * a / 2 - 25, i * a / 2 + 25, y, y + 26, z0 + 12, z0 + hp - 12, "etape2")
        # collecteurs d'eau : entrée en bas, sortie en haut de chaque paquet
        for z, nom, coul in ((z0 + 90, "Collecteur d'eau froide", "eau"), (z0 + hp - 90, "Collecteur d'eau chaude", "calorifuge")):
            m.cyl(nom, (2 * a + 130, -a + 40, z), "y", 48, 2 * a - 80, coul)
            for y in (-a + 40, a - 40):
                m.bride((2 * a + 130, y, z), "y", 48, 20, 8)
            froid = nom.endswith("froide")
            cote = 1 if (k == 0 if froid else k == nb - 1) else (1 if (k - froid) % 2 else -1)       # côté raccordé ; l'autre bout est fermé
            m.cyl("Bride pleine", (2 * a + 130, -cote * (a - 40), z), "-y" if cote > 0 else "y", 82, 32, "etape2")
            with m.menu():
                for i in range(e["plaques"]):
                    y = -a + 50 + (i + .5) * pas
                    m.tube("Raccord de plaque", (2 * a, y, z), (2 * a + 90, y, z), 9, "inox", n=8)
        m.trappe((a - 420, -a, z0 + hp / 2), "-y", 460, min(700, hp - 260), "Porte de nettoyage")
        for i in range(2):
            m.hublot_rond((a + 330 + i * 330, -a - 6, z0 + hp * .55), "-y", 85)
        m.capteur("temperature", (a + 330, a, z0 + hp * .3), "y")
        m.panneautage("-x", 0, -a, a, z0 + 14, z0 + hp - 14, 3, 1, 46, 5, "etape2", 260)
    # liaisons d'eau d'un paquet à l'autre, à contre-courant des billes
    for k in range(nb - 1):
        z1, z2 = zb + k * (hp + vide) + hp - 90, zb + (k + 1) * (hp + vide) + 90
        s = 1 if k % 2 else -1
        m.tuyau("Passage d'eau entre paquets", [(2 * a + 130, s * (a - 40), z1), (2 * a + 130, s * (a + 130), z1), (2 * a + 130, s * (a + 130), z2), (2 * a + 130, s * (a - 40), z2)], 30, "calorifuge", False)
    # trémie d'entrée, niveau réglé
    with m.enveloppe():
        m.boite("Trémie d'entrée", 0, 2 * a, -a, a, zh + 20, zh + 420, "etape")
        m.tremie("Capot", (a - 260, a + 340, -300, 300), zh + 780, (0, 2 * a, -a, a), zh + 420, "capot")
    m.boite("Lit de billes", 60, 2 * a - 60, -a + 60, a - 60, zh + 4, zh + 260, "billes")
    m.boite("Billes sous les plaques", 70, 2 * a - 70, -a + 70, a - 70, 1680, zb - 34, "billes")
    m.effet("couche", p=[100, 0, zh + 262], p1=[2 * a - 100, 0, zh + 262], l=2 * a - 160, h=40, v=.01, m="billes", dense=1)
    m.effet("chute", p=[a + 40, 0, zh + 760], p1=[a + 40, 0, zh + 280], l=420, m="billes", dans=1)
    m.effet("chute", p=[a + 40, 0, 1630], p1=[a + 40, 0, zt0 + 20], l=900, m="billes", dans=1)
    zt = zh + 780
    m.boite("Bride d'entrée", a - 230, a + 310, -230, 230, zt, zt + 60, "etape2")
    m.panneautage("-y", -a, 0, 2 * a, zh + 20, zh + 420, 3, 1, 50, 5, "etape2", 240)
    m.panneautage("y", a, 0, 2 * a, zh + 20, zh + 420, 3, 1, 50, 5, "etape2", 240)
    for z, x_ in ((zh + 300, 500), (zh + 120, 760)):
        m.capteur("niveau", (x_, -a, z), "-y")
    m.capteur("temperature", (a + 40, -250, 900), "-y")
    # air sec de balayage : petit surpresseur, sécheur d'air, deux rampes entre les paquets
    ya = a + 480
    m.boite("Socle d'air sec", 250, 1650, ya - 260, ya + 330, 0, 120, "chassis")
    m.boite("Sécheur d'air de balayage", 270, 950, ya - 240, ya + 310, 120, 1350, "etape")
    m.ventilateur((1290, ya, 430), "-x", 210, 160, "etape2", "Ventilateur d'air sec", pieds=120)
    m.moteur((1290, ya, 430), "x", 1.5, "Moteur de ventilateur d'air sec")
    for k in range(nb - 1):
        z = zb + (k + 1) * (hp + vide) - vide / 2
        m.conduit("Rampe d'air sec", [(620 + k * 160, ya, 1350), (620 + k * 160, ya, z), (620 + k * 160, a - 34, z)], 55, "galva")
    m.registre((620, ya, 1700), "z", 55)
    # pompe de circulation, vase d'expansion et groupe de sécurité du circuit d'eau
    xp, yp = 2 * a + 130, a + 520
    zf, zc = zb + 90, zb + (nb - 1) * (hp + vide) + hp - 90
    m.boite("Socle de pompe", xp - 400, xp + 220, yp - 160, yp + 160, 0, 180, "chassis")
    m.cyl("Pompe de circulation", (xp - 60, yp, 330), "x", 90, 130, "capot")
    m.moteur((xp - 60, yp, 330), "-x", 1.5, "Moteur de pompe")
    m.tuyau("Eau froide", [(xp, yp, 420), (xp, yp, zf), (xp, a - 40, zf)], 30, "eau", False)
    m.cyl("Vase d'expansion", (xp - 330, yp + 20, 900), "z", 150, 420, "arret")
    m.tube("Raccord de vase", (xp - 330, yp + 20, 900), (xp - 330, yp + 20, 520), 12, "acier")
    m.barre("Support de vase", (xp - 330, yp + 20, 180), (xp - 330, yp + 20, 540), 60, 60, "chassis")
    m.capteur("debit", (xp + 30, yp, 1000), "x")
    m.capteur("pression", (xp + 30, yp, 760), "x")
    m.capteur("temperature", (xp, -a + 30, zc + 48), "z")
    # accès : passerelle au niveau de la trémie et échelle
    m.passerelle(40, 2 * a - 40, -a - 900, -a - 60, zh - 120, "SEO")
    m.echelle(2 * a + 60, -a - 480, 0, zh + 980, vers="x")
    m.boite("Couloir vibrant", a - 250, 2 * a + 250, -260, 260, 620, 800, "acier")
    m.moteur((a + 100, 0, 620), "-z", 1.1, "Moteur vibrant")
    m.armoire(300, -a - 900, larg=500, h=1600)
    m.cyl("Piquage d'aspiration", (500, 500, zh + 560), "z", 85, 320, "conduit")
    with m.menu():
        for x_ in range(200, int(2 * a), 300):
            m.boite("Équerre de cadre", x_ - 6, x_ + 6, -a - 24, -a, 1585, 1750, "etape2")
    m.aru(100, -a - 1050)
    m.panneau_ex(230, -a - 40, zb + hp + vide / 2, c=140)
    m.atex(22, 10, 2 * a - 10, -a + 10, a - 10, zt0, zt)
    m.ports.update(entree=(a + 40, 0, zt + 60), sortie=(2 * a + 180, 0, 620), asp=(500, 500, zh + 880), eau_froide=(xp, yp, 420), pompe=(xp + 10, yp, 330), eau_chaude=(xp, a - 40, zc))
    m.zh = zh
    return m
