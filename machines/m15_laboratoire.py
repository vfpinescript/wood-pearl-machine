"""15. Petit laboratoire de contrôle qualité, près du remplissage. Origine : bord gauche, mur avant (y = 0)."""
from common.forme import Machine


def construire(cfg, d):
    c, p = cfg["laboratoire"], cfg["produit"]
    L, P, H = c["longueur"], c["profondeur"], 2500
    m = Machine("laboratoire", "Laboratoire de contrôle qualité", 15, role="Contrôle les billes et les boîtes au fil de la production", masse_kg=1400, kw=3.0, origine="Europe", prix_keur=(25, 60),
                specs={"Surface": f"{L * P / 1e6:.1f} m²", "Humidité": f"dessiccateur infrarouge, cible {p['humidite_sortie_secheur'] * 100:g} %", "Diamètre": f"tamiseuse de laboratoire, cible {p['diametre_bille_mm']:g} mm",
                       "Masse volumique": f"cylindre et balance, cible {p['densite_vrac_kg_l']:g} kg/L", "Tenue des billes": "essai d'abrasion et de délitage dans l'eau",
                       "Fréquence": f"un prélèvement toutes les {c['prelevement_min']} min (hypothèse)"})
    y0, y1 = 100, P
    m.boite("Plancher", 0, L, y0, y1, 0, 30, "blanc")
    pas = [0, L / 3, 2 * L / 3, L]
    porte = 1                                   # travée de la porte, côté remplissage
    for i, x in enumerate(pas):
        a = min(max(x - 30, 0), L - 60)
        m.boite("Montant de cloison", a, a + 60, y1 - 60, y1, 30, H, "etape")
    for x in (0, L - 60):
        m.boite("Montant de cloison", x, x + 60, y0, y0 + 60, 30, H, "etape")
        m.boite("Soubassement", x + 10, x + 50, y0 + 60, y1 - 60, 30, 1000, "etape")
        m.boite("Vitrage", x + 24, x + 36, y0 + 60, y1 - 60, 1000, H - 60, "poly")
        m.boite("Lisse haute", x, x + 60, y0 + 60, y1 - 60, H - 60, H, "etape")
    m.boite("Lisse haute", 60, L - 60, y1 - 60, y1, H - 60, H, "etape")
    for i in range(3):
        a, b = pas[i] + 30, pas[i + 1] - 30
        if i == porte:
            m.boite("Porte vitrée", a + 10, b - 10, y1 - 40, y1 - 28, 40, 2100, "poly")
            m.boite("Cadre de porte", a, b, y1 - 55, y1 - 5, 2100, 2160, "capot")
            m.boite("Poignée", b - 120, b - 95, y1, y1 + 45, 950, 1150, "acier")
        else:
            m.boite("Soubassement", a, b, y1 - 50, y1 - 10, 30, 1000, "etape")
            m.boite("Vitrage", a, b, y1 - 36, y1 - 24, 1000, H - 60, "poly")
    # paillasse le long du mur, instruments
    m.boite("Paillasse", 100, L - 100, 170, 850, 860, 900, "blanc")
    n = 4
    for i in range(n):
        x = 120 + (L - 240) * i / n
        m.boite("Meuble bas", x + 6, x + (L - 240) / n - 6, 190, 800, 90, 860, "etape2")
    m.boite("Meuble haut", 120, L - 1300, 120, 470, 1500, 2150, "etape")
    x = 260
    m.boite("Balance de précision", x, x + 260, 380, 700, 900, 980, "sombre")
    m.boite("Pare-brise de balance", x + 30, x + 230, 400, 600, 980, 1230, "poly")
    x = 720
    m.boite("Dessiccateur infrarouge", x, x + 280, 350, 720, 900, 1120, "etape2")
    m.boite("Écran", x + 60, x + 220, 720, 726, 980, 1060, "noir")
    x = 1330
    m.cyl("Tamiseuse, socle", (x, 520, 900), "z", 170, 120, "sombre")
    for i in range(5):
        m.cyl("Tamis de laboratoire", (x, 520, 1024 + i * 58), "z", 102, 52, "inox")
    x = 1700
    m.boite("Bac d'échantillons", x, x + 380, 320, 640, 900, 1010, "blanc")
    m.boite("Échantillon de billes", x + 20, x + 360, 340, 620, 1005, 1014, "billes")
    x = L - 1150
    m.boite("Écran de suivi", x, x + 560, 300, 330, 1010, 1340, "noir")
    m.boite("Pied d'écran", x + 240, x + 320, 290, 390, 900, 1010, "sombre")
    m.boite("Clavier", x + 60, x + 500, 520, 670, 900, 918, "sombre")
    m.cyl("Tabouret, assise", (x + 280, 1250, 600), "z", 180, 60, "sombre")
    m.cyl("Tabouret, pied", (x + 280, 1250, 60), "z", 28, 540, "acier")
    m.cyl("Tabouret, base", (x + 280, 1250, 30), "z", 230, 30, "acier")
    m.boite("Étagère d'échantillothèque", 100, 400, 1050, P - 150, 30, 1900, "etape2")
    m.aru(L - 200, P + 70, 1250, face="y", poteau=False)
    return m
