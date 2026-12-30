#!/bin/bash
# Verifie que CadQuery s'installe et exporte en STEP, STL et GLB.
# Tout reste dans ~/wood_pearl_test (supprimable ensuite).
D="$HOME/wood_pearl_test"
echo "Systeme : $(uname -sm) $(sw_vers -productVersion 2>/dev/null)"
PY=""
for c in python3.12 python3.13 python3.11 python3.14 python3 \
         /opt/homebrew/bin/python3.12 /opt/homebrew/bin/python3.13 /opt/homebrew/bin/python3.14 /usr/local/bin/python3.12 /usr/local/bin/python3.13; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(not (3,11)<=sys.version_info[:2]<=(3,14))' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "ECHEC : il faut Python 3.11 a 3.14. Installe-le avec : brew install python@3.12"; exit 1
fi
echo "Python  : $("$PY" --version)"
mkdir -p "$D" && "$PY" -m venv "$D/venv" || { echo "ECHEC : creation de l'environnement Python"; exit 1; }
echo "Installation de CadQuery (quelques minutes)..."
"$D/venv/bin/python" -m pip install --quiet --only-binary=:all: --disable-pip-version-check "cadquery==2.8.0" pyyaml \
  || { echo "ECHEC : installation de CadQuery"; exit 1; }
cat > "$D/essai.py" <<'P'
import os, struct
import cadquery as cq
d = os.path.dirname(os.path.abspath(__file__))
f = {e: os.path.join(d, "essai." + e) for e in ("step", "stl", "glb")}
for p in f.values():
    if os.path.exists(p): os.remove(p)
corps = cq.Workplane().box(100, 100, 50).edges("|Z").fillet(5).faces(">Z").workplane().hole(30)
asm = cq.Assembly(name="essai").add(corps, name="corps", color=cq.Color(0.8, 0.5, 0.2))
asm.export(f["step"]); asm.export(f["glb"]); cq.exporters.export(corps, f["stl"])
v0 = corps.val().Volume(); v1 = cq.importers.importStep(f["step"]).val().Volume()
assert abs(v0 - v1) / v0 < 1e-4, "volume STEP different"
b = open(f["glb"], "rb").read()
assert b[:4] == b"glTF" and struct.unpack("<I", b[8:12])[0] == len(b), "GLB invalide"
assert os.path.getsize(f["stl"]) > 1000, "STL vide"
print("CadQuery", cq.__version__, "|", ", ".join("%s %d octets" % (k.upper(), os.path.getsize(p)) for k, p in f.items()))
P
"$D/venv/bin/python" "$D/essai.py" && echo "RESULTAT : OK" || { echo "RESULTAT : ECHEC"; exit 1; }
