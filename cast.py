"""More critters for the kit: Cat (posed like Dog), Chick, Hamster, props."""
import os, sys
from pet import *
from mathutils.bvhtree import BVHTree
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "font", "baloo-2-latin-800-normal.ttf")
CP = {"tux": ("#3A3B47", "#FFFFFF", "#23242D", "#8BD450"), "ginger": ("#F4A64B", "#FFF3DE", "#D97A26", "#5FBF6A"), "grey": ("#9AA3B5", "#F5F7FA", "#6B7488", "#F5C542"), "siam": ("#F1E2CB", "#FFF9EE", "#6B4A3A", "#58B7F0")}
class Cat(Dog):
    HIP = {"FL": (-.12, .23), "FR": (.12, .23), "BL": (-.13, -.25), "BR": (.13, -.25)}
    def __init__(s, pal="tux", collar="#F25F5C", name="cat"):
        s.pal = pal; hx = CP[pal]; base, light, dark = [lin(c) for c in hx[:3]]; fur = mat("fur", vcol=True, rough=.75, sheen=.45, bump=.35, bscale=38, sss=.08); s.root = link(bpy.data.objects.new(name, None))
        s.body = blend(name + "_body", [((0, y, .0 + .02 * float(sm(np.array(y), -.2, .3))), (r, .25, r)) for y, r in zip(np.linspace(-.25, .24, 9), (.225, .222, .215, .208, .205, .208, .213, .218, .22))] + [((0, .31, .12), (.16, .17, .19)), ((0, .35, .18), (.145, .15, .16))], it=45, m=fur)
        st = lambda c: (sm(np.sin(c[:, 1] * 27), .45, .75) * sm(c[:, 2], .02, .12)) if pal in ("ginger", "grey") else np.zeros(len(c))
        s.bco = paint(s.body, lambda c: mixc(mixc(base, dark, st(c)), light, np.maximum(sm(-c[:, 2], .08, .15), sm(c[:, 1], .34, .43) * sm(.22 - c[:, 2], 0, .08)))).astype(np.float64)
        s.head = blend(name + "_head", [((0, .06, .22), (.325, .275, .265)), ((-.055, .275, .125), (.085, .085, .068)), ((.055, .275, .125), (.085, .085, .068)), ((-.17, .13, .14), (.13, .13, .12)), ((.17, .13, .14), (.13, .13, .12))], voxel=.013, it=10, m=fur)
        def hc(c):
            m = np.maximum(sm(.205 - c[:, 2] - .55 * np.abs(c[:, 0]) * (c[:, 0] ** 2 > .012), 0, .03) * sm(c[:, 1], .1, .17), sm(.06 - np.abs(c[:, 0]) - .28 * (c[:, 2] - .2), 0, .02) * sm(c[:, 1], .12, .2) * (pal != "siam"))
            f = sm(np.sin(c[:, 0] * 46 + 1.57), .4, .7) * sm(c[:, 2], .36, .42) * sm(c[:, 1], -.1, .1) if pal in ("ginger", "grey") else np.zeros(len(c))
            col = mixc(mixc(base, dark, f), light, m)
            if pal == "siam": w = sm(.27 - np.hypot(c[:, 0], (c[:, 2] - .2) * 1.1), 0, .12)[:, None] * sm(c[:, 1], .1, .2)[:, None]; col = col * (1 - w) + np.asarray(dark)[None] * w
            return col
        paint(s.head, hc); s.bvh = BVHTree.FromPolygons([v.co[:] for v in s.head.data.vertices], [p.vertices[:] for p in s.head.data.polygons])
        blk = mat("nose", "#1B1416", rough=.25, coat=.6); wht = mat("glint", "#FFFFFF", emit=3.); pink = mat("tongue", "#F0788A", rough=.45, sss=.2); eye = mat("iris" + pal, hx[3], rough=.1, coat=1.); pup = mat("eye", "#0E0A0B", rough=.08, coat=1.); lid = mat("lidc_" + pal, hx[0], rough=.75, sheen=.4)
        n = ellipsoid("nose", (0, .358, .172), (.032, .022, .022), pink); n.parent = s.head; s.eyes = []; s.lids = []; s.brows = []; s.pupils = []
        for sx in (-1, 1):
            e = ellipsoid("eye", (0, 0, 0), (.07, .04, .072), eye); e.location = (sx * .135, .268, .255); e.rotation_euler = (0, 0, -sx * .42); e.parent = s.head
            p = ellipsoid("pup", (0, .012, 0), (.044, .032, .058), pup); p.parent = e; s.pupils.append(p)
            for gx, gz, r in ((-.02, .026, .016), (.017, -.024, .008)): g = ellipsoid("g", (gx, .04, gz), (r, r * .5, r), wht, 12, 8); g.parent = e
            s.eyes.append(e); L = ellipsoid("lid", (0, 0, 0), (.08, .054, .083), lid); bm = bmesh.new(); bm.from_mesh(L.data)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True); bm.to_mesh(L.data); bm.free(); L.location = e.location; L.parent = s.head; s.lids.append((L, sx))
            b = ellipsoid("brow", (0, 0, 0), (.042, .011, .013), mat("browc_" + pal, hx[2] if pal != "tux" else "#FFFFFF", rough=.8)); b.parent = s.head; s.brows.append((b, sx))
            for i in range(3):
                w = bpy.data.curves.new("wh", "CURVE"); w.dimensions = "3D"; w.bevel_depth = .0035; q = w.splines.new("POLY"); q.points.add(2); z = .135 - i * .025
                for pt, v in zip(q.points, ((sx * .11, .3, z), (sx * .25, .31, z + .028 - i * .02), (sx * .39, .26, z + .035 - i * .045))): pt.co = (*v, 1)
                w.materials.append(mat("whisk", "#FFFFFF" if pal != "siam" else "#EEE3D3", rough=.4)); o = link(bpy.data.objects.new("wh", w)); o.parent = s.head
        cu = bpy.data.curves.new("mouth", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0075; cu.bevel_resolution = 4; s.mouth = cu; cu.splines.new("BEZIER").bezier_points.add(6); mo = link(bpy.data.objects.new("mouth", cu)); cu.materials.append(blk); mo.parent = s.head
        s.tongue = ellipsoid("tongue", (0, 0, -.04), (.032, .016, .042), pink); s.tongue.location = (0, .335, .085); s.tongue.parent = s.head; s.ears = []
        for sx in (-1, 1):
            E = blend("ear", [((0, 0, 0), (.115, .05, .09)), ((0, 0, .09), (.075, .04, .085)), ((0, 0, .165), (.034, .024, .06))], voxel=.012, it=8, m=fur); E.location = (sx * .195, .03, .43)
            pc = lin("#F6A5A9"); eb = dark if pal == "siam" else base
            paint(E, lambda c: mixc(eb, pc, sm(c[:, 1], .012, .03) * sm(.068 - np.abs(c[:, 0]) - .28 * np.maximum(c[:, 2], 0), 0, .02) * sm(c[:, 2], -.03, .01))); E.parent = s.head; s.ears.append((E, sx, "pointy"))
        s.legs = {}
        for k in s.HIP:
            L = blend("leg", [((0, 0, 0), (.08, .08, .15)), ((0, 0, -.25), (.068, .068, .2)), ((0, 0, -.45), (.066, .066, .12))], voxel=.014, it=6, m=fur); lb = dark if pal == "siam" else base
            paint(L, lambda c: mixc(lb, light if pal != "siam" else dark, sm(-c[:, 2], .3, .36))); P = blend("paw", [((0, .02, .045), (.08, .1, .053)), ((-.042, .09, .04), (.032, .042, .038)), ((0, .102, .042), (.032, .042, .04)), ((.042, .09, .04), (.032, .042, .038))], voxel=.011, it=5, m=fur)
            paint(P, lambda c: np.repeat(np.asarray(light if pal != "siam" else dark)[None], len(c), 0)); P.parent = L.parent = s.root; s.legs[k] = (L, P)
        s.tail = blend("tail", [((0, -.10 * math.sin(a * 1.5) - .13 * a, .30 * a), (.05,) * 3) for a in np.linspace(0, 1.75, 22)], voxel=.013, it=8, m=fur); paint(s.tail, lambda c: mixc(dark if pal == "siam" else base, light if pal in ("tux", "ginger") else dark, sm(c[:, 2], .4, .46))); s.tail.parent = s.root
        bpy.ops.mesh.primitive_torus_add(major_radius=.165, minor_radius=.023, major_segments=48, minor_segments=14); s.collar = bpy.context.object; s.collar.data.materials.append(mat("collar" + collar, collar, rough=.4)); s.collar.data.polygons.foreach_set("use_smooth", [True] * len(s.collar.data.polygons)); s.collar.parent = s.root
        s.tag = ellipsoid("bell", (0, 0, 0), (.036, .036, .036), mat("tag", "#FFC93C", rough=.25, metal=.6)); s.tag.parent = s.collar; s.tag.location = (0, .185, -.03)
        for o in (s.body, s.head): o.parent = s.root
        s.pose()
    def arcs(s):
        s.arc = []; col = "#FFFFFF" if s.pal == "tux" else "#1B1416"
        for sx in (-1, 1):
            w = bpy.data.curves.new("arc", "CURVE"); w.dimensions = "3D"; w.bevel_depth = .0115; w.bevel_resolution = 4; q = w.splines.new("BEZIER"); q.bezier_points.add(4)
            for p, (u, v) in zip(q.bezier_points, ((-.062, -.018), (-.036, .018), (0, .032), (.036, .018), (.062, -.018))):
                h = s.bvh.ray_cast(Vector((sx * .135 + u, 1, .255 + v)), Vector((0, -1, 0)))[0] or Vector((sx * .135 + u, .25, .255 + v)); p.co = h + Vector((0, .006, 0)); p.handle_left_type = p.handle_right_type = "AUTO"
            w.materials.append(mat("arcm" + col, col, rough=.5)); o = link(bpy.data.objects.new("arc", w)); o.parent = s.head; s.arc.append(o)
    def pose(s, pupil=1., happy=False, **k):
        if happy and not hasattr(s, "arc"): s.arcs()
        for p in s.pupils: p.scale = (pupil, 1, 1)
        super().pose(**k)
        if hasattr(s, "arc"):
            for o in s.arc: o.hide_render = not happy
            for e in s.eyes:
                e.hide_render = happy
                for c_ in e.children: c_.hide_render = happy
            if happy:
                for L, _ in s.lids: L.hide_render = True
        for i, (b, sx) in enumerate(s.brows): b.location.z += .0
def txt(body, size, col, ext=.01, bev=0., align="CENTER", rough=.4):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.extrude = ext; cu.bevel_depth = bev; cu.bevel_resolution = 3; cu.align_x = align; cu.align_y = "CENTER"; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.materials.append(mat("tx" + col, col, rough=rough, coat=.2)); o = link(bpy.data.objects.new("t", cu)); o.rotation_euler = (math.pi / 2, 0, math.pi); return o
def glasses(d, r=.098, col="#23193B", z=.285, y=.362, x=.13):
    p = link(bpy.data.objects.new("gl", None)); p.parent = d.head; m = mat("gl" + col, col, rough=.25, coat=.5)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.0125, major_segments=48, minor_segments=12); t = bpy.context.object; t.data.materials.append(m); t.parent = p; t.location = (sx * x, y - .0, z); t.rotation_euler = (math.pi / 2, 0, -sx * .3); t.data.polygons.foreach_set("use_smooth", [True] * len(t.data.polygons))
    b = ellipsoid("br", (0, y + .022, z + .015), (.04, .012, .012), m); b.parent = p
    for sx in (-1, 1): a = ellipsoid("arm", (sx * (x + r * .95 + .035), y - .15, z + .02), (.011, .16, .011), m, 12, 8, (0, 0, sx * .28)); a.parent = p
    return p
def grad(d, z=.5, col="#23193B"):
    p = link(bpy.data.objects.new("cap", None)); p.parent = d.head; m = mat("cap" + col, col, rough=.6); a = ellipsoid("dome", (0, .04, z - .02), (.17, .17, .09), m); b = box("brd", (0, .04, z + .075), (.44, .44, .022), m, .008, 2, (0, 0, math.pi / 4)); g = mat("tag", "#FFC93C", rough=.25, metal=.6)
    c = ellipsoid("btn", (0, .04, z + .09), (.02, .02, .014), g); e = ellipsoid("st", (.24, .13, z + .02), (.007, .007, .075), g, 10, 8); f = ellipsoid("ts", (.24, .13, z - .07), (.02, .02, .04), g, 14, 10)
    for o in (a, b, c, e, f): o.parent = p
    p.rotation_euler = (-.05, .1, 0); return p
def chick(loc=(0, 0, 0), yaw=0, s=1.):
    p = link(bpy.data.objects.new("chick", None)); y = mat("chick", "#FFD84D", rough=.85, sheen=.6, bump=.4, bscale=45); o = mat("beak", "#F58A1F", rough=.45); k = mat("eye", "#0E0A0B", rough=.08, coat=1.); w = mat("glint", "#FFFFFF", emit=3.)
    L = [blend("cb", [((0, 0, .2), (.2, .2, .19)), ((0, .03, .42), (.165, .16, .155)), ((0, -.19, .24), (.07, .09, .06)), ((0, .02, .59), (.02, .025, .045)), ((.03, 0, .575), (.015, .02, .035))], m=y), ellipsoid("bk", (0, .2, .40), (.05, .06, .03), o)]
    for sx in (-1, 1): L += [ellipsoid("e", (sx * .085, .155, .455), (.026, .016, .032), k), ellipsoid("g", (sx * .085 - .008, .17, .467), (.008, .004, .008), w, 10, 6), ellipsoid("wg", (sx * .2, -.01, .22), (.035, .11, .085), y, 24, 16, (0, sx * -.2, 0)), ellipsoid("ft", (sx * .075, .06, .015), (.05, .075, .018), o), ellipsoid("ck", (sx * .125, .13, .40), (.022, .01, .016), mat("blush", "#FF9A8B", rough=.8))]
    for q in L: q.parent = p
    p.location = loc; p.rotation_euler = (0, 0, yaw); p.scale = (s,) * 3; return p
def hamster(loc=(0, 0, 0), yaw=0, s=1.):
    p = link(bpy.data.objects.new("ham", None)); f = mat("fur", vcol=True, rough=.75, sheen=.45, bump=.35, bscale=38, sss=.08); k = mat("eye", "#0E0A0B", rough=.08, coat=1.); w = mat("glint", "#FFFFFF", emit=3.); pk = mat("tongue", "#F0788A", rough=.45, sss=.2)
    b = blend("hb", [((0, 0, .22), (.23, .21, .22)), ((0, .04, .43), (.2, .18, .165)), ((-.12, .12, .37), (.1, .09, .085)), ((.12, .12, .37), (.1, .09, .085)), ((0, .2, .37), (.06, .05, .05))], m=f); B, W = lin("#E9A862"), lin("#FFF6E6")
    paint(b, lambda c: mixc(B, W, np.maximum(sm(c[:, 1], .1, .17) * sm(.42 - c[:, 2], 0, .03), sm(.03 - np.abs(c[:, 0]), 0, .015) * sm(c[:, 1], .05, .12) * sm(c[:, 2], .4, .45)))); L = [b, ellipsoid("n", (0, .255, .395), (.02, .014, .014), pk)]
    for sx in (-1, 1): L += [ellipsoid("e", (sx * .088, .185, .455), (.03, .02, .036), k), ellipsoid("g", (sx * .088 - .009, .203, .468), (.009, .005, .009), w, 10, 6), ellipsoid("er", (sx * .14, .03, .585), (.055, .022, .055), mat("hear", "#D98F55", rough=.8)), ellipsoid("ei", (sx * .14, .046, .583), (.034, .014, .036), pk), ellipsoid("hd", (sx * .07, .225, .25), (.032, .036, .03), pk), ellipsoid("ft", (sx * .1, .14, .02), (.05, .08, .025), pk)]
    for q in L: q.parent = p
    p.location = loc; p.rotation_euler = (0, 0, yaw); p.scale = (s,) * 3; return p
