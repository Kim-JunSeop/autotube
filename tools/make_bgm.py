"""저작권 걱정 없는 배경음악을 직접 합성합니다 (numpy). 결과: assets/bgm/kids/*.mp3, assets/bgm/news/*.mp3"""
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 44100
ROOT = Path(__file__).resolve().parent.parent
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def pluck(f, dur, bright=0.4, decay=5.0):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * decay) * (1 - np.exp(-t * 300))
    return env * (np.sin(2 * np.pi * f * t) + bright * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t))


def pad(f, dur, attack=0.6):
    t = np.arange(int(SR * dur)) / SR
    env = np.minimum(1, t / attack) * np.minimum(1, (dur - t) / attack)
    w = sum(np.sin(2 * np.pi * f * d * t) for d in (0.997, 1.0, 1.003)) / 3
    return env * (w + 0.25 * np.sin(4 * np.pi * f * t))


def place(buf, sig, start):
    i = int(start * SR)
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i]


def chord(root, kind):
    steps = [0, 4, 7] if kind == "M" else [0, 3, 7]
    names = list(NOTE)
    r = NOTE[root]
    return [names[(r + s) % 12] for s in steps]


def kids_track(seed=1):
    rng = np.random.default_rng(seed)
    bpm, bars = 108, 16
    beat = 60 / bpm
    total = bars * 4 * beat
    L, R = np.zeros(int(SR * (total + 2))), np.zeros(int(SR * (total + 2)))
    prog = [("C", "M"), ("G", "M"), ("A", "m"), ("F", "M")]
    penta = [("C", 5), ("D", 5), ("E", 5), ("G", 5), ("A", 5), ("C", 6)]
    for bar in range(bars):
        root, kind = prog[bar % 4]
        notes = chord(root, kind)
        t0 = bar * 4 * beat
        place(L, 0.55 * pluck(hz(root, 2), beat * 2, 0.2, 2.5), t0)                 # 베이스
        place(R, 0.55 * pluck(hz(root, 2), beat * 2, 0.2, 2.5), t0)
        place(L, 0.4 * pluck(hz(root, 2), beat * 2, 0.2, 2.5), t0 + 2 * beat)
        place(R, 0.4 * pluck(hz(root, 2), beat * 2, 0.2, 2.5), t0 + 2 * beat)
        arp = [notes[0], notes[1], notes[2], notes[1]] * 2                            # 우쿨렐레 느낌 아르페지오
        for k, n in enumerate(arp):
            o = 4 if NOTE[n] >= NOTE[root] else 5
            s = 0.32 * pluck(hz(n, o), beat, 0.5, 6)
            place(L if k % 2 else R, s, t0 + k * beat / 2)
            place(R if k % 2 else L, 0.5 * s, t0 + k * beat / 2)
        if bar >= 4:                                                                  # 글로켄슈필 멜로디
            for k in range(4):
                if rng.random() < 0.7:
                    n, o = penta[rng.integers(len(penta))]
                    s = 0.22 * pluck(hz(n, o), beat * 1.5, 0.05, 3.5)
                    place(L, s, t0 + k * beat)
                    place(R, s, t0 + k * beat + 0.012)
    return np.stack([L, R], axis=1), total


def news_track():
    bpm, bars = 84, 16
    beat = 60 / bpm
    total = bars * 4 * beat
    L, R = np.zeros(int(SR * (total + 2))), np.zeros(int(SR * (total + 2)))
    prog = [("A", "m"), ("F", "M"), ("C", "M"), ("G", "M")]
    rng = np.random.default_rng(3)
    for bar in range(bars):
        root, kind = prog[bar % 4]
        t0 = bar * 4 * beat
        for i, n in enumerate(chord(root, kind)):
            s = 0.18 * pad(hz(n, 3 if i == 0 else 4), 4 * beat + 0.3)
            place(L, s, t0)
            place(R, s * (0.8 if i == 1 else 1.0), t0)
        for k in range(8):                                                            # 잔잔한 펄스
            s = 0.16 * pluck(hz(root, 2), beat / 2, 0.1, 9)
            place(L, s, t0 + k * beat / 2)
            place(R, s, t0 + k * beat / 2)
        for k in range(8):                                                            # 하이햇 느낌
            noise = rng.standard_normal(int(SR * 0.05)) * np.exp(-np.arange(int(SR * 0.05)) / SR * 90)
            place(L if k % 2 else R, 0.035 * noise, t0 + k * beat / 2 + beat / 4)
    return np.stack([L, R], axis=1), total


def save(x, total, path):
    x = x[: int(SR * total)]
    fade = int(SR * 0.05)
    x[:fade] *= np.linspace(0, 1, fade)[:, None]
    x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    x = 0.8 * x / np.max(np.abs(x))
    path.parent.mkdir(parents=True, exist_ok=True)
    wav = path.with_suffix(".wav")
    sf.write(wav, x.astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
                    "-af", "aecho=0.8:0.6:60|120:0.25|0.15", "-b:a", "192k", str(path)], check=True)
    wav.unlink()
    print("saved", path)


if __name__ == "__main__":
    for i in (1, 2):
        save(*kids_track(seed=i), ROOT / "assets" / "bgm" / "kids" / f"kids_ukulele_{i}.mp3")
    save(*news_track(), ROOT / "assets" / "bgm" / "news" / "news_calm_1.mp3")
