"""16. Emplacements réservés, marqués au sol : 3e presse et 5e broyeur. Rien n'y est installé."""
from common.forme import Machine


def reserve(ident, nom, etape, modele, role, specs):
    """Marquage au sol à l'emprise exacte de la machine modele. Même origine que cette machine."""
    x0, x1, y0, y1, _, z1 = modele.emprise()
    m = Machine(ident, nom, etape, role=role, masse_kg=0, kw=0, origine="", prix_keur=(0, 0),
                specs={"État": "emplacement vide, marqué au sol", "Hauteur à garder libre": f"{z1 / 1000:.2f} m", **specs})
    e, h = 80, 4
    for y in (y0, y1 - e):
        n = max(2, round((x1 - x0) / 500))
        for i in range(n):
            a = x0 + (x1 - x0) * i / n
            m.boite("Marquage de réservation", a, a + (x1 - x0) / n * (1 if i == n - 1 else .6), y, y + e, 0, h, "secu")
    for x in (x0, x1 - e):
        n = max(2, round((y1 - y0) / 500))
        for i in range(n):
            a = y0 + (y1 - y0) * i / n
            m.boite("Marquage de réservation", x, x + e, a, a + (y1 - y0) / n * (1 if i == n - 1 else .6), 0, h, "secu")
    m.barre("Marquage de réservation", (x0 + 60, y0 + 60, h / 2), (x1 - 60, y1 - 60, h / 2), 50, h, "secu")
    m.barre("Marquage de réservation", (x0 + 60, y1 - 60, h / 2), (x1 - 60, y0 + 60, h / 2), 50, h, "secu")
    m.dims = [x1 - x0, y1 - y0, z1]
    m.modele = modele
    return m
