"""Images photoréalistes avec Blender (Cycles).

Préparation : pip install bpy, puis python rendus/scene.py avec l'environnement du projet.
Usage : python rendus/rendu.py vue1 vue2… [--essai]   (sans nom : toutes les vues ; --essai : petite image rapide)
"""
import math
import os
import sys
import time
import bpy
import numpy as np
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
L, W, H = 56.0, 24.0, 10.0
# nom : position de l'œil, point visé, focale (mm), calques cachés, options
VUES = {
    "1_ensemble": dict(o=(-13, -33, 27), c=(27, 11.5, 1.2), f=38, cache=("murav", "murg", "toit"), jour=1),
    "2_allee": dict(o=(11.2, 13.15, 1.72), c=(30, 13.0, 2.35), f=24, net=9, billes=15),
    "3_assiettes": dict(o=(15.2, 10.9, 3.7), c=(22.6, 17.4, 3.1), f=27, net=9, billes=16),
    "4_assiette_pres": dict(o=(20.6, 13.35, 3.15), c=(23.0, 17.2, 2.75), f=34, net=4.4, billes=9),
    "5_broyage": dict(o=(.9, 11.6, 3.5), c=(4.3, 17.0, 1.25), f=25, net=6),
    "6_secheur": dict(o=(38.6, 10.2, 4.7), c=(44.6, 17.2, 3.3), f=23, net=8, billes=14),
    "7_conditionnement": dict(o=(20.9, 2.75, 2.35), c=(23.5, 5.6, 1.1), f=24, net=3.6, billes=8),
    "8_expedition": dict(o=(35.4, .75, 4.3), c=(45.5, 6.4, 2.7), f=22, net=9),
    "11_echangeur": dict(o=(55.3, 14.5, 4.1), c=(52.9, 17.2, 3.75), f=20, net=3.4, billes=8, cache=("coupe6",)),
    "9_chaufferie": dict(o=(64, 46, 12), c=(33, 27.5, 4.2), f=36, cache=(), jour=1, dehors=1, soleil=62),
    "10_silos": dict(o=(-37, 1.5, 7), c=(-10, 17.8, 5.2), f=32, cache=(), jour=1, dehors=1),
}


def noeuds(nom):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    return m, n, l, n["Principled BSDF"]


def materiau(nom, rvb, metal, rug, alpha):
    """Matière PBR : arêtes arrondies, usure et bruit de surface selon la famille."""
    m, n, l, b = noeuds(nom)
    lin = [((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in rvb]
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rug
    geo = n.new("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]

    def bruit(ech, detail=3, vec=None):
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = ech
        t.inputs["Detail"].default_value = detail
        l.new(vec or pos, t.inputs["Vector"])
        return t.outputs["Fac"]

    def plage(x, a0, a1, b0, b1):
        t = n.new("ShaderNodeMapRange")
        for i, v in enumerate((a0, a1, b0, b1)):
            t.inputs[i + 1].default_value = v
        l.new(x, t.inputs[0])
        return t.outputs[0]

    def melange(x, c0, c1):
        t = n.new("ShaderNodeMix")
        t.data_type = "RGBA"
        l.new(x, t.inputs[0])
        t.inputs[6].default_value, t.inputs[7].default_value = (*c0, 1), (*c1, 1)
        l.new(t.outputs[2], b.inputs["Base Color"])
        return t

    def calcul(op, a, v):
        t = n.new("ShaderNodeMath")
        t.operation = op
        l.new(a, t.inputs[0])
        if hasattr(v, "is_output"):
            l.new(v, t.inputs[1])
        else:
            t.inputs[1].default_value = v
        return t.outputs[0]

    def ajoure(masque):
        """masque = 1 : plein ; 0 : trou."""
        tr, mx = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
        l.new(masque, mx.inputs[0]), l.new(tr.outputs[0], mx.inputs[1]), l.new(b.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], n["Material Output"].inputs["Surface"])

    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(pos, sep.inputs[0])
    X, Y, Z = sep.outputs
    sombre, clair = [c * .80 for c in lin], [min(1, c * 1.06) for c in lin]
    if nom in ("beton", "sol_ext", "joint"):
        melange(plage(bruit(.35 if nom == "beton" else .06, 10), .3, .7, 0, 1), [c * (.72 if nom == "beton" else .84) for c in lin], clair)
        l.new(plage(bruit(1.1, 6), .3, .7, *((.24, .52) if nom == "beton" else (.8, .95))), b.inputs["Roughness"])
    elif nom in ("galva", "galva2", "perfo", "conduit", "event"):
        v = n.new("ShaderNodeTexVoronoi")
        v.inputs["Scale"].default_value = 70
        l.new(pos, v.inputs["Vector"])
        s = n.new("ShaderNodeSeparateColor")
        l.new(v.outputs["Color"], s.inputs[0])
        melange(s.outputs[0], [c * .86 for c in lin], clair)
        l.new(plage(s.outputs[1], 0, 1, rug - .10, rug + .10), b.inputs["Roughness"])
        b.inputs["Metallic"].default_value = .85
    elif nom in ("acier", "inox", "calorifuge", "cuivre"):
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (4, 4, 700)
        l.new(pos, mp.inputs["Vector"])
        l.new(plage(bruit(1, 4, mp.outputs[0]), .3, .7, max(.08, rug - .05), rug + .05), b.inputs["Roughness"])
        b.inputs["Metallic"].default_value = 1
    elif nom.startswith("carton"):
        melange(plage(bruit(6, 5), .35, .65, 0, 1), [c * .90 for c in lin], clair)
        uv, img = n.new("ShaderNodeUVMap"), n.new("ShaderNodeTexImage")
        img.image = bpy.data.images.load(os.path.join(ICI, "carton.png"), check_existing=True)
        img.extension = "REPEAT"
        l.new(uv.outputs[0], img.inputs[0])
        su = n.new("ShaderNodeSeparateXYZ")
        l.new(uv.outputs[0], su.inputs[0])
        ici = calcul("GREATER_THAN", su.outputs[1], -.001)
        inv = n.new("ShaderNodeInvert")
        l.new(img.outputs[0], inv.inputs[1])
        encre = calcul("MULTIPLY", calcul("MULTIPLY", inv.outputs[0], ici), .82)
        base = b.inputs["Base Color"].links[0].from_socket
        mx = n.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        l.new(encre, mx.inputs[0]), l.new(base, mx.inputs[6])
        mx.inputs[7].default_value = (.022, .055, .115, 1)
        l.new(mx.outputs[2], b.inputs["Base Color"])
    elif nom == "bois":
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (3, 40, 40)
        l.new(pos, mp.inputs["Vector"])
        melange(plage(bruit(1, 6, mp.outputs[0]), .3, .7, 0, 1), [c * .62 for c in lin], clair)
    elif nom in ("billes", "humide", "plaquettes"):
        melange(plage(bruit(260, 3), .35, .65, 0, 1), [c * .62 for c in lin], clair)
    elif nom == "caillebotis":
        a = calcul("LESS_THAN", calcul("MODULO", calcul("ADD", X, 100), .034), .004)
        c = calcul("LESS_THAN", calcul("MODULO", calcul("ADD", Y, 100), .100), .006)
        sn = n.new("ShaderNodeSeparateXYZ")
        l.new(geo.outputs["Normal"], sn.inputs[0])
        cote = calcul("LESS_THAN", calcul("ABSOLUTE", sn.outputs[2], 0), .5)
        ajoure(calcul("MAXIMUM", calcul("MAXIMUM", a, c), cote))
        b.inputs["Metallic"].default_value = .8
    elif nom == "grille":
        a = calcul("LESS_THAN", calcul("MODULO", calcul("ADD", calcul("ADD", X, Y), 100), .05), .005)
        c = calcul("LESS_THAN", calcul("MODULO", Z, .05), .005)
        ajoure(calcul("MAXIMUM", a, c))
        alpha = 1
    elif nom in ("lampe", "ecran", "vert"):
        b.inputs["Emission Color"].default_value = (*lin, 1) if nom != "ecran" else (.05, .16, .30, 1)
        b.inputs["Emission Strength"].default_value = {"lampe": 7.0, "ecran": 1.6, "vert": .5}[nom]
    elif nom in ("tissu", "gilet", "bigbag"):
        melange(plage(bruit(40, 6), .3, .7, 0, 1), sombre, clair)
    elif nom != "joint":                                       # tôles peintes : poussière et légères variations
        melange(plage(bruit(1.6, 6), .3, .72, 0, 1), [c * .90 for c in lin], clair)
        l.new(plage(bruit(5, 5), .3, .7, max(.12, rug - .16), rug + .06), b.inputs["Roughness"])
    if nom in ("poly", "film"):
        tr, gl, mx, fr = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeBsdfGlossy"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeLayerWeight")
        tr.inputs[0].default_value = (.94, .965, .97, 1)
        gl.inputs["Roughness"].default_value = .03
        fr.inputs[0].default_value = .25
        l.new(calcul("MULTIPLY", fr.outputs["Fresnel"], .75), mx.inputs[0]), l.new(tr.outputs[0], mx.inputs[1]), l.new(gl.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], n["Material Output"].inputs["Surface"])
    if nom not in ("beton", "sol_ext", "billes", "humide", "lampe", "poly", "film", "caillebotis", "grille"):
        bv = n.new("ShaderNodeBevel")
        bv.samples = 4
        bv.inputs["Radius"].default_value = .0035 if not nom.startswith("carton") else .006
        if nom in ("moteur", "noir", "bande", "carton", "carton2", "bois"):
            bp = n.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = .12
            bp.inputs["Distance"].default_value = .002
            l.new(bruit(300, 2), bp.inputs["Height"]), l.new(bv.outputs[0], bp.inputs["Normal"]), l.new(bp.outputs[0], b.inputs["Normal"])
        else:
            l.new(bv.outputs[0], b.inputs["Normal"])
    return m


def maillage(nom, P, T, N=None, UV=None, mat=None):
    me = bpy.data.meshes.new(nom)
    me.vertices.add(len(P)), me.loops.add(T.size), me.polygons.add(len(T))
    me.vertices.foreach_set("co", P.reshape(-1))
    me.loops.foreach_set("vertex_index", T.reshape(-1))
    me.polygons.foreach_set("loop_start", np.arange(0, T.size, 3, dtype="i4"))
    me.update(calc_edges=True)
    if UV is not None:
        me.uv_layers.new(name="uv").data.foreach_set("uv", UV[T.reshape(-1)].reshape(-1))
    if N is not None:
        me.polygons.foreach_set("use_smooth", np.ones(len(T), dtype=bool))
        me.normals_split_custom_set_from_vertices(N.astype("f8").tolist())
    o = bpy.data.objects.new(nom, me)
    if mat:
        me.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    return o


def billes(couches, oeil, portee, mats, d=.0075):
    """Billes au vrai diamètre sur chaque couche visible : trois épaisseurs posées sur les faces du dessus."""
    rng, tout = np.random.default_rng(4), {}
    for (idt, nom, mat), P, T in couches:
        t = P[T].astype("f8")
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        a = np.linalg.norm(n, axis=1) / 2
        n /= np.maximum(2 * a[:, None], 1e-12)
        haut = n @ (np.array([0, -math.sin(math.radians(48)), math.cos(math.radians(48))]) if idt == "assiette" else np.array([0, 0, 1.]))
        ok = (haut > .75) & (a > 1e-6)
        for q, nn, s in zip(t[ok], n[ok], a[ok]):
            if np.linalg.norm(q - oeil, axis=1).min() > portee + 6:
                continue
            k = int(min(s / (d * d * .80) * 2.3, 900000))
            u, v = rng.random(k), rng.random(k)
            f = u + v > 1
            u[f], v[f] = 1 - u[f], 1 - v[f]
            p = q[0] + u[:, None] * (q[1] - q[0]) + v[:, None] * (q[2] - q[0])
            houle = sum(a_ * np.sin(p @ w_ + f_) for a_, w_, f_ in ((.0045, (7, 5, 3), 0), (.0030, (17, -11, 5), 1), (.0022, (-29, 23, 9), 2), (.0016, (53, 41, -13), 3)))
            p = p + nn * (rng.random(k) * d * 1.6 + .0125 + houle)[:, None]
            g = np.linalg.norm(p - oeil, axis=1) < portee
            tout.setdefault(mat, []).append(p[g])
    for mat, l in tout.items():
        p = np.concatenate(l)
        if not len(p):
            continue
        r = d / 2 * np.clip(rng.normal(1, .10 if mat == "humide" else .045, len(p)), .6, 1.5)
        pc = bpy.data.pointclouds.new("billes_" + mat)
        pc.resize(len(p))
        pc.attributes["position"].data.foreach_set("vector", p.astype("f4").reshape(-1))
        (pc.attributes.get("radius") or pc.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", r.astype("f4"))
        pc.materials.append(mats[mat])
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("billes_" + mat, pc))
        print("  billes", mat, len(p))


def roulement(oeil, portee, mats):
    """Billes qui roulent sur le fond des assiettes, au-dessus du tas."""
    rng = np.random.default_rng(9)
    al = math.radians(48)
    P = []
    for x in (16.7, 22.4, 28.1):
        c = np.array([x, 17.7, 2.95])
        e1, e2, e3 = np.array([1, 0, 0.]), np.array([0, math.cos(al), math.sin(al)]), np.array([0, -math.sin(al), math.cos(al)])
        k = 26000
        r, t = 2.15 * np.sqrt(rng.random(k)), rng.normal(.55, .75, k)
        q = c + (r * np.cos(t))[:, None] * e1 + (r * np.sin(t))[:, None] * e2 + (.034 + rng.exponential(.02, k))[:, None] * e3
        P.append(q[np.linalg.norm(q - oeil, axis=1) < portee])
    p = np.concatenate(P)
    if len(p):
        pc = bpy.data.pointclouds.new("roulement")
        pc.resize(len(p))
        pc.attributes["position"].data.foreach_set("vector", p.astype("f4").reshape(-1))
        (pc.attributes.get("radius") or pc.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", (rng.uniform(.0018, .0042, len(p))).astype("f4"))
        pc.materials.append(mats["humide"])
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("roulement", pc))


def lampes(jour):
    for i in range(12):
        for j in range(4):
            l = bpy.data.lights.new("led", "AREA")
            l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", .36, .28, 210 if not jour else 90, (1, .965, .91)
            o = bpy.data.objects.new("led", l)
            o.location = (L * (i + .5) / 12, W * (j + .5) / 4, H - .73)
            bpy.context.scene.collection.objects.link(o)
    for i in range(6):                                         # lumière du jour par les lanterneaux
        for y in (W * .3, W * .7):
            l = bpy.data.lights.new("jour", "AREA")
            l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", 1.7, 2.4, 420, (.86, .93, 1)
            o = bpy.data.objects.new("jour", l)
            o.location = (L * (i + .5) / 6, y, H + .84)
            if not jour:
                bpy.context.scene.collection.objects.link(o)


def eclairage_secheur():
    for i in range(6):                                         # éclairage intérieur du sécheur, un par travée vitrée et par étage
        for z in (1.75, 2.8, 3.85, 4.9, 5.95):
            l = bpy.data.lights.new("secheur", "POINT")
            l.energy, l.color, l.shadow_soft_size = 55, (1, .93, .82), .08
            o = bpy.data.objects.new("secheur", l)
            o.location = (37.6 + i * 2.2, 15.75, z + .28)
            o.visible_camera = o.visible_glossy = False        # on voit la lumière, pas la source
            bpy.context.scene.collection.objects.link(o)


def ciel(dehors, jour, soleil=None):
    w = bpy.data.worlds.new("ciel")
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    s = n.new("ShaderNodeTexSky")
    for t in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING"):
        try:
            s.sky_type = t
            break
        except TypeError:
            continue
    s.sun_elevation, s.sun_rotation = math.radians(24 if dehors else 46), math.radians(soleil or (205 if dehors else 150))
    for k, v in (("sun_intensity", .5), ("sun_size", math.radians(1.6))):
        if hasattr(s, k):
            setattr(s, k, v)
    l.new(s.outputs[0], n["Background"].inputs[0])
    n["Background"].inputs[1].default_value = .13 if jour else .06


def main():
    noms = [a for a in sys.argv[1:] if not a.startswith("--")] or list(VUES)
    essai = "--essai" in sys.argv
    D = np.load(os.path.join(ICI, "scene.npz"))
    sys.path.insert(0, os.path.dirname(ICI))
    # palette lue dans common/forme.py sans charger CadQuery
    src = open(os.path.join(os.path.dirname(ICI), "common", "forme.py"), encoding="utf-8").read()
    pal = eval(src[src.index("MATERIAUX = {") + 12:src.index("\n}\n", src.index("MATERIAUX = {")) + 2])
    cles = sorted({k.rsplit("|", 1)[0] for k in D.files if not k.startswith("matiere")})
    couches = [(k.split("|")[2:5], D[k], D[k[:-1] + "T"]) for k in D.files if k.startswith("matiere") and k.endswith("|P")]
    for nom in noms:
        t0, v = time.time(), VUES[nom]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        mats = {m: materiau(m, c[0][:3], c[1], c[2], c[0][3] if len(c[0]) > 3 else 1) for m, c in pal.items()}
        for c in cles:
            cal, mat = c.split("|")[:2]
            if cal in v.get("cache", ()) or cal == "atex":
                continue
            maillage(c, D[c + "|P"], D[c + "|T"], D[c + "|N"], D[c + "|UV"] if c + "|UV" in D.files else None, mats[mat])
        maillage("terrain", np.array([[-9000, -9000, -1.46], [9000, -9000, -1.46], [9000, 9000, -1.46], [-9000, 9000, -1.46]], "f4"), np.array([[0, 1, 2], [0, 2, 3]], "i4"), None, None, mats["sol_ext"])
        oeil = np.array(v["o"], float)
        if v.get("billes"):
            billes(couches, oeil, v["billes"], mats)
            roulement(oeil, v["billes"], mats)
        eclairage_secheur()
        lampes(v.get("jour")), ciel(v.get("dehors"), v.get("jour"), v.get("soleil"))
        cam = bpy.data.cameras.new("cam")
        o = bpy.data.objects.new("cam", cam)
        sc.collection.objects.link(o)
        o.location = v["o"]
        o.rotation_euler = (Vector(v["c"]) - Vector(v["o"])).to_track_quat("-Z", "Y").to_euler()
        cam.lens, cam.clip_end, cam.clip_start = v["f"], 20000, .05
        if v.get("net"):
            cam.dof.use_dof, cam.dof.focus_distance, cam.dof.aperture_fstop = True, v["net"], 5.6
        sc.camera = o
        sc.render.engine = "CYCLES"
        cy = sc.cycles
        cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = "CPU", 24 if essai else 72, True, .05 if essai else .03
        cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
        cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 8, 4, 4, 6, 24
        cy.sample_clamp_indirect, cy.caustics_reflective, cy.caustics_refractive = 6, False, False
        sc.render.resolution_x, sc.render.resolution_y = (800, 450) if essai else (1920, 1080)
        sc.view_settings.view_transform = "AgX"
        for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
            try:
                sc.view_settings.look = look
                break
            except TypeError:
                continue
        sc.view_settings.exposure = v.get("expo", 0)
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 92
        sc.render.filepath = os.path.join(ICI, ("essai_" if essai else "") + nom + ".jpg")
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        print(nom, "scène", round(t1 - t0), "s, rendu", round(time.time() - t1), "s", flush=True)


if __name__ == "__main__":
    main()
