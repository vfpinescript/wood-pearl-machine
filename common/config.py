"""Lecture de config.yaml."""
import copy
import os
import yaml

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def charger(chemin=None):
    with open(chemin or os.path.join(RACINE, "config.yaml"), encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if cfg["formation"]["variante"] not in ("a", "b", "c"):
        raise ValueError("formation.variante doit valoir a, b ou c")
    if cfg["stockage_amont"]["mode"] not in ("silos", "liaison_directe"):
        raise ValueError("stockage_amont.mode doit valoir silos ou liaison_directe")
    if cfg["secheur"]["nombre_etages"] % 2 == 0:
        raise ValueError("secheur.nombre_etages doit être impair (sortie à droite)")
    if cfg["stockage_amont"]["nombre_silos"] != 2:
        raise ValueError("stockage_amont.nombre_silos : le modèle 3D est prévu pour 2 silos")
    return cfg


def avec(cfg, variante=None, amont=None):
    c = copy.deepcopy(cfg)
    if variante:
        c["formation"]["variante"] = variante
    if amont:
        c["stockage_amont"]["mode"] = amont
    return c
