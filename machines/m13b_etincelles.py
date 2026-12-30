"""13b. Détection d'étincelles et extinction automatique, sur les convoyeurs et à l'entrée du filtre à manches."""
import math
from common.forme import AXES, Machine


def _tete(m, x, y, z, face, nom="Détecteur d'étincelles", coul="sombre"):
    """Boîtier de 110 mm fixé sur une paroi dont la normale est face."""
    d = AXES[face]
    m.cyl("Embase", (x, y, z), face, 48, 45, "acier")
    a = (x + d.x * 45, y + d.y * 45, z + d.z * 45)
    m.cyl(nom, a, face, 58, 105, coul)
    m.cyl("Presse-étoupe", (a[0] + d.x * 105, a[1] + d.y * 105, a[2] + d.z * 105), face, 16, 45, "noir")


def detection(cfg, d, points, filtre, y_mur, x_groupe):
    """points : [(nom, x, y de la paroi avant, z détection, z extinction)]. filtre : (x, z, rayon, y détection, y extinction)."""
    c, v = cfg["etincelles"], cfg["aspiration"]["vitesse_conduits_m_s"]
    x, z, R, y0, y1 = filtre
    dist = abs(y1 - y0) / 1000
    m = Machine("detection_etincelles", "Détection d'étincelles et extinction", 13, role="Repère une étincelle et injecte de l'eau avant qu'elle n'atteigne la machine suivante",
                masse_kg=260, kw=0.5, origine="Europe", prix_keur=(35, 80),
                specs={"Points protégés": f"{len(points) + 1} : {len(points)} convoyeurs et l'entrée du filtre", "Convoyeurs": ", ".join(p[0] for p in points),
                       "Entrée du filtre": f"{dist:.1f} m entre détection et injection, soit {dist / v * 1000:.0f} ms à {v} m/s",
                       "Temps de réaction admis": f"{c['temps_reaction_s'] * 1000:.0f} ms (hypothèse)", "Action": "injection d'eau, alarme, arrêt du convoyeur",
                       "À faire": "étude et réglage par un spécialiste"})
    m.distance_filtre_m = dist
    zc, r = cfg["hall"]["hauteur"] - 600, 17
    xs = [p[1] for p in points] + [x]
    m.tube("Collecteur d'eau", (min(xs) - 90, y_mur, zc), (max(max(xs), x_groupe) + 90, y_mur, zc), 24, "gris")
    m.tube("Colonne du groupe d'extinction", (x_groupe, y_mur, 1500), (x_groupe, y_mur, zc), 24, "gris")
    for nom, px, py, z0, z1 in points:
        _tete(m, px - 90, py, z0, "-y")
        _tete(m, px + 90, py, z0, "-y")
        _tete(m, px, py, z1, "-y", "Buse d'extinction", "capot")
        q = py - 250
        m.conduit("Branche d'eau", [(px + 200, y_mur, zc), (px + 200, q, zc), (px + 200, q, z1), (px, q, z1), (px, py - 150, z1)], r, "gris")
        m.boite("Électrovanne", px + 150, px + 250, q - 50, q + 50, z1 + 250, z1 + 400, "gris")
    for f, s in (("x", 1), ("-x", -1)):
        _tete(m, x + s * R, y0, z, f)
        _tete(m, x + s * R, y1, z, f, "Buse d'extinction", "capot")
    m.conduit("Branche d'eau", [(x + R + 170, y_mur, zc), (x + R + 170, y1, zc), (x + R + 170, y1, z)], r, "gris")
    m.conduit("Branche d'eau", [(x - R - 170, y_mur, zc), (x - R - 170, y1, zc), (x - R - 170, y1, z)], r, "gris")
    m.tube("Collecteur d'eau", (x - R - 170, y_mur, zc), (x + R + 170, y_mur, zc), 24, "gris")
    return m


def groupe(cfg, d):
    """Réserve d'eau, surpresseur et centrale. Origine : bord gauche, mur arrière à y = 0, machine vers -y."""
    c = cfg["etincelles"]
    m = Machine("groupe_extinction", "Groupe d'extinction et centrale", 13, role="Garde l'eau sous pression et commande les buses d'extinction", masse_kg=480, kw=5.5, kw_absorbe=0.4, origine="Europe",
                prix_keur=(15, 35), specs={"Réserve d'eau": f"{c['reserve_eau_l']} L", "Surpresseur": "5,5 kW, sous pression en permanence", "Centrale": "sur batterie de secours, reliée à l'arrêt général"})
    r = 450
    h = c["reserve_eau_l"] * 1e6 / (math.pi * r * r)
    m.boite("Socle", 0, 2300, -1000, -60, 0, 80, "beton")
    m.cyl("Réserve d'eau", (520, -530, 80), "z", r, h, "gris")
    m.cyl("Couvercle de réserve", (520, -530, 80 + h), "z", r, 90, "gris", r2=r * .55)
    m.boite("Châssis de surpresseur", 1080, 1600, -860, -200, 80, 200, "chassis")
    m.cyl("Pompe", (1340, -650, 200), "z", 110, 420, "inox")
    m.moteur((1340, -650, 620), "z", 5.5, "Moteur de pompe")
    m.cyl("Ballon de pression", (1340, -330, 200), "z", 130, 620, "capot")
    m.conduit("Tuyau d'aspiration", [(960, -530, 260), (1340, -530, 260), (1340, -560, 260)], 32, "acier")
    m.conduit("Tuyau de refoulement", [(1340, -330, 820), (1340, -330, 1420), (1340, -130, 1420), (1340, -130, 1520)], 28, "acier")
    m.boite("Centrale de détection", 1720, 2260, -330, -90, 80, 1900, "blanc")
    m.boite("Écran", 1820, 2160, -342, -330, 1350, 1600, "sombre")
    m.aru(1990, -390, 1050, poteau=False)
    m.ports["eau"] = (1340, -130, 1500)
    return m
