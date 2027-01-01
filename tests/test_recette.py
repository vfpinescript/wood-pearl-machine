"""Recette, réglages, bilan étape par étape et plan d'essais."""
import csv
import io
import os
import pytest
import yaml
from common import bilan, bilan_ligne, essais, recette, reglages
from common.config import RACINE, avec_recette, charger


def test_recettes(cfg):
    """Les trois recettes se calculent ; la guar va du repli économique au repli agglomérant, et le coût suit."""
    r = {k: avec_recette(cfg, k) for k in cfg["recettes"]}
    assert set(r) == {"retenue", "economique", "agglomerante"}
    g = [r[k]["produit"]["guar"] for k in ("economique", "retenue", "agglomerante")]
    assert .02 <= g[0] < g[1] < g[2] <= .06
    c = [sum(x[2] for x in bilan.cout(r[k], 130)[0]) for k in ("economique", "retenue", "agglomerante")]
    assert c[0] < c[1] < c[2]
    for x in r.values():
        assert .05 <= bilan.humidite_produit(x) <= .09
        m = bilan.matiere(x, 5)
        assert m["farine"] + m["liant"] + m["eau_ajoutee"] + m["guar"] + m["zeolite"] + m["brumisation"] == pytest.approx(m["produit"] + m["pertes"] + m["eau_evaporee"], rel=2e-3)
    assert cfg["produit"]["guar"] == cfg["essai"]["guar"], "la copie ne change pas l'original"


def test_choix_de_la_recette(tmp_path):
    """Changer la recette dans essai.yaml suffit pour que les machines la lisent."""
    t = open(os.path.join(RACINE, "essai.yaml"), encoding="utf-8").read()
    f = tmp_path / "essai.yaml"
    f.write_text(t.replace("  valeur: retenue", "  valeur: economique", 1), encoding="utf-8")
    c = charger(essai=f)
    assert c["produit"]["guar"] == c["recettes"]["economique"]["guar"] and c["essai"]["liant"] == "farine_mais"
    f.write_text(t.replace("  valeur: retenue", "  valeur: inconnue", 1), encoding="utf-8")
    with pytest.raises(ValueError):
        charger(essai=f)


def test_fiche_identique_a_essai_yaml(cfg, ligne):
    """Chaque valeur de essai.yaml a sa ligne dans la fiche à remplir, et inversement."""
    attendu = [k for k in cfg["essai_sources"] if k != "recette"] + [f"proprietes / {k} / mesure" for k in cfg["proprietes"]]
    L = list(csv.reader(io.StringIO(essais.fiche_csv(cfg)), delimiter=";"))
    i = next(k for k, l in enumerate(L) if l and l[0] == "Ligne")
    assert [l[0] for l in L[i + 1:]] == attendu
    t = essais.rediger(cfg, ligne)
    for k in cfg["essai_sources"]:
        assert k == "recette" or f"| `{k}` |" in t
    for v in cfg["essai_sources"].values():
        assert v["source"] and v["mesure"] and v["type"] in ("étude", "hypothèse", "catalogue", "essai")


def test_plan_croise(cfg):
    """Série B : chaque réglage prend autant de fois ses deux niveaux, face à chaque niveau des autres."""
    import itertools
    B = [r for _, s, r in essais.essais(cfg) if s == "B" and r["humidite"] != "W"]
    assert len(B) == 8
    for a, b in itertools.combinations(("humidite", "inclinaison", "vitesse", "dose"), 2):
        paires = [(r[a], r[b]) for r in B]
        assert len(set(paires)) == 4 and all(paires.count(p) == 2 for p in paires)
    assert len({c for c, *_ in essais.essais(cfg)}) == len(essais.essais(cfg))


def test_reglages(cfg, ligne):
    """Une fiche complète pour chaque machine réglable."""
    x = yaml.safe_load(reglages.rediger(cfg, ligne))
    sans = {"camion_livraison", "magasin_cartons", "laboratoire", "salle_controle", "reserve_chaudiere", "hall", "exterieur"}
    machines = {p.m.ident for p in ligne.presents("g", "silos") if not p.liaison} - sans
    assert machines <= set(x)
    for m in x.values():
        assert m["repere"] and m["nombre"] >= 1 and len(m["reglages"]) >= 2
        for r in m["reglages"]:
            assert set(r) == {"reglage", "depart", "plage", "mesurer", "si_trop_bas", "si_trop_haut", "origine"} and all(isinstance(v, str) and v for v in r.values())
    nc, v = bilan.vitesse_critique(4.5, cfg["formation"]["assiettes"]["inclinaison"]), cfg["formation"]["assiettes"]["vitesse_tr_min"]
    assert .5 <= v / nc <= .75


@pytest.mark.parametrize("w", [0.40, 0.55])
def test_bilan_par_etape(cfg, w):
    """La matière sèche se conserve d'une étape à l'autre, à 5 et 7 t/h."""
    c = bilan_ligne.avec_humidite(cfg, w)
    for p in (5, 7):
        E, m = bilan_ligne.etapes(c, p)
        q = {a: (t, t * (1 - h)) for a, h, _, t, _ in E}
        assert q["Bonnes billes, entrée du sécheur"][1] == pytest.approx(q["Sortie du sécheur"][1]) == pytest.approx(q["Après le premier étage du sécheur"][1])
        assert q["Sortie des assiettes, tout-venant"][1] == pytest.approx(q["Sortie du mélangeur"][1] + q["Petites billes, retour aux assiettes"][1], rel=2e-3)
        assert q["Produit enrobé, en boîtes"][0] == p


def test_alerte_humidite(cfg, ligne):
    """Le sécheur trop petit est signalé, et l'alerte disparaît si l'essai confirme 40 %."""
    import copy
    assert "probablement trop petit" in bilan_ligne.rediger(cfg, ligne)
    l = copy.copy(ligne)
    c = copy.deepcopy(cfg)
    c["essai"]["humidite_probable"] = c["essai"]["humidite_billes_mouillees"]
    l.cfg = c
    assert "probablement trop petit" not in bilan_ligne.rediger(c, l)


def test_regles_de_la_recette(cfg, ligne):
    """Sources citées et liens présents ; documents écrits et à jour."""
    t = recette.rediger(cfg, ligne)
    assert all(u.startswith("http") and u in t for _, u, _ in recette.SOURCES.values())
    for nom, texte, code in (("recette.md", t, "utf-8"), ("bilan_ligne.md", bilan_ligne.rediger(cfg, ligne), "utf-8"), ("parametres_machines.yaml", reglages.rediger(cfg, ligne), "utf-8"), ("plan_essais.md", essais.rediger(cfg, ligne), "utf-8"), ("fiche_essais.csv", essais.fiche_csv(cfg), "utf-8-sig")):
        assert open(os.path.join(RACINE, nom), encoding=code, newline="").read() == texte, f"{nom} : relancer python build.py"
