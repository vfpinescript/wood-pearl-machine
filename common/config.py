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


# valeurs de essai.yaml utilisées ailleurs dans la configuration
RENVOIS = {"guar": ("produit", "guar"), "zeolite": ("produit", "zeolite"), "brumisation_eau": ("produit", "brumisation_eau"), "humidite_sortie_secheur": ("produit", "humidite_sortie_secheur"),
           "humidite_melange": ("procede", "humidite_melange"), "assiette_inclinaison_deg": ("formation", "assiettes", "inclinaison"), "assiette_vitesse_tr_min": ("formation", "assiettes", "vitesse_tr_min"),
           "assiette_remplissage": ("formation", "assiettes", "remplissage"), "temperature_croutage": ("secheur", "temperature_croutage"), "couche_sechage_mm": ("secheur", "couche_mm")}
LIANTS = {"amidon": ("amidon de maïs", "d'amidon"), "farine_mais": ("farine de maïs", "de farine de maïs"), "guar": ("gomme guar", "de gomme guar")}


def appliquer(cfg):
    """Recopie les valeurs de essai.yaml là où les machines les lisent."""
    for k, chemin in RENVOIS.items():
        c = cfg
        for x in chemin[:-1]:
            c = c[x]
        c[chemin[-1]] = cfg["essai"][k]
    return deriver(cfg)


def avec_recette(cfg, nom):
    """Copie de la configuration avec une autre recette."""
    c = copy.deepcopy(cfg)
    c["essai"].update({k: v["valeur"] for k, v in cfg["essai_sources"].items() if v["groupe"] == "recette"})
    c["essai"].update(cfg["recettes"][nom], recette=nom)
    return appliquer(c)


def charger(chemin=None, essai=None):
    lire = lambda f: yaml.safe_load(open(f, encoding="utf-8"))
    cfg = lire(chemin or os.path.join(RACINE, "config.yaml"))
    src = lire(essai or os.path.join(RACINE, "essai.yaml"))
    cfg["recettes"], cfg["proprietes"] = {"retenue": {}, **src.pop("recettes")}, src.pop("proprietes")
    cfg["essai_sources"] = src
    cfg["essai"] = {k: v["valeur"] for k, v in src.items()}
    e = cfg["essai"]
    if e["recette"] not in cfg["recettes"]:
        raise ValueError("essai.yaml : recette doit valoir " + ", ".join(cfg["recettes"]))
    for nom, r in cfg["recettes"].items():
        if set(r) - {k for k, v in src.items() if v["groupe"] == "recette"}:
            raise ValueError(f"essai.yaml : la recette {nom} ne peut changer que les valeurs de la partie 1")
    e.update(cfg["recettes"][e["recette"]])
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
    if e["liant"] not in LIANTS:
        raise ValueError("essai.yaml : liant doit valoir " + ", ".join(LIANTS))
    if not 0 <= e["part_anas_lin"] <= 0.5:
        raise ValueError("essai.yaml : part_anas_lin doit rester entre 0 et 0.5")
    return appliquer(cfg)


def avec(cfg, variante=None, amont=None):
    c = copy.deepcopy(cfg)
    if variante:
        c["formation"]["variante"] = variante
    if amont:
        c["stockage_amont"]["mode"] = amont
    return c
