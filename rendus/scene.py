"""Prépare la scène pour Blender : python rendus/scene.py écrit rendus/scene.npz. À lancer avec l'environnement du projet."""
import os
import re
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from assembly import Ligne, Pose, charger                     # noqa: E402
from common.colisage import dessin_palette                     # noqa: E402
from common.forme import Machine                               # noqa: E402
from machines import m16_stockage_auto as m16                  # noqa: E402
from common.export import mailler                              # noqa: E402

ICI = os.path.dirname(os.path.abspath(__file__))


def carton_uv(P):
    """Coordonnées d'impression des quatre côtés d'une boîte : une image par boîte de 40 cm (ou 20 cm) de long."""
    lo, hi = P.min(0), P.max(0)
    uv = np.full((len(P), 2), -1.0)
    d = hi - lo
    if len(P) != 24 or not 110 < d[2] < 155:
        return uv
    for f in range(6):
        a, q = f // 2, P[f * 4:f * 4 + 4]
        if a == 2:
            continue
        h = 1 - a
        caisse = d[2] > 143                                   # caisse de trois boîtes : seconde moitié de l'image
        n = max(1, int(d[h] / 600 + .4) if caisse else int(d[h] / 390 + .35))
        t = (q[:, h] - lo[h]) / d[h] * n
        if (a == 0) != (f % 2 == 1):                          # sens de lecture vu de dehors
            t = n - t
        if a == 1:
            t = (q[:, h] - lo[h]) / d[h] * n
            t = t if f % 2 == 0 else n - t
        uv[f * 4:f * 4 + 4] = np.stack([t if d[h] / n > 300 else t * .70, (q[:, 2] - lo[2]) / d[2] * .46 + (.02 if caisse else .52)], 1)
    return uv


def main():
    l = Ligne(charger())
    g, matiere = {}, []
    g_, pal = l.geo, Machine("palettes", "", 14)             # palettes en cours : sur le plateau, la navette et le transstockeur
    for k in range(20):
        dessin_palette(pal, l.cfg, g_.x_plateau(k // 3), g_.voies[k % 3], m16.Z_PLATEAU)
    dessin_palette(pal, l.cfg, g_.xn, g_.quai, m16.ZP)
    dessin_palette(pal, l.cfg, g_.xt, l.cfg["hall"]["y_ligne_1"], m16.ZP)
    for p in l.presents("g", "silos") + [Pose(pal)]:
        t = np.array([p.x, p.y, 0.0])
        for q in p.m.pieces:
            if q.calque == "atex" or q.nom.startswith("Farine dans") and p.m.ident != "camion_livraison":
                continue
            P, N, T = mailler(q)
            W = (P + t) / 1000
            cal = "corps" if q.calque == "menu" else q.calque
            if p.m.ident == "refroidisseur" and (q.env or re.match("Montant d'éch|Patte d'éch|Crinoline|Barreau$|Raidisseur|Porte de nett|Contrevent|Joint de trappe|Charnière$|Axe de charn|(Cadre|Poignée) de (trappe|regard)|Verre de regard|Cadre de paquet|Couvre-joint|Vis M|Rondelle", q.nom)):
                cal = "coupe6"                                 # à cacher pour montrer les plaques de l'échangeur
            mat = q.matiere
            if mat in ("billes", "humide") and p.m.ident != "camion_livraison":
                matiere.append((p.m.ident, q.nom, mat, W, T))
            uv = carton_uv(P) if mat in ("carton", "carton2") else None
            e = g.setdefault((cal, mat), [[], [], [], [], 0])
            e[0].append(W), e[1].append(N), e[2].append(T + e[4])
            e[3].append(uv if uv is not None else np.full((len(P), 2), -1.0))
            e[4] += len(P)
    r = {}
    for i, ((cal, mat), (P, N, T, UV, _)) in enumerate(g.items()):
        k = f"{cal}|{mat}|"
        r[k + "P"], r[k + "N"], r[k + "T"] = np.concatenate(P).astype("f4"), np.concatenate(N).astype("f4"), np.concatenate(T).astype("i4")
        if mat.startswith("carton"):
            r[k + "UV"] = np.concatenate(UV).astype("f4")
    for i, (idt, nom, mat, P, T) in enumerate(matiere):
        r[f"matiere|{i}|{idt}|{nom}|{mat}|P"], r[f"matiere|{i}|{idt}|{nom}|{mat}|T"] = P.astype("f4"), T.astype("i4")
    np.savez(os.path.join(ICI, "scene.npz"), **r)
    print(len(g), "groupes,", sum(len(np.concatenate(e[2])) for e in g.values()) // 1000, "k triangles,", len(matiere), "couches de billes")


if __name__ == "__main__":
    main()
