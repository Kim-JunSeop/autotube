from sfx import *
VO = "knead"; CAPY = 1465; DUR = 22.75; REP = {}
PUNCT = {"dough": "dough?", "milk": "milk.", "flowing": "flowing.", "safe": "safe.", "glands": "glands.", "So": "So", "note": "note:", "Blanket": "Blanket?", "Sofa": "Sofa?", "Mine": "Mine!", "mine": "mine!", "means": "means,", "night": "night...", "anymore": "anymore."}
GROUPS = None
def graphics(im, t, text, pop):
    for a, b, y in ((13.3, 13.9, 420), (14.82, 15.5, 380), (16.51, 17.2, 380)):
        if a <= t < b: text(im, "MINE!", 540, y, 290, (255, 79, 120, 255), (255, 255, 255, 255), 24, -8 if a != 14.82 else 7, pop(t - a))
def audio(CAP):
    M = Mix(DUR); put = M.put
    for c in (1.75, 6.1, 8.7, 11.0, 13.9, 15.5, 17.2, 19.45): put(whoosh(.3), c - .15, .42)
    def kn(a, b, rate, off, g):
        k = math.ceil((a + off) * rate * 2 - .5)
        while (k + .5) / (rate * 2) - off < b: put(squish(), max(a, (k + .5) / (rate * 2) - off + .05), g * rng.uniform(.8, 1.1)); k += 1
    kn(0, 1.75, 2.0, .1, .20); kn(1.8, 6.05, 2.3, 0, .11); kn(6.15, 8.65, 1.5, 0, .16); kn(11.05, 13.85, 2.1, -.05, .22)
    put(pop_(500), 1.02, .22); put(purr(4.3), 1.8, .16); put(purr(2.6), 6.1, .30)
    for t, f in ((2.2, 1500), (2.9, 1700), (4.6, 1600)): put(meow(f, .2), t, .05)
    for i in range(9): put(tone(900 + 110 * i, 1000 + 110 * i, .3, .004, .1), 9.9 + .09 * i, .05)
    T = 11.45; i = 0
    while T < 13.2: put(pop_(420 + 30 * (i % 6)), T, .12); T += .24 if i < 5 else .13; i += 1
    for t in (13.3, 14.82, 16.51): put(thud(), t, .55); put(tone(330, 210, .16, .002, .06), t, .15)
    for t0, n, d in ((14.84, 14, .03), (16.53, 16, .03)):
        for k in range(n): put(pop_(480 + 45 * (k % 8)), t0 + k * d, .055)
    for k in range(88): T = 17.35 + 1.9 * (k / 88) ** .62; put(pop_(380 + 6 * k), T, .06)
    u = 0.
    while u < 2.2: put(squish(), 17.2 + u, .16); u += max(.05, .16 - .05 * u)
    for k in range(6): put(tone(2600 + 300 * (k % 2), 2600, .06, .002, .02), 19.6 + k * .33, .025)
    put(whoosh(.45, 250, 1500), 20.2, .4); put(thud(80), 20.72, .7); put(tap(), 20.9, .5); put(tap(), 21.02, .3); put(meow(560, .5), 21.55, .22)
    M.finish(VO)
