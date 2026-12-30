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
            m.platine(a, b, 0, 200, 14, 14)
        else:
            suspente(m, a, b, z)


def suspente(m, x, y, z):
    """Tige filetée accrochée à la charpente, avec tendeur à lanterne et écrous."""
    m.cyl("Suspente", (x, y, z), "z", 9, Z_PLAFOND - z, "acier", n=8)
    with m.menu():
        m.boite("Patte de suspente", x - 45, x + 45, y - 30, y + 30, z - 6, z + 6, "chassis")
        m.cyl("Écrou de suspente", (x, y, z + 6), "z", 17, 14, "acier", n=6, plat=True)
        if Z_PLAFOND - z > 900:
            m.cyl("Tendeur", (x, y, z + 420), "z", 19, 170, "galva2", n=6, plat=True)
        m.boite("Crapaud de charpente", x - 60, x + 60, y - 45, y + 45, Z_PLAFOND - 12, Z_PLAFOND, "chassis")


def vis(ident, nom, p0, p1, r, kw, role, sol=None, supports=(), prix=(6, 15), moteur="debut"):
    """Vis sans fin sous carter fermé, de p0 vers p1."""
    m = Machine(ident, nom, 12)
    m.spire = r
    with m.enveloppe():
        m.tube("Vis sous carter", p0, p1, r, "etape")
    L = math.dist(p0, p1)
    u = tuple((b - a) / L for a, b in zip(p0, p1))
    with m.mobile("helice", p0, u, 40):                      # spire figurée par des disques inclinés, au pas du diamètre
        m.tube("Arbre de vis", p0, p1, r * .22, "acier")
        n = max(2, int(L / (1.1 * r)))
        w = (-u[1], u[0], 0) if abs(u[2]) < .9 else (1, 0, 0)
        for i in range(n):
            c = tuple(a + b * L * (i + .5) / n for a, b in zip(p0, u))
            t = i * 2.1
            q = (w[0] * math.cos(t) - u[1] * 0, w[1] * math.cos(t), math.sin(t))
            v = tuple(a + b * .42 for a, b in zip(u, q))
            k = math.sqrt(sum(a * a for a in v))
            m.cyl("Spire de vis", c, tuple(a / k for a in v), r * .88, 7, "acier")
    m.effet("couche", p=list(p0), p1=list(p1), l=r * 1.3, h=r * .5, v=.2, m="farine", dans=1)
    for t in (0.0, 1.0):
        a = tuple(p + c * (L * t - 20) for p, c in zip(p0, u))
        m.cyl("Bride", a, u, r + 35, 40, "etape2")
    q_ = lambda t, dz=0: tuple(a + b * t + (dz if k == 2 else 0) for k, (a, b) in enumerate(zip(p0, u)))
    if abs(u[2]) < .5:                                           # brides de tronçons, trappes de visite et paliers d'extrémité
        nt = max(1, round(L / 2500))
        for i in range(1, nt):
            with m.menu():
                m.cyl("Bride de tronçon", q_(L * i / nt - 14), u, r + 32, 28, "etape2")
            for k in range(8):
                a = 2 * math.pi * (k + .5) / 8
                e = (w[0] * math.cos(a), w[1] * math.cos(a), math.sin(a))
                m.vis_hexa(tuple(c + b * (r + 18) + g * 14 for c, b, g in zip(q_(L * i / nt), e, u)), u, 12)
        for i in range(nt):
            c = q_(L * (i + .5) / nt, r - 4)
            lx, ly = (260, 130) if abs(u[0]) > abs(u[1]) else (130, 260)
            m.boite("Trappe de visite", c[0] - lx, c[0] + lx, c[1] - ly, c[1] + ly, c[2] - 20, c[2] + 26, "etape2")
            for a in (-1, 1):
                for b in (-1, 1):
                    m.vis_hexa((c[0] + a * (lx - 25), c[1] + b * (ly - 25), c[2] + 26), "z", 10)
            with m.menu():
                m.boite("Poignée de trappe", c[0] - 50, c[0] + 50, c[1] - 10, c[1] + 10, c[2] + 26, c[2] + 62, "noir")
        for t, sg in ((-4, -1), (L + 4, 1)):
            with m.menu():
                m.tour("Palier d'extrémité", q_(t), tuple(c * sg for c in u), [(0, r * .55), (24, r * .5), (60, r * .34), (60, 0)], "sombre")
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
    m.bride((p1[0], p1[1], p1[2] - 10), "z", r, 30, 8, "sombre")
    L = math.dist(p0, p1)
    if L > 900 and r > 90:                                       # regard et manchette souple
        u = tuple((b - a) / L for a, b in zip(p0, p1))
        with m.menu():
            for t in (.08, .5, .92):
                m.cyl("Collier de goulotte", tuple(a + b * L * t for a, b in zip(p0, u)), u, r + 9, 34, "galva2")
        c = tuple(a + b * L * .3 for a, b in zip(p0, u))
        m.hublot_rond((c[0], c[1] - r + 6, c[2]), "-y", min(70, r * .5))
    m.effet("chute", p=list(p0), p1=list(p1), l=r, m="farine", dans=1)


def elevateur(ident, nom, x, y, z_in, z_out, role, kw=4, dehors=False, z_pied=0, sens=1, ly=160, godet=(180, 280, 180), pas=220):
    """Élévateur à godets sous gaine. Entrée du côté -sens, sortie du côté +sens. ly : demi-largeur de la gaine ; godet : saillie, largeur, hauteur."""
    e = ly - 160                                                  # surlargeur par rapport à la gaine de base
    m = Machine(ident, nom, 12)
    zt = z_out + 350
    m.boite("Pied d'élévateur", x - 320, x + 320, y - 200 - e, y + 200 + e, z_pied, max(z_in + 250, z_pied + 700))
    z0 = max(z_in + 250, z_pied + 700)
    m.pieces[-1].env = True
    for s in (-1, 1):
        with m.enveloppe():
            m.boite("Gaine", x + s * 200 - 110, x + s * 200 + 110, y - ly, y + ly, z0, zt - 100)
        m.trappe((x + s * 200, y - ly, (z0 + zt) / 2), "-y", 150, 300)
    zg, zh = z_pied + 330, zt + 150
    m.effet("godets", pts=[[x - 200, y, zg], [x - 200, y, zh], [x + 200, y, zh], [x + 200, y, zg]], v=.95, c=list(godet), pas=pas)
    for zz in (zg, zh):
        with m.mobile(f"poulie{zz:.0f}", (x, y, zz), "y", 30):
            m.cyl("Poulie d'élévateur", (x, y - ly + 30, zz), "y", 175, 2 * ly - 60, "acier")
            for i in range(6):
                a = math.pi * i / 3
                m.boite("Bras de poulie", x + 90 * math.cos(a) - 25, x + 90 * math.cos(a) + 25, y - ly + 26, y + ly - 26, zz + 90 * math.sin(a) - 25, zz + 90 * math.sin(a) + 25, "sombre")
    m.capteur("rotation", (x + 320, y + 90, z_pied + 350), "x")
    m.capteur("temperature", (x - 340, y + 120, zt + 150), "-x")
    n = max(1, int((zt - z0) / 1900))
    for i in range(1, n + 1):
        z = z0 + (zt - 100 - z0) * i / (n + 1)
        m.boite("Bride de gaine", x - 340, x + 340, y - 190 - e, y + 190 + e, z, z + 50, "etape2")
        for yy in (y - 176 - e, y + 176 + e):
            m.rang_vis((x - 320, yy, z + 50), (x + 320, yy, z + 50), "z", 105, 10)
    m.boite("Tête d'élévateur", x - 340, x + 340, y - 210 - e, y + 210 + e, zt - 100, zt + 480)
    m.pieces[-1].env = True
    m.cyl("Poulie de tête", (x, y - 240 - e, zt + 150), "y", 60, 480 + 2 * e, "sombre")
    m.boite("Carter de transmission", x - 150, x + 150, y + 210 + e, y + 300 + e, zt, zt + 320, "capot")
    m.moteur((x, y + 300 + e, zt + 150), "y", kw)
    for s in (-1, 1):                                             # tendeurs de sangle et paliers du pied
        with m.menu():
            for dx in (-60, 60):
                m.cyl("Vis de tension", (x + dx, y + s * (235 + e), z_pied + 230), "z", 11, 420, "acier")
            m.boite("Palier tendeur", x - 95, x + 95, y + s * (235 + e) - 28, y + s * (235 + e) + 28, zg - 55, zg + 55, "sombre")
            m.cyl("Couvercle de palier", (x, y + s * (263 + e), zg), "y" if s > 0 else "-y", 40, 14, "acier")
            for dx in (-320, 320):                                # cornières d'angle de la gaine
                m.boite("Cornière de gaine", x + dx - 12, x + dx + 12, y + s * (168 + e) - 12, y + s * (168 + e) + 12, z0, zt - 100, "etape2")
        m.rang_vis((x - 300, y + s * (212 + e), zt - 60), (x + 300, y + s * (212 + e), zt - 60), "y" if s > 0 else "-y", 120, 10)
        m.rang_vis((x - 280, y + s * (202 + e), z0 - 40), (x + 280, y + s * (202 + e), z0 - 40), "y" if s > 0 else "-y", 110, 10)
    if z_pied < 30:
        for a in (-1, 1):
            for b in (-1, 1):
                m.platine(x + a * 330, y + b * 215, z_pied, 130, 14, 14, 2)
    if dehors:
        m.event(x, y, zt + 480, "z", 560, 340)
        m.event(x - sens * 0, y - ly, (z0 + zt) / 2, "-y", 560, 500)
    else:
        m.event_sans_flamme(x, y, zt + 480, 150)
    m.boite("Bec de sortie", x + sens * 340, x + sens * 480, y - 150, y + 150, z_out - 150, z_out + 200, "acier")
    m.boite("Trappe de visite", x - 200, x + 200, y - 212 - e, y - 200 - e, z_pied + 120, z_pied + 450, "inox")
    m.atex(20, x - 300, x + 300, y - 150, y + 150, z_pied + 60, zt + 400)
    H = zt + 480 - z_pied
    m.elev = dict(godet=godet, pas=pas, v=.95)
    m.ports.update(entree=(x - sens * 320, y, z_in), sortie=(x + sens * 480, y, z_out))
    return _fiche(m, role, H, kw, (10, 30), Type="à godets, vitesse lente", Sécurité="évent" + ("" if dehors else " sans flamme") + ", capteurs de déport et de température")


def elevateur_z(ident, nom, p_in, x_v, z_haut, p_out, role, kw=2.2, charge=0):
    """Élévateur en Z à godets basculants, doux pour les billes. Axe x."""
    m = Machine(ident, nom, 12)
    y, z = p_in[1], p_in[2]
    l, h = 210, 330
    x0 = p_in[0] - 220
    with m.enveloppe():
        m.boite("Section basse", x0, x_v + 260, y - l, y + l, z - h, z - 40)
    lc = max(charge, l + 1)
    m.tremie("Bavette de charge", (x0, min(x0 + 560, x_v - 262), y - lc, y + lc), z + 10, (x0, min(x0 + 560, x_v - 262), y - l, y + l), z - 40, "etape2")
    s = 1 if p_out[0] > x_v else -1
    with m.enveloppe():
        m.boite("Gaine verticale", x_v - 260, x_v + 260, y - l, y + l, z - 40, z_haut)
        m.boite("Section haute", x_v - s * 260, p_out[0] + s * 220, y - l, y + l, z_haut, z_haut + 420)
    m.effet("godets", pts=[[x0 + 150, y, z - 110], [x_v - 150, y, z - 110], [x_v - 150, y, z_haut + 320], [p_out[0] + s * 60, y, z_haut + 320], [p_out[0] + s * 60, y, z_haut + 130], [x_v + 150, y, z_haut + 130], [x_v + 150, y, z - 250], [x0 + 150, y, z - 250]],
            v=.5, c=[210, 380, 150], pas=250, plein=[0, 3], m="billes")
    m.elev = dict(godet=(210, 380, 150), pas=250, v=.5)
    m.trappe((x_v, y - l, z + 900), "-y", 300, 420)
    m.trappe((x_v, y - l, z_haut + 210), "-y", 300, 260)
    m.capteur("rotation", (x_v + 260, y - 100, z_haut + 210), "x") if s < 0 else m.capteur("rotation", (x_v - 260, y - 100, z_haut + 210), "-x")
    for a in range(int((z_haut - z) / 1200)):
        zz = z + 600 + a * 1200
        m.boite("Bride de gaine", x_v - 285, x_v + 285, y - l - 25, y + l + 25, zz, zz + 45, "etape2")
        for yy in (y - l - 13, y + l + 13):
            m.rang_vis((x_v - 260, yy, zz + 45), (x_v + 260, yy, zz + 45), "z", 130, 10)
    xa, xb = sorted((x_v - s * 260, p_out[0] + s * 220))
    for a, b, z0, z1 in ((x0, x_v + 260, z - h, z - 40), (xa, xb, z_haut, z_haut + 420)):
        k = max(1, round((b - a) / 900))
        m.panneautage("-y", y - l, a, b, z0, z1, k, 1, 34, 4, "etape2", 210)
        m.panneautage("y", y + l, a, b, z0, z1, k, 1, 34, 4, "etape2", 210)
    k = max(1, round((x_v + 260 - x0) / 1500))
    if z - h > 150 and z - h < 1500:
        for i in range(k + 1):
            for yy in (y - l + 40, y + l - 40):
                xx = x0 + 50 + (x_v + 160 - x0) * i / k
                with m.menu():
                    m.boite("Pied réglable", xx - 25, xx + 25, yy - 25, yy + 25, 0, z - h, "chassis")
                    m.cyl("Vérin de pied", (xx, yy, 0), "z", 45, 16, "noir")
    m.boite("Carter de transmission", x_v - 160, x_v + 160, y + l, y + l + 90, z_haut + 60, z_haut + 380, "capot")
    m.moteur((x_v, y + l + 90, z_haut + 220), "y", kw)
    goulotte(m, (p_out[0], y, z_haut), p_out, 125)
    L = abs(p_out[0] - x0) + z_haut - z
    return _fiche(m, role, L, kw, (18, 45), Type="godets basculants en Z")


def bande(ident, nom, p0, p1, larg, role, kw=1.5, sol=False, matiere=True, capot=True, n_sup=None, moteur_fin=True, prix=(4, 14), mat="billes"):
    """Convoyeur à bande droit selon x ou y, horizontal ou incliné, z = dessus de bande."""
    m = Machine(ident, nom, 12)
    m.tapis = larg
    L = math.dist(p0, p1)
    u = tuple((b - a) / L for a, b in zip(p0, p1))
    axe = "x" if abs(u[0]) > abs(u[1]) else "y"
    v = (0, 1, 0) if axe == "x" else (1, 0, 0)
    dec = lambda p, a, dz: (p[0] + v[0] * a, p[1] + v[1] * a, p[2] + dz)
    with m.defile("bande", u, .5):
        m.barre("Bande", dec(p0, 0, -12), dec(p1, 0, -12), larg, 24, "bande")
        if matiere:
            m.barre("Matière sur bande", dec(p0, 0, 14), dec(p1, 0, 14), larg * .6, 28, mat)
    with m.defile("retour", tuple(-c for c in u), .5):
        m.barre("Brin de retour", dec(p0, 0, -170), dec(p1, 0, -170), larg, 12, "bande")
    for i in range(1, int(L / 1100)):                          # rouleaux porteurs
        c = dec(tuple(a + b * 1100 * i for a, b in zip(p0, u)), -larg / 2, -56)
        m.cyl("Rouleau porteur", c, "y" if axe == "x" else "x", 32, larg, "acier")
        with m.menu():
            for s in (-1, 1):
                q = dec(tuple(a + b * 1100 * i for a, b in zip(p0, u)), s * (larg / 2 + 58), -56)
                m.cyl("Écrou d'axe", q, "y" if axe == "x" else "x", 13, 10, "acier", n=6, plat=True)
            if i % 2:                                             # rouleau de retour et traverse
                m.cyl("Rouleau de retour", dec(tuple(a + b * (1100 * i + 550) for a, b in zip(p0, u)), -larg / 2, -205), "y" if axe == "x" else "x", 26, larg, "acier")
            q = dec(tuple(a + b * (1100 * i + 300) for a, b in zip(p0, u)), 0, -110)
            t = (30, larg / 2 + 10) if axe == "x" else (larg / 2 + 10, 30)
            m.boite("Traverse de bande", q[0] - t[0], q[0] + t[0], q[1] - t[1], q[1] + t[1], q[2] - 25, q[2] + 25, "chassis")
    for s in (-1, 1):
        m.barre("Rive de bande", dec(p0, s * (larg / 2 + 30), -70), dec(p1, s * (larg / 2 + 30), -70), 50, 220)
    for p in (p0, p1):
        c = dec(p, -larg / 2, -92)
        with m.mobile("tambour_a" if p is p0 else "tambour_b", c, "y" if axe == "x" else "x", 40):
            m.cyl("Tambour", c, "y" if axe == "x" else "x", 80, larg, "sombre")
            for i in range(4):
                a = math.pi * i / 2
                o = (76 * math.cos(a), 76 * math.sin(a))
                q = dec(p, 0, -92 + o[1])
                q = (q[0] + (o[0] if axe == "x" else 0), q[1] + (0 if axe == "x" else o[0]), q[2])
                h = larg / 2
                m.boite("Nervure de tambour", q[0] - (8 if axe == "x" else h), q[0] + (8 if axe == "x" else h), q[1] - (h if axe == "x" else 8), q[1] + (h if axe == "x" else 8), q[2] - 8, q[2] + 8, "acier")
    if matiere:
        m.effet("couche", p=list(dec(p0, 0, 34)), p1=list(dec(p1, 0, 34)), l=larg * .55, h=24, v=.5, m=mat, dense=1)
    if capot:
        m.barre("Capot transparent", dec(p0, 0, 150), dec(p1, 0, 150), larg + 60, 6, "poly")
    m.capteur("rotation", dec(tuple(a + b * 200 for a, b in zip(p0, u)), larg / 2 + 55, -70), "y" if axe == "x" else "x")
    with m.menu():
        for s in (-1, 1):                                         # ailes du profil en U, câble d'arrêt d'urgence, tendeurs de tambour
            for dz in (-176, 36):
                m.barre("Aile de rive", dec(p0, s * (larg / 2 + 62), dz), dec(p1, s * (larg / 2 + 62), dz), 14, 8, "etape")
            m.barre("Câble d'arrêt d'urgence", dec(p0, s * (larg / 2 + 78), 60), dec(p1, s * (larg / 2 + 78), 60), 7, 7, "arret")
            for i in range(max(2, int(L / 2500) + 1)):
                q = dec(tuple(a + b * (120 + (L - 240) * i / max(1, int(L / 2500))) for a, b in zip(p0, u)), s * (larg / 2 + 62), 45)
                m.cyl("Œillet de câble", q, "z", 6, 30, "acier")
            for p in (p0, p1):
                q = dec(p, s * (larg / 2 + 72), -92)
                m.boite("Palier de tambour", q[0] - (52 if axe == "x" else 18), q[0] + (52 if axe == "x" else 18), q[1] - (18 if axe == "x" else 52), q[1] + (18 if axe == "x" else 52), q[2] - 42, q[2] + 42, "sombre")
                m.cyl("Vis de tension", tuple(c - b * 190 * (1 if p is p1 else -1) for c, b in zip(q, u)), tuple(b * (1 if p is p1 else -1) for b in u), 8, 150, "acier", n=8)
        q0, q1 = dec(p1, -larg / 2, -150), dec(p1, larg / 2, -150)
        m.barre("Racleur de bande", tuple(c + b * 60 for c, b in zip(q0, u)), tuple(c + b * 60 for c, b in zip(q1, u)), 10, 60, "noir")
        if capot:
            for i in range(max(2, int(L / 1400) + 1)):            # arceaux du capot
                t = 40 + (L - 80) * i / max(1, int(L / 1400))
                c = tuple(a + b * t for a, b in zip(p0, u))
                m.barre("Arceau de capot", dec(c, -larg / 2 - 30, 155), dec(c, larg / 2 + 30, 155), 24, 5, "inox")
                for s in (-1, 1):
                    m.barre("Arceau de capot", dec(c, s * (larg / 2 + 30), 40), dec(c, s * (larg / 2 + 30), 155), 24, 5, "inox")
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
    for a, b in zip(pts, pts[1:]):
        n = int(math.dist(a, b) / 2500)
        for i in range(1, n + 1):
            m.cyl("Manchon de conduit", tuple(p + (q - p) * i / (n + 1) for p, q in zip(a, b)), tuple((q - p) / math.dist(a, b) for p, q in zip(a, b)), r + 12, 90, "sombre")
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
    with m.mobile("couloir", (0, 0, 0), "z", 0, type="vibre", v=10, amp=4):
        m.barre("Couloir vibrant", p0, p1, 420, 110, "etape")
        with m.enveloppe():
            m.barre("Couvercle", (p0[0], p0[1], p0[2] + 70), (p1[0], p1[1], p1[2] + 70), 440, 12, "etape2")
    m.effet("couche", p=[p0[0], p0[1], p0[2] + 62], p1=[p1[0], p1[1], p1[2] + 62], l=340, h=30, v=.25, m="billes", saute=1)
    c = tuple((a + b) / 2 for a, b in zip(p0, p1))
    for t in (.3, .75):
        x, z = p0[0] + (p1[0] - p0[0]) * t, p0[2] + (p1[2] - p0[2]) * t
        for s in (-1, 1):
            suspente(m, x, p0[1] + s * 240, z + 20)
            with m.menu():
                for k in range(6):
                    m.anneau("Ressort de suspension", (x, p0[1] + s * 240, z + 60 + k * 20), "z", 28, 20, 9, "acier")
            m.boite("Attache", x - 20, x + 20, p0[1] + min(s * 205, s * 250), p0[1] + max(s * 205, s * 250), z - 20, z + 20, "chassis")
    m.moteur((c[0], c[1], c[2] - 55), "-z", 0.75, "Moteur vibrant")
    return _fiche(m, role, math.dist(p0, p1), 0.75, (3, 8))


def axes_rouleaux(m, x0, x1, y, demi, z, n):
    """Écrous d'axes de rouleaux, carter de chaîne et moteur-tambour, des deux côtés d'un convoyeur."""
    with m.menu():
        for i in range(n):
            x = x0 + (i + .5) * (x1 - x0) / n
            m.cyl("Écrou d'axe", (x, y - demi, z), "-y", 11, 9, "acier", n=6, plat=True)
        m.boite("Carter de chaîne", x0 + 20, x1 - 20, y + demi, y + demi + 34, z - 45, z + 32, "capot")
        for i in range(max(2, round((x1 - x0) / 500)) + 1):
            k = max(2, round((x1 - x0) / 500))
            m.cyl("Vis de carter", (x0 + 50 + (x1 - x0 - 100) * i / k, y + demi + 34, z), "y", 8, 5, "acier", n=6, plat=True)


def rouleaux(ident, nom, x0, x1, y, larg, z, role, palettes=False):
    """Raccord à rouleaux entre deux machines d'emballage."""
    m = Machine(ident, nom, 12)
    r = 42 if palettes else 25
    for s in (-1, 1):
        m.boite("Rive", x0, x1, y + s * larg / 2 - 25, y + s * larg / 2 + 25, z - 120, z - 5 if palettes else z + 30)
        for x in (x0 + 80, x1 - 140):
            m.boite("Pied", x, x + 60, y + s * larg / 2 - 25, y + s * larg / 2 + 25, 0, z - 120, "chassis")
            m.platine(x + 30, y + s * larg / 2, 0, 130, 10, 10, 2)
    n = max(2, int((x1 - x0) / (190 if palettes else 160)))
    for i in range(n):
        with m.mobile(f"r{i}", (x0 + (i + .5) * (x1 - x0) / n, y, z - r - 2), "y", 60):
            m.cyl("Rouleau", (x0 + (i + .5) * (x1 - x0) / n, y - larg / 2 + 25, z - r - 2), "y", r, larg - 50, "acier")
    axes_rouleaux(m, x0, x1, y, larg / 2 + 25, z - r - 2, n)
    m.capteur("presence", (x0 + (x1 - x0) / 2, y - larg / 2 - 25, z - 60), "-y")
    return _fiche(m, role, x1 - x0, 0.75, (2, 6))
