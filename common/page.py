"""Assemble viewer/index.html : page autonome contenant three.js, les polices et les maillages compressés."""
import base64
import json
import os
import re
import zlib
import numpy as np
from common.config import RACINE
from common.export import aretes, mailler, niveau
from common.forme import ETAPES, MATERIAUX

POLICES = {("Plex", 400): "ibm-plex-sans-latin-400-normal", ("Plex", 600): "ibm-plex-sans-latin-600-normal", ("Plex Cond", 500): "ibm-plex-sans-condensed-latin-500-normal"}
MATS = list(MATERIAUX)
b64 = lambda b: base64.b64encode(b).decode()


def _delta(a, bits=16):
    """Écarts successifs, colonne par colonne, octets faibles puis forts : bien mieux compressé que les valeurs brutes."""
    a = np.asarray(a, dtype=np.int64).reshape(len(a), -1)
    d = np.diff(a, axis=0, prepend=0) & ((1 << bits) - 1)
    r = []
    for c in d.T:
        for o in range(0, bits, 8):
            r.append(((c >> o) & 255).astype("u1").tobytes())
    return b"".join(r)


def _octa(n):
    """Normales sur deux octets (projection octaédrique)."""
    n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-9)
    xy = np.where(n[:, 2:3] < 0, (1 - np.abs(n[:, 1::-1])) * np.where(n[:, :2] >= 0, 1, -1), n[:, :2])
    return np.round((xy + 1) * 127.5).astype(np.int64)


def _octa16(n):
    """Directions sur deux mots de 16 bits ; les axes du repère sont exacts."""
    n = np.asarray(n, float)
    n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-9)
    xy = np.where(n[:, 2:3] < 0, (1 - np.abs(n[:, 1::-1])) * np.where(n[:, :2] >= 0, 1, -1), n[:, :2])
    return np.round((xy + 1) * 32767).astype(np.int64)


def binaire(m):
    """Maillage d'une machine : une partie de base (niveau 0) et une partie détaillée (niveaux 1 et 2).

    Les parallélépipèdes, cylindres, barres et coudes sont transmis comme des formules, et redessinés par le visualiseur.
    Chaque lot : [calque, matériau, niveau, enveloppe, mobile, boîtes, cylindres, barres, coudes, maillages, sommets, indices, tronçon].
    """
    tout = np.concatenate([mailler(p)[0] for p in m.pieces])
    lo, hi = tout.min(0), tout.max(0)
    ech = np.maximum(hi - lo, 1.0)
    diag = float(np.linalg.norm(ech))
    u16 = lambda a: np.clip(np.round(a), 0, 65535).astype(np.int64)
    q = lambda P: u16((np.asarray(P, float).reshape(-1, 3) - lo) / ech * 65535)
    d = lambda a: u16(np.asarray(a, float) * 10)               # dixièmes de mm
    cles, noms = list(m.mobiles), {}
    large = ech[0] > 25000                                     # tronçons de 14 m : chacun affiche ses détails quand on s'en approche
    g = {}
    for p in m.pieces:
        cal = "corps" if p.calque == "menu" else p.calque
        P = mailler(p)[0]
        tr = int((P[:, 0].min() + P[:, 0].max()) / 2 // 14000) + 10 if large and np.ptp(P[:, 0]) < 14000 else 0
        g.setdefault((cal, p.matiere, niveau(p), p.env, p.anim or "", tr), []).append(p)
    parts = ([], []), ([], [])
    for (cal, mat, niv, env, anim, tr), ps in g.items():
        tete, data = parts[0 if niv == 0 else 1]
        genre = lambda p: p.prim[0] if p.prim and max(p.prim[10:] if p.prim[0] == "barre" else p.prim[7:9] if p.prim[0] == "cyl" else (0,)) < 6500 else "maille"
        t = {k: [p for p in ps if genre(p) == k] for k in ("boite", "cyl", "barre", "coude", "maille")}
        if t["boite"]:
            A = np.array([p.prim[1:] for p in t["boite"]], float)
            data.append(_delta(np.concatenate([q(A[:, :3]), q(A[:, 3:])], 1)))
        if t["cyl"]:
            A = np.array([p.prim[1:] for p in t["cyl"]], float)
            data.append(_delta(np.concatenate([q(A[:, :3]), _octa16(A[:, 3:6]), u16(A[:, 6:7] / diag * 65535), d(A[:, 7:9]), u16(A[:, 9:])], 1)))
        if t["barre"]:
            A = np.array([p.prim[1:] for p in t["barre"]], float)
            data.append(_delta(np.concatenate([q(A[:, :3]), _octa16(A[:, 3:6]), _octa16(A[:, 6:9]), u16(A[:, 9:10] / diag * 65535), d(A[:, 10:])], 1)))
        if t["coude"]:
            A = np.array([p.prim[1:] for p in t["coude"]], float)
            data.append(_delta(np.concatenate([q(A[:, :3]), _octa16(A[:, 3:6]), _octa16(A[:, 6:9]), d(A[:, 9:11]), u16(A[:, 11:])], 1)))
        P, N, T, nv, n = [], [], [], [], 0
        for p in t["maille"]:
            a, b, c = mailler(p)
            P.append(a), N.append(b), T.append(c + n), nv.append(len(a))
            n += len(a)
        ni = sum(len(c) for c in T) * 3
        if n:
            data += [_delta(q(np.concatenate(P))), _delta(_octa(np.concatenate(N)), 8), _delta(np.concatenate(T).reshape(-1, 1), 32 if n > 65535 else 16), _delta(np.array(nv).reshape(-1, 1), 32)]
        # nom de chaque pièce, dans l'ordre du dessin : sert à nommer la pièce touchée et à la vue éclatée
        data.append(_delta(np.array([noms.setdefault(p.nom, len(noms)) for k in t.values() for p in k]).reshape(-1, 1)))
        tete.append([cal, MATS.index(mat), niv, int(env), cles.index(anim) + 1 if anim else 0, *(len(k) for k in t.values()), n, ni, tr])
    r = dict(lo=(lo / 1000).round(5).tolist(), t=(ech / 1000).round(5).tolist(), noms=list(noms))
    for nom, (tete, data) in zip(("base", "fin"), parts):
        if tete:
            r[nom] = dict(l=tete, d=b64(zlib.compress(b"".join(data), 9)))
    a = aretes(m).reshape(-1, 3)
    if len(a):
        r["ar"] = dict(n=len(a), d=b64(zlib.compress(_delta(q(a).reshape(-1, 6)), 9)))
    return r


def fiche(m, repere, dims):
    f = m.fiche
    milliers = lambda t: re.sub(r"\b\d{5,}\b|\b\d{4}(?= (?:kg|m³|L|h)\b)", lambda k: f"{int(k[0]):,}".replace(",", "\u00a0"), t)
    virgule = lambda t: re.sub(r"(?<=\d) (?=(?:h|t|t/h|kg|kW|kWh|MW|m|mm|m²|m³|L|k€|min|ms|s|%|°C)\b|\d{3}\b|%)", "\u00a0", re.sub(r"(?<=\d)\.(?=\d)", ",", milliers(str(t))))
    r = dict(nom=virgule(m.nom), repere=repere, etape=m.etape, role=virgule(f["role"]), masse_kg=round(f["masse_kg"]), kw=round(f["kw"], 1), prix=list(f["prix_keur"]),
             origine=f["origine"], specs={k: virgule(v) for k, v in f["specs"].items()}, dims=dims, m=binaire(m))
    if m.mobiles:
        r["mob"] = [dict(v, axe=list(v["axe"]), p=list(v["p"])) for v in m.mobiles.values()]
    if m.effets:
        arr = lambda v: [arr(x) for x in v] if isinstance(v, (list, tuple)) else round(float(v), 4) if isinstance(v, (float, np.floating)) else v
        r["eff"] = [{k: arr(v) for k, v in e.items()} for e in m.effets]
    if getattr(m, "capteurs", None):
        r["capt"] = len(m.capteurs)
    for k in ("detail", "hors_liste", "aspiration"):
        if getattr(m, k, False):
            r[k] = getattr(m, k)
    return r


def ecrire(chemin, donnees):
    donnees["etapes"] = {k: {"nom": n, "couleur": c} for k, (n, c) in ETAPES.items()}
    donnees["mats"] = [[*c[:3], c[3] if len(c) > 3 else 1, me, ru, n] for n, (c, me, ru) in MATERIAUX.items()]
    fichier = lambda *p: os.path.join(RACINE, "viewer", *p)
    lire = lambda *p: open(fichier(*p), encoding="utf-8").read()
    polices = "".join(f'@font-face{{font-family:"{n}";font-weight:{g};src:url(data:font/woff2;base64,{b64(open(fichier("vendor", v + ".woff2"), "rb").read())}) format("woff2")}}\n'
                      for (n, g), v in POLICES.items())
    html = lire("gabarit.html").replace("/*POLICES*/", polices, 1)
    html = html.replace("/*THREE*/", lire("vendor", "three.bundle.min.js").replace("</script", "<\\/script"), 1)
    html = html.replace("/*DONNEES*/", json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"), 1)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(html)
    return len(html.encode())
