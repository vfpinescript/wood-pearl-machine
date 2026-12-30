"""Lecture de config.yaml et de essai.yaml, et valeurs qui en découlent."""
import copy
import os
import yaml

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def deriver(cfg):
    """Masses et empilement : la vente se fait au volume, donc tout dépend de la densité en vrac."""
    e, dens = cfg["emballage"], cfg["essai"]["densite_vrac_kg_l"]
    b, c, p = e["boite"], e["colis"], e["palette"]
    b["masse_kg"] = b["volume_l"] * dens
    c["masse_kg"] = b["masse_kg"] * e["boites_par_colis"]
    p["couches"] = int((p["hauteur_max"] - p["hauteur"]) // c["hauteur"])
    p["colis"] = p["couches"] * p["colis_par_couche"]
    p["masse_kg"] = p["colis"] * c["masse_kg"]              # produit seul
    p["hauteur_chargee"] = p["hauteur"] + p["couches"] * c["hauteur"]
    cfg["produit"]["densite_vrac_kg_l"] = dens
    return cfg


def charger(chemin=None, essai=None):
    lire = lambda f: yaml.safe_load(open(f, encoding="utf-8"))
    cfg = lire(chemin or os.path.join(RACINE, "config.yaml"))
    cfg["essai_sources"] = lire(essai or os.path.join(RACINE, "essai.yaml"))
    cfg["essai"] = {k: v["valeur"] for k, v in cfg["essai_sources"].items()}
    e = cfg["essai"]
    if cfg["formation"]["variante"] not in ("g", "p"):
        raise ValueError("formation.variante doit valoir g (assiettes) ou p (presses, à l'essai)")
    if cfg["stockage_amont"]["mode"] not in ("silos", "liaison_directe"):
        raise ValueError("stockage_amont.mode doit valoir silos ou liaison_directe")
    if cfg["secheur"]["nombre_etages"] % 2 == 0:
        raise ValueError("secheur.nombre_etages doit être impair (sortie à droite)")
    if cfg["stockage_amont"]["nombre_silos"] != 2:
        raise ValueError("stockage_amont.nombre_silos : le modèle 3D est prévu pour 2 silos")
    if abs(e["part_bonnes"] + e["part_petites"] + e["part_grosses"] - 1) > 1e-6:
        raise ValueError("essai.yaml : part_bonnes + part_petites + part_grosses doit valoir 1")
    if e["liant"] not in ("amidon", "guar"):
        raise ValueError("essai.yaml : liant doit valoir amidon ou guar")
    return deriver(cfg)


def avec(cfg, variante=None, amont=None):
    c = copy.deepcopy(cfg)
    if variante:
        c["formation"]["variante"] = variante
    if amont:
        c["stockage_amont"]["mode"] = amont
    return c
