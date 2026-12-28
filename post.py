import json, sys, subprocess, math, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
import importlib; globals().update({k: v for k, v in vars(importlib.import_module(sys.argv[3] if len(sys.argv) > 3 else 'spin_time')).items() if not k.startswith('__')})
base, out = sys.argv[1], sys.argv[2]; W, H = 1080, 1920; FPS = 24
F = lambda s: ImageFont.truetype("/home/claude/pets/font/baloo-2-latin-800-normal.ttf", s)
ws = json.load(open(f"vo/{VO}.json")); CAP = []
i = 0; rep = globals().get("REP", {"nineteen": "19%", "Fifty-five": "55%!"}); punct = globals().get("PUNCT") or {"down": "down?", "bed": "bed", "carpet": "carpet?", "test": "test,", "floor": "floor,", "times": "times...", "So": "So,", "means": "means,"}
toks = []
while i < len(ws):
    w, a, d = ws[i]
    if (i in globals().get('AT', {})): toks.append([AT[i], a, a + d]); i += 1; continue
    if w in rep: toks.append([rep[w], a, ws[i + 1][1] + ws[i + 1][2]]); i += 2; continue
    toks.append([punct.get(w, w), a, a + d]); i += 1
def auto(toks):
    seg, cur = [], []
    for x in toks:
        cur.append(x)
        if x[0][-1] in ".?!:,\u201d": seg.append(cur); cur = []
    if cur: seg.append(cur)
    G = []
    for q in seg:
        i = 0
        while i < len(q):
            n = 2; left = len(q) - i
            if left == 3 and sum(len(x[0]) for x in q[i:]) <= 13: n = 3
            elif left >= 3 and sum(len(x[0]) for x in q[i:i + 3]) <= 9: n = 3
            if left - n == 1 and sum(len(x[0]) for x in q[i:]) <= 15: n = left
            G.append(min(n, left)); i += n
    return G
GROUPS = auto(toks) if globals().get("GROUPS") is None else GROUPS
print(" | ".join(" ".join(x[0] for x in toks[sum(GROUPS[:a]):sum(GROUPS[:a + 1])]) for a in range(len(GROUPS))))
k = 0
for n in GROUPS:
    g = toks[k:k + n]; k += n; CAP.append(g)
assert k == len(toks), (k, len(toks))
for j, g in enumerate(CAP): g.append(CAP[j + 1][0][1] if j + 1 < len(CAP) and CAP[j + 1][0][1] - g[-1][2] < .6 else g[-1][2] + .3)
def text(im, s, cx, cy, size, fill, stroke, sw, rot=0, sc=1., base=False):
    f = F(int(size * sc)); b = f.getbbox(s, stroke_width=sw, anchor="ms"); w, h = b[2] - b[0], b[3] - b[1]
    t = Image.new("RGBA", (w + 60, h + 70), (0, 0, 0, 0)); td = ImageDraw.Draw(t); ox, oy = 30 - b[0], 26 - b[1]
    td.text((ox, oy + 9), s, font=f, fill=(0, 0, 0, 90), stroke_width=sw, stroke_fill=(0, 0, 0, 90), anchor="ms"); td.text((ox, oy), s, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor="ms")
    if base: im.alpha_composite(t, (int(cx - ox), int(cy - oy))); return
    if rot: t = t.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(t, (max(0, int(cx - t.width / 2)), max(0, int(cy - t.height / 2))))
def pop(u): return 1 if u > .3 else 1 + .45 * math.exp(-u * 14) * math.cos(u * 26) - .55 * math.exp(-u * 30)
def cap(im, t):
    for g in CAP:
        ts, end = g[:-1], g[-1]
        if ts[0][1] - .03 <= t < end - .03:
            sz = 122; f = F(sz); d = ImageDraw.Draw(im); sp = 32; wd = [d.textlength(x[0], font=f) for x in ts]; tot = sum(wd) + sp * (len(ts) - 1)
            if tot > 980: sz = int(sz * 980 / tot); f = F(sz); wd = [d.textlength(x[0], font=f) for x in ts]; tot = sum(wd) + sp * (len(ts) - 1)
            x = W / 2 - tot / 2; s = pop(t - ts[0][1] + .05); y = CAPY
            for (w, a, e), l in zip(ts, wd):
                on = a - .03 <= t and (w is ts[-1][0] or t < ts[[q[0] for q in ts].index(w) + 1][1] - .03); text(im, w, x + l / 2, y, sz, (255, 214, 51, 255) if on else (255, 255, 255, 255), (28, 20, 40, 255), 15, 0, s, True); x += l + sp
            return
rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", base, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
audio(CAP); wr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
n = 0
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    im = Image.frombytes("RGB", (W, H), b).convert("RGBA"); t = n / FPS; graphics(im, t, text, pop); cap(im, t); wr.stdin.write(im.convert("RGB").tobytes()); n += 1
wr.stdin.close(); wr.wait(); print("frames", n)
