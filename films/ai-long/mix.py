"""AI가 쓰는 전기와 물 — 믹스: 3번 목소리 + 재질 효과음 (배경음악 없음). events.json → out/mix.wav"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
SR = 48000
ev = json.load(open(HERE / "events.json"))
EV, DUR = ev["ev"], ev["dur"]
voice, sr = sf.read(HERE / "out/voice.wav", dtype="float32")
assert sr == SR
N = int(DUR * SR) + SR
fx = np.zeros((N, 2), np.float32)
rng = np.random.default_rng(7)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def env(n, dec):
    return np.exp(-np.arange(n) / SR / dec).astype(np.float32)


def add(sig, t, gain, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0:
        return
    sig = sig[: N - i] * gain
    fx[i:i + len(sig), 0] += sig * (1 - pan) * .5 ** .5 * 1.41
    fx[i:i + len(sig), 1] += sig * (1 + pan) * .5 ** .5 * 1.41


def tok(f0, dec, nz=.5):
    n = int(dec * 6 * SR)
    tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f0 * tt) * env(n, dec) + nz * bp(rng.standard_normal(n), f0 * .6, min(f0 * 2.2, 20000)) * env(n, dec * .4)
    return s.astype(np.float32)


def ring(freqs, dec):
    n = int(dec * 5 * SR)
    tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * tt + rng.random() * 6) * env(n, dec * (1 - .12 * k)) / (k + 1) for k, f in enumerate(freqs))
    return (s / 1.8).astype(np.float32)


def thump(f0=70, dec=.22):
    n = int(dec * 5 * SR)
    tt = np.arange(n) / SR
    sweep = f0 * (1 + .8 * np.exp(-tt / .03))
    return (np.sin(2 * np.pi * np.cumsum(sweep) / SR) * env(n, dec)).astype(np.float32)


def whoosh(d):
    n = int(d * SR)
    x = bp(rng.standard_normal(n), 300, 2400)
    shape = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return (x * shape * .5).astype(np.float32)


times = np.array([e["t"] for e in EV if e["type"] in ("teal", "frost", "brass", "alu")])
for e in EV:
    t, ty = e["t"], e["type"]
    dens = max(1, int(((times > t - .05) & (times < t + .05)).sum())) if ty in ("teal", "frost", "brass", "alu") else 1
    g = 1 / dens ** .5
    pan = (rng.random() - .5) * .4
    if ty == "teal":
        add(tok(rng.uniform(1500, 2300) * (.6 if e.get("big") else 1), .035 if e.get("big") else .022), t, .10 * g * (1.3 if e.get("feed") else 1), pan)
    elif ty == "frost":
        add(tok(rng.uniform(1100, 1600) * (.65 if e.get("big") else 1), .03, nz=.8), t, .08 * g, pan)
    elif ty == "brass":
        base = [3100, 4700, 6250] if not e.get("big") else [2100, 3350, 4600]
        add(ring([f * rng.uniform(.97, 1.03) for f in base], .09), t, .07 * g, pan)
    elif ty == "alu":
        add(ring([f * rng.uniform(.96, 1.04) for f in (3600, 5200, 7100)], .03), t, .06 * g, pan)
        add(tok(rng.uniform(2200, 2800), .012, nz=.3), t, .05 * g, pan)
    elif ty == "coin":
        add(ring([2900, 4400, 6100], .12), t, .1)
        add(tok(2500, .015), t + .05, .04)
    elif ty == "drop":
        add(tok(2600, .02), t, .12)
        add(tok(1900, .015), t + .06, .04)
    elif ty == "whoosh":
        add(whoosh(e.get("d", 1.2)), t, .05 * e.get("v", .6))
    elif ty == "puck":
        add(thump(), t, .35)
        add(ring([880, 1450, 2310, 3170], .5), t, .09)
        add(tok(1200, .03), t + .075, .05)

# 정적(suck): 효과음만 −30dB 로 눌렀다가 되돌림 (목소리는 그대로)
gain = np.ones(N, np.float32)
for e in EV:
    if e["type"] == "suck":
        a, b = int(e["t"] * SR), int((e["t"] + e["d"]) * SR)
        r = int(.05 * SR)
        gain[a:b] = np.minimum(gain[a:b], 10 ** (-30 / 20))
        gain[max(0, a - r):a] = np.minimum(gain[max(0, a - r):a], np.linspace(1, 10 ** (-30 / 20), a - max(0, a - r)))
fx *= gain[:, None]

# 아주 얇은 스튜디오 공기 (−52dB)
air = bp(rng.standard_normal(N), 80, 6000).astype(np.float32)
air *= 10 ** (-52 / 20) / (np.sqrt(np.mean(air ** 2)) + 1e-9)

v = np.zeros(N, np.float32)
v[:len(voice)] = voice[:N]
# 목소리 가벼운 압축 (피크만 누름)
pk = np.max(np.abs(v)) + 1e-9
v = np.tanh(v / pk * 1.4) / np.tanh(1.4) * pk

mix = np.stack([v, v], 1) + fx + air[:, None]
mix = mix[:int(DUR * SR)]
mix /= max(1.0, np.max(np.abs(mix)) / .95)
(HERE / "out").mkdir(exist_ok=True)
sf.write(HERE / "out/mix.wav", mix, SR, subtype="PCM_24")
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
print(f"mix {len(mix) / SR:.2f}s  voice {rms(v):.1f} dBFS  fx {rms(fx):.1f} dBFS")
