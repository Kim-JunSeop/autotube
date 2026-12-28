import math, numpy as np, soundfile as sf, subprocess
VO = "spin_andrew"; CAPY = 1465; SR = 44100; DUR = 21.75
#         Why do|dogs spin|before they|lie down?|Their ancestors|probably did it|to flatten|tall grass|into a bed|And in|one test,|on a|smooth floor,|only 19%|of dogs spun|On shaggy|carpet?|55%!|So,|the lumpier|the bed|the more|they spin|Which means,|if your|dog spins|ten times...|he's judging|your|housekeeping
GROUPS = [2, 2, 2, 2, 2, 3, 2, 2, 3, 2, 2, 2, 2, 2, 3, 2, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1]
def turns(t): 
    if t < 16.3: return 1.05 * (t - 13.4)
    u = t - 16.3; return 1.05 * 2.9 + 1.05 * u + 1.9 * u * u
HIT = []
t = 13.4
for k in range(1, 11):
    while turns(t) < k: t += .002
    HIT.append(t)
def graphics(im, t, text, pop):
    if 8.6 <= t < 10.5: text(im, "19%", 540, 360, 330, (255, 255, 255, 255), (30, 80, 150, 255), 22, -3, pop(t - 8.6))
    if 11.98 <= t < 13.4: text(im, "55%", 540, 360, 330, (255, 240, 120, 255), (130, 30, 120, 255), 22, 3, pop(t - 11.98))
    if HIT[0] <= t < 18.75:
        k = sum(h <= t for h in HIT); s = pop(t - HIT[k - 1]); q = max(0, k - 3); text(im, str(k) + ("!" if k == 10 else ""), 540 + (5 * q * math.sin(t * 90) if k > 4 else 0), 330, 250 + 14 * k, (255, 255 - 16 * k, 255 - 22 * k if k < 10 else 60, 255), (40, 24, 60, 255), 20, 6 * math.sin(t * 40) if k > 5 else (-4 if k % 2 else 4), s)
rng = np.random.default_rng(3)
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)), len(x))
def whoosh(d=.35, lo=300, hi=3000): n = int(d * SR); x = np.linspace(0, 1, n); return bp(rng.normal(size=n), lo, hi) * np.sin(math.pi * x) ** 2
def tone(f0, f1, d, a=.004, dec=.1, h=(1, .3, .1)): n = int(d * SR); x = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.minimum(1, x / d)) / SR; return sum(q * np.sin(ph * (i + 1)) for i, q in enumerate(h)) * env(n, a, dec)
def tap(): return bp(rng.normal(size=int(.05 * SR)), 250, 1400) * env(int(.05 * SR), .001, .012)
def audio(CAP):
    N = int(DUR * SR); m = np.zeros(N)
    def put(s, t, g):
        i = int(t * SR)
        if i < N: k = min(len(s), N - i); m[i:i + k] += s[:k] * g
    for c in (2.25, 6.0, 10.5, 13.4): put(whoosh(), c - .17, .5)
    for a, b, r in ((.0, 2.2, .06), (6.95, 10.4, .05), (10.9, 13.3, .035), (13.4, 16.3, .06)):
        t = a
        while t < b: put(tap(), t, r * rng.uniform(.7, 1.2)); t += .105
    n = int(3.4 * SR); g = bp(rng.normal(size=n), 1800, 7000); g *= (.35 + .65 * np.abs(np.sin(np.arange(n) / SR * 6.5))) * np.minimum(1, np.arange(n) / SR / .2); put(g, 2.25, .085)
    put(bp(rng.normal(size=int(.3 * SR)), 200, 1500) * env(int(.3 * SR), .01, .08), 5.45, .3)
    for i in (0, 1, 3, 4): put(tone(190, 85, .18, .003, .06), 6.95 + i * .13 + .12, .22)
    for t, f in ((8.6, 520), (11.98, 660)): put(tone(f, f * 1.5, .25, .003, .09), t, .22); put(tone(f * 2, f * 2, .5, .003, .16, (1, .2)), t + .07, .1)
    for k, h in enumerate(HIT): f = 392 * 2 ** ([0, 2, 4, 5, 7, 9, 11, 12, 14, 16][k] / 12); put(tone(f, f, .3, .002, .08, (1, .5, .2)), h, .16 if k < 9 else .28)
    n = int(2.45 * SR); x = np.arange(n) / SR; w = bp(rng.normal(size=n), 250, 900) * (1 - x / 2.45) + bp(rng.normal(size=n), 700, 3500) * (x / 2.45); w *= (x / 2.45) ** 1.6 * (.75 + .25 * np.sin(2 * np.pi * np.cumsum(2 + 5 * x) / SR)); put(w, 16.3, .42)
    n = int(.28 * SR); x = np.arange(n) / SR; put((bp(rng.normal(size=n), 500, 2500) * .7 + .4 * np.sin(2 * np.pi * np.cumsum(900 - 2600 * x) / SR)) * env(n, .004, .08), 18.73, .35)
    put(tone(300, 520, .16, .003, .06), 19.22, .2)
    put(tone(240, 110, .14, .002, .05), 20.7, .3); n = int(.22 * SR); x = np.arange(n) / SR; put(np.sin(2 * np.pi * np.cumsum(1150 + 450 * np.sin(x * 28)) / SR) * env(n, .01, .07) + 0, 20.72, .1)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"vo/{VO}.mp3", "-ar", str(SR), "-ac", "1", "vo.wav"], check=True)
    v, _ = sf.read("vo.wav"); v = v / (np.sqrt(np.mean(v[np.abs(v) > .01] ** 2)) + 1e-9) * .16; x = np.zeros(N); x[:min(N, len(v))] = v[:N]
    e = np.convolve(np.abs(x), np.ones(4410) / 4410, "same"); m *= 1 - .35 * np.minimum(1, e / .06)
    y = np.tanh((x + m) * 1.1); sf.write("pre.wav", np.stack([y, y], 1), SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "pre.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), "mix.wav"], check=True)
