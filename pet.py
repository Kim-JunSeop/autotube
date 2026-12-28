"""Cartoon pet kit for Blender (bpy). An original dog, posed per frame by code (no rig, no outside assets)."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler

def lerp(a, b, t): return a + (b - a) * t
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def ramp(t, a, b): return smooth((t - a) / (b - a)) if b > a else float(t >= a)
def lin(c):
    """'#rrggbb' -> linear rgb"""
    c = c.lstrip("#"); v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

_m = {}
def mat(name, color=None, rough=.6, sheen=0., coat=0., vcol=False, bump=0., bscale=60., emit=0., sss=0., noise=None, metal=0., alpha=1.):
    key = (name, color, rough, vcol)
    if key in _m and _m[key].name in bpy.data.materials: return _m[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = .4
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .1
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.06, .03, .02)
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if vcol:
        a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    elif color:
        rgb = lin(color) if isinstance(color, str) else color
        b.inputs["Base Color"].default_value = (*rgb, 1)
        if noise:  # second colour, scale
            n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = noise[1]; n.inputs["Detail"].default_value = 4
            r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68
            r.color_ramp.elements[0].color = (*rgb, 1); r.color_ramp.elements[1].color = (*lin(noise[0]), 1)
            tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
            nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
        if emit:
            b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 5
        tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    _m[key] = m
    return m

def link(ob):
    bpy.context.scene.collection.objects.link(ob); return ob

def mesh_obj(name, verts, faces, m=None, shade=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if shade: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    if m: me.materials.append(m)
    return link(ob)

def ellipsoid(name, loc, rad, m=None, seg=32, rings=20, rot=None):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1)
    M = Matrix.Translation(loc) @ (Euler(rot).to_matrix().to_4x4() if rot else Matrix()) @ Matrix.Diagonal((*rad, 1))
    bm.transform(M); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if m: me.materials.append(m)
    return link(bpy.data.objects.new(name, me))

def box(name, loc, size, m=None, bevel=.05, seg=4, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.transform(Matrix.Diagonal((*size, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me)); ob.location = loc
    if rot: ob.rotation_euler = rot
    if bevel:
        b = ob.modifiers.new("b", "BEVEL"); b.width = min(bevel, min(size) * .49); b.segments = seg
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if m: me.materials.append(m)
    return ob

def blend(name, parts, voxel=.014, it=14, m=None):
    """Melt several blobs into one soft clay shape."""
    bm = bmesh.new()
    for loc, rad, *r in parts:
        t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=40, v_segments=24, radius=1)
        t.transform(Matrix.Translation(loc) @ (Euler(r[0]).to_matrix().to_4x4() if r else Matrix()) @ Matrix.Diagonal((*rad, 1)))
        me = bpy.data.meshes.new("t"); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me))
    r = ob.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel
    s = ob.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = it
    dg = bpy.context.evaluated_depsgraph_get()
    nm = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data = nm
    nm.polygons.foreach_set("use_smooth", [True] * len(nm.polygons))
    nm.materials.clear()
    if m: nm.materials.append(m)
    return ob

def paint(ob, fn):
    me = ob.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    c = np.ones((n, 4), np.float32); c[:, :3] = fn(co)
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", c.ravel()); return co

def mixc(a, b, w): return np.asarray(a)[None] * (1 - w[:, None]) + np.asarray(b)[None] * w[:, None]
def sm(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

PAL = {"caramel": ("#D98236", "#FFF1DA", "#A9551F"), "grey": ("#8C8F9A", "#F1F1F1", "#5E606B"), "choco": ("#6E4028", "#E9C9A0", "#4A2918"),
       "cream": ("#F3DDB3", "#FFFAF0", "#D9B27C"), "black": ("#33323A", "#E6D8C4", "#1F1E25"), "wolf": ("#7C7468", "#E8DCC6", "#4F4840")}

class Dog:
    """+Y is forward, Z up, feet on z=0, about 1.2 long."""
    HIP = {"FL": (-.15, .25), "FR": (.15, .25), "BL": (-.15, -.27), "BR": (.15, -.27)}
    PH = {"FL": 0., "BR": .05, "FR": .5, "BL": .55}

    def __init__(s, pal="caramel", ears="floppy", collar="#17A398", name="dog"):
        base, light, dark = [lin(c) for c in PAL[pal]]
        fur = mat(f"fur", vcol=True, rough=.75, sheen=.45, bump=.35, bscale=38, sss=.08)
        s.root = link(bpy.data.objects.new(name, None))
        # body
        s.body = blend(name + "_body", [((0, y, .0 + .03 * sm(np.array(y), -.2, .3)), (r, .26, r)) for y, r in zip(np.linspace(-.26, .25, 9), (.25, .25, .247, .244, .244, .248, .256, .265, .27))] + [((0, .33, .13), (.19, .19, .22)), ((0, .37, .19), (.165, .16, .17))], it=45, m=fur)
        s.bco = paint(s.body, lambda c: mixc(mixc(base, dark, .55 * sm(c[:, 2], .12, .25) * (1 - sm(np.abs(c[:, 1] + .05), .15, .35))), light, np.maximum(sm(-c[:, 2], .06, .14), sm(c[:, 1], .36, .46) * sm(.24 - c[:, 2], 0, .08)))).astype(np.float64)
        # head: origin at the neck joint, face looks to +Y
        s.head = blend(name + "_head", [((0, .06, .23), (.315, .29, .285)), ((0, .29, .135), (.155, .17, .115)), ((-.12, .2, .12), (.13, .12, .11)), ((.12, .2, .12), (.13, .12, .11))], voxel=.013, it=10, m=fur)
        def hc(c):
            muz = np.maximum(sm(.235 - c[:, 2] + .25 * (c[:, 1] - .3), 0, .035) * sm(c[:, 1], .1, .17), sm(.075 - np.abs(c[:, 0]) - .06 * (c[:, 2] - .3), 0, .03) * sm(c[:, 1], .1, .2))
            return mixc(base, light, muz)
        paint(s.head, hc)
        blk = mat("nose", "#1B1416", rough=.25, coat=.6); eye = mat("eye", "#0E0A0B", rough=.08, coat=1.); wht = mat("glint", "#FFFFFF", emit=3.)
        lid = mat("lid_" + pal, PAL[pal][0], rough=.75, sheen=.4); inner = mat("mouth", "#5A1D22", rough=.6); pink = mat("tongue", "#F0788A", rough=.45, sss=.2)
        s.bits = [ellipsoid("nose", (0, .455, .195), (.056, .04, .04), blk)]
        s.eyes = []; s.lids = []; s.brows = []
        for sx in (-1, 1):
            e = ellipsoid("eye", (0, 0, 0), (.058, .04, .07), eye); e.location = (sx * .125, .305, .285); e.rotation_euler = (0, 0, -sx * .33); e.parent = s.head
            for (gx, gz, r) in ((-.018, .028, .017), (.016, -.024, .008)):
                g = ellipsoid("g", (gx, .036, gz), (r, r * .5, r), wht, 12, 8); g.parent = e
            s.eyes.append(e)
            L = ellipsoid("lid", (0, 0, 0), (.068, .05, .08), lid); bm = bmesh.new(); bm.from_mesh(L.data)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True); bm.to_mesh(L.data); bm.free()
            L.location = e.location; L.parent = s.head; s.lids.append((L, sx))
            b = ellipsoid("brow", (0, 0, 0), (.05, .013, .017), mat("brow_" + pal, PAL[pal][2], rough=.8)); b.parent = s.head; s.brows.append((b, sx))
        # mouth line: two small smiling curves
        cu = bpy.data.curves.new("mouth", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0085; cu.bevel_resolution = 4
        s.mouth = cu; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(6); from mathutils.bvhtree import BVHTree; s.bvh = BVHTree.FromPolygons([v.co[:] for v in s.head.data.vertices], [p.vertices[:] for p in s.head.data.polygons])
        mo = link(bpy.data.objects.new("mouth", cu)); cu.materials.append(blk); mo.parent = s.head
        s.tongue = ellipsoid("tongue", (0, 0, -.05), (.045, .02, .065), pink); s.tongue.location = (0, .425, .085); s.tongue.parent = s.head
        s.ears = []
        earc = lambda c: mixc(dark, base, sm(c[:, 2], -.05, .06))
        for sx in (-1, 1):
            if ears == "floppy":
                E = blend("ear", [((0, 0, -.03), (.05, .1, .08)), ((sx * .02, .01, -.15), (.042, .115, .14))], voxel=.013, it=8, m=fur); E.location = (sx * .255, .05, .40)
            else:
                E = blend("ear", [((0, 0, 0), (.1, .045, .09)), ((0, 0, .1), (.062, .035, .09)), ((0, 0, .17), (.028, .022, .06))], voxel=.012, it=8, m=fur); E.location = (sx * .185, .04, .47)
                earc = lambda c: mixc(base, dark, sm(c[:, 2], .06, .16))
            paint(E, earc); E.parent = s.head; s.ears.append((E, sx, ears))
        for b in s.bits: b.parent = s.head
        # legs
        s.legs = {}
        for k in s.HIP:
            r = .078 if k[0] == "F" else .085
            L = blend("leg", [((0, 0, 0), (r * 1.15, r * 1.15, .16)), ((0, 0, -.25), (r, r, .2)), ((0, 0, -.45), (r * .95, r * .95, .12))], voxel=.014, it=6, m=fur)
            paint(L, lambda c: mixc(base, light, sm(-c[:, 2], .24, .30)))
            P = blend("paw", [((0, .03, .05), (.095, .12, .062)), ((-.05, .11, .045), (.038, .05, .045)), ((0, .125, .047), (.038, .05, .047)), ((.05, .11, .045), (.038, .05, .045))], voxel=.011, it=5, m=fur)
            paint(P, lambda c: np.repeat(np.asarray(light)[None], len(c), 0)); P.parent = s.root; L.parent = s.root; s.legs[k] = (L, P)
        # tail: a curled plume
        s.tail = blend("tail", [((0, -.16 * math.sin(a * .8) - .0, .24 * a / 1.8 + .02), (.06 + .03 * math.sin(a * 1.4),) * 3) for a in np.linspace(0, 1.9, 9)], voxel=.014, it=8, m=fur)
        paint(s.tail, lambda c: mixc(base, light, sm(c[:, 2], .18, .25))); s.tail.parent = s.root
        # collar
        bpy.ops.mesh.primitive_torus_add(major_radius=.19, minor_radius=.027, major_segments=48, minor_segments=14)
        s.collar = bpy.context.object; s.collar.data.materials.append(mat("collar" + collar, collar, rough=.4)); s.collar.data.polygons.foreach_set("use_smooth", [True] * len(s.collar.data.polygons)); s.collar.parent = s.root
        s.tag = ellipsoid("tag", (0, 0, 0), (.04, .014, .045), mat("tag", "#FFC93C", rough=.25, metal=.6)); s.tag.parent = s.collar; s.tag.location = (0, .21, -.045)
        for o in (s.body, s.head): o.parent = s.root
        s.pose()

    def hide(s, h):
        def rec(o):
            o.hide_render = h
            for c in o.children: rec(c)
        rec(s.root)

    def pose(s, x=0, y=0, z=0, yaw=0, bend=0, lie=0, sit=0, gait=None, turn=0, radius=.0, head=(0, 0, 0), blink=0, half=0, brow=0, wag=0, smile=.5, tongue=0, ear=0, bob=0, squash=0, feet=None, pivot=0):
        """yaw: heading (rad). bend>0 curls the body to its left. gait: phase in cycles or None. turn: rad per cycle (signed). radius: circle centre is this far to the left."""
        c, sn = math.cos(yaw), math.sin(yaw)
        # circle centre stays at (x, y); body origin sits `radius` to the right of it
        s.root.location = (x + radius * c, y + radius * sn, z); s.root.rotation_euler = (0, 0, yaw)
        down = max(lie, 0); H = lerp(.47, .235, down) + bob; H = lerp(H, .40, sit)
        pitch = lerp(0, math.radians(38), sit)
        k = bend + 1e-6
        co = s.bco; th = k * co[:, 1]; R = 1 / k
        px = -R + (R + co[:, 0]) * np.cos(th); py = (R + co[:, 0]) * np.sin(th)
        q = 1 + squash; pz = co[:, 2] * q
        if lie: pz = np.where(pz < 0, pz * (1 - .12 * lie), pz)
        cp, sp = math.cos(pitch), math.sin(pitch); piv = -.25
        yy = piv + (py - piv) * cp - pz * sp; zz = (py - piv) * sp + pz * cp
        if sit: zz = zz - .13 * sit
        out = np.stack([px, yy, zz + H], 1).astype(np.float32)
        s.body.data.vertices.foreach_set("co", out.ravel()); s.body.data.update()
        def bodyp(u, v, w):
            t = k * v; X = -R + (R + u) * math.cos(t); Y = (R + u) * math.sin(t); W = w * q
            return Vector((X, piv + (Y - piv) * cp - W * sp, (Y - piv) * sp + W * cp + H - .13 * sit)), t
        # head
        hp, ht = bodyp(0, .37, .17); hy, hpi, hr = head
        hp = hp + Vector((0, .05 * lie, .07 * lie)); s.head.location = hp; s.head.rotation_euler = Euler((hpi - .06 * lie, hr, ht * 1.0 + hy), "ZXY") if False else Euler((hpi, hr, ht + hy))
        if pivot:
            c_ = Vector((0, .08, .22)); s.head.location = hp + (Euler((hpi, 0, ht + hy)).to_matrix() @ c_ - s.head.rotation_euler.to_matrix() @ c_) * pivot
        cpn, ct = bodyp(0, .36, .165); s.collar.location = cpn + Vector((0, -.05 * lie, .03 - .05 * lie)); s.collar.rotation_euler = Euler((math.radians(-38) + pitch * .6 + hpi * .4, 0, ct + hy * .5))
        # legs
        for kx, (hx, hy0) in s.HIP.items():
            front = kx[0] == "F"; L, P = s.legs[kx]
            hip, t = bodyp(hx, hy0, -.05)
            rest = Vector((hx * 1.02, hy0 + (.02 if front else -.01), 0))
            if k and abs(bend) > .01:
                b, _ = bodyp(hx, hy0, 0); rest = Vector((b.x, b.y, 0))
            lift = 0; pyaw = t
            if gait is not None and lie < .5 and sit < .5:
                f = (gait + s.PH[kx]) % 1; st = .6; A = turn * st / 2
                if f < st: a = lerp(A, -A, f / st)
                else:
                    u = (f - st) / (1 - st); a = lerp(-A, A, smooth(u)); lift = math.sin(math.pi * u) * .13
                cen = Vector((-radius, 0, 0)); d = rest - cen; ca, sa = math.cos(a), math.sin(a)
                rest = cen + Vector((d.x * ca - d.y * sa, d.x * sa + d.y * ca, 0)); pyaw += a
            if lie:
                tgt = Vector((hip.x * (1.15 if front else 1.6) , hip.y + (.33 if front else .16), 0)); rest = rest.lerp(tgt, down)
            if sit:
                tgt = Vector((hx * (1.0 if front else 1.9), (.27 if front else -.02), 0)); rest = rest.lerp(tgt, sit)
            ppit = -.6 * lift / .13 * .6
            if feet and kx in feet: o_ = feet[kx]; rest = rest + Vector((o_[0], o_[1], 0)); lift += o_[2]; ppit = o_[3] if len(o_) > 3 else -.25 * min(1, o_[2] / .1)
            foot = rest + Vector((0, 0, lift)); top = hip + Vector((0, 0, .03)); an = foot + Vector((0, -.0, .06))
            d = an - top; ln = max(d.length, .08)
            L.location = top; L.rotation_mode = "QUATERNION"; L.rotation_quaternion = (-d).to_track_quat("Z", "Y"); L.scale = (1, 1, ln / .47)
            P.location = foot; P.rotation_euler = (ppit, 0, pyaw)
        tp, tt = bodyp(0, -.47, .1); s.tail.location = tp; s.tail.rotation_euler = Euler((.35 + pitch * .3 + .5 * lie, wag, tt))
        # face
        for e in s.eyes: e.scale = (1, 1, 1)
        close = max(blink, half * .5)
        for L, sx in s.lids:
            L.rotation_euler = Euler((lerp(lerp(1.75, .12, half), -.95, blink), 0, -sx * .33)); L.hide_render = max(blink, half) < .02
        for b, sx in s.brows:
            bz = .392 + .025 * brow; hit = s.bvh.ray_cast(Vector((sx * .125, 1, bz)), Vector((0, -1, 0)))[0]; b.location = hit + Vector((0, -.004, 0)); b.rotation_euler = (.45, sx * (.04 + .4 * min(0, brow)), -sx * .45)
        a, cur = .0, smile
        pts = [(-.105, .088 + .055 * cur), (-.075, .088 + .012 * cur), (-.038, .083), (0, .118), (.038, .083), (.075, .088 + .012 * cur), (.105, .088 + .055 * cur)]
        for p, (u, v) in zip(s.mouth.splines[0].bezier_points, pts):
            hit = s.bvh.ray_cast(Vector((u, 1, v)), Vector((0, -1, 0)))[0] or Vector((u, .4, v))
            p.co = hit + Vector((0, .002, 0)); p.handle_left_type = p.handle_right_type = "AUTO" if abs(u) > .001 else "VECTOR"
        s.tongue.scale = (1, 1, max(.02, tongue)); s.tongue.hide_render = tongue < .05
        for E, sx, kind in s.ears:
            E.rotation_euler = Euler((0, (-sx * (.12 + ear)) if kind == "floppy" else sx * (.22 + ear), 0 if kind == "floppy" else -sx * .2))

def camera(loc, look, lens=50, scene=None):
    sc = scene or bpy.context.scene
    if not sc.camera:
        cd = bpy.data.cameras.new("cam"); sc.camera = link(bpy.data.objects.new("cam", cd)); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
    c = sc.camera; c.location = loc; c.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens; return c

def light(kind, loc, energy, color=(1, 1, 1), size=1., look=(0, 0, 0)):
    l = bpy.data.lights.new(kind, kind); l.energy = energy; l.color = color
    if kind == "SUN": l.angle = size
    elif kind == "AREA": l.size = size
    else: l.shadow_soft_size = size
    o = link(bpy.data.objects.new(kind, l)); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o

def world(top, bottom=None, strength=1.):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = strength
    if not bottom: bg.inputs["Color"].default_value = (*lin(top), 1); return
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs["Z"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], bg.inputs["Color"])
    r.color_ramp.elements[0].color = (*lin(bottom), 1); r.color_ramp.elements[1].color = (*lin(top), 1); r.color_ramp.elements[0].position = .0; r.color_ramp.elements[1].position = .45

def setup(res=(1080, 1920), pct=100, samples=32):
    sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
    sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 6
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.cycles.sample_clamp_indirect = 4
    r.resolution_x, r.resolution_y = res; r.resolution_percentage = pct; r.use_persistent_data = True
    r.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = 0
def shoot(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
