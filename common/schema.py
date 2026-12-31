"""Schéma du procédé (process_flow.svg), avec les débits calculés."""
from xml.sax.saxutils import escape
from common import bilan


def svg(cfg):
    p = cfg["capacite"]["nominale_t_h"]
    d = bilan.dimensionner(cfg)
    a, E = d["n"], cfg["essai"]
    sa = bilan.sechage(cfg, a)
    n = lambda v, k=1: f"{v:.{k}f}".replace(".", ",")
    W, H = 1500, 1000
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="IBM Plex Sans, Helvetica Neue, Helvetica, Arial, sans-serif">',
         "<title>Schéma du procédé Wood Pearl</title>",
         '<defs><marker id="f" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#17181a"/></marker>'
         '<marker id="g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#33536f"/></marker></defs>',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<text x="40" y="52" font-size="28" font-weight="700" fill="#17181a">Ligne Wood Pearl : schéma du procédé à {p:g} t/h</text>',
         '<text x="40" y="80" font-size="16" fill="#5d6064">Débits calculés depuis essai.yaml et config.yaml. Flux principal en noir, recyclages, chaleur et appoints en bleu tireté.</text>']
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
    bloc(X[1], y1, 2, "Broyage", f"{d['nb_broyeurs_installes']} EcoPulser Twin", f"{E['finesse_broyage_um']:g} µm visés")
    bloc(X[2], y1, 3, "Mélange humide", f"{n(a['melange'])} t/h", f"{a['humidite_melange'] * 100:.0f} % d'humidité")
    bloc(X[3], y1, 4, "Assiettes et crible", f"{cfg['formation']['assiettes']['nombre']} × {n(cfg['formation']['assiettes']['diametre'] / 1000)} m", f"{n(a['sortie_formation'])} t/h au crible")
    bloc(X[4], y1, 5, "Séchage", f"{d['secheur_surface']:.0f} m², {cfg['secheur']['nombre_etages']} étages", f"{n(sa['kw'] / 1000, 2)} MW")
    bloc(X[5], y1, 6, "Refroidissement", "échangeur à plaques", f"{n(a['sortie_secheur'])} t/h")
    bloc(X[0], y2, 7, "Tamis final", f"{n(a['sortie_secheur'])} t/h entrants", f"{n(a['billes'])} t/h conformes")
    bloc(X[1], y2, 8, "Enrobage", f"guar {a['guar'] * 1000:.0f} kg/h", f"zéolite {a['zeolite'] * 1000:.0f} kg/h")
    bloc(X[2], y2, 9, "Boîtes", f"{n(a['boites_min'])} boîtes/min", f"{cfg['emballage']['boite']['volume_l']:g} L, {n(cfg['emballage']['boite']['masse_kg'])} kg")
    bloc(X[3], y2, 10, "Mise en caisse", f"{a['colis_h']:.0f} caisses/h", f"{cfg['emballage']['boites_par_colis']} boîtes, {n(cfg['emballage']['colis']['masse_kg'])} kg")
    bloc(X[4], y2, 11, "Palettes", f"{n(a['palettes_h'])} palettes/h", f"{cfg['emballage']['palette']['colis']} caisses, {cfg['emballage']['palette']['masse_kg']:.0f} kg")
    bloc(X[5], y2, 14, "Stock et quai", f"{d['stockage']['places']} places, automatique", f"{bilan.palettes_par_camion(cfg)} palettes par camion")
    ym1, ym2 = y1 + bh / 2, y2 + bh / 2
    for i in range(5):
        fl(f"M{X[i] + bw} {ym1}H{X[i + 1] - 3}")
        fl(f"M{X[i] + bw} {ym2}H{X[i + 1] - 3}")
    T = lambda i, y, t: o.append(f'<text x="{X[i] + bw + 36}" y="{y - 10}" font-size="13" text-anchor="middle" fill="#17181a">{t}</text>')
    T(0, ym1, n(a["farine"]) + " t/h"), T(1, ym1, n(a["farine"]) + " t/h"), T(2, ym1, n(a["melange"]) + " t/h"), T(3, ym1, n(a["entree_secheur"]) + " t/h"), T(4, ym1, n(a["sortie_secheur"]) + " t/h")
    T(0, ym2, n(a["billes"]) + " t/h"), T(1, ym2, n(p) + " t/h")
    x5 = X[5] + bw / 2
    fl(f"M{x5} {y1 + bh}V452H{X[0] + bw / 2}V{y2 - 3}", "Bande de transfert, au-dessus de l'allée centrale", (X[0] + x5) / 2 + 200, 443)
    fl(f"M{X[0] + 40} {y2}V414H{X[2] + 40}V{y1 + bh + 3}", f"fines sèches {a['fines'] * 1000:.0f} kg/h", X[1] + bw / 2, 405, "g")
    fl(f"M{X[3] + 50} {y1 + bh}V335H{X[2] + 110}V{y1 + bh + 3}", f"grosses billes broyées {n(a['grosses'], 2)} t/h", X[3] + 58, 340, "g", "start")
    fl(f"M{X[3] + bw - 20} {y1 + bh}V372H{X[3] + bw + 40}V{y1 + bh + 26}H{X[3] + bw + 3}", f"petites billes, retour aux assiettes {n(a['petites'], 2)} t/h", X[3] + bw + 48, 376, "g", "start")
    fl(f"M{X[4] + 50} 130V{y1 - 3}", f"cogénération {n(sa['cogen'] / 1000, 2)} MW + chaudière {n(sa['appoint'] / 1000, 2)} MW", X[4] + 20, 122, "g")
    fl(f"M{X[5]} {y1 + 88}H{X[4] + bw + 3}", "", 0, 0, "g")
    o.append(f'<text x="{X[4] + bw + 36}" y="{y1 + 121}" font-size="13" text-anchor="middle" fill="#33536f">eau chaude</text>')
    o.append(f'<text x="{X[4] + bw + 36}" y="{y1 + 138}" font-size="13" text-anchor="middle" fill="#33536f">{bilan.chaleur_billes(cfg, a)[0]:.0f} kW</text>')
    fl(f"M{X[4] + 130} {y1}V156H{X[4] + 220}", f"eau évaporée {n(a['eau_evaporee'], 2)} t/h", W - 20, y1 - 14, "f", "end")
    fl(f"M{X[2] + bw / 2} 140V{y1 - 3}", f"eau et liant {n(a['eau_melangeur'], 2)} t/h", X[2] + bw / 2, 132, "g")
    fl(f"M{X[3] + bw / 2} 140V{y1 - 3}", f"eau et liant {n(a['eau_assiettes'], 2)} t/h", X[3] + bw / 2, 132, "g")
    fl(f"M{X[1] + bw / 2 + 40} 512V{y2 - 3}", f"brume d'eau {a['brumisation'] * 1000:.0f} kg/h", X[1] + bw / 2 + 40, 505, "g")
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
    mx, noms, *_ = bilan.maximum(cfg, d, "g")
    o.append(f'<text x="40" y="962" font-size="15" fill="#17181a"><tspan font-weight="600">Débit maximal calculé :</tspan> {n(mx)} t/h ({", ".join(noms).lower()}). Sans la chaudière : {n(bilan.debit_max_chaleur(cfg, cfg["cogeneration"]["puissance_mw"] * 1000))} t/h. Chaleur : {n(bilan.kwh_par_kg(cfg), 2)} kWh par kg d\'eau. À confirmer par l\'essai sur assiette.</text>')
    o.append('<text x="40" y="986" font-size="14" fill="#5d6064">Étude de concept, non certifiée pour la fabrication.</text></svg>')
    return "\n".join(o)
