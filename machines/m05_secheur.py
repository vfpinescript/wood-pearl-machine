"""5. Sécheur à bande, chauffé par l'air de la cogénération. Origine : bord gauche, axe y."""
from common.bilan import sechage, matiere
from common.forme import Machine


def construire(cfg, d):
    s, c = cfg["secheur"], cfg["cogeneration"]
    n, lb, L = s["nombre_etages"], s["largeur_bande"], d["secheur_long_bande"]
    kwv = d["kw_ventil_secheur"]
    nom = matiere(cfg, cfg["capacite"]["nominale_t_h"], "a")
    ch = sechage(cfg, nom)
    m = Machine("secheur", "Sécheur à bande", 5, role="Sèche les billes à l'air chaud de la cogénération", masse_kg=round(d["secheur_surface"] * 380, -2),
                kw=2 * kwv + 1.5 * n + 2 * kwv, kw_absorbe=(4 * kwv) * .8 + n, origine="Chine ou Europe", prix_keur=(220, 550),
                specs={"Bande": f"{n} étages de {L / 1000:g} × {lb / 1000:g} m, soit {d['secheur_surface']:.0f} m²",
                       "Eau évaporée": f"{nom['eau_evaporee'] * 1000:.0f} kg/h à {cfg['capacite']['nominale_t_h']:g} t/h",
                       "Chaleur": f"{ch['kw'] / 1000:.2f} MW, soit {ch['taux_cogeneration'] * 100:.0f} % de la cogénération",
                       "Air": f"{ch['air_m3_h']:.0f} m³/h à {c['temperature_air']} °C", "Séjour": f"environ {d['residence_min']:.0f} min (couche de 150 mm)"})
    X = L + 1700                          # longueur hors tout
    e = lb / 2 + 200                      # demi-largeur du caisson
    pas, z0 = 1080, 700
    H = z0 + n * pas + 250
    m.chassis(100, X - 100, -e, e, 0, z0, 140, nx=4, bas=False)
    m.boite("Plancher de caisson", 100, X - 100, -e, e, z0, z0 + 60, "etape2")
    m.boite("Toit isolé", 60, X - 60, -e - 40, e + 40, H, H + 120, "capot")
    m.boite("Paroi arrière isolée", 100, X - 100, e - 60, e, z0 + 60, H)
    for x in (100, X - 160):
        m.boite("Paroi d'extrémité", x, x + 60, -e, e - 60, z0 + 60, H)
    k = round(L / 1100)                    # façade : portes pleines et hublots alternés, bandes visibles
    w = (X - 200) / k
    for i in range(k):
        x = 100 + i * w
        m.boite("Montant de façade", x, x + 90, -e, -e + 60, z0 + 60, H, "etape2")
        if i % 2:
            m.boite("Porte de visite", x + 90, x + w, -e, -e + 50, z0 + 60, H)
            for z in (z0 + 700, H - 700):
                m.cyl("Poignée", (x + w - 130, -e, z), "-y", 22, 90, "noir")
        else:
            m.boite("Porte vitrée", x + 90, x + w, -e, -e + 12, z0 + 60, H, "poly")
    for i in range(n):                     # étages, le premier en haut
        z = z0 + 500 + (n - 1 - i) * pas
        xa, xb = (450, 450 + L) if i % 2 == 0 else (X - 450 - L, X - 450)
        m.boite("Bande perforée", xa, xb, -lb / 2, lb / 2, z - 8, z + 8, "inox")
        m.boite("Brin de retour", xa, xb, -lb / 2, lb / 2, z - 230, z - 216, "inox")
        for x in (xa, xb):
            m.cyl("Tambour de bande", (x, -lb / 2, z - 111), "y", 105, lb, "sombre")
        m.boite("Couche de billes", xa + 60, xb - 20, -lb / 2 + 60, lb / 2 - 60, z + 8, z + 158, "billes")
        m.boite("Longeron de bande", xa, xb, -lb / 2 - 60, -lb / 2 - 20, z - 150, z - 60, "chassis")
        xm = xb if i % 2 == 0 else xa
        m.boite("Carter de transmission", xm - 170, xm + 170, e, e + 120, z - 280, z + 60, "capot")
        m.moteur((xm, e + 120, z - 111), "y", 1.5, "Motoréducteur de bande")
    # arrivée d'air chaud côté fond, un piquage par étage
    xc = X / 2
    m.boite("Collecteur d'air chaud", xc - 1100, xc + 1100, e + 5, e + 420, z0 + 300, H - 150, "calorifuge")
    m.cyl("Raccord d'air chaud", (xc, e + 420, H - 800), "y", 480, 300, "calorifuge")
    m.anneau("Bride d'air chaud", (xc, e + 700, H - 800), "y", 570, 480, 40, "sombre")
    for i in range(n):
        z = z0 + 350 + i * pas
        m.boite("Registre de réglage", xc - 1250, xc - 1100, e + 100, e + 300, z, z + 250, "gris")
    # extraction de l'air humide en toiture
    m.r_cheminee = 430
    m.cheminees = []
    for x in (X * .25, X * .75):
        m.boite("Caisson d'extraction", x - 550, x + 550, -600, 600, H + 120, H + 700, "acier")
        m.cyl("Ventilateur d'extraction", (x, 0, H + 700), "z", 480, 420, "acier")
        m.moteur((x + 480, 0, H + 900), "x", kwv, "Moteur d'extraction")
        m.cheminees.append((x, 0, H + 1120))
    m.boite("Trémie d'entrée", 250, 850, -lb / 2, lb / 2, H + 120, H + 330, "etape")
    m.cyl("Vis de répartition", (550, -lb / 2, H + 430), "y", 130, lb, "acier")
    m.boite("Sortie des billes", X - 420, X + 150, -350, 350, 380, z0 + 30, "acier")
    # accès
    m.passerelle(900, X - 700, -e - 1000, -e - 120, 1900, "SE")
    m.escalier(900, -e - 1000, -e - 120, 1900)
    m.garde_corps([(300, -e + 60), (X - 200, -e + 60), (X - 200, e - 60)], H + 120)
    m.echelle(X + 90, e - 500, 0, H + 1200, vers="x")
    m.armoire(X - 1300, -e - 1300)
    m.panneau_ex(250, -e - 10, 2500, c=280)
    m.atex(22, 100, X - 100, -e, e, z0 + 60, H)
    m.ports.update(entree=(550, 0, H + 560), sortie=(X + 20, 0, 380), air_chaud=(xc, e + 740, H - 800))
    m.fiche["specs"]["Hauteur"] = f"{H / 1000:.1f} m sans les ventilateurs"
    return m
