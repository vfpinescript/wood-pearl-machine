"""Les fichiers exportés existent, s'ouvrent et ont les bonnes dimensions. Lancer build.py avant."""
import json
import os
import struct
import pytest
from common.config import RACINE

EXP = os.path.join(RACINE, "exports")


def lire_glb(chemin):
    b = open(chemin, "rb").read()
    assert b[:4] == b"glTF" and struct.unpack("<I", b[8:12])[0] == len(b)
    return json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])


def test_fichiers_presents(ligne):
    for i in {p.m.ident for p in ligne.poses} | {"ligne_complete", "detail_moule"}:
        for e in ("step", "stl", "glb"):
            f = os.path.join(EXP, e, f"{i}.{e}")
            assert os.path.exists(f) and os.path.getsize(f) > 500, f
    for f in ("essai.yaml", "bom.csv", "calculs.md", "SOMMAIRE.md", "fiche_achat.md", "process_flow.svg", "viewer/index.html"):
        assert os.path.exists(os.path.join(RACINE, f)), f


def test_nomenclature(ligne):
    lignes = open(os.path.join(RACINE, "bom.csv"), encoding="utf-8-sig").read().splitlines()
    assert {l.split(";")[0] for l in lignes[1:]} == set(ligne.reperes.values())


def test_glb_en_metres(ligne):
    for p in {q.m.ident: q for q in ligne.poses}.values():
        js = lire_glb(os.path.join(EXP, "glb", p.m.ident + ".glb"))
        a = [js["accessors"][m["primitives"][0]["attributes"]["POSITION"]] for m in js["meshes"] if m["name"] == "corps"]
        if a and p.m.ident != "exterieur":
            e = p.m.emprise()
            assert min(x["min"][0] for x in a) * 1000 == pytest.approx(e[0], abs=1)
            assert max(x["max"][1] for x in a) * 1000 == pytest.approx(e[5], abs=1)


@pytest.mark.parametrize("ident", ["presse", "assiette", "chaudiere", "secheur", "palettiseur"])
def test_step_relu(ligne, ident):
    import cadquery as cq
    m = next(p.m for p in ligne.poses if p.m.ident == ident)
    s = cq.importers.importStep(os.path.join(EXP, "step", ident + ".step"))
    pieces = [q for q in m.pieces if q.calque != "menu"]      # le petit matériel n'est pas dans le STEP
    assert len(pieces) < len(m.pieces) and len(s.solids().vals()) >= len(pieces)
    v0 = sum(q.forme.Volume() for q in pieces)
    assert sum(x.Volume() for x in s.solids().vals()) == pytest.approx(v0, rel=1e-3)


def test_page_legere():
    """La page reste bien sous 16 Mo, et contient le mode suivi."""
    f = os.path.join(RACINE, "viewer", "index.html")
    assert os.path.getsize(f) < 8e6
    assert 'id="suivre"' in open(f, encoding="utf-8").read()
