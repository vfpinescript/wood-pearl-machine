"""Exports STEP, STL et GLB. Le GLB est en mètres, axe Y vers le haut (norme glTF)."""
import json
import struct
import numpy as np
import cadquery as cq
from common.forme import MATERIAUX


def mailler(piece):
    """Triangles d'une pièce, avec des normales lisses à l'intérieur de chaque face."""
    if piece.maille is not None:
        return piece.maille
    f = piece.forme
    bb = f.BoundingBox()
    petit = sorted((bb.xlen, bb.ylen, bb.zlen))[1] < 90
    grand = sorted((bb.xlen, bb.ylen, bb.zlen))[1] > 600
    tol, ang = 5.0, (0.8 if petit else 0.17 if grand else 0.33)
    f.mesh(tol, ang)
    P, N, T, B, n = [], [], [], [], 0
    for face in f.Faces():
        v, t = face.tessellate(tol, ang)
        if not t:
            continue
        v = np.array([a.toTuple() for a in v], dtype=np.float64)
        t = np.array(t, dtype=np.int64)
        c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        m = np.zeros_like(v)
        for k in range(3):
            np.add.at(m, t[:, k], c)
        l = np.linalg.norm(m, axis=1, keepdims=True)
        l[l == 0] = 1
        P.append(v), N.append(m / l), T.append(t + n)
        n += len(v)
        if not petit:       # contour de la face : arêtes utilisées par un seul triangle
            e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
            e, k = np.unique(e, axis=0, return_counts=True)
            e = e[k == 1]
            B.append(np.concatenate([v[e].reshape(-1, 6), (m / l)[e].mean(1)], axis=1))
    piece.maille = np.concatenate(P), np.concatenate(N), np.concatenate(T)
    piece.bords = _aretes_vives(np.concatenate(B)) if B else np.zeros((0, 2, 3))
    return piece.maille


def _aretes_vives(b, angle=28):
    """Garde les contours où deux faces font un angle net : ni coutures de cylindre, ni raccords tangents."""
    p, q = np.round(b[:, :3], 1), np.round(b[:, 3:6], 1)
    inv = np.array([tuple(x) > tuple(y) for x, y in zip(p, q)])
    cle = np.where(inv[:, None], np.concatenate([q, p], 1), np.concatenate([p, q], 1))
    _, i, k = np.unique(cle, axis=0, return_index=True, return_inverse=True)
    s = np.zeros((len(i), 3))
    np.add.at(s, k.reshape(-1), b[:, 6:])
    c = np.bincount(k.reshape(-1), minlength=len(i))
    vive = (c == 1) | (np.linalg.norm(s, axis=1) / c < np.cos(np.radians(angle / 2)))
    return b[i[vive], :6].reshape(-1, 2, 3)


COTES = np.array([(0, 1), (1, 3), (3, 2), (2, 0), (4, 5), (5, 7), (7, 6), (6, 4), (0, 4), (1, 5), (2, 6), (3, 7)])


def aretes(machine, mini=60):
    """Arêtes vives des pièces assez grandes pour être soulignées, en mm : tableau (n, 2, 3). Les parallélépipèdes sont tracés par le visualiseur."""
    r = []
    for p in machine.pieces:
        if p.calque != "corps" or p.anim or len(MATERIAUX[p.matiere][0]) > 3 or p.matiere == "mannequin":
            continue
        P = mailler(p)[0]
        lo, hi = P.min(0), P.max(0)
        if sorted(hi - lo)[1] < mini:
            continue
        if p.bords is not None:
            r.append(p.bords)
    return np.concatenate(r) if r else np.zeros((0, 2, 3))


def groupes(machine):
    """Maillage regroupé par matériau et par calque : peu d'objets, donc affichage fluide."""
    g = {}
    for p in machine.pieces:
        P, N, T = mailler(p)
        e = g.setdefault((p.calque, p.matiere), [[], [], [], 0])
        e[0].append(P), e[1].append(N), e[2].append(T + e[3])
        e[3] += len(P)
    return {k: (np.concatenate(a), np.concatenate(b), np.concatenate(c)) for k, (a, b, c, _) in g.items()}


def niveau(piece):
    """Niveau de détail : 0 = grandes pièces, toujours visibles ; 1 = pièces moyennes ; 2 = petit matériel, visible de près."""
    P = mailler(piece)[0]
    t = sorted(np.ptp(P, axis=0))
    g = t[2] * .4 + t[1]
    return 0 if g > 420 else 1 if g > 150 else 2


def lots(machine):
    """Regroupement pour le visualiseur : (calque, matériau, niveau, enveloppe, mobile) → parallélépipèdes et maillages, en mm."""
    g = {}
    for p in machine.pieces:
        e = g.setdefault((p.calque, p.matiere, niveau(p), p.env, p.anim or ""), dict(boites=[], mailles=[]))
        P, N, T = mailler(p)
        if p.bords is None:
            e["boites"].append((*P.min(0), *P.max(0)))
        else:
            e["mailles"].append((P, N, T))
    return g


def ecrire_glb(chemin, grp):
    js = {"asset": {"version": "2.0", "generator": "wood_pearl_machine"}, "scene": 0, "scenes": [{"nodes": []}],
          "nodes": [], "meshes": [], "materials": [], "accessors": [], "bufferViews": [], "buffers": []}
    bin_ = bytearray()

    def vue(data, cible, comp, typ, n, extra=None):
        while len(bin_) % 4:
            bin_.append(0)
        js["bufferViews"].append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(data), "target": cible})
        bin_.extend(data)
        js["accessors"].append({"bufferView": len(js["bufferViews"]) - 1, "componentType": comp, "count": n, "type": typ, **(extra or {})})
        return len(js["accessors"]) - 1

    for (calque, matiere), (P, N, T) in grp.items():
        coul, metal, rug = MATERIAUX[matiere]
        p = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1).astype("<f4") / np.float32(1000)
        n = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1).astype("<f4")
        a = vue(p.tobytes(), 34962, 5126, "VEC3", len(p), {"min": p.min(0).tolist(), "max": p.max(0).tolist()})
        b = vue(n.tobytes(), 34962, 5126, "VEC3", len(n))
        court = len(p) < 65535
        i = vue(T.astype("<u2" if court else "<u4").tobytes(), 34963, 5123 if court else 5125, "SCALAR", T.size)
        al = coul[3] if len(coul) > 3 else 1.0
        lin = [((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in coul[:3]]
        mat = {"name": matiere, "pbrMetallicRoughness": {"baseColorFactor": [*lin, al], "metallicFactor": metal, "roughnessFactor": rug}}
        if al < 1:
            mat.update(alphaMode="BLEND", doubleSided=True)
        js["materials"].append(mat)
        js["meshes"].append({"name": calque, "primitives": [{"attributes": {"POSITION": a, "NORMAL": b}, "indices": i,
                                                               "material": len(js["materials"]) - 1}]})
        js["nodes"].append({"name": calque, "mesh": len(js["meshes"]) - 1})
        js["scenes"][0]["nodes"].append(len(js["nodes"]) - 1)
    while len(bin_) % 4:
        bin_.append(0)
    js["buffers"].append({"byteLength": len(bin_)})
    j = json.dumps(js, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(chemin, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)))
        f.write(struct.pack("<I4s", len(j), b"JSON") + j)
        f.write(struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_))


def triangles(grp, calques=None):
    """Tableau (n, 3, 3) en mm. Sans calques précisés : tout, sauf les volumes ATEX."""
    t = [P[T] for (c, _), (P, N, T) in grp.items() if (c in calques if calques else c != "atex")]
    return np.concatenate(t).astype("<f4")


def ecrire_stl(chemin, tri):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    l = np.linalg.norm(n, axis=1, keepdims=True)
    l[l == 0] = 1
    a = np.zeros(len(tri), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    a["n"], a["v"] = n / l, tri
    with open(chemin, "wb") as f:
        f.write(b"Wood Pearl (mm)".ljust(80, b"\0") + struct.pack("<I", len(tri)) + a.tobytes())


def assemblage(machine):
    """Assemblage CadQuery nommé et coloré."""
    a = cq.Assembly(name=machine.ident)
    vus = {}
    for p in machine.pieces:
        k = vus[p.nom] = vus.get(p.nom, 0) + 1
        a.add(p.forme, name=f"{p.nom} {k}".replace("/", "-"), color=cq.Color(*MATERIAUX[p.matiere][0]))
    return a
