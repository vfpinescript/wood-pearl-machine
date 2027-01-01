"""fiche_achat.md : besoins par machine, pour la recherche de fournisseurs. Tout est calculé."""
from common import bilan
from common.bilan_ligne import avec_humidite


def rediger(cfg, ligne):
    from calculs import de, fr, tableau_essai, tableau_limites, budget
    d, c, e, q, E = ligne.d, cfg["capacite"], cfg["emballage"], cfg["cadences"], cfg["essai"]
    P, X, x, n = c["mecanique_t_h"], c["auxiliaires_t_h"], d["x"], d["n"]
    hum = bilan.matiere(avec_humidite(cfg, E["humidite_probable"]), c["nominale_t_h"], "g")
    poses = {}
    for p in ligne.presents("g", "silos"):
        poses.setdefault(p.m.ident, []).append(p)
    a, s = cfg["formation"]["assiettes"], cfg["secheur"]
    vol = x["sortie_formation"] * 1000 / d["dens_mouillee_kg_m3"]
    L = ["# Wood Pearl : fiche de recherche de machines", "", "Fichier généré par `python build.py`.", "", "## Demande à Claude chat", "",
         "> Voici les besoins d'une ligne de litière pour chat en billes de farine de bois, formées par croissance sur assiettes. Pour chaque machine, trouve en ligne 2 ou 3 modèles réels de fabricants différents (Europe et Chine). Donne : fabricant, modèle exact, débit annoncé, dimensions, puissance, prix si publié, lien vers la fiche technique.",
         "> Règles :", "> 1. **Compare les débits en m³/h**, pas seulement en t/h : les billes sont très légères. Un débit donné pour des engrais ne vaut pas pour du bois.", "> 2. Signale toute machine donnée pour un autre produit que le bois.", "> 3. N'invente rien : écris « non publié » si une donnée manque.",
         "> 4. Commence par les assiettes, puis par le sécheur : ce sont les deux points les plus incertains. Cherche un fabricant d'assiettes qui fait des **essais sur la farine du client**.", "> 5. Vérifie la version ATEX (poussières de bois fines) là où c'est indiqué.", "",
         "## Matière et produit", "", f"- Farine de bois : {cfg['farine']['humidite'] * 100:g} % d'humidité, {cfg['farine']['densite_kg_m3']} kg/m³, à broyer à {E['finesse_broyage_um']:g} µm en moyenne.",
         f"- Billes mouillées : {E['humidite_billes_mouillees'] * 100:g} % d'humidité, environ {fr(d['dens_mouillee_kg_m3'], 0)} kg/m³ en vrac, fragiles et collantes.", f"- **Demander aussi un prix pour des billes à {E['humidite_probable'] * 100:.0f} % d'humidité**, le cas le plus probable. À {c['nominale_t_h']:g} t/h de produit : {fr(hum['eau_evaporee'] * 1000, 0)} kg/h d'eau à évaporer, {fr(hum['entree_secheur'], 1)} t/h à l'entrée du sécheur et {fr(hum['sortie_formation'], 1)} t/h à la sortie des assiettes.", f"- Billes finies : {fr(cfg['produit']['diametre_bille_mm'], 1)} mm, {cfg['produit']['humidite_sortie_secheur'] * 100:g} % d'humidité à la sortie du sécheur, {fr(E['densite_vrac_kg_l'], 2)} kg/L.",
         f"- Débit de produit fini : {c['nominale_t_h']:g} t/h nominal, **{P:g} t/h à garantir**, {X:g} t/h pour le mélangeur, le refroidisseur et l'enrobeuse.", f"- Boîte de {e['boite']['volume_l']:g} L ({e['boite']['longueur']} × {e['boite']['largeur']} × {e['boite']['hauteur']} mm), caisse de {e['boites_par_colis']}, palette de {e['palette']['colis']} caisses.", "",
         "## Machines", "", "Dimensions du modèle 3D en mètres, longueur × largeur × hauteur, accès et armoires compris. Ce sont des cibles, pas des cotes obligatoires.", "",
         "| Rep. | Machine | Qté | Débit à garantir | Caractéristiques visées | Dimensions | Puissance | ATEX |", "|---|---|---:|---|---|---|---:|---|"]
    lignes = [
        ("broyeur", f"{fr(d['a']['farine'], 1)} t/h avec une seule machine", f"EcoPulser Twin ; **demander un essai** : {E['finesse_broyage_um']:g} µm en moyenne sur farine à {cfg['farine']['humidite'] * 100:g} % d'humidité, énergie, débit d'air, version ATEX", "oui"),
        ("melangeur", f"{fr(x['melange'], 1)} t/h", f"continu, double arbre ; {fr(x['eau_melangeur'] * 1000, 0)} L/h d'eau et de liant ; humidité mesurée en ligne", "oui"),
        ("station_liant", f"{fr(x['solution'] * 1000, 0)} L/h", f"solution {de(E['liant'])} à {x['concentration'] * 100:.0f} % ; cuisson à 95 °C, maintien à 60 °C", "non"),
        ("assiette", f"{E['capacite_assiette_t_h']:g} t/h chacune, tout-venant".replace(".", ","), f"Ø {fr(a['diametre'] / 1000, 1)} m, rebord {a['rebord']} mm, 45 à 55°, vitesse variable, alimentation pesée, racleurs, rampes d'eau et de liant", "à étudier"),
        ("crible", f"{fr(x['sortie_formation'], 1)} t/h, soit {fr(vol, 0)} m³/h", "deux grilles autonettoyantes ; broyeur de recyclage à rouleaux dentés", "à étudier"),
        ("secheur", f"{fr(d['a']['entree_secheur'], 1)} t/h entrants, {fr(d['a']['eau_evaporee'] * 1000, 0)} kg/h d'eau", f"{fr(d['secheur_surface'], 0)} m² sur {s['nombre_etages']} étages ; croûtage à {s['temperature_croutage']} °C en couche de {s['couche_croutage_mm']} mm, puis {cfg['cogeneration']['temperature_air']} °C", "oui"),
        ("centrale_air", f"{fr(d['secheur_air'], 0)} m³/h", f"recirculation de {s['part_recirculee'] * 100:.0f} %, échangeur à {s['efficacite_echangeur'] * 100:.0f} % ; **moins de 1 kWh par kg d'eau**", "à étudier"),
        ("chaudiere", f"{fr(d['chaudiere_kw'] / 1000, 2)} MW utiles", f"eau à 105 °C ; chutes de bois à 30 % d'humidité, {fr(d['bois_t_h'], 2)} t/h ; prévoir un modèle jusqu'à {fr(d['reserve_kw'] / 1000, 0)} MW", "non"),
        ("silo_bois", f"{d['silo_bois_m3']} m³", "fond racleur, sprinkler, coupe-feu", "à étudier"),
        ("refroidisseur", f"{fr(x['sortie_secheur'], 1)} t/h, soit {fr(d['m3_h'], 0)} m³/h", f"plaques verticales à eau, {fr(d['echangeur']['surface_m2'], 0)} m², de {cfg['refroidisseur']['temperature_entree']} à {cfg['refroidisseur']['temperature_sortie']} °C ; eau rendue à {cfg['refroidisseur']['eau_sortie']} °C ; air sec contre la condensation", "oui"),
        ("tamis", f"{cfg['tamis']['capacite_t_h']:g} t/h, soit {fr(cfg['tamis']['capacite_t_h'] / E['densite_vrac_kg_l'], 0)} m³/h", "deux grilles, 9 et 6 mm", "oui"),
        ("enrobeuse", f"{X:g} t/h, soit {fr(d['m3_h'], 0)} m³/h".replace(".", ","), f"tambour de {fr(d['enrobeuse_m3'], 1)} m³ ; guar {fr(x['guar'] * 1000, 0)} kg/h, zéolite {fr(x['zeolite'] * 1000, 0)} kg/h, {fr(x['brumisation'] * 1000, 0)} L/h d'eau", "oui"),
        ("big_bags", "deux stations", "sacs de 500 et 1 000 kg, transfert par aspiration", "oui"),
        ("formeuse", f"{q['formeuse_boites_min']} boîtes/min chacune", "boîte américaine, fond collé", "non"),
        ("remplissage", f"**{q['doseuse_boites_min']} boîtes/min chacune**", f"dose de {e['boite']['volume_l']:g} L au volume, pesée de contrôle, tassement, fermeuse", "selon zonage"),
        ("regroupeuse", f"{q['regroupeuse_colis_h']} caisses/h chacune", f"trois boîtes dans une caisse de {e['colis']['longueur']} × {e['colis']['largeur']} × {e['colis']['hauteur']} mm, {fr(e['colis']['masse_kg'], 1)} kg, caisse livrée à plat, rabats collés", "non"),
        ("palettiseur", f"{q['palettiseur_colis_h']} caisses/h chacun", f"{e['palette']['colis_par_couche']} caisses × {e['palette']['couches']} couches, {fr(e['palette']['hauteur_chargee'] / 1000, 2)} m de haut", "non"),
        ("banderoleuse", f"{q['banderoleuse_palettes_h']} palettes/h chacune", f"palette légère, {fr(e['palette']['masse_kg'] + e['palette']['tare_kg'], 0)} kg", "non"),
        ("stockage_palettes", f"{fr(d['a']['palettes_h'], 1)} palettes/h, en entrée et en sortie", f"transstockeur, {d['stockage']['places']} places, palettes de {fr(e['palette']['hauteur_chargee'] / 1000, 2)} m et {fr(e['palette']['masse_kg'] + e['palette']['tare_kg'], 0)} kg ; logiciel de gestion compris", "non"),
        ("chargeur", f"{bilan.palettes_par_camion(cfg)} palettes en {cfg['stockage_auto']['chargement_min']} min environ", "remorque standard non modifiée, palettes Europe, petit côté en avant", "non"),
        ("filtre", f"{fr(d['aspiration_m3_h'], 0)} m³/h", f"{fr(d['filtre_m2'], 0)} m² de manches, évents", "oui"),
        ("detection_etincelles", "6 points", f"réaction en {fr(cfg['etincelles']['temps_reaction_s'], 1)} s au plus, conduit à {cfg['aspiration']['vitesse_conduits_m_s']} m/s", "oui")]
    for i, deb, car, atex in lignes:
        p = poses[i]
        b = p[0].m.emprise()
        dim = " × ".join(fr((b[k + 1] - b[k]) / 1000, 2) for k in (0, 2, 4)) if i != "detection_etincelles" else "–"
        kw = p[0].m.fiche["kw"]
        L.append(f"| {ligne.reperes[i]} | {p[0].m.nom} | {len(p)} | {deb} | {car} | {dim} | {fr(kw, 0) + ' kW' if kw else '–'} | {atex} |")
    L += ["", "Silos de farine : 2 × {} m³, Ø {} m, plus un silo tampon de {} m³. Vis, élévateurs et bandes : longueurs dans `bom.csv`.".format(fr(d["amont_m3"] / 2, 0), fr(cfg["stockage_amont"]["diametre"] / 1000, 1), cfg["silo_tampon"]["volume_m3"]), "",
          "Prix estimé de toutes les machines : {} à {} M€, sans devis.".format(*(fr(v / 1000, 1) for v in budget(ligne, "g"))), "", "## Ce qui limite la ligne", "", *tableau_limites(cfg, d), "",
          "## À confirmer par l'essai sur assiette", "", *tableau_essai(cfg), "", "**Rien ne doit être acheté avant cet essai.** Il faut aussi confirmer la puissance réelle de la cogénération, le permis de la chaudière et l'étude ATEX pour une poussière fine.", "",
          "Étude de concept, non certifiée. Débits, dimensions et puissances sont des estimations, pas des données de fabricant.", ""]
    return "\n".join(L)
