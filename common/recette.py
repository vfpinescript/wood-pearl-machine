"""recette.md : sources, propriétés visées, recettes, coûts. Les chiffres viennent de essai.yaml et des bilans."""
import math
from common import bilan
from common.config import LIANTS, avec_recette

# clé : (titre court, lien, ce qui a été lu)
SOURCES = {
    "yandapalli": ("Yandapalli et Mani, 2014, granulation de farine de pin sur assiette", "https://doi.org/10.13031/trans.57.10421", "résumé et extraits seulement, article payant"),
    "compost": ("Mangwandi et Rooney, 2019, granulation de compost en tambour", "https://doi.org/10.1016/j.powtec.2019.05.074", "résumé et extraits seulement"),
    "fer": ("Forsmo et al., 2006, eau dans les boulettes de minerai de fer", "https://sciencedirect.com/science/article/pii/S003259100600338X", "extraits seulement"),
    "us653": ("US 11134653 B2, litière de biomasse enrobée de guar et de bentonite", "https://patents.google.com/patent/US11134653B2/en", "texte consulté"),
    "us274": ("US 2019/0274274, granulés de papier ou de sciure enrobés de guar", "https://patents.justia.com/patent/20190274274", "texte consulté"),
    "us710": ("US 7124710 B2, litière de fibres de bois avec guar et CMC", "https://patents.google.com/patent/US7124710B2/en", "texte consulté"),
    "us749": ("US 6662749, granulés de cellulose enrobés de guar", "https://patents.justia.com/patent/6662749", "texte consulté"),
    "us930": ("US 5488930, litière d'anas de lin", "https://patents.justia.com/patent/5488930", "texte consulté"),
    "us258": ("US 6612258, litière d'anas de lin pour chevaux", "https://patents.google.com/patent/US6612258B2", "extraits seulement"),
    "tofu": ("CN 111512976 A, litière de tofu et zéolite", "https://patents.google.com/patent/CN111512976A/en", "extraits seulement"),
    "pois": ("CN 116171868 A, litière de pois et de maïs", "https://patents.google.com/patent/CN116171868A/en", "extraits seulement"),
    "efsaguar": ("EFSA, 2026, sécurité de la gomme guar chez l'animal", "https://doi.org/10.2903/j.efsa.2026.10241", "passages utiles lus"),
    "efsazeo": ("EFSA, 2025, sécurité de la clinoptilolite 1g568", "https://doi.org/10.2903/j.efsa.2025.9364", "résumé"),
    "guarfin": ("Wang, Ellis et Ross-Murphy, 2006, finesse et vitesse d'hydratation de la guar", "https://doi.org/10.1016/j.carbpol.2005.11.032", "extraits seulement"),
    "guareau": ("Eau absorbée par la gomme guar", "https://pubmed.ncbi.nlm.nih.gov/28801094", "résumé"),
    "amidon": ("Cuisson des amidons de blé, de riz et de maïs, 2018", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5813053", "extraits seulement"),
    "nz": ("Zéolites naturelles de Nouvelle-Zélande et ammonium, 1998", "https://rsnz.onlinelibrary.wiley.com/doi/10.1080/00288233.1998.9513328", "résumé, eaux usées"),
    "volaille": ("Poudel et al., 2024, additifs contre l'ammoniac dans une litière de volaille", "https://pmc.ncbi.nlm.nih.gov/articles/PMC11577238", "texte consulté"),
    "odeur": ("Odeurs d'urine de chat et zéolites, 2024", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10812172", "texte consulté"),
    "kmi": ("KMI Zeolite, clinoptilolite pour litière", "https://kmizeolite.net/en/applications/home-pet/cat-litter-additive", "page d'un vendeur"),
    "genevrier": ("Litière en granulés de genévrier, 2023", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10221899", "passages utiles lus"),
    "lion": ("Préférences de chats entre argile, bois et papier, 2025", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12169895", "texte consulté"),
    "iaabc": ("Préférences de chats d'un refuge, IAABC Foundation Journal", "https://journal.iaabcfoundation.org/evaluating-litter-substrate-preferences-in-a-population-of-cats", "texte consulté, petit échantillon"),
    "merck": ("Merck Veterinary Manual, huiles essentielles", "https://merckvetmanual.com/toxicology/toxicoses-from-household-hazards/toxicoses-from-essential-oils-in-animals", "extraits seulement"),
    "poison": ("Pet Poison Helpline, huiles essentielles et chats", "https://petpoisonhelpline.com/uncategorized/essential-oils-cats", "extraits seulement"),
    "biocide": ("Ministère de l'Écologie, produit biocide ou article traité", "https://ecologie.gouv.fr/sites/default/files/documents/FichePratique_etiquetage_biocides_articles_traites.pdf", "extraits seulement"),
    "inrs": ("INRS, poussières de bois, TI-ED 978", "https://inrs.fr/dam/inrs/CataloguePapier/ED/TI-ED-978.pdf", "extraits seulement"),
    "pin": ("Green Pet Care, eau absorbée par type de litière", "https://greenpetcare.com.cn/The-Secret-of-Water-Absorption-of-Various-Cat-Litters_1822.html", "page d'un vendeur, méthode non donnée"),
    "pguar": ("B.D. Guar, prix 2026 de la gomme guar", "https://bdguar.com/guar-gum-price-list-2026", "page d'un vendeur"),
    "pguar2": ("HylixChem, prix des gommes en 2026", "https://hylixchem.com/hydrocolloid-price-trends-2026", "page d'un vendeur"),
    "pzeo": ("IndexBox, poudres de zéolite en Europe", "https://indexbox.io/store/europe-zeolite-powders-market-analysis-forecast-size-trends-and-insights", "extraits seulement"),
    "pamidon": ("IndexBox, prix de l'amidon de maïs dans l'Union européenne", "https://app.indexbox.io/indicators/110812/956", "extraits seulement"),
    "pmais": ("Terensis, prix du maïs Euronext", "https://terensis.io/margin-calls/2026-W49/maize-for-native-corn-starch", "extraits seulement"),
    "pbois": ("Prix des combustibles bois, enquête ADEME 2025", "https://orelnienergie.com/2026/11/06/prix-combustibles-bois-etude-ademe", "article qui résume l'enquête"),
    "plin": ("Dubois, anas de lin en ballots", "https://dubois-ostiches.be/fr/chevaux_litieres.html", "prix public d'un revendeur"),
}


def s(*cles):
    """Renvois vers les sources, sous forme de liens courts."""
    rang = list(SOURCES)
    return " ".join(f"[[{rang.index(c) + 1}]]({SOURCES[c][1]})" for c in cles)


def rediger(cfg, ligne):
    from calculs import electricite, fr, valeur
    P, X = cfg["capacite"]["nominale_t_h"], cfg["capacite"]["mecanique_t_h"]
    kwh = sum(x[3] for x in electricite(cfg, ligne, "g")) * bilan.part_electricite(P / X) / P
    noms = {"retenue": "Recette retenue", "economique": "Repli économique", "agglomerante": "Repli plus agglomérant"}
    C = {k: avec_recette(cfg, k) for k in cfg["recettes"]}
    M = {k: bilan.matiere(c, 1.0, "g") for k, c in C.items()}
    K = {k: bilan.cout(c, kwh) for k, c in C.items()}
    e, r, src = C["retenue"]["essai"], C["retenue"], cfg["essai_sources"]
    total = lambda k: sum(x[2] for x in K[k][0])
    boite = cfg["emballage"]["boite"]["masse_kg"] / 1000
    pc = lambda v, n=1: fr(v * 100, n).rstrip("0").rstrip(",") + " %" if n else f"{v * 100:.0f} %"
    # part de chaque ingrédient sur la matière sèche du produit fini
    secs = {}
    for k, c in C.items():
        m, h = M[k], bilan.HUMIDITE_POUDRES
        ok = 1 - cfg["procede"]["pertes"]
        x = {"bois": m["farine"] * ok * (1 - cfg["farine"]["humidite"]), "liant": m["liant"] * ok, "guar": m["guar"] * (1 - h["guar"]), "zeolite": m["zeolite"] * (1 - h["zeolite"])}
        t = sum(x.values())
        secs[k] = {a: b / t for a, b in x.items()}
    ks = list(C)
    dens = e["densite_vrac_kg_l"] * 1000 / cfg["produit"]["compacite_vrac"]
    vides = (1 / dens - 1 / 1500) * 1000                     # mL d'eau par gramme de bille
    dia = cfg["produit"]["diametre_bille_mm"]
    aire = lambda d: 6 / (d / 1000) / dens                     # m²/kg de billes
    epais = e["guar"] * 1000 / aire(dia) / .6                  # µm, guar à 0,6 kg/L
    ligne_r = lambda nom, f: f"| {nom} | " + " | ".join(f(k) for k in ks) + " |"
    enc = lambda k: C[k]["essai"]
    L = ["# Recette de Wood Pearl", "", "Fichier généré par `python build.py` depuis `essai.yaml`. Ne pas le modifier à la main.", "",
         "Chaque chiffre est marqué **S** (vient d'une source), **C** (calculé) ou **H** (hypothèse). Les numéros entre crochets renvoient aux sources, en bas de page.", "",
         "## En bref", "", f"- **Recette en service : {noms[cfg['essai']['recette']].lower()}.** Farine de bois, {pc(e['dosage_liant'])} de liant ({LIANTS[e['liant']][0]}), {pc(e['guar'])} de gomme guar et {pc(e['zeolite'])} de zéolite.",
         f"- **Coût des ingrédients :** environ {fr(total('retenue'), 0)} €/t de produit fini, soit {fr(total('retenue') * boite, 2)} € par boîte de {cfg['emballage']['boite']['volume_l']:g} L. La gomme guar en fait {K['retenue'][0][-2][2] / total('retenue') * 100:.0f} %.",
         f"- **Point le plus risqué :** des billes de {fr(dia, 1)} mm laissent de grands vides. L'urine peut descendre au fond du bac avant que la guar ne gonfle. Aucune source ne montre de bonnes mottes avec des billes aussi grosses.",
         "- **Rien n'est encore mesuré sur de vraies billes Wood Pearl.** Les essais sont dans `plan_essais.md`.", "",
         "## 1. Ce que disent les sources", "", "### Litières végétales qui agglomèrent", "",
         f"- **La guar est l'agglomérant le plus courant.** Les doses publiées vont de 1 à 8 % en enrobage : 2 à 4 % préférés {s('us749')}, 3,98 % dans une formule standard {s('us274')}, 3 à 8 % {s('us653')}. **S**",
         f"- **Dans la masse, il en faut plus :** 10 à 15 % de guar seule, d'après un brevet sur des fibres de bois {s('us710')}. D'où notre choix de l'enrobage. **S**",
         f"- **Tofu, pois et maïs :** la guar est mélangée dans la masse, jusqu'à 10 %, avec beaucoup d'amidon {s('tofu', 'pois')}. **S**",
         f"- **Un peu d'huile aide la poudre à tenir.** Dans un brevet, 3,3 % d'huile minérale divisent la poussière par deux (0,007 % contre 0,016 %) {s('us274')}. Nous commençons par de l'eau, plus simple et sûre si le chat l'avale. **S**",
         f"- **La guar fine gonfle plus vite** {s('guarfin')}. Elle absorbe environ 12 à 15 fois son poids d'eau {s('guareau')}. **S**", "",
         "### Zéolite contre l'ammoniac", "", f"- Elle capte l'ammonium dans l'eau : 87 à 98 %, avec des grains de 0,25 à 0,5 mm comme de 2 à 2,8 mm {s('nz')}. **S**",
         f"- Dans une litière de volaille, l'effet est plus faible : 8 % de zéolite réduisent l'ammoniac de 20 %, 11 % de 33 % {s('volaille')}. **S**", f"- Un fournisseur conseille 5 à 10 % dans une litière pour chat {s('kmi')}. C'est un argument de vente. **S**",
         f"- L'odeur typique de l'urine de chat vient surtout d'un composé soufré, pas de l'ammoniac {s('odeur')}. La zéolite n'y suffit pas. **S**",
         f"- **Notre avis :** à {pc(e['zeolite'])}, l'effet sera modeste. Le premier moyen contre l'odeur reste une motte solide, enlevée chaque jour. Si les essais ne montrent rien, il faut enlever la zéolite plutôt que payer pour un argument vide. **H**", "",
         "### Granulation de farine de bois sur assiette", "", f"- **Farine :** 135 µm donne les billes les plus denses et les plus solides ; la conclusion retient 225 µm et 5 % d'amidon {s('yandapalli')}. **S**",
         f"- **Liant :** solution d'amidon de 2,5 à 7,5 %, la meilleure à 5 % {s('yandapalli')}. **S**", f"- **Rendement au laboratoire :** 66 à 90 %, assiette à 45° et 50 tr/min {s('yandapalli')}. **S**",
         f"- **Cuisson de l'amidon de maïs :** il gonfle entre 64 et 77 °C, et ses grains ne disparaissent tous qu'à 95 °C {s('amidon')}. L'étude sur le pin préparait sa solution à 60 °C. Nous conseillons 95 °C, puis un maintien à 60 °C. **S**",
         f"- **Humidité des billes :** la valeur de l'étude est dans un tableau payant, que nous n'avons pas lu. Sur du compost, il faut 52 à 58 % {s('compost')}. Sur du minerai de fer, les vides doivent être presque pleins d'eau {s('fer')}. **S**",
         f"- À 40 %, l'eau ne remplirait que {bilan.saturation(cfg, .4) * 100:.0f} % des vides de nos billes ; à 55 %, {bilan.saturation(cfg, .55) * 100:.0f} %. **Les 40 % de la maquette sont donc sans doute trop bas.** Conséquences dans `bilan_ligne.md`. **C**", "",
         "### Chats : préférences et sécurité", "", f"- **Texture :** dans un essai, l'argile agglomérante a été utilisée 258 fois, le bois agglomérant 152 fois et le papier 66 fois {s('lion')}. Une autre étude trouve aussi une préférence pour l'argile {s('iaabc')}. Les grains fins plaisent plus que les gros granulés. **S**",
         "- **Conséquence :** les billes de 7 à 8 mm partent avec un handicap. Il faut les comparer à des billes de 3 à 5 mm, avec de vrais chats. **H**",
         f"- **Parfum :** aucun. Les chats éliminent mal les huiles essentielles ; pin, arbre à thé, agrumes, menthe, cannelle et gaulthérie sont cités {s('merck', 'poison')}. **S**",
         "- **Bois :** préférer un bois peu résineux, bien séché, non traité, sans colle ni peinture. Faire doser les terpènes sur le produit fini. **H**",
         f"- **Guar avalée :** l'EFSA la juge sûre pour le chat jusqu'à 32 100 mg par kg d'aliment complet {s('efsaguar')}. Un chat qui avale quelques billes reste très en dessous. **S**",
         f"- **Zéolite avalée :** la clinoptilolite 1g568 est sûre jusqu'à 10 000 mg/kg d'aliment. Mais sa poudre peut rendre les ouvriers allergiques, par la peau et les poumons {s('efsazeo')}. **S**",
         f"- **Poussière de bois :** cancérogène pour les travailleurs, limite de 1 mg/m³ en France {s('inrs')}. À vérifier pour le pays du site. **S**", "",
         "## 2. Propriétés visées", "", "| Propriété | Cible | Type | D'où vient la cible |", "|---|---:|---|---|",
         f"| Diamètre des billes | 7 à 8 mm | demande du client | essai de comparaison à 3 à 5 mm |", f"| Humidité dans la boîte | {pc(bilan.humidite_produit(r))} | C | billes sorties à {pc(e['humidite_sortie_secheur'])} du sécheur, puis eau d'enrobage |",
         f"| Densité en vrac | {fr(e['densite_vrac_kg_l'], 2)} kg/L | S | {src['densite_vrac_kg_l']['source']} |"]
    typ = {"étude": "S", "hypothèse": "H", "essai": "mesuré"}
    ref = {"absorption_ml_g": ("pin", "us930"), "mottes_1h": ("us274",), "durabilite": ("genevrier",), "poussiere": ("us274",), "ammoniac_ppm": ("genevrier",)}
    for k, x in cfg["proprietes"].items():
        L.append(f"| {x['nom']} | {'≥' if x['sens'] == 'min' else '≤'} {valeur(dict(valeur=x['cible'], unite=x['unite']))} | {typ.get(x['type'], x['type'])} | {x['source']} {s(*ref.get(k, ()))} |")
    mes = [x for x in cfg["proprietes"].values() if x["mesure"] is not None]
    if mes:
        L += ["", "**Déjà mesuré :** " + " ; ".join(f"{x['nom'].lower()} {valeur(dict(valeur=x['mesure'], unite=x['unite']))} ({'cible atteinte' if (x['mesure'] >= x['cible']) == (x['sens'] == 'min') or x['mesure'] == x['cible'] else 'cible manquée'})" for x in mes) + "."]
    L += ["", f"Absorption : les vides d'une bille peuvent contenir au plus {fr(vides, 1)} mL d'eau par gramme, plus environ {fr(e['guar'] * 12, 1)} mL/g pris par la guar (**C**). La cible est donc possible, sans grande réserve.", "",
          "## 3. Les trois recettes", "", "Parts sur la matière sèche du produit fini (**C**, à partir des doses de `essai.yaml`) :", "", "| Ingrédient | " + " | ".join(noms[k] for k in ks) + " |", "|---|" + "---:|" * len(ks),
          ligne_r("Farine de bois", lambda k: pc(secs[k]["bois"])), ligne_r("Liant de granulation", lambda k: f"{pc(secs[k]['liant'])} ({LIANTS[enc(k)['liant']][0]})"), ligne_r("Gomme guar", lambda k: pc(secs[k]["guar"])), ligne_r("Zéolite", lambda k: pc(secs[k]["zeolite"])),
          ligne_r("Eau d'enrobage, % du produit", lambda k: pc(enc(k)["brumisation_eau"])), ligne_r("Humidité dans la boîte", lambda k: pc(bilan.humidite_produit(C[k]))), "",
          "### Où et comment ajouter chaque ingrédient", "", "| Ingrédient | Où | Qualité et taille de grain | À 5 t/h |", "|---|---|---|---:|",
          f"| Farine de bois | mélangeur | propre, non traitée, peu résineuse ; {fr(e['finesse_broyage_um'], 0)} µm en moyenne (S), tout sous 500 µm (H) | {fr(M['retenue']['farine'] * P, 2)} t/h |",
          f"| {LIANTS[e['liant']][0].capitalize()} | solution à {pc(e['concentration_solution'])} : une partie au mélangeur, le reste pulvérisé sur les assiettes | alimentaire, natif ; cuit à 95 °C | {fr(M['retenue']['liant'] * P * 1000, 0)} kg/h |",
          f"| Gomme guar | enrobeuse, à sec, **après le séchage** | alimentaire E 412, 200 mesh (sous 75 µm), 3 500 à 5 000 mPa·s à 1 % (H) | {fr(M['retenue']['guar'] * P * 1000, 0)} kg/h |",
          f"| Zéolite | enrobeuse, avec la guar | clinoptilolite 1g568, qualité aliment pour animaux ; 50 à 200 µm pour tenir sur la bille (H) | {fr(M['retenue']['zeolite'] * P * 1000, 0)} kg/h |",
          f"| Eau | brouillard dans l'enrobeuse, **avant** la poudre | eau potable | {fr(M['retenue']['brumisation'] * P * 1000, 0)} L/h |", "",
          f"- **Pourquoi la guar après le séchage :** mouillée sur l'assiette, elle gonflerait trop tôt et collerait les billes entre elles. **H**",
          f"- **Couche de guar :** {fr(epais, 0)} µm environ sur une bille de {fr(dia, 1)} mm. Une bille de 4 mm a {fr(aire(4) / aire(dia), 1)} fois plus de surface par kilo : à dose égale, sa couche est plus mince, mais les vides entre billes sont plus petits. **C**",
          "- **Repli économique :** moins de guar et de zéolite. La farine de maïs remplace l'amidon, pour une économie minime : c'est la guar qui compte.", "- **Repli plus agglomérant :** 6 % de guar, sans nouvelle machine. Autre piste, seulement si cela échoue : 3 à 4 % de guar et 1 % de CMC ou de xanthane alimentaires ; il faut alors un troisième doseur.", "",
          "### Variantes gardées ouvertes", "", f"- **Farine de maïs à la place de l'amidon :** environ 1,35 fois la dose, car elle contient près de 75 % d'amidon (H). Elle contient aussi un peu de matière grasse, qui peut rancir : surveiller l'odeur après un mois.",
          f"- **Anas de lin, 10 à 20 % :** broyés, ils absorbent 2,9 à 3,1 mL/g d'eau {s('us930')}. Mais leur surface repousse l'eau {s('us258')} et leurs fibres peuvent gêner le broyage et la formation des billes. À broyer avec le bois. Pour calculer : `part_anas_lin: 0.10`.", "",
          "## 4. Coûts", "", f"En € par tonne de produit fini. Tous les prix sont des hypothèses, à remplacer par des devis dans `essai.yaml` : farine de bois {fr(e['prix_bois_eur_t'], 0)} €/t {s('pbois')}, amidon {fr(e['prix_amidon_eur_kg'], 2)} €/kg {s('pamidon')}, farine de maïs {fr(e['prix_farine_mais_eur_kg'], 2)} €/kg {s('pmais')}, guar {fr(e['prix_guar_eur_kg'], 2)} €/kg {s('pguar', 'pguar2')}, zéolite {fr(e['prix_zeolite_eur_kg'], 2)} €/kg {s('pzeo')}, anas {fr(e['prix_anas_eur_t'], 0)} €/t {s('plin')}.", "",
          "| | " + " | ".join(noms[k] for k in ks) + " |", "|---|" + "---:|" * len(ks)]
    postes = []
    for k in ks:
        postes += [x[0] for x in K[k][0] if x[0] not in postes]
    val = lambda k, n, i: next((x[2] for x in K[k][i] if x[0] == n), 0)
    L += [ligne_r(n, lambda k: fr(val(k, n, 0), 0)) for n in postes] + [ligne_r("**Ingrédients**", lambda k: f"**{fr(total(k), 0)}**")]
    L += [ligne_r(n, lambda k: fr(val(k, n, 1), 0)) for n in ("Bois de la chaudière", "Électricité")]
    L += [ligne_r("**Ingrédients et énergie**", lambda k: f"**{fr(total(k) + sum(x[2] for x in K[k][1]), 0)}**"), ligne_r("Ingrédients, par boîte (€)", lambda k: fr(total(k) * boite, 2)), "",
          f"Non compris : cartons, palettes, film, main-d'œuvre, entretien, machines et transport. La chaleur de la cogénération est comptée gratuite, à confirmer. Un changement de 0,50 €/kg sur la guar déplace le coût de {fr(e['guar'] * 500, 0)} €/t.", "",
          "## 5. Règles à respecter", "", "1. **Aucun parfum**, aucune huile essentielle, aucun colorant.", "2. **Ingrédients alimentaires ou autorisés en alimentation animale**, avec certificat par lot.",
          f"3. **Aucune promesse anti-puces, antibactérienne, antifongique ou antiparasitaire.** Le produit deviendrait un produit biocide ou un article traité, avec autorisation ou étiquetage obligatoire {s('biocide')}. « Limite les odeurs » est possible si un essai le prouve.",
          "4. **Ne pas écrire « se jette aux toilettes » ni « compostable »** sans essai ni vérification des règles locales.", "5. **Protéger les ouvriers** des poussières de bois et de zéolite : doseurs fermés, aspiration, mesures d'air.", "",
          "## 6. Brevets à faire vérifier", "", "Nous avons lu ces textes pour leurs doses. Seul un conseil en brevets peut dire si Wood Pearl est libre de les utiliser en Europe.", "",
          f"- **US 11134653 B2** : en vigueur aux États-Unis, sans doute jusqu'en 2039 {s('us653')}. Il couvre de la biomasse densifiée, un agent qui colle, de la guar, de la bentonite et de la zéolite. Notre recette n'a ni bentonite ni parfum, mais d'autres points se ressemblent.",
          f"- **US 2019/0274274** : demande qui revendique guar, huile et tensioactif sur des granulés pressés puis broyés {s('us274')}. Son statut reste à vérifier. À relire avant tout essai avec de l'huile.", f"- **US 7124710 et US 6662749** : déposés avant 2006, donc probablement expirés {s('us710', 'us749')}.", "- Chercher aussi les équivalents européens et la demande US 2025/0344666.", "",
          "## Sources", ""]
    L += [f"{i}. [{t}]({u}) – {lu}." for i, (t, u, lu) in enumerate(SOURCES.values(), 1)]
    L += ["", "« Extraits seulement » : nous avons lu les passages fournis par le moteur de recherche, pas le texte entier.", ""]
    return "\n".join(L)
