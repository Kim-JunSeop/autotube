import sys; sys.path.insert(0, "/home/claude/pets")
from cast import *
which, out, pct, smp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); reset(); BG = "#FFC629"
if which == "cast":
    world("#FFFFFF", None, .6); box("f", (0, 0, -.05), (12, 12, .1), mat("bgf", "#CFE3FF", rough=1), 0)
    Cat("tux").pose(x=.75, sit=1, yaw=-.1); Cat("ginger", "#17A398").pose(x=-.35, yaw=-.7, smile=1); Cat("siam", "#5B7FFF").pose(x=-1.35, y=-.3, lie=1, half=.5); Cat("grey").pose(x=1.8, y=-.6, sit=1, half=.8, brow=-.6, smile=-.3); chick((.1, .8, 0)); hamster((1.4, .8, 0), .1)
    light("AREA", (-2.5, 4, 4), 330, (1, .94, .86), 2, (0, 0, .4)); light("AREA", (3, 3, 2), 110, (.85, .9, 1), 3, (0, 0, .4)); setup((1400, 800), pct, smp); camera((.2, 6.2, 1.7), (.15, 0, .5), 62)
elif which == "icon":
    world("#FFFFFF", None, .6); box("w", (0, -2.6, 1), (12, .1, 12), mat("bg", "#1BAFC0", rough=1, emit=.12), 0); box("f", (0, 0, -.05), (12, 8, .1), mat("bg", "#1BAFC0", rough=1, emit=.12), 0)
    d = Dog("caramel", collar="#FFC629"); d.pose(x=.25, y=.12, yaw=-.16, sit=1, smile=.9, tongue=.0, brow=.5, head=(.05, 0, .13)); glasses(d); grad(d)
    c = Cat("tux", "#F25F5C"); c.pose(x=-.31, y=-.1, yaw=.2, z=-.02, sit=1, half=.3, brow=-.3, smile=.4, head=(-.05, 0, -.1), pupil=.8)
    light("AREA", (-2.2, 3.4, 3.4), 170, (1, .97, .88), 1.6, (0, 0, .9)); light("AREA", (2.8, 2.6, 1.8), 75, (.88, .92, 1), 2.5, (0, 0, .8)); light("AREA", (0, -1.7, 2.8), 120, (1, .97, .9), 1.4, (0, 0, .9)); setup((1024, 1024), pct, smp); camera((0, 5.2, 1.08), (-.03, 0, .985), 106)
else:
    world("#FFF6E0", None, .55); box("wall", (0, -2.4, 3), (20, .1, 12), mat("bgw", "#12B5C4", rough=1, emit=.1), 0); box("fl", (0, 0, -.06), (20, 3.2, .12), mat("dt", "#FFF3DC", rough=.45, coat=.2), .04, 4); box("bk", (0, 1.2, -1.3), (20, .1, 2.4), mat("dkb", "#A85A1E", rough=.8), 0); [box("dk", (k * 1.24 + .62, 1.35, -1.2), (1.2, .3, 2.2), mat("dkf%d" % (k % 2), ["#E88C3A", "#EF9A48"][k % 2], rough=.6, coat=.1), .05, 4) for k in range(-6, 6)]
    box("frame", (0, -1.72, .98), (10.2, .12, 3.3), mat("wood", "#A8662F", rough=.5), .06); box("board", (0, -1.67, .98), (9.96, .1, 3.06), mat("brd", "#1F5C4A", rough=.95), .03)
    ch = lambda s, sz, x, z, r=0, col="#DFF2E6": (lambda t: (setattr(t, "location", (x, -1.6, z)), setattr(t, "rotation_euler", (math.pi / 2, r, math.pi))))(txt(s, sz, col, .001, rough=1.))
    for a in (("bed + spin = nap", .2, 3.55, 2.0, .06), ("3 AM = zoomies", .2, -3.6, 2.05, -.05), ("box > sofa", .2, 0.1, 2.12, .02), ("why?", .3, 4.2, 1.72, -.12), ("sock + dog = 0 socks", .17, -3.6, 1.68, .05), ("why??", .26, 2.0, 2.0, .1), ("nap²", .28, -1.75, 2.0, .08)): ch(*a)
    t = txt("CRITTER", .84, "#FFFFFF", .05, .012); t.location = (0, -.1, 1.03); t = txt("LOGIC", .84, "#FFC629", .05, .012); t.location = (0, .1, .37)
    d = Dog("caramel", collar="#17A398"); d.pose(x=2.12, y=.2, yaw=.12, sit=1, z=-.02, smile=.9, brow=.5, head=(.05, 0, .12)); glasses(d); grad(d)
    c = Cat("tux", "#F25F5C"); c.pose(x=-2.1, y=.2, yaw=-.12, sit=1, half=.55, brow=-.4, smile=.3, head=(-.05, 0, -.1), pupil=.8)
    chick((1.22, .8, 0), .12, .82); hamster((-1.22, .8, 0), -.1, .84)
    Cat("ginger", "#5B7FFF").pose(x=3.38, y=-.2, yaw=.25, lie=1, half=.75, smile=.6); Dog("grey", "pointy", "#FFC93C").pose(x=-3.3, y=-.1, yaw=-.25, tongue=.9, smile=1, head=(.1, 0, -.35)); Dog("choco", collar="#5B7FFF", name="z").pose(x=4.3, y=-.5, yaw=.4, sit=1, smile=.8); Cat("siam", "#17A398").pose(x=-4.25, y=-.3, yaw=-.4, sit=1, smile=.5)
    light("AREA", (-3.5, 5, 4.5), 470, (1, .97, .88), 2.5, (0, 0, .6)); light("AREA", (4, 5, 2.5), 300, (.9, .93, 1), 3, (0, 0, .5)); light("AREA", (0, -.8, 4.2), 200, (1, .96, .9), 3, (0, 0, .8))
    setup((2560, 1440), pct, smp); c = camera((0, 14, 1.6), (0, 0, .68), 50); c.data.type = "ORTHO"; c.data.ortho_scale = 5.35
shoot(out)
