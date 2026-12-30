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
    10: ("Regroupement", (0.58, 0.42, 0.52)),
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


class Piece:
    __slots__ = ("nom", "forme", "matiere", "calque", "maille", "bords", "env", "anim")

    def __init__(self, nom, forme, matiere, calque, env=False, anim=None):
        self.nom, self.forme, self.matiere, self.calque = nom, forme, matiere, calque
        self.maille = self.bords = None
        self.env, self.anim = env, anim      # enveloppe rendue transparente en vue en coupe ; clé de la pièce mobile


class Machine:
    """Un ensemble de pièces nommées et colorées, avec ses points de raccordement et sa fiche."""

    def __init__(self, ident, nom, etape, **fiche):
        self.ident, self.nom, self.etape = ident, nom, etape
        self.fiche = dict(role="", masse_kg=0, kw=0.0, kw_absorbe=None, origine="", prix_keur=(0, 0), specs={})
        self.fiche.update(fiche)
        self.pieces, self.ports = [], {}
        self.mobiles, self.effets = {}, []   # pièces animées, et matière ou jets dessinés par le visualiseur
        self._env, self._anim, self._tag = False, None, 0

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
        self.pieces.append(Piece(nom, forme, self.matiere(coul), calque, self._env, self._anim))
        return forme

    # ---------- pièces mobiles et enveloppes ----------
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
        for p in m2.pieces:
            P, N, I = mailler(p)
            q = Piece(p.nom, p.forme.rotate(Vector(0, 0, 0), Vector(1, 0, 0), angle_x).translate(Vector(*t)), p.matiere, p.calque, p.env, p.anim)
            q.maille = P @ R.T + T, N @ R.T, I
            if p.bords is None:
                lo, hi = P.min(0), P.max(0)
                b = np.array([[(hi if (i >> k) & 1 else lo)[k] for k in range(3)] for i in range(8)])[COTES]
            else:
                b = p.bords
            q.bords = b @ R.T + T
            self.pieces.append(q)
        pt = lambda v: [round(float(x), 2) for x in R @ np.array(v, float) + T]
        dr = lambda v: [round(float(x), 5) for x in R @ np.array(v, float)]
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
        f = self.ajoute(nom, Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0)), coul, calque)
        self.pieces[-1].maille = maille_boite((x0, y0, z0), (x1, y1, z1))
        return f

    def cyl(self, nom, p, axe, r, h, coul="etape", r2=None, calque="corps"):
        d = AXES[axe] if isinstance(axe, str) else Vector(*axe)
        s = Solid.makeCylinder(r, h, Vector(*p), d) if r2 is None else Solid.makeCone(r, r2, h, Vector(*p), d)
        return self.ajoute(nom, s, coul, calque)

    def anneau(self, nom, p, axe, r_ext, r_int, h, coul="etape", calque="corps"):
        d = AXES[axe] if isinstance(axe, str) else Vector(*axe)
        s = Solid.makeCylinder(r_ext, h, Vector(*p), d).cut(Solid.makeCylinder(r_int, h, Vector(*p), d))
        return self.ajoute(nom, s, coul, calque)

    def tube(self, nom, p0, p1, r, coul="acier", calque="corps"):
        a, b = Vector(*p0), Vector(*p1)
        return self.ajoute(nom, Solid.makeCylinder(r, (b - a).Length, a, b - a), coul, calque)

    def barre(self, nom, p0, p1, larg, haut, coul="acier", calque="corps"):
        """Poutre rectangulaire entre deux points quelconques (larg = horizontal, haut = l'autre axe)."""
        a, b = Vector(*p0), Vector(*p1)
        d = (b - a).normalized()
        xd = Vector(0, 0, 1).cross(d)
        if xd.Length < 1e-6:
            xd = Vector(1, 0, 0)
        s = cq.Workplane(cq.Plane(a, xd, d)).rect(larg, haut).extrude((b - a).Length).val()
        return self.ajoute(nom, s, coul, calque)

    def conduit(self, nom, pts, r, coul="conduit", calque="corps"):
        pts = [p for i, p in enumerate(pts) if i == 0 or (Vector(*p) - Vector(*pts[i - 1])).Length > 1]
        for p0, p1 in zip(pts, pts[1:]):
            self.tube(nom, p0, p1, r, coul, calque)
        for p in pts[1:-1]:
            self.ajoute(nom + " coude", Solid.makeSphere(r * 1.02, Vector(*p), angleDegrees1=-90), coul, calque)

    def tremie(self, nom, haut, z_haut, bas, z_bas, coul="etape", ouverte=False, calque="corps"):
        """Tronc de pyramide entre deux rectangles (x0, x1, y0, y1)."""
        s = Solid.makeLoft([rect(*bas, z_bas), rect(*haut, z_haut)], True)
        if ouverte:
            e = 12
            r = lambda t: (t[0] + e, t[1] - e, t[2] + e, t[3] - e)
            s = s.cut(Solid.makeLoft([rect(*r(bas), z_bas), rect(*r(haut), z_haut)], True))
        return self.ajoute(nom, s, coul, calque)

    # ---------- éléments récurrents ----------
    def chassis(self, x0, x1, y0, y1, z0, z1, s=80, coul="chassis", nx=2, bas=True):
        xs = [x0 + (x1 - x0 - s) * i / (nx - 1) for i in range(nx)]
        for x in xs:
            for y in (y0, y1 - s):
                self.boite("Pied de châssis", x, x + s, y, y + s, z0, z1, coul)
        for z in ([z1 - s] + ([z0 + 120] if bas and z1 - z0 > 500 else [])):
            for y in (y0, y1 - s):
                self.boite("Longeron", x0, x1, y, y + s, z, z + s, coul)
            for x in (x0, x1 - s):
                self.boite("Traverse", x, x + s, y0 + s, y1 - s, z, z + s, coul)

    @staticmethod
    def taille_moteur(kw):
        r = 60 + 26 * math.sqrt(max(kw, 0.4))
        r = min(r, 330)
        return r, r * 3.1

    def moteur(self, p, axe, kw, nom="Moteur"):
        """Moteur ATEX : bride, corps à ailettes, capot de ventilateur, boîte à bornes, plaque. p = face de bride."""
        r, l = self.taille_moteur(kw)
        d = AXES[axe]
        P = Vector(*p)
        self.ajoute(f"{nom} {kw:g} kW", Solid.makeCylinder(r, l * 0.8, P, d), "moteur")
        self.ajoute("Bride de moteur", Solid.makeCylinder(r * 1.18, l * 0.03, P, d), "moteur")
        self.ajoute("Capot de ventilateur", Solid.makeCylinder(r * 1.04, l * 0.2, P + d * (l * 0.8), d), "sombre")
        for k in range(1, 7):
            self.ajoute("Ailette", Solid.makeCylinder(r * 1.07, l * 0.018, P + d * (l * (0.07 + 0.11 * k)), d), "moteur")
        c = P + d * (l * 0.4)
        if abs(d.z) < 0.5:
            self.boite("Boîte à bornes", c.x - r * .45, c.x + r * .45, c.y - r * .45, c.y + r * .45, c.z + r * .8, c.z + r * 1.4, "sombre")
            n = Vector(0, 0, 1).cross(d)
            self.plaque(c + n * (r * 1.075), n, min(110, r), kw=kw)
            self.cyl("Presse-étoupe", (c.x - n.x * r * .45, c.y - n.y * r * .45, c.z + r * 1.1), (-n.x, -n.y, 0), 12, 40, "noir")
        else:
            self.boite("Boîte à bornes", c.x + r * .8, c.x + r * 1.4, c.y - r * .4, c.y + r * .4, c.z - r * .4, c.z + r * .4, "sombre")
        return l

    def plaque(self, c, n, larg=120, haut=None, kw=None):
        """Plaque signalétique : fond clair et trois lignes gravées. n = normale horizontale."""
        c, n = Vector(*c) if not isinstance(c, Vector) else c, Vector(*n) if not isinstance(n, Vector) else n
        haut = haut or larg * .6
        u = Vector(-n.y, n.x, 0)
        def dalle(nom, a0, a1, z0, z1, e, coul):
            p, q = c + u * a0, c + u * a1 + n * e
            self.boite(nom, p.x, q.x, p.y, q.y, c.z + z0, c.z + z1, coul)
        dalle("Plaque signalétique", -larg / 2, larg / 2, -haut / 2, haut / 2, 3, "inox")
        for k in (.55, .15, -.25, -.6):
            dalle("Gravure de plaque", -larg * .4, larg * (.4 if k > 0 else .15), haut * k / 2 - 3, haut * k / 2 + 3, 5, "noir")

    def bride(self, p, axe, r, e=30, n=8, coul="etape2"):
        """Bride ronde boulonnée."""
        d = AXES[axe] if isinstance(axe, str) else Vector(*axe).normalized()
        P = Vector(*p)
        self.ajoute("Bride", Solid.makeCylinder(r + 45, e, P, d), coul)
        u = d.cross(Vector(0, 0, 1) if abs(d.z) < .9 else Vector(1, 0, 0)).normalized()
        v = d.cross(u)
        for k in range(n):
            a = 2 * math.pi * k / n
            self.ajoute("Boulon", Solid.makeCylinder(9, e + 22, P + (u * math.cos(a) + v * math.sin(a)) * (r + 26) - d * 11, d), "acier")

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
        self.ajoute("Reniflard", Solid.makeCylinder(14, 45, P + d * (l * .5) + Vector(0, 0, t * .62)), "inox")
        q = P + d * (l * .3) + u * (t * .59)
        self.ajoute("Voyant d'huile", Solid.makeCylinder(18, 12, q, u), "ecran")
        self.plaque(P + d * (l * .62) - u * (t * .595), u * -1, 110)
        return l

    def accouplement(self, p0, p1, r=55):
        """Arbre et accouplement sous carter ajouré."""
        self.tube("Arbre", p0, p1, r * .45, "acier")
        a, b = Vector(*p0), Vector(*p1)
        m = a + (b - a) * .5
        d = (b - a).normalized()
        l = (b - a).Length
        for s in (-1, 1):
            self.ajoute("Plateau d'accouplement", Solid.makeCylinder(r, l * .16, m + d * (s * l * .1 - l * .08), d), "acier")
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
        self.ajoute("Embase de capteur", Solid.makeCylinder(26, 25, P, d), "inox")
        self.ajoute(f"{nom or lib} {tag}", Solid.makeCylinder(16, 90, P + d * 25, d), "inox")
        c = P + d * 135
        self.boite("Tête de capteur", c.x - 38, c.x + 38, c.y - 38, c.y + 38, c.z - 38, c.z + 38, "capot")
        self.boite("Étiquette de repère", c.x - 45, c.x + 45, c.y - 41, c.y + 41, c.z + 42, c.z + 62, "blanc")
        self.tube("Câble de capteur", (c.x, c.y, c.z - 38), (c.x, c.y, c.z - 220), 6, "noir")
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
            for b in (-H - 18, 0, H + 18):
                self.ajoute("Boulon", Solid.makeCylinder(8, 26, C + u * a + v * b, d), "acier")

    def vanne_rotative(self, p, axe, r=150, l=400, kw=0.75, nom="Vanne rotative"):
        """Écluse à rotor : corps, flasques boulonnés, rotor à pales, motoréducteur."""
        d, P = AXES[axe], Vector(*p)
        with self.enveloppe():
            self.ajoute(nom, Solid.makeCylinder(r, l, P, d), "acier")
        self.bride((P - d * 15).toTuple(), axe, r - 25, 20, 8, "etape2")
        self.bride((P + d * (l - 5)).toTuple(), axe, r - 25, 20, 8, "etape2")
        u = Vector(0, 0, 1).cross(d)
        with self.mobile(f"rotor{len(self.mobiles)}", (P + d * (l / 2)).toTuple(), d.toTuple(), 18):
            self.ajoute("Arbre de rotor", Solid.makeCylinder(28, l - 40, P + d * 20, d), "inox")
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
        self.ajoute(nom, Solid.makeCylinder(r + 22, 120, P - d * 60, d), "gris")
        u = Vector(0, 1, 0) if abs(d.y) < .5 else Vector(1, 0, 0)
        self.ajoute("Axe de registre", Solid.makeCylinder(12, 2 * r + 130, P - u * (r + 40), u), "acier")
        q = P - u * (r + 60)
        self.boite("Levier de registre", q.x - 14, q.x + 14, q.y - 8, q.y + 8, q.z - 20, q.z + 150, "sombre")

    def buse(self, p, vers, angle=35, portee=700, debit=1.0):
        """Buse de pulvérisation, avec son jet dessiné par le visualiseur. vers = direction du jet."""
        d, P = Vector(*vers).normalized(), Vector(*p)
        self.ajoute("Corps de buse", Solid.makeCylinder(20, 60, P - d * 60, d), "inox")
        self.ajoute("Buse de pulvérisation", Solid.makeCone(16, 9, 28, P, d), "acier")
        self.effet("jet", p=[round(c, 1) for c in (P + d * 28).toTuple()], d=[round(c, 4) for c in d.toTuple()], a=angle, l=portee, q=debit)

    def aru(self, x, y, z=1100, face="-y", poteau=True):
        """Arrêt d'urgence coup-de-poing, sur poteau au besoin."""
        d = AXES[face]
        if poteau:
            self.boite("Poteau d'arrêt d'urgence", x - 25, x + 25, y - 25, y + 25, 0, z - 80, "chassis")
            self.boite("Platine de poteau", x - 80, x + 80, y - 80, y + 80, 0, 10, "chassis")
        self.boite("Boîtier d'arrêt d'urgence", x - 65, x + 65, y - 65, y + 65, z - 80, z + 80, "blanc")
        self.ajoute("Arrêt d'urgence", Solid.makeCylinder(42, 50, Vector(x, y, z) + d * 65, d), "arret")

    def armoire(self, x, y, face="-y", h=1800, larg=600):
        """Armoire de commande : socle, portes, écran, voyants, sectionneur, grille et plaque signalétique."""
        s = -1 if face == "-y" else 1
        f = y + s * 150
        self.boite("Socle d'armoire", x + 10, x + larg - 10, y - 140, y + 140, 0, 100, "sombre")
        self.boite("Coffret de commande", x, x + larg, y - 150, y + 150, 100, h, "blanc")
        self.boite("Joint de porte", x + 14, x + larg - 14, f, f + s * 3, 130, h - 30, "sombre")
        self.boite("Porte d'armoire", x + 20, x + larg - 20, f, f + s * 14, 136, h - 36, "blanc")
        self.boite("Écran", x + larg * .2, x + larg * .8, f + s * 14, f + s * 24, h - 500, h - 200, "ecran")
        self.boite("Cadre d'écran", x + larg * .17, x + larg * .83, f + s * 14, f + s * 18, h - 520, h - 180, "sombre")
        for k in range(4):
            self.cyl("Voyant", (x + larg * (.26 + .16 * k), f + s * 14, h - 575), face, 13, 14, "lampe")
        self.cyl("Sectionneur", (x + larg * .8, f + s * 14, h - 700), face, 36, 30, "noir")
        self.boite("Poignée de sectionneur", x + larg * .8 - 9, x + larg * .8 + 9, f + s * 44, f + s * 62, h - 740, h - 660, "arret")
        for k in range(6):
            self.boite("Grille d'aération", x + larg * .25, x + larg * .75, f + s * 14, f + s * 20, 210 + k * 28, 224 + k * 28, "sombre")
        self.plaque(Vector(x + larg * .32, f + s * 14, h - 860), Vector(0, s, 0), 150)
        self.ajoute("Arrêt d'urgence", Solid.makeCylinder(42, 50, Vector(x + larg / 2, f + s * 14, h - 700), AXES[face]), "arret")
        self.boite("Remontée de câbles", x + larg * .3, x + larg * .7, y - 60, y + 60, h, h + 500, "galva2")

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
            self.boite("Chemin de câbles", p.x, q.x, p.y, q.y, a.z, a.z + 6, "galva2", calque)
            for s in (-1, 1):
                p, q = a + u * (s * larg / 2 - 4), b + u * (s * larg / 2 + 4)
                self.boite("Aile de chemin de câbles", p.x, q.x, p.y, q.y, a.z, a.z + 60, "galva2", calque)
            for k in (-.3, -.1, .12, .3):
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
                    self.ajoute("Collier de tuyauterie", Solid.makeCylinder(r + 9, 30, a + d * (2500 * k), d), "sombre")
        for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])):
            d = (Vector(*q) - Vector(*p)).normalized()
            self.ajoute("Bride de tuyauterie", Solid.makeCylinder(r + 22, 18, Vector(*p), d), "sombre")

    def vanne(self, p, axe, r, nom="Vanne d'isolement"):
        """Vanne à volant sur une tuyauterie horizontale."""
        d, P = AXES[axe], Vector(*p)
        self.ajoute(nom, Solid.makeCylinder(r + 26, 90, P - d * 45, d), "gris")
        self.ajoute("Tige de vanne", Solid.makeCylinder(8, 130, P + Vector(0, 0, r)), "acier")
        self.anneau("Volant de vanne", (P.x, P.y, P.z + r + 125), "z", 62, 50, 12, "sombre")

    def garde_corps(self, pts, z, ferme=False):
        """Garde-corps 1100 mm, lisse intermédiaire et plinthe, le long d'une polyligne (x, y)."""
        if ferme:
            pts = list(pts) + [pts[0]]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            L = math.hypot(xb - xa, yb - ya)
            n = max(1, math.ceil(L / 1400))
            for i in range(n + 1):
                x, y = xa + (xb - xa) * i / n, ya + (yb - ya) * i / n
                self.boite("Montant de garde-corps", x - 20, x + 20, y - 20, y + 20, z, z + 1100, "secu")
            for h in (550, 1080):
                self.barre("Lisse", (xa, ya, z + h), (xb, yb, z + h), 36, 36, "secu")
            self.barre("Plinthe", (xa, ya, z + 60), (xb, yb, z + 60), 10, 110, "secu")

    def passerelle(self, x0, x1, y0, y1, z, cotes="NSEO", pieds=True, z_sol=0):
        """Plancher caillebotis. cotes protégés : N = +y, S = -y, E = +x, O = -x."""
        self.boite("Caillebotis", x0, x1, y0, y1, z - 40, z, "caillebotis")
        for y in (y0, y1 - 60):
            self.boite("Rive de passerelle", x0, x1, y, y + 60, z - 160, z - 40, "chassis")
        if pieds:
            n = max(2, math.ceil((x1 - x0) / 3000) + 1)
            for i in range(n):
                x = x0 + (x1 - x0 - 80) * i / (n - 1)
                for y in (y0, y1 - 80):
                    self.boite("Pied de passerelle", x, x + 80, y, y + 80, z_sol, z - 160, "chassis")
        seg = {"N": ((x0, y1 - 20), (x1, y1 - 20)), "S": ((x0, y0 + 20), (x1, y0 + 20)),
               "E": ((x1 - 20, y0), (x1 - 20, y1)), "O": ((x0 + 20, y0), (x0 + 20, y1))}
        for c in cotes:
            self.garde_corps(seg[c], z)

    def escalier(self, x_haut, y0, y1, z, sens=-1):
        """Escalier à 45° le long de x : arrive en x_haut à la cote z, part vers sens."""
        n = max(2, round(z / 200))
        for i in range(1, n):
            x = x_haut + sens * (z / n) * (n - i)
            self.boite("Marche", x - 130, x + 130, y0 + 40, y1 - 40, z / n * i - 30, z / n * i, "caillebotis")
        for y in (y0 + 20, y1 - 20):
            self.barre("Limon", (x_haut + sens * z, y, 60), (x_haut, y, z - 60), 40, 160, "chassis")
            self.barre("Main courante", (x_haut + sens * z, y, 1000), (x_haut, y, z + 1000), 36, 36, "secu")
            for t in (0.05, 0.5, 0.95):
                x = x_haut + sens * z * (1 - t)
                self.boite("Montant d'escalier", x - 18, x + 18, y - 18, y + 18, z * t, z * t + 1000, "secu")

    def echelle(self, x, y, z0, z1, vers="-x", crinoline=True):
        """Échelle verticale posée en (x, y), dos vers la machine."""
        d = AXES[vers]
        t = Vector(-d.y, d.x, 0)
        P = Vector(x, y, 0)
        for s in (-220, 220):
            q = P + t * s
            self.tube("Montant d'échelle", (q.x, q.y, z0), (q.x, q.y, z1), 22, "acier")
        for i in range(int((z1 - z0) / 300)):
            a, b = P + t * -220, P + t * 220
            z = z0 + 250 + 300 * i
            if z < z1:
                self.tube("Barreau", (a.x, a.y, z), (b.x, b.y, z), 14, "acier")
        if crinoline and z1 - z0 > 3000:
            z = z0 + 2300
            while z < z1:
                pts = [P + t * (350 * math.cos(a)) + d * (700 * math.sin(a)) for a in [math.pi * k / 6 for k in range(7)]]
                for a, b in zip(pts, pts[1:]):
                    self.barre("Crinoline", (a.x, a.y, z), (b.x, b.y, z), 10, 50, "acier")
                z += 900
            for k in (1, 3, 5):
                a = math.pi * k / 6
                q = P + t * (350 * math.cos(a)) + d * (700 * math.sin(a))
                self.barre("Crinoline", (q.x, q.y, z0 + 2300), (q.x, q.y, z - 900), 30, 10, "acier")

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

    def operateur(self, x, y, z=0):
        """Silhouette neutre de 1,76 m pour donner l'échelle."""
        c, n = "mannequin", len(self.pieces)
        for s in (-1, 1):
            self.boite("Silhouette", x - 85, x + 165, y + s * 95 - 48, y + s * 95 + 48, z, z + 75, c)
            self.cyl("Silhouette", (x, y + s * 95, z + 60), "z", 52, 430, c, r2=66)
            self.cyl("Silhouette", (x, y + s * 92, z + 490), "z", 66, 400, c, r2=88)
            self.tube("Silhouette", (x, y + s * 222, z + 1430), (x + 20, y + s * 262, z + 1120), 44, c)
            self.tube("Silhouette", (x + 20, y + s * 262, z + 1130), (x + 110, y + s * 252, z + 870), 36, c)
        sect = [(860, 105, 165), (1010, 98, 148), (1250, 118, 185), (1420, 95, 215), (1490, 58, 75)]
        w = [Wire.makeEllipse(max(a, b), min(a, b), Vector(x, y, z + h), Vector(0, 0, 1), Vector(0, 1, 0) if b >= a else Vector(1, 0, 0)) for h, a, b in sect]
        self.ajoute("Silhouette", Solid.makeLoft(w), c)
        self.cyl("Silhouette", (x, y, z + 1470), "z", 55, 90, c)
        self.ajoute("Silhouette", Solid.makeSphere(98, Vector(x + 8, y, z + 1640), angleDegrees1=-90), c)
        self.cyl("Silhouette", (x + 8, y, z + 1650), "z", 118, 115, c, r2=70)
        for p in self.pieces[n:]:
            p.calque = "perso"

    # ---------- mesures ----------
    def emprise(self, calques=("corps",)):
        """Boîte englobante (x0, x1, y0, y1, z0, z1)."""
        from common.export import mailler
        pts = [mailler(p)[0] for p in self.pieces if p.calque.startswith(tuple(calques))] or [mailler(p)[0] for p in self.pieces]
        lo, hi = np.min([q.min(0) for q in pts], 0), np.max([q.max(0) for q in pts], 0)
        return tuple(float(v) for v in (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
