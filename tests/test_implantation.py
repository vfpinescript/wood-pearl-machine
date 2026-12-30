"""Aucune machine n'en chevauche une autre, et les allées sont respectées, dans les six configurations."""
import pytest
from common import controle

CONFIGS = [(v, a) for v in "abc" for a in ("silos", "liaison_directe")]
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
    dehors = {"fosse_reception", "stockage_amont", "liaison_pellets", "silo_tampon", "filtre"}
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
    p = {q.m.ident: q for q in ligne.poses}
    for i in ("magasin_cartons", "formeuse", "big_bags", "transfert_guar", "transfert_zeolite", "detection_etincelles", "groupe_extinction", "laboratoire"):
        assert i in p and i in ligne.reperes, i
    assert p["formeuse"].x < p["remplissage"].x, "la formeuse précède le remplissage"
    assert sum(q.nom == "Big bag" for q in p["big_bags"].m.pieces) == ligne.cfg["big_bags"]["reserve"] + 2
    lab, rem = p["laboratoire"].emprise(), p["remplissage"].emprise()
    assert max(lab[0], rem[0]) < min(lab[1], rem[1]) and rem[2] - lab[3] < 3000, "le laboratoire doit être près du remplissage"


def test_emplacements_reserves(cfg, ligne):
    """Une vraie presse tient dans l'emplacement réservé, sans collision et avec 1 m d'allée."""
    import copy
    from assembly import Pose
    l = copy.copy(ligne)
    l.poses, essais = [], set()
    for p in ligne.poses:
        if p.m.ident.startswith("reserve_"):
            m = copy.copy(p.m.modele)
            m.ident, m.emprise_calculee = "essai_" + p.m.ident, None
            essais.add(m.ident)
            p = Pose(m, p.x, p.y, variante=p.variante, amont=p.amont)
        l.poses.append(p)
    assert essais == {"essai_reserve_presse"}
    for v in "a":
        trop = [x for x in controle.allees(l, v, "silos") if x[0] < cfg["hall"]["allee_mini"] - 0.5]
        assert not trop, trop
        choc = [x for x in controle.collisions(l, v, "silos") if essais & set(x[1:3])]
        assert not choc, choc


def test_broyeur_de_secours(cfg, ligne):
    n = sum(p.m.ident == "broyeur" for p in ligne.poses)
    assert n == ligne.d["nb_broyeurs"] + cfg["broyeur"]["secours"] == 5
    assert {"vis_secours_1", "goul_secours_1"} <= set(ligne.reperes), "le broyeur de secours doit être alimenté"


def test_variante_c(ligne):
    """Presses à granuler et sphéroniseurs présents en c, sans les machines propres aux variantes a et b."""
    ids = [p.m.ident for p in ligne.presents("c", "silos")]
    assert ids.count("granuleuse") == 2 and "spheroniseurs" in ids
    assert not {"presse", "extrudeuse", "reserve_presse", "caniveau_bavures"} & set(ids)
    assert {"z_spheroniseurs", "z_secheur_b", "vis_amenee_b"} <= set(ids)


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
    b = next(q for q in camion.m.pieces if q.nom == "Semi-remorque, caisse").forme.BoundingBox()
    x, y, z = l[-1][-1]
    assert b.xmin < x < b.xmax and b.ymin < y < b.ymax and b.zmin < z < b.zmax, "l'arrivée est dans le camion"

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
    {"produit": {"diametre_bille_mm": 8}}, {"capacite": {"mecanique_t_h": 5}}, {"hall": {"longueur": 44000, "hauteur": 9000}},
    {"silo_tampon": {"volume_m3": 40}}, {"formation": {"variante": "b"}}, {"formation": {"variante": "c"}},
])
def test_parametrique(cfg, changement):
    """Le modèle se reconstruit quand on change la configuration."""
    import copy
    from assembly import Ligne
    c = copy.deepcopy(cfg)
    for k, v in changement.items():
        c[k].update(v)
    l = Ligne(c)
    assert not [x for x in controle.allees(l, None, None) if x[0] < 0]
