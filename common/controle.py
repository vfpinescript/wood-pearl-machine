"""Contrôles géométriques : allées entre machines et volumes qui se traversent."""
import math
import numpy as np

HORS_CONTROLE = ("hall", "exterieur")


def ecart(a, b):
    """Distance au sol entre deux emprises rectangulaires, négative si elles se chevauchent."""
    dx, dy = max(a[0] - b[1], b[0] - a[1]), max(a[2] - b[3], b[2] - a[3])
    if dx < 0 and dy < 0:
        return max(dx, dy)
    return math.hypot(max(dx, 0), max(dy, 0))


def allees(ligne, variante, amont):
    """Écarts entre toutes les machines (hors convoyeurs), du plus petit au plus grand."""
    P = [p for p in ligne.presents(variante, amont) if not p.liaison and p.m.ident not in HORS_CONTROLE]
    r = []
    for i, a in enumerate(P):
        for b in P[i + 1:]:
            r.append((ecart(a.emprise(), b.emprise()), a.m.ident, b.m.ident))
    return sorted(r)


def _boites(p, memo={}):
    k = id(p.m)
    if k not in memo:
        from common.export import mailler
        q = [x for x in p.m.pieces if x.calque == "corps"]
        memo[k] = (p.m, q, np.array([[*mailler(x)[0].min(0), *mailler(x)[0].max(0)] for x in q]).reshape(-1, 6))
    m, q, b = memo[k]
    return q, b + np.array([p.x, p.y, 0, p.x, p.y, 0])


def collisions(ligne, variante, amont, seuil_l=1.0):
    """Paires d'éléments dont les volumes se traversent de plus de seuil_l litres (raccords inclus)."""
    from cadquery import Vector
    P = [p for p in ligne.presents(variante, amont) if p.m.ident not in HORS_CONTROLE]
    r = []
    for i, a in enumerate(P):
        ea = a.emprise()
        for b in P[i + 1:]:
            eb = b.emprise()
            if any(ea[2 * k + 1] < eb[2 * k] + 1 or eb[2 * k + 1] < ea[2 * k] + 1 for k in range(3)):
                continue
            qa, ba = _boites(a)
            qb, bb = _boites(b)
            if not len(ba) or not len(bb):
                continue
            ov = np.minimum(ba[:, None, 3:], bb[None, :, 3:]) - np.maximum(ba[:, None, :3], bb[None, :, :3])
            v, noms = 0.0, set()
            for x, y in np.argwhere((ov > 2).all(2) & (ov.clip(0).prod(2) > 2e5)):
                fa = qa[x].forme.translate(Vector(a.x, a.y, 0))
                fb = qb[y].forme.translate(Vector(b.x, b.y, 0))
                vol = fa.intersect(fb).Volume() / 1e6
                if vol > 0.2:
                    v += vol
                    noms.add((qa[x].nom, qb[y].nom))
            if v > seuil_l:
                r.append((round(v, 1), a.m.ident, b.m.ident, sorted(noms)[:4]))
    return sorted(r, reverse=True, key=lambda t: t[0])
