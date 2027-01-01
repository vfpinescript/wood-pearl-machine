"""Régénère tout le projet depuis essai.yaml et config.yaml.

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
from calculs import fr, rediger, sommaire
from common import bilan, bilan_ligne, essais, export, fiche_achat, page, recette, reglages, schema, verif
from common.config import RACINE, charger
from common.suivi import chapitres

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
            conf = {"g": "assiettes", "p": "presses, à l'essai"}.get(p.variante) or {"silos": "stockage amont", "liaison_directe": "liaison directe"}.get(p.amont) or "toutes"
            v = lambda x, k=1: fr(x, k).replace(" ", "")
            w.writerow([ligne.reperes[p.m.ident], p.m.etape, p.m.nom, conf, n, *(v(t / 1000, 2) for t in dims), round(fi["masse_kg"]), v(fi["kw"]),
                        fi["origine"], *fi["prix_keur"], *(n * x for x in fi["prix_keur"])])


def avis(cfg, d):
    """Avertissement affiché dans le visualiseur pour les presses à l'essai."""
    x = bilan.maximum(cfg, d, "p")[0]
    return {"p": {"titre": "Presses à rouleaux, à l'essai.", "texte": f"Elles forment des lentilles, pas de vraies billes. Leur débit de {fr(x, 1)} t/h n'est prouvé par aucun fabricant pour du bois."}}


def donnees_page(ligne):
    cfg, d = ligne.cfg, ligne.d
    n, e = d["n"], cfg["emballage"]
    dernier = max(p.emprise()[3] for p in ligne.presents("g", "silos") if p.m.ident not in ("exterieur", "filtre"))
    D = dict(defaut=dict(variante=cfg["formation"]["variante"], amont=cfg["stockage_amont"]["mode"]), machines={}, instances=[], cotes=ligne.cotes, axes=ligne.axes, avis=avis(cfg, d),
             parcours={v + a + ("plan" if q else ""): ligne.parcours(v, a, q) for v in "gp" for a in ("silos", "liaison_directe") for q in (False, True)}, suivi=chapitres(cfg, ligne), auto=ligne.auto,
             emb=dict(colis=[e["colis"][k] for k in ("longueur", "largeur", "hauteur")], boite=[e["boite"][k] for k in ("longueur", "largeur", "hauteur")], palette=[e["palette"][k] for k in ("longueur", "largeur", "hauteur")], couches=e["palette"]["couches"], camion=bilan.palettes_par_camion(cfg)),
             projet=dict(cfg["projet"], date=datetime.date.today().strftime("%d.%m.%Y")), hall=[cfg["hall"][k] / 1000 for k in ("longueur", "largeur", "hauteur")], derriere=round((dernier - cfg["hall"]["largeur"]) / 1000 + 1.2, 1),
             resume=f"{cfg['capacite']['nominale_t_h']:g} t/h, {fr(n['boites_min'], 0)} boîtes de {e['boite']['volume_l']:g} litres par minute, {fr(n['palettes_h'], 1)} palettes par heure. À confirmer par l'essai sur assiette.")
    for ident, m in modeles(ligne).items():
        x = m.emprise(("corps", "mur"))
        D["machines"][ident] = page.fiche(m, ligne.reperes.get(ident, ""), [round(t) for t in getattr(m, "dims", None) or (x[1] - x[0], x[3] - x[2], x[5] - x[4])])
    for ident, regs in reglages.fiches(cfg, d).items():
        D["machines"][ident]["regl"] = [[r[0], r[1].replace(" mm", "\u00a0mm"), r[2], r[3]] for r in regs]
    for p in ligne.poses:
        i = dict(m=p.m.ident, x=p.x, y=p.y)
        for k in ("etiquette", "variante", "amont"):
            if getattr(p, k):
                i[k] = getattr(p, k)
        D["instances"].append(i)
    D["instances"].append(dict(m=ligne.cache.m.ident, x=0, y=0, cache=True))
    return D


def glb_ligne(ligne, grp):
    """Maillage de toute la ligne dans la configuration par défaut."""
    tout = {}
    for p in ligne.presents():
        for k, (P, N, T) in grp[p.m.ident].items():
            if k[0] == "menu":                                     # visserie : seulement dans le fichier de chaque machine
                continue
            e = tout.setdefault(k, [[], [], [], 0])
            e[0].append(P + np.array([p.x, p.y, 0.0])), e[1].append(N), e[2].append(T + e[3])
            e[3] += len(P)
    return {k: (np.concatenate(a), np.concatenate(b), np.concatenate(c)) for k, (a, b, c, _) in tout.items()}


def documents(cfg, ligne):
    """Recette, réglages, bilan étape par étape et plan d'essais."""
    for nom, texte, code in (("recette.md", recette.rediger(cfg, ligne), "utf-8"), ("bilan_ligne.md", bilan_ligne.rediger(cfg, ligne), "utf-8"), ("parametres_machines.yaml", reglages.rediger(cfg, ligne), "utf-8"),
                             ("plan_essais.md", essais.rediger(cfg, ligne), "utf-8"), ("fiche_essais.csv", essais.fiche_csv(cfg), "utf-8-sig")):
        with open(os.path.join(RACINE, nom), "w", encoding=code) as f:
            f.write(texte)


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
    garder = set(ms) | {"ligne_complete", "ligne_complete.step"}
    for e in ("step", "stl", "glb"):                          # exports de machines qui n'existent plus
        for f in os.listdir(os.path.join(EXP, e)):
            if f.endswith((".step", ".stl", ".glb")) and f.rsplit(".", 1)[0] not in garder:
                os.remove(os.path.join(EXP, e, f))
    dire(f"{len(ms)} modèles exportés en GLB et STL")
    n = page.ecrire(os.path.join(RACINE, "viewer", "index.html"), donnees_page(ligne))
    dire(f"visualiseur écrit ({n / 1e6:.1f} Mo)")
    nomenclature(ligne)
    with open(os.path.join(RACINE, "calculs.md"), "w", encoding="utf-8") as f:
        f.write(rediger(cfg, ligne))
    with open(os.path.join(RACINE, "SOMMAIRE.md"), "w", encoding="utf-8") as f:
        f.write(sommaire(cfg, ligne))
    with open(os.path.join(RACINE, "fiche_achat.md"), "w", encoding="utf-8") as f:
        f.write(fiche_achat.rediger(cfg, ligne))
    with open(os.path.join(RACINE, "verifications.md"), "w", encoding="utf-8") as f:
        f.write(verif.rediger(ligne))
    with open(os.path.join(RACINE, "process_flow.svg"), "w", encoding="utf-8") as f:
        f.write(schema.svg(cfg))
    documents(cfg, ligne)
    dire("bom.csv, documents, fiches de réglage et process_flow.svg écrits")
    if rapide:
        return
    for i, m in ms.items():
        export.assemblage(m).export(os.path.join(EXP, "step", i + ".step"))
    dire("STEP de chaque machine écrits")
    assemblage(ligne).export(os.path.join(EXP, "step", "ligne_complete.step"))
    dire("STEP de la ligne complète écrit")


if __name__ == "__main__":
    main("--rapide" in sys.argv)
