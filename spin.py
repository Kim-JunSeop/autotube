"""Episode 1: why dogs spin before they lie down. Scenes A-G on one clock (seconds)."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pet import *
FPS = 24
CUTS = [("A", 0, 2.25), ("B", 2.25, 4.0), ("B2", 4.0, 6.0), ("C", 6.0, 10.5), ("D", 10.5, 13.4), ("E", 13.4, 16.3), ("F", 16.3, 18.75), ("G", 18.75, 21.75)]
TAU = 2 * math.pi

def spin(d, turns, **k):
    a = TAU * turns; tr = k.pop("turn", 1.05)
    d.pose(**{**dict(yaw=a + k.pop("yaw0", 0), bend=1.25, gait=a / tr, turn=tr, radius=.2, head=(.35, -.12, 0), wag=.25 * math.sin(a * 3), ear=.18 * abs(math.sin(a * TAU / tr / 2)), bob=.018 * math.sin(2 * TAU * a / tr / 1), smile=.6), **k})

def sock(c1, c2, name="sock"):
    s = blend(name, [((0, 0, z), (.062, .062, .07)) for z in np.linspace(0, .22, 6)] + [((0, y, -.03), (.06, .07, .055)) for y in (.03, .08, .13, .17)], voxel=.012, it=8, m=mat("cloth", vcol=True, rough=.9, sheen=.4, bump=.3, bscale=90))
    a, b = lin(c1), lin(c2); paint(s, lambda c: mixc(a, b, np.maximum(((c[:, 2] * 22) % 2 > 1).astype(float) * (c[:, 2] > .06), (c[:, 1] > .14).astype(float)))); return s

def pillow(loc, size, col, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1)
    for v in bm.verts:
        x, y, z = v.co; f = lambda q: math.copysign(abs(q) ** .5, q); v.co = (f(x) * (1 - .12 * y * y), f(y) * (1 - .12 * x * x), z * (1 - .25 * (x ** 4 + y ** 4)))
    bm.transform(Matrix.Diagonal((*size, 1))); me = bpy.data.meshes.new("pillow"); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat("pil" + col, col, rough=.85, sheen=.4, bump=.25, bscale=25)); o = link(bpy.data.objects.new("pillow", me)); o.location = loc; o.rotation_euler = rot; return o

def room():
    world("#FFF3E0", None, .55)
    wood = ["#C98F56", "#D29A60", "#BF854D", "#CF9459"]; random.seed(4)
    for i in range(-9, 10):
        off = random.uniform(-2, 0)
        for j in range(4): box("pl", (i * .42, -6 + off + j * 3.4 + 1.7, -.05), (.412, 3.39, .1), mat("wood" + str(k := random.randrange(4)), wood[k], rough=.45, coat=.15), .012, 2)
    box("wall", (0, -3.0, 2.5), (10, .1, 6), mat("wall", "#8CCBBE", rough=.9), 0); box("skirt", (0, -2.93, .1), (10, .06, .22), mat("white", "#FFF8EC", rough=.5), .02)
    sofa = mat("sofa", "#5B6FD6", rough=.85, sheen=.5, bump=.2, bscale=40)
    box("sb", (.2, -2.35, .75), (2.9, .4, 1.1), sofa, .18, 6); box("ss", (.2, -1.95, .35), (2.8, .95, .45), sofa, .14, 6)
    for sx in (-1, 1): box("sa", (.2 + sx * 1.4, -1.95, .5), (.35, 1.0, .72), sofa, .15, 6)
    pillow((-.65, -1.95, .82), (.3, .3, .12), "#FFC857", (1.25, .1, .15)); pillow((1.0, -1.95, .82), (.27, .27, .11), "#F7F1E3", (1.25, -.15, -.2))
    # window
    box("wf", (-1.15, -2.93, 2.55), (1.35, .1, 1.5), mat("white", "#FFF8EC", rough=.5), .03); box("wg", (-1.15, -2.9, 2.55), (1.15, .09, 1.3), mat("glass", "#BDE8FF", rough=.2, emit=1.1), 0)
    for s in ((.05, 1.3), (1.15, .05)): box("wb", (-1.15, -2.86, 2.55), (s[0], .1, s[1]), mat("white", "#FFF8EC", rough=.5), .01)
    # picture + lamp + plant
    box("pf", (1.05, -2.92, 2.6), (.9, .07, .7), mat("frame", "#7A4B2A", rough=.4), .02); box("pp", (1.05, -2.88, 2.6), (.76, .05, .56), mat("paper", "#FFE9C7", rough=.8), 0)
    ellipsoid("bone", (1.05, -2.85, 2.6), (.2, .02, .055), mat("bonec", "#F25F5C", rough=.6))
    for sx in (-1, 1):
        for sz in (-1, 1): ellipsoid("bn", (1.05 + sx * .2, -2.85, 2.6 + sz * .055), (.07, .02, .07), mat("bonec", "#F25F5C", rough=.6))
    ellipsoid("pot", (-1.95, -2.2, .28), (.27, .27, .3), mat("pot", "#F28F6B", rough=.6)); gr = mat("leaf", "#3E9B5B", rough=.5); random.seed(2)
    for i in range(16):
        a = random.uniform(0, TAU); u = random.uniform(.2, .75); ellipsoid("lf", (-1.95 + math.cos(a) * u * .42, -2.2 + math.sin(a) * u * .35, .75 + (1 - u) * .85), (.085, .02, .3), gr, 16, 10, (.2, 0, 0) if 0 else (math.sin(a) * -u, math.cos(a) * u, a))
    bpy.ops.mesh.primitive_cylinder_add(radius=1.75, depth=.03, vertices=96, location=(0, .1, .012)); rug = bpy.context.object; rug.data.materials.append(mat("rug", "#FFF1D6", rough=.95, sheen=.5, bump=.6, bscale=120))
    light("AREA", (-2.6, 3.0, 4.2), 330, (1, .9, .78), 1.6, (0, 0, .3)); light("AREA", (3.2, 3.0, 2.2), 90, (.8, .87, 1), 3, (0, 0, .5)); light("AREA", (.5, -1.6, 3.8), 110, (1, .93, .85), 1.8, (0, 0, .4))

def dogbed(z=0):
    bpy.ops.mesh.primitive_torus_add(major_radius=.86, minor_radius=.17, major_segments=80, minor_segments=24, location=(0, 0, .15 + z)); t = bpy.context.object; t.scale = (1, 1, .95)
    t.data.materials.append(mat("bed", "#E9637D", rough=.9, sheen=.6, bump=.25, bscale=30)); t.data.polygons.foreach_set("use_smooth", [True] * len(t.data.polygons))
    ellipsoid("cush", (0, 0, .06 + z), (.84, .84, .1), mat("cush", "#FBE3D6", rough=.95, sheen=.6, bump=.5, bscale=45), 64, 24)

class Blades:
    def __init__(s, n, area, h, w, cols, seed=1, hvar=.35, lean=.25, seg=4, skip=None):
        rng = np.random.default_rng(seed); x0, x1, y0, y1 = area
        p = np.stack([rng.uniform(x0, x1, n), rng.uniform(y0, y1, n)], 1); s.p = p; s.n = n; s.seg = seg
        s.h = h * rng.uniform(1 - hvar, 1 + hvar, n); s.a = rng.uniform(0, TAU, n); s.l = rng.uniform(0, lean, n); s.w = w * rng.uniform(.7, 1.3, n); s.ph = rng.uniform(0, TAU, n)
        nv = seg * 2 + 1; faces = []
        for i in range(n):
            o = i * nv
            for k in range(seg - 1): faces.append((o + 2 * k, o + 2 * k + 1, o + 2 * k + 3, o + 2 * k + 2))
            faces.append((o + 2 * seg - 2, o + 2 * seg - 1, o + 2 * seg))
        s.nv = nv; me = bpy.data.meshes.new("blades"); me.from_pydata(np.zeros((n * nv, 3)).tolist(), [], faces); s.ob = link(bpy.data.objects.new("blades", me)); s.me = me
        c = np.array([lin(q) for q in cols])[rng.integers(0, len(cols), n)]; t = np.concatenate([np.repeat(np.arange(seg) / seg, 2), [1.]]); g = np.concatenate([np.repeat(c[:, None], nv, 1) * (.35 + .75 * t[None, :, None]), np.ones((n, nv, 1))], 2)
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", g.astype(np.float32).ravel()); me.materials.append(mat("blade", vcol=True, rough=.75, sheen=.2)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); s.set()
    def set(s, t=0, flat=None, dirv=None, wind=.0):
        """flat 0..1 per blade; dirv angle the blade is pushed to"""
        lean = s.l + wind * (.5 + .5 * np.sin(t * 2.2 + s.p[:, 0] * 1.3 + s.p[:, 1] * .8 + s.ph * .2)); ang = s.a.copy()
        if flat is not None: lean = lean * (1 - flat) + 1.5 * flat; ang = np.where(flat > .05, dirv, ang)
        out = np.zeros((s.n, s.nv, 3)); x = np.zeros(s.n); z = np.zeros(s.n); ca, sa = np.cos(ang), np.sin(ang); wx, wy = -np.sin(s.a), np.cos(s.a); st = s.h / s.seg
        for k in range(s.seg + 1):
            u = k / s.seg; w = s.w * (1 - u ** 1.6)
            if k < s.seg:
                for q, sg in enumerate((-1, 1)): out[:, 2 * k + q] = np.stack([s.p[:, 0] + x * ca + sg * w * wx, s.p[:, 1] + x * sa + sg * w * wy, z + .012], 1)
            else: out[:, 2 * k] = np.stack([s.p[:, 0] + x * ca, s.p[:, 1] + x * sa, z + .012], 1)
            phi = lean * (.55 + .9 * u) if flat is None else lean * np.where(flat > .5, 1, .55 + .9 * u); phi = np.minimum(phi, 1.52); x = x + np.sin(phi) * st; z = z + np.cos(phi) * st
        s.me.vertices.foreach_set("co", out.astype(np.float32).ravel()); s.me.update()

def blinkat(t, *ts): return max([max(0, 1 - abs(t - q) / .09) for q in ts] + [0])

def build(sc):
    reset(); import pet; pet._m.clear()
    if sc == "A":
        room(); dogbed(); d = Dog()
        def f(t):
            n = -.12 + .62 * t + .02 * math.sin(t * 9); spin(d, n, z=.13, tongue=.8, smile=1)
            camera((.12 * math.sin(t), 4.05 - .2 * t, 1.62), (0, -.2, .5), 41)
        return f
    if sc in ("B", "B2"):
        world("#5FB4F0", "#FFE3B0", 1.0); sun = light("SUN", (-3, 2.5, 4), 4.2, (1, .86, .62), .05, (0, 0, 0))
        box("g", (0, -10, -.05), (60, 50, .1), mat("soil", "#C39A45", rough=1), 0)
        for x, y, rx, h, c in ((-7, -26, 9, 3.2, "#C7B36A"), (8, -28, 11, 4.2, "#B9A768"), (1, -31, 14, 3, "#D6C27C")): ellipsoid("hill", (x, y, 0), (rx, 3, h), mat("hill" + c, c, rough=1))
        for x, y, s in ((-3.4, -12, 1.25), (4.6, -16, 1.5)):
            bpy.ops.mesh.primitive_cylinder_add(radius=.13 * s, depth=2.4 * s, location=(x, y, 1.2 * s), rotation=(0, .12, 0)); bpy.context.object.data.materials.append(mat("bark", "#7B5232", rough=.9))
            for dx, dz, r in ((0, 2.5, 1.35), (-.9, 2.25, .8), (.95, 2.3, .85)): ellipsoid("ac", (x + dx * s, y, dz * s), (r * s, r * s * .8, .3 * s), mat("ac", "#7E9B45", rough=.9, bump=.8, bscale=6))
        ellipsoid("sun", (3.2, -40, 9), (1.8, 1.8, 1.8), mat("sunb", "#FFF6CF", emit=2.5))
        G = Blades(15000, (-3.4, 3.4, -8, 1.75), .66, .021, ["#F2C04E", "#E8B03A", "#FFDD85", "#D9B64A", "#EFCB62"], lean=.35)
        w = Dog("wolf", "pointy", name="wolf"); w.collar.hide_render = True; w.tag.hide_render = True
        r = np.hypot(G.p[:, 0], G.p[:, 1]); tang = np.arctan2(G.p[:, 1], G.p[:, 0]) + math.pi / 2 + .25
        def f(t):
            close = sc == "B2"; p = ramp(t, 3.9, 5.25); rad = lerp(.42, .92, p)
            near = G.p[:, 1] > .75
            fl = np.where(r < rad, 1.0, np.clip(1 - (r - rad) / .16, 0, 1)) * (lerp(.55, 1, p)); dr = tang
            G.set(t, fl, dr, .22)
            if t < 5.35: spin(w, .15 + (t - 2.25) * .72, smile=.3, head=(.35, -.15, 0))
            else:
                q = ramp(t, 5.35, 5.7); n = .15 + (5.35 - 2.25) * .72; tgt = round(n) + .02; w.pose(yaw=TAU * lerp(n, tgt, q), bend=1.25 * (1 - q) + .15, radius=.2 * (1 - q), lie=q, head=(.1, 0, 0), smile=.9, half=.35 * q, wag=.4 * math.sin(t * 14))
            if close: camera((.0, 3.1, 3.0 - .3 * (t - 4)), (0, .0, .12), 40)
            else: camera((.35 - .2 * (t - 2.25), 4.1, 1.75), (0, -.6, .72), 37)
        return f
    if sc in ("C", "D"):
        world("#EAF4FF" if sc == "C" else "#FFF0F6", None, .8); bg = "#A9D6F5" if sc == "C" else "#F7B7CE"
        box("wall", (0, -4.2, 3), (14, .1, 9), mat("wall", bg, rough=.95), 0)
        if sc == "C":
            ti = [mat("tile0", "#EAF2F8", rough=.12, coat=.6), mat("tile1", "#A9C6DC", rough=.12, coat=.6)]
            for i in range(-7, 8):
                for j in range(-7, 7): box("t", (i * .72, j * .72, -.05), (.712, .712, .1), ti[(i + j) % 2], .008, 2)
        else:
            box("g", (0, 0, -.05), (14, 11, .1), mat("under", "#8E3F8C", rough=1), 0)
            Blades(52000, (-3.0, 3.0, -4.1, 2.6), .125, .024, ["#C65BC0", "#D873D0", "#B44BB1", "#E48BDD"], lean=1.0, seg=3)
        light("AREA", (-2.8, 3.6, 5), (300 if sc == "C" else 420), (1, .95, .88), 2.6, (0, -.4, .3)); light("AREA", (3.5, 3, 3), 110, (.86, .9, 1), 3, (0, 0, .4)); light("AREA", (0, -3.4, 4.5), 150, (1, .95, .95), 2, (0, -.5, .4))
        spec = [("caramel", "floppy", "#17A398", 0, .75), ("choco", "floppy", "#FFC93C", -.9, -.3), ("cream", "pointy", "#5B7FFF", .9, -.3), ("grey", "pointy", "#F25F5C", -.6, -1.85), ("black", "floppy", "#6BD66B", .5, -1.95)]
        dogs = [(Dog(a, b, c, "d%d" % i), x, y) for i, (a, b, c, x, y) in enumerate(spec)]
        who = {2} if sc == "C" else {0, 1, 4}; T0 = 6.0 if sc == "C" else 10.5; z = 0 if sc == "C" else .07
        def f(t):
            u = t - T0
            for i, (d, x, y) in enumerate(dogs):
                face = -x * .16; dl = (.95 if sc == "C" else .35) + i * .13; bl = blinkat(u + i * .37, .6, 2.6)
                if i in who:
                    s0 = dl
                    if u < s0: d.pose(x=x, y=y, z=z, yaw=face, smile=.6, head=(0, .06, 0), wag=.35 * math.sin(t * 13 + i), blink=bl)
                    else:
                        n = (u - s0) * .85; q = ramp(u, s0, s0 + .3); spin(d, n, x=x, y=y, z=z, yaw0=face, bend=1.2 * q, radius=.18 * q, tongue=.7, smile=1)
                else:
                    q = ramp(u, dl, dl + .22); b = math.sin(min(1, max(0, (u - dl - .2) / .3)) * math.pi) * -.09
                    d.pose(x=x, y=y, z=z, yaw=face, lie=q, squash=b, half=.55 * ramp(u, dl + .4, dl + .8), smile=.3, head=(0, .06 - .1 * q, .1 * q * (-1) ** i), blink=bl, wag=.3 * math.sin(t * 9 + i) * (1 - q))
            camera((0, 5.35 - .1 * u, 3.0), (0, -.55, .16), 39)
        return f
    # E F G : the messy bed
    room(); H = .34
    lump = [((-.45, .25, .16), (.5, .42, .16), "#6EC6CA", (0, .1, .3)), ((.45, .1, .15), (.52, .44, .17), "#FFC857", (.05, -.08, -.4)), ((0, -.42, .17), (.6, .42, .17), "#F7F1E3", (-.1, 0, .1)), ((.02, .12, .29), (.46, .4, .12), "#E9637D", (0, .05, .8)), ((-.75, -.35, .13), (.36, .3, .13), "#9B8CE0", (0, .2, -.5)), ((.85, -.4, .13), (.34, .3, .13), "#F28F6B", (0, -.2, .5))]
    pil = [pillow(*l) for l in lump]; d = Dog(); d2 = [sock("#F25F5C", "#FFFFFF"), sock("#3E9B5B", "#FFE9A8"), sock("#5B6FD6", "#FFC857"), sock("#FFFFFF", "#F28F6B")]
    rest = [((-1.0, .72, .06), (1.5, 0, .7)), ((1.12, .62, .06), (1.5, 0, -.9)), ((.62, 1.0, .06), (1.5, 0, 2.4)), ((-.45, 1.12, .06), (1.5, 0, -2.2))]
    for s, (l, r) in zip(d2, rest): s.location = l; s.rotation_euler = r
    rings = []
    def turns(t):
        if t < 16.3: return 1.05 * (t - 13.4) + .0
        u = t - 16.3; return 1.05 * 2.9 + 1.05 * u + 1.9 * u * u
    if sc == "F":
        for i in range(9):
            h = .12 + i * .13; R = .5 + .055 * i + .05 * math.sin(i * 2.1); n = 40; vs = []; fs = []
            for k in range(n + 1):
                a = k / n * (3.6 + .5 * math.sin(i)); w = .05 * math.sin(math.pi * k / n) + .002
                vs += [(R * math.cos(a), R * math.sin(a), -w), (R * math.cos(a) * 1.04, R * math.sin(a) * 1.04, w)]
                if k: fs.append((2 * k - 2, 2 * k - 1, 2 * k + 1, 2 * k))
            col = ["#FFF6E6", "#F3B878", "#FFE1B8"][i % 3]; o = mesh_obj("ring", vs, fs, mat("ring" + col, col, rough=.6, alpha=.62, emit=.25)); o.location = (0, 0, H + h); rings.append((o, i))
        fly = [pillow((0, 0, 0), (.24, .24, .1), "#9B8CE0"), pillow((0, 0, 0), (.22, .22, .09), "#6EC6CA")]
    if sc == "G":
        board = box("board", (0, 0, .3), (.5, .035, .36), mat("board", "#FFFDF6", rough=.5), .03); stick = box("stick", (0, 0, -.02), (.05, .03, .34), mat("stick", "#C98F56", rough=.6), .012); par = link(bpy.data.objects.new("sign", None))
        cu = bpy.data.curves.new("txt", "FONT"); cu.body = "2/10"; cu.size = .235; cu.extrude = .006; cu.align_x = "CENTER"; cu.align_y = "CENTER"; fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if os.path.exists(fp): cu.font = bpy.data.fonts.load(fp)
        tx = link(bpy.data.objects.new("txt", cu)); cu.materials.append(mat("red", "#E63946", rough=.5)); tx.location = (0, .024, .3); tx.rotation_euler = (math.pi / 2, 0, math.pi)
        for o in (board, stick, tx): o.parent = par
    def f(t):
        if sc == "E":
            n = turns(t); spin(d, n, z=H + .02 * math.sin(n * TAU * 2), tongue=.6, smile=1)
            for i, p in enumerate(pil): p.rotation_euler = (lump[i][3][0] + .06 * math.sin(n * TAU + i * 1.7), lump[i][3][1] + .06 * math.cos(n * TAU + i), lump[i][3][2])
            camera((.0, 4.45 - .12 * (t - 13.4), 1.9), (0, -.15, .68), 41)
        elif sc == "F":
            n = turns(t); u = (t - 16.3) / 2.45; a = TAU * n; k = ramp(u, 0, .6)
            d.pose(z=H + .1 * k, yaw=a, bend=1.3, radius=.16, gait=n * 5, turn=.9, head=(.3, 0, 0), ear=.9 * k, tongue=.8, smile=1, wag=.5 * math.sin(a))
            for o, i in rings:
                o.rotation_euler = (.08 * math.sin(t * 7 + i), .08 * math.cos(t * 6 + i), a * .55 + i * 1.3); q = ramp(u, .02 * i, .2 + .05 * i); o.scale = (max(q, .01) * (1 + .12 * math.sin(t * 9 + i)),) * 2 + (1,); o.hide_render = q < .02
            for i, s in enumerate(d2 + fly):
                q = ramp(u, .1 + .05 * i, .45 + .05 * i); b = a * .42 + i * TAU / 6; R = 1.02 + .1 * math.sin(i * 2 + t * 3); l = rest[i][0] if i < 4 else (1.3 * (-1) ** i, .3, .1); z = .55 + .28 * i + .1 * math.sin(t * 8 + i)
                s.location = (lerp(l[0], R * math.cos(b), q), lerp(l[1], R * math.sin(b), q), lerp(l[2], z, q)); s.rotation_euler = (t * 9 * q + 1.5, t * 7 * q + i, b)
            sh = .035 * k; camera((sh * math.sin(t * 61), 4.45 + sh * math.sin(t * 47), 1.95 + sh * math.cos(t * 53)), (0, -.15, .82), 40)
        else:
            u = t - 18.75; st = math.exp(-u * 5) * math.sin(u * 22) * .16; hit = 1.95; w = math.exp(-max(0, u - hit) * 9) * (u > hit)
            up = ramp(u, .42, .66); over = math.exp(-max(0, u - .66) * 7) * math.sin(max(0, u - .66) * 26) * .12
            d.pose(z=H, yaw=.0 + st, sit=1, head=(st * .6, -.02 + .16 * w, .07 * ramp(u, .1, .4)), half=.88, brow=-.75, smile=-.45, blink=blinkat(u, 1.35), ear=.7 * math.exp(-u * 4) + .3 * w, squash=-.05 * w)
            par.location = (.5, .72, lerp(-.5, .50, up)); par.rotation_euler = (0, .12 + over, -.12)
            s0 = d2[0]; hz = H + 1.33 - .04 * w; q = min(1, u / hit); z = hz + (1 - q * q) * 1.9
            s0.location = (.03, .1, max(hz, z)); s0.rotation_euler = (1.62, .15 + (1 - q) * 6, .9 + (1 - q) * 3)
            for i in (1, 2, 3): s = d2[i]; p = rest[i]; q2 = min(1, u / (.25 + .1 * i)); s.location = (p[0][0], p[0][1], p[0][2] + (1 - q2 * q2) * 1.4); s.rotation_euler = (p[1][0] + (1 - q2) * 5, 0, p[1][2])
            e = ramp(u, 0, 2.6); camera((0, lerp(4.45, 4.05, e), lerp(1.8, 1.68, e)), (0, -.05, lerp(.84, .95, e)), 42)
    return f

def scene_of(fr):
    t = fr / FPS
    for n, a, b in CUTS:
        if t < b - 1e-6: return n
    return CUTS[-1][0]
NF = round(CUTS[-1][2] * FPS)
if __name__ == "__main__":
    frames = eval(sys.argv[1]); out = sys.argv[2]; pct = int(sys.argv[3]); smp = int(sys.argv[4]); os.makedirs(out, exist_ok=True); cur = None
    for fr in frames:
        s = scene_of(fr)
        if s != cur: f = build(s); setup((1080, 1920), pct, smp); cur = s
        t0 = time.time(); f(fr / FPS); shoot(f"{out}/{fr:04d}.png"); print("FRAME", fr, s, round(time.time() - t0, 1), flush=True)
