"""Le colis et la palette modélisés correspondent à config.yaml, et les bilans se ferment."""
import pytest
from common import bilan
from common.colisage import dessin_boite, dessin_colis, dessin_palette
from common.forme import Machine


def taille(m, garde=lambda p: True):
    m2 = Machine("x", "", 1)
    m2.pieces = [p for p in m.pieces if garde(p)]
    e = m2.emprise()
    return e[1] - e[0], e[3] - e[2], e[5] - e[4]


def test_boite(cfg):
    m, b = Machine("x", "", 1), cfg["emballage"]["boite"]
    dessin_boite(m, cfg, 0, 0, 0)
    assert taille(m) == pytest.approx((b["largeur"], b["longueur"], b["hauteur"]))


def test_colis(cfg):
    m, c, b = Machine("x", "", 1), cfg["emballage"]["colis"], cfg["emballage"]["boite"]
    dessin_colis(m, cfg, 0, 0, 0)
    n = cfg["emballage"]["boites_par_colis"]
    assert len(m.pieces) == n
    assert taille(m) == pytest.approx((c["longueur"], c["largeur"], c["hauteur"]), abs=4)   # joints de 1,5 mm
    assert n * b["largeur"] == c["longueur"] and b["longueur"] == c["largeur"] and b["hauteur"] == c["hauteur"]
    assert n * b["masse_kg"] == c["masse_kg"]


def test_palette(cfg):
    m, p, c = Machine("x", "", 1), cfg["emballage"]["palette"], cfg["emballage"]["colis"]
    haut = dessin_palette(m, cfg, 0, 0, 0)
    nb = sum(q.nom == "Boîte" for q in m.pieces) / cfg["emballage"]["boites_par_colis"]
    assert nb == p["colis_par_couche"] * p["couches"]
    assert nb * c["masse_kg"] == p["masse_kg"]
    assert haut == p["hauteur"] + p["couches"] * c["hauteur"]
    assert taille(m) == pytest.approx((p["longueur"], p["largeur"], haut), abs=4)


@pytest.mark.parametrize("v", ["a", "b", "c"])
@pytest.mark.parametrize("p", [5, 6])
def test_bilan_ferme(cfg, v, p):
    m = bilan.matiere(cfg, p, v)
    entre = m["farine"] + m["eau_ajoutee"] + m["guar"] + m["zeolite"] + m["brumisation"]
    assert entre == pytest.approx(m["produit"] + m["pertes"] + m["eau_evaporee"], rel=1e-9)
    hum = m["entree_secheur"] * (1 - m["humidite_entree_secheur"])
    assert hum == pytest.approx(m["sortie_secheur"] * (1 - cfg["produit"]["humidite_sortie_secheur"]), rel=1e-9)


def test_boite_pleine(cfg):
    """La boîte contient bien sa masse nominale."""
    assert bilan.boite(cfg)["masse_max_kg"] >= cfg["emballage"]["boite"]["masse_kg"]


def test_limites(cfg):
    """Aucune étape en marche normale ne descend sous la capacité mécanique, et les corrections demandées sont tenues."""
    d = bilan.dimensionner(cfg)
    lim = {n: v for n, v, *_ in bilan.limites(cfg, d)}
    assert bilan.maximum(cfg, d, "a")[0] >= cfg["capacite"]["mecanique_t_h"]
    assert lim["Mélangeur"] == lim["Refroidisseur"] == lim["Enrobeuse et doseurs"] == 7
    assert lim["Broyeurs, un en panne"] >= 7
    assert lim["Tamis"] > 6 and lim["Doseuse"] >= 7.4 and min(lim["Regroupeuse"], lim["Palettiseur"]) == pytest.approx(7.2)
    assert d["secheur_surface"] >= 45
    p = cfg["emballage"]["palette"]
    assert 9 <= cfg["cadences"]["palettiseur_colis_h"] / (p["colis_par_couche"] * p["couches"]) <= 10


def test_dimensionnement(cfg):
    d = bilan.dimensionner(cfg)
    assert d["nb_broyeurs"] * cfg["broyeur"]["capacite_t_h"] >= d["a"]["farine"]
    assert d["secheur_surface"] >= bilan.sechage(cfg, d["a"])["surface_m2"]
    assert bilan.sechage(cfg, d["a"])["taux_cogeneration"] <= 1, "la cogénération ne suffit pas à la variante a"


def test_variante_c_limitee_par_humidite(cfg):
    """Le débit de la variante c tient compte de la farine humide, pas du débit catalogue."""
    d, p = bilan.dimensionner(cfg), cfg["formation"]["c_granulation"]
    v, noms, *_ = bilan.maximum(cfg, d, "c")
    m = bilan.matiere(cfg, v, "c")
    assert noms == ["Presses à granuler"]
    assert m["formation"] == pytest.approx(p["nombre"] * p["debit_sec_t_h"] * p["facteur_humidite"])
    assert v < cfg["capacite"]["nominale_t_h"]
