"""Vérifications d'ingénierie : aucune machine dessinée ne doit être trop petite pour son débit."""
from common import verif


def test_aucun_echec(ligne):
    mauvais = [(x[1], round(x[2], 1), x[5], round(x[3], 1)) for x in verif.verifier(ligne) if not verif.ok(x)]
    assert not mauvais, mauvais


def test_tous_les_convoyeurs(ligne):
    """Chaque élévateur a une capacité calculée, et aucun débit ne vise une machine disparue."""
    idents = {p.m.ident for p in ligne.poses}
    q = verif.debits(ligne.d)
    assert set(q) <= idents
    assert not [p.m.ident for p in ligne.poses if hasattr(p.m, "elev") and p.m.ident not in q and p.variante != "p"]


def test_la_verification_peut_echouer(ligne):
    """Une gaine volontairement trop petite est bien refusée."""
    import copy
    l = copy.copy(ligne)
    l.d = {**ligne.d, "gaines": {**ligne.d["gaines"], "larg": 500}}
    assert any(not verif.ok(x) and "air chaud" in x[1] for x in verif.verifier(l))


def test_pieces_nommees(ligne):
    """Le modèle détaillé garde sa visserie, et rien n'est dessiné hors du format compact sans nom."""
    n = sum(len(p.m.pieces) for p in ligne.poses)
    vis = sum(q.nom.startswith("Vis M") for p in ligne.poses for q in p.m.pieces)
    assert n > 60000 and vis > 12000
    assert all(q.nom for p in ligne.poses for q in p.m.pieces)
