"""Le colis et la palette modélisés correspondent à config.yaml, et les bilans se ferment."""
import pytest
from common import bilan
from common.colisage import dessin_boite, dessin_caisse, dessin_colis, dessin_palette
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
    """Trois boîtes tiennent dans la caisse, sans la dépasser ni flotter."""
    c, b, n = cfg["emballage"]["colis"], cfg["emballage"]["boite"], cfg["emballage"]["boites_par_colis"]
    m = Machine("x", "", 1)
    dessin_colis(m, cfg, 0, 0, 0)
    assert len(m.pieces) == 1 and taille(m) == pytest.approx((c["longueur"], c["largeur"], c["hauteur"]))
    m = Machine("x", "", 1)
    dessin_caisse(m, cfg, 0, 0, 0, fermee=True)
    assert taille(m) == pytest.approx((c["longueur"], c["largeur"], c["hauteur"]))
    assert sum(p.nom == "Boîte" for p in m.pieces) == n == 3
    t = c["epaisseur_carton"]
    libre = (c["longueur"] - 2 * t, c["largeur"] - 2 * t, c["hauteur"] - 4 * t)
    for x, l in zip(taille(m, lambda p: p.nom == "Boîte"), libre):
        assert 0 <= l - x <= 6
    assert n * b["masse_kg"] == pytest.approx(c["masse_kg"])


def test_palette(cfg):
    m, p, c = Machine("x", "", 1), cfg["emballage"]["palette"], cfg["emballage"]["colis"]
    haut = dessin_palette(m, cfg, 0, 0, 0)
    nb = sum(q.nom.startswith("Caisse") for q in m.pieces)
    assert nb == p["colis_par_couche"] * p["couches"]
    assert nb * c["masse_kg"] == pytest.approx(p["masse_kg"])
    assert haut <= p["hauteur_max"]
    assert haut == p["hauteur"] + p["couches"] * c["hauteur"]
    assert taille(m) == pytest.approx((p["longueur"], p["largeur"], haut), abs=4)


@pytest.mark.parametrize("v", ["g", "p"])
@pytest.mark.parametrize("p", [5, 6, 7])
def test_bilan_ferme(cfg, v, p):
    """Ce qui entre dans la ligne en ressort, recyclages compris."""
    m = bilan.matiere(cfg, p, v)
    entre = m["farine"] + m["liant"] + m["eau_ajoutee"] + m["guar"] + m["zeolite"] + m["brumisation"]
    assert entre == pytest.approx(m["produit"] + m["pertes"] + m["eau_evaporee"], rel=2e-3)
    assert m["entree_secheur"] * (1 - m["humidite_entree_secheur"]) == pytest.approx(m["sortie_secheur"] * (1 - cfg["produit"]["humidite_sortie_secheur"]), rel=1e-9)
    if v == "g":
        assert m["entree_secheur"] + m["petites"] + m["grosses"] == pytest.approx(m["sortie_formation"])
        assert m["melange"] + m["petites"] + m["eau_assiettes"] == pytest.approx(m["sortie_formation"], rel=2e-3)
        assert m["eau_melangeur"] >= 0 and m["eau_assiettes"] >= 0


def test_vente_au_volume(cfg):
    """La boîte contient 10 litres, et sa masse suit la densité."""
    b = cfg["emballage"]["boite"]
    assert bilan.boite(cfg)["interieur_l"] >= b["volume_l"] == 10
    assert b["masse_kg"] == pytest.approx(10 * cfg["essai"]["densite_vrac_kg_l"])
    m, v = bilan.matiere(cfg, 5), bilan.vente_volume(cfg)
    assert v["litres_h"] == pytest.approx(m["boites_min"] * 60 * 10)
    assert v["produit_ref_t"] / v["produit_t"] == pytest.approx(cfg["produit"]["densite_reference_kg_l"] / cfg["essai"]["densite_vrac_kg_l"])


def test_eau_chaude_des_billes(cfg):
    """L'échangeur a assez de plaques, et le gain compté au séchage ne dépasse pas la chaleur prise aux billes."""
    d = bilan.dimensionner(cfg)
    q, net = bilan.chaleur_billes(cfg, d["n"])
    assert 0 < net < q and d["echangeur"]["surface_dessinee"] >= d["echangeur"]["surface_m2"]
    r = cfg["refroidisseur"]
    assert r["temperature_sortie"] > r["eau_entree"] and r["temperature_entree"] > r["eau_sortie"]
    assert bilan.sechage(cfg, d["n"])["kw"] == pytest.approx(d["n"]["eau_evaporee"] * 1000 * bilan.kwh_par_kg(cfg) - net)


def test_energie_de_broyage(cfg):
    """Si l'essai montre que le bois demande plus d'énergie, les EcoPulser deviennent la limite de la ligne."""
    import copy
    c = copy.deepcopy(cfg)
    assert bilan.dimensionner(copy.deepcopy(cfg))["capacite_broyeur"] == pytest.approx(10)
    c["essai"]["energie_broyage_kwh_t"] = 60
    mx, noms, *_ = bilan.maximum(c, bilan.dimensionner(c))
    assert noms == ["Broyeurs, tous en marche"] and 2.5 < mx < 3


def test_limites(cfg):
    """Aucune étape en marche normale ne descend sous 7 t/h ; les doseuses gardent 20 % de marge à 5 t/h."""
    d = bilan.dimensionner(cfg)
    lim = {n: v for n, v, *_ in bilan.limites(cfg, d)}
    assert bilan.maximum(cfg, d)[0] >= cfg["capacite"]["mecanique_t_h"] == 7
    assert lim["Broyeurs, un en panne"] >= 7
    c = cfg["cadences"]
    assert c["lignes"] * c["doseuse_boites_min"] >= (1 + c["marge_mini"]) * d["n"]["boites_min"]
    assert c["lignes"] * c["doseuse_boites_min"] >= (1 + c["marge_mini"] - 1e-9) * d["a"]["boites_min"]
    assert c["palettiseur_colis_h"] == 480 and c["doseuse_boites_min"] == 25


def test_chaleur(cfg):
    """Récupération sous 1 kWh/kg, chaudière suffisante à 40 % et 7 t/h, réserve suffisante à 50 % sans récupération."""
    d, P, cog = bilan.dimensionner(cfg), cfg["capacite"]["mecanique_t_h"], cfg["cogeneration"]["puissance_mw"] * 1000
    assert bilan.kwh_par_kg(cfg, True) < 1 < bilan.kwh_par_kg(cfg, False)
    assert cog + d["chaudiere_kw"] >= bilan.sechage(cfg, bilan.matiere(cfg, P))["kw"]
    assert cog + d["reserve_kw"] >= bilan.sechage(cfg, bilan.matiere(cfg, P, "g", 0.5), False)["kw"] and 5500 <= d["reserve_kw"] <= 6500
    assert d["chaudiere_kw"] < d["chaudiere_sans_kw"] and bilan.bois_an(cfg) < bilan.bois_an(cfg, recuperation=False)
    s = bilan.sechage(cfg, d["n"])
    assert s["cogen"] == cog and s["cogen"] + s["appoint"] == pytest.approx(s["kw"]), "la cogénération passe en premier"
    assert d["secheur_surface"] >= bilan.sechage(cfg, d["a"])["surface_m2"]


@pytest.mark.parametrize("cle,valeur", [("densite_vrac_kg_l", 0.35), ("humidite_billes_mouillees", 0.50), ("part_bonnes", 0.60), ("capacite_assiette_t_h", 7), ("kwh_par_kg_eau", 1.0), ("finesse_broyage_um", 200), ("dosage_liant", 0.03), ("liant", "guar"), ("energie_broyage_kwh_t", 90)])
def test_essai_recalcule_tout(cfg, cle, valeur):
    """Changer une valeur de essai.yaml change les bilans, sans erreur."""
    import copy
    c = copy.deepcopy(cfg)
    c["essai"][cle] = valeur
    if cle == "part_bonnes":
        c["essai"]["part_petites"] = 0.30
    d0, d = bilan.dimensionner(copy.deepcopy(cfg)), bilan.dimensionner(c)
    if cle not in ("finesse_broyage_um", "liant"):
        assert bilan.limites(c, d) != bilan.limites(cfg, d0) or d["a"] != d0["a"] or d["kw_broyeur"] != d0["kw_broyeur"]
    if cle == "densite_vrac_kg_l":
        assert c["emballage"]["boite"]["masse_kg"] == pytest.approx(3.5) and d["n"]["boites_min"] < d0["n"]["boites_min"]
    if cle == "humidite_billes_mouillees":
        assert d["chaudiere_kw"] > d0["chaudiere_kw"] and d["secheur_surface"] > d0["secheur_surface"]
