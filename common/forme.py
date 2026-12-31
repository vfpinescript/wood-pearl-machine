"""Formes de base et classe Machine. Unités : mm. x = sens du flux, y = profondeur, z = hauteur."""
import math
from contextlib import contextmanager
import cadquery as cq
import numpy as np
from cadquery import Solid, Vector, Wire

# Étapes du procédé. La couleur ne sert qu'à l'option « Couleurs par étape » du visualiseur.
ETAPES = {
    1: ("Réception et stockage", (0.58, 0.49, 0.38)),
    2: ("Broyage", (0.62, 0.42, 0.35)),
    3: ("Mélange et dosage", (0.70, 0.59, 0.36)),
    4: ("Formation des billes", (0.47, 0.42, 0.57)),
    5: ("Séchage", (0.62, 0.38, 0.40)),
    6: ("Refroidissement", (0.38, 0.54, 0.65)),
    7: ("Tamisage", (0.35, 0.54, 0.52)),
    8: ("Enrobage", (0.46, 0.56, 0.38)),
    9: ("Mise en boîtes", (0.36, 0.44, 0.60)),
    10: ("Mise en caisse", (0.58, 0.42, 0.52)),
    11: ("Palettisation", (0.38, 0.43, 0.50)),
    12: ("Convoyage", (0.58, 0.61, 0.63)),
    13: ("Aspiration et sécurité", (0.42, 0.56, 0.58)),
    14: ("Bâtiment et stockage", (0.62, 0.63, 0.64)),
    15: ("Contrôle qualité", (0.56, 0.57, 0.46)),
}
# Matériaux : (couleur sRVB, métal, rugosité). Teintes proches du nuancier RAL.
MATERIAUX = {
    "etape": ((0.775, 0.793, 0.785), 0.0, 0.50),        # corps de machine, gris clair RAL 7035
    "etape2": ((0.500, 0.518, 0.522), 0.0, 0.52),       # sous-ensembles, gris poussière RAL 7037
    "capot": ((0.200, 0.325, 0.450), 0.0, 0.45),        # capotages, bleu acier : seule couleur d'accent
    "galva": ((0.690, 0.710, 0.722), 0.55, 0.46),       # tôle galvanisée : convoyeurs, gaines, silos
    "galva2": ((0.560, 0.582, 0.598), 0.55, 0.50),
    "acier": ((0.660, 0.675, 0.685), 0.70, 0.38),       # acier brossé
    "inox": ((0.760, 0.770, 0.775), 0.85, 0.28),
    "chassis": ((0.450, 0.470, 0.486), 0.40, 0.55),     # profilés galvanisés
    "sombre": ((0.205, 0.222, 0.238), 0.10, 0.55),      # gris anthracite RAL 7016
    "moteur": ((0.330, 0.362, 0.390), 0.20, 0.50),
    "secu": ((0.880, 0.665, 0.090), 0.0, 0.55),         # jaune sécurité : garde-corps, passerelles, marquages
    "arret": ((0.560, 0.110, 0.100), 0.0, 0.50),        # coups-de-poing et extincteurs, rouge sombre
    "gris": ((0.420, 0.440, 0.450), 0.05, 0.55),        # cuves, bacs, accessoires
    "noir": ((0.075, 0.080, 0.085), 0.0, 0.70),
    "bande": ((0.130, 0.137, 0.143), 0.0, 0.80),
    "caillebotis": ((0.520, 0.542, 0.555), 0.45, 0.60),
    "carton": ((0.680, 0.590, 0.470), 0.0, 0.90),
    "carton2": ((0.660, 0.571, 0.453), 0.0, 0.90),
    "bois": ((0.700, 0.622, 0.505), 0.0, 0.88),
    "billes": ((0.790, 0.705, 0.565), 0.0, 0.85),
    "humide": ((0.560, 0.450, 0.310), 0.0, 0.62),       # bois mouillé, plus sombre et un peu brillant
    "plaquettes": ((0.640, 0.520, 0.370), 0.0, 0.95),   # chutes de bois de la chaudière
    "eau": ((0.330, 0.430, 0.520), 0.10, 0.45),         # tuyauterie d'eau, gris-bleu
    "liant": ((0.700, 0.690, 0.640), 0.10, 0.45),       # tuyauterie de liant
    "air": ((0.560, 0.600, 0.640), 0.20, 0.45),         # air comprimé
    "ecran": ((0.090, 0.160, 0.220), 0.0, 0.25),
    "verre": ((0.300, 0.375, 0.420), 0.10, 0.08),       # vitres opaques : hublots, pare-brise
    "lampe": ((0.930, 0.940, 0.930), 0.0, 0.30),
    "reserve": ((0.360, 0.380, 0.400), 0.0, 0.80),
    "bigbag": ((0.800, 0.790, 0.750), 0.0, 0.92),
    "calorifuge": ((0.735, 0.748, 0.755), 0.75, 0.34),  # tôle d'aluminium sur isolant
    "conduit": ((0.700, 0.720, 0.732), 0.60, 0.40),
    "event": ((0.640, 0.655, 0.662), 0.50, 0.45),
    "blanc": ((0.850, 0.856, 0.850), 0.0, 0.50),
    "porte": ((0.400, 0.422, 0.438), 0.0, 0.55),
    "beton": ((0.690, 0.694, 0.688), 0.0, 0.96),
    "joint": ((0.500, 0.505, 0.500), 0.0, 0.96),
    "sol_ext": ((0.600, 0.606, 0.604), 0.0, 0.98),
    "mannequin": ((0.560, 0.575, 0.588), 0.0, 0.75),
    "bardage": ((0.780, 0.795, 0.800), 0.05, 0.55),
    "perfo": ((0.640, 0.660, 0.672), 0.55, 0.46),       # tôle perforée : chemins de câbles
    "grille": ((0.470, 0.490, 0.502, 0.40), 0.30, 0.55),      # treillis soudé
    "cuivre": ((0.640, 0.420, 0.270), 0.90, 0.35),
    "vert": ((0.120, 0.400, 0.260), 0.0, 0.55),         # pictogrammes de secours
    "peau": ((0.700, 0.560, 0.470), 0.0, 0.70),
    "tissu": ((0.230, 0.270, 0.320), 0.0, 0.90),        # vêtement de travail
    "gilet": ((0.830, 0.760, 0.200), 0.0, 0.75),
    "poly": ((0.760, 0.820, 0.850, 0.20), 0.0, 0.15),
    "film": ((0.900, 0.930, 0.950, 0.16), 0.0, 0.15),
    "atex20": ((0.100, 0.200, 0.320, 0.42), 0.0, 0.9),
    "atex21": ((0.160, 0.310, 0.460, 0.28), 0.0, 0.9),
    "atex22": ((0.300, 0.450, 0.600, 0.16), 0.0, 0.9),
}
AXES = {"x": Vector(1, 0, 0), "y": Vector(0, 1, 0), "z": Vector(0, 0, 1),
        "-x": Vector(-1, 0, 0), "-y": Vector(0, -1, 0), "-z": Vector(0, 0, -1)}


def rect(x0, x1, y0, y1, z):
    return Wire.makePolygon([Vector(x0, y0, z), Vector(x1, y0, z), Vector(x1, y1, z), Vector(x0, y1, z)], close=True)


def maille_boite(lo, hi):
    """Maillage direct d'un parallélépipède : même résultat que le moteur CAO, bien plus rapide."""
    lo, hi, P, N, T = np.array(lo, float), np.array(hi, float), [], [], []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (0, 1):
            k = len(P)
            for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = lo.copy()
                p[a], p[b], p[c] = (hi if s else lo)[a], (hi if u else lo)[b], (hi if v else lo)[c]
                P.append(p)
                N.append(np.eye(3)[a] * (1 if s else -1))
            T += [(k, k + 1, k + 2), (k, k + 2, k + 3)] if s else [(k, k + 2, k + 1), (k, k + 3, k + 2)]
    return np.array(P), np.array(N), np.array(T, dtype=np.int64)


def segments(r):
    """Nombre de côtés d'un cylindre de rayon r (mm)."""
    for lim, n in ((8, 6), (14, 8), (30, 12), (70, 16), (160, 24), (400, 32), (1200, 48)):
        if r < lim:
            return n
    return 72


def repere(d):
    """Deux vecteurs perpendiculaires à d (unitaire). Même règle dans le visualiseur."""
    a = np.array([0., 0., 1.]) if abs(d[2]) < .9 else np.array([1., 0., 0.])
    u = np.cross(a, d)
    u /= np.linalg.norm(u)
    return u, np.cross(d, u)


def maille_cyl(p, d, L, r0, r1, n, plat=False):
    """Cylindre, tronc de cône, ou prisme à n pans (plat=True : tête de vis)."""
    p, d = np.array(p, float), np.array(d, float)
    u, v = repere(d)
    if plat:
        a = 2 * np.pi * np.arange(n) / n
        k = np.stack([np.arange(n), (np.arange(n) + 1) % n], 1).reshape(-1)
        am = np.repeat(a + np.pi / n, 2)
        ab = a[k]
    else:
        am = ab = 2 * np.pi * np.arange(n + 1) / n
    e = lambda t: np.cos(t)[:, None] * u + np.sin(t)[:, None] * v
    q = len(ab)
    N = e(am) + d * ((r0 - r1) / L)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    P, NN, T = [p + e(ab) * r0, p + d * L + e(ab) * r1], [N, N], []
    for i in (range(0, q, 2) if plat else range(q - 1)):
        T += [(i, i + 1, q + i + 1), (i, q + i + 1, q + i)]
    o = 2 * q
    a = 2 * np.pi * np.arange(n) / n
    for c, r, s in ((p, r0, -1), (p + d * L, r1, 1)):
        if r > 0:
            P += [c[None], c + e(a) * r]
            NN.append(np.repeat((d * s)[None], n + 1, 0))
            for i in range(n):
                j = (i + 1) % n
                T.append((o, o + 1 + i, o + 1 + j) if s > 0 else (o, o + 1 + j, o + 1 + i))
            o += n + 1
    return np.concatenate(P), np.concatenate(NN), np.array(T, dtype=np.int64)


def maille_barre(p, d, L, larg, haut):
    """Poutre rectangulaire d'axe d (larg = horizontal)."""
    P, N, T = maille_boite((-larg / 2, -haut / 2, 0), (larg / 2, haut / 2, L))
    d = np.array(d, float)
    x = np.cross([0, 0, 1], d)
    x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-6 else np.array([1., 0, 0])
    R = np.stack([x, np.cross(d, x), d])
    return P @ R + np.array(p, float), N @ R, T


N_COUDE = 8


def maille_coude(p, d0, d1, R, r, n):
    """Coude cintré : part de p dans la direction d0, finit dans la direction d1, rayon de cintrage R."""
    p, d0, d1 = (np.array(a, float) for a in (p, d0, d1))
    c = float(np.clip(d0 @ d1, -1, 1))
    ang = math.acos(c)
    w = d1 - d0 * c
    w /= np.linalg.norm(w)                                   # vers le centre du coude
    b = np.cross(d0, w)
    P, N, T = [], [], []
    a = 2 * np.pi * np.arange(n + 1) / n
    for k in range(N_COUDE + 1):
        t = ang * k / N_COUDE
        e = -w * math.cos(t) + d0 * math.sin(t)              # du centre vers la fibre moyenne
        q = np.cos(a)[:, None] * e + np.sin(a)[:, None] * b
        P.append(p + w * R + e * R + q * r)
        N.append(q)
    for k in range(N_COUDE):
        for i in range(n):
            o, q = k * (n + 1) + i, (k + 1) * (n + 1) + i
            T += [(o, q + 1, o + 1), (o, q, q + 1)]
    return np.concatenate(P), np.concatenate(N), np.array(T, dtype=np.int64)


def maille_prisme(pts, ext):
    """Plaque découpée : contour plan (convexe) et vecteur d'épaisseur."""
    A, ext = np.array(pts, float), np.array(ext, float)
    n = len(A)
    nf = np.cross(A[1] - A[0], A[2] - A[0])
    if nf @ ext < 0:
        A = A[::-1]
        nf = -nf
    nf = nf / np.linalg.norm(nf)
    P, N, T = [A, A + ext], [np.repeat(-nf[None], n, 0), np.repeat(nf[None], n, 0)], []
    for i in range(1, n - 1):
        T += [(0, i + 1, i), (n, n + i, n + i + 1)]
    o = 2 * n
    for i in range(n):
        a, b = A[i], A[(i + 1) % n]
        m = np.cross(b - a, ext)
        m /= np.linalg.norm(m)
        P.append(np.array([a, b, b + ext, a + ext])), N.append(np.repeat(m[None], 4, 0))
        T += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        o += 4
    return np.concatenate(P), np.concatenate(N), np.array(T, dtype=np.int64)


def maille_tour(p, d, profil, n):
    """Pièce tournée : profil = [(cote le long de l'axe, rayon)…], de l'intérieur vers l'extérieur ; arêtes vives gardées."""
    p, d = np.array(p, float), np.array(d, float)
    u, v = repere(d)
    a = 2 * np.pi * np.arange(n + 1) / n
    e = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
    P, N, T, o = [], [], [], 0
    for (z0, r0), (z1, r1) in zip(profil, profil[1:]):
        l = math.hypot(z1 - z0, r1 - r0)
        if l < 1e-6:
            continue
        nn = e * ((z1 - z0) / l) - d * ((r1 - r0) / l)
        P += [p + d * z0 + e * r0, p + d * z1 + e * r1]
        N += [nn, nn]
        for i in range(n):
            if r0 > 1e-6:
                T.append((o + i, o + i + 1, o + n + 2 + i))
            if r1 > 1e-6:
                T.append((o + i, o + n + 2 + i, o + n + 1 + i))
        o += 2 * (n + 1)
    return np.concatenate(P), np.concatenate(N), np.array(T, dtype=np.int64)


class Piece:
    """Une pièce. La forme CAO n'est calculée que si on la demande (STEP, contrôle des collisions)."""
    __slots__ = ("nom", "_forme", "matiere", "calque", "maille", "bords", "env", "anim", "prim")

    def __init__(self, nom, forme, matiere, calque, env=False, anim=None):
        self.nom, self._forme, self.matiere, self.calque = nom, forme, matiere, calque
        self.maille = self.bords = None
        self.env, self.anim = env, anim      # enveloppe rendue transparente en vue en coupe ; clé de la pièce mobile
        self.prim = None                     # ("boite", …), ("cyl", …), ("barre", …) ou ("coude", …) : redessiné par le visualiseur

    @property
    def forme(self):
        if callable(self._forme):
            self._forme = self._forme()
        return self._forme


class Machine:
    """Un ensemble de pièces nommées et colorées, avec ses points de raccordement et sa fiche."""

    def __init__(self, ident, nom, etape, **fiche):
        self.ident, self.nom, self.etape = ident, nom, etape
        self.fiche = dict(role="", masse_kg=0, kw=0.0, kw_absorbe=None, origine="", prix_keur=(0, 0), specs={})
        self.fiche.update(fiche)
        self.pieces, self.ports = [], {}
        self.mobiles, self.effets = {}, []   # pièces animées, et matière ou jets dessinés par le visualiseur
        self._env, self._anim, self._tag, self._menu, self._sur = False, None, 0, False, None

    # ---------- matériaux ----------
    def matiere(self, c):
        """Les convoyeurs (étape 12) sont en tôle galvanisée au lieu du gris machine."""
        if self.etape == 12:
            c = {"etape": "galva", "etape2": "galva2"}.get(c, c)
        if c not in MATERIAUX:
            raise KeyError(f"matériau inconnu : {c}")
        return c

    def ajoute(self, nom, forme, coul="etape", calque="corps"):
        if calque == "corps" and nom.startswith("Suspente"):      # accroché à la charpente : caché avec elle, vu du dessus
            calque = "haut"
        self.pieces.append(Piece(nom, forme, self.matiere(coul), calque if calque != "corps" else self._sur or ("menu" if self._menu else "corps"), self._env, self._anim))
        return self.pieces[-1]

    # ---------- pièces mobiles et enveloppes ----------
    @contextmanager
    def sur(self, calque):
        """Équipement fixé à une paroi (murav, murar, murg, murd) : caché avec elle."""
        avant, self._sur = self._sur, calque
        yield
        self._sur = avant

    @contextmanager
    def menu(self):
        """Petit matériel (visserie, cornières, câbles) : dessiné de près, absent des fichiers STEP et STL et des contrôles d'allée."""
        avant, self._menu = self._menu, True
        yield
        self._menu = avant

    @contextmanager
    def enveloppe(self):
        """Les pièces ajoutées dans ce bloc deviennent transparentes en vue en coupe."""
        avant, self._env = self._env, True
        yield
        self._env = avant

    def transparent(self, *debuts):
        """Marque comme enveloppe les pièces déjà dessinées dont le nom commence par un de ces textes."""
        n = 0
        for p in self.pieces:
            if p.nom.startswith(debuts):
                p.env = True
                n += 1
        if not n:
            raise ValueError(f"{self.ident} : aucune pièce ne commence par {debuts}")

    @contextmanager
    def mobile(self, cle, p=(0, 0, 0), axe=(0, 0, 1), tr_min=0.0, **k):
        """Pièces qui tournent autour de l'axe (p, axe). tr_min = 0 et type=... pour un mouvement géré par le visualiseur."""
        v = AXES[axe].toTuple() if isinstance(axe, str) else axe
        self.mobiles[cle] = dict(p=[round(float(c), 1) for c in p], axe=[round(float(c), 5) for c in v], tr=tr_min, **k)
        avant, self._anim = self._anim, cle
        yield
        self._anim = avant

    def defile(self, cle, sens, vitesse=0.25):
        """Bande qui défile : sens (vecteur) et vitesse en m/s. À utiliser avec : with m.mobile(...)."""
        return self.mobile(cle, (0, 0, 0), sens, 0.0, type="bande", v=vitesse)

    def incorpore(self, m2, angle_x=0.0, t=(0, 0, 0)):
        """Ajoute les pièces d'une autre machine, tournées de angle_x (degrés) autour de l'axe x puis déplacées de t."""
        from common.export import COTES, mailler
        c, s = math.cos(math.radians(angle_x)), math.sin(math.radians(angle_x))
        R, T = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), np.array(t, float)
        pt = lambda v: [round(float(x), 2) for x in R @ np.array(v, float) + T]
        dr = lambda v: [round(float(x), 5) for x in R @ np.array(v, float)]
        for p in m2.pieces:
            P, N, I = mailler(p)
            f = lambda p=p: p.forme.rotate(Vector(0, 0, 0), Vector(1, 0, 0), angle_x).translate(Vector(*t))
            q = Piece(p.nom, f, p.matiere, p.calque, p.env, p.anim)
            q.maille = P @ R.T + T, N @ R.T, I
            k = p.prim
            if k and k[0] == "boite":                             # un parallélépipède tourné devient une barre d'axe x
                k = ("barre", k[1], (k[2] + k[5]) / 2, (k[3] + k[6]) / 2, 1, 0, 0, 0, 1, 0, k[4] - k[1], k[5] - k[2], k[6] - k[3])
            if k:
                n = 7 if k[0] == "cyl" else 10
                q.prim = (k[0], *pt(k[1:4]), *(c for a in range(4, n, 3) for c in dr(k[a:a + 3])), *k[n:])
            q.bords = p.bords if p.bords is None else p.bords @ R.T + T
            self.pieces.append(q)
        for k, v in m2.mobiles.items():
            self.mobiles[k] = {**v, "p": pt(v["p"]), "axe": dr(v["axe"])}
        for e in m2.effets:
            self.effets.append({k: pt(v) if k in ("p", "p1") else dr(v) if k in ("d", "n", "v") else v for k, v in e.items()})

    def effet(self, genre, **k):
        """Matière en mouvement dessinée par le visualiseur (billes dans une assiette, jet, cascade…). Longueurs en mm."""
        self.effets.append(dict(t=genre, **k))

    # ---------- primitives ----------
    def boite(self, nom, x0, x1, y0, y1, z0, z1, coul="etape", calque="corps"):
        x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
        q = self.ajoute(nom, lambda: Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0)), coul, calque)
        q.maille = maille_boite((x0, y0, z0), (x1, y1, z1))
        q.prim = ("boite", x0, y0, z0, x1, y1, z1)
        return q

    def cyl(self, nom, p, axe, r, h, coul="etape", r2=None, calque="corps", n=None, plat=False):
        d = (AXES[axe] if isinstance(axe, str) else Vector(*axe)).normalized()
        r1 = r if r2 is None else r2
        def forme():
            if plat:
                u, v = (Vector(*a) for a in repere(np.array(d.toTuple())))
                w = Wire.makePolygon([Vector(*p) + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r for k in range(n)], close=True)
                return Solid.extrudeLinear(cq.Face.makeFromWires(w), d * h)
            return Solid.makeCylinder(r, h, Vector(*p), d) if r2 is None else Solid.makeCone(r, r2, h, Vector(*p), d)
        n = n or segments(max(r, r1))
        q = self.ajoute(nom, forme, coul, calque)
        q.maille = maille_cyl(p, d.toTuple(), h, r, r1, n, plat)
        q.prim = ("cyl", *map(float, p), *d.toTuple(), h, r, r1, n + (256 if plat else 0))
        return q

    def anneau(self, nom, p, axe, r_ext, r_int, h, coul="etape", calque="corps"):
        return self.tour(nom, p, axe, [(0, r_int), (0, r_ext), (h, r_ext), (h, r_int), (0, r_int)], coul, calque)

    def tour(self, nom, p, axe, profil, coul="etape", calque="corps", n=None):
        """Pièce tournée autour de axe : profil = [(cote, rayon)…] fermé ou finissant sur l'axe."""
        d = (AXES[axe] if isinstance(axe, str) else Vector(*axe)).normalized()
        def forme():
            pts = list(profil)
            if pts[0] != pts[-1]:
                pts = [(pts[0][0], 0)] * (pts[0][1] > 0) + pts + [(pts[-1][0], 0)] * (pts[-1][1] > 0)
            pl = cq.Plane(Vector(*p), Vector(*repere(np.array(d.toTuple()))[0]), Vector(*repere(np.array(d.toTuple()))[1]) * -1)
            w = cq.Workplane(pl).polyline([(b, a) for a, b in pts]).close()
            return w.revolve(360, (0, 0, 0), (0, 1, 0)).val()
        q = self.ajoute(nom, forme, coul, calque)
        # le profil est orienté pour que les normales sortent
        A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(profil, profil[1:]))
        q.maille = maille_tour(p, d.toTuple(), profil if A < 0 or profil[0] != profil[-1] else profil[::-1], n or segments(max(b for _, b in profil)))
        q.bords = np.zeros((0, 2, 3))
        return q

    def prisme(self, nom, pts, ext, coul="etape", calque="corps"):
        """Plaque découpée à contour convexe : gousset, oreille, panneau."""
        def forme():
            f = cq.Face.makeFromWires(Wire.makePolygon([Vector(*a) for a in pts], close=True))
            return Solid.extrudeLinear(f, Vector(*ext))
        q = self.ajoute(nom, forme, coul, calque)
        q.maille = maille_prisme(pts, ext)
        q.bords = np.zeros((0, 2, 3))
        return q

    def tube(self, nom, p0, p1, r, coul="acier", calque="corps", n=None, suite=0):
        """suite = 1 : raccordé à un coude (pas d'arête aux bouts) ; 2 : bouts cachés, non dessinés."""
        a, b = Vector(*p0), Vector(*p1)
        q = self.cyl(nom, p0, (b - a).toTuple(), r, (b - a).Length, coul, None, calque, n)
        if suite:
            q.prim = (*q.prim[:-1], q.prim[-1] + 512 * suite)
        return q

    def barre(self, nom, p0, p1, larg, haut, coul="acier", calque="corps"):
        """Poutre rectangulaire entre deux points quelconques (larg = horizontal, haut = l'autre axe)."""
        a, b = Vector(*p0), Vector(*p1)
        d, L = (b - a).normalized(), (b - a).Length
        def forme():
            xd = Vector(0, 0, 1).cross(d)
            if xd.Length < 1e-6:
                xd = Vector(1, 0, 0)
            return cq.Workplane(cq.Plane(a, xd, d)).rect(larg, haut).extrude(L).val()
        q = self.ajoute(nom, forme, coul, calque)
        q.maille = maille_barre(p0, d.toTuple(), L, larg, haut)
        x = np.cross([0, 0, 1], d.toTuple())
        x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-6 else np.array([1., 0, 0])
        q.prim = ("barre", *map(float, p0), *d.toTuple(), *x.tolist(), L, larg, haut)
        return q

    def coude(self, nom, p, d0, d1, R, r, coul="acier", calque="corps"):
        d0, d1 = Vector(*d0).normalized(), Vector(*d1).normalized()
        def forme():
            w = (d1 - d0 * d0.dot(d1)).normalized()
            ang = math.degrees(d0.getAngle(d1))
            pl = cq.Plane(Vector(*p), w, d0)
            return cq.Workplane(pl).circle(r).revolve(ang, (R, 0, 0), (R, 1, 0)).val()
        n = segments(r)
        q = self.ajoute(nom, forme, coul, calque)
        q.maille = maille_coude(p, d0.toTuple(), d1.toTuple(), R, r, n)
        q.prim = ("coude", *map(float, p), *d0.toTuple(), *d1.toTuple(), R, r, n)
        return q

    def conduit(self, nom, pts, r, coul="conduit", calque="corps", cintrage=None):
        """Conduit avec coudes cintrés. Les gaines (r > 70) portent des brides et des viroles agrafées."""
        pts = [Vector(*p) for i, p in enumerate(pts) if i == 0 or (Vector(*p) - Vector(*pts[i - 1])).Length > 1]
        deb = pts[0]
        for i in range(1, len(pts)):
            d = (pts[i] - deb).normalized()
            fin = pts[i]
            if i + 1 < len(pts):
                d2 = (pts[i + 1] - pts[i]).normalized()
                ang = d.getAngle(d2)
                if ang > .02 and ang < 3.0:
                    t = math.tan(ang / 2)
                    lmax = min((pts[i] - deb).Length * .9, (pts[i + 1] - pts[i]).Length * (.45 if i + 2 < len(pts) else .9))
                    R = min(cintrage or max(2.2 * r, r + 25), lmax / t)
                    if R > r * 1.02:
                        fin = pts[i] - d * (R * t)
                        self.coude(nom + " coude", fin.toTuple(), d.toTuple(), d2.toTuple(), R, r, coul, calque)
                        suite = pts[i] + d2 * (R * t)
                    else:
                        self.ajoute(nom + " coude", Solid.makeSphere(r * 1.02, pts[i], angleDegrees1=-90), coul, calque)
                        suite = pts[i]
                else:
                    suite = pts[i]
            L = (fin - deb).Length
            if L > 1:
                self.tube(nom, deb.toTuple(), fin.toTuple(), r, coul, calque, suite=1)
                if r > 70 and calque == "corps":
                    with self.menu():
                        k = max(1, round(L / 1500))
                        for q in range(k + 1):
                            c = deb + d * (12 + (L - 24) * q / k)
                            self.cyl("Collet de gaine", (c - d * 5).toTuple(), d.toTuple(), r + 14, 10, "galva2")
                        for q in range(1, int(L / 375)):
                            self.cyl("Agrafure de gaine", (deb + d * (375 * q)).toTuple(), d.toTuple(), r + 2.5, 7, coul)
            if i + 1 < len(pts):
                deb = suite

    def gaine_rect(self, nom, pts, larg, haut, coul="calorifuge"):
        """Gaine rectangulaire de largeur larg selon x, tracée dans un plan (y, z) : tronçons, coudes à aubes, cadres vissés, raidisseurs."""
        x = pts[0][0]
        X0, X1, e = x - larg / 2, x + larg / 2, haut / 2
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            k = 1 if abs(b[1] - a[1]) > abs(b[2] - a[2]) else 2
            lo, hi = min(a[k], b[k]), max(a[k], b[k])
            coin0 = i > 0 if a[k] < b[k] else i < len(pts) - 2       # un coude au bout bas ? au bout haut ?
            coin1 = i < len(pts) - 2 if a[k] < b[k] else i > 0
            lo, hi = lo - (e if coin0 and i == 0 else -e if coin0 else 0), hi + (e if coin1 and i == 0 else -e if coin1 else 0)
            c = a[3 - k]
            B = (lambda m0, m1, d: (X0 - d, X1 + d, m0, m1, c - e - d, c + e + d)) if k == 1 else (lambda m0, m1, d: (X0 - d, X1 + d, c - e - d, c + e + d, m0, m1))
            self.boite(nom, *B(lo, hi, 0), coul)
            n = max(1, round((hi - lo) / 1400))
            with self.menu():
                for q in range(n + 1):
                    m0 = lo + 3 + (hi - lo - 42) * q / n
                    self.boite("Cadre de gaine", *B(m0, m0 + 36, 42), "galva2")
                for q in range(n):
                    m0 = lo + (hi - lo) * (q + .5) / n
                    self.boite("Raidisseur de gaine", *B(m0 - 12, m0 + 12, 14), "galva2")
            for q in range(n + 1):
                m0 = lo + (hi - lo - 36) * q / n
                for j in range(int(larg / 260)):
                    xx = X0 + (j + .5) * larg / int(larg / 260)
                    self.vis_hexa((xx, m0 + 36, c + e + 22) if k == 1 else (xx, c - e - 22, m0 + 36), "y" if k == 1 else "z", 12)

    def flexible(self, nom, pts, r=9, coul="noir", n=7):
        """Câble ou flexible souple passant par des points (courbe lissée)."""
        P = [np.array(p, float) for p in pts]
        P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
        C = []
        for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
            for k in range(n):
                t = k / n
                C.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        C.append(P[-2])
        with self.menu():
            for a, b in zip(C, C[1:]):
                if np.linalg.norm(b - a) > 1:
                    e = (b - a) / np.linalg.norm(b - a) * r * .25
                    self.tube(nom, tuple(a - e), tuple(b + e), r, coul, suite=2)

    def tremie(self, nom, haut, z_haut, bas, z_bas, coul="etape", ouverte=False, calque="corps"):
        """Tronc de pyramide entre deux rectangles (x0, x1, y0, y1), avec cornières boulonnées en haut et en bas."""
        def forme():
            s = Solid.makeLoft([rect(*bas, z_bas), rect(*haut, z_haut)], True)
            if ouverte:
                e = 12
                r = lambda t: (t[0] + e, t[1] - e, t[2] + e, t[3] - e)
                s = s.cut(Solid.makeLoft([rect(*r(bas), z_bas), rect(*r(haut), z_haut)], True))
            return s
        q = self.ajoute(nom, forme() if ouverte else forme, coul, calque)
        if not ouverte:
            c = lambda t, z: [np.array([t[a], t[b], z], float) for a, b in ((0, 2), (1, 2), (1, 3), (0, 3))]
            B, H_ = c(bas, z_bas), c(haut, z_haut)
            if z_haut < z_bas:
                B, H_ = H_, B
            P, N, T = [], [], []
            for f in [B[::-1], H_] + [[B[k], B[(k + 1) % 4], H_[(k + 1) % 4], H_[k]] for k in range(4)]:
                n = np.cross(f[1] - f[0], f[2] - f[0]) + np.cross(f[2] - f[0], f[3] - f[0])
                o = len(P)
                P += f
                N += [n / max(np.linalg.norm(n), 1e-9)] * 4
                T += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
            q.maille = np.array(P), np.array(N), np.array(T, dtype=np.int64)
            A = np.array(P).reshape(-1, 4, 3)
            q.bords = np.concatenate([np.stack([A[:2], np.roll(A[:2], -1, 1)], 2).reshape(-1, 2, 3), np.stack([np.array(B), np.array(H_)], 1)])
        t = min(z_haut, z_bas), max(z_haut, z_bas)
        dx, dy = (max(abs(haut[k] - bas[k]), abs(haut[k + 1] - bas[k + 1])) for k in (0, 2))
        if nom.startswith(("Trémie", "Descente")):                # pentes, pour le contrôle d'écoulement
            self.pentes = getattr(self, "pentes", []) + [(nom, math.degrees(math.atan2(t[1] - t[0], max(dx, dy))), t[1] - t[0])]
        if calque == "corps" and coul not in ("billes", "humide", "plaquettes") and min(haut[1] - haut[0], haut[3] - haut[2]) > 150 and t[1] - t[0] > 150:
            for r_, z, s_ in ((haut, z_haut, -1 if z_haut > z_bas else 1), (bas, z_bas, 1 if z_haut > z_bas else -1)):
                if min(r_[1] - r_[0], r_[3] - r_[2]) > 100:
                    self.collerette(*r_, z, s_)
            a, b = np.array([bas[0], bas[1], bas[2], bas[3]], float), np.array([haut[0], haut[1], haut[2], haut[3]], float)
            with self.menu():                                     # raidisseurs verticaux sur les grandes faces
                for ax in (0, 2):
                    w = max(a[ax + 1] - a[ax], b[ax + 1] - b[ax])
                    for k in range(1, int(w / 700) + 1):
                        f = k / (int(w / 700) + 1)
                        for cote in (0, 1):
                            o = 2 - ax + cote
                            e = -12 if cote == 0 else 12
                            q0, q1 = [0, 0, z_bas], [0, 0, z_haut]
                            q0[ax // 2], q1[ax // 2] = a[ax] + (a[ax + 1] - a[ax]) * f, b[ax] + (b[ax + 1] - b[ax]) * f
                            q0[1 - ax // 2], q1[1 - ax // 2] = a[o] + e, b[o] + e
                            self.barre("Raidisseur de trémie", q0, q1, 8 if ax == 0 else 45, 45 if ax == 0 else 8, "etape2")
        return q

    # ---------- visserie et tôlerie ----------
    def vis_hexa(self, p, axe, d=16, long=0):
        """Tête de vis hexagonale et rondelle, posées en p, sortant dans la direction axe."""
        a = AXES[axe] if isinstance(axe, str) else Vector(*axe).normalized()
        with self.menu():
            self.cyl("Rondelle", p, a.toTuple(), d * 1.0, d * .18, "acier", n=10)
            self.cyl(f"Vis M{d:g}", (Vector(*p) + a * (d * .18)).toTuple(), a.toTuple(), d * .87, d * .62, "acier", n=6, plat=True)
            if long:
                self.cyl("Filetage", (Vector(*p) + a * (d * .8)).toTuple(), a.toTuple(), d / 2, long, "acier", n=8)

    def rang_vis(self, p0, p1, axe, pas=250, d=12, bouts=True):
        """Rangée de vis entre deux points."""
        L = math.dist(p0, p1)
        n = max(1, round(L / pas))
        for k in range(n + 1) if bouts else range(1, n):
            self.vis_hexa(tuple(a + (b - a) * k / n for a, b in zip(p0, p1)), axe, d)

    def collerette(self, x0, x1, y0, y1, z, sens=1, larg=40, pas=260):
        """Cornière boulonnée autour d'une ouverture rectangulaire horizontale. sens : côté où se trouve la tôle."""
        with self.menu():
            z0, z1 = (z, z + 8) if sens > 0 else (z - 8, z)
            for a, b, c, d in ((x0 - larg, x1 + larg, y0 - larg, y0), (x0 - larg, x1 + larg, y1, y1 + larg), (x0 - larg, x0, y0, y1), (x1, x1 + larg, y0, y1)):
                self.boite("Cornière", a, b, c, d, z0, z1, "etape2")
        ax, z_ = ("z", z1) if sens > 0 else ("-z", z0)
        l = larg / 2
        for a, b in (((x0 - l, y0 - l), (x1 + l, y0 - l)), ((x0 - l, y1 + l), (x1 + l, y1 + l)), ((x0 - l, y0 - l), (x0 - l, y1 + l)), ((x1 + l, y0 - l), (x1 + l, y1 + l))):
            self.rang_vis((*a, z_), (*b, z_), ax, pas, 10, bouts=abs(a[1] - b[1]) < 1)

    def panneautage(self, face, pos, a0, a1, b0, b1, na=1, nb=1, larg=60, ep=4, coul="etape2", vis=300, cadre=True):
        """Couvre-joints vissés sur une grande tôle plane. face : normale ; pos : cote du plan ; a = axe horizontal, b = l'autre."""
        d = AXES[face]
        s = d.x + d.y + d.z
        k = "x" if d.x else "y" if d.y else "z"
        def bande(u0, u1, v0, v1):
            e0, e1 = pos, pos + s * ep
            if k == "x":
                self.boite("Couvre-joint", e0, e1, u0, u1, v0, v1, coul)
            elif k == "y":
                self.boite("Couvre-joint", u0, u1, e0, e1, v0, v1, coul)
            else:
                self.boite("Couvre-joint", u0, u1, v0, v1, e0, e1, coul)
        pt = lambda u, v: (pos + s * ep, u, v) if k == "x" else (u, pos + s * ep, v) if k == "y" else (u, v, pos + s * ep)
        with self.menu():
            A = [a0 + (a1 - a0) * i / na for i in range(na + 1)]
            B = [b0 + (b1 - b0) * i / nb for i in range(nb + 1)]
            l = larg / 2
            for i, u in enumerate(A):
                if cadre or 0 < i < na:
                    u = min(max(u, a0 + l), a1 - l)
                    bande(u - l, u + l, b0, b1)
                    if vis:
                        self.rang_vis(pt(u, b0 + 60), pt(u, b1 - 60), face, vis, 8)
            for i, v in enumerate(B):
                if cadre or 0 < i < nb:
                    v = min(max(v, b0 + l), b1 - l)
                    bande(a0 + (larg if cadre else 0), a1 - (larg if cadre else 0), v - l, v + l)
                    if vis:
                        self.rang_vis(pt(a0 + 200, v), pt(a1 - 200, v), face, vis, 8)

    def platine(self, x, y, z=0, c=200, e=16, d=16, n=4):
        """Platine d'ancrage : plaque et chevilles."""
        with self.menu():
            self.boite("Platine d'ancrage", x - c / 2, x + c / 2, y - c / 2, y + c / 2, z, z + e, "chassis")
        r = c / 2 - max(18, c * .13)
        for a, b in ((-1, -1), (1, 1), (-1, 1), (1, -1))[:n]:
            self.vis_hexa((x + a * r, y + b * r, z + e), "z", d, d * 1.2)

    def gousset(self, p, u, v, c=140, e=10, coul="chassis"):
        """Gousset triangulaire soudé dans un angle : p = coin, u et v = directions des deux profilés."""
        P, U, V = np.array(p, float), np.array(u, float), np.array(v, float)
        w = np.cross(U, V)
        with self.menu():
            self.prisme("Gousset", [tuple(P - w * e / 2), tuple(P + U * c - w * e / 2), tuple(P + U * c + V * c * .15 - w * e / 2), tuple(P + V * c + U * c * .15 - w * e / 2), tuple(P + V * c - w * e / 2)], tuple(w * e), coul)

    def ventilateur(self, p, axe, r, larg, coul="etape2", nom="Volute de ventilateur", sortie="z", pieds=None):
        """Ventilateur centrifuge : volute en spirale, joues, ouïe conique, roue, boulonnage. p = centre de la joue côté moteur, r = rayon hors tout."""
        d, P = AXES[axe], Vector(*p)
        v = AXES[sortie]
        u = v.cross(d)
        N = 40
        pt = []
        for k in range(N + 1):                                    # spirale : .70 r → r sur un tour, puis bouche de sortie
            t = 2 * math.pi * k / N
            rr = r * (.70 + .30 * k / N)
            pt.append(u * (-rr * math.cos(t)) + v * (rr * math.sin(-t)))
        pts = [P + q for q in pt]
        bouche = [P + pt[-1] + v * (r * .98), P + pt[0] + v * (r * .98) + u * (r * .25)]
        contour = pts + bouche
        A = np.array([q.toTuple() for q in contour])
        ext = np.array((d * larg).toTuple())
        c = np.array(P.toTuple())
        n = len(A)
        nn = np.array(d.toTuple())
        sens = np.sign(np.cross(A[1] - A[0], A[2] - A[1]) @ nn) or 1
        PP, NN, T = [c, *A, c + ext, *(A + ext)], [-nn] * (n + 1) + [nn] * (n + 1), []
        for i in range(n):
            j = (i + 1) % n
            T += [(0, 1 + i, 1 + j) if sens < 0 else (0, 1 + j, 1 + i), (n + 1, n + 2 + j, n + 2 + i) if sens < 0 else (n + 1, n + 2 + i, n + 2 + j)]
        o = len(PP)
        for i in range(n):
            j = (i + 1) % n
            m_ = np.cross(A[j] - A[i], ext) * sens
            m_ = m_ / np.linalg.norm(m_)
            PP += [A[i], A[j], A[j] + ext, A[i] + ext]
            NN += [m_] * 4
            T += [(o, o + 1, o + 2), (o, o + 2, o + 3)] if sens > 0 else [(o, o + 2, o + 1), (o, o + 3, o + 2)]
            o += 4
        def forme():
            f = cq.Face.makeFromWires(Wire.makePolygon(contour, close=True))
            return Solid.extrudeLinear(f, d * larg)
        q = self.ajoute(nom, forme, coul)
        q.maille, q.bords = (np.array(PP), np.array(NN), np.array(T, dtype=np.int64)), np.zeros((0, 2, 3))
        with self.menu():
            for e in (-5, larg - 3):                              # rebords des joues
                for a, b in zip(contour[::2], contour[2::2]):
                    self.tube("Rebord de volute", (a + d * (e + 4)).toTuple(), (b + d * (e + 4)).toTuple(), 7, coul, n=6)
            f = P + d * larg
            self.tour("Ouïe d'aspiration", f.toTuple(), axe, [(0, r * .46), (0, r * .52), (18, r * .52), (40, r * .60), (44, r * .60), (44, r * .57), (12, r * .46), (0, r * .46)], "galva")
            self.cyl("Fond d'ouïe", (f + d * 1).toTuple(), axe, r * .46, 4, "noir")
            for k in range(9):
                t = 2 * math.pi * k / 9
                w = u * math.cos(t) + v * math.sin(t)
                self.barre("Pale de turbine", (f + d * 6 + w * (r * .14)).toTuple(), (f + d * 6 + (w + d.cross(w) * .25) * (r * .43)).toTuple(), 5, 5, "acier")
            self.anneau("Grille d'aspiration", (f + d * 46).toTuple(), axe, r * .57, r * .53, 6, "acier")
            for k in (-2, -1, 0, 1, 2):
                h = math.sqrt(max(.01, .55 ** 2 - (k * .2) ** 2)) * r
                self.tube("Barreau de grille", (f + d * 48 + u * (k * .2 * r) - v * h).toTuple(), (f + d * 48 + u * (k * .2 * r) + v * h).toTuple(), 4, "acier")
        for k in range(12):
            t = 2 * math.pi * (k + .5) / 12
            self.vis_hexa((P + d * larg + (u * math.cos(t) + v * math.sin(t)) * (r * .64)).toTuple(), axe, 10)
        if abs(d.z) < .5 and pieds is not None:                   # chaise du ventilateur
            for e in (larg * .12, larg * .88):
                for s in (-1, 1):
                    a = P + d * e + u * (s * r * .62)
                    self.barre("Pied de ventilateur", (a.x, a.y, pieds), (P + d * e + u * (s * r * .5) - Vector(0, 0, r * .5)).toTuple(), 60, 12, "chassis")
        return q

    def hublot_rond(self, c, face, r=90):
        """Regard rond vitré, cerclé de vis."""
        d, C = AXES[face], Vector(*c)
        with self.menu():
            self.anneau("Cadre de regard", C.toTuple(), face, r + 28, r, 14, "inox")
            self.cyl("Verre de regard", C.toTuple(), face, r, 8, "verre")
        u, v = (Vector(*x) for x in repere(np.array(d.toTuple())))
        for k in range(8):
            a = math.pi * (k + .5) / 4
            self.vis_hexa((C + d * 14 + (u * math.cos(a) + v * math.sin(a)) * (r + 14)).toTuple(), face, 8)

    def piquage(self, p, axe, r, nom="Piquage", long=90, coul="inox", bouche=True):
        """Tubulure de cuve à bride, avec bride pleine au besoin."""
        d, P = AXES[axe] if isinstance(axe, str) else Vector(*axe).normalized(), Vector(*p)
        with self.menu():
            self.cyl(nom, p, d.toTuple(), r, long, coul)
            self.cyl("Bride de piquage", (P + d * (long - 14)).toTuple(), d.toTuple(), r + 28, 14, coul)
            if bouche:
                self.cyl("Bride pleine", (P + d * long).toTuple(), d.toTuple(), r + 28, 14, coul)
        u, v = (Vector(*x) for x in repere(np.array(d.toTuple())))
        for k in range(6):
            a = math.pi * (k + .5) / 3
            self.vis_hexa((P + d * (long + (14 if bouche else 0)) + (u * math.cos(a) + v * math.sin(a)) * (r + 15)).toTuple(), d.toTuple(), 10)

    def soudure(self, p0, p1, r=5):
        """Cordon de soudure."""
        with self.menu():
            self.tube("Cordon de soudure", p0, p1, r, "galva2", n=6)

    # ---------- éléments récurrents ----------
    def chassis(self, x0, x1, y0, y1, z0, z1, s=80, coul="chassis", nx=2, bas=True):
        """Châssis en tubes carrés : pieds sur platines, longerons, traverses et goussets."""
        xs = [x0 + (x1 - x0 - s) * i / (nx - 1) for i in range(nx)]
        for x in xs:
            for y in (y0, y1 - s):
                self.boite("Pied de châssis", x + 1, x + s - 1, y + 1, y + s - 1, z0, z1 - 1, coul)
                if z0 < 30:
                    self.platine(x + s / 2, y + s / 2, z0, s * 2.1, d=12 if s < 90 else 16)
        for z in ([z1 - s] + ([z0 + 120] if bas and z1 - z0 > 500 else [])):
            for y in (y0, y1 - s):
                self.boite("Longeron", x0, x1, y, y + s, z, z + s, coul)
            for x in (x0, x1 - s):
                self.boite("Traverse", x, x + s, y0 + s, y1 - s, z, z + s, coul)
        if z1 - z0 > 500:
            c = min(180, (z1 - z0) * .25)
            for x in xs:
                for y in (y0 + s / 2, y1 - s / 2):
                    if x > x0:
                        self.gousset((x, y, z1 - s), (-1, 0, 0), (0, 0, -1), c, 8, coul)
                    if x < x1 - s - 1:
                        self.gousset((x + s, y, z1 - s), (1, 0, 0), (0, 0, -1), c, 8, coul)

    @staticmethod
    def taille_moteur(kw):
        r = 60 + 26 * math.sqrt(max(kw, 0.4))
        r = min(r, 330)
        return r, r * 3.1

    def moteur(self, p, axe, kw, nom="Moteur"):
        """Moteur ATEX (type IEC) : bride boulonnée, carcasse à ailettes en long, flasques, capot de ventilateur ajouré, anneau de levage,
        boîte à bornes avec presse-étoupe et câble, plaque signalétique. p = face de bride."""
        r, l = self.taille_moteur(kw)
        d = AXES[axe]
        P = Vector(*p)
        at = lambda k: (P + d * (l * k)).toTuple()
        u, v = (Vector(*a) for a in repere(np.array(d.toTuple())))
        self.cyl(f"{nom} {kw:g} kW", at(.08), axe, r * .93, l * .68, "moteur")
        self.cyl("Bride de moteur", at(0), axe, r * 1.18, l * .035, "moteur")
        self.cyl("Flasque avant", at(.035), axe, r * .80, l * .045, "moteur", r2=r * .98)
        self.cyl("Flasque arrière", at(.76), axe, r * .98, l * .04, "moteur")
        self.tour("Capot de ventilateur", at(.80), axe, [(0, r * 1.04), (l * .17, r * 1.04), (l * .2, r * .90), (l * .2, r * .74), (l * .185, r * .74)], "sombre")
        nb = 20 if r > 75 else 14
        with self.menu():
            for k in range(nb):                                   # ailettes de refroidissement, en long
                a = 2 * math.pi * (k + .5) / nb
                e = u * math.cos(a) + v * math.sin(a)
                q0, q1 = P + d * (l * .10) + e * (r * .97), P + d * (l * .75) + e * (r * .97)
                w = d.cross(e)
                A = [q0 - w * (r * .018), q1 - w * (r * .018), q1 - w * (r * .018) + e * (r * .13), q0 - w * (r * .018) + e * (r * .13)]
                self.prisme("Ailette", [tuple(a_.toTuple()) for a_ in A], (w * (r * .036)).toTuple(), "moteur")
            for k in range(1, 5):                                 # grille du capot
                self.tour("Grille de ventilateur", at(.988), axe, [(0, r * .15 * k + r * .05), (4, r * .15 * k + r * .05), (4, r * .15 * k), (0, r * .15 * k), (0, r * .15 * k + r * .05)], "moteur")
            self.cyl("Ventilateur", at(.90), axe, r * .72, l * .03, "noir")
            self.cyl("Moyeu de grille", at(.985), axe, r * .16, 6, "moteur")
        nv = 8 if r > 150 else 4
        for k in range(nv):
            a = 2 * math.pi * (k + .5) / nv
            e = u * math.cos(a) + v * math.sin(a)
            self.vis_hexa((P + d * (l * .035) + e * (r * 1.08)).toTuple(), axe, 16 if r > 200 else 12 if r > 110 else 8)
        c = P + d * (l * .36)
        if abs(d.z) < 0.5:
            self.boite("Boîte à bornes", c.x - r * .45, c.x + r * .45, c.y - r * .45, c.y + r * .45, c.z + r * .8, c.z + r * 1.4, "sombre")
            n = Vector(0, 0, 1).cross(d)
            self.plaque(c + n * (r * 1.13), n, min(110, r), kw=kw)
            q = c + Vector(0, 0, r * 1.1)
            with self.menu():
                self.boite("Couvercle de boîte à bornes", c.x - r * .49, c.x + r * .49, c.y - r * .49, c.y + r * .49, c.z + r * 1.4, c.z + r * 1.46, "sombre")
                self.cyl("Presse-étoupe", (q - n * (r * .45)).toTuple(), (n * -1).toTuple(), max(10, r * .11), 34, "inox", n=6, plat=True)
                self.anneau("Anneau de levage", (c.x - d.x * r * .9 - n.x * 5, c.y - d.y * r * .9 - n.y * 5, c.z + r * 1.12), n.toTuple(), r * .17, r * .10, 10, "acier")
            for a in (-1, 1):
                for b in (-1, 1):
                    self.vis_hexa((c.x + a * r * .38, c.y + b * r * .38, c.z + r * 1.46), "z", 6)
            g = q - n * (r * .45 + 34)
            self.flexible("Câble moteur", [g.toTuple(), (g - n * (r * .25)).toTuple(), (g - n * (r * .55) - Vector(0, 0, r * .8)).toTuple(), (g - n * (r * .5) - Vector(0, 0, r * 2.1) + d * (r * .4)).toTuple()], max(7, r * .06))
        else:
            self.boite("Boîte à bornes", c.x + r * .8, c.x + r * 1.4, c.y - r * .4, c.y + r * .4, c.z - r * .4, c.z + r * .4, "sombre")
            self.flexible("Câble moteur", [(c.x + r * 1.1, c.y - r * .4, c.z), (c.x + r * 1.1, c.y - r * .8, c.z), (c.x + r * 1.2, c.y - r * 1.1, c.z + r * .6), (c.x + r * 1.2, c.y - r * 1.2, c.z + r * 1.6)], max(7, r * .06))
        return l

    def plaque(self, c, n, larg=120, haut=None, kw=None):
        """Plaque signalétique rivetée : fond clair et lignes gravées. n = normale horizontale."""
        c, n = Vector(*c) if not isinstance(c, Vector) else c, Vector(*n) if not isinstance(n, Vector) else n
        haut = haut or larg * .6
        u = Vector(-n.y, n.x, 0)
        def dalle(nom, a0, a1, z0, z1, e, coul):
            p, q = c + u * a0, c + u * a1 + n * e
            self.boite(nom, p.x, q.x, p.y, q.y, c.z + z0, c.z + z1, coul)
        with self.menu():
            dalle("Plaque signalétique", -larg / 2, larg / 2, -haut / 2, haut / 2, 3, "inox")
            for k in (.55, .15, -.25, -.6):
                dalle("Gravure de plaque", -larg * .4, larg * (.4 if k > 0 else .15), haut * k / 2 - 3, haut * k / 2 + 3, 3.6, "noir")
            for a in (-1, 1):
                for b in (-1, 1):
                    self.cyl("Rivet", (c + u * (a * larg * .46) + Vector(0, 0, b * haut * .43)).toTuple(), n.toTuple(), 3, 5, "acier", n=6)

    def bride(self, p, axe, r, e=30, n=8, coul="etape2"):
        """Bride ronde boulonnée : têtes d'un côté, écrous de l'autre."""
        d = AXES[axe] if isinstance(axe, str) else Vector(*axe).normalized()
        P = Vector(*p)
        self.cyl("Bride", p, d.toTuple(), r + 45, e, coul)
        with self.menu():
            self.cyl("Joint de bride", (P + d * (e * .5 - 1.5)).toTuple(), d.toTuple(), r + 46, 3, "noir")
        u, v = (Vector(*a) for a in repere(np.array(d.toTuple())))
        n = max(n, 4 * round((r + 26) * 2 * math.pi / 130 / 4))
        for k in range(n):
            a = 2 * math.pi * (k + .5) / n
            q = P + (u * math.cos(a) + v * math.sin(a)) * (r + 26)
            self.vis_hexa((q + d * e).toTuple(), d.toTuple(), 12 if r < 250 else 16, 6)
            self.vis_hexa(q.toTuple(), (d * -1).toTuple(), 12 if r < 250 else 16)

    def reducteur(self, p, axe, t, sortie=None, nom="Réducteur"):
        """Réducteur à arbres parallèles de taille t (mm). p = face d'entrée, axe = sens vers la machine. Renvoie sa longueur."""
        d, P = AXES[axe], Vector(*p)
        l = t * 1.25
        u = Vector(0, 0, 1).cross(d)
        def bloc(nom_, a0, a1, b, z0, z1, coul):
            q0, q1 = P + d * a0 - u * b, P + d * a1 + u * b
            self.boite(nom_, q0.x, q1.x, q0.y, q1.y, P.z + z0, P.z + z1, coul)
        bloc(nom, 0, l, t * .55, -t * .75, t * .55, "sombre")
        for k in (.2, .5, .8):
            bloc("Nervure de réducteur", l * k - 6, l * k + 6, t * .59, -t * .72, t * .52, "sombre")
        bloc("Semelle de réducteur", -20, l + 20, t * .68, -t * .85, -t * .75, "sombre")
        bloc("Couvercle de réducteur", 20, l - 20, t * .4, t * .55, t * .62, "etape2")
        with self.menu():
            bloc("Plan de joint", -4, l + 4, t * .60, -t * .06, t * .02, "sombre")
        for k in (.12, .5, .88):
            for s in (-1, 1):
                self.vis_hexa((P + d * (l * k) + u * (s * t * .57) + Vector(0, 0, t * .02)).toTuple(), "z", max(8, t * .06))
        for k in (0, 1):
            for s in (-1, 1):
                self.vis_hexa((P + d * (l * k + (-6 if k == 0 else 6)) + u * (s * t * .62) + Vector(0, 0, -t * .75)).toTuple(), "z", max(10, t * .08))
        self.cyl("Reniflard", (P + d * (l * .5) + Vector(0, 0, t * .62)).toTuple(), "z", 14, 45, "inox")
        q = P + d * (l * .3) + u * (t * .59)
        self.cyl("Voyant d'huile", q.toTuple(), u.toTuple(), 18, 12, "verre")
        with self.menu():
            self.anneau("Cerclage de voyant", q.toTuple(), u.toTuple(), 25, 18, 10, "inox")
            self.cyl("Bouchon de vidange", (P + d * (l * .75) + u * (t * .55) + Vector(0, 0, -t * .62)).toTuple(), u.toTuple(), 13, 16, "inox", n=6, plat=True)
        self.plaque(P + d * (l * .62) - u * (t * .595), u * -1, 110)
        return l

    def accouplement(self, p0, p1, r=55):
        """Arbre, clavettes et accouplement élastique sous carter ajouré."""
        self.tube("Arbre", p0, p1, r * .45, "acier")
        a, b = Vector(*p0), Vector(*p1)
        m = a + (b - a) * .5
        d = (b - a).normalized()
        l = (b - a).Length
        for s in (-1, 1):
            self.cyl("Plateau d'accouplement", (m + d * (s * l * .1 - l * .08)).toTuple(), d.toTuple(), r, l * .16, "acier")
        with self.menu():
            self.cyl("Élastomère d'accouplement", (m - d * (l * .03)).toTuple(), d.toTuple(), r * 1.03, l * .06, "noir")
        u, v = (Vector(*x) for x in repere(np.array(d.toTuple())))
        for k in range(6):
            t = math.pi * k / 3
            self.vis_hexa((m + d * (l * .18) + (u * math.cos(t) + v * math.sin(t)) * (r * .75)).toTuple(), d.toTuple(), max(6, r * .12))
        q0, q1 = a + d * (l * .08), b - d * (l * .08)
        if abs(d.z) < .5:
            u = Vector(0, 0, 1).cross(d)
            p, q = q0 - u * (r * 1.35), q1 + u * (r * 1.35)
            with self.enveloppe():
                self.boite("Carter d'accouplement", p.x, q.x, p.y, q.y, m.z - r * .4, m.z + r * 1.4, "secu")

    REPERES = {"niveau": "LT", "temperature": "TT", "humidite": "MT", "pesage": "WT", "pression": "PT", "rotation": "ST", "debit": "FT", "presence": "ZT"}

    def capteur(self, genre, p, face="-y", nom=None):
        """Capteur : embase, corps, tête avec afficheur, câble et étiquette. Son repère suit la norme ISA (TT-501…)."""
        self._tag += 1
        tag = f"{self.REPERES[genre]}-{self.etape}{self._tag:02d}"
        d, P = AXES[face] if isinstance(face, str) else Vector(*face), Vector(*p)
        lib = {"niveau": "Capteur de niveau", "temperature": "Sonde de température", "humidite": "Capteur d'humidité", "pesage": "Peson", "pression": "Capteur de pression",
               "rotation": "Contrôleur de rotation", "debit": "Débitmètre", "presence": "Détecteur de présence"}[genre]
        self.cyl("Embase de capteur", p, d.toTuple(), 26, 14, "inox", n=6, plat=True)
        self.cyl(f"{nom or lib} {tag}", (P + d * 14).toTuple(), d.toTuple(), 16, 101, "inox")
        c = P + d * 135
        self.boite("Tête de capteur", c.x - 38, c.x + 38, c.y - 38, c.y + 38, c.z - 38, c.z + 38, "capot")
        with self.menu():
            f = (c + d * 38).toTuple()
            self.cyl("Couvercle de capteur", f, d.toTuple(), 34, 14, "capot")
            self.cyl("Afficheur de capteur", (c + d * 52).toTuple(), d.toTuple(), 24, 2, "ecran")
            self.boite("Étiquette de repère", c.x - 45, c.x + 45, c.y - 41, c.y + 41, c.z + 42, c.z + 62, "blanc")
            self.cyl("Presse-étoupe", (c.x, c.y, c.z - 38), "-z", 13, 26, "inox", n=6, plat=True)
        self.flexible("Câble de capteur", [(c.x, c.y, c.z - 60), (c.x, c.y, c.z - 130), (P + d * 95 + Vector(0, 0, -175)).toTuple(), (P + d * 45 + Vector(0, 0, -160)).toTuple(), (P + d * 2 + Vector(0, 0, -120)).toTuple()], 5)
        self.capteurs = getattr(self, "capteurs", []) + [tag]
        return tag

    def trappe(self, c, face, larg=420, haut=420, nom="Trappe de visite", coul="inox"):
        """Trappe de visite : cadre, porte, charnières, poignée et boulons. c = centre sur la paroi."""
        d, C = AXES[face], Vector(*c)
        if abs(d.z) > .5:
            u, v = Vector(1, 0, 0), Vector(0, 1, 0)
        else:
            u, v = Vector(-d.y, d.x, 0), Vector(0, 0, 1)
        def dalle(nom_, a0, a1, b0, b1, e0, e1, coul_):
            p, q = C + u * a0 + v * b0 + d * e0, C + u * a1 + v * b1 + d * e1
            self.boite(nom_, p.x, q.x, p.y, q.y, p.z, q.z, coul_)
        L, H = larg / 2, haut / 2
        dalle("Cadre de trappe", -L - 35, L + 35, -H - 35, H + 35, 0, 14, "etape2")
        dalle(nom, -L, L, -H, H, 14, 26, coul)
        for b in (-H * .6, H * .6):
            dalle("Charnière", -L - 30, -L + 30, b - 25, b + 25, 26, 40, "sombre")
        dalle("Poignée de trappe", L - 70, L - 45, -60, 60, 26, 70, "noir")
        for a in (-L - 18, L + 18):
            for k in range(3 if haut < 500 else 5):
                b = (-H - 18) + (2 * H + 36) * k / (2 if haut < 500 else 4)
                self.vis_hexa((C + u * a + v * b + d * 14).toTuple(), d.toTuple(), 10)
        with self.menu():
            dalle("Joint de trappe", -L - 6, L + 6, -H - 6, H + 6, 12, 16, "noir")
            for b in (-H * .6, H * .6):
                self.cyl("Axe de charnière", (C + u * -(L + 4) + v * (b - 32) + d * 40).toTuple(), v.toTuple(), 7, 64, "acier")

    def vanne_rotative(self, p, axe, r=150, l=400, kw=0.75, nom="Vanne rotative"):
        """Écluse à rotor : corps, flasques boulonnés, rotor à pales, motoréducteur."""
        d, P = AXES[axe], Vector(*p)
        with self.enveloppe():
            self.cyl(nom, (P).toTuple(), d.toTuple(), r, l, "acier")
        self.bride((P - d * 15).toTuple(), axe, r - 25, 20, 8, "etape2")
        self.bride((P + d * (l - 5)).toTuple(), axe, r - 25, 20, 8, "etape2")
        u = Vector(0, 0, 1).cross(d)
        with self.mobile(f"rotor{len(self.mobiles)}", (P + d * (l / 2)).toTuple(), d.toTuple(), 18):
            self.cyl("Arbre de rotor", (P + d * 20).toTuple(), d.toTuple(), 28, l - 40, "inox")
            for k in range(6):
                a = math.pi * k / 3
                w = u * math.cos(a) + Vector(0, 0, math.sin(a))
                q = P + d * (l / 2) + w * (r * .55)
                s_ = cq.Workplane(cq.Plane(q, d, d.cross(w))).rect(l - 60, r * .8).extrude(6).val()
                self.ajoute("Pale de rotor", s_, "inox")
        self.moteur((P + d * (l + 25)).toTuple(), axe, kw, "Motoréducteur de vanne")

    def registre(self, p, axe, r, nom="Registre de réglage"):
        """Registre à papillon : manchette, axe et levier gradué."""
        d, P = AXES[axe] if isinstance(axe, str) else Vector(*axe), Vector(*p)
        self.cyl(nom, (P - d * 60).toTuple(), d.toTuple(), r + 22, 120, "gris")
        u = Vector(0, 1, 0) if abs(d.y) < .5 else Vector(1, 0, 0)
        self.cyl("Axe de registre", (P - u * (r + 40)).toTuple(), u.toTuple(), 12, 2 * r + 130, "acier")
        q = P - u * (r + 60)
        self.boite("Levier de registre", q.x - 14, q.x + 14, q.y - 8, q.y + 8, q.z - 20, q.z + 150, "sombre")

    def buse(self, p, vers, angle=35, portee=700, debit=1.0):
        """Buse de pulvérisation, avec son jet dessiné par le visualiseur. vers = direction du jet."""
        d, P = Vector(*vers).normalized(), Vector(*p)
        self.cyl("Corps de buse", (P - d * 60).toTuple(), d.toTuple(), 20, 60, "inox")
        self.cyl("Buse de pulvérisation", P.toTuple(), d.toTuple(), 16, 28, "acier", r2=9)
        self.effet("jet", p=[round(c, 1) for c in (P + d * 28).toTuple()], d=[round(c, 4) for c in d.toTuple()], a=angle, l=portee, q=debit)

    def aru(self, x, y, z=1100, face="-y", poteau=True):
        """Arrêt d'urgence coup-de-poing à collerette, sur poteau au besoin."""
        d = AXES[face]
        if poteau:
            self.boite("Poteau d'arrêt d'urgence", x - 25, x + 25, y - 25, y + 25, 0, z - 80, "chassis")
            self.platine(x, y, 0, 160, 10, 10)
        self.boite("Boîtier d'arrêt d'urgence", x - 65, x + 65, y - 65, y + 65, z - 80, z + 80, "blanc")
        P = Vector(x, y, z)
        self.tour("Arrêt d'urgence", (P + d * 65).toTuple(), face, [(0, 22), (18, 22), (22, 40), (38, 42), (48, 34), (52, 0)], "arret")
        with self.menu():
            self.anneau("Collerette d'arrêt d'urgence", (P + d * 65).toTuple(), face, 52, 30, 12, "secu")
            self.cyl("Presse-étoupe", (x, y, z - 80), "-z", 13, 24, "inox", n=6, plat=True)
        for a in (-1, 1):
            q = P + d * 65 + Vector(-d.y, d.x, 0) * (52 * a) + Vector(0, 0, 66)
            self.vis_hexa(q.toTuple(), face, 5)

    def armoire(self, x, y, face="-y", h=1800, larg=600):
        """Armoire de commande : socle, porte à charnières, écran tactile, voyants, sélecteurs, sectionneur, grilles, colonne lumineuse, câbles."""
        s = -1 if face == "-y" else 1
        f = y + s * 150
        def d_(nom, x0, x1, e0, e1, z0, z1, c):
            self.boite(nom, x0, x1, f + s * e0, f + s * e1, z0, z1, c)
        self.boite("Socle d'armoire", x + 10, x + larg - 10, y - 140, y + 140, 0, 100, "sombre")
        self.boite("Coffret de commande", x, x + larg, y - 150, y + 150, 100, h, "blanc")
        d_("Joint de porte", x + 14, x + larg - 14, 0, 3, 130, h - 30, "sombre")
        d_("Porte d'armoire", x + 20, x + larg - 20, 0, 14, 136, h - 36, "blanc")
        d_("Écran", x + larg * .2, x + larg * .8, 14, 24, h - 500, h - 200, "ecran")
        d_("Cadre d'écran", x + larg * .17, x + larg * .83, 14, 18, h - 520, h - 180, "sombre")
        with self.menu():
            w, x0 = larg * .6, x + larg * .2                      # synoptique affiché
            d_("Bandeau d'affichage", x0 + 8, x0 + w - 8, 24, 25, h - 232, h - 212, "capot")
            for k in range(4):
                d_("Voyant d'affichage", x0 + 14 + k * w * .24, x0 + 14 + k * w * .24 + w * .17, 24, 25, h - 300, h - 256, "lampe" if k != 2 else "secu")
            for k in range(7):
                z_ = 26 + 70 * abs(math.sin(k * 1.9 + x))
                d_("Courbe d'affichage", x0 + 16 + k * w * .13, x0 + 16 + k * w * .13 + w * .07, 24, 25, h - 480, h - 480 + z_, "eau")
            for k in range(3):
                d_("Charnière d'armoire", x + 4, x + 26, 0, 22, 300 + k * (h - 640) / 2, 380 + k * (h - 640) / 2, "sombre")
            d_("Poignée d'armoire", x + larg - 62, x + larg - 38, 14, 44, h * .46, h * .46 + 150, "noir")
            self.cyl("Serrure", (x + larg - 50, f + s * 14, h * .46 - 40), face, 13, 8, "inox")
            for k in range(2):
                for a in (0, 1):
                    self.anneau("Anneau de levage", (x + 50 + a * (larg - 100), y - 90 + k * 180, h + 22), "y", 24, 14, 8, "acier")
            for k in range(6):
                self.cyl("Presse-étoupe", (x + larg * (.33 + .07 * k), y, h), "z", 11, 22, "noir", n=6, plat=True)
            self.boite("Pochette à plans", x + larg, x + larg + 22, y - 110, y + 110, h * .4, h * .4 + 320, "gris")
        for k, c in enumerate(("vert", "lampe", "secu", "arret")):
            q = (x + larg * (.26 + .16 * k), f + s * 14, h - 575)
            self.cyl("Voyant", q, face, 12, 14, c)
            with self.menu():
                self.anneau("Bague de voyant", q, face, 17, 12, 8, "acier")
                d_("Étiquette gravée", q[0] - 20, q[0] + 20, 14, 16, h - 612, h - 600, "noir")
        self.cyl("Sectionneur", (x + larg * .8, f + s * 14, h - 700), face, 36, 30, "noir")
        d_("Poignée de sectionneur", x + larg * .8 - 9, x + larg * .8 + 9, 44, 62, h - 740, h - 660, "arret")
        with self.menu():
            d_("Fond de sectionneur", x + larg * .8 - 45, x + larg * .8 + 45, 14, 17, h - 745, h - 655, "secu")
            self.cyl("Sélecteur", (x + larg * .24, f + s * 14, h - 700), face, 18, 26, "noir")
            d_("Index de sélecteur", x + larg * .24 - 3, x + larg * .24 + 3, 40, 44, h - 700, h - 684, "lampe")
        for z0, nb in ((210, 6), (h - 1130, 5)):
            for k in range(nb):
                d_("Grille d'aération", x + larg * .25, x + larg * .75, 14, 20, z0 + k * 28, z0 + 14 + k * 28, "sombre")
        self.plaque(Vector(x + larg * .32, f + s * 14, h - 860), Vector(0, s, 0), 150)
        self.tour("Arrêt d'urgence", (x + larg / 2, f + s * 14, h - 700), face, [(0, 22), (18, 22), (22, 40), (38, 42), (48, 34), (52, 0)], "arret")
        with self.menu():
            self.anneau("Collerette d'arrêt d'urgence", (x + larg / 2, f + s * 14, h - 700), face, 54, 30, 8, "secu")
        self.boite("Remontée de câbles", x + larg * .3, x + larg * .7, y - 60, y + 60, h, h + 500, "galva2")
        with self.menu():                                         # colonne lumineuse
            q = x + larg * .12
            self.cyl("Pied de colonne lumineuse", (q, y, h), "z", 14, 160, "acier")
            for k, c in enumerate(("vert", "secu", "arret")):
                self.cyl("Feu de colonne", (q, y, h + 160 + k * 52), "z", 29, 48, c)
                self.cyl("Bague de colonne", (q, y, h + 208 + k * 52), "z", 30, 4, "sombre")
            self.cyl("Coiffe de colonne", (q, y, h + 316), "z", 29, 14, "noir")

    def chemin_cables(self, pts, larg=300, calque="corps"):
        """Chemin de câbles en dalle perforée : fond, ailes, échelons et trois câbles, le long de points à la même altitude ou verticaux."""
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(*a), Vector(*b)
            d = (b - a).normalized()
            if abs(d.z) > .5:
                n = Vector(1, 0, 0)
                self.boite("Goulotte de câbles", a.x - larg / 2, a.x + larg / 2, a.y - 30, a.y + 30, min(a.z, b.z), max(a.z, b.z), "galva2", "haut")
                continue
            u = Vector(0, 0, 1).cross(d)
            p, q = a - u * (larg / 2), b + u * (larg / 2)
            self.boite("Chemin de câbles", p.x, q.x, p.y, q.y, a.z, a.z + 4, "perfo", calque)
            for s in (-1, 1):
                p, q = a + u * (s * larg / 2 - 4), b + u * (s * larg / 2 + 4)
                self.boite("Aile de chemin de câbles", p.x, q.x, p.y, q.y, a.z, a.z + 60, "galva2", calque)
            L = (b - a).Length
            for k in range(1, int(L / 3000) + 1):                 # éclisses boulonnées
                c = a + d * (3000 * k)
                for s in (-1, 1):
                    p, q = c - d * 90 + u * (s * (larg / 2 + 4) - 2), c + d * 90 + u * (s * (larg / 2 + 4) + 2)
                    with self.menu():
                        self.boite("Éclisse", p.x, q.x, p.y, q.y, a.z + 12, a.z + 48, "galva", calque)
            for k in (-.38, -.3, -.2, -.1, .02, .12, .3, .38)[::1 if larg > 200 else 2]:
                self.tube("Câble", (a + u * (larg * k) + Vector(0, 0, 20)).toTuple(), (b + u * (larg * k) + Vector(0, 0, 20)).toTuple(), 13, "sombre", calque)

    def tuyau(self, nom, pts, r, coul="acier", colliers=True):
        """Tuyauterie avec coudes, brides aux extrémités et colliers tous les 2,5 m."""
        pts = [q for i, q in enumerate(pts) if i == 0 or math.dist(q, pts[i - 1]) > 1]
        if len(pts) < 2:
            return
        self.conduit(nom, pts, r, coul)
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(*a), Vector(*b)
            l = (b - a).Length
            if l < 1:
                continue
            d = (b - a) * (1 / l)
            if colliers:
                for k in range(1, int(l / 2500) + 1):
                    c = a + d * (2500 * k)
                    self.cyl("Collier de tuyauterie", c.toTuple(), d.toTuple(), r + 7, 26, "galva2")
                    if abs(d.z) < .5:
                        with self.menu():
                            self.boite("Patte de collier", c.x - 14, c.x + 14, c.y - 14, c.y + 14, c.z + r + 5, c.z + r + 60, "galva2")
        for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            d = (Vector(*q) - Vector(*p)).normalized()
            self.cyl("Bride de tuyauterie", p, d.toTuple(), r + 24, 18, "sombre")
            u, v = (Vector(*x) for x in repere(np.array(d.toTuple())))
            for k in range(4):
                t = math.pi * (k + .5) / 2
                self.vis_hexa((Vector(*p) + d * 18 + (u * math.cos(t) + v * math.sin(t)) * (r + 13)).toTuple(), d.toTuple(), 8)

    def vanne(self, p, axe, r, nom="Vanne d'isolement"):
        """Vanne à volant sur une tuyauterie horizontale : corps, brides, chapeau, tige, volant à branches."""
        d, P = AXES[axe], Vector(*p)
        self.cyl(nom, (P - d * 40).toTuple(), axe, r + 18, 80, "gris")
        with self.menu():
            for s in (-1, 1):
                self.cyl("Bride de vanne", (P + d * (s * 52 - 7)).toTuple(), axe, r + 30, 14, "gris")
            self.tour("Chapeau de vanne", (P.x, P.y, P.z + r * .6), "z", [(0, r + 10), (30, r + 6), (52, 16), (70, 14), (70, 0)], "gris")
        self.cyl("Tige de vanne", (P.x, P.y, P.z + r), "z", 8, 130, "acier")
        self.anneau("Volant de vanne", (P.x, P.y, P.z + r + 125), "z", 62, 52, 12, "arret")
        with self.menu():
            for k in range(3):
                a = math.pi * k / 3
                self.tube("Branche de volant", (P.x - 54 * math.cos(a), P.y - 54 * math.sin(a), P.z + r + 131), (P.x + 54 * math.cos(a), P.y + 54 * math.sin(a), P.z + r + 131), 5, "arret")

    def garde_corps(self, pts, z, ferme=False):
        """Garde-corps tubulaire de 1100 mm (EN ISO 14122-3) : montants sur platines, main courante, sous-lisse et plinthe."""
        if ferme:
            pts = list(pts) + [pts[0]]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            L = math.hypot(xb - xa, yb - ya)
            n = max(1, math.ceil(L / 1400))
            for i in range(n + 1):
                x, y = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
                self.cyl("Montant de garde-corps", (x, y, z), "z", 19, 1080, "secu", n=12)
                with self.menu():
                    self.boite("Platine de garde-corps", x - 45, x + 45, y - 45, y + 45, z, z + 8, "secu")
                    self.ajoute("Boule de garde-corps", Solid.makeSphere(26, Vector(x, y, z + 1080), angleDegrees1=-90), "secu") if i in (0, n) else None
                for a, b in ((-30, -30), (30, 30)):
                    self.vis_hexa((x + a, y + b, z + 8), "z", 10)
            for h, r in ((550, 15), (1080, 21)):
                self.tube("Lisse" if h < 1000 else "Main courante", (xa, ya, z + h), (xb, yb, z + h), r, "secu", n=12)
            self.barre("Plinthe", (xa, ya, z + 60), (xb, yb, z + 60), 8, 110, "secu")

    def passerelle(self, x0, x1, y0, y1, z, cotes="NSEO", pieds=True, z_sol=0):
        """Plancher caillebotis sur solives et rives en U. cotés protégés : N = +y, S = -y, E = +x, O = -x."""
        self.boite("Caillebotis", x0, x1, y0, y1, z - 40, z, "caillebotis")
        for y in (y0, y1 - 60):
            self.boite("Rive de passerelle", x0, x1, y, y + 60, z - 160, z - 40, "chassis")
        with self.menu():
            k = max(1, round((x1 - x0) / 1000))
            for i in range(k + 1):
                x = x0 + 30 + (x1 - x0 - 60) * i / k
                self.boite("Solive", x - 25, x + 25, y0 + 60, y1 - 60, z - 130, z - 40, "chassis")
            for x in np.arange(x0 + 300, x1 - 100, 600):
                for y in (y0 + 30, y1 - 30):
                    self.cyl("Clip de caillebotis", (float(x), y, z), "z", 16, 6, "acier", n=8)
        if pieds:
            n = max(2, math.ceil((x1 - x0) / 3000) + 1)
            for i in range(n):
                x = x0 + (x1 - x0 - 80) * i / (n - 1)
                for y in (y0, y1 - 80):
                    self.boite("Pied de passerelle", x, x + 80, y, y + 80, z_sol, z - 160, "chassis")
                    if z_sol < 30:
                        self.platine(x + 40, y + 40, z_sol, 180, 12, 14)
                    if i:
                        self.gousset((x, y + 40, z - 160), (-1, 0, 0), (0, 0, -1), 200, 8)
                    if i < n - 1:
                        self.gousset((x + 80, y + 40, z - 160), (1, 0, 0), (0, 0, -1), 200, 8)
                    if z - z_sol > 1800 and i < n - 1 and i % 2 == 0 and y == y1 - 80:      # croix de contreventement au fond
                        x2 = x0 + (x1 - x0 - 80) * (i + 1) / (n - 1)
                        with self.menu():
                            self.barre("Contreventement", (x + 80, y + 40, z_sol + 200), (x2, y + 40, z - 220), 8, 50, "chassis")
                            self.barre("Contreventement", (x + 80, y + 48, z - 220), (x2, y + 48, z_sol + 200), 8, 50, "chassis")
        seg = {"N": ((x0, y1 - 20), (x1, y1 - 20)), "S": ((x0, y0 + 20), (x1, y0 + 20)),
               "E": ((x1 - 20, y0), (x1 - 20, y1)), "O": ((x0 + 20, y0), (x0 + 20, y1))}
        for c in cotes:
            self.garde_corps(seg[c], z)

    def escalier(self, x_haut, y0, y1, z, sens=-1):
        """Escalier à 45° le long de x : arrive en x_haut à la cote z, part vers sens. Marches caillebotis à nez antidérapant."""
        n = max(2, round(z / 200))
        for i in range(1, n):
            x = x_haut + sens * (z / n) * (n - i)
            self.boite("Marche", x - 130, x + 130, y0 + 40, y1 - 40, z / n * i - 30, z / n * i, "caillebotis")
            with self.menu():
                self.boite("Nez de marche", x + sens * 100, x + sens * 132, y0 + 40, y1 - 40, z / n * i - 32, z / n * i + 2, "secu")
        for y in (y0 + 20, y1 - 20):
            self.barre("Limon", (x_haut + sens * z, y, 60), (x_haut, y, z - 60), 40, 160, "chassis")
            self.platine(x_haut + sens * (z - 60), y, 0, 170, 12, 12)
            for h, r in ((550, 15), (1000, 21)):
                self.tube("Main courante" if h > 900 else "Lisse", (x_haut + sens * z, y, h), (x_haut, y, z + h), r, "secu", n=12)
            for t in ((0.02, 0.35, 0.68, 0.98) if z > 1500 else (0.05, 0.5, 0.95)):
                x = x_haut + sens * z * (1 - t)
                self.cyl("Montant d'escalier", (x, y, z * t), "z", 19, 1000, "secu", n=12)

    def echelle(self, x, y, z0, z1, vers="-x", crinoline=True):
        """Échelle verticale posée en (x, y), dos vers la machine, avec pattes de fixation et crinoline."""
        d = AXES[vers]
        t = Vector(-d.y, d.x, 0)
        P = Vector(x, y, 0)
        for s in (-220, 220):
            q = P + t * s
            self.tube("Montant d'échelle", (q.x, q.y, z0), (q.x, q.y, z1), 22, "acier")
            with self.menu():
                for k in range(int((z1 - z0) / 1800) + 1):
                    z = z0 + 500 + 1800 * k
                    if z < z1 - 200:
                        self.barre("Patte d'échelle", (q.x, q.y, z), (q.x - d.x * 90, q.y - d.y * 90, z), 40, 8, "acier")
        for i in range(int((z1 - z0) / 300)):
            a, b = P + t * -220, P + t * 220
            z = z0 + 250 + 300 * i
            if z < z1:
                self.tube("Barreau", (a.x, a.y, z), (b.x, b.y, z), 14, "acier")
        if crinoline and z1 - z0 > 3000:
            z = z0 + 2300
            while z < z1:
                pts = [P + t * (350 * math.cos(a)) + d * (700 * math.sin(a)) for a in [math.pi * k / 10 for k in range(11)]]
                for a, b in zip(pts, pts[1:]):
                    self.barre("Crinoline", (a.x, a.y, z), (b.x, b.y, z), 8, 50, "acier")
                z += 900
            for k in (1, 3, 5, 7, 9):
                a = math.pi * k / 10
                q = P + t * (350 * math.cos(a)) + d * (700 * math.sin(a))
                self.barre("Crinoline", (q.x, q.y, z0 + 2300), (q.x, q.y, z - 900), 30, 8, "acier")

    def event(self, x, y, z, face, larg=900, haut=600):
        """Évent d'explosion : cadre et membrane de rupture."""
        d = AXES[face]
        if abs(d.z) > .5:
            f = lambda m, e0, e1: (x - larg / 2 + m, x + larg / 2 - m, y - haut / 2 + m, y + haut / 2 - m, z + d.z * e0, z + d.z * e1)
        elif abs(d.x) > .5:
            f = lambda m, e0, e1: (x + d.x * e0, x + d.x * e1, y - larg / 2 + m, y + larg / 2 - m, z - haut / 2 + m, z + haut / 2 - m)
        else:
            f = lambda m, e0, e1: (x - larg / 2 + m, x + larg / 2 - m, y + d.y * e0, y + d.y * e1, z - haut / 2 + m, z + haut / 2 - m)
        self.boite("Cadre d'évent d'explosion", *f(0, 0, 40), "sombre")
        self.boite("Membrane d'évent d'explosion", *f(50, 40, 60), "event")

    def event_sans_flamme(self, x, y, z, r=230):
        """Évent sans flamme, pour les appareils placés dans le hall."""
        self.cyl("Bride d'évent", (x, y, z), "z", r * 1.12, 30, "sombre")
        self.cyl("Évent sans flamme", (x, y, z + 30), "z", r, 260, "event")
        self.cyl("Coiffe d'évent", (x, y, z + 290), "z", r * 1.08, 30, "sombre")

    def atex(self, zone, x0, x1, y0, y1, z0, z1):
        self.boite(f"Zone ATEX {zone}", x0, x1, y0, y1, z0, z1, f"atex{zone}", "atex")

    def panneau_ex(self, x, y, z, face="-y", c=320):
        """Panneau triangulaire jaune et noir de zone ATEX."""
        d = AXES[face]
        u = Vector(-d.y, d.x, 0)
        for k, e0, e1, coul in ((1.0, 0, 10, "noir"), (0.80, 10, 16, "blanc")):
            h = c * 0.866
            C = Vector(x, y, z + h / 3) + d * e0
            r = c * 0.577 * k
            pts = [C + u * (r * math.cos(a)) + Vector(0, 0, r * math.sin(a)) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
            f = cq.Face.makeFromWires(Wire.makePolygon(pts, close=True))
            self.ajoute("Panneau zone Ex", Solid.extrudeLinear(f, d * (e1 - e0)), coul)
        # lettres E et X simplifiées
        def trait(a0, b0, a1, b1):
            o = Vector(x, y, z + c * .10) + d * 20
            p, q = o + u * a0 + Vector(0, 0, b0), o + u * a1 + Vector(0, 0, b1)
            self.barre("Marquage Ex", p.toTuple(), q.toTuple(), 8, 8, "noir")
        k = c / 320
        trait(-55 * k, 0, -55 * k, 80 * k)
        for b in (2, 40, 78):
            trait(-55 * k, b * k, -12 * k, b * k)
        trait(8 * k, 0, 58 * k, 80 * k)
        trait(8 * k, 80 * k, 58 * k, 0)

    def operateur(self, x, y, z=0, cap=0.0, bras=0):
        """Opérateur de 1,76 m équipé (casque, gilet, chaussures) pour donner l'échelle. cap = orientation en degrés ; bras = 1 : un bras tendu vers un écran."""
        c, sn, n = math.cos(math.radians(cap)), math.sin(math.radians(cap)), len(self.pieces)
        W = lambda a, b, h: (x + a * c - b * sn, y + a * sn + b * c, z + h)      # a = devant, b = gauche
        def loft(nom, sect, coul):                                              # sections elliptiques (h, demi-épaisseur, demi-largeur, avance)
            m_ = 20
            t = 2 * np.pi * np.arange(m_ + 1) / m_
            P = np.array([[W(a + e * math.cos(q), l * math.sin(q), h) for q in t] for h, e, l, a in sect])
            N = np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), np.gradient(P, axis=0))
            N[:, 0] = N[:, -1] = np.cross(P[:, 1] - P[:, -2], np.gradient(P, axis=0)[:, 0])
            N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
            T = [(k * (m_ + 1) + i, k * (m_ + 1) + i + 1, (k + 1) * (m_ + 1) + i + 1) for k in range(len(sect) - 1) for i in range(m_)]
            T += [(k * (m_ + 1) + i, (k + 1) * (m_ + 1) + i + 1, (k + 1) * (m_ + 1) + i) for k in range(len(sect) - 1) for i in range(m_)]
            q = self.ajoute(nom, lambda: Solid.makeCylinder(sect[1][1], sect[-1][0] - sect[0][0], Vector(*W(0, 0, sect[0][0]))), coul)
            q.maille, q.bords = (P.reshape(-1, 3), N.reshape(-1, 3), np.array(T, dtype=np.int64)), np.zeros((0, 2, 3))
        def membre(nom, a, b, r0, r1, coul):
            A, B = Vector(*W(*a)), Vector(*W(*b))
            self.cyl(nom, A.toTuple(), (B - A).toTuple(), r0, (B - A).Length, coul, r2=r1, n=14)
            self.ajoute(nom, Solid.makeSphere(r1, B, angleDegrees1=-90), coul)
        for s in (-1, 1):
            av = 40 * s
            loft("Chaussure de sécurité", [(0, 128, 46, 40 + av), (30, 134, 50, 42 + av), (62, 100, 46, 22 + av), (105, 52, 46, -8 + av), (125, 46, 44, -10 + av)], "noir")
            membre("Pantalon", (0, s * 92, 900), (18 + av * .5, s * 94, 500), 88, 66, "tissu")
            membre("Pantalon", (18 + av * .5, s * 94, 500), (av - 8, s * 95, 105), 66, 54, "tissu")
            tendu = bras and s < 0
            co = (110, s * 250, 1170) if tendu else (-20, s * 262, 1130)
            ma = (390, s * 190, 1240) if tendu else (80, s * 270, 880)
            membre("Manche", (0, s * 200, 1410), co, 56, 46, "tissu")
            membre("Manche", co, ma, 45, 34, "tissu")
            v = Vector(*ma) - Vector(*co)
            loft_ = Vector(*ma) + v.normalized() * 50
            self.ajoute("Main", Solid.makeSphere(44, Vector(*W(loft_.x, loft_.y, loft_.z)), angleDegrees1=-90), "peau")
        loft("Bassin", [(845, 100, 150, 0), (880, 112, 168, 0), (1000, 104, 158, 0), (1030, 100, 152, 0)], "tissu")
        loft("Gilet haute visibilité", [(985, 112, 166, 0), (1080, 116, 170, 2), (1250, 128, 188, 4), (1360, 122, 204, 2), (1430, 100, 196, 0), (1475, 74, 120, -4), (1490, 60, 74, -4)], "gilet")
        for h, e, l in ((1075, 119, 173), (1185, 125, 182)):
            loft("Bande réfléchissante", [(h, e, l, 3), (h + 48, e + 3, l + 5, 3)], "blanc")
        self.cyl("Cou", W(0, 0, 1470), "z", 54, 90, "peau")
        loft("Tête", [(1530, 40, 30, 22), (1545, 72, 54, 14), (1590, 94, 72, 8), (1650, 99, 78, 4), (1700, 97, 77, 0)], "peau")
        loft("Casque", [(1662, 122, 98, 6), (1672, 124, 100, 6), (1700, 114, 94, 0), (1745, 98, 82, -2), (1778, 62, 54, -2), (1788, 4, 4, -2)], "blanc")
        loft("Visière de casque", [(1660, 150, 92, 28), (1668, 150, 92, 28), (1672, 100, 80, 6)], "blanc")
        for p in self.pieces[n:]:
            p.calque = "perso"

    # ---------- mesures ----------
    def emprise(self, calques=("corps",)):
        """Boîte englobante (x0, x1, y0, y1, z0, z1)."""
        from common.export import mailler
        pts = [mailler(p)[0] for p in self.pieces if p.calque.startswith(tuple(calques))] or [mailler(p)[0] for p in self.pieces]
        lo, hi = np.min([q.min(0) for q in pts], 0), np.max([q.max(0) for q in pts], 0)
        return tuple(float(v) for v in (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
