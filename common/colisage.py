"""Boîte, caisse de trois boîtes (colis) et palette, construites uniquement depuis config.yaml."""


def dessin_boite(m, cfg, x, y, z, ouverte=False, coul="carton"):
    """Boîte centrée en (x, y), grand côté en travers du convoyeur (y)."""
    b = cfg["emballage"]["boite"]
    L, l, h = b["longueur"], b["largeur"], b["hauteur"]
    m.boite("Boîte", x - l / 2, x + l / 2, y - L / 2, y + L / 2, z, z + h, coul)
    if ouverte:
        m.boite("Billes dans la boîte", x - l / 2 + 8, x + l / 2 - 8, y - L / 2 + 8, y + L / 2 - 8, z + h, z + h + 2, "billes")
        for s in (-1, 1):
            m.boite("Rabat", x + s * l / 2 - 1.5, x + s * l / 2 + 1.5, y - L / 2, y + L / 2, z + h, z + h + 60, "carton2")


def dessin_colis(m, cfg, x, y, z, coul="carton2"):
    """Caisse fermée centrée en (x, y), longueur selon x. Les boîtes qu'elle contient ne se voient plus : elles ne sont pas dessinées."""
    c = cfg["emballage"]["colis"]
    m.boite("Caisse de trois boîtes", x - c["longueur"] / 2, x + c["longueur"] / 2, y - c["largeur"] / 2, y + c["largeur"] / 2, z, z + c["hauteur"], coul)


def dessin_caisse(m, cfg, x, y, z, pleine=True, fermee=False):
    """Caisse avec son contenu : parois de carton, rabats levés (ou fermés, transparents en vue en coupe), et trois boîtes emboîtées côte à côte."""
    e, n = cfg["emballage"], cfg["emballage"]["boites_par_colis"]
    c, b, t = e["colis"], e["boite"], e["colis"]["epaisseur_carton"]
    L, l, h = c["longueur"] / 2, c["largeur"] / 2, c["hauteur"]
    if pleine:
        for i in range(n):
            dessin_boite(m, cfg, x + (i - (n - 1) / 2) * (b["largeur"] + 1), y, z + 2 * t)
    with m.enveloppe():
        m.boite("Fond de caisse", x - L, x + L, y - l, y + l, z, z + 2 * t, "carton2")
        for s in (-1, 1):
            m.boite("Côté de caisse", x - L, x + L, y + s * l - (t if s > 0 else 0), y + s * l + (0 if s > 0 else t), z + 2 * t, z + h - 2 * t, "carton2")
            m.boite("Bout de caisse", x + s * L - (t if s > 0 else 0), x + s * L + (0 if s > 0 else t), y - l + t, y + l - t, z + 2 * t, z + h - 2 * t, "carton2")
        if fermee:
            m.boite("Rabats fermés", x - L, x + L, y - l, y + l, z + h - 2 * t, z + h, "carton2")
    if not fermee:
        for s in (-1, 1):                                  # rabats levés, un peu ouverts
            m.barre("Rabat de caisse", (x - L, y + s * l, z + h - 2 * t), (x + L, y + s * l, z + h - 2 * t), t, t, "carton2")
            m.prisme("Rabat de caisse", [(x - L, y + s * l, z + h - 2 * t), (x + L, y + s * l, z + h - 2 * t), (x + L, y + s * (l + 60), z + h + 180), (x - L, y + s * (l + 60), z + h + 180)], (0, s * t, 0), "carton2")
            m.prisme("Rabat de caisse", [(x + s * L, y - l, z + h - 2 * t), (x + s * L, y + l, z + h - 2 * t), (x + s * (L + 60), y + l, z + h + 180), (x + s * (L + 60), y - l, z + h + 180)], (s * t, 0, 0), "carton2")


def dessin_palette_vide(m, cfg, x, y, z, tourne=False):
    """Palette Europe (EN 13698-1) : 5 planches, 3 traverses, 9 dés, 3 semelles. Grand côté selon x, ou y si tourne."""
    p = cfg["emballage"]["palette"]
    L, l, h = p["longueur"], p["largeur"], p["hauteur"]
    e = 22

    def b(nom, x0, x1, y0, y1, z0, z1):
        if tourne:
            x0, x1, y0, y1 = y0, y1, x0, x1
        m.boite(nom, x + x0, x + x1, y + y0, y + y1, z + z0, z + z1, "bois")

    bord = [-l / 2, -72.5, l / 2 - 145]                                   # planches larges
    for y0 in bord:
        b("Planche de palette", -L / 2, L / 2, y0, y0 + 145, h - e, h)
    for s in (-1, 1):                                                     # planches étroites
        c = s * (l / 2 - 145 + 72.5) / 2
        b("Planche de palette", -L / 2, L / 2, c - 50, c + 50, h - e, h)
    for x0 in (-L / 2, -72.5, L / 2 - 145):
        b("Traverse de palette", x0, x0 + 145, -l / 2, l / 2, h - 2 * e, h - e)
        for y0, w in ((-l / 2, 100), (-72.5, 145), (l / 2 - 100, 100)):
            b("Dé de palette", x0, x0 + 145, y0, y0 + w, e, h - 2 * e)
    for y0, w in ((-l / 2, 100), (-72.5, 145), (l / 2 - 100, 100)):
        b("Semelle de palette", -L / 2, L / 2, y0, y0 + w, 0, e)


def dessin_palette(m, cfg, x, y, z, couches=None, film=False, detail=True):
    """Palette chargée de caisses. Avec detail=False, deux blocs par couche (pour le stockage)."""
    p, c = cfg["emballage"]["palette"], cfg["emballage"]["colis"]
    n = p["couches"] if couches is None else couches
    nx, ny = int(p["longueur"] // c["longueur"]), int(p["largeur"] // c["largeur"])
    if nx * ny != p["colis_par_couche"]:
        raise ValueError("Le colis ne remplit pas la couche : vérifier colis, palette et colis_par_couche")
    dessin_palette_vide(m, cfg, x, y, z)
    z += p["hauteur"]
    if detail:
        for k in range(n):
            for i in range(nx):
                for j in range(ny):
                    dessin_colis(m, cfg, x + (i - (nx - 1) / 2) * c["longueur"], y + (j - (ny - 1) / 2) * c["largeur"], z + k * c["hauteur"], "carton" if (i + j + k) % 2 else "carton2")
    else:
        L, l = p["longueur"] / 2, p["largeur"] / 2                # deux blocs par couche, croisés d'une couche à l'autre
        for k in range(n):
            for q in (-1, 0):
                x0, x1, y0, y1 = (q * L, (q + 1) * L, -l, l) if k % 2 else (-L, L, q * l, (q + 1) * l)
                m.boite("Caisses", x + x0 + 2, x + x1 - 2, y + y0 + 2, y + y1 - 2, z + k * c["hauteur"], z + (k + 1) * c["hauteur"] - 1, "carton" if (q + k // 2) % 2 else "carton2")
    if film:
        m.boite("Film étirable", x - p["longueur"] / 2 - 4, x + p["longueur"] / 2 + 4, y - p["largeur"] / 2 - 4, y + p["largeur"] / 2 + 4,
                z - 60, z + n * c["hauteur"] + 4, "film")
    return z + n * c["hauteur"]
