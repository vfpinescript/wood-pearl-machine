"""Aucune machine n'en chevauche une autre, et les allées sont respectées, dans les quatre configurations."""
import pytest
from common import controle

CONFIGS = [(v, a) for v in "gp" for a in ("silos", "liaison_directe")]
RACCORD_L = 6.0     # volume commun toléré entre un convoyeur et la machine qu'il alimente (brides, goulottes)


@pytest.mark.parametrize("v,a", CONFIGS)
def test_allees(cfg, ligne, v, a):
    mini = cfg["hall"]["allee_mini"]
    trop = [x for x in controle.allees(ligne, v, a) if x[0] < mini - 0.5]
    assert not trop, f"allées inférieures à {mini} mm : {trop}"


@pytest.mark.parametrize("v,a", CONFIGS)
def test_chevauchements(ligne, v, a):
    liens = {p.m.ident for p in ligne.poses if p.liaison}
    for litres, m1, m2, pieces in controle.collisions(ligne, v, a):
        assert m1 in liens or m2 in liens, f"{m1} et {m2} se chevauchent : {pieces}"
        assert litres <= RACCORD_L, f"{m1} traverse {m2} ({litres} L) : {pieces}"


def test_dans_le_hall(cfg, ligne):
    h = cfg["hall"]
    dehors = {"fosse_reception", "stockage_amont", "liaison_pellets", "silo_tampon", "filtre", "silo_bois", "chaudiere", "centrale_air", "reserve_chaudiere"}
    for p in ligne.poses:
        if p.liaison or p.m.ident in controle.HORS_CONTROLE:
            continue
        x0, x1, y0, y1, _, z1 = p.emprise()
        if p.m.ident in dehors:
            assert x1 < 0 or y0 > h["largeur"], f"{p.m.ident} doit être à l'extérieur"
        else:
            assert x0 >= 0 and x1 <= h["longueur"] and y0 >= 0 and y1 <= h["largeur"] and z1 <= h["hauteur"], p.m.ident


def test_securite(ligne):
    noms = {p.m.ident: {q.nom for q in p.m.pieces} for p in ligne.poses}
    for p in ligne.poses:
        if not p.liaison and p.m.fiche["kw"] and p.m.ident != "utilites":
            assert "Arrêt d'urgence" in noms[p.m.ident], f"pas d'arrêt d'urgence sur {p.m.ident}"
    for i, n in (("palettiseur", "Barrière immatérielle"), ("secheur", "Lisse"), ("tamis", "Lisse")):
        assert any(x.startswith(n) for x in noms[i]), (i, n)
    for i in ("silo_tampon", "stockage_amont", "filtre"):
        assert "Membrane d'évent d'explosion" in noms[i]
    for i in ("silo_tampon", "broyeur", "melangeur", "presse", "filtre", "enrobeuse", "tamis"):
        assert any(n.startswith("Zone ATEX") for n in noms[i]), i


def test_events_du_filtre_vers_zone_interdite(ligne):
    f = next(p for p in ligne.poses if p.m.ident == "filtre")
    x0, x1, y0, y1 = ligne.zones_interdites[0]
    for q in f.m.pieces:
        if q.nom.startswith("Membrane"):
            b = q.forme.BoundingBox()
            assert x0 < b.xmin + f.x and b.xmax + f.x < x1 and 0 < y0 - (b.ymax + f.y) < 1000


def test_ajouts_v2(ligne):
    """Boîtes à plat, formeuse, big bags, étincelles et laboratoire sont dans le modèle et dans la nomenclature."""
    p = {q.m.ident: q for q in reversed(ligne.poses)}
    for i in ("magasin_cartons", "formeuse", "big_bags", "transfert_guar", "transfert_zeolite", "detection_etincelles", "groupe_extinction", "laboratoire"):
        assert i in p and i in ligne.reperes, i
    assert p["formeuse"].x < p["remplissage"].x, "la formeuse précède le remplissage"
    assert sum(q.nom == "Big bag" for q in p["big_bags"].m.pieces) == ligne.cfg["big_bags"]["reserve"] + 2
    lab, rem = p["laboratoire"].emprise(), p["remplissage"].emprise()
    assert max(lab[0], rem[0]) < min(lab[1], rem[1]) and rem[2] - lab[3] < 3000, "le laboratoire doit être près du remplissage"


def test_deux_ecopulser(cfg, ligne):
    """Deux EcoPulser Twin aux cotes de la fiche, tous deux alimentés, un seul suffisant au débit de la fiche."""
    p = [q for q in ligne.poses if q.m.ident == "broyeur"]
    assert len(p) == cfg["broyeur"]["nombre"] == 2 and ligne.d["nb_broyeurs"] == 1
    e = p[0].m.emprise()
    assert e[1] - e[0] <= 5050 and e[3] - e[2] <= 1750 and e[5] == pytest.approx(2850, abs=5)
    assert len({q.anim for q in p[0].m.pieces if (q.anim or "").startswith("rotor_")}) == 4 and p[0].m.fiche["kw"] == 88
    assert not {"vis_secours_1", "goul_secours_1"} & set(ligne.reperes)


def test_sans_chariot(cfg, ligne):
    """Le stockage et le chargement sont automatiques : aucun chariot, et toutes les places dessinées sont atteintes par le transstockeur."""
    ids = {p.m.ident for p in ligne.poses}
    assert "chariot" not in ids and {"stockage_palettes", "convoyage_palettes", "chargeur", "cloture_palettes"} <= ids
    g, h = ligne.geo, cfg["hall"]
    m = next(p.m for p in ligne.poses if p.m.ident == "stockage_palettes")
    assert m.emplacements == 2 * h["niveaux_rayonnage"] * h["travees_rayonnage"] * 3 - 2 == ligne.d["stockage"]["places"]
    rail = next(q for q in m.pieces if q.nom == "Rail au sol").forme.BoundingBox()
    assert rail.xmin < g.entree[0] - 900 and rail.xmax > g.x(g.trav * 3 - 1) + 900
    assert {v["part"] for v in m.mobiles.values()} == {"x", "z", "y1", "y2"}


def test_boucle_eau(ligne):
    """L'eau chaude part de l'échangeur à plaques et arrive à la batterie de la centrale d'air."""
    p = {q.m.ident: q for q in ligne.poses}
    ref, cen, eau = p["refroidisseur"], p["centrale_air"], p["eau_billes"]
    e = eau.emprise()
    for q in (ref.port("eau_chaude"), ref.port("pompe"), tuple(a + b for a, b in zip(cen.m.eau_billes["chaude"], (cen.x, cen.y, 0)))):
        assert all(e[2 * k] - 60 <= q[k] <= e[2 * k + 1] + 60 for k in range(3)), q
    assert sum(q.nom == "Plaque creuse à eau" for q in ref.m.pieces) == 3 * ligne.d["echangeur"]["plaques"]


def test_procede_assiettes(cfg, ligne):
    """Trois assiettes, crible, recyclages et chaufferie ; les presses ne sont là qu'à l'essai."""
    ids, essai = ([p.m.ident for p in ligne.presents(v, "silos")] for v in "gp")
    assert cfg["formation"]["variante"] == "g" and ids.count("assiette") == 3 and "presse" not in ids
    assert {"crible", "station_liant", "bande_petites_2", "bande_grosses_2", "vis_recyclage", "chaudiere", "silo_bois", "centrale_air", "reserve_chaudiere", "salle_controle", "reseaux"} <= set(ids)
    assert essai.count("presse") == 2 and "assiette" not in essai
    assert ids.count("remplissage") == cfg["cadences"]["lignes"] == 2


def test_reserve_chaudiere(ligne):
    """La réserve est assez grande pour la chaudière de réserve, et libre."""
    from machines import m05b_chaleur
    import copy
    r = next(p for p in ligne.poses if p.m.ident == "reserve_chaudiere")
    d = copy.deepcopy(ligne.d)
    d["chaudiere_kw"] = d["reserve_kw"]
    b, e = m05b_chaleur.chaudiere(ligne.cfg, d).emprise(), r.emprise()
    assert e[1] - e[0] >= b[1] - b[0] - 1 and e[3] - e[2] >= b[3] - b[2] - 1
    assert all(controle.ecart(e, p.emprise()) > 500 for p in ligne.presents("g", "silos") if p is not r and p.m.ident not in controle.HORS_CONTROLE and not p.liaison)


def test_detail_et_animations(ligne):
    """Trois niveaux de détail, enveloppes pour la coupe et pièces mobiles sur les machines du procédé."""
    from common.export import niveau
    vus = {p.m.ident: p.m for p in ligne.poses}
    for i in ("broyeur", "melangeur", "assiette", "crible", "secheur", "refroidisseur", "regroupeuse", "tamis", "enrobeuse", "palettiseur", "chaudiere"):
        m = vus[i]
        assert m.mobiles and (any(q.env for q in m.pieces) or i == "palettiseur") and {niveau(q) for q in m.pieces} == {0, 1, 2}, i
        assert {q.anim for q in m.pieces if q.anim} <= set(m.mobiles), i
        assert any("Plaque signalétique" == q.nom for q in m.pieces) and getattr(m, "capteurs", None), i


def test_suivi(cfg, ligne):
    """Le lot va du camion de livraison au camion de départ, sans saut, avec des temps et des états plausibles."""
    import math
    from common.suivi import chapitres
    s = chapitres(cfg, ligne)
    plans = [p for c in s["chapitres"] for p in c["plans"]]
    for a, b in zip(plans, plans[1:]):
        assert math.dist(a["pts"][-1], b["pts"][0]) < 60, (a["t"], b["t"])
        assert a["kg"][1] == pytest.approx(b["kg"][0], rel=0.02) and a["h"][1] == pytest.approx(b["h"][0]), (a["t"], b["t"])
    assert plans[0]["pts"][0][0] < -20000 and plans[-1]["pts"][-1][0] > cfg["hall"]["longueur"]
    assert plans[-1]["kg"][1] == pytest.approx(s["lot"], abs=1) and 24 < sum(p["s"] for p in plans) / 3600 < 60 and 240 < sum(p["v"] for p in plans) < 480


def test_etincelles(cfg, ligne):
    m = next(q.m for q in ligne.poses if q.m.ident == "detection_etincelles")
    n = len(ligne.points_etincelles) + 1
    assert sum(q.nom == "Buse d'extinction" for q in m.pieces) >= n and sum(q.nom == "Détecteur d'étincelles" for q in m.pieces) >= 2 * n
    assert m.distance_filtre_m >= cfg["aspiration"]["vitesse_conduits_m_s"] * cfg["etincelles"]["temps_reaction_s"], "l'eau arriverait après l'étincelle"


@pytest.mark.parametrize("v,a", CONFIGS)
def test_parcours_matiere(cfg, ligne, v, a):
    """Le tracé part de la réception, finit dans le camion à quai et ne s'interrompt pas."""
    import numpy as np
    l = [np.array(x, float) for x in ligne.parcours(v, a)]
    assert l[0][0][0] < 0, "le départ est à l'extérieur, côté réception"
    camion = next(p for p in ligne.poses if p.m.ident == "exterieur")
    b = next(q for q in camion.m.pieces if q.nom == "Semi-remorque, plancher").forme.BoundingBox()
    x, y, z = max((x[-1] for x in l), key=lambda t: t[0])
    assert b.xmin < x < b.xmax and b.ymin < y < b.ymax and 0 < z < 2690, "l'arrivée est dans le camion"

    def distance(p, a, b):
        t = np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1), 0, 1)
        return np.linalg.norm(p - a - t * (b - a))
    for i, x in enumerate(l[1:], 1):
        assert min(distance(x[0], a, b) for y in l[:i] for a, b in zip(y, y[1:])) < 100, f"interruption en {x[0]}"


def test_reperes(ligne):
    r = list(ligne.reperes.values())
    assert len(r) == len(set(r)) and set(ligne.reperes) == {p.m.ident for p in ligne.poses} - {"hall", "exterieur"}


def test_cotes_du_plan(cfg, ligne):
    h = cfg["hall"]
    for c in ligne.cotes:
        assert c["bornes"] == sorted(c["bornes"]) and c["bornes"][0] == 0 and c["bornes"][-1] == h["longueur" if c["axe"] == "x" else "largeur"], c


@pytest.mark.parametrize("changement", [
    {"produit": {"diametre_bille_mm": 8}}, {"capacite": {"nominale_t_h": 4}}, {"hall": {"longueur": 60000, "hauteur": 11000}},
    {"essai": {"densite_vrac_kg_l": 0.40}}, {"essai": {"humidite_billes_mouillees": 0.35}}, {"formation": {"assiettes": {"tambour_arrondisseur": True}}},
])
def test_parametrique(cfg, changement):
    """Le modèle se reconstruit quand on change la configuration."""
    import copy
    from assembly import Ligne
    c = copy.deepcopy(cfg)
    for k, v in changement.items():
        for q, x in v.items():
            c[k][q].update(x) if isinstance(x, dict) else c[k].update({q: x})
    l = Ligne(c)
    assert not [x for x in controle.allees(l, None, None) if x[0] < 0]
