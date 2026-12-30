"""Régénère tout le projet depuis config.yaml.

python build.py             tout (exports, visualiseur, nomenclature, bilans, schéma)
python build.py --rapide    sans les fichiers STEP, pour voir vite une modification
"""
import csv
import datetime
import os
import sys
import time
import numpy as np
from assembly import Ligne, assemblage
from calculs import fr, rediger, sommaire, tableau_limites
from common import bilan, export, page, schema
from common.config import RACINE, charger

EXP = os.path.join(RACINE, "exports")


def modeles(ligne):
    """Une entrée par modèle distinct, dans l'ordre du flux."""
    m = {}
    for p in ligne.poses + [ligne.cache]:
        m.setdefault(p.m.ident, p.m)
    return m


def nomenclature(ligne):
    """bom.csv : une ligne par type de machine, pour toutes les configurations."""
    q = {}
    for p in ligne.poses:
        q.setdefault(p.m.ident, [p, 0])[1] += 1
    with open(os.path.join(RACINE, "bom.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Repère", "Étape", "Machine", "Configuration", "Quantité", "Longueur (m)", "Largeur (m)", "Hauteur (m)", "Masse unitaire estimée (kg)", "Puissance unitaire (kW)",
                    "Fournisseur type", "Prix unitaire bas (k€)", "Prix unitaire haut (k€)", "Prix total bas (k€)", "Prix total haut (k€)"])
        for p, n in sorted(q.values(), key=lambda t: ligne.reperes.get(t[0].m.ident, "")):
            if p.m.ident in ("hall", "exterieur"):
                continue
            e, fi = p.m.emprise(), p.m.fiche
            dims = getattr(p.m, "dims", None) or [e[1] - e[0], e[3] - e[2], e[5] - e[4]]
            conf = {"a": "variante a", "b": "variante b", "c": "variante c", "bc": "variantes b et c"}.get(p.variante) or {"silos": "stockage amont", "liaison_directe": "liaison directe"}.get(p.amont) or "toutes"
            v = lambda x, k=1: fr(x, k).replace(" ", "")
            w.writerow([ligne.reperes[p.m.ident], p.m.etape, p.m.nom, conf, n, *(v(t / 1000, 2) for t in dims), round(fi["masse_kg"]), v(fi["kw"]),
                        fi["origine"], *fi["prix_keur"], *(n * x for x in fi["prix_keur"])])


def avis(cfg, d):
    """Avertissement affiché dans le visualiseur pour les variantes qui n'atteignent pas le débit nominal."""
    P, F = cfg["capacite"]["nominale_t_h"], cfg["formation"]
    sb, c = bilan.sechage(cfg, bilan.matiere(cfg, P, "b")), F["c_granulation"]
    sec = next(v for n, v, *_ in bilan.limites(cfg, d, "c") if n.endswith("séchée avant"))
    texte = {"b": lambda x: f"Il faut mouiller la farine à {F['b_extrusion']['humidite_pate'] * 100:.0f} % et fournir {fr(sb['kw'] / 1000, 1)} MW de chaleur. Avec le sécheur modélisé, la ligne plafonne à {fr(x, 1)} t/h.",
             "c": lambda x: f"Avec une farine à 18 % d'humidité, une presse à granuler perd environ {round((1 - c['facteur_humidite']) * 100)} % de son débit : la ligne plafonne à {fr(x, 1)} t/h. "
                            f"Séchée avant, la farine permettrait environ {fr(sec, 1)} t/h, mais des granulés secs et durs s'arrondissent mal."}
    r = {}
    for v, t in texte.items():
        x = bilan.maximum(cfg, d, v)[0]
        r[v] = {"titre": f"Cette variante ne tient pas {P:g} t/h." if x < P else "À valider par un essai.", "texte": t(x)}
    return r


def donnees_page(ligne, tailles):
    cfg, d = ligne.cfg, ligne.d
    a = bilan.matiere(cfg, cfg["capacite"]["nominale_t_h"], "a")
    D = dict(defaut=dict(variante=cfg["formation"]["variante"], amont=cfg["stockage_amont"]["mode"]), machines={}, instances=[], flux=ligne.flux, parcours={v + a + ("plan" if q else ""): ligne.parcours(v, a, q) for v in "abc" for a in ("silos", "liaison_directe") for q in (False, True)}, cotes=ligne.cotes, axes=ligne.axes,
             projet=dict(cfg["projet"], date=datetime.date.today().strftime("%d.%m.%Y")), hall=[cfg["hall"][k] / 1000 for k in ("longueur", "largeur", "hauteur")],
             resume=f"{cfg['capacite']['nominale_t_h']:g} t/h, {fr(a['boites_min'], 0)} boîtes par minute, {fr(a['palettes_h'], 1)} palettes par heure",
             avis=avis(cfg, d))
    for ident, m in modeles(ligne).items():
        e = m.emprise(("corps", "mur"))
        with open(os.path.join(EXP, "glb", ident + ".glb"), "rb") as f:
            D["machines"][ident] = page.fiche(m, ligne.reperes.get(ident, ""), [round(t) for t in getattr(m, "dims", None) or (e[1] - e[0], e[3] - e[2], e[5] - e[4])], f.read())
    for p in ligne.poses:
        i = dict(m=p.m.ident, x=p.x, y=p.y, z=0)
        for k in ("etiquette", "variante", "amont"):
            if getattr(p, k):
                i[k] = getattr(p, k)
        D["instances"].append(i)
    D["instances"].append(dict(m=ligne.cache.m.ident, x=0, y=0, z=0, cache=True))
    return D


def glb_ligne(ligne, grp):
    """Maillage de toute la ligne dans la configuration par défaut."""
    tout = {}
    for p in ligne.presents():
        for k, (P, N, T) in grp[p.m.ident].items():
            e = tout.setdefault(k, [[], [], [], 0])
            e[0].append(P + np.array([p.x, p.y, 0.0])), e[1].append(N), e[2].append(T + e[3])
            e[3] += len(P)
    return {k: (np.concatenate(a), np.concatenate(b), np.concatenate(c)) for k, (a, b, c, _) in tout.items()}


def main(rapide=False):
    t0 = time.time()
    dire = lambda s: print(f"[{time.time() - t0:5.0f} s] {s}", flush=True)
    for s in ("step", "stl", "glb"):
        os.makedirs(os.path.join(EXP, s), exist_ok=True)
    cfg = charger()
    ligne = Ligne(cfg)
    dire(f"{len(ligne.poses)} machines et liaisons placées")
    ms = modeles(ligne)
    grp = {}
    for i, m in ms.items():
        grp[i] = export.groupes(m)
        export.ecrire_glb(os.path.join(EXP, "glb", i + ".glb"), grp[i])
        export.ecrire_stl(os.path.join(EXP, "stl", i + ".stl"), export.triangles(grp[i]))
    tout = glb_ligne(ligne, grp)
    export.ecrire_glb(os.path.join(EXP, "glb", "ligne_complete.glb"), tout)
    export.ecrire_stl(os.path.join(EXP, "stl", "ligne_complete.stl"), export.triangles(tout, ("corps", "sol")))
    dire(f"{len(ms)} modèles exportés en GLB et STL")
    n = page.ecrire(os.path.join(RACINE, "viewer", "index.html"), donnees_page(ligne, None))
    dire(f"visualiseur écrit ({n / 1e6:.1f} Mo)")
    nomenclature(ligne)
    with open(os.path.join(RACINE, "calculs.md"), "w", encoding="utf-8") as f:
        f.write(rediger(cfg, ligne))
    with open(os.path.join(RACINE, "SOMMAIRE.md"), "w", encoding="utf-8") as f:
        f.write(sommaire(cfg, ligne))
    fiche = os.path.join(RACINE, "fiche_achat.md")
    with open(fiche, encoding="utf-8") as f:
        avant, reste = f.read().split("<!-- limites -->")
    with open(fiche, "w", encoding="utf-8") as f:
        f.write(avant + "<!-- limites -->\n" + "\n".join(tableau_limites(cfg, ligne.d)) + "\n<!-- fin -->" + reste.split("<!-- fin -->")[1])
    with open(os.path.join(RACINE, "process_flow.svg"), "w", encoding="utf-8") as f:
        f.write(schema.svg(cfg))
    dire("bom.csv, calculs.md, SOMMAIRE.md, fiche_achat.md et process_flow.svg écrits")
    if rapide:
        return
    for i, m in ms.items():
        export.assemblage(m).export(os.path.join(EXP, "step", i + ".step"))
    dire("STEP de chaque machine écrits")
    assemblage(ligne).export(os.path.join(EXP, "step", "ligne_complete.step"))
    dire("STEP de la ligne complète écrit")


if __name__ == "__main__":
    main("--rapide" in sys.argv)
