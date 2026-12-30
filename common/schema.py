"""Schéma du procédé (process_flow.svg), avec les débits calculés."""
from xml.sax.saxutils import escape
from common import bilan


def svg(cfg):
    p = cfg["capacite"]["nominale_t_h"]
    a, b, g3 = (bilan.matiere(cfg, p, v) for v in "abc")
    sa, sb, sc = (bilan.sechage(cfg, x) for x in (a, b, g3))
    d = bilan.dimensionner(cfg)
    n = lambda v, k=1: f"{v:.{k}f}".replace(".", ",")
    W, H = 1500, 1000
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="IBM Plex Sans, Helvetica Neue, Helvetica, Arial, sans-serif">',
         "<title>Schéma du procédé Wood Pearl</title>",
         '<defs><marker id="f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#17181a"/></marker>'
         '<marker id="g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#33536f"/></marker></defs>',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<text x="40" y="52" font-size="28" font-weight="700" fill="#17181a">Ligne Wood Pearl : schéma du procédé à {p:g} t/h</text>',
         '<text x="40" y="80" font-size="16" fill="#5d6064">Débits calculés depuis config.yaml. Flux principal en noir, recyclages, chaleur et appoints en bleu tireté.</text>']
    bw, bh = 168, 104

    def bloc(x, y, e, t, l2, l3="", w=bw):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{bh}" fill="#fff" stroke="#41464b" stroke-width="1.5"/><rect x="{x}" y="{y}" width="{w}" height="34" fill="#41464b"/>'
                 f'<text x="{x + 10}" y="{y + 23}" font-size="15" font-weight="600" fill="#fff">{e}. {escape(t)}</text>'
                 f'<text x="{x + 10}" y="{y + 60}" font-size="14" fill="#17181a">{escape(l2)}</text><text x="{x + 10}" y="{y + 84}" font-size="14" fill="#17181a">{escape(l3)}</text>')

    def fl(d_, t="", x=0, y=0, c="f", anc="middle"):
        k = "#17181a" if c == "f" else "#33536f"
        o.append(f'<path d="{d_}" fill="none" stroke="{k}" stroke-width="1.6"{" stroke-dasharray='7 4'" if c == "g" else ""} marker-end="url(#{c})"/>')
        if t:
            o.append(f'<text x="{x}" y="{y}" font-size="13.5" fill="{k}" text-anchor="{anc}">{escape(t)}</text>')
    y1, y2, pas = 190, 560, 240
    X = [40 + i * pas for i in range(6)]
    am = cfg["stockage_amont"]
    bloc(X[0], y1, 1, "Stockage", f"Amont {d['amont_m3']:.0f} m³, {am['autonomie_h']} h", f"Tampon {cfg['silo_tampon']['volume_m3']} m³")
    bloc(X[1], y1, 2, "Broyage", f"{d['nb_broyeurs']} broyeurs + {cfg['broyeur']['secours']} secours", f"{cfg['broyeur']['capacite_t_h']:g} t/h chacun")
    bloc(X[2], y1, 3, "Mélange", f"{n(a['melange'])} t/h", "eau : variante b")
    bloc(X[3], y1, 4, "Formation", "rouleaux, extrusion", "ou granulation")
    bloc(X[4], y1, 5, "Séchage", f"a : {n(sa['kw'] / 1000, 2)}, c : {n(sc['kw'] / 1000, 2)} MW", f"b : {n(sb['kw'] / 1000, 2)} MW")
    bloc(X[5], y1, 6, "Refroidissement", "à contre-courant", f"{n(a['sortie_secheur'])} t/h")
    bloc(X[0], y2, 7, "Tamisage", f"{n(a['sortie_secheur'])} t/h entrants", f"{n(a['billes'])} t/h conformes")
    bloc(X[1], y2, 8, "Enrobage", f"guar {a['guar'] * 1000:.0f} kg/h", f"zéolite {a['zeolite'] * 1000:.0f} kg/h")
    bloc(X[2], y2, 9, "Boîtes", f"{n(a['boites_min'])} boîtes/min", f"{cfg['emballage']['boite']['masse_kg']:g} kg chacune")
    bloc(X[3], y2, 10, "Colis", f"{a['colis_h']:.0f} colis/h", f"{cfg['emballage']['boites_par_colis']} boîtes, {cfg['emballage']['colis']['masse_kg']:g} kg")
    bloc(X[4], y2, 11, "Palettes", f"{n(a['palettes_h'])} palettes/h", f"{cfg['emballage']['palette']['masse_kg']} kg chacune")
    bloc(X[5], y2, 14, "Quai", "rayonnages", "2 quais")
    ym1, ym2 = y1 + bh / 2, y2 + bh / 2
    for i in range(5):
        fl(f"M{X[i] + bw} {ym1}H{X[i + 1] - 3}")
        fl(f"M{X[i] + bw} {ym2}H{X[i + 1] - 3}")
    T = lambda i, y, t: o.append(f'<text x="{X[i] + bw + 36}" y="{y - 10}" font-size="13" text-anchor="middle" fill="#17181a">{t}</text>')
    T(0, ym1, n(a["farine"]) + " t/h"), T(1, ym1, n(a["farine"]) + " t/h"), T(2, ym1, n(a["formation"]) + " t/h"), T(3, ym1, n(a["entree_secheur"]) + " t/h"), T(4, ym1, n(a["sortie_secheur"]) + " t/h")
    T(0, ym2, n(a["billes"]) + " t/h"), T(1, ym2, n(p) + " t/h")
    x5 = X[5] + bw / 2
    fl(f"M{x5} {y1 + bh}V440H{X[0] + bw / 2}V{y2 - 3}", "Bande de transfert en hauteur vers la rangée avant", (X[0] + x5) / 2 + 200, 430)
    fl(f"M{X[0] - 0 + 40} {y2}V400H{X[2] + 50}V{y1 + bh + 3}", f"fines recyclées {a['fines'] * 1000:.0f} kg/h", X[1] + bw / 2, 390, "g")
    fl(f"M{X[3] + bw / 2} {y1 + bh}V345H{X[2] + 120}V{y1 + bh + 3}", f"bavures {a['bavures'] * 1000:.0f} kg/h (a)", X[3] + bw / 2 + 8, 340, "g", "start")
    fl(f"M{X[4] + 60} 130V{y1 - 3}", f"air chaud {cfg['cogeneration']['temperature_air']} °C de la cogénération", X[4] + 60, 122, "g")
    fl(f"M{X[4] + 130} {y1}V148H{X[4] + 220}", f"eau évaporée {n(a['eau_evaporee'], 2)} t/h (a), {n(b['eau_evaporee'], 2)} t/h (b)", X[4] + 228, 153, "f", "start")
    o[-1] = o[-1].replace(f'x="{X[4] + 228}" y="153"', f'x="{W - 20}" y="{y1 - 14}"').replace('text-anchor="start"', 'text-anchor="end"')
    fl(f"M{X[2] + bw / 2} 140V{y1 - 3}", f"eau : 0 (a), {n(b['eau_ajoutee'])} t/h (b)", X[2] + bw / 2, 132)
    fl(f"M{X[1] + bw / 2 + 40} 500V{y2 - 3}", f"brume d'eau {a['brumisation'] * 1000:.0f} kg/h", X[1] + bw / 2 + 40, 492, "g")
    y3 = 740
    g, c = d["big_bags"], d["cartons"]
    bloc(X[1], y3, 8, "Big bags", f"guar : {n(g['guar_h'])} h par sac", f"zéolite : {n(g['zeolite_h'])} h")
    bloc(X[2], y3, 9, "Formeuse", "boîtes livrées à plat", f"réserve de {c['autonomie_h']:.0f} h")
    bloc(X[3], y3, 15, "Laboratoire", "humidité, diamètre,", "masse volumique")
    fl(f"M{X[1] + bw / 2} {y3}V{y2 + bh + 3}", "aspiration", X[1] + bw / 2 + 10, 708, "g", "start")
    fl(f"M{X[2] + bw / 2} {y3}V{y2 + bh + 3}", "boîtes vides", X[2] + bw / 2 + 10, 708, "g", "start")
    fl(f"M{X[3] - 36} {ym2}V{y3 + bh / 2}H{X[3] - 3}", "", 0, 0, "g")
    air = f"{d['aspiration_m3_h']:,}".replace(",", " ")
    o.append(f'<rect x="40" y="876" width="{W - 80}" height="62" fill="#f1f2f3" stroke="#c9ccce"/><text font-size="15" fill="#17181a"><tspan x="58" y="901" font-weight="600">13. Aspiration centrale</tspan> sur toutes les machines poussiéreuses : {air} m³/h vers un filtre à manches extérieur de {d["filtre_m2"]:.0f} m², avec évents d\'explosion.'
             f'<tspan x="58" y="925" font-weight="600">13. Détection d\'étincelles</tspan> et extinction automatique à l\'eau sur les convoyeurs et à l\'entrée du filtre.</text>')
    x = {v: n(bilan.maximum(cfg, d, v)[0]) for v in "abc"}
    o.append(f'<text x="40" y="962" font-size="15" fill="#17181a"><tspan font-weight="600">Débit maximal calculé :</tspan> variante a {x["a"]} t/h (à prouver par un essai), variante b {x["b"]} t/h (chaleur et sécheur), variante c {x["c"]} t/h (farine trop humide pour granuler à plein débit).</text>')
    o.append('<text x="40" y="986" font-size="14" fill="#5d6064">Étude de concept, non certifiée pour la fabrication.</text></svg>')
    return "\n".join(o)
