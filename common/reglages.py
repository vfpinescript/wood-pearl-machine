"""parametres_machines.yaml : une fiche de réglage par machine. Les valeurs de départ viennent de essai.yaml, config.yaml et des bilans."""
import math
import yaml
from common import bilan
from common.config import LIANTS

S, C, H, F = "source", "calculé", "hypothèse", "fiche ou usage de fabricant"


def fiches(cfg, d):
    """{identifiant: [(réglage, départ, plage, ce qu'on mesure, si trop bas, si trop haut, origine)]}"""
    from calculs import fr
    n, a, e, p, s = d["n"], d["a"], cfg["essai"], cfg["produit"], cfg["secheur"]
    P, X = cfg["capacite"]["nominale_t_h"], cfg["capacite"]["mecanique_t_h"]
    A, b, c, r = cfg["formation"]["assiettes"], cfg["broyeur"], cfg["cadences"], cfg["refroidisseur"]
    nc = bilan.vitesse_critique(A["diametre"] / 1000, A["inclinaison"])
    tr = lambda part: fr(part * nc, 1)
    R, L = bilan.tambour_enrobage(d)
    nt = bilan.vitesse_critique(2 * R / 1000)
    v5, v7 = bilan.bandes(cfg, n), bilan.bandes(cfg, a)
    bx, pal, ech, st = cfg["emballage"]["boite"], cfg["emballage"]["palette"], d["echangeur"], d["stockage"]
    w, w1, hm = (fr(x * 100, 0) for x in (e["humidite_billes_mouillees"], e["humidite_probable"], e["humidite_melange"]))
    dia, s5, s7 = p["diametre_bille_mm"], bilan.sechage(cfg, n), bilan.sechage(cfg, a)
    deux = lambda k, f=1000, k_=0, u="kg/h": f"{fr(n[k] * f, k_)} {u} à {P:g} t/h ; {fr(a[k] * f, k_)} à {X:g} t/h"
    hs = p["humidite_sortie_secheur"] * 100
    interieur = bilan.boite(cfg)["interieur_l"]
    liant = LIANTS[e["liant"]]
    return {
        "fosse_reception": [
            ("Débit d'extraction", "90 m³/h, un camion à l'heure", "60 à 90 m³/h", "temps pour vider un camion", "camions en attente", "bourrage au pied de l'élévateur", H),
            ("Contrôle de chaque livraison", f"humidité de {cfg['farine']['humidite'] * 100:g} %, sans corps étrangers", "18 à 20 %", "humidimètre et tamis, un prélèvement par camion", "farine plus poussiéreuse, plus explosive", "broyage plus difficile, risque d'échauffement en silo", H)],
        "stockage_amont": [
            ("Niveau", "50 à 90 %", "20 à 95 %", "sonde de niveau", "moins d'avance en cas de retard de livraison", "débordement", H),
            ("Température de la farine stockée", "moins de 35 °C", "alarme à 45 °C, arrêt à 60 °C", "sondes dans le silo", "aucun risque", "auto-échauffement, feu : vider et inerter", H),
            ("Temps de séjour", f"{cfg['stockage_amont']['autonomie_h']} h", "3 jours au plus", "premier entré, premier sorti", "peu d'avance", "farine prise en masse, échauffement", H)],
        "silo_tampon": [
            ("Niveau", "60 %", "30 à 85 %", "sonde de niveau ; elle règle la vis d'arrivée", "broyeurs arrêtés faute de farine", "débordement, tassement", H),
            ("Débit d'extraction", f"{fr(n['farine'], 1)} t/h à {P:g} t/h ; {fr(a['farine'], 1)} à {X:g} t/h", f"2 à {b['capacite_t_h']:g} t/h", "pesée en continu", "ligne qui ralentit", "mélangeur et assiettes noyés de farine", C)],
        "broyeur": [
            ("Finesse visée", f"{e['finesse_broyage_um']:g} µm en moyenne, tout sous 500 µm", "100 à 225 µm", "tamisage toutes les heures, puis toutes les 4 h", "énergie, poussière et risque d'explosion en hausse", "billes fragiles et rugueuses", S),
            ("Débit par machine", f"{fr(n['farine'], 1)} t/h, une seule machine en marche", f"2 à {b['capacite_t_h']:g} t/h", "pesée à l'entrée", "énergie par tonne en hausse", "farine plus grosse", F),
            ("Vitesse des rotors", f"{b['vitesse_tr_min']} tr/min".replace("3000", "3 000"), "2 800 à 3 500 tr/min", "finesse et puissance absorbée", "farine trop grosse", "bruit, usure, échauffement", F),
            ("Énergie", f"{fr(e['energie_broyage_kwh_t'], 1)} kWh/t", f"alerte au-dessus de {fr(d['nb_broyeurs_installes'] * d['kw_broyeur'] * .95 / a['farine'], 0)} kWh/t", "compteur électrique et tonnes broyées", "finesse sans doute manquée", "les deux machines ne suffisent plus à 7 t/h", F),
            ("Débit d'air", f"{fr(b['air_m3_h'], 0)} m³/h par machine", "à fixer par le fabricant", "débit et température de sortie, moins de 60 °C", "farine chaude, dépôts", "filtre surchargé", H)],
        "melangeur": [
            ("Humidité à la sortie", f"{hm} % si les billes sont à {w} % ; {fr(max(30, e['humidite_probable'] * 100 - 10), 0)} % si elles sont à {w1} %", "5 à 15 points sous l'humidité des billes", "humidimètre en ligne, contrôle à l'étuve chaque heure", "trop d'eau à pulvériser sur les assiettes, poussière", "pâte, colmatage, grosses boules", H),
            ("Eau et solution de liant", deux("eau_melangeur", u="L/h"), "0 à 1 500 L/h", "débitmètre, réglé par l'humidité", "mélange poussiéreux", "pâte collée aux pales", C),
            ("Temps de séjour", "2 à 3 min", "1 à 5 min", "traceur coloré, ou masse contenue divisée par le débit", "eau mal répartie, billes de tailles inégales", "débit limité, mélange tassé", H),
            ("Vitesse en bout de pales", "2 m/s", "1 à 4 m/s", "homogénéité : écart d'humidité de moins de 2 points entre 5 prélèvements", "grumeaux", "échauffement, usure, mélange compacté", H)],
        "station_liant": [
            ("Concentration", f"{fr(n['concentration'] * 100, 0)} % ({liant[0]})", "2,5 à 7,5 %", "pesée de la poudre et de l'eau", "billes qui cassent", "solution épaisse, buses bouchées", S),
            ("Cuisson", f"{bilan.T_CUISSON} °C pendant 10 min, à 15 % {liant[1]}, puis dilution", "90 à 98 °C", "température, aspect translucide, viscosité", "amidon cru, qui ne colle pas", "viscosité qui baisse", S),
            ("Maintien", f"{bilan.T_MAINTIEN} °C", "55 à 70 °C, moins de 4 h", "température de la cuve tampon", "la solution gélifie et bouche les tuyaux", "amidon dégradé", H),
            ("Débit de solution", deux("solution", u="L/h"), "± 20 % autour de la dose", f"débitmètre ; dose de {e['dosage_liant'] * 100:.3g} % sur sec".replace(".", ","), "billes friables, poussière", "billes dures qui absorbent moins, coût", C),
            ("Rinçage", "à chaque arrêt de plus de 30 min", "obligatoire", "pression aux buses", "buses bouchées, moisissures", "eau de rinçage à traiter", H)],
        "assiette": [
            ("Humidité des billes", f"chercher entre {w} et 60 % ; valeur probable {w1} %", "45 à 60 %", "étuve toutes les heures, humidimètre en continu", "poussière, petites billes, billes qui s'effritent", "billes qui collent, pâte sur l'assiette, sécheur dépassé", H),
            ("Vitesse", f"{fr(A['vitesse_tr_min'], 1)} tr/min, soit {A['vitesse_tr_min'] / nc * 100:.0f} % de la vitesse critique ({fr(nc, 1)} tr/min)", f"{tr(.5)} à {tr(.75)} tr/min (50 à 75 %)", "les billes montent, puis roulent en cascade vers « 2 heures »", "les billes glissent sans rouler", "elles collent au rebord et retombent", F),
            ("Inclinaison", f"{A['inclinaison']:g}°", "45 à 55°", "taille moyenne des billes, par pas de 1°", "billes plus grosses, séjour plus long", "billes plus petites, séjour plus court", F),
            ("Hauteur du rebord", f"{A['rebord']} mm ; les fabricants annoncent 150 à 500 mm pour des produits plus lourds", "400 à 700 mm", "masse contenue et taille des billes", "séjour trop court, billes petites", "lit trop lourd, billes trop grosses", H),
            ("Eau et liant pulvérisés", f"{fr(n['eau_assiettes'] * 1000 / A['nombre'], 0)} L/h par assiette à {P:g} t/h ; {fr(a['eau_assiettes'] * 1000 / A['nombre'], 0)} à {X:g} t/h", "par pas de 2 %", "taille des billes, 5 min après chaque changement", "trop de fines", "grosses boules, pâte", C),
            ("Position des buses", "2/3 du débit sur la zone où retombent les petites billes, 1/3 sur l'arrivée de farine ; buses à 300-400 mm du lit", "à déplacer pendant l'essai", "aspect du lit, part de bonnes billes", "farine sèche qui sort sans être prise", "eau sur les grosses billes : elles collent entre elles", H),
            ("Arrivée de la farine", "en pluie, dans le tiers bas de l'assiette, côté montant", "à déplacer pendant l'essai", "part de bonnes billes", "poussière", "farine qui traverse sans s'agglomérer", H),
            ("Racleurs", "10 à 15 mm du fond et du rebord", "5 à 20 mm", "épaisseur de la couche collée, chaque jour", "frottement, usure, chaleur", "croûte épaisse, assiette alourdie", H),
            ("Débit par assiette", f"{fr(n['sortie_formation'] / A['nombre'], 1)} t/h à {P:g} t/h ; {fr(a['sortie_formation'] / A['nombre'], 1)} à {X:g} t/h", f"2 à {fr(e['capacite_assiette_t_h'], 1)} t/h", "pesée sur la bande de sortie", "billes trop grosses", "séjour trop court, fines", C)],
        "crible": [
            ("Mailles", f"{fr(dia + 1, 1)} mm en haut, {fr(dia - 1, 1)} mm en bas", "± 0,5 mm", "diamètre de 100 billes, avant et après séchage", "trop de bonnes billes refusées", "billes hors taille dans les boîtes", C),
            ("Recyclage attendu", f"{n['recyclage'] * 100:.0f} % du débit utile", "20 à 60 %", "pesée des deux retours", "vérifier que le crible trie bien", "assiettes et crible saturés ; corriger l'eau d'abord", H),
            ("Vibration", "3 mm d'amplitude, 15 Hz, inclinaison de 5°", "2 à 4 mm", "billes cassées, mailles bouchées", "mailles bouchées", "billes mouillées écrasées", H),
            ("Broyeur de recyclage", f"{fr(n['grosses'] * 1000, 0)} kg/h ; rouleaux écartés de 2 mm", "1 à 3 mm", "taille des morceaux, moins de 3 mm", "pâte sur les rouleaux", "morceaux qui font de grosses billes", H)],
        "secheur": [
            ("Air, étage 1", f"{s['temperature_croutage']:g} °C", "50 à 75 °C", "billes fendues, poussière après séchage", "billes encore molles, écrasées à la chute suivante", "croûte fendue, eau enfermée", H),
            ("Air, étages 2 à 5", f"{cfg['cogeneration']['temperature_air']} °C", "70 à 110 °C", "humidité à la sortie, toutes les 30 min", "billes trop humides, moisissures", "odeur de bois chauffé, risque de feu", H),
            ("Épaisseur, étage 1", f"{s['couche_croutage_mm']} mm", "30 à 60 mm", "billes écrasées au bas du lit", "surface mal utilisée", "billes écrasées et collées", H),
            ("Épaisseur, étages 2 à 5", f"{s['couche_mm']:g} mm", "60 à 120 mm", "écart d'humidité entre le haut et le bas : moins de 2 points", "air qui traverse sans se charger", "bas sec, haut humide", F),
            ("Vitesse de bande, étage 1", f"{fr(v5[0], 1)} m/min à {P:g} t/h ; {fr(v7[0], 1)} à {X:g} t/h", "1 à 5 m/min", "épaisseur réelle du lit", "lit trop épais", "lit trop mince, trous d'air", C),
            ("Vitesse de bande, étages 2 à 5", f"{fr(v5[1], 1)} m/min à {P:g} t/h ; {fr(v7[1], 1)} à {X:g} t/h", "0,5 à 2,5 m/min", "humidité à la sortie", "lit trop épais, débit perdu", "billes pas assez sèches", C),
            ("Humidité à la sortie", f"{fr(hs, 0)} %", "6 à 8 %", "humidimètre en ligne et étuve", "énergie perdue, billes cassantes, plus de poussière", "moisissures en boîte ; guar qui colle trop tôt", H),
            ("Eau à évaporer", deux("eau_evaporee"), f"{fr(d['secheur_surface'] * e['evaporation_kg_h_m2'], 0)} kg/h au plus", "bilan d'eau chaque jour", "débit trop faible", "surface dépassée : baisser le débit de la ligne", C)],
        "centrale_air": [
            ("Débit d'air", f"{fr(s5['air_m3_h'], 0)} m³/h à {P:g} t/h ; {fr(s7['air_m3_h'], 0)} à {X:g} t/h", "50 à 100 % du débit maximal", "humidité et température de l'air rejeté", "séchage trop lent", "billes soulevées, électricité perdue", C),
            ("Air recirculé", f"{s['part_recirculee'] * 100:.0f} %", "20 à 60 %", "humidité de l'air rejeté : viser 70 à 80 %", "chaleur perdue dehors", "air trop humide, eau qui condense dans les gaines", H),
            ("Lavage de l'échangeur d'air", "une fois par semaine", "selon la perte de pression", "pression avant et après", "échangeur bouché, feu possible", "arrêts inutiles", H)],
        "silo_bois": [
            ("Humidité des chutes", "30 %", "15 à 35 %", "étuve, une fois par jour", "combustion trop vive, poussière", "puissance en baisse, fumées", H),
            ("Température dans le silo", "moins de 40 °C", "alarme à 50 °C", "sonde", "aucun risque", "départ de feu : arroser et vider", H)],
        "chaudiere": [
            ("Départ et retour d'eau", "105 °C et 80 °C", "95 à 110 °C au départ", "température de l'air soufflé", "air trop froid, séchage lent", "sécurité de pression", H),
            ("Puissance", f"{fr(s5['appoint'] + bilan.chaleur_liant(cfg, n), 0)} kW à {P:g} t/h ; {fr(s7['appoint'] + bilan.chaleur_liant(cfg, a), 0)} à {X:g} t/h", f"750 à {fr(d['chaudiere_kw'], 0)} kW", "compteur de chaleur", "sous 30 % de charge : encrassement", "aucune réserve", C),
            ("Oxygène dans les fumées", "8 %", "6 à 10 %", "sonde d'oxygène", "fumées noires, monoxyde de carbone", "chaleur perdue par la cheminée", H)],
        "refroidisseur": [
            ("Température des billes à la sortie", f"{r['temperature_sortie']} °C", "20 à 35 °C", "sonde dans le lit", "eau qui condense sur les plaques, billes collées", "buée dans les boîtes, guar qui colle", H),
            ("Eau à l'entrée et à la sortie", f"{r['eau_entree']} et {r['eau_sortie']} °C", "18 à 25 °C ; 40 à 50 °C", "deux sondes", "condensation", "billes trop chaudes", H),
            ("Débit d'eau", f"{fr(ech['eau_m3_h'] * P / d['x']['produit'], 1)} m³/h à {P:g} t/h ; {fr(ech['eau_m3_h'] * X / d['x']['produit'], 1)} à {X:g} t/h", "1 à 4 m³/h", "température de sortie des billes", "billes trop chaudes", "eau rendue trop froide pour servir", C),
            ("Air sec de balayage", f"{fr(r['air_balayage_m3_h'], 0)} m³/h", "500 à 2 000 m³/h", "point de rosée, 5 °C sous la température des plaques", "condensation, colmatage", "électricité perdue", H)],
        "tamis": [
            ("Mailles", f"{fr(dia + 1.5, 1)} mm en haut, {fr(dia - 1.5, 1)} mm en bas", "± 0,5 mm", "diamètre et fines dans la boîte", "bonnes billes perdues", "fines et billes cassées dans la boîte", C),
            ("Amplitude", "2 mm à 16 Hz", "1,5 à 3 mm", "fines restantes, moins de 0,5 %", "fines mal séparées", "billes cassées", H),
            ("Fines renvoyées", f"{fr(n['fines'] * 1000, 0)} kg/h, soit {cfg['procede']['fines_tamis_final'] * 100:.0f} %", "1 à 6 %", "pesée du retour", "bon signe", "billes trop fragiles : revoir le liant ou l'étage 1 du sécheur", H)],
        "enrobeuse": [
            ("Gomme guar", deux("guar") + f", soit {e['guar'] * 100:.3g} %".replace(".", ","), "2 à 6 %", "perte de poids du doseur ; solidité des mottes", "mottes molles", "coût ; billes qui collent entre elles", S),
            ("Zéolite", deux("zeolite") + f", soit {e['zeolite'] * 100:.3g} %".replace(".", ","), "0 à 6 %", "perte de poids du doseur ; ammoniac", "odeur", "poussière, poudre au fond de la boîte", S),
            ("Eau en brouillard", deux("brumisation", u="L/h"), "0,5 à 2 % du produit", "poudre tombée : moins de 5 % de la dose", "la poudre tombe au fond de la boîte", "la guar gonfle et colle, moisissures", H),
            ("Vitesse", f"{fr(.4 * nt, 0)} tr/min, soit 40 % de la vitesse critique", f"{fr(.25 * nt, 0)} à {fr(.5 * nt, 0)} tr/min", "couleur régulière des billes", "enrobage irrégulier", "billes cassées", H),
            ("Pente", "2°", "1 à 4°", "temps de séjour", "tambour trop plein", "séjour trop court", H),
            ("Temps de séjour", "4 min", "2 à 6 min", "traceur coloré", "poudre non fixée", "billes usées", H),
            ("Ordre", "eau sur le premier quart, guar et zéolite ensuite", "à respecter", "aspect de la couche", "poudre sèche qui vole", "grumeaux de guar", H)],
        "big_bags": [
            ("Changement de sac", f"guar toutes les {fr(d['big_bags']['guar_h'], 1)} h, zéolite toutes les {fr(d['big_bags']['zeolite_h'], 1)} h, à {P:g} t/h", "selon la dose", "poids du sac", "doseur vide, mottes molles", "sac ouvert trop longtemps, guar humide", C),
            ("Air du local", "moins de 60 % d'humidité", "40 à 60 %", "hygromètre", "électricité statique", "guar en blocs", H),
            ("Protection des personnes", "aspiration en marche, masque FFP3, gants", "obligatoire", "mesure de poussière dans l'air", "allergies possibles avec la zéolite", "aucun", S)],
        "formeuse": [
            ("Cadence", f"{fr(n['boites_min'] / c['lignes'], 1)} boîtes/min par ligne à {P:g} t/h ; {fr(a['boites_min'] / c['lignes'], 1)} à {X:g} t/h", f"jusqu'à {c['formeuse_boites_min']}", "boîtes prêtes devant la doseuse : 5 à 10", "doseuse qui attend", "bourrage", C),
            ("Colle du fond", "160 °C, deux traits de 120 mm", "150 à 180 °C", "arrachement : les fibres doivent se déchirer", "fond qui s'ouvre", "colle brûlée, fils de colle", H)],
        "remplissage": [
            ("Dose", f"{bx['volume_l']:g} L, environ {fr(bx['masse_kg'], 2)} kg", f"{bx['volume_l']:g} à {fr(interieur, 2)} L", "pesée de chaque boîte ; densité mesurée toutes les heures", "boîte sous le volume annoncé", f"boîte qui ne ferme pas : elle ne contient que {fr(interieur, 2)} L", C),
            ("Tolérance", "moyenne d'au moins 10 L ; aucune boîte sous 9,70 L", "2,5 % des boîtes au plus entre 9,70 et 9,85 L", "échantillon par lot, règle européenne 76/211", "lot non conforme", "produit donné", S),
            ("Cadence", f"{fr(n['boites_min'] / c['lignes'], 1)} boîtes/min par ligne à {P:g} t/h ; {fr(a['boites_min'] / c['lignes'], 1)} à {X:g} t/h", f"jusqu'à {c['doseuse_boites_min']}", "compteur", "ligne qui ralentit", "doses irrégulières", C),
            ("Tassement", "2 s de vibration douce", "0 à 4 s", "hauteur des billes, poudre tombée au fond", "boîte bombée", "la guar se détache des billes", H)],
        "regroupeuse": [
            ("Cadence", f"{fr(n['colis_h'] / c['lignes'], 0)} caisses/h par ligne à {P:g} t/h ; {fr(a['colis_h'] / c['lignes'], 0)} à {X:g} t/h", f"jusqu'à {c['regroupeuse_colis_h']}", "compteur", "boîtes qui s'accumulent", "boîtes abîmées", C),
            ("Jeu autour des boîtes", "3 à 6 mm", "2 à 8 mm", "essai d'insertion", "boîtes coincées", "boîtes qui bougent", C)],
        "palettiseur": [
            ("Schéma de palette", f"{pal['colis_par_couche']} caisses par couche, {pal['couches']} couches, {pal['colis']} caisses", "colonnes ou couches croisées", "stabilité au freinage, écrasement des caisses du bas", "camion mal rempli", f"plus haut que {fr(pal['hauteur_max'] / 1000, 1)} m", C),
            ("Cadence", f"{fr(n['colis_h'] / c['lignes'], 0)} caisses/h par palettiseur à {P:g} t/h ; {fr(a['colis_h'] / c['lignes'], 0)} à {X:g} t/h", f"jusqu'à {c['palettiseur_colis_h']}", "compteur", "caisses en attente", "caisses lâchées ou mal posées", C),
            ("Vide des ventouses", "− 0,5 bar", "− 0,4 à − 0,7 bar", "chutes de caisses", "caisse lâchée", "carton marqué", H)],
        "banderoleuse": [
            ("Film", "étirage de 200 %, 2 tours en bas, 2 en haut", "150 à 250 %", "essai de basculement à 26°", "palette instable", "caisses écrasées, film déchiré", H),
            ("Cadence", f"{fr(n['palettes_h'] / c['lignes'], 1)} palettes/h par machine à {P:g} t/h ; {fr(a['palettes_h'] / c['lignes'], 1)} à {X:g} t/h", f"jusqu'à {c['banderoleuse_palettes_h']}", "compteur", "palettes en attente", "film mal posé", C)],
        "stockage_palettes": [
            ("Cadence", f"{fr(n['palettes_h'], 1)} palettes/h à {P:g} t/h ; {fr(a['palettes_h'], 1)} à {X:g} t/h", f"jusqu'à {fr(st['cycles_h'] * .85, 0)} rangées et autant sorties", "durée d'un cycle", "palettiseurs arrêtés", "usure, charge qui bouge", C),
            ("Vitesse", f"{fr(cfg['stockage_auto']['vitesse_m_s'], 1)} m/s en long, {fr(cfg['stockage_auto']['levage_m_s'], 1)} m/s en levée", "70 à 100 %", "stabilité de la charge", "camion prêt en retard", "palette qui glisse", H),
            ("Sortie", "premier entré, premier sorti", "obligatoire", "logiciel de stock", "lots mélangés", "aucun", H),
            ("Remplissage", f"70 % des {st['places']} places", "20 à 90 %", "logiciel de stock", "pas de camion complet", "plus de place : la ligne s'arrête", H)],
        "chargeur": [
            ("Durée", f"{cfg['stockage_auto']['chargement_min']} min pour {bilan.palettes_par_camion(cfg)} palettes", "5 à 15 min", "chronomètre", "choc contre le fond de la remorque", "camion en attente", H),
            ("Écart de hauteur avec la remorque", "moins de 10 mm", "0 à 15 mm", "capteurs du quai", "aucun", "palette accrochée", H)],
        "filtre": [
            ("Débit d'air", f"{fr(d['aspiration_m3_h'], 0)} m³/h", "± 10 %", "vitesse dans les conduits", "poussière dans le hall", "fines de bonne farine aspirées", C),
            ("Vitesse dans les conduits", f"{cfg['aspiration']['vitesse_conduits_m_s']} m/s", "18 à 22 m/s", "sonde de vitesse, chaque mois", "dépôts dans les conduits, feu", "usure, bruit, étincelles plus rapides", F),
            ("Perte de pression des manches", "1 000 Pa", "800 à 1 500 Pa", "manomètre ; il déclenche le nettoyage", "manches percées", "manches bouchées, débit en baisse", H),
            ("Poussière dans le hall", "moins de 1 mg/m³", "aucune couche visible au sol", "pompes portées par les opérateurs", "aucun risque", "santé et explosion : arrêter et nettoyer", S)],
        "detection_etincelles": [
            ("Temps de réaction", f"{fr(cfg['etincelles']['temps_reaction_s'], 1)} s", f"moins de {fr(cfg['etincelles']['temps_reaction_s'], 1)} s", "essai avec une lampe, chaque semaine", "aucun", "l'étincelle arrive au filtre", H),
            ("Seuils", "1 étincelle : eau ; 5 en 10 s : arrêt", "à fixer avec le fournisseur", "journal des alarmes", "arrêts inutiles", "feu dans le filtre", H)],
        "groupe_extinction": [
            ("Réserve d'eau et pression", f"{cfg['etincelles']['reserve_eau_l']} L, 7 bar", "6 à 8 bar", "manomètre, chaque semaine", "jet trop faible", "fuites", H),
            ("Hors gel", "plus de 5 °C", "obligatoire", "thermomètre", "conduites gelées, plus de protection", "aucun", H)],
        "utilites": [
            ("Pression d'air comprimé", "7 bar", "6 à 8 bar", "manomètre", "vérins lents, manches mal nettoyées", "environ 7 % d'électricité en plus par bar", H),
            ("Air sec", "point de rosée de + 3 °C, − 20 °C dehors", "à respecter", "sonde de rosée", "aucun", "eau dans les vannes et les manches", H),
            ("Température des armoires électriques", "moins de 35 °C", "15 à 40 °C", "sonde, filtres changés chaque mois", "condensation", "variateurs arrêtés", H),
            ("Arrêt en cascade", "de l'amont vers l'aval ; démarrage dans l'ordre inverse", "obligatoire", "essai à la mise en service", "aucun", "bourrage général", H)]}


ATEX = {"stockage_amont": "20 dedans, 22 autour des évents", "silo_tampon": "20 dedans", "broyeur": "20 dedans, 22 autour", "melangeur": "21 dedans, 22 autour", "crible": "22", "secheur": "22 dedans, à étudier", "refroidisseur": "22 dedans", "tamis": "21 dedans, 22 autour",
        "enrobeuse": "21 dedans, 22 autour (guar et zéolite)", "big_bags": "21 au déversement, 22 autour", "filtre": "20 côté poussière, zone interdite devant les évents", "fosse_reception": "21 dans la fosse, 22 autour", "silo_bois": "21 dedans, 22 autour", "remplissage": "22 à la dose, à étudier"}


def rediger(cfg, ligne):
    """Texte de parametres_machines.yaml."""
    F_ = fiches(cfg, ligne.d)
    poses = {}
    for p in ligne.presents("g", "silos"):
        poses.setdefault(p.m.ident, []).append(p.m)
    sortie = {}
    for i, regs in F_.items():
        m = poses[i]
        x = {"repere": ligne.reperes[i], "machine": m[0].nom, "nombre": len(m)}
        if i in ATEX:
            x["zone_atex_indicative"] = ATEX[i]
        x["reglages"] = [dict(zip(("reglage", "depart", "plage", "mesurer", "si_trop_bas", "si_trop_haut", "origine"), r)) for r in regs]
        sortie[i] = x
    tete = ["# Fiches de réglage des machines. GÉNÉRÉ par : python build.py", "# Ne pas le modifier : changer essai.yaml ou config.yaml, puis relancer build.py.",
            "# depart : valeur conseillée au démarrage. plage : limites raisonnables. mesurer : ce qu'on regarde pour régler.", "# origine de la valeur de départ : source (étude, brevet, règle), calculé, fiche ou usage de fabricant, hypothèse.",
            "# Les zones ATEX sont indicatives : seul un spécialiste peut les fixer.", ""]
    return "\n".join(tete) + yaml.safe_dump(sortie, allow_unicode=True, sort_keys=False, width=1000)
