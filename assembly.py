"""Implantation de toute la ligne. Repère : x = 0 au mur gauche, y = 0 au mur avant, z = 0 au sol, en mm."""
import functools
import sys
import cadquery as cq
import numpy as np
from common import bilan
from common.config import avec, charger
from machines import (m01_reception_silo as m01, m02_broyeur as m02, m03_melangeur as m03, m04a_presse_rouleaux as m04a,
                      m04b_extrusion_spheronisation as m04b, m04c_granulation as m04c, m05_secheur as m05, m06_refroidisseur as m06, m07_tamis as m07, m08_enrobeuse as m08, m08b_big_bags as m08b,
                      m09_remplissage as m09, m09a_formeuse_cartons as m09a, m10_regroupeuse as m10, m11_palettiseur as m11, m12_convoyeurs as t, m13_aspiration as m13,
                      m13b_etincelles as m13b, m14_hall as m14, m15_laboratoire as m15, m16_reserves as m16)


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
        y1, y2 = h["y_rangee_1"], h["y_rangee_2"]
        S, D = dict(amont="silos"), dict(amont="liaison_directe")
        A, B, C, BC = (dict(variante=v) for v in ("a", "b", "c", "bc"))

        # ---------- machines, dans l'ordre du flux ----------
        fos = self.ajoute(m01.fosse(cfg, d), I["fosse_reception"], y1, "Réception", **S)
        amo = self.ajoute(m01.stockage_amont(cfg, d), I["stockage_amont"], y1, "Stockage 24 h", **S)
        pel = self.ajoute(m01.liaison_pellets(cfg, d), I["fosse_reception"] + 9000, y1, "Ligne de pellets", **D)
        sil = self.ajoute(m01.silo_tampon(cfg, d), I["silo_tampon"], y1, "Silo tampon")
        bro = m02.construire(cfg, d)
        n = d["nb_broyeurs"]
        nl = -(-n // len(I["broyeurs"]))
        ybs = [y1 + (j - (nl - 1) / 2) * 3200 for j in range(nl)]
        broyeurs = [self.ajoute(bro, I["broyeurs"][k % len(I["broyeurs"])], ybs[k // len(I["broyeurs"])], "Broyeurs") for k in range(n)]
        bs = [self.ajoute(bro, I["broyeur_secours"]["x"] + k * 2600, I["broyeur_secours"]["y"], "Broyeurs") for k in range(cfg["broyeur"]["secours"])]
        mel = self.ajoute(m03.construire(cfg, d), I["melangeur"], y1, "Mélangeur")
        pre = m04a.construire(cfg, d)
        pre.detail = "detail_moule"
        ecart = 1960
        np_ = cfg["formation"]["a_presse"]["nombre"]
        presses = [self.ajoute(pre, I["formation"], y1 + (k - (np_ - 1) / 2) * 2 * ecart, "Presses à rouleaux", **A) for k in range(np_)]
        ext, ne = m04b.extrudeuse(cfg, d), cfg["formation"]["b_extrusion"]["nombre_extrudeuses"]
        extr = [self.ajoute(ext, I["formation"], y1 + (k - (ne - 1) / 2) * 2 * ecart, "Extrudeuses", **B) for k in range(ne)]
        sph = self.ajoute(m04b.spheroniseurs(cfg, d), I["spheroniseurs"], y1, "Sphéroniseurs", **BC)
        sec = self.ajoute(m05.construire(cfg, d), I["secheur"], y1, "Sécheur")
        ref = self.ajoute(m06.construire(cfg, d), I["refroidisseur"], y1, "Refroidisseur")
        tam = self.ajoute(m07.construire(cfg, d), I["tamis"], y2, "Tamis")
        enr = self.ajoute(m08.construire(cfg, d), I["enrobeuse"], y2, "Enrobeuse")
        big = self.ajoute(m08b.construire(cfg, d), I["big_bags"], 0, "Big bags guar et zéolite")
        self.ajoute(m09a.magasin(cfg, d), I["magasin_cartons"], 0, "Boîtes à plat")
        frm = self.ajoute(m09a.formeuse(cfg, d), I["formeuse"], y2, "Formeuse")
        rem = self.ajoute(m09.construire(cfg, d), I["remplissage"], y2, "Remplissage")
        reg = self.ajoute(m10.construire(cfg, d), I["regroupeuse"], y2, "Regroupeuse")
        pal = self.ajoute(m11.construire(cfg, d), I["palettiseur"], y2, "Palettiseur")
        ban = self.ajoute(m11.banderoleuse(cfg, d), I["banderoleuse"], y2, "Banderoleuse")
        self.ajoute(m14.stockage(cfg, d), 0, 0, "Stockage et quais")
        self.ajoute(m14.chariot(cfg, d), 31400, 8900)
        self.ajoute(m15.construire(cfg, d), I["laboratoire"], 0, "Laboratoire")
        self.ajoute(m14.utilites(cfg, d), I["utilites"], 0, "Électricité et air")
        gre = self.ajoute(m13b.groupe(cfg, d), I["groupe_extinction"], h["largeur"], "Extinction")
        R = cfg["reserves"]
        self.ajoute(m16.reserve("reserve_presse", "Emplacement réservé, 3e presse à rouleaux", 4, pre, "Place pour une presse de plus, à décider après l'essai de pressage",
                                {"À ajouter": "une prolongation de la vis d'amenée et une bande de sortie", "Condition": "variante a seulement"}), R["presse_3"]["x"], R["presse_3"]["y"], "Réservé : 3e presse", **A)
        gra = m04c.construire(cfg, d, dict(ext.ports))
        for p in extr:
            self.ajoute(gra, p.x, p.y, "Presses à granuler", **C)
        fil = self.ajoute(m13.filtre(cfg, d), I["filtre"], h["largeur"] + 3600, "Filtre à manches")

        # ---------- farine : réception → silo tampon ----------
        zs = amo.m.hauteur_entree
        ps, e1, e2 = sil.port("entree"), amo.port("entree1"), amo.port("entree2")
        xr = amo.emprise()[0] - 650
        el0 = self.lien(t.elevateur("elev_reception", "Élévateur de réception", xr, y1, 550, zs + 1000, "Monte la farine vers les silos amont", 11, dehors=True), **S)
        f = fos.port("sortie")
        self.lien(t.vis("vis_reception", "Transporteur de la fosse", (f[0] + 20, y1, 420), (xr - 330, y1, 420), 160, 0, "Relie la fosse à l'élévateur", sol=True, moteur=None), **S)
        so = el0.port("sortie")
        x_am = I["stockage_amont"]
        self.lien(t.vis("vis_repartition", "Transporteur de répartition", (so[0] + 20, y1, so[2] - 60), (x_am + 100, y1, so[2] - 60), 170, 5.5, "Amène la farine au-dessus des silos", moteur="fin"), **S)
        dv = self.lien(t.vis("vis_silos", "Transporteur de remplissage des silos", (x_am, e1[1] - 150, so[2] - 420), (x_am, e2[1] + 150, so[2] - 420), 170, 5.5, "Remplit les deux silos"), **S)
        self.lien(t.goulottes("goul_silos", "Goulottes des silos amont", [((x_am, y1, so[2] - 225), (x_am, y1, so[2] - 255)),
                              ((x_am, e1[1], so[2] - 585), e1), ((x_am, e2[1], so[2] - 585), e2)], 150, "Chute vers les silos"), **S)
        xe1 = sil.emprise()[0] - 900
        el1 = self.lien(t.elevateur("elev_tampon", "Élévateur du silo tampon", xe1, y1, 500, ps[2] + 1800, "Remplit le silo tampon", 7.5, dehors=True))
        self.lien(t.vis("convoyeur_amont", "Convoyeur du stockage amont", (x_am - 300, y1, 520), (xe1 - 330, y1, 520), 210, 7.5, "Amène la farine des silos amont au silo tampon", sol=True), **S)
        pp = pel.port("sortie")
        self.lien(t.vis("convoyeur_pellets", "Convoyeur de liaison directe", (pp[0] - 300, y1, 1290), (xe1 - 330, y1, 520), 210, 7.5, "Amène la farine de la ligne de pellets", sol=True, supports=(.35, .75), prix=(12, 30)), **D)
        q = el1.port("sortie")
        self.lien(t.goulottes("goul_tampon", "Goulotte du silo tampon", [((q[0], y1, q[2]), ps)], 150, "Chute dans le silo tampon"))

        # ---------- silo tampon → broyeurs → mélangeur ----------
        sv = sil.port("sortie")
        el2 = self.lien(t.elevateur("elev_broyeurs", "Élévateur des broyeurs", m01.X_ELEVATEUR, y1, sv[2], 4950, "Alimente les broyeurs", 5.5, dehors=True))
        q, zb = el2.port("sortie"), 4720
        ent = [p.port("entree") for p in broyeurs]
        self.lien(t.vis("vis_broyeurs", "Vis de répartition des broyeurs", (q[0] + 20, y1, zb), (max(e[0] for e in ent) + 250, y1, zb), 170, 5.5, "Répartit la farine entre les broyeurs", supports=(.35, .65, .95), moteur="fin"))
        self.lien(t.goulottes("goul_broyeurs", "Goulottes des broyeurs", [((e[0], y1, zb - 160), e) for e in ent], 120, "Alimente chaque broyeur"))
        xe3 = 7780
        xs = [p.port("sortie")[0] for p in broyeurs]
        yb = [p.port("sortie")[1] for p in broyeurs]
        xb = [p.port("bavures")[0] for p in presses]
        l = 170
        sorties = [p.port("sortie") for p in broyeurs + bs]
        can = [(min(xs) - l, xe3 + 400, y1 - l, y1 + l)]
        for x in sorted({q[0] for q in sorties}):
            ys = [q[1] for q in sorties if q[0] == x]
            can += [(x - l, x + l, min(ys) - l, y1 - l)] * (min(ys) < y1) + [(x - l, x + l, y1 + l, max(ys) + l)] * (max(ys) > y1)
        can_b = [(xe3 + 400, max(xb) + l, y1 - l, y1 + l)] + [(max(xb) - l, max(xb) + l, a, b) for a, b in ((y1 - ecart - l, y1 - l), (y1 + l, y1 + ecart + l))]
        self.lien(t.caniveau("caniveau_broyeurs", "Vis de collecte des broyeurs", can, None, "Ramène la farine broyée vers le mélangeur", 5.5))
        self.lien(t.caniveau("caniveau_bavures", "Vis de retour des bavures", can_b, None, "Renvoie les bavures des presses au mélangeur", 4), **A)
        el3 = self.lien(t.elevateur("elev_melangeur", "Élévateur du mélangeur", xe3, y1, -150, 4300, "Alimente le mélangeur", 5.5, z_pied=-450))
        q, pm = el3.port("sortie"), mel.port("entree")
        self.lien(t.goulottes("goul_melangeur", "Goulotte du mélangeur", [((q[0], y1, q[2]), pm)], 150, "Chute dans le mélangeur"))

        # ---------- mélangeur → formation des billes ----------
        sm = mel.port("sortie")
        xe4 = mel.emprise()[1] + 720
        el4 = self.lien(t.elevateur("elev_formation", "Élévateur de formation", xe4, y1, 560, 5250, "Monte le mélange vers les presses ou les extrudeuses", 5.5))
        self.lien(t.vis("vis_melange", "Vis de sortie du mélangeur", (sm[0] - 220, y1, 560), (xe4 - 330, y1, 560), 170, 3, "Relie le mélangeur à l'élévateur", sol=True))
        self.lien(t.goulottes("goul_melange", "Goulotte de sortie du mélangeur", [((sm[0], y1, sm[2] + 20), (sm[0], y1, 700))], 130, "Chute vers la vis"))
        q = el4.port("sortie")
        for suf, mach, opt in (("a", presses, A), ("b", extr, BC)):
            es = [p.port("entree") for p in mach]
            xf, z1 = es[0][0], 5080
            self.lien(t.vis(f"vis_amenee_{suf}", "Vis d'amenée", (q[0] + 20, y1, z1), (xf + 200, y1, z1), 160, 3, "Amène le mélange au-dessus des machines", supports=(.6,), moteur="fin"), **opt)
            z2 = 4560
            self.lien(t.vis(f"vis_partage_{suf}", "Vis de partage", (xf, es[0][1] - 200, z2), (xf, es[-1][1] + 200, z2), 160, 3, "Partage le mélange entre les machines", supports=(.2, .8)), **opt)
            self.lien(t.goulottes(f"goul_formation_{suf}", "Goulottes d'alimentation", [((xf, y1, z1 - 155), (xf, y1, z2 + 165))] + [((xf, e[1], z2 - 155), e) for e in es], 125, "Alimente chaque machine"), **opt)

        # ---------- formation → sécheur → refroidisseur ----------
        es_ = sec.port("entree")
        xv = I["secheur"] - 850
        so = [p.port("sortie") for p in presses]
        xc = so[0][0] + 60
        for i, p in enumerate(so):
            s = 1 if p[1] < y1 else -1
            self.lien(t.bande(f"bande_presse_{i + 1}", f"Bande de sortie de presse {i + 1}", (xc, p[1] - s * 350, 420), (xc, y1 - s * 380, 420), 400, "Reprend les billes sous la presse", 0.75, sol=True, moteur_fin=False), **A)
        self.lien(t.elevateur_z("z_secheur_a", "Élévateur en Z du sécheur", (xc, y1, 335), xv, es_[2] + 330, es_, "Dépose les billes humides dans le sécheur", charge=290), **A)
        se = [p.port("sortie") for p in extr]
        for i, p in enumerate(se):
            s = 1 if p[1] < y1 else -1
            self.lien(t.bande(f"bande_extrudeuse_{i + 1}", f"Bande de sortie de formation {i + 1}", (p[0] + 560, p[1], 420), (p[0] + 560, y1 - s * 380, 420), 400, "Reprend la pâte ou les granulés coupés", 0.75, sol=True, moteur_fin=False), **BC)
        self.lien(t.goulottes("goul_extrudeuses", "Goulottes de sortie de formation", [((p[0], p[1], p[2]), (p[0] + 520, p[1], 440)) for p in se], 60, "Glissière vers la bande"), **BC)
        pe = sph.port("entree")
        self.lien(t.elevateur_z("z_spheroniseurs", "Élévateur en Z des sphéroniseurs", (se[0][0] + 560, y1, 335), se[0][0] + 1130, pe[2] + 420, pe, "Alimente les sphéroniseurs", charge=290), **BC)
        ps_ = sph.port("sortie")
        self.lien(t.elevateur_z("z_secheur_b", "Élévateur en Z du sécheur", (ps_[0] + 240, y1, 200 + 135), xv, es_[2] + 330, es_, "Dépose les billes humides dans le sécheur"), **BC)
        ss, er = sec.port("sortie"), ref.port("entree")
        self.lien(t.elevateur_z("z_refroidisseur", "Élévateur en Z du refroidisseur", (ss[0] - 100, y1, 335), I["refroidisseur"] - 480, er[2] + 420, er, "Amène les billes sèches au refroidisseur"))

        # ---------- refroidisseur → rangée 2 ----------
        sr, et = ref.port("sortie"), tam.port("entree")
        x3, yc = sr[0] + 1900, 9400
        self.lien(t.elevateur_z("z_transfert", "Élévateur en Z de transfert", (sr[0], y1, sr[2] - 60), x3 - 700, 6150, (x3, y1, 5920), "Monte les billes vers la bande de transfert"))
        self.lien(t.bande("bande_transfert_1", "Bande de transfert 1", (x3, y1 + 250, 5850), (x3, yc - 200, 5850), 450, "Traverse l'allée centrale", 1.1, n_sup=3))
        self.lien(t.bande("bande_transfert_2", "Bande de transfert 2", (x3 + 250, yc, 5500), (et[0] - 200, yc, 5500), 450, "Ramène les billes au début de la rangée avant", 3, prix=(18, 40)))
        self.lien(t.bande("bande_transfert_3", "Bande de transfert 3", (et[0], yc + 250, 5150), (et[0], et[1] - 150, 5150), 450, "Alimente le tamis", 1.1, n_sup=3))
        self.lien(t.goulottes("goul_tamis", "Goulotte du tamis", [((et[0], et[1], 5000), et)], 150, "Chute vers le tamis"))
        pf, mf = tam.port("fines"), mel.port("fines")
        self.lien(t.pneumatique("retour_fines", "Retour pneumatique des fines", [pf, (3300, pf[1], pf[2]), (3300, 7100, pf[2]), (3300, 7100, 6350), (3300, 10400, 6350), (mf[0], 10400, 6350), (mf[0], mf[1], 6350), (mf[0], mf[1], mf[2]), (mf[0], mf[1] - 60, mf[2])], 65, "Renvoie les fines du tamis au mélangeur"))
        st, ee = tam.port("sortie"), enr.port("entree")
        self.lien(t.couloir_vibrant("couloir_enrobeuse", "Couloir vibrant de l'enrobeuse", (st[0] - 60, y2, st[2] + 110), (ee[0] + 120, y2, ee[2] + 90), "Amène les billes tamisées à l'enrobeuse"))
        sx, rx = enr.port("sortie"), rem.port("entree")
        self.lien(t.elevateur_z("z_remplissage", "Élévateur en Z du remplissage", (sx[0], y2, sx[2] - 60), sx[0] + 850, rx[2] + 350, rx, "Remplit la trémie des boîtes"))

        # ---------- big bags → doseurs de l'enrobeuse ----------
        for k, (ident, nom, z) in enumerate((("guar", "Transfert de gomme guar", 3750), ("zeolite", "Transfert de zéolite", 3550))):
            self.lien(m08b.transfert(cfg, d, f"transfert_{ident}", nom, big.port(ident), enr.port(ident), z, 2050))

        # ---------- emballage ----------
        c, Z = cfg["emballage"], m09.Z
        self.lien(t.rouleaux("rouleaux_formeuse", "Convoyeur de boîtes vides", frm.port("sortie")[0], rem.x, y2, c["boite"]["longueur"] + 60, Z, "Amène les boîtes vides au remplissage"))
        self.lien(t.rouleaux("rouleaux_boites", "Convoyeur à boîtes", rem.port("sortie")[0], reg.port("entree")[0], y2, c["boite"]["longueur"] + 60, Z, "Amène les boîtes à la regroupeuse"))
        self.lien(t.rouleaux("rouleaux_colis", "Convoyeur à colis", reg.port("sortie")[0], pal.port("entree")[0], y2, c["colis"]["largeur"] + 60, Z, "Amène les colis au palettiseur"))
        self.lien(t.rouleaux("rouleaux_palettes", "Convoyeur à palettes", pal.port("sortie")[0] + 45, ban.port("entree")[0], y2, 960, m11.ZP, "Amène la palette à la banderoleuse", True))
        self.lien(t.rouleaux("rouleaux_sortie", "Convoyeur de sortie", ban.port("sortie")[0], ban.port("sortie")[0] + 1400, y2, 960, m11.ZP, "Attente du chariot", True))

        # ---------- aspiration et air chaud ----------
        q = d["aspiration"]
        comm = [(p.port("asp"), q["broyeurs"] / n) for p in broyeurs + bs] + [(mel.port("asp"), q["melangeur"]), (ref.port("asp"), q["refroidisseur"]), (tam.port("asp"), q["tamis"]),
                (enr.port("asp"), q["enrobeuse"]), (rem.port("asp"), q["remplissage"])]
        xf = 12750
        for suf, mach, opt in (("a", presses, A), ("b", extr, BC)):
            r = m13.reseau(cfg, d, comm + [(p.port("asp"), q["formation"] / len(mach)) for p in mach], xf, fil.port("entree"))
            r.ident = f"reseau_aspiration_{suf}"
            self.lien(r, **opt)
            rayon, z_asp = r.rayon, r.z_conduit
        self.lien(m13.air_chaud(cfg, d, sec.port("air_chaud")), etiquette="Air chaud")
        self.lien(m13.cheminees(cfg, d, [(a + sec.x, b + sec.y, z) for a, b, z in sec.m.cheminees], sec.m.r_cheminee))

        # ---------- détection d'étincelles et extinction ----------
        ya, ym = y1 - 160, h["largeur"] - 450
        x_ref, x_tr = I["refroidisseur"] - 480, x3 - 700
        self.points_etincelles = [("silo tampon", m01.X_ELEVATEUR, ya, 1500, 4300), ("broyeurs", xe3, ya, 1400, 3500), ("mélangeur", xe4, ya, 1500, 4000),
                                  ("sécheur", x_ref, y1 - 210, 900, 3200), ("refroidisseur", x_tr, y1 - 210, 900, 4200)]
        self.lien(m13b.detection(cfg, d, self.points_etincelles, (xf, z_asp, rayon, 11900, h["largeur"] - 1700), ym, gre.port("eau")[0]), etiquette="Détection d'étincelles")

        # ---------- alimentation du broyeur de secours ----------
        for k, p in enumerate(bs):
            e, zv = p.port("entree"), 4230
            self.lien(t.vis(f"vis_secours_{k + 1}", "Vis du broyeur de secours", (e[0], y1 - 180, zv), (e[0], e[1] + 180, zv), 115, 2.2, "Amène la farine au broyeur de secours", supports=(.45, .9)))
            self.lien(t.goulottes(f"goul_secours_{k + 1}", "Goulottes du broyeur de secours", [((e[0], y1, zb - 160), (e[0], y1, zv + 120)), ((e[0], e[1], zv - 110), e)], 100, "Alimente le broyeur de secours"))

        # ---------- bâtiment ----------
        self.ajoute(m14.hall(cfg, d, [(a, b, c_, e) for a, b, c_, e in can + can_b] + [(xe3 - 340, xe3 + 340, y1 - 220, y1 + 220)]))
        ex = fil.emprise()
        zones = [(ex[0] - 1200, I["filtre"] + 4700, ex[3] + 300, ex[3] + 8300)]
        self.zones_interdites = zones
        xg, xd = I["fosse_reception"] - 3500, h["longueur"] + 15000
        self.ajoute(m14.exterieur(cfg, d, zones, (xg, xd, -5000, zones[0][3] + 1500)))

        # ---------- trajet des billes, pour l'animation ----------
        bois, sec_, fini, fines = (.95, .86, .68), (.93, .70, .38), (1, 1, 1), (.95, .45, .15)
        F = lambda pts, coul, **k: self.flux.append(dict(pts=[list(map(round, p)) for p in pts], couleur=coul, **k))
        ze = lambda p, z: (p[0], p[1], z)
        F([fos.port("entree"), f, (xr, y1, 420), (xr, y1, zs + 1000), (x_am, y1, zs + 940), (x_am, e1[1], zs + 580), (x_am, e1[1], 900), (x_am, y1, 520), (xe1, y1, 520)], bois, **S)
        F([(x_am, y1, zs + 940), (x_am, e2[1], zs + 580), (x_am, e2[1], 900), (x_am, y1, 520)], bois, **S)
        F([(pp[0] - 1200, y1, 2750), (pp[0], y1, 2750), pp, (xe1, y1, 520)], bois, **D)
        F([(xe1, y1, 520), (xe1, y1, ps[2] + 1800), ps, (sil.x, y1, 850), (-1450, y1, 850), (-1450, y1, 4950), (min(xs), y1, zb)], bois)
        for p in broyeurs:
            a, b = p.port("entree"), p.port("sortie")
            F([(min(xs), y1, zb), (a[0], y1, zb), a, b, ze(b, 60), (b[0], y1, 60), (xe3, y1, 60)], bois)
        F([(xe3, y1, 60), (xe3, y1, 4300), pm, (pm[0], y1, 1500), (sm[0], y1, 1500), sm, (sm[0], y1, 560), (xe4, y1, 560), (xe4, y1, 5250)], bois)
        for i, p in enumerate(presses):
            a = p.port("entree")
            F([(xe4, y1, 5250), (a[0], y1, 5080), (a[0], y1, 4560), (a[0], a[1], 4560), a, (a[0], a[1], 700), so[i], (xc, y1, 435), (xv, y1, 200), (xv, y1, es_[2] + 540), (es_[0], y1, es_[2] + 540), es_], bois, **A)
            F([(a[0], a[1], 60), (max(xb), a[1], 60), (max(xb), y1, 60), (xe3, y1, 60)], fines, **A)
        for i, p in enumerate(extr):
            a = p.port("entree")
            F([(xe4, y1, 5250), (a[0], y1, 5080), (a[0], y1, 4560), (a[0], a[1], 4560), a, (a[0], a[1], 1150), (se[i][0], a[1], 1150), se[i], (se[i][0] + 560, a[1], 430), (se[i][0] + 560, y1, 430),
               (se[i][0] + 1130, y1, 200), (se[i][0] + 1130, y1, pe[2] + 600), (pe[0], y1, pe[2] + 600), pe, (pe[0], a[1] - 300, 2060), (pe[0], a[1] - 300, 950), (sph.x + 1700, a[1] - 300, 400), (sph.x + 1700, y1, 400), ps_, (xv, y1, 200), (xv, y1, es_[2] + 540), (es_[0], y1, es_[2] + 540), es_], bois, **BC)
        z = lambda k: 700 + 500 + (cfg["secheur"]["nombre_etages"] - 1 - k) * 1080 + 170
        lb, pts = d["secheur_long_bande"], [es_]
        for k in range(cfg["secheur"]["nombre_etages"]):
            a, b = (es_[0], sec.x + 450 + lb) if k % 2 == 0 else (sec.x + 450 + lb, sec.x + 1250)
            pts += [(a, y1, z(k)), (b, y1, z(k))]
        F(pts + [ss, (I["refroidisseur"] - 480, y1, 200), (I["refroidisseur"] - 480, y1, er[2] + 600), (er[0], y1, er[2] + 600), er, (er[0], y1, 700), sr, (x3 - 700, y1, 450), (x3 - 700, y1, 6350), (x3, y1, 6350),
                 (x3, y1, 5880), (x3, yc, 5880), (x3, yc, 5530), (et[0], yc, 5530), (et[0], yc, 5180), (et[0], et[1], 5180), et, (et[0], y2, 3080), st, ee, (ee[0], y2, 1000), (sx[0], y2, 900)], sec_)
        F([pf, (3300, pf[1], pf[2]), (3300, 7100, pf[2]), (3300, 7100, 6350), (3300, 10400, 6350), (mf[0], 10400, 6350), (mf[0], mf[1], 6350), mf, (mf[0], y1, 1600)], fines)
        xz = sx[0] + 850
        carton, poudre = (.79, .66, .49), (.90, .89, .84)
        F([(I["magasin_cartons"] + 2300, 800, 1000), (I["magasin_cartons"] + 2300, 2000, 1000), (frm.x + 460, 2000, 900), (frm.x + 460, y2, 1050), (rem.x + 1000, y2, 1050)], carton)
        for k, z in (("guar", 3750), ("zeolite", 3550)):
            a, b = big.port(k), enr.port(k)
            F([(a[0], 1000, 1700), (a[0], 1000, 425), (a[0], 2050, 425), (a[0], 2050, z), (b[0], 2050, z), (b[0], b[1], z), b, (b[0], b[1], 1700), (ee[0] + 120, y2 + 700, 1690), (ee[0], y2, 1500)], poudre)
        F([(sx[0], y2, 900), sx, (xz, y2, 200), (xz, y2, rx[2] + 550), (rx[0], y2, rx[2] + 550), rx, (rx[0], y2, 1050), (reg.x + 1200, y2, 1050), (pal.x + 1200, y2, 1050), (pal.x + 2650, y2, 1700),
           (ban.x + 1050, y2, 2500), (ban.x + 3300, y2, 1500), (ban.x + 3300, m14.quais(cfg)[0], 1200), (h["longueur"] + 4000, m14.quais(cfg)[0], 1200)], fini)
        for f in self.flux:
            f["matiere"] = f["couleur"] in (bois, sec_, fini)
        self._cotes(y1, y2)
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
        dedans = [p for p in self.presents() if not p.liaison and p.m.ident not in ("hall", "exterieur", "chariot") and 0 <= emp(p)[0] and emp(p)[3] <= W and emp(p)[1] <= L]

        def suite(ps, k, fin):
            """Bornes successives : allée, machine, allée, machine…"""
            r = [0]
            for a, b in sorted((emp(p)[k], emp(p)[k + 1]) for p in ps):
                if a > r[-1] + 1:
                    r += [a, b]
                else:
                    r[-1] = max(r[-1], b)
            return [round(v) for v in r + ([fin] if fin > r[-1] + 1 else [])]
        fond = [p for p in dedans if emp(p)[2] < y1 < emp(p)[3] or (p.m.ident in ("broyeur", "presse", "extrudeuse", "granuleuse") and abs(p.y - y1) < 3000)]
        avant = [p for p in dedans if emp(p)[2] < y2 < emp(p)[3]]
        r1 = (min(emp(p)[2] for p in fond), max(emp(p)[3] for p in fond))
        r2 = (min(emp(p)[2] for p in avant if p.m.ident != "stockage_palettes"), max(emp(p)[3] for p in avant if p.m.ident != "stockage_palettes"))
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
