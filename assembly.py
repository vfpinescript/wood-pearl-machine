"""Implantation de toute la ligne. Repère : x = 0 au mur gauche, y = 0 au mur avant, z = 0 au sol, en mm."""
import math
import cadquery as cq
import numpy as np
from common import bilan
from common.config import avec, charger
from common.forme import Machine
from machines import (m01_reception_silo as m01, m02_broyeur as m02, m03_melangeur as m03, m03b_liant as m03b, m04_assiettes as m04, m04a_presse_rouleaux as m04a, m04b_classement as m04b,
                      m05_secheur as m05, m05b_chaleur as m05b, m05c_gaines as m05c, m06_refroidisseur as m06, m07_tamis as m07, m08_enrobeuse as m08, m08b_big_bags as m08b,
                      m09_remplissage as m09, m09a_formeuse_cartons as m09a, m10_regroupeuse as m10, m11_palettiseur as m11, m12_convoyeurs as t, m13_aspiration as m13,
                      m13b_etincelles as m13b, m14_hall as m14, m15_laboratoire as m15, m16_stockage_auto as m16, m17_batiment as m17)


class Pose:
    """Une machine placée dans le hall. variante ou amont limitent sa présence à une configuration."""

    def __init__(self, machine, x=0, y=0, etiquette=None, variante=None, amont=None, liaison=False, rot=0):
        self.m, self.x, self.y, self.etiquette = machine, x, y, etiquette
        self.variante, self.amont, self.liaison, self.rot = variante, amont, liaison, rot

    def port(self, nom):
        a, b, c = self.m.ports[nom]
        return (a + self.x, b + self.y, c)

    def emprise(self):
        e = self.m.emprise_calculee = getattr(self.m, "emprise_calculee", None) or self.m.emprise()
        if self.rot == 180:
            e = (-e[1], -e[0], -e[3], -e[2], e[4], e[5])
        return (e[0] + self.x, e[1] + self.x, e[2] + self.y, e[3] + self.y, e[4], e[5])

    def present(self, variante, amont):
        return (self.variante is None or variante in self.variante) and self.amont in (None, amont)


class Ligne:
    def __init__(self, cfg):
        self.cfg, self.d = cfg, bilan.dimensionner(cfg)
        self.poses, self.flux = [], []
        self._construire()

    def ajoute(self, machine, x=0, y=0, etiquette=None, **k):
        p = Pose(machine, x, y, etiquette, **k)
        self.poses.append(p)
        return p

    def lien(self, machine, **k):
        return self.ajoute(machine, liaison=True, **k)

    def _construire(self):
        cfg, d, I, h = self.cfg, self.d, self.cfg["implantation"], self.cfg["hall"]
        L, W, H = h["longueur"], h["largeur"], h["hauteur"]
        y1, ya, yb, yc = h["y_procede"], h["y_ligne_1"], h["y_ligne_2"], h["y_transfert"]
        t.Z_PLAFOND = H - 400
        S, D = dict(amont="silos"), dict(amont="liaison_directe")
        G, P = dict(variante="g"), dict(variante="p")

        # ---------- machines, dans l'ordre du flux ----------
        fos = self.ajoute(m01.fosse(cfg, d), I["fosse_reception"], y1, "Réception", **S)
        self.lien(m14.camion_livraison(cfg, d), x=I["fosse_reception"] + 420, y=y1, **S)
        amo = self.ajoute(m01.stockage_amont(cfg, d), I["stockage_amont"], y1, "Stockage 24 h", **S)
        pel = self.ajoute(m01.liaison_pellets(cfg, d), I["fosse_reception"] + 9000, y1, "Ligne de pellets", **D)
        sil = self.ajoute(m01.silo_tampon(cfg, d), I["silo_tampon"], y1, "Silo tampon")
        bro = m02.construire(cfg, d)
        n = d["nb_broyeurs_installes"]
        broyeurs = [self.ajoute(bro, I["broyeurs"], y1 + (k - (n - 1) / 2) * I["ecart_broyeurs"], "EcoPulser") for k in range(n)]
        mel = self.ajoute(m03.construire(cfg, d), I["melangeur"], y1, "Mélangeur-humidificateur")
        lia = self.ajoute(m03b.construire(cfg, d), I["station_liant"], W - 70, "Préparation du liant")
        ast = cfg["formation"]["assiettes"]
        if len(I["assiettes"]) < ast["nombre"]:
            raise ValueError("implantation.assiettes : il manque des positions d'assiettes")
        pla = m04.construire(cfg, d)
        assiettes = [self.ajoute(pla, x, y1, "Assiettes granulatrices", **G) for x in I["assiettes"][:ast["nombre"]]]
        cri = self.ajoute(m04b.crible(cfg, d), I["crible_humide"], y1, "Crible et recyclage", **G)
        pre = m04a.construire(cfg, d)
        pre.detail = "detail_moule"
        ecart = 1960
        np_ = cfg["formation"]["presse"]["nombre"]
        presses = [self.ajoute(pre, I["presse"], y1 + (k - (np_ - 1) / 2) * 2 * ecart, "Presses à l'essai", **P) for k in range(np_)]
        sec = self.ajoute(m05.construire(cfg, d), I["secheur"], y1, "Sécheur")
        lisse = None
        if ast["tambour_arrondisseur"]:
            # posé sur le toit du sécheur : pas de contrôle d'allée au sol
            lisse = self.lien(m04b.tambour_arrondisseur(cfg, d, m05.hauteur(cfg) + 640), x=I["secheur"] + 550, y=y1, etiquette="Tambour d'arrondissage", **G)
        ref = self.ajoute(m06.construire(cfg, d), I["refroidisseur"], y1, "Échangeur à plaques")
        tam = self.ajoute(m07.construire(cfg, d), I["tamis"], ya, "Tamis final")
        enr = self.ajoute(m08.construire(cfg, d), I["enrobeuse"], ya, "Enrobeuse")
        big = self.ajoute(m08b.construire(cfg, d), I["big_bags"], 0, "Big bags guar et zéolite")
        mag = self.ajoute(m09a.magasin(cfg, d), I["magasin_cartons"], 0, "Boîtes à plat")
        lignes = [ya, yb][:cfg["cadences"]["lignes"]]
        frm, rem, reg, pal, ban = ([self.ajoute(m, I[k], y, e) for y in lignes] for m, k, e in ((m09a.formeuse(cfg, d), "formeuse", "Formeuses"), (m09.construire(cfg, d), "remplissage", "Doseuses"),
                                   (m10.construire(cfg, d), "regroupeuse", "Encaisseuses"), (m11.construire(cfg, d), "palettiseur", "Palettiseurs"), (m11.banderoleuse(cfg, d), "banderoleuse", "Banderoleuses")))
        geo = self.geo = m16.Geo(cfg, d, m14.quais(cfg)[0])
        self.ajoute(m16.rayonnage(cfg, d, geo), 0, 0, "Stockage automatique")
        self.ajoute(m16.chargeur(cfg, d, geo), 0, 0, "Chargement automatique")
        self.lien(m16.convoyage(cfg, d, geo, lignes))
        self.lien(m16.cloture(cfg, d, geo, lignes, L))
        self.ajoute(m15.construire(cfg, d), I["laboratoire"], 0, "Laboratoire")
        self.ajoute(m17.salle_controle(cfg, d), I["salle_controle"], 30, "Salle de contrôle")
        uti = self.ajoute(m14.utilites(cfg, d), I["utilites"], 130, "Électricité et air")
        gre = self.ajoute(m13b.groupe(cfg, d), I["groupe_extinction"], W, "Extinction")
        fil = self.ajoute(m13.filtre(cfg, d), I["filtre"], W + 3600, "Filtre à manches")
        sbo = self.ajoute(m05b.silo_bois(cfg, d), I["silo_bois"], W + 4300, "Silo de chutes de bois")
        chd = self.ajoute(m05b.chaudiere(cfg, d), I["chaudiere"], W + 4300, "Chaudière biomasse")
        cen = self.ajoute(m05b.centrale_air(cfg, d), I["centrale_air"], W + 1500, "Centrale d'air")
        res = self.ajoute(m05b.reserve(cfg, d, 0), I["reserve_chaudiere"], W + 10700, "Réserve : chaudière de 6 MW")

        # ---------- farine : réception → silo tampon ----------
        zs = amo.m.hauteur_entree
        ps, e1, e2 = sil.port("entree"), amo.port("entree1"), amo.port("entree2")
        xr = amo.emprise()[0] - 650
        el0 = self.lien(t.elevateur("elev_reception", "Élévateur de réception", xr, y1, 550, zs + 1000, "Monte la farine vers les silos amont", 15, dehors=True, ly=260, godet=(200, 460, 200), pas=240), **S)
        f = fos.port("sortie")
        self.lien(t.vis("vis_reception", "Transporteur de la fosse", (f[0] + 20, y1, 420), (xr - 330, y1, 420), 210, 0, "Relie la fosse à l'élévateur", sol=True, moteur=None), **S)
        so = el0.port("sortie")
        x_am = I["stockage_amont"]
        self.lien(t.vis("vis_repartition", "Transporteur de répartition", (so[0] + 20, y1, so[2] - 60), (x_am + 100, y1, so[2] - 60), 210, 7.5, "Amène la farine au-dessus des silos", moteur="fin"), **S)
        self.lien(t.vis("vis_silos", "Transporteur de remplissage des silos", (x_am, e1[1] - 150, so[2] - 500), (x_am, e2[1] + 150, so[2] - 500), 210, 7.5, "Remplit les deux silos"), **S)
        self.lien(t.goulottes("goul_silos", "Goulottes des silos amont", [((x_am, y1, so[2] - 262), (x_am, y1, so[2] - 282)),
                              ((x_am, e1[1], so[2] - 700), e1), ((x_am, e2[1], so[2] - 700), e2)], 150, "Chute vers les silos"), **S)
        xe1 = sil.emprise()[0] - 900
        el1 = self.lien(t.elevateur("elev_tampon", "Élévateur du silo tampon", xe1, y1, 500, ps[2] + 1800, "Remplit le silo tampon", 7.5, dehors=True))
        self.lien(t.vis("convoyeur_amont", "Convoyeur du stockage amont", (x_am - 300, y1, 520), (xe1 - 330, y1, 520), 210, 7.5, "Amène la farine des silos amont au silo tampon", sol=True), **S)
        pp = pel.port("sortie")
        self.lien(t.vis("convoyeur_pellets", "Convoyeur de liaison directe", (pp[0] - 300, y1, 1290), (xe1 - 330, y1, 520), 210, 7.5, "Amène la farine de la ligne de pellets", sol=True, supports=(.35, .75), prix=(12, 30)), **D)
        q = el1.port("sortie")
        self.lien(t.goulottes("goul_tampon", "Goulotte du silo tampon", [((q[0], y1, q[2]), ps)], 150, "Chute dans le silo tampon"))

        # ---------- silo tampon → broyeurs → mélangeur ----------
        sv = sil.port("sortie")
        el2 = self.lien(t.elevateur("elev_broyeurs", "Élévateur des broyeurs", m01.X_ELEVATEUR, y1, sv[2], 6130, "Alimente les broyeurs", 5.5, dehors=True))
        q, zb = el2.port("sortie"), 5900      # assez haut pour des goulottes à plus de 60°
        ent = [p.port("entree") for p in broyeurs]
        self.lien(t.vis("vis_broyeurs", "Vis de répartition des broyeurs", (q[0] + 20, y1, zb), (max(e[0] for e in ent) + 250, y1, zb), 170, 5.5, "Répartit la farine entre les broyeurs", supports=(.35, .65, .95), moteur="fin"))
        self.lien(t.goulottes("goul_broyeurs", "Goulottes des broyeurs", [((e[0], y1, zb - 160), e) for e in ent], 120, "Alimente chaque broyeur"))
        xe3 = 7780
        xs = [p.port("sortie")[0] for p in broyeurs]
        l = 170
        sorties = [p.port("sortie") for p in broyeurs]
        can = [(min(xs) - l, xe3 + 400, y1 - l, y1 + l)]
        for x in sorted({q[0] for q in sorties}):
            ys = [q[1] for q in sorties if q[0] == x]
            can += [(x - l, x + l, min(ys) - l, y1 - l)] * (min(ys) < y1) + [(x - l, x + l, y1 + l, max(ys) + l)] * (max(ys) > y1)
        self.lien(t.caniveau("caniveau_broyeurs", "Vis de collecte des broyeurs", can, None, "Ramène la farine broyée vers le mélangeur", 5.5))
        el3 = self.lien(t.elevateur("elev_melangeur", "Élévateur du mélangeur", xe3, y1, -150, 4300, "Alimente le mélangeur", 5.5, z_pied=-450))
        q, pm = el3.port("sortie"), mel.port("entree")
        self.lien(t.goulottes("goul_melangeur", "Goulotte du mélangeur", [((q[0], y1, q[2]), pm)], 150, "Chute dans le mélangeur"))

        # ---------- mélangeur → assiettes ----------
        sm = mel.port("sortie")
        xe4 = mel.emprise()[1] + 720
        self.lien(t.vis("vis_melange", "Vis de sortie du mélangeur", (sm[0] - 220, y1, 560), (xe4 - 330, y1, 560), 170, 3, "Relie le mélangeur à l'élévateur", sol=True))
        self.lien(t.goulottes("goul_melange", "Goulotte de sortie du mélangeur", [((sm[0], y1, sm[2] + 20), (sm[0], y1, 700))], 130, "Chute vers la vis"))
        zb1 = 6900
        el4 = self.lien(t.elevateur("elev_formation", "Élévateur des assiettes", xe4, y1, 560, zb1 + 250, "Monte le mélange vers les assiettes", 5.5), **G)
        q = el4.port("sortie")
        ea = [p.port("entree") for p in assiettes]
        self.lien(t.bande("bande_alimentation", "Bande d'alimentation des assiettes", (q[0] + 180, y1, zb1), (ea[-1][0] + 350, y1, zb1), 450, "Distribue le mélange aux trois assiettes", 3, prix=(16, 38), mat="humide"), **G)
        self.lien(t.goulottes("goul_assiettes", "Goulottes à sabre des assiettes", [((q[0], y1, q[2]), (q[0] + 260, y1, zb1 + 60))] + [((e[0], y1, zb1 - 190), e) for e in ea], 150, "Dérive une part du mélange vers chaque assiette"), **G)
        # ---------- assiettes → crible → sécheur, et recyclage ----------
        sa = [p.port("sortie") for p in assiettes]
        yk, xk = sa[0][1], I["crible_humide"] - 1350
        self.lien(t.bande("bande_collecte", "Bande de collecte des assiettes", (sa[0][0] - 800, yk, 700), (xk - 180, yk, 700), 500, "Reprend les billes à la sortie des assiettes", 2.2, sol=True, prix=(14, 34), mat="humide"), **G)
        self.lien(t.bande("bande_collecte_2", "Bande de collecte transversale", (xk, yk - 230, 470), (xk, y1 - 330, 470), 450, "Amène les billes à l'élévateur du crible", 1.1, sol=True, mat="humide", moteur_fin=False), **G)
        ec = cri.port("entree")
        self.lien(t.elevateur_z("z_crible", "Élévateur en Z du crible", (xk + 60, y1, 335), xk + 820, ec[2] + 330, ec, "Monte les billes mouillées au crible", charge=290), **G)
        bo, es_ = cri.port("bonnes"), sec.port("entree")
        xv = I["secheur"] - 850
        dest = lisse.port("entree") if lisse else es_
        self.lien(t.goulottes("goul_bonnes", "Goulotte des bonnes billes", [(bo, (bo[0], y1, 400))], 130, "Chute vers l'élévateur du sécheur"), **G)
        self.lien(t.elevateur_z("z_secheur_g", "Élévateur en Z du sécheur", (bo[0], y1, 335), xv, dest[2] + 330, dest, "Dépose les billes mouillées en haut du sécheur", 3), **G)
        if lisse:
            self.lien(t.goulottes("goul_lisse", "Goulotte du tambour d'arrondissage", [(lisse.port("sortie"), es_)], 150, "Chute dans le sécheur"), **G)
        pt, gr, yr = cri.port("petites"), cri.port("grosses"), y1 + 3300
        xp = xe4 + 520
        self.lien(t.bande("bande_petites_1", "Bande des petites billes, départ", (pt[0], pt[1] - 60, 900), (pt[0], yr - 180, 900), 300, "Sort les petites billes du crible", 0.75, sol=True, mat="humide"), **G)
        self.lien(t.bande("bande_petites_2", "Bande de retour des petites billes", (pt[0] + 150, yr, 640), (xp + 160, yr, 640), 300, "Renvoie les petites billes aux assiettes", 1.5, sol=True, prix=(14, 32), mat="humide"), **G)
        self.lien(t.bande("bande_petites_3", "Bande des petites billes, arrivée", (xp, yr + 60, 400), (xp, y1 + 420, 400), 300, "Ramène les petites billes à l'élévateur", 0.75, sol=True, mat="humide"), **G)
        self.lien(t.goulottes("goul_petites", "Goulottes des petites billes", [((pt[0], pt[1], pt[2]), (pt[0], pt[1], 960)), ((xp, y1 + 390, 330), (xp - 260, y1 + 130, 240))], 100, "Relie les bandes des petites billes"), **G)
        rc = mel.port("recyclage")
        self.lien(t.bande("bande_grosses_1", "Bande des billes broyées, départ", (gr[0], gr[1] - 160, 660), (gr[0], yr - 200, 1640), 380, "Sort les billes broyées", 0.75, sol=True, mat="humide"), **G)
        self.lien(t.bande("bande_grosses_2", "Bande de retour des billes broyées", (gr[0] + 160, yr, 1400), (rc[0] + 60, yr, 3150), 450, "Renvoie les billes broyées au mélangeur", 2.2, sol=True, prix=(18, 40), mat="humide"), **G)
        self.lien(t.vis("vis_recyclage", "Vis de recyclage", (rc[0], yr + 120, 2830), (rc[0], rc[1] - 120, 2830), 130, 1.5, "Ramène les billes broyées dans le mélangeur"), **G)
        self.lien(t.goulottes("goul_recyclage", "Goulotte de recyclage", [((rc[0], rc[1], 2710), rc)], 100, "Chute dans le mélangeur"), **G)

        # ---------- presses à l'essai (variante masquée) ----------
        xb = [p.port("bavures")[0] for p in presses]
        can_b = [(xe3 + 400, max(xb) + l, y1 - l, y1 + l)] + [(max(xb) - l, max(xb) + l, a, b) for a, b in ((y1 - ecart - l, y1 - l), (y1 + l, y1 + ecart + l))]
        self.lien(t.caniveau("caniveau_bavures", "Vis de retour des bavures", can_b, None, "Renvoie les bavures des presses au mélangeur", 4), **P)
        el5 = self.lien(t.elevateur("elev_presses", "Élévateur des presses", xe4, y1, 560, 5250, "Monte le mélange vers les presses", 5.5), **P)
        q, ep, z1, z2 = el5.port("sortie"), [p.port("entree") for p in presses], 5080, 4560
        xf = ep[0][0]
        self.lien(t.vis("vis_amenee", "Vis d'amenée des presses", (q[0] + 20, y1, z1), (xf + 200, y1, z1), 160, 3, "Amène le mélange au-dessus des presses", supports=(.6,), moteur="fin"), **P)
        self.lien(t.vis("vis_partage", "Vis de partage des presses", (xf, ep[0][1] - 200, z2), (xf, ep[-1][1] + 200, z2), 160, 3, "Partage le mélange entre les presses", supports=(.2, .8)), **P)
        self.lien(t.goulottes("goul_presses", "Goulottes des presses", [((xf, y1, z1 - 155), (xf, y1, z2 + 165))] + [((xf, e[1], z2 - 155), e) for e in ep], 125, "Alimente chaque presse"), **P)
        sp = [p.port("sortie") for p in presses]
        xc = sp[0][0] + 60
        for i, p in enumerate(sp):
            s = 1 if p[1] < y1 else -1
            self.lien(t.bande(f"bande_presse_{i + 1}", f"Bande de sortie de presse {i + 1}", (xc, p[1] - s * 350, 420), (xc, y1 - s * 380, 420), 400, "Reprend les billes sous la presse", 0.75, sol=True, moteur_fin=False), **P)
        self.lien(t.elevateur_z("z_secheur_p", "Élévateur en Z du sécheur (à l'essai)", (xc, y1, 335), xv, es_[2] + 330, es_, "Dépose les billes dans le sécheur", 4, charge=290), **P)

        # ---------- sécheur → refroidisseur → tamis final → enrobeuse ----------
        ss, er = sec.port("sortie"), ref.port("entree")
        self.lien(t.elevateur_z("z_refroidisseur", "Élévateur en Z du refroidisseur", (ss[0] - 100, y1, 335), I["refroidisseur"] - 480, er[2] + 420, er, "Amène les billes sèches au refroidisseur"))
        sr, et = ref.port("sortie"), tam.port("entree")
        x3 = sr[0] + 1220
        self.lien(t.elevateur_z("z_transfert", "Élévateur en Z de transfert", (sr[0], y1, sr[2] - 60), x3 - 700, 6150, (x3, y1, 5920), "Monte les billes vers la bande de transfert"))
        self.lien(t.bande("bande_transfert_1", "Bande de transfert 1", (x3, y1 + 250, 5850), (x3, yc - 200, 5850), 450, "Traverse vers l'allée centrale", 1.1, n_sup=3))
        self.lien(t.bande("bande_transfert_2", "Bande de transfert 2", (x3 + 250, yc, 5500), (et[0] - 200, yc, 5500), 450, "Ramène les billes au début du conditionnement", 4, prix=(26, 58)))
        self.lien(t.bande("bande_transfert_3", "Bande de transfert 3", (et[0], yc + 250, 5150), (et[0], et[1] - 150, 5150), 450, "Alimente le tamis final", 1.1, n_sup=3))
        self.lien(t.goulottes("goul_tamis", "Goulotte du tamis final", [((et[0], et[1], 5000), et)], 150, "Chute vers le tamis"))
        pf, mf = tam.port("fines"), mel.port("fines")
        self.lien(t.pneumatique("retour_fines", "Retour pneumatique des fines", [pf, (3300, pf[1], pf[2]), (3300, 7600, pf[2]), (3300, 7600, 7300), (mf[0], 7600, 7300), (mf[0], mf[1], 7300), (mf[0], mf[1], mf[2]), (mf[0], mf[1] - 60, mf[2])], 65, "Renvoie les fines sèches au mélangeur"))
        st, ee = tam.port("sortie"), enr.port("entree")
        self.lien(t.couloir_vibrant("couloir_enrobeuse", "Couloir vibrant de l'enrobeuse", (st[0] - 60, ya, st[2] + 110), (ee[0] + 120, ya, ee[2] + 90), "Amène les billes tamisées à l'enrobeuse"))
        for ident, nom, z in (("guar", "Transfert de gomme guar", 3950), ("zeolite", "Transfert de zéolite", 3750)):
            self.lien(m08b.transfert(cfg, d, f"transfert_{ident}", nom, big.port(ident), enr.port(ident), z, 2050))

        # ---------- enrobeuse → deux lignes de conditionnement ----------
        sx, rx = enr.port("sortie"), [r.port("entree") for r in rem]
        self.lien(t.elevateur_z("z_remplissage", "Élévateur en Z du conditionnement", (sx[0], ya, sx[2] - 60), sx[0] + 850, 5700, (rx[0][0], ya, 5380), "Monte les billes finies vers les doseuses", 3))
        rp = Machine("repartiteur", "Répartiteur à volet", 12, role="Partage les billes entre les deux lignes de conditionnement", masse_kg=180, kw=0.4, origine="Europe", prix_keur=(4, 10), specs={"Commande": "selon le niveau des trémies des doseuses"})
        with rp.enveloppe():
            rp.boite("Caisson de répartition", rx[0][0] - 260, rx[0][0] + 260, ya - 260, ya + 420, 4900, 5380, "etape")
        rp.boite("Volet de répartition", rx[0][0] - 220, rx[0][0] + 220, ya + 70, ya + 90, 4930, 5250, "inox")
        rp.moteur((rx[0][0] + 260, ya + 80, 5050), "x", 0.37, "Vérin de volet")
        self.lien(rp)
        self.lien(t.goulottes("goul_doseuses", "Goulottes des doseuses", [((rx[0][0], ya, 4900), rx[0])] + [((r[0], r[1], 4870), r) for r in rx[1:]], 150, "Remplit la trémie de chaque doseuse"))
        if len(lignes) > 1:
            self.lien(t.bande("bande_ligne_2", "Bande vers la ligne 2", (rx[0][0], ya + 560, 5040), (rx[1][0], yb + 60, 5040), 400, "Amène les billes à la seconde doseuse", 1.1, n_sup=3))
        c, Z = cfg["emballage"], m09.Z
        for i, y in enumerate(lignes):
            k = i + 1
            for ident, nom, a, b, larg, z, role, palette in (
                    ("rouleaux_formeuse", "Convoyeur de boîtes vides", frm[i].port("sortie")[0], rem[i].x, c["boite"]["longueur"] + 60, Z, "Amène les boîtes vides à la doseuse", False),
                    ("rouleaux_boites", "Convoyeur à boîtes", rem[i].port("sortie")[0], reg[i].port("entree")[0], c["boite"]["longueur"] + 60, Z, "Amène les boîtes à l'encaisseuse", False),
                    ("rouleaux_colis", "Convoyeur à caisses", reg[i].port("sortie")[0], pal[i].port("entree")[0], c["colis"]["largeur"] + 60, Z, "Amène les caisses au palettiseur", False),
                    ("rouleaux_palettes", "Convoyeur à palettes", pal[i].port("sortie")[0] + 45, ban[i].port("entree")[0], 960, m11.ZP, "Amène la palette à la banderoleuse", True),
                    ("rouleaux_sortie", "Convoyeur de sortie", ban[i].port("sortie")[0], geo.xt - 640, 960, m11.ZP, "Amène la palette filmée au stockage automatique", True)):
                rl = t.rouleaux(f"{ident}_{k}", f"{nom}, ligne {k}", a, b, y, larg, z, role, palette)
                if not palette:
                    m09.convoi(rl, cfg, a, b, y, z, 3 if "colis" in ident else 1)
                self.lien(rl)

        # ---------- chaleur : gaines, eau chaude et bois ----------
        self.lien(m05c.gaines(cfg, d, sec, cen, W))
        self.lien(m05c.eau_chaude(cfg, d, chd, cen, res))
        self.lien(m05c.eau_billes(cfg, d, ref, cen, W))
        a, b = sbo.port("sortie"), chd.port("bois")
        self.lien(t.vis("vis_bois", "Vis de bois de la chaudière", a, (b[0], b[1], b[2] + 270), 170, 4, "Amène les plaquettes à la chaudière", prix=(12, 28), moteur="fin"))
        self.lien(t.goulottes("goul_bois", "Goulotte de bois à coupe-feu", [((b[0], b[1], b[2] + 110), b)], 150, "Chute dans le sas de la chaudière"))

        # ---------- aspiration ----------
        q = d["aspiration"]
        comm = [(p.port("asp"), q["broyeurs"] / n) for p in broyeurs] + [(mel.port("asp"), q["melangeur"]), (ref.port("asp"), q["refroidisseur"]), (tam.port("asp"), q["tamis"]), (enr.port("asp"), q["enrobeuse"])] + \
               [(r.port("asp"), q["remplissage"] / len(rem)) for r in rem]
        xf = 12750
        for suf, prises, opt in (("g", [(p.port("asp"), q["formation"] / (len(assiettes) + 1)) for p in assiettes + [cri]], G), ("p", [(p.port("asp"), q["formation"] / len(presses)) for p in presses], P)):
            r = m13.reseau(cfg, d, comm + prises, xf, fil.port("entree"))
            r.ident = f"reseau_aspiration_{suf}"
            self.lien(r, **opt)
            rayon, z_asp = r.rayon, r.z_conduit

        # ---------- détection d'étincelles et extinction ----------
        yf, ym = y1 - 160, W - 250
        x_ref, x_tr = I["refroidisseur"] - 480, x3 - 700
        self.points_etincelles = [("silo tampon", m01.X_ELEVATEUR, yf, 1500, 4300), ("broyeurs", xe3, yf, 1400, 3500), ("mélangeur", xe4, yf, 1500, 4000),
                                  ("sécheur", x_ref, y1 - 210, 900, 3200), ("refroidisseur", x_tr, y1 - 210, 900, 4200)]
        self.lien(m13b.detection(cfg, d, self.points_etincelles, (xf, z_asp, rayon, yc + 1700, W - 1700), ym, gre.port("eau")[0]), etiquette="Détection d'étincelles")

        # ---------- bâtiment et réseaux ----------
        self.ajoute(m14.hall(cfg, d, can + can_b + [(xe3 - 340, xe3 + 340, y1 - 220, y1 + 220)]))
        ex = fil.emprise()
        zones = [(ex[0] - 1200, I["filtre"] + 4700, ex[3] + 300, ex[3] + 8300)]
        self.zones_interdites = zones
        fond = max(zones[0][3], res.emprise()[3], chd.emprise()[3]) + 1500
        self.ajoute(m14.exterieur(cfg, d, zones, (I["fosse_reception"] - 22000, L + 15500, -5000, fond)))
        g_, f_ = m14.portes_secours(cfg)
        desc = []
        for p in self.poses:
            if p.liaison or p.m.ident in ("exterieur", "hall") or not p.present("g", "silos"):
                continue
            for o in p.m.pieces:
                if o.nom == "Remontée de câbles":
                    b = o.forme.BoundingBox()
                    x, y = (b.xmin + b.xmax) / 2 + p.x, (b.ymin + b.ymax) / 2 + p.y
                    if 0 < x < L and 0 < y < W:
                        desc.append((x, y, b.zmax))
        l_ = dict(eau=lia.port("eau"), liant=lia.port("liant"), conso_eau=[p.port("eau") for p in assiettes] + [mel.port("eau")], conso_liant=[p.port("liant") for p in assiettes] + [mel.port("liant")], descentes=desc,
                  air=(I["utilites"] + 7300, sorted({I[k] + dx for k, dx in (("formeuse", 1400), ("remplissage", 2500), ("regroupeuse", 1900))})), air_y=2350,
                  extincteurs=[(0, g_[0] - 800, "x"), (0, 3000, "x"), (f_[1] + 500, W, "-y"), (13150, W, "-y"), (35050, W, "-y"), (50500, W, "-y"), (15600, 0, "y"), (36800, 0, "y"), (L, 11700, "-x"), (L, 15000, "-x")])
        self.lien(m17.reseaux(cfg, d, l_))

        # ---------- trajets de la matière, pour l'animation et le suivi ----------
        bois, sec_, fini, fines = (.95, .86, .68), (.93, .70, .38), (1, 1, 1), (.95, .45, .15)
        F = lambda pts, coul, **k: self.flux.append(dict(pts=[list(map(round, p)) for p in pts], couleur=coul, **k))
        ze = lambda p, z: (p[0], p[1], z)
        T = self.troncons = {}                  # tronçons nommés du lot suivi
        T["fosse"] = [(fos.x - 5200, y1, 2300), (fos.x + 300, y1, 2000), (fos.x + 1500, y1, 420), (fos.x + 2600, y1, 260), (f[0], y1, 420)]
        T["elev_reception"] = [(f[0], y1, 420), (xr, y1, 420), (xr, y1, zs + 1000), (x_am, y1, zs + 940), (x_am, e1[1], zs + 580), ze(e1, zs - 900)]
        T["silo"] = [ze(e1, zs - 900), ze(e1, 1900)]
        T["vers_tampon"] = [ze(e1, 1900), ze(e1, 900), (x_am, y1, 520), (xe1, y1, 520), (xe1, y1, ps[2] + 1800), ps]
        T["tampon"] = [ps, (sil.x, y1, ps[2] - 900), (sil.x, y1, 900)]
        T["vers_broyeur"] = [(sil.x, y1, 850), (m01.X_ELEVATEUR, y1, 850), (m01.X_ELEVATEUR, y1, 4950), (min(xs), y1, zb), (broyeurs[0].port("entree")[0], y1, zb), broyeurs[0].port("entree")]
        b0 = broyeurs[0].port("sortie")
        T["broyeur"] = [broyeurs[0].port("entree"), (broyeurs[0].port("entree")[0] - 250, b0[1], 2500), (b0[0] + 420, b0[1], 2500), (b0[0] + 300, b0[1], 1740), (b0[0], b0[1] - 330, 1740), (b0[0], b0[1], 1250), ze(b0, 420), ze(b0, 60)]
        T["vers_melangeur"] = [ze(b0, 60), (b0[0], y1, 60), (xe3, y1, 60), (xe3, y1, 4300), pm]
        T["melangeur"] = [pm, (pm[0], y1, 1560), (sm[0], y1, 1500), sm]
        F([fos.port("entree"), f, *T["elev_reception"][1:5], ze(e1, 900), (x_am, y1, 520), (xe1, y1, 520)], bois, **S)
        F([(x_am, y1, zs + 940), (x_am, e2[1], zs + 580), ze(e2, 900), (x_am, y1, 520)], bois, **S)
        F([(pp[0] - 1200, y1, 2750), (pp[0], y1, 2750), pp, (xe1, y1, 520)], bois, **D)
        F([(xe1, y1, 520), (xe1, y1, ps[2] + 1800), ps, (sil.x, y1, 850), (m01.X_ELEVATEUR, y1, 850), (m01.X_ELEVATEUR, y1, 4950), (min(xs), y1, zb)], bois)
        for p in broyeurs:
            a, b = p.port("entree"), p.port("sortie")
            F([(min(xs), y1, zb), (a[0], y1, zb), a, b, ze(b, 60), (b[0], y1, 60), (xe3, y1, 60)], bois)
        F([(xe3, y1, 60), (xe3, y1, 4300), pm, (pm[0], y1, 1500), (sm[0], y1, 1500), sm, (sm[0], y1, 560), (xe4, y1, 560)], bois)
        al = math.radians(ast["inclinaison"])
        R = ast["diametre"] / 2
        def plat(p, x, v, z=120):
            """Point de l'assiette p : x le long de l'axe horizontal, v vers le haut de la pente, z au-dessus du fond."""
            return (p.x + x, p.y + v * math.cos(al) - z * math.sin(al), m04.Z_AXE + v * math.sin(al) + z * math.cos(al))
        for i, p in enumerate(assiettes):
            e, s_ = ea[i], sa[i]
            tour = [plat(p, 500, 300)] + [plat(p, R * .62 * math.sin(a_), -R * .30 - R * .42 * math.cos(a_) * 1.0) for a_ in [2.3 + k * .62 for k in range(12)]] + [plat(p, -150, -R + 60, ast["rebord"] + 40)]
            bout = [(s_[0], yk, 740), (xk, yk, 740), (xk, y1, 500)]
            F([(xe4, y1, 560), (xe4, y1, zb1 + 250), (e[0], y1, zb1 + 40), e, (e[0], y1, 5650), (e[0] + 650, y1, 5650), *tour, s_, *bout], bois, **G)
            if i == 1:
                T["vers_assiette"] = [sm, (sm[0], y1, 560), (xe4, y1, 560), (xe4, y1, zb1 + 250), (e[0], y1, zb1 + 40), e, (e[0], y1, 5650), (e[0] + 650, y1, 5650), tour[0]]
                T["assiette"] = [tour[0]] + [plat(p, R * (.62 - .10 * (k % 3)) * math.sin(2.3 + k * .62), -R * .30 - R * (.42 - .06 * (k % 3)) * math.cos(2.3 + k * .62)) for k in range(30)] + [tour[-1]]
                T["vers_crible"] = [tour[-1], s_, *bout, (xk + 820, y1, 280), (xk + 820, y1, ec[2] + 540), (ec[0], y1, ec[2] + 540), ec]
        zc_ = 3690
        T["crible"] = [ec, (ec[0], y1, zc_ + 250), (bo[0] - 60, y1, zc_ - 90), bo]
        haut = dest[2] + 540
        T["vers_secheur"] = [bo, (bo[0], y1, 280), (xv, y1, 280), (xv, y1, haut), (dest[0], y1, haut)] + ([dest, (dest[0], y1, dest[2] - 700), (lisse.x + 150, y1, dest[2] - 900)] if lisse else []) + [es_]
        F([(xk, y1, 500), (xk + 820, y1, 280), (xk + 820, y1, ec[2] + 540), (ec[0], y1, ec[2] + 540), ec, (ec[0], y1, zc_ + 250), (bo[0] - 60, y1, zc_ - 90), *T["vers_secheur"]], bois, **G)
        F([(ec[0] + 200, y1, zc_), pt, (pt[0], yr, 940), (pt[0], yr, 680), (xp, yr, 680), (xp, yr, 440), (xp, y1 + 420, 440), (xe4, y1, 300)], fines, **G)
        F([(bo[0] - 100, y1, zc_), gr, (gr[0], gr[1], 700), (gr[0], yr, 1680), (rc[0], yr, 3190), (rc[0], yr, 2830), (rc[0], rc[1], 2830), rc], fines, **G)
        for i, p in enumerate(presses):
            a = p.port("entree")
            F([(xe4, y1, 560), (xe4, y1, 5250), (a[0], y1, 5080), (a[0], y1, 4560), (a[0], a[1], 4560), a, (a[0], a[1], 700), sp[i], (xc, y1, 435), (xv, y1, 200), (xv, y1, es_[2] + 540), (es_[0], y1, es_[2] + 540), es_], bois, **P)
            F([(a[0], a[1], 60), (max(xb), a[1], 60), (max(xb), y1, 60), (xe3, y1, 60)], fines, **P)
        n_et, lb = cfg["secheur"]["nombre_etages"], d["secheur_long_bande"]
        zz = lambda k: m05.Z0 + 560 + (n_et - 1 - k) * m05.PAS + 90
        pts = [es_]
        for k in range(n_et):
            a, b = (es_[0], sec.x + 450 + lb) if k % 2 == 0 else (sec.x + 450 + lb, sec.x + 1250)
            pts += [(a, y1, zz(k)), (b, y1, zz(k))]
        T["secheur"] = pts + [(ss[0] - 150, y1, 700), ss]
        T["vers_refroidisseur"] = [ss, (x_ref, y1, 200), (x_ref, y1, er[2] + 600), (er[0], y1, er[2] + 600), er]
        T["refroidisseur"] = [er, (er[0], y1, er[2] - 700), (er[0], y1, 1300), (er[0], y1, 900), sr]
        T["retour"] = [sr, (x_tr, y1, 450), (x_tr, y1, 6350), (x3, y1, 6350), (x3, y1, 5880), (x3, yc, 5880), (x3, yc, 5530), (et[0], yc, 5530), (et[0], yc, 5180), (et[0], ya, 5180), et]
        T["tamis"] = [et, (et[0], ya, st[2] + 420), (st[0] - 350, ya, st[2] + 80), st, (ee[0], ya, ee[2] + 160), ee]
        T["enrobeuse"] = [ee, (ee[0], ya, 1900), (ee[0] + 500, ya, 1150), (sx[0] - 200, ya, 1000), sx]
        ex_ = sx[0] + 850
        T["vers_doseuse"] = [sx, (ex_, ya, 200), (ex_, ya, 5900), (rx[0][0], ya, 5900), (rx[0][0], ya, 5000), rx[0]]
        F(T["secheur"] + T["vers_refroidisseur"][1:] + T["refroidisseur"][1:] + T["retour"][1:] + T["tamis"][1:] + T["enrobeuse"][1:], sec_)
        F([pf, (3300, pf[1], pf[2]), (3300, 7600, pf[2]), (3300, 7600, 7300), (mf[0], 7600, 7300), (mf[0], mf[1], 7300), mf, (mf[0], y1, 1600)], fines)
        carton, poudre = (.79, .66, .49), (.90, .89, .84)
        for i, y in enumerate(lignes):
            F([(mag.x + 5800, 800, 1000), (mag.x + 5800, 2100, 1000), (frm[i].x + 460, 2100, 900), (frm[i].x + 460, y, 1050), (rem[i].x + 1000, y, 1050)], carton)
        for k, z in (("guar", 3950), ("zeolite", 3750)):
            a, b = big.port(k), enr.port(k)
            F([(a[0], 1000, 1700), (a[0], 1000, 425), (a[0], 2050, 425), (a[0], 2050, z), (b[0], 2050, z), (b[0], b[1], z), b, (b[0], b[1], 1700), (ee[0] + 120, ya + 700, 1690), (ee[0], ya, 1500)], poudre)
        xo = rem[0].x + 1000
        zo = Z + c["boite"]["hauteur"] / 2
        T["doseuse"] = [rx[0], (xo, ya, 3300), (xo, ya, 2300), (xo, ya, zo), (rem[0].x + 4500, ya, zo)]
        T["regroupeuse"] = [(rem[0].x + 4500, ya, zo), (reg[0].x + 700, ya, zo), (reg[0].x + 2500, ya, zo)]
        xq, zq, dem = pal[0].x + 2650, m11.ZP + 144 + c["colis"]["hauteur"] * 3.5, c["palette"]["hauteur_chargee"] / 2
        T["palettiseur"] = [(reg[0].x + 2500, ya, zo), (pal[0].x + 1000, ya, zo), (pal[0].x + 1000, ya, 3100), (xq - 300, ya - 200, 3100), (xq - 300, ya - 200, zq), (xq, ya, m11.ZP + dem)]
        T["banderoleuse"] = [(xq, ya, m11.ZP + dem), (ban[0].x + 1050, ya, m11.ZP + dem), (ban[0].x + 3200, ya, m11.ZP + dem)]
        qy, zp, g_ = geo.quai, m11.ZP + dem, geo
        ye, p0 = g_.entree[1], g_.places[0]
        T["stockage"] = [(ban[0].x + 3200, ya, zp), (g_.xt, ya, zp), (g_.xt, ye, zp), (g_.xr - 250, ye, zp), (g_.xr + 250, ye, zp), (g_.entree[0], ye, zp), (g_.entree[0], ye, zp + 90), (g_.entree[0], g_.axe, zp + 90), (p0[0], g_.axe, p0[2] + dem + 90), (p0[0], p0[1], p0[2] + dem + 90), (p0[0], p0[1], p0[2] + dem)]
        T["chargement"] = [T["stockage"][-1], T["stockage"][-2], T["stockage"][-3], (g_.depose[0], g_.axe, zp + 90), (g_.depose[0], g_.depose[1], zp + 90), (*g_.depose[:2], zp), (g_.depose[0], qy + 250, zp), (g_.depose[0] + 60, qy, zp), (g_.xn, qy, zp), (g_.xn, qy, m16.Z_PLATEAU + dem),
                           (g_.x_plateau(10), qy, m16.Z_PLATEAU + dem), (g_.x_plateau(10) + 1, qy, m16.Z_PLATEAU + dem + 20), (L + 13330 - 1210 * 10, qy, dem + 25), (L + 13330 - 1210 * 10, qy, dem + 5)]
        F(T["vers_doseuse"] + [(rx[0][0], ya, 1050), (reg[0].x + 1200, ya, 1050), (pal[0].x + 1200, ya, 1050), (pal[0].x + 2650, ya, 1700), (ban[0].x + 1050, ya, 2500), (g_.xt, ya, 1500), (g_.xt, ye, 1500), (g_.entree[0], ye, 1500), (g_.entree[0], g_.axe, 1500), (p0[0], g_.axe, p0[2] + 900), (p0[0], g_.places[1][1], p0[2] + 900), (g_.depose[0], g_.places[1][1], 1500), (g_.depose[0], qy, 1200), (L + 4000, qy, 1200)], fini)
        if len(lignes) > 1:
            F([(rx[0][0], ya, 5000), (rx[1][0], yb, 5080), rx[1], (rx[1][0], yb, 1050), (reg[1].x + 1200, yb, 1050), (pal[1].x + 1200, yb, 1050), (pal[1].x + 2650, yb, 1700), (ban[1].x + 1050, yb, 2500), (g_.xt, yb, 1500), (g_.xt, ye, 1500)], fini)
        for f in self.flux:
            f["matiere"] = f["couleur"] in (bois, sec_, fini)
        self.auto = m16.animation(cfg, geo, lignes, ban[0].x + 2100)
        self._cotes(y1, ya)
        self._reperes()
        det = m04a.detail_moule(cfg, d)
        det.hors_liste = True
        self.cache = Pose(det)

    def parcours(self, variante, amont, plat=False):
        """Chemin de la matière, de la réception au camion : lignes brisées, chaque tronçon commun n'étant tracé qu'une fois.

        plat=True : projection au sol, pour la vue en plan.
        """
        faits, lignes = [], []
        for f in self.flux:
            if not f["matiere"] or variante not in f.get("variante", variante) or f.get("amont", amont) != amont:
                continue
            suite = []
            for a, b in zip(f["pts"], f["pts"][1:]):
                a, b = np.array(a, float), np.array(b, float)
                if plat:
                    a[2] = b[2] = 0
                l = np.linalg.norm(b - a)
                if l < 1:
                    continue
                u, reste = (b - a) / l, [(0.0, l)]
                for c, e in faits:
                    t = [(q - a) @ u for q in (c, e)]
                    if all(np.linalg.norm(q - a - k * u) < 60 for q, k in zip((c, e), t)):
                        t0, t1 = min(t), max(t)
                        reste = [(x, y) for i, j in reste for x, y in ((i, min(j, t0)), (max(i, t1), j)) if y - x > 60]
                for i, j in reste:
                    p, q = a + i * u, a + j * u
                    if suite and np.linalg.norm(suite[-1] - p) < 1:
                        suite.append(q)
                    else:
                        if suite:
                            lignes.append(suite)
                        suite = [p, q]
                    faits.append((p, q))
            if suite:
                lignes.append(suite)
        return [[[round(float(v)) for v in p] for p in l] for l in lignes]

    def _reperes(self):
        """Repère de nomenclature : numéro d'étape puis rang, par exemple 09.02. Les convoyeurs portent le 12."""
        self.reperes, n = {}, {}
        vus = {p.m.ident: p for p in reversed(self.poses)}
        for p in sorted((vus[i] for i in dict.fromkeys(q.m.ident for q in self.poses)), key=lambda p: (p.m.etape, p.liaison)):
            if p.m.ident in ("hall", "exterieur"):
                continue
            n[p.m.etape] = n.get(p.m.etape, 0) + 1
            self.reperes[p.m.ident] = f"{p.m.etape:02d}.{n[p.m.etape]:02d}"

    def _cotes(self, y1, y2):
        """Cotes du plan : liste de chaînes. Une chaîne a un axe, une position et des bornes, en mm."""
        h = self.cfg["hall"]
        L, W = h["longueur"], h["largeur"]
        emp = lambda p: p.emprise()
        dedans = [p for p in self.presents() if not p.liaison and p.m.ident not in ("hall", "exterieur") and 0 <= emp(p)[0] and emp(p)[3] <= W and emp(p)[1] <= L]

        def suite(ps, k, fin):
            """Bornes successives : allée, machine, allée, machine…"""
            r = [0]
            for a, b in sorted((emp(p)[k], emp(p)[k + 1]) for p in ps):
                if a > r[-1] + 1:
                    r += [a, b]
                else:
                    r[-1] = max(r[-1], b)
            return [round(v) for v in r + ([fin] if fin > r[-1] + 1 else [])]
        fond = [p for p in dedans if emp(p)[2] < y1 < emp(p)[3] or (p.m.ident in ("broyeur", "presse") and abs(p.y - y1) < 3000)]
        avant = [p for p in dedans if emp(p)[2] < y2 < emp(p)[3]]
        r1 = (min(emp(p)[2] for p in fond), max(emp(p)[3] for p in fond))
        r2 = (min(emp(p)[2] for p in avant if p.m.ident not in ("stockage_palettes", "chargeur")), max(emp(p)[3] for p in avant if p.m.ident not in ("stockage_palettes", "chargeur")))
        self.cotes = [
            dict(axe="x", pos=-2500, bornes=[0, L], nom="Hall", principal=True),
            dict(axe="x", pos=-1200, bornes=suite(avant, 0, L), nom="Rangée avant"),
            dict(axe="x", pos=W + 900, bornes=suite(fond, 0, L), nom="Rangée du fond"),
            dict(axe="y", pos=L + 3200, bornes=[0, W], nom="Hall", principal=True),
            dict(axe="y", pos=L + 1600, bornes=[0, round(r2[0]), round(r2[1]), round(r1[0]), round(r1[1]), W], nom="Rangées et allées", principal=True),
        ]
        self.axes = [dict(y=y1, nom="Axe rangée du fond"), dict(y=y2, nom="Axe rangée avant")]

    def presents(self, variante=None, amont=None):
        v = variante or self.cfg["formation"]["variante"]
        a = amont or self.cfg["stockage_amont"]["mode"]
        return [p for p in self.poses if p.present(v, a)]


def assemblage(ligne, variante=None, amont=None):
    """Assemblage CadQuery complet, une machine par sous-ensemble."""
    from common.export import assemblage as un
    tout, vus, cache = cq.Assembly(name="ligne_wood_pearl"), {}, {}
    for p in ligne.presents(variante, amont):
        k = vus[p.m.ident] = vus.get(p.m.ident, 0) + 1
        a = cache.setdefault(p.m.ident, un(p.m))
        tout.add(a, name=f"{p.m.ident}_{k}", loc=cq.Location(cq.Vector(p.x, p.y, 0)))
    return tout


if __name__ == "__main__":
    l = Ligne(charger())
    for p in l.presents():
        e = p.emprise()
        print(f"{p.m.nom:45s} x {e[0] / 1000:7.2f} → {e[1] / 1000:6.2f}   y {e[2] / 1000:6.2f} → {e[3] / 1000:6.2f}   h {e[5] / 1000:5.2f} m")
