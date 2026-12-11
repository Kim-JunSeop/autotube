"""조진웅 영상 믹스: 3번 목소리 + 조사 책상 효과음(배경음악 없음). events.json → out/mix.wav"""
import json
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
HERE = Path(__file__).resolve().parent; SR = 48000
ev = json.load(open(HERE / "events.json")); EV, DUR = ev["ev"], ev["dur"]
voice, sr = sf.read(HERE / "out/voice.wav", dtype="float32"); assert sr == SR
N = int(DUR * SR) + SR; fx = np.zeros(N, np.float32); rng = np.random.default_rng(3)
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
env = lambda n, d: np.exp(-np.arange(n) / SR / d).astype(np.float32)
def add(sig, t, g):
    i = int(t * SR)
    if 0 <= i < N: s = sig[:N - i] * g; fx[i:i + len(s)] += s
def click(): n = int(.03 * SR); return (bp(rng.standard_normal(n), 1500, 6000) * env(n, .004)).astype(np.float32)
def thump(): n = int(.5 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(55 * (1 + .6 * np.exp(-tt / .04))) / SR) * env(n, .16)).astype(np.float32)
def paper(): n = int(.45 * SR); x = bp(rng.standard_normal(n), 900, 7000); a = np.abs(np.sin(np.linspace(0, 9, n))) ** 3 * np.exp(-np.linspace(0, 3, n)); return (x * a).astype(np.float32)
def keys(k=6):
    out = np.zeros(int(.09 * SR * k + SR * .1), np.float32)
    for j in range(k): c = click(); i = int(j * .085 * SR + rng.integers(0, 800)); out[i:i + len(c)] += c * rng.uniform(.6, 1)
    return out
for e in EV:
    t, ty = e["t"], e["type"]
    if ty == "cut": add(thump(), t, .22); add(click(), t, .25)
    elif ty == "click": add(click(), t, .18)
    elif ty == "paper": add(paper(), t, .12)
    elif ty == "readout": add(keys(), t, .14)
room = bp(rng.standard_normal(N), 60, 400).astype(np.float32); room *= 10 ** (-54 / 20) / (np.sqrt(np.mean(room ** 2)) + 1e-9)
v = np.zeros(N, np.float32); v[:len(voice)] = voice[:N]; pk = np.abs(v).max() + 1e-9; v = np.tanh(v / pk * 1.4) / np.tanh(1.4) * pk
mix = (v + fx + room)[:int(DUR * SR)]; mix /= max(1.0, np.abs(mix).max() / .95)
sf.write(HERE / "out/mix.wav", np.stack([mix, mix], 1), SR, subtype="PCM_24")
r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12); print(f"mix {len(mix)/SR:.1f}s voice {r(v):.1f} fx {r(fx):.1f}")
