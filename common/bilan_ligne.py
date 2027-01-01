"""bilan_ligne.md : humidité, température, débits, eau, chaleur et électricité à chaque étape, à 5 et 7 t/h."""
import copy
from common import bilan

RHO_BROYEE, RHO_MELANGE, RHO_RECYCLAGE = 280, 350, 350      # kg/m³ : étude sur le pin, puis deux hypothèses


def avec_humidite(cfg, w):
    """Copie de la configuration où les billes sortent des assiettes à l'humidité w ; le mélangeur suit, 10 points en dessous."""
    c = copy.deepcopy(cfg)
    c["essai"]["humidite_billes_mouillees"] = w
    c["procede"]["humidite_melange"] = max(cfg["procede"]["humidite_melange"], w - .10)
    return c


def etapes(cfg, P):
    """[(étape, humidité, température, t/h, m³/h)] pour P t/h de produit fini."""
    m, e, hs, hf = bilan.matiere(cfg, P, "g"), cfg["essai"], cfg["produit"]["humidite_sortie_secheur"], cfg["farine"]["humidite"]
    T, w = bilan.temperatures(cfg, m), e["humidite_billes_mouillees"]
    sec = e["densite_vrac_kg_l"] * 1000
    mouille = sec * (1 - hs) / (1 - w)
    far = cfg["farine"]["densite_kg_m3"]
    n = cfg["secheur"]["nombre_etages"]
    apres1 = m["entree_secheur"] - m["eau_evaporee"] / n       # évaporation supposée égale par étage
    v = lambda t, r: t * 1000 / r
    E = [("Réception et silos amont", hf, T["ambiante"], m["farine"], far), ("Silo tampon", hf, T["ambiante"], m["farine"], far), ("Farine broyée", hf, T["broyee"], m["farine"], RHO_BROYEE),
         ("Fines du tamis final, recyclées", hs, T["froide"], m["fines"], sec), ("Grosses billes broyées, recyclées", w, T["crible"], m["grosses"], RHO_RECYCLAGE), ("Sortie du mélangeur", m["humidite_melange"], T["melange"], m["melange"], RHO_MELANGE),
         ("Sortie des assiettes, tout-venant", w, T["assiette"], m["sortie_formation"], mouille), ("Petites billes, retour aux assiettes", w, T["crible"], m["petites"], mouille), ("Bonnes billes, entrée du sécheur", w, T["crible"], m["entree_secheur"], mouille),
         ("Après le premier étage du sécheur", 1 - m["sec_secheur"] / apres1, 40, apres1, sec * apres1 / m["sortie_secheur"]), ("Sortie du sécheur", hs, T["secheur"], m["sortie_secheur"], sec), ("Sortie de l'échangeur à plaques", hs, T["froide"], m["sortie_secheur"], sec),
         ("Après le tamis final", hs, T["froide"], m["billes"], sec), ("Produit enrobé, en boîtes", bilan.humidite_produit(cfg), T["fini"], m["produit"], sec)]
    return [(a, h, t, q, v(q, r)) for a, h, t, q, r in E], m


def besoins(cfg, d, w, P):
    """[(machine, nécessaire, installé, unité, décimales)] pour des billes à l'humidité w."""
    c = avec_humidite(cfg, w)
    m = bilan.matiere(c, P, "g")
    q, x = bilan.sechage(c, m), d["x"]
    a = cfg["formation"]["assiettes"]
    return [("Mélangeur", m["melange"], x["melange"], "t/h", 1), ("Assiettes", m["sortie_formation"], a["nombre"] * cfg["essai"]["capacite_assiette_t_h"], "t/h", 1), ("Eau pulvérisée sur les assiettes", m["eau_assiettes"], x["eau_assiettes"], "t/h", 1),
            ("Crible des billes mouillées", m["sortie_formation"], x["sortie_formation"], "t/h", 1), ("Bande du sécheur", q["surface_m2"], d["secheur_surface"], "m²", 0), ("Air du sécheur", q["air_m3_h"] / 1000, d["secheur_air"] / 1000, "milliers de m³/h", 0),
            ("Chaleur", (q["kw"] + bilan.chaleur_liant(c, m)) / 1000, cfg["cogeneration"]["puissance_mw"] + d["chaudiere_kw"] / 1000, "MW", 1)]


def debit_possible(cfg, d, w):
    """(débit maximal de produit, étape qui limite) pour des billes à l'humidité w, avec les machines dessinées."""
    c = avec_humidite(cfg, w)
    l = [x for x in bilan.limites(c, d, "g") if x[3]]
    return l[0][1], l[0][0]


def rediger(cfg, ligne):
    from calculs import electricite, fr
    d, e = ligne.d, cfg["essai"]
    P, X = cfg["capacite"]["nominale_t_h"], cfg["capacite"]["mecanique_t_h"]
    w0, w1 = e["humidite_billes_mouillees"], e["humidite_probable"]
    (E5, m5), (E7, m7) = etapes(cfg, P), etapes(cfg, X)
    s5, s7 = bilan.sechage(cfg, m5), bilan.sechage(cfg, m7)
    pc = lambda v: f"{v * 100:.0f} %"
    y, qui = debit_possible(cfg, d, w1)
    b5 = {n: (a, b) for n, a, b, *_ in besoins(cfg, d, w1, P)}
    b7 = {n: (a, b) for n, a, b, *_ in besoins(cfg, d, w1, X)}
    L = ["# Bilan de la ligne, étape par étape", "", "Fichier généré par `python build.py` depuis `essai.yaml` et `config.yaml`. Ne pas le modifier à la main.", "",
         "**S** : vient d'une source. **C** : calculé. **H** : hypothèse. Un débit calculé à partir d'hypothèses reste incertain.", ""]
    if y < X - .05:
        L += ["## À savoir avant tout achat", "", f"> **Le sécheur dessiné est probablement trop petit.** La maquette suppose des billes à {pc(w0)} d'humidité à la sortie des assiettes. Les sources sur des matières proches donnent 52 à 58 %.",
              f"> À {pc(w1)}, la ligne dessinée ne ferait que **{fr(y, 1)} t/h**, limitée par : {qui.lower()}.", f"> Pour {P:g} t/h, il faudrait {fr(b5['Bande du sécheur'][0], 0)} m² de bande et {fr(b5['Chaleur'][0], 1)} MW ; pour {X:g} t/h, {fr(b7['Bande du sécheur'][0], 0)} m² et {fr(b7['Chaleur'][0], 1)} MW.",
              f"> Installé aujourd'hui : {fr(d['secheur_surface'], 0)} m² et {fr(b5['Chaleur'][1], 1)} MW. **La maquette n'a pas été changée :** c'est l'essai qui doit trancher.", ""]
    L += [f"## 1. Humidité et température, billes à {pc(w0)}", "", "Mêmes valeurs à 5 et 7 t/h.", "", "| Étape | Humidité | | Température | |", "|---|---:|---|---:|---|"]
    orig = ["H H", "H H", "H C", "H H", "H H", "H C", "H H", "H H", "H H", "C H", "H H", "H H", "H H", "C H"]
    for (a, h, t, *_), o in zip(E5, orig):
        L.append(f"| {a} | {fr(h * 100, 0 if abs(h * 100 - round(h * 100)) < .05 else 1)} % | {o[0]} | {t:.0f} °C | {o[2]} |")
    L += ["", "La température de la farine broyée est un maximum : l'air de l'EcoPulser en emporte une partie. L'humidité après le premier étage suppose la même évaporation à chaque étage.", "",
          "## 2. Débits", "", f"| Étape | {P:g} t/h : t/h | m³/h | {X:g} t/h : t/h | m³/h |", "|---|---:|---:|---:|---:|"]
    L += [f"| {a[0]} | {fr(a[3])} | {fr(a[4], 1)} | {fr(b[3])} | {fr(b[4], 1)} |" for a, b in zip(E5, E7)]
    L += ["", f"Débits **C**. Densités : farine {cfg['farine']['densite_kg_m3']} kg/m³ (H), farine broyée {RHO_BROYEE} kg/m³ (S : 272 à 331 pour du pin broyé), mélange humide {RHO_MELANGE} kg/m³ (H), billes {fr(e['densite_vrac_kg_l'] * 1000, 0)} kg/m³ (S).", "",
          "## 3. Eau ajoutée et évaporée", "", f"| Étape | {P:g} t/h | {X:g} t/h | |", "|---|---:|---:|---|"]
    for a, k, sg in (("Mélangeur : eau et solution de liant", "eau_melangeur", "+"), ("Assiettes : eau et solution pulvérisées", "eau_assiettes", "+"), ("Sécheur : eau évaporée", "eau_evaporee", "−"), ("Enrobeuse : brouillard", "brumisation", "+")):
        L.append(f"| {a} | {sg} {fr(m5[k] * 1000, 0)} L/h | {sg} {fr(m7[k] * 1000, 0)} L/h | C |")
    L += ["", f"La solution de liant, à {pc(m5['concentration'])}, compte pour {fr(m5['solution'] * 1000, 0)} L/h à {P:g} t/h. Elle est comprise dans les deux premières lignes.", "", "## 4. Chaleur", "", f"| | {P:g} t/h | {X:g} t/h | |", "|---|---:|---:|---|"]
    ql5, ql7 = bilan.chaleur_liant(cfg, m5), bilan.chaleur_liant(cfg, m7)
    for a, x, z, u, n in (("Chaleur du séchage", s5["kw"], s7["kw"], "kW", 0), ("Cuisson et eau tiède du liant", ql5, ql7, "kW", 0), ("Reprise aux billes par l'échangeur à plaques", -bilan.chaleur_billes(cfg, m5)[0], -bilan.chaleur_billes(cfg, m7)[0], "kW", 0), ("Fournie par la cogénération", s5["cogen"], s7["cogen"], "kW", 0),
                          ("Fournie par la chaudière", s5["appoint"] + ql5, s7["appoint"] + ql7, "kW", 0), ("Bois brûlé", s5["bois_t_h"] * 1000, s7["bois_t_h"] * 1000, "kg/h", 0), ("Air à travers les bandes", s5["air_m3_h"], s7["air_m3_h"], "m³/h", 0)):
        L.append(f"| {a} | {fr(x, n).replace('-', '− ')} {u} | {fr(z, n).replace('-', '− ')} {u} | C |")
    L += ["", f"{fr(bilan.kwh_par_kg(cfg), 2)} kWh par kg d'eau évaporée, récupération comprise (**H**). Le gain de l'échangeur à plaques est déjà déduit de la chaleur du séchage. Bois brûlé : pour le séchage seulement.", "",
          "## 5. Électricité absorbée", "", f"| Étape | Installée | {P:g} t/h | {X:g} t/h |", "|---|---:|---:|---:|"]
    noms = {1: "Réception et silos", 2: "Broyage", 3: "Mélange et liant", 4: "Assiettes et crible", 5: "Séchage, air et chaudière", 6: "Échangeur à plaques", 7: "Tamis final", 8: "Enrobage et big bags", 9: "Mise en boîtes", 10: "Mise en caisse", 11: "Palettisation et film", 12: "Convoyeurs, vis et élévateurs", 13: "Filtre et sécurité", 14: "Stockage, chargement, air comprimé, salle", 15: "Laboratoire"}
    T = {}
    for p in ligne.presents("g", "silos"):
        f = p.m.fiche
        if f["kw"]:
            t = T.setdefault(p.m.etape, [0.0, 0.0])
            t[0] += f["kw"]
            t[1] += min(f["kw"], f["kw"] * .7 if f["kw_absorbe"] is None else f["kw_absorbe"])
    part = bilan.part_electricite(P / X)
    L += [f"| {noms[k]} | {fr(a, 0)} kW | {fr(b * part, 0)} kW | {fr(b, 0)} kW |" for k, (a, b) in sorted(T.items())]
    ti, ta = (sum(t[i] for t in T.values()) for i in (0, 1))
    L += [f"| **Total** | **{fr(ti, 0)} kW** | **{fr(ta * part, 0)} kW** | **{fr(ta, 0)} kW** |", "", f"Soit {fr(ta * part / P, 0)} kWh par tonne à {P:g} t/h et {fr(ta / X, 0)} à {X:g} t/h. **H** : 70 % de la puissance installée quand elle n'est pas calculée ; 40 % de la consommation est supposée fixe, le reste suit le débit.", "",
          "## 6. Et si les billes sortent plus humides ?", "", "L'eau ajoutée sur les assiettes doit ensuite être évaporée. C'est la valeur qui change le plus la ligne.", "",
          f"| Humidité des billes | Vides remplis d'eau | Eau évaporée à {P:g} t/h | Bande pour {P:g} / {X:g} t/h | Chaleur pour {P:g} / {X:g} t/h | Maximum des machines dessinées |", "|---:|---:|---:|---:|---:|---|"]
    for w in sorted({*cfg["procede"]["humidites_comparees"], w0, w1}):
        a, b = ({n: v for n, v, *_ in besoins(cfg, d, w, p)} for p in (P, X))
        y_, q_ = debit_possible(cfg, d, w)
        g = "**" if w in (w0, w1) else ""
        ev = bilan.matiere(avec_humidite(cfg, w), P, "g")["eau_evaporee"]
        L.append(f"| {g}{pc(w)}{g} | {bilan.saturation(cfg, w) * 100:.0f} % | {fr(ev, 1)} t/h | {fr(a['Bande du sécheur'], 0)} / {fr(b['Bande du sécheur'], 0)} m² | {fr(a['Chaleur'], 1)} / {fr(b['Chaleur'], 1)} MW | {g}{fr(y_, 1)} t/h{g} ({q_.lower()}) |")
    L += ["", f"En gras : l'hypothèse de la maquette ({pc(w0)}) et le cas probable ({pc(w1)}). Tout est **C**, à partir de {e['evaporation_kg_h_m2']:g} kg d'eau par heure et par m² (**H**).", "",
          f"### Machines dessinées, face au cas probable ({pc(w1)})", "", f"| Machine | Nécessaire à {P:g} t/h | Nécessaire à {X:g} t/h | Dessiné | Verdict |", "|---|---:|---:|---:|---|"]
    for (n, a, i, u, k), (_, b, *_) in zip(besoins(cfg, d, w1, P), besoins(cfg, d, w1, X)):
        v = "suffit" if b <= i * 1.001 else f"trop petit au-dessus de {P:g} t/h" if a <= i * 1.001 else f"**trop petit dès {P:g} t/h**"
        L.append(f"| {n} | {fr(a, k)} {u} | {fr(b, k)} {u} | {fr(i, k)} {u} | {v} |")
    (F5, _), (F7, _) = (etapes(avec_humidite(cfg, w1), p) for p in (P, X))
    L += ["", f"### Chaque étape, si les billes sont à {pc(w1)}", "", "Ce qu'il faudrait faire passer dans des machines assez grandes (**C**).", "", f"| Étape | Humidité | {P:g} t/h : t/h | m³/h | {X:g} t/h : t/h | m³/h |", "|---|---:|---:|---:|---:|---:|"]
    L += [f"| {a[0]} | {a[1] * 100:.0f} % | {fr(a[3])} | {fr(a[4], 1)} | {fr(b[3])} | {fr(b[4], 1)} |" for a, b in zip(F5, F7)]
    L += ["", f"La réserve prévue pour une chaudière de {fr(d['reserve_kw'] / 1000, 0)} MW couvrirait la chaleur. Ce qui manque, c'est la bande du sécheur et son air.", "", "### Trois réponses possibles", "",
          f"1. **Garder le sécheur et accepter moins de débit** : environ {fr(y, 1)} t/h à {pc(w1)}.", f"2. **Agrandir le séchage** : environ {fr(b5['Bande du sécheur'][0] / d['secheur_surface'], 1)} fois la surface actuelle pour {P:g} t/h, {fr(b7['Bande du sécheur'][0] / d['secheur_surface'], 1)} fois pour {X:g} t/h. Il faudrait revoir le hall.",
          "3. **Mouiller moins** : farine un peu plus grosse, liant plus concentré, mélange préparé plus sec. Seul l'essai dira si les billes se forment encore.", "",
          "Ne pas commander le sécheur avant la fin de l'essai sur assiette et du test de séchage.", ""]
    return "\n".join(L)
