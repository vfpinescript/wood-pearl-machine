"""Assemble viewer/index.html : page autonome contenant three.js, les polices et les fichiers GLB."""
import base64
import json
import os
import re
import zlib
import numpy as np
from common.config import RACINE
from common.export import aretes
from common.forme import ETAPES

POLICES = {("Plex", 400): "ibm-plex-sans-latin-400-normal", ("Plex", 600): "ibm-plex-sans-latin-600-normal", ("Plex Cond", 500): "ibm-plex-sans-condensed-latin-500-normal"}
b64 = lambda b: base64.b64encode(b).decode()


def lignes(m):
    """Arêtes vives en mètres, axe Y vers le haut, codées sur 16 bits."""
    a = aretes(m).reshape(-1, 3)
    if not len(a):
        return None
    a = np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1) / 1000
    lo, t = a.min(0), np.maximum(np.ptp(a, axis=0), 1e-6)
    q = np.round((a - lo) / t * 65535).astype("<u2")
    return dict(lo=lo.round(5).tolist(), t=t.round(5).tolist(), d=b64(zlib.compress(q.tobytes(), 9)))


def fiche(m, repere, dims, glb):
    f = m.fiche
    milliers = lambda t: re.sub(r"\b\d{5,}\b|\b\d{4}(?= (?:kg|m³|L|h)\b)", lambda k: f"{int(k[0]):,}".replace(",", "\u00a0"), t)
    virgule = lambda t: re.sub(r"(?<=\d) (?=(?:h|t|t/h|kg|kW|MW|m|mm|m²|m³|L|k€|min|ms|s|%|°C)\b|\d{3}\b|%)", "\u00a0", re.sub(r"(?<=\d)\.(?=\d)", ",", milliers(str(t))))
    r = dict(nom=virgule(m.nom), repere=repere, etape=m.etape, role=virgule(f["role"]), masse_kg=round(f["masse_kg"]), kw=round(f["kw"], 1), prix=list(f["prix_keur"]),
             origine=f["origine"], specs={k: virgule(v) for k, v in f["specs"].items()}, dims=dims, glb=b64(zlib.compress(glb, 9)))
    if (l := lignes(m)):
        r["aretes"] = l
    for k in ("detail", "hors_liste", "aspiration"):
        if getattr(m, k, False):
            r[k] = getattr(m, k)
    return r


def ecrire(chemin, donnees):
    donnees["etapes"] = {k: {"nom": n, "couleur": c} for k, (n, c) in ETAPES.items()}
    fichier = lambda *p: os.path.join(RACINE, "viewer", *p)
    lire = lambda *p: open(fichier(*p), encoding="utf-8").read()
    polices = "".join(f'@font-face{{font-family:"{n}";font-weight:{g};src:url(data:font/woff2;base64,{b64(open(fichier("vendor", v + ".woff2"), "rb").read())}) format("woff2")}}\n'
                      for (n, g), v in POLICES.items())
    html = lire("gabarit.html").replace("/*POLICES*/", polices, 1)
    html = html.replace("/*THREE*/", lire("vendor", "three.bundle.min.js").replace("</script", "<\\/script"), 1)
    html = html.replace("/*DONNEES*/", json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"), 1)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(html)
    return len(html)
