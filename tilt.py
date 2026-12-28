"""Episode 3: why dogs tilt their heads."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
CUTS = [("A", 0, 1.9), ("B", 1.9, 5.05), ("C", 5.05, 7.78), ("D", 7.78, 11.35), ("E", 11.35, 13.95), ("F", 13.95, 17.2), ("G", 17.2, 20.6)]
def ball(loc, r=.16, col="#F0433A"):
    p = link(bpy.data.objects.new("ball", None)); a = ellipsoid("bl", (0, 0, 0), (r, r, r), mat("ball" + col, col, rough=.35, coat=.4)); bpy.ops.mesh.primitive_torus_add(major_radius=r * .985, minor_radius=r * .11, major_segments=48, minor_segments=10, rotation=(1.2, .3, 0)); b = bpy.context.object; b.data.materials.append(mat("ballw", "#FFFFFF", rough=.4)); b.data.polygons.foreach_set("use_smooth", [True] * len(b.data.polygons)); a.parent = b.parent = p; p.location = loc; return p
def bone(loc, s=1.):
    m = mat("boneT", "#FFF6E0", rough=.5); o = blend("bone", [((x, 0, 0), (.06, .045, .05)) for x in np.linspace(-.14, .14, 7)] + [((sx * .17, 0, sz * .05), (.065, .05, .06)) for sx in (-1, 1) for sz in (-1, 1)], voxel=.013, it=6, m=m); o.location = loc; o.scale = (s,) * 3; return o
def duck(loc, s=1.): p = chick(loc, .3, s); return p
def tilt3(d, r, **k): d.pose(head=(k.pop("hy", 0), k.pop("hp", 0), r), pivot=1, ear=k.pop("ear", 0) + max(0, abs(r) - 1.75) * 2.0, **k)
def ease(t, keys):
    """(time, value) keys, snappy with a little overshoot"""
    v = keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t >= t1: u = t - t1; v = b + (b - a) * -.18 * math.exp(-u * 9) * math.cos(u * 22) * 0 + (b - a) * .14 * math.exp(-u * 10) * math.sin(u * 24)
    return v
def snap(t, keys, d=.16):
    v = keys[0][1]
    for t1, b in keys[1:]:
        q = ramp(t, t1, t1 + d); u = max(0, t - t1 - d); v = lerp(v, b, q) + (b - v) * .16 * math.exp(-u * 11) * math.sin(u * 26) * (u > 0)
    return v
def wallroom(col, fl="#FFF1D6"):
    world("#FFFFFF", None, .55); box("w", (0, -3, 1), (16, .1, 10), mat("wall", col, rough=1), 0); box("f", (0, 0, -.05), (16, 9, .1), mat("flr", fl, rough=.8), 0)
    light("AREA", (-2.6, 3.6, 4), 300, (1, .95, .88), 1.8, (0, 0, .6)); light("AREA", (3, 3, 2.2), 110, (.88, .92, 1), 2.8, (0, 0, .6)); light("AREA", (0, -2, 3.4), 140, (1, .96, .9), 1.8, (0, 0, .7))
def eiffel(loc, s):
    m = mat("eif", "#8B6A52", rough=.7); p = link(bpy.data.objects.new("eif", None)); w = lambda z: .5 * math.exp(-z * 1.05) + .028; L = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            zs = np.linspace(0, 2.0, 13)
            for a, b in zip(zs, zs[1:]):
                t = max(.02, .1 * math.exp(-a * .9)); ca = Vector((sx * w(a), sy * w(a), a)); cb = Vector((sx * w(b), sy * w(b), b)); o = box("lg", (0, 0, 0), (t, t, (cb - ca).length + .02), m, .006, 1); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (cb - ca).to_track_quat("Z", "Y"); o.location = (ca + cb) / 2; L.append(o)
    for z in (.55, 1.1): q = 2 * w(z) + .14; L.append(box("pl", (0, 0, z), (q, q, .07), m, .01, 1))
    for z in np.linspace(.68, 2.0, 11): q = 2 * w(z) + .03; L.append(box("xb", (0, 0, z), (q, q, .018), m, 0))
    L.append(box("sp", (0, 0, 2.2), (.04, .04, .4), m, .005, 1)); L.append(ellipsoid("tp", (0, 0, 2.05), (.075, .075, .05), m))
    bpy.ops.mesh.primitive_torus_add(major_radius=.34, minor_radius=.03, major_segments=48, minor_segments=8, location=(0, .42, .1), rotation=(math.pi / 2, 0, 0)); L.append(bpy.context.object); L[-1].data.materials.append(m)
    for o in L: o.parent = p
    p.location = loc; p.scale = (s,) * 3; return p
def build(sc):
    R = random.Random(5)
    if sc == "A":
        room(); d = Dog("caramel")
        def f(t):
            r = snap(t, [(0, -.42), (.72, .46), (1.42, -.5)]); tilt3(d, r, z=.03, y=.1, sit=1, smile=.6, brow=.6, hp=-.03, wag=.4 * math.sin(t * 11), blink=blinkat(t, .62))
            camera((0, 3.55 - .12 * t, 1.3), (0, 0, .86), 42)
        return f
    if sc == "B":
        world("#7CC6F5", "#FFF3D6", 1.0); light("SUN", (-3, 3, 4.5), 3.4, (1, .93, .8), .06, (0, 0, 0)); box("g", (0, 0, -.05), (60, 60, .1), mat("grass", "#7CC05E", rough=1, noise=("#69AE4F", 1.2)), 0)
        for x, y, rx, h in ((-7, -30, 10, 1.5), (8, -33, 12, 1.9), (0, -36, 15, 1.4)): ellipsoid("hill", (x, y, 0), (rx, 3, h), mat("hill", "#5FA84E", rough=1))
        cols = []
        for i, (p, e, c) in enumerate((("caramel", "floppy", "#17A398"), ("grey", "pointy", "#F25F5C"), ("choco", "floppy", "#FFC93C"), ("cream", "pointy", "#5B7FFF"), ("black", "floppy", "#6BD66B"))):
            before = set(bpy.data.objects); d = Dog(p, e, c, "m%d" % i); d.pose(sit=1, smile=.7 if i % 2 else 1, tongue=.8 if i in (1, 4) else 0, head=(0, -.02, .0)); co = bpy.data.collections.new("m%d" % i)
            for o in set(bpy.data.objects) - before: bpy.context.scene.collection.objects.unlink(o); co.objects.link(o)
            cols.append(co)
        ins = []; k = 0
        for row in range(8):
            for col in range(5):
                e = bpy.data.objects.new("i", None); link(e); e.instance_type = "COLLECTION"; e.instance_collection = cols[(row * 2 + col) % 5]; x = (col - 2) * .98 + (.49 if row % 2 else 0) - .24; ins.append((e, x, -row * 1.02 - .4, R.uniform(0, TAU), k)); k += 1
        toys = [ball((-.98, 1.45, .23), .25), duck((-.33, 1.6, 0), 1.0), bone((.42, 1.6, .09), 1.7), hamster((1.05, 1.45, 0), -.2, .95)]; ty = [(o, o.location.copy(), o.scale.copy()) for o in toys]
        def f(t):
            u = t - 1.9
            for e, x, y, ph, k in ins:
                a = popin(t, 1.86 + .022 * k + .02); h = max(0, math.sin(t * 7.5 + ph)) * .10 * ramp(t, 3.7, 4.1); e.location = (x, y, h); e.scale = (max(a, .001),) * 3; e.rotation_euler = (0, .03 * math.sin(t * 5 + ph), -x * .05); e.hide_render = a < .01
            for i, (o, l, s) in enumerate(ty): a = popin(t, 3.72 + .13 * i); o.location = l + Vector((0, 0, .5 * (1 - ramp(t, 3.72 + .13 * i, 3.98 + .13 * i)))); o.scale = tuple(max(a, .001) * q for q in s)
            camera((0, 5.9 - .1 * u, 3.1), (0, -1.0, .32), 40)
        return f
    if sc == "C":
        wallroom("#8FA3C7", "#D7DEEB"); spec = [("grey", "pointy", "#F25F5C", 0, .45), ("choco", "floppy", "#FFC93C", -.98, -.35), ("cream", "pointy", "#5B7FFF", .98, -.35), ("black", "floppy", "#6BD66B", .52, -1.6), ("caramel", "floppy", "#FF8AD8", -.55, -1.6)]
        dg = [(Dog(a, b, c, "d%d" % i), x, y) for i, (a, b, c, x, y) in enumerate(spec)]; bl = ball((0, 0, 0), .15)
        def f(t):
            u = t - 5.05
            for i, (d, x, y) in enumerate(dg):
                hit = 5.95; w = math.exp(-max(0, t - hit) * 9) * (t > hit) * (i == 0); tw = .10 * (snap(t, [(0, 0), (6.75, 1), (7.25, 0)]) if i == 3 else 0)
                d.pose(x=x, y=y, yaw=-x * .1, sit=1, smile=-.05, half=.32, brow=.0, tongue=.7 if i in (0, 2) else 0, head=(0, .02 + .12 * w, tw), pivot=1, blink=blinkat(u, .5 + .31 * i, 1.7 + .23 * i), ear=.25 * w)
            a = (t - 5.45) / .5
            if a < 1: bl.location = (lerp(2.2, .0, a), lerp(2.4, 1.2, a), lerp(.9, 1.12, a) + .5 * math.sin(math.pi * max(0, a)))
            else: b = min(1.6, t - 5.95); bl.location = (-.62 * b, 1.2 + .5 * min(b, .8), max(.15, 1.12 + 1.1 * b - 4.9 * b * b) if b < .6 else .15 + .18 * abs(math.sin((b - .6) * 9)) * math.exp(-(b - .6) * 4))
            bl.rotation_euler = (t * 6, t * 3, 0); camera((0, 5.0 - .08 * u, 2.1), (0, -.35, .62), 40)
        return f
    if sc == "D":
        world("#FFF6E0", None, .55); box("wall", (0, -2.6, 2), (14, .1, 9), mat("wall", "#FFC629", rough=1), 0); box("fr", (0, -2.5, 1.75), (4.4, .1, 2.6), mat("wood", "#A8662F", rough=.5), .05); box("bd", (0, -2.45, 1.75), (4.2, .1, 2.4), mat("brd", "#1F5C4A", rough=.95), .02); box("f", (0, 0, -.05), (14, 8, .1), mat("fl", "#D29A60", rough=.5), 0)
        words = []
        for s, sz, x, z in (("BALL", .24, .72, 2.62), ("DUCK", .24, -.72, 2.62), ("BONE", .24, .78, 2.2), ("SOCK", .24, -.78, 2.2)): o = txt(s, sz, "#DFF2E6", .001, rough=1.); o.location = (x, -2.38, z); words.append(o)
        d = Dog("caramel"); glasses(d); grad(d); bk = ["#E4574C", "#5B6FD6", "#2E9FB0", "#FFC93C", "#9B6BD6", "#4E9B49"]
        for sx in (-1, 1):
            for i in range(5 if sx < 0 else 4): box("bk", (sx * (.92 + R.uniform(-.05, .05)), -.15, .07 + i * .135), (.62, .46, .125), mat("bk%d" % ((i * 2 + (sx > 0)) % 6), bk[(i * 2 + (sx > 0)) % 6], rough=.6), .015, 3, (0, 0, R.uniform(-.25, .25)))
        duck((-.92, -.1, .675), .8); ball((.92, -.1, .73), .17)
        light("AREA", (-2.6, 3.6, 4), 300, (1, .95, .88), 1.8, (0, 0, .6)); light("AREA", (3, 3, 2.2), 110, (.88, .92, 1), 2.8, (0, 0, .6)); light("AREA", (0, -1.8, 3.6), 120, (1, .96, .9), 1.8, (0, 0, .7))
        def f(t):
            for o in words: o.hide_render = t > 10.0
            r = snap(t, [(0, 0), (8.4, .22), (9.26, -.3), (10.05, .5), (10.7, -.5)]); tilt3(d, r, sit=1, smile=1, brow=.5, wag=.4 * math.sin(t * 10), blink=blinkat(t, 8.9, 11.1)); e = ramp(t, 7.78, 9.3); camera((0, lerp(4.9, 3.9, e), 1.5), (0, 0, lerp(.95, .98, e)), 41)
        return f
    if sc == "E":
        wallroom("#FF8FA3", "#FFE3E6"); d = Dog("caramel"); wm = mat("cloudw", "#FFFFFF", rough=.9, emit=.25); cl = cloud((-.26, -.3, 1.98), .9, wm); b = ball((-.26, .06, 1.98), .18); dots = [ellipsoid("dt", (x, .1, z), (r, r, r), wm) for x, z, r in ((-.30, 1.44, .045), (-.34, 1.56, .065))]
        blb = link(bpy.data.objects.new("bulb", None)); g = ellipsoid("gl", (0, 0, 0), (.13, .13, .145), mat("bulbg", "#FFE45C", rough=.2, emit=2.2)); h = box("bs", (0, 0, -.165), (.1, .1, .09), mat("steel", "#8892A6", rough=.35, metal=.6), .02); g.parent = h.parent = blb; pl = light("POINT", (.62, .35, 1.75), 0, (1, .85, .4), .1)
        def f(t):
            r = snap(t, [(0, 0), (11.8, .5)]); hp = ramp(t, 13.0, 13.12) * (1 - ramp(t, 13.12, 13.4)); tilt3(d, r * (1 - ramp(t, 12.96, 13.08)), sit=1, x=.08, smile=lerp(.3, 1, ramp(t, 12.98, 13.1)), brow=lerp(.2, 1, ramp(t, 12.98, 13.1)), tongue=ramp(t, 13.0, 13.15) * .9, z=.10 * math.sin(math.pi * min(1, max(0, (t - 13.0) / .28))), wag=lerp(.1, .7, ramp(t, 13, 13.1)) * math.sin(t * 15), ear=.4 * hp)
            for i, q in enumerate(dots): k = popin(t, 12.05 + .08 * i); q.scale = (max(k, .001),) * 3
            k = popin(t, 12.2); cl.scale = (.9 * max(k, .001),) * 3; k = popin(t, 12.38); b.scale = (max(k, .001),) * 3; b.rotation_euler = (0, t * 1.5, t * 2); b.location.z = 1.98 + .02 * math.sin(t * 5)
            k = popin(t, 13.0); blb.scale = (max(k, .001),) * 3; blb.location = (.62, .1, 1.72 + .03 * math.sin(t * 8)); pl.data.energy = 25 * min(1, k); camera((0, 3.85 - .1 * (t - 11.35), 1.5), (.0, 0, 1.13), 40)
        return f
    if sc == "F":
        room(); d = Dog("caramel")
        def f(t):
            keys = [(0, 0), (14.3, .35), (14.9, math.pi / 4), (15.4, math.pi / 2), (15.9, math.pi * .75), (16.35, math.pi)]; r = snap(t, keys, .2); sh = .012 * ramp(t, 15.4, 16.3); tilt3(d, r, z=.03, y=.1, sit=1, smile=.7, brow=.5, half=0, tongue=.9 * ramp(t, 16.4, 16.6), wag=.4 * math.sin(t * 11), blink=blinkat(t, 14.0, 16.9))
            camera((sh * math.sin(t * 57), 3.75 - .06 * (t - 14), 1.32 + sh * math.cos(t * 49)), (0, 0, .88), 41)
        return f
    # G Paris
    world("#F7A6B8", "#FFE9C9", .95); light("SUN", (-3, 4, 3), 2.8, (1, .85, .68), .06, (0, 0, 0)); light("AREA", (2.5, 4, 2.6), 130, (.95, .88, 1), 2.6, (0, 0, .8)); box("g", (0, 0, -.05), (60, 60, .1), mat("pv", "#E9D9C4", rough=.95), 0); box("lawn", (0, -9, -.03), (60, 9, .1), mat("lawn", "#86B76A", rough=1), 0)
    eiffel((-1.1, -9, 0), 2.35); sky = mat("cloudp", "#FFF7F0", rough=1, emit=.2); cl = [cloud((x, -14, z), s, sky) for x, z, s in ((2.6, 6.2, 1.5), (-3.6, 7.4, 1.2), (.6, 8.0, .9))]
    for i in range(7):
        x = -9 + i * 3; h = 2.3 + (i * 7 % 3) * .5
        if abs(x + 1.25) > 1.5: box("bd", (x, -16, h / 2), (2.7, 1.5, h), mat("bd%d" % (i % 3), ["#F2DDBE", "#EBCFAE", "#F7E6CC"][i % 3], rough=.9), .03); box("rf", (x, -16, h + .25), (2.75, 1.4, .55), mat("rfg", "#7C8AA5", rough=.7), .12)
    for x in (-2.0, 1.9): bpy.ops.mesh.primitive_cylinder_add(radius=.05, depth=2.3, location=(x, -2.4, 1.15)); bpy.context.object.data.materials.append(mat("lamp", "#2C3A45", rough=.4)); ellipsoid("lg", (x, -2.4, 2.4), (.15, .15, .18), mat("lmpg", "#FFF0B8", emit=1.6))
    # cafe table + baguette + croissant
    bpy.ops.mesh.primitive_cylinder_add(radius=.42, depth=.05, vertices=64, location=(.95, .55, .62)); bpy.context.object.data.materials.append(mat("tab", "#FFFDF6", rough=.35, coat=.3)); bpy.ops.mesh.primitive_cylinder_add(radius=.035, depth=.6, location=(.95, .55, .3)); bpy.context.object.data.materials.append(mat("lamp", "#2C3A45", rough=.4))
    crust = mat("crust", "#B96F2C", rough=.7, noise=("#E2A456", 9), bump=.5, bscale=22); bg = blend("bag", [((x, 0, .012 * math.cos(x * 5)), (.09, .085 * math.sqrt(max(.1, 1 - (x / .47) ** 4)), .075 * math.sqrt(max(.1, 1 - (x / .47) ** 4)))) for x in np.linspace(-.42, .42, 13)], voxel=.013, it=8, m=crust)
    for k in range(4): s = ellipsoid("cut", (-.24 + k * .16, .0, .072), (.045, .02, .012), mat("crumb", "#FBE6BE", rough=.9), 16, 8, (0, 0, .6)); s.parent = bg
    cr = blend("croi", [((.13 * math.cos(a), .13 * math.sin(a), .04), (.05 + .025 * math.sin(a), .05 + .02 * math.sin(a), .045 + .02 * math.sin(a))) for a in np.linspace(.1, math.pi - .1, 9)], voxel=.012, it=4, m=crust); cr.location = (.92, .6, .655)
    d = Dog("caramel", collar="#E63946"); br = link(bpy.data.objects.new("beret", None)); br.parent = d.head; m = mat("beret", "#D7263D", rough=.9, sheen=.6, bump=.3, bscale=60); q = [ellipsoid("b1", (.03, .02, .055), (.29, .28, .085), m, 48, 24, (0, .12, 0)), ellipsoid("b2", (0, .02, .0), (.21, .21, .04), m, 40, 16), ellipsoid("b3", (.03, .02, .15), (.014, .014, .035), m, 12, 8)]
    for o in q: o.parent = br
    br.location = (0, .03, .475); br.rotation_euler = (-.08, .16, 0); mu = blend("mus", [((sx * x, .43 - x * x * 2.2, .128 + .10 * max(0, x - .06) - .0 * x), (.028, .02, max(.01, .024 - x * .07))) for sx in (-1, 1) for x in np.linspace(.02, .2, 9)] + [((sx * .215, .325, .158), (.012, .012, .018)) for sx in (-1, 1)], voxel=.008, it=3, m=mat("musm", "#2A1B18", rough=.6)); mu.parent = d.head
    ring = bpy.data.objects["bag"]
    def f(t):
        u = t - 17.2; r = math.pi * (1 - ramp(t, 17.22, 17.42)) + .16 * ramp(t, 17.4, 17.6); tilt3(d, r, sit=1, smile=.8, half=.62 * ramp(t, 17.35, 17.6), brow=lerp(0, .9, ramp(t, 18.9, 19.05)) - lerp(0, .5, ramp(t, 19.5, 19.7)), hy=-.08, blink=blinkat(t, 20.1), wag=.2 * math.sin(t * 4), feet={"FR": (.05, .06, .30, -.6)})
        ring.location = (.40, .62, .62); ring.rotation_euler = (.15, -1.05, .15); e = ramp(u, 0, 3.2); camera((0, lerp(4.6, 4.1, e), 1.2), (.06, 0, 1.08), 40)
        for i, c in enumerate(cl): c.location.x += 0
    return f
if __name__ == "__main__": main(build, CUTS)
