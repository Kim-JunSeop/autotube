"""저작권 만료(퍼블릭 도메인) 전래 멜로디 + 새 한국어 가사 → 직접 합성한 반주와 음절별 타이밍.
멜로디: 반짝반짝 작은 별(Ah! vous dirai-je, maman, 18세기 프랑스 민요), 프레르 자크(17~18세기 프랑스 민요),
런던 브리지(영국 전래 동요). 편곡·음색·가사는 모두 직접 제작."""
import numpy as np

SR = 44100
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(n):
    """'C5', 'G4' → 주파수"""
    return 440.0 * 2 ** ((NOTE[n[0]] + 12 * (int(n[1]) + 1) - 69) / 12)


# ── 멜로디 (음, 박자) — 한 줄당 음 개수 = 가사 음절 수 ──
FRERE = [
    [("C5", 1), ("D5", 1), ("E5", 1), ("C5", 1)],
    [("C5", 1), ("D5", 1), ("E5", 1), ("C5", 1)],
    [("E5", 1), ("F5", 1), ("G5", 2)],
    [("E5", 1), ("F5", 1), ("G5", 2)],
    [("G5", .5), ("A5", .5), ("G5", .5), ("F5", .5), ("E5", 1), ("C5", 1)],
    [("G5", .5), ("A5", .5), ("G5", .5), ("F5", .5), ("E5", 1), ("C5", 1)],
    [("C5", 1), ("G4", 1), ("C5", 2)],
    [("C5", 1), ("G4", 1), ("C5", 2)],
]
_TW1 = [("C5", 1), ("C5", 1), ("G5", 1), ("G5", 1), ("A5", 1), ("A5", 1), ("G5", 2)]
_TW2 = [("F5", 1), ("F5", 1), ("E5", 1), ("E5", 1), ("D5", 1), ("D5", 1), ("C5", 2)]
_TW3 = [("G5", 1), ("G5", 1), ("F5", 1), ("F5", 1), ("E5", 1), ("E5", 1), ("D5", 2)]
TWINKLE = [_TW1, _TW2, _TW3, _TW3, _TW1, _TW2]
_LB1 = [("G5", .75), ("A5", .25), ("G5", .5), ("F5", .5), ("E5", .5), ("F5", .5), ("G5", 1)]
LONDON = [_LB1, [("D5", .5), ("E5", .5), ("F5", 1)], [("E5", .5), ("F5", .5), ("G5", 1)], _LB1,
          [("D5", 1), ("G5", 1), ("E5", .5), ("C5", 1.5)]]

SONGS = {
    "cleanup": {"title": "정리 정리 노래", "melody": FRERE, "bpm": 112, "verses": [
        ["정리 정리", "정리 정리", "장난감", "제자리", "블록 상자 쏙쏙", "인형 침대에 쏙", "깨끗해", "좋아요"],
        ["책도 정리", "옷도 정리", "내가 해", "잘했어", "책은 책꽂이에", "옷은 옷장 안에", "깨끗해", "최고야"],
    ]},
    "brush": {"title": "치카치카 양치 노래", "melody": TWINKLE, "bpm": 104, "verses": [
        ["치카치카 이 닦자", "위아래로 쓱쓱싹", "안쪽도 구석구석", "앞니 어금니도 싹", "치카치카 다 했다", "반짝반짝 하얀 이"],
        ["아침에도 꼭 닦자", "자기 전에 꼭 닦자", "물로 헹궈 퉤퉤퉤", "칫솔도 깨끗하게", "치카치카 다 했다", "반짝반짝 하얀 이"],
    ]},
    "share": {"title": "나눠 먹어요 노래", "melody": LONDON, "bpm": 116, "verses": [
        ["빨간 케이크 하나", "너 하나", "나 하나", "노란 케이크 하나", "나눠 먹자"],
        ["파란 케이크 하나", "너 하나", "나 하나", "초록 케이크 하나", "같이 먹자"],
        ["나눠 먹으니 좋아", "냠냠냠", "냠냠냠", "나눠 먹으니 좋아", "친구 최고"],
    ]},
}


def syllables(line):
    return [ch for ch in line if ch.strip()]


def check():
    for key, s in SONGS.items():
        for v in s["verses"]:
            for line, mel in zip(v, s["melody"]):
                assert len(syllables(line)) == len(mel), (key, line, len(syllables(line)), len(mel))


# ── 악기 ──
def _env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / attack) * np.exp(-t * decay)


def bell(f, dur, amp=0.32):
    n = int(SR * (dur + 0.6))
    t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t)
    return amp * w * _env(n, 0.004, 3.2)


def voice_pad(f, dur, amp=0.13):
    """사람 목소리 느낌의 '우~' 패드 (멜로디를 부드럽게 받쳐 줌)."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    w = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    env = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.08).clip(0, 1)
    return amp * w * env


def pluck(f, dur, amp=0.16):
    n = int(SR * dur)
    t = np.arange(n) / SR
    return amp * (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * _env(n, 0.005, 6)


def kick():
    n = int(SR * 0.25)
    t = np.arange(n) / SR
    f = 110 * np.exp(-t * 18) + 45
    return 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)


def clap(rng):
    n = int(SR * 0.12)
    return 0.16 * rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 40)


def shaker(rng):
    n = int(SR * 0.05)
    return 0.05 * rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 80)


CHORDS = {"C": ["C4", "E4", "G4"], "F": ["F4", "A4", "C5"], "G": ["G4", "B4", "D5"], "Am": ["A4", "C5", "E5"]}
ROOT = {"C": "C3", "F": "F3", "G": "G3", "Am": "A3"}


def _chord_for(note):
    n = note[0]
    for c in ("C", "G", "F", "Am"):
        if n in [x[0] for x in CHORDS[c]]:
            return c
    return "C"


def _place(buf, sig, t):
    i = int(t * SR)
    j = min(len(buf), i + len(sig))
    if j > i:
        buf[i:j] += sig[: j - i]


def render_song(key, verses=None, count_in=True, bpm=None, seed=1):
    """→ (stereo float32 배열, 이벤트[{start,end,verse,line,syl}], 비트 시각 목록, 총 길이)"""
    s = SONGS[key]
    bpm = bpm or s["bpm"]
    beat = 60.0 / bpm
    verses = verses if verses is not None else list(range(len(s["verses"])))
    mel = s["melody"]
    beats_per_verse = sum(d for line in mel for _, d in line)
    lead = 4 if count_in else 0
    total_beats = lead + beats_per_verse * len(verses) + 2
    dur = total_beats * beat + 1.0
    L = np.zeros(int(SR * dur), dtype=np.float32)
    R = np.zeros_like(L)
    rng = np.random.default_rng(seed)
    events = []

    t = lead * beat
    for vi in verses:
        for li, line in enumerate(mel):
            for si, (note, d) in enumerate(line):
                st, nd = t, t + d * beat
                f = hz(note)
                b = bell(f, d * beat)
                _place(L, b * 0.9, st)
                _place(R, b, st + 0.008)
                v = voice_pad(f, d * beat * 0.95)
                _place(L, v, st)
                _place(R, v, st)
                events.append({"start": st, "end": nd, "verse": vi, "line": li, "syl": si})
                t = nd
    # 반주: 2박마다 코드, 베이스, 드럼
    beats = []
    melody_flat = []
    tt = lead * beat
    for _ in verses:
        for line in mel:
            for note, d in line:
                melody_flat.append((tt, note))
                tt += d * beat
    nb = int(total_beats)
    for k in range(nb):
        bt = k * beat
        beats.append(bt)
        if k < lead:  # 카운트 인: 딱딱딱딱
            _place(L, clap(rng) * 1.3, bt)
            _place(R, clap(rng) * 1.3, bt)
            continue
        if k >= nb - 2:
            continue
        cur = [n for (ts, n) in melody_flat if ts <= bt + 1e-6]
        chord = _chord_for(cur[-1] if cur else "C5")
        if (k - lead) % 2 == 0:
            for i, n in enumerate(CHORDS[chord]):
                p = pluck(hz(n), beat * 1.8, 0.07)
                _place(L if i % 2 else R, p, bt + 0.01 * i)
            bs = pluck(hz(ROOT[chord]), beat * 1.6, 0.22)
            _place(L, bs, bt)
            _place(R, bs, bt)
            _place(L, kick(), bt)
            _place(R, kick(), bt)
        else:
            _place(L, clap(rng), bt)
            _place(R, clap(rng), bt)
        for half in (0, 0.5):
            sh = shaker(rng)
            _place(L if half else R, sh, bt + half * beat)
    # 마지막 화음
    end_t = (nb - 2) * beat
    for i, n in enumerate(CHORDS["C"] + ["C5"]):
        b = bell(hz(n), beat * 2, 0.12)
        _place(L, b, end_t)
        _place(R, b, end_t)
    audio = np.stack([L, R], 1)
    audio = 0.85 * audio / max(1e-6, np.abs(audio).max())
    return audio.astype(np.float32), events, beats, dur, beat


if __name__ == "__main__":
    check()
    import soundfile as sf
    for k in SONGS:
        a, ev, b, d, _ = render_song(k)
        sf.write(f"/tmp/nur/{k}.wav", a, SR)
        print(k, f"{d:.1f}s", len(ev), "syllables")
