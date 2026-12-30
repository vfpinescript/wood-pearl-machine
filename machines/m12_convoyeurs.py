"""12. Convoyeurs, élévateurs à godets, vis et goulottes. Coordonnées du hall (absolues)."""
import math
from common.forme import Machine

Z_PLAFOND = 7600


def _fiche(m, role, longueur, kw, prix, **specs):
    m.fiche.update(role=role, kw=kw, origine="Chine ou Europe", prix_keur=prix, masse_kg=round(longueur / 1000 * 110 + 150, -1),
                   specs={"Longueur": f"{longueur / 1000:.1f} m", **specs})
    return m


def _support(m, x, y, z, au_sol, larg=0, axe="x"):
    """Suspente au plafond, ou pied."""
    pts = [(x, y)] if not larg else ([(x, y - larg / 2), (x, y + larg / 2)] if axe == "x" else [(x - larg / 2, y), (x + larg / 2, y)])
    for a, b in pts:
        if au_sol:
            m.boite("Pied de support", a - 50, a + 50, b - 50, b + 50, 0, z, "chassis")
        else:
            m.boite("Suspente", a - 12, a + 12, b - 12, b + 12, z, Z_PLAFOND, "acier")


def vis(ident, nom, p0, p1, r, kw, role, sol=None, supports=(), prix=(6, 15), moteur="debut"):
    """Vis sans fin sous carter fermé, de p0 vers p1."""
    m = Machine(ident, nom, 12)
    m.tube("Vis sous carter", p0, p1, r, "etape")
    L = math.dist(p0, p1)
    u = tuple((b - a) / L for a, b in zip(p0, p1))
    for t in (0.0, 1.0):
        a = tuple(p + c * (L * t - 20) for p, c in zip(p0, u))
        m.cyl("Bride", a, u, r + 35, 40, "etape2")
    axe = max("xy", key=lambda k: abs(u["xy".index(k)]))
    s = -1 if u["xy".index(axe)] > 0 else 1
    if moteur == "debut":
        m.moteur(tuple(p - c * 20 for p, c in zip(p0, u)), axe if s > 0 else "-" + axe, kw)
    elif moteur == "fin":
        m.moteur(tuple(p + c * 20 for p, c in zip(p1, u)), axe if s < 0 else "-" + axe, kw)
    for t in supports:
        q = tuple(p + c * L * t for p, c in zip(p0, u))
        _support(m, q[0], q[1], q[2] - (r if sol else -r), bool(sol))
    return _fiche(m, role, L, kw, prix, Diamètre=f"{2 * r:.0f} mm")


def goulotte(m, p0, p1, r=130, coul="acier"):
    m.conduit("Goulotte", [p0, p1], r, coul)
    m.cyl("Bride de goulotte", (p1[0], p1[1], p1[2] - 10), "z", r + 45, 30, "sombre")


def elevateur(ident, nom, x, y, z_in, z_out, role, kw=4, dehors=False, z_pied=0, sens=1):
    """Élévateur à godets sous gaine. Entrée du côté -sens, sortie du côté +sens."""
    m = Machine(ident, nom, 12)
    zt = z_out + 350
    m.boite("Pied d'élévateur", x - 320, x + 320, y - 200, y + 200, z_pied, max(z_in + 250, z_pied + 700))
    z0 = max(z_in + 250, z_pied + 700)
    for s in (-1, 1):
        m.boite("Gaine", x + s * 200 - 110, x + s * 200 + 110, y - 160, y + 160, z0, zt - 100)
    n = max(1, int((zt - z0) / 1900))
    for i in range(1, n + 1):
        z = z0 + (zt - 100 - z0) * i / (n + 1)
        m.boite("Bride de gaine", x - 340, x + 340, y - 190, y + 190, z, z + 50, "etape2")
    m.boite("Tête d'élévateur", x - 340, x + 340, y - 210, y + 210, zt - 100, zt + 480)
    m.cyl("Poulie de tête", (x, y - 240, zt + 150), "y", 60, 480, "sombre")
    m.boite("Carter de transmission", x - 150, x + 150, y + 210, y + 300, zt, zt + 320, "capot")
    m.moteur((x, y + 300, zt + 150), "y", kw)
    if dehors:
        m.event(x, y, zt + 480, "z", 560, 340)
        m.event(x - sens * 0, y - 160, (z0 + zt) / 2, "-y", 560, 500)
    else:
        m.event_sans_flamme(x, y, zt + 480, 150)
    m.boite("Bec de sortie", x + sens * 340, x + sens * 480, y - 150, y + 150, z_out - 150, z_out + 200, "acier")
    m.boite("Trappe de visite", x - 200, x + 200, y - 212, y - 200, z_pied + 120, z_pied + 450, "inox")
    m.atex(20, x - 300, x + 300, y - 150, y + 150, z_pied + 60, zt + 400)
    H = zt + 480 - z_pied
    m.ports.update(entree=(x - sens * 320, y, z_in), sortie=(x + sens * 480, y, z_out))
    return _fiche(m, role, H, kw, (10, 30), Type="à godets, vitesse lente", Sécurité="évent" + ("" if dehors else " sans flamme") + ", capteurs de déport et de température")


def elevateur_z(ident, nom, p_in, x_v, z_haut, p_out, role, kw=2.2, charge=0):
    """Élévateur en Z à godets basculants, doux pour les billes. Axe x."""
    m = Machine(ident, nom, 12)
    y, z = p_in[1], p_in[2]
    l, h = 210, 330
    x0 = p_in[0] - 220
    m.boite("Section basse", x0, x_v + 260, y - l, y + l, z - h, z - 40)
    lc = max(charge, l + 1)
    m.tremie("Bavette de charge", (x0, min(x0 + 560, x_v - 262), y - lc, y + lc), z + 10, (x0, min(x0 + 560, x_v - 262), y - l, y + l), z - 40, "etape2")
    m.boite("Gaine verticale", x_v - 260, x_v + 260, y - l, y + l, z - 40, z_haut)
    s = 1 if p_out[0] > x_v else -1
    m.boite("Section haute", x_v - s * 260, p_out[0] + s * 220, y - l, y + l, z_haut, z_haut + 420)
    for a in range(int((z_haut - z) / 1200)):
        zz = z + 600 + a * 1200
        m.boite("Bride de gaine", x_v - 285, x_v + 285, y - l - 25, y + l + 25, zz, zz + 45, "etape2")
    m.boite("Carter de transmission", x_v - 160, x_v + 160, y + l, y + l + 90, z_haut + 60, z_haut + 380, "capot")
    m.moteur((x_v, y + l + 90, z_haut + 220), "y", kw)
    goulotte(m, (p_out[0], y, z_haut), p_out, 125)
    L = abs(p_out[0] - x0) + z_haut - z
    return _fiche(m, role, L, kw, (18, 45), Type="godets basculants en Z")


def bande(ident, nom, p0, p1, larg, role, kw=1.5, sol=False, matiere=True, capot=True, n_sup=None, moteur_fin=True, prix=(4, 14)):
    """Convoyeur à bande droit selon x ou y, horizontal ou incliné, z = dessus de bande."""
    m = Machine(ident, nom, 12)
    L = math.dist(p0, p1)
    u = tuple((b - a) / L for a, b in zip(p0, p1))
    axe = "x" if abs(u[0]) > abs(u[1]) else "y"
    v = (0, 1, 0) if axe == "x" else (1, 0, 0)
    dec = lambda p, a, dz: (p[0] + v[0] * a, p[1] + v[1] * a, p[2] + dz)
    m.barre("Bande", dec(p0, 0, -12), dec(p1, 0, -12), larg, 24, "bande")
    m.barre("Brin de retour", dec(p0, 0, -170), dec(p1, 0, -170), larg, 12, "bande")
    for s in (-1, 1):
        m.barre("Rive de bande", dec(p0, s * (larg / 2 + 30), -70), dec(p1, s * (larg / 2 + 30), -70), 50, 220)
    for p in (p0, p1):
        c = dec(p, -larg / 2, -92)
        m.cyl("Tambour", c, axe == "x" and "y" or "x", 80, larg, "sombre")
    if matiere:
        m.barre("Billes sur bande", dec(p0, 0, 14), dec(p1, 0, 14), larg * .6, 28, "billes")
    if capot:
        m.barre("Capot transparent", dec(p0, 0, 150), dec(p1, 0, 150), larg + 60, 6, "poly")
    q = dec(p1 if moteur_fin else p0, larg / 2 + 55, -92)
    m.moteur(q, "y" if axe == "x" else "x", kw)
    n = n_sup or max(2, math.ceil(L / 5000) + 1)
    for i in range(n):
        t = (i + .12) / n + .38 / n if n > 2 else (0.1, 0.9)[i]
        c = tuple(a + b * L * t for a, b in zip(p0, u))
        _support(m, c[0], c[1], c[2] - (180 if sol else -40), sol, larg + 90, axe)
    return _fiche(m, role, L, kw, prix, Largeur=f"{larg} mm")


def caniveau(ident, nom, troncons, puits, role, kw):
    """Vis au sol sous caillebotis. troncons : liste de (x0, x1, y0, y1)."""
    m = Machine(ident, nom, 12)
    L = 0
    for x0, x1, y0, y1 in troncons:
        m.boite("Caillebotis de caniveau", x0, x1, y0, y1, -30, 0, "caillebotis", "sol")
        if x1 - x0 > y1 - y0:
            m.cyl("Vis de caniveau", (x0, (y0 + y1) / 2, -260), "x", 130, x1 - x0, "etape", calque="sol")
        else:
            m.cyl("Vis de caniveau", ((x0 + x1) / 2, y0, -260), "y", 130, y1 - y0, "etape", calque="sol")
        L += max(x1 - x0, y1 - y0)
    return _fiche(m, role, L, kw, (10, 25), Type="vis sous caillebotis, capotée")


def pneumatique(ident, nom, pts, r, role):
    m = Machine(ident, nom, 12)
    m.conduit("Conduit pneumatique", pts, r, "etape")
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    return _fiche(m, role, L, 0, (4, 10), Diamètre=f"{2 * r} mm")


def goulottes(ident, nom, paires, r, role):
    m = Machine(ident, nom, 12)
    for a, b in paires:
        goulotte(m, a, b, r)
    L = sum(math.dist(a, b) for a, b in paires)
    return _fiche(m, role, L, 0, (2, 6), Quantité=f"{len(paires)}")


def couloir_vibrant(ident, nom, p0, p1, role):
    m = Machine(ident, nom, 12)
    m.barre("Couloir vibrant", p0, p1, 420, 110, "etape")
    m.barre("Couvercle", (p0[0], p0[1], p0[2] + 70), (p1[0], p1[1], p1[2] + 70), 440, 12, "etape2")
    c = tuple((a + b) / 2 for a, b in zip(p0, p1))
    for t in (.3, .75):
        x, z = p0[0] + (p1[0] - p0[0]) * t, p0[2] + (p1[2] - p0[2]) * t
        for s in (-1, 1):
            m.boite("Suspente", x - 10, x + 10, p0[1] + s * 240 - 10, p0[1] + s * 240 + 10, z, Z_PLAFOND, "acier")
            m.boite("Attache", x - 20, x + 20, p0[1] + min(s * 205, s * 250), p0[1] + max(s * 205, s * 250), z - 20, z + 20, "chassis")
    m.moteur((c[0], c[1], c[2] - 55), "-z", 0.75, "Moteur vibrant")
    return _fiche(m, role, math.dist(p0, p1), 0.75, (3, 8))


def rouleaux(ident, nom, x0, x1, y, larg, z, role, palettes=False):
    """Raccord à rouleaux entre deux machines d'emballage."""
    m = Machine(ident, nom, 12)
    r = 42 if palettes else 25
    for s in (-1, 1):
        m.boite("Rive", x0, x1, y + s * larg / 2 - 25, y + s * larg / 2 + 25, z - 120, z - 5 if palettes else z + 30)
        for x in (x0 + 80, x1 - 140):
            m.boite("Pied", x, x + 60, y + s * larg / 2 - 25, y + s * larg / 2 + 25, 0, z - 120, "chassis")
    n = max(2, int((x1 - x0) / (190 if palettes else 160)))
    for i in range(n):
        m.cyl("Rouleau", (x0 + (i + .5) * (x1 - x0) / n, y - larg / 2 + 25, z - r - 2), "y", r, larg - 50, "acier")
    return _fiche(m, role, x1 - x0, 0.75, (2, 6))
