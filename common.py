from cast import *
import spin
from spin import room, dogbed, pillow, sock, blinkat, Blades
from spin import spin as spinpose
FPS = 24; TAU = 2 * math.pi
def popin(t, t0, d=.32):
    u = t - t0
    return 0. if u <= 0 else (1. if u > .6 else 1 + .35 * math.exp(-u * 11) * math.cos(u * 24) - math.exp(-u * 22) * 1.35)
def dim(k, col, w=None):
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.data.energy *= k; o.data.color = col
    if w: world(w, None, .35)
_pm = {}
def pawmesh(col="#FF4F78"):
    key = "paw" + col
    if key in bpy.data.meshes: return bpy.data.meshes[key]
    bm = bmesh.new()
    for x, y, rx, ry in ((0, -.02, .1, .085), (-.045, -.055, .055, .05), (.045, -.055, .055, .05), (-.115, .07, .036, .05), (-.042, .125, .038, .053), (.042, .125, .038, .053), (.115, .07, .036, .05)):
        t = bmesh.new(); bmesh.ops.create_uvsphere(t, u_segments=20, v_segments=10, radius=1); t.transform(Matrix.Translation((x, y, 0)) @ Matrix.Diagonal((rx, ry, .012, 1))); me = bpy.data.meshes.new("q"); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(mat("pawp" + col, col, rough=.55, emit=.35)); return me
class Print:
    """paw print stuck on a surface; appears at t0. wall: faces +Y"""
    def __init__(s, loc, t0, size=1., rot=0, wall=False, eul=None, col="#FF4F78"):
        s.o = link(bpy.data.objects.new("print", pawmesh(col))); s.o.location = loc; s.t0 = t0; s.s = size
        s.o.rotation_euler = eul or ((-math.pi / 2, 0, 0) if wall else (0, 0, rot))
        if wall and not eul: s.o.rotation_euler = (Euler((-math.pi / 2, 0, math.pi)).to_matrix() @ Euler((0, 0, rot + math.pi)).to_matrix()).to_euler()
    def set(s, t): k = popin(t, s.t0) * s.s; s.o.hide_render = k <= .01; s.o.scale = (max(k, .001),) * 3
def spread(R, n, fn, gap, tries=60):
    out = []
    for _ in range(n):
        for k in range(tries):
            p = fn(R)
            if p and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > gap * gap for q in out): out.append(p); break
    return out
def heart(size=.12, col="#FF5D7A"):
    o = blend("heart", [((-.42, 0, .25), (.55, .32, .72), (0, -.62, 0)), ((.42, 0, .25), (.55, .32, .72), (0, .62, 0)), ((0, 0, -.35), (.34, .26, .42))], voxel=.07, it=8, m=mat("heart", col, rough=.35, coat=.4, emit=.2)); o.scale = (size,) * 3; return o
def knead(t, rate=1.7, amp=.11, fwd=.1):
    a = math.sin(TAU * rate * t); f = lambda q: (0, fwd + .05 * max(0, q), amp * max(0, q))
    return {"FL": f(a), "FR": f(-a)}, a
def cloud(loc, s, m):
    p = link(bpy.data.objects.new("cl", None)); o = blend("cloud", [((0, 0, 0), (.5, .22, .3)), ((-.42, 0, -.04), (.3, .2, .22)), ((.42, 0, -.03), (.32, .2, .23)), ((-.16, 0, .16), (.3, .2, .25)), ((.2, 0, .14), (.28, .2, .22))], voxel=.03, it=6, m=m); o.parent = p; p.location = loc; p.scale = (s,) * 3; return p
def scene_of(cuts, fr):
    for n, a, b in cuts:
        if fr / FPS < b - 1e-6: return n
    return cuts[-1][0]
def main(build, cuts):
    frames = eval(sys.argv[1]); out = sys.argv[2]; pct = int(sys.argv[3]); smp = int(sys.argv[4]); pre = sys.argv[5] if len(sys.argv) > 5 else ""; os.makedirs(out, exist_ok=True); cur = None
    for fr in frames:
        n = scene_of(cuts, fr)
        if n != cur: reset(); import pet; pet._m.clear(); f = build(n); setup((1080, 1920), pct, smp); cur = n
        t0 = time.time(); f(fr / FPS); shoot(f"{out}/{pre}{fr:04d}.png"); print("FRAME", pre, fr, n, round(time.time() - t0, 1), flush=True)
import sys, os, time
