"""Episode 2: why cats knead."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
CUTS = [("A", 0, 1.75), ("B", 1.75, 3.6), ("B2", 3.6, 6.1), ("C", 6.1, 8.7), ("D", 8.7, 11.0), ("E", 11.0, 13.9), ("F", 13.9, 15.5), ("F2", 15.5, 17.2), ("G", 17.2, 19.45), ("H", 19.45, 22.75)]
def chef(c):
    p = link(bpy.data.objects.new("chef", None)); p.parent = c.head; m = mat("chef", "#FFFFFF", rough=.8, sheen=.3); a = blend("top", [((0, 0, .3), (.21, .2, .13)), ((-.13, 0, .27), (.12, .13, .11)), ((.13, 0, .27), (.12, .13, .11)), ((0, .11, .27), (.13, .12, .11)), ((0, -.1, .27), (.13, .12, .11)), ((0, 0, .14), (.155, .15, .13))], voxel=.018, it=5, m=m); a.parent = p; p.location = (0, .03, .40); return p
def blanket(loc, sx, sy, cols, n=(5, 4), h=.09):
    for i in range(n[0]):
        for j in range(n[1]): box("q", (loc[0] + (i - (n[0] - 1) / 2) * sx / n[0], loc[1] + (j - (n[1] - 1) / 2) * sy / n[1], loc[2]), (sx / n[0] + .012, sy / n[1] + .012, h), mat("q" + cols[(i + j) % len(cols)], cols[(i + j) % len(cols)], rough=.95, sheen=.5, bump=.35, bscale=30), .035, 4)
def build(sc):
    R = random.Random(7)
    if sc == "A":
        world("#FFF1E0", None, .55); box("wall", (0, -4.2, 2.5), (12, .1, 8), mat("wall", "#8CCBBE", rough=.9), 0); box("hb", (0, -3.3, .5), (3.6, .18, 1.5), mat("hb", "#C98F56", rough=.5), .1, 5)
        box("mat", (0, -.4, -.25), (3.4, 6, .5), mat("sheet", "#FFFDF7", rough=.95, sheen=.3), .12, 5)
        duv = blend("duvet", [((0, .55, .02), (1.35, 1.7, .36)), ((0, -.6, 0), (1.2, 1.2, .33)), ((-.38, -2.35, .1), (.34, .5, .42)), ((.38, -2.35, .1), (.34, .5, .42)), ((-.42, -1.5, 0), (.4, 1., .3)), ((.42, -1.5, 0), (.4, 1., .3))], voxel=.05, it=10, m=mat("duvet", "#5B7FFF", rough=.95, sheen=.5, bump=.3, bscale=14))
        box("wf", (-1.3, -4.12, 2.9), (1.5, .1, 1.6), mat("white", "#FFF8EC", rough=.5), .03); box("wg", (-1.3, -4.08, 2.9), (1.3, .09, 1.4), mat("glass", "#BDE8FF", rough=.2, emit=1.1), 0)
        light("AREA", (-2.6, 2.6, 4.0), 260, (1, .92, .82), 1.8, (0, -.3, .5)); light("AREA", (3, 2.4, 2.4), 90, (.85, .9, 1), 2.5, (0, 0, .5)); light("AREA", (0, -3, 3.6), 110, (1, .94, .86), 2, (0, 0, .5))
        c = Cat("tux"); h = chef(c)
        def f(t):
            fe, a = knead(t + .1, 2.0, .13); c.pose(y=-.55, z=.33, lie=.42, feet=fe, head=(.04 * a, -.02 * abs(a), .05 * a), half=.25, smile=.8, wag=.3 * math.sin(t * 4), bob=.02 * abs(a), pupil=1.15)
            k = popin(t, 1.02); h.scale = (max(k, .001),) * 3
            for q in h.children: q.hide_render = k <= .01
            camera((.05 * math.sin(t * 2), 3.1 - .12 * t, 1.55), (0, -.7, .8), 38)
        return f
    if sc in ("B", "B2"):
        world("#FFE9CF", None, .5); box("wall", (0, -3.4, 2.5), (60, .1, 8), mat("wall", "#6FB3A8", rough=.95), 0); box("fl", (0, 0, -.05), (60, 9, .1), mat("fl", "#B9774A", rough=.6, noise=("#A5663C", 3)), 0)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.22, minor_radius=.15, major_segments=90, minor_segments=24, location=(0, 0, .17)); t0 = bpy.context.object; t0.scale = (1, .86, 1); t0.data.polygons.foreach_set("use_smooth", [True] * len(t0.data.polygons)); t0.data.materials.append(mat("bask", "#8E78D8", rough=.9, sheen=.6, bump=.4, bscale=30)); ellipsoid("cu", (0, 0, .05), (1.2, 1.0, .1), mat("cu", "#FFF6E8", rough=.95, sheen=.6, bump=.5, bscale=30), 64, 24)
        mom = Cat("ginger", "#17A398", "mom"); kits = [Cat(p, c, "k%d" % i) for i, (p, c) in enumerate((("ginger", "#FFC93C"), ("tux", "#F25F5C"), ("grey", "#5B7FFF")))]
        for k in kits: k.root.scale = (.43,) * 3; k.collar.hide_render = True; k.tag.hide_render = True
        hs = [heart(.09), heart(.07), heart(.08)]
        light("AREA", (-2.4, 3.2, 3.6), 260, (1, .86, .68), 1.6, (0, 0, .3)); light("AREA", (2.8, 2.6, 2), 80, (1, .9, .85), 2.5, (0, 0, .3)); light("AREA", (0, -2.4, 3), 110, (1, .88, .72), 2, (0, 0, .4))
        def f(t):
            br = .02 * math.sin(t * 2.4); mom.pose(x=.05, y=-.28, z=.12, yaw=-math.pi / 2, lie=1, head=(.95, .05 + br, -.08), happy=t > 2.45, half=.5, smile=1, squash=br, wag=.2 * math.sin(t * 2), bend=.35)
            for i, k in enumerate(kits):
                fe, a = knead(t + i * .23, 2.3, .2, .2); k.pose(x=-.47 + i * .43, y=.2 + .03 * a, z=.12, yaw=math.pi + (.12, 0, -.14)[i], lie=.25, feet=fe, head=(0, .12 + .05 * a, .05 * a), happy=True, smile=.8, wag=.5 * math.sin(t * 9 + i * 2))
            for i, h in enumerate(hs):
                u = ((t * .55 + i / 3) % 1); h.location = (-.7 + i * .55 + .08 * math.sin(t * 3 + i), -.2, .75 + u * .85); s = (.09, .07, .08)[i] * min(1, u * 5) * (1 - ramp(u, .75, 1)); h.scale = (max(s, .001),) * 3; h.rotation_euler = (0, .2 * math.sin(t * 4 + i), 0)
            if sc == "B": camera((-.25 + .1 * (t - 1.75), 3.9, 1.75), (0, -.1, .48), 42)
            else: e = (t - 3.6) / 2.5; camera((-2.55 + .35 * e, 1.15, .92), (-.1, .02, .36), 47)
        return f
    if sc in ("C", "G", "F", "F2"):
        room()
    if sc == "C":
        c = Cat("tux"); pillow((0, .1, .2), (.92, .8, .24), "#F7A6B8"); hs = [heart(.1) for _ in range(6)]
        def f(t):
            fe, a = knead(t, 1.5, .13); c.pose(y=.0, z=.36, lie=.4, feet=fe, happy=True, smile=1, brow=.5, head=(.05 * a, -.03, .10 * math.sin(t * 2.2)), bob=.015 * a + .004 * math.sin(t * 90), wag=.3 * math.sin(t * 3))
            for i, h in enumerate(hs):
                u = ((t * .5 + i / 6) % 1); s = .11 * min(1, u * 4) * (1 - ramp(u, .8, 1)); h.location = ((-1) ** i * (.35 + .1 * i) + .08 * math.sin(t * 3 + i), .1, .95 + u * 1.0); h.scale = (max(s, .001),) * 3; h.rotation_euler = (0, .25 * math.sin(t * 4 + i), 0)
            camera((.25 - .15 * (t - 6.1), 3.9 - .12 * (t - 6.1), 1.5), (0, -.1, .72), 41)
        return f
    if sc == "D":
        world("#EDE4FF", None, .55); box("w", (0, -2.4, 1), (12, .1, 9), mat("wall", "#9C7BEA", rough=1), 0); box("f", (0, 0, -.05), (12, 7, .1), mat("wall", "#9C7BEA", rough=1), 0)
        c = Cat("tux"); L, P = c.legs["FR"]; pads = []; pm = mat("pad", "#FF8FA8", rough=.4, sss=.2, emit=.05)
        for x, y, rx, ry in ((0, .03, .046, .036), (-.045, .1, .02, .024), (0, .118, .02, .025), (.045, .1, .02, .024)): p = ellipsoid("pad", (x, y, -.004), (rx, ry, .014), pm); p.parent = P; pads.append(p)
        wisps = []; wm = mat("wisp", "#FF5FA2", rough=.4, emit=1.2)
        for i in range(22): wisps.append((ellipsoid("wi", (0, 0, 0), (1, 1, 1), wm, 16, 10), R.uniform(0, 1), R.uniform(-1, 1), R.uniform(.02, .042)))
        light("AREA", (-2.2, 3.4, 3.4), 210, (1, .95, .9), 1.6, (0, 0, .8)); light("AREA", (2.8, 2.6, 1.8), 90, (.95, .85, 1), 2.5, (0, 0, .8)); light("AREA", (0, -1.8, 2.8), 120, (1, .9, 1), 1.4, (0, 0, .9))
        def f(t):
            u = ramp(t, 8.8, 9.25); w = .03 * math.sin(t * 5); c.pose(sit=1, feet={"FR": (.06 * u + w, .40 * u, .60 * u, 1.45 * u)}, head=(-.12 * u, .04, .10 * u), smile=.9, half=.2, pupil=1.1, wag=.3 * math.sin(t * 3))
            bpy.context.view_layer.update(); pc = P.matrix_world @ Vector((0, .07, -.02))
            g = ramp(t, 9.85, 10.1)
            for o, ph, x, r in wisps:
                q = ((t * .8 + ph) % 1); o.location = pc + Vector((x * .14 * (1 + q) + .04 * math.sin(q * 9 + ph * 7), .05 + .1 * q, .02 + q * .55)); k = r * g * min(1, q * 6) * (1 - q); o.scale = (max(k, .0005),) * 3; o.hide_render = k < .002
            for p in pads: p.scale = (1 + .16 * g * max(0, math.sin(t * 11)),) * 3
            e = ramp(t, 9.3, 10.6); camera((lerp(0, .1, e), lerp(4.3, 2.55, e), 1.1), (lerp(.05, .16, e), 0, lerp(.8, .84, e)), 50)
        return f
    if sc == "E":
        world("#FFF6E0", None, .55); box("w", (0, -3.4, 1), (14, .1, 9), mat("wall", "#FFC629", rough=1), 0); blanket((0, .2, -.06), 6, 6.4, ["#FFF6E6", "#FCE7CF"], (8, 8), .14); c = Cat("tux")
        pr = []; T = 11.45; i = 0
        while T < 13.7:
            sx = -1 if i % 2 else 1; k = i // 2; pr.append(Print((sx * (.34 + .3 * (k % 4)) + R.uniform(-.05, .05), .82 + .33 * ((k * 2) % 5) * .8 + R.uniform(-.06, .06), .016), T, 1.05, -sx * .25 + R.uniform(-.2, .2))); T += .24 if i < 5 else .13; i += 1
        light("AREA", (-2.6, 3.6, 4.2), 330, (1, .95, .88), 1.8, (0, .3, .2)); light("AREA", (3, 3, 2.4), 110, (.9, .93, 1), 3, (0, 0, .3)); light("AREA", (0, -2.4, 3.6), 120, (1, .95, .88), 2, (0, 0, .4))
        def f(t):
            fe, a = knead(t - .05, 2.1, .15, .16); c.pose(y=-.25, lie=.4, feet=fe, head=(0, -.10, .05 * a), half=.45, smile=.8, brow=-.2, bob=.02 * abs(a), wag=.35 * math.sin(t * 4))
            for p in pr: p.set(t)
            camera((0, 3.7, 2.75 - .1 * (t - 11)), (0, .15, .3), 42)
        return f
    if sc in ("F", "F2"):
        c = Cat("tux"); pr = []
        if sc == "F":
            blanket((0, .15, .16), 2.1, 1.9, ["#6EC6CA", "#FFF6E6", "#F7A6B8"], (5, 4), .26); T = 14.80
            for i, (x, y) in enumerate(spread(R, 13, lambda R: (R.uniform(-.95, .95), R.uniform(.42, 1.0)), .27)): pr.append(Print((x, y, .295), T + .03 * i, .85, R.uniform(-.6, .6)))
            for i in range(6): pr.append(Print((-.85 + i * .34, 1.115, R.uniform(.13, .18)), T + .04 * i, .6, R.uniform(-.4, .4), True))
        else:
            T = 16.49
            for i, (x, z) in enumerate(spread(R, 14, lambda R: (R.uniform(-1.05, 1.45), R.uniform(.86, 1.2)), .3)): pr.append(Print((x, -2.145, z), T + .03 * i, .85, R.uniform(-.6, .6), True))
            for i, (x, z) in enumerate(spread(R, 9, lambda R: (R.uniform(-.95, 1.35), R.uniform(.24, .46)), .28)): pr.append(Print((x, -1.468, z), T + .04 * i, .8, R.uniform(-.6, .6), True))
            for x in (-1.2, 1.6): pr.append(Print((x, -1.445, .55), T + .1, .8, R.uniform(-.5, .5), True))
        T0 = 14.82 if sc == "F" else 16.51
        def f(t):
            u = t - T0; sl = math.exp(-max(0, u) * 9) * (u > 0); up = ramp(t, T0 - .25, T0 - .08) * (1 - ramp(t, T0 - .06, T0)); kw = dict(half=lerp(.1, .75, ramp(t, T0, T0 + .15)), brow=lerp(.4, -.5, ramp(t, T0, T0 + .1)), smile=.9, feet={"FR": (0, .1, .30 * up, -.5 * up), "FL": (0, .06, 0)}, squash=-.07 * sl, wag=.35 * math.sin(t * 5), head=(.0, -.02 + .1 * sl, .12 * ramp(t, T0 + .1, T0 + .4)))
            if sc == "F": c.pose(y=-.15, z=.29, lie=.25, **kw); camera((0, 4.0 - .1 * (t - 13.9) - .1 * sl, 1.95), (0, .0, .62), 42)
            else: c.pose(x=.2, y=-1.88, z=.585, lie=.25, **kw); camera((.15, 2.35 - .1 * (t - 15.5) - .1 * sl, 1.7), (.2, -2, .92), 41)
            for p in pr: p.set(t)
        return f
    if sc == "G":
        dim(.2, (.55, .65, 1), "#20264A"); light("POINT", (-1.9, -1.3, 1.9), 60, (1, .75, .42), .2); light("AREA", (2.2, 3.4, 3), 60, (.6, .7, 1), 2, (0, 0, .6))
        for o in bpy.data.objects:
            if o.name.startswith("wg"): o.data.materials.clear(); o.data.materials.append(mat("night", "#1B2A5E", rough=.3, emit=.8))
        ellipsoid("moon", (-1.3, -2.84, 2.8), (.2, .02, .2), mat("moon", "#FFF4C2", emit=3.)); pillow((0, .1, .2), (.92, .8, .24), "#F7A6B8"); c = Cat("tux"); pr = []; n = 110
        L = [("w", p) for p in spread(R, 46, lambda R: (lambda x, z: None if (-1.95 < x < -.35 and 1.7 < z < 3.4) or (.5 < x < 1.6 and 2.1 < z < 3.1) else (x, z))(R.uniform(-2.1, 2.1), R.uniform(1.42, 3.75)), .31)]
        L += [("s", p) for p in spread(R, 10, lambda R: (R.uniform(-1.05, 1.45), R.uniform(.88, 1.2)), .3)] + [("c", p) for p in spread(R, 8, lambda R: (R.uniform(-.95, 1.35), R.uniform(.24, .46)), .3)] + [("r", p) for p in spread(R, 26, lambda R: (lambda x, y: (x, y) if 1.0 < math.hypot(x, y - .1) < 2.1 and y > -.6 else None)(R.uniform(-1.7, 1.7), R.uniform(-.6, 2.2)), .36)]
        R.shuffle(L); n = len(L)
        for i, (k, (x, y)) in enumerate(L):
            T = 17.35 + 1.9 * (i / n) ** .62
            if k == "w": pr.append(Print((x, -2.945, y), T, R.uniform(1.0, 1.25), R.uniform(-.7, .7), True))
            elif k == "s": pr.append(Print((x, -2.145, y), T, .85, R.uniform(-.7, .7), True))
            elif k == "c": pr.append(Print((x, -1.468, y), T, .8, R.uniform(-.7, .7), True))
            else: pr.append(Print((x, y, .034 if math.hypot(x, y - .1) < 1.65 else .008), T, 1., R.uniform(0, TAU)))
        def f(t):
            u = t - 17.2; fe, a = knead(t * 1. + u * u * .35, 3.2, .16); c.pose(y=0, z=.36, lie=.4, feet=fe, head=(.06 * a, .04, .05 * a), half=0, pupil=1.35, smile=1, brow=.5, bob=.03 * abs(a), ear=.1 * abs(a), wag=.6 * math.sin(t * 12))
            for p in pr: p.set(t)
            k = .012 * ramp(u, .4, 2); camera((k * math.sin(t * 60), 3.4 + .55 * u + k * math.sin(t * 47), 1.7 + .08 * u), (0, -.35, .85 + .1 * u), 39)
        return f
    # H: outside
    world("#FFB48A", "#FFE6B8", .9); light("SUN", (-3, 4, 3.2), 3.4, (1, .84, .66), .06, (0, 0, 0)); light("AREA", (2.5, 5, 3), 160, (.95, .9, 1), 3, (0, 0, .8))
    box("g", (0, 0, -.05), (40, 40, .1), mat("grass", "#7CC05E", rough=1, noise=("#69AE4F", 1.2)), 0); box("path", (0, 2.4, .005), (1.05, 5.2, .04), mat("path", "#F3DFC0", rough=.9), .02)
    wl = mat("hw", "#FFF1DC", rough=.85); box("house", (0, -1.3, 1.15), (3.3, 2, 2.3), wl, .04); rf = mat("roof", "#E4574C", rough=.7)
    mesh_obj("gable", [(-1.65, -.3, 2.28), (1.65, -.3, 2.28), (0, -.3, 3.55), (-1.65, -2.3, 2.28), (1.65, -2.3, 2.28), (0, -2.3, 3.55)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2)], wl, False)
    for sx in (-1, 1): box("rf", (sx * .93, -1.25, 2.92), (2.42, 2.5, .14), rf, .04, 4, (0, sx * .655, 0))
    box("chim", (.95, -1.7, 3.5), (.34, .34, 1.0), mat("chim", "#B96A4B", rough=.9), .03); wh = mat("white", "#FFFDF7", rough=.5)
    box("dfr", (0, -.29, .78), (.92, .08, 1.56), wh, .03); box("door", (0, -.25, .75), (.76, .08, 1.42), mat("door", "#2E9FB0", rough=.45, coat=.3), .03); ellipsoid("knob", (-.27, -.18, .72), (.035, .035, .035), mat("tag", "#FFC93C", rough=.25, metal=.6)); box("cd", (0, -.205, .33), (.36, .03, .4), mat("cdr", "#1C6B78", rough=.5), .06)
    for sx in (-1, 1):
        box("wf", (sx * 1.07, -.29, 1.2), (.74, .08, .78), wh, .03); box("wg", (sx * 1.07, -.26, 1.2), (.6, .07, .64), mat("glass", "#FFE6A3", rough=.2, emit=.9), 0); box("wb", (sx * 1.07, -.22, 1.2), (.04, .06, .64), wh, .005); box("wb", (sx * 1.07, -.22, 1.2), (.6, .06, .04), wh, .005); box("fb", (sx * 1.07, -.16, .74), (.74, .2, .14), mat("fbx", "#C98F56", rough=.7), .02)
        for k in range(5): ellipsoid("fl", (sx * 1.07 - .28 + k * .14, -.14, .86), (.065, .065, .06), mat("flw%d" % (k % 2), ["#FF6B8A", "#FFD24D"][k % 2], rough=.7), 16, 10)
        for y in (.2, .9, 1.6, 2.3): ellipsoid("bush", (sx * (1.55 + .1 * (y % 2)), y, .13), (.27, .27, .24), mat("bush", "#4E9B49", rough=.9, bump=1., bscale=16), 24, 16)
    for x, y, s in ((-3.3, -4, 1.5), (3.5, -4.6, 1.8)): bpy.ops.mesh.primitive_cylinder_add(radius=.13 * s, depth=1.6 * s, location=(x, y, .8 * s)); bpy.context.object.data.materials.append(mat("bark", "#7B5232", rough=.9)); ellipsoid("tr", (x, y, 2.0 * s), (.8 * s, .8 * s, .95 * s), mat("bush", "#4E9B49", rough=.9, bump=1., bscale=16))
    for x, z in spread(R, 40, lambda R: (lambda x, z: None if (abs(x) < .6 and z < 1.72) or (.56 < abs(x) < 1.58 and .55 < z < 1.75) or (z > 2.1 and abs(x) > (3.3 - z) * 1.05) else (x, z))(R.uniform(-1.5, 1.5), R.uniform(.14, 3.1)), .3): Print((x, -.292, z), 0, R.uniform(.85, 1.05), R.uniform(-.6, .6), True).set(5)
    for i in range(3): Print((R.uniform(-.25, .25), -.2, .8 + .24 * i), 0, .7, R.uniform(-.5, .5), True).set(5)
    c = Cat("tux"); sg = link(bpy.data.objects.new("sign", None)); b = box("sb", (0, 0, .82), (1.02, .05, .52), mat("sbw", "#C98F56", rough=.6), .04); st = box("sp", (0, -.02, .35), (.08, .05, .8), mat("stick", "#A8662F", rough=.6), .01); tx = txt("CAT'S", .24, "#FFFFFF", .006); tx.location = (0, .032, .93); t2 = txt("HOUSE", .24, "#FFFFFF", .006); t2.location = (0, .032, .715)
    for o in (b, st, tx, t2): o.parent = sg
    sg.location = (-.86, 1.2, 0); sg.rotation_euler = (0, .05, -.1)
    case = link(bpy.data.objects.new("case", None)); q = [box("cs", (0, 0, .24), (.66, .24, .46), mat("case", "#5B6FD6", rough=.45, coat=.2), .06, 5), box("st1", (-.18, 0, .24), (.05, .255, .475), mat("strap", "#23193B", rough=.6), .01), box("st2", (.18, 0, .24), (.05, .255, .475), mat("strap", "#23193B", rough=.6), .01)]
    bpy.ops.mesh.primitive_torus_add(major_radius=.085, minor_radius=.02, location=(0, 0, .5), rotation=(math.pi / 2, 0, 0)); hd = bpy.context.object; hd.data.materials.append(mat("strap", "#23193B", rough=.6)); q.append(hd)
    for o in q: o.parent = case
    HIT = 20.72
    def f(t):
        u = t - 19.45; h = max(0, t - HIT); w = math.exp(-h * 8) * (t > HIT)
        c.pose(x=0, y=.55, sit=1, head=(-.05 - .25 * ramp(t, HIT - .1, HIT + .25) + .25 * ramp(t, 21.5, 21.8), .02, .08 * ramp(u, .2, .6)), half=lerp(.35, .7, ramp(t, 21.4, 21.7)), brow=-.55, smile=1, pupil=.75, wag=.35 * math.sin(t * 3.2), blink=blinkat(t, 20.3, 22.2), squash=-.03 * w)
        a = min(1, max(0, (t - (HIT - .5)) / .5)); bn = abs(math.sin(min(h * 9, math.pi))) * .16 * (h > 0) * (h < .35); case.location = (lerp(.1, .84, a), lerp(-.3, 1.3, a), lerp(1.2, 0, a * a) + .75 * math.sin(math.pi * a) + bn); case.rotation_euler = ((1 - a) * 5, .1 * math.exp(-h * 6) * math.sin(h * 30), .35 - (1 - a) * 3)
        for o in q: o.hide_render = a <= 0
        e = ramp(u, 0, 3.3); camera((0, lerp(6.7, 6.0, e), 1.5), (0, 0, lerp(1.35, 1.12, e)), 40)
    return f
if __name__ == "__main__": main(build, CUTS)
