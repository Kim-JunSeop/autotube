from sfx import *
VO = "tilt"; CAPY = 1465; DUR = 20.6; REP = {"two": "2%", "Forty-three": "43%!"}
PUNCT = {"forty": "40", "you": "you?", "name": "name.", "time": "time.", "names": "names?", "mean": "mean:", "word": "word!\u201d", "I": "\u201cI", "means": "means,", "down": "down...", "French": "French."}
GROUPS = None
DEG = [(14.3, "20\u00b0"), (14.9, "45\u00b0"), (15.4, "90\u00b0"), (15.9, "135\u00b0"), (16.35, "180\u00b0!")]
def bubble(im, t, text, pop, a):
    from PIL import Image, ImageDraw
    s = pop(t - a); L = Image.new("RGBA", (1080, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(L); w, h = 380 * s, 135 * s; cx, cy = 560, 230
    for o, c in ((12, (28, 20, 40, 255)), (0, (255, 255, 255, 255))):
        d.polygon([(cx + 10 - o * .7, cy + h - 30), (cx + 110 + o * .7, cy + h - 30), (cx + 70 * s, cy + h + 95 * s + o * 1.4)], fill=c); d.rounded_rectangle([cx - w - o, cy - h - o, cx + w + o, cy + h + o], radius=int(95 * s) + o, fill=c)
    im.alpha_composite(L, (0, 200)); text(im, "Bonjour.", cx, 200 + cy, 170, (40, 60, 140, 255), (255, 255, 255, 255), 2, 0, s)
def graphics(im, t, text, pop):
    if 2.95 <= t < 3.7: text(im, "40", 540, 330, 330, (255, 255, 255, 255), (30, 100, 50, 255), 22, -3, pop(t - 2.95))
    if 6.41 <= t < 7.78: text(im, "2%", 540, 370, 330, (255, 255, 255, 255), (60, 80, 130, 255), 22, -3, pop(t - 6.41))
    if 10.05 <= t < 11.35: text(im, "43%", 540, 340, 330, (255, 226, 77, 255), (150, 60, 20, 255), 22, 3, pop(t - 10.05))
    if 14.3 <= t < 17.2:
        a, s = [x for x in DEG if x[0] <= t][-1]; k = DEG.index((a, s)); text(im, s, 560, 330, 230 + 22 * k, (255, 255 - 36 * k, 255 - 46 * k, 255), (40, 24, 60, 255), 20, (-3, 3)[k % 2], pop(t - a))
    if t >= 18.75: bubble(im, t, text, pop, 18.75)
def audio(CAP):
    M = Mix(DUR); put = M.put
    for c in (1.9, 5.05, 7.78, 11.35, 13.95): put(whoosh(.3), c - .15, .42)
    for t, f in ((.08, 330), (.72, 392), (1.42, 330), (8.4, 330), (9.26, 392), (10.05, 494), (10.7, 440), (11.8, 370)): put(boing(f, .3), t, .13)
    for k in range(40): put(pop_(420 + 9 * k), 1.88 + .022 * k, .06)
    put(tone(620, 930, .25, .003, .09), 2.95, .18)
    for i, f in enumerate((300, 1500, 420, 900)): put(pop_(500 + 90 * i), 3.72 + .13 * i, .2)
    put(tone(1500, 1900, .1, .003, .04), 3.9, .1)
    put(whoosh(.4, 300, 2000), 5.5, .3); put(thud(150), 5.95, .4); put(boing(170, .35), 5.96, .25)
    for t in (6.55, 6.85, 7.15): put(thud(130), t, .10)
    for k in range(7): put(tone(4300, 4300, .05, .004, .015) * 1, 5.25 + (k % 3) * .07 + (k // 3) * 1.0, .02)
    put(tone(520, 330, .3, .003, .1), 6.41, .18); put(tone(660, 990, .25, .003, .09), 10.05, .22); put(ding(1320), 10.12, .1)
    for t, f in ((12.05, 600), (12.13, 700), (12.2, 520), (12.38, 800)): put(pop_(f), t, .16)
    put(ding(1568), 13.0, .24); put(ding(2093), 13.07, .14); put(tap(), 13.3, .4)
    for k, (t, _) in enumerate(DEG): put(boing(260 + 60 * k, .35), t, .17); n = int(.2 * SR); put(bp(rng.normal(size=n), 300, 900) * np.sign(np.sin(np.arange(n) / SR * 2 * np.pi * 45)) * env(n, .02, .08), t, .12)
    put(ding(2093), 16.4, .16); put(whoosh(.25, 500, 4000), 17.2, .5); put(pop_(700), 17.42, .2)
    B = .19; mel = [(659, 1), (622, 1), (659, 1), (494, 1), (587, 1), (523, 1), (440, 3)]; t = 17.75
    for f, l in mel: put(note(f, B * l * .95), t, .085); t += B * l
    for q, ch in enumerate(((220, 262, 330), (220, 262, 330), (220, 262, 330))):
        for f in ch: put(note(f, .3), 17.75 + q * .57 + .19, .035)
    put(pop_(620), 18.75, .28); put(ding(1760), 19.75, .08)
    M.finish(VO)
