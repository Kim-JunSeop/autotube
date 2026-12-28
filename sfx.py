"""sound helpers + mixdown"""
import math, numpy as np, soundfile as sf, subprocess
SR = 44100
rng = np.random.default_rng(3)
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)), len(x))
def whoosh(d=.35, lo=300, hi=3000): n = int(d * SR); x = np.linspace(0, 1, n); return bp(rng.normal(size=n), lo, hi) * np.sin(math.pi * x) ** 2
def tone(f0, f1, d, a=.004, dec=.1, h=(1, .3, .1)): n = int(d * SR); x = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.minimum(1, x / d)) / SR; return sum(q * np.sin(ph * (i + 1)) for i, q in enumerate(h)) * env(n, a, dec)
def tap(): return bp(rng.normal(size=int(.05 * SR)), 250, 1400) * env(int(.05 * SR), .001, .012)

def boing(f=220, d=.4): n = int(d * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.sin(2 * np.pi * 11 * x) * np.exp(-x * 5))) / SR) * env(n, .004, .12)
def squish(): n = int(.16 * SR); x = np.arange(n) / SR; return (bp(rng.normal(size=n), 180, 900) * .9 + .5 * np.sin(2 * np.pi * np.cumsum(330 - 1100 * x) / SR)) * env(n, .008, .045)
def pop_(f=600): return tone(f, f * 1.7, .12, .002, .035)
def thud(f=95): n = int(.35 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(f * np.exp(-x * 5) + 35) / SR) + .35 * bp(rng.normal(size=n), 100, 900)) * env(n, .002, .09)
def purr(d): n = int(d * SR); x = np.arange(n) / SR; g = bp(rng.normal(size=n), 60, 420) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 25 * x))) ; return g * (.6 + .4 * np.sin(2 * np.pi * .7 * x)) * np.minimum(1, x / .3) * np.minimum(1, (d - x) / .3)
def meow(f=620, d=.42): n = int(d * SR); x = np.linspace(0, 1, n); f0 = f * (1 + .45 * np.sin(np.pi * x ** .7) - .25 * x); ph = 2 * np.pi * np.cumsum(f0) / SR; return sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, .6), (3, .45), (4, .2), (5, .1))) * np.sin(np.pi * x) ** .7 * .5
def note(f, d, a=.01): n = int(d * SR); x = np.arange(n) / SR; v = 1 + .004 * np.sin(2 * np.pi * 5.5 * x); ph = 2 * np.pi * np.cumsum(f * v) / SR; w = sum(q * np.sin(k * ph) + q * .7 * np.sin(k * ph * 1.006) for k, q in ((1, 1), (2, .7), (3, .5), (4, .35), (5, .25), (6, .15))); return w * np.minimum(1, x / .03) * np.minimum(1, (d - x) / .06) * .3
def ding(f=1320): return tone(f, f, .9, .002, .22, (1, .4, .25))
class Mix:
    def __init__(s, dur): s.N = int(dur * SR); s.m = np.zeros(s.N)
    def put(s, x, t, g):
        i = int(t * SR)
        if 0 <= i < s.N: k = min(len(x), s.N - i); s.m[i:i + k] += x[:k] * g
    def finish(s, VO):
        N, m = s.N, s.m; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"vo/{VO}.mp3", "-ar", str(SR), "-ac", "1", "vo.wav"], check=True)
        v, _ = sf.read("vo.wav"); v = v / (np.sqrt(np.mean(v[np.abs(v) > .01] ** 2)) + 1e-9) * .16; x = np.zeros(N); x[:min(N, len(v))] = v[:N]
        e = np.convolve(np.abs(x), np.ones(4410) / 4410, "same"); m *= 1 - .35 * np.minimum(1, e / .06); y = np.tanh((x + m) * 1.1); sf.write("pre.wav", np.stack([y, y], 1), SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "pre.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), "mix.wav"], check=True)
