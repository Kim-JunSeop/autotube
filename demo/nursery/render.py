"""토토와 친구들 — 프레임 렌더러: 이야기(대사·자막) + 노래(춤·노래방 자막) → mp4."""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))

import art as A  # noqa: E402
import music as M  # noqa: E402
from autotube import graphics  # noqa: E402
from autotube.tts import synthesize  # noqa: E402

SR = M.SR
FPS = 24
VOICES = {  # 화자: (supertonic 목소리, 음 높이 배율) — 아이·동물 느낌으로 살짝 높임
    None: ("supertonic:1", 1.0),
    "toto": ("supertonic:3", 1.22),
    "momo": ("supertonic:1", 1.28),
    "bori": ("supertonic:7", 1.12),
}


class Ctx:
    def __init__(self, out_dir, W, H):
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.W, self.H = W, H
        self.vertical = H > W
        self._sprites = {}
        self._bgs = {}
        self._n = 0

    # ── 이미지 캐시 ──
    def sprite(self, name, pose, mouth, scale, prop=None):
        key = (name, pose, mouth, round(scale, 3), prop)
        if key not in self._sprites:
            w, h = A.SIZE[name]
            p = A.png(A.character(name, pose, mouth, prop), self.out / f"sp_{name}_{pose}_{mouth}_{prop}.png",
                      w=int(w * scale), h=int(h * scale))
            self._sprites[key] = Image.open(p).convert("RGBA")
        return self._sprites[key]

    def prop(self, kind, scale):
        key = ("prop", kind, scale)
        if key not in self._sprites:
            svg_text = {"dino": A.dino_plush(), "honey": A.honey_jar(), "note": A.note_sprite()}.get(kind)
            if svg_text is None:
                svg_text = A.cupcake(kind)
            p = A.png(svg_text, self.out / f"prop_{kind}.png")
            im = Image.open(p).convert("RGBA")
            self._sprites[key] = im.resize((int(im.width * scale), int(im.height * scale)))
        return self._sprites[key]

    def bg(self, name, cx=900, top="#CDEBFF", bottom="#D9AE7E"):
        if name not in self._bgs:
            src = {"bed_messy": A.bedroom(True), "bed_clean": A.bedroom(False), "bath": A.bathroom(),
                   "picnic": A.picnic()}[name]
            if self.vertical:
                src = A.vertical(src, cx, top, y0=-40, bottom_fill=bottom)
                p = A.png(src, self.out / f"bgv_{name}.png", w=self.W, h=self.H)
            else:
                p = A.png(src, self.out / f"bg_{name}.png")
            self._bgs[name] = Image.open(p).convert("RGBA")
        return self._bgs[name]


# ── 소리 ──
def speak(ctx, text, speaker):
    voice, pitch = VOICES[speaker]
    ctx._n += 1
    raw = ctx.out / f"tts_{ctx._n:03d}.mp3"
    synthesize(text, voice, "+0%", raw)
    wav = ctx.out / f"tts_{ctx._n:03d}.wav"
    af = f"asetrate={SR}*{pitch},aresample={SR},atempo={1 / pitch:.4f}" if pitch != 1.0 else "anull"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", af, "-ar", str(SR), "-ac", "2",
                    str(wav)], check=True)
    a, _ = sf.read(wav, dtype="float32")
    return a


def bgm_loop(seconds, path):
    a, sr = sf.read(path, dtype="float32")
    if a.ndim == 1:
        a = np.stack([a, a], 1)
    n = int(seconds * SR)
    reps = int(np.ceil(n / len(a)))
    return np.tile(a, (reps, 1))[:n]


# ── 노래방 자막 ──
class Karaoke:
    def __init__(self, ctx, song_key, verses):
        self.ctx = ctx
        self.lines = [M.SONGS[song_key]["verses"][v] for v in verses]
        W, H = ctx.W, ctx.H
        self.size = int(W * 0.086) if ctx.vertical else 74
        self.small = int(self.size * 0.6)
        self.f, self.fs = graphics.font(self.size), graphics.font(self.small)
        self.cache = {}
        self.y = int(H * 0.745) if ctx.vertical else 905

    def _line_imgs(self, text):
        if text in self.cache:
            return self.cache[text]
        d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        tw = int(d.textlength(text, font=self.f)) + 40
        th = int(self.size * 1.5)
        base = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        hi = base.copy()
        ImageDraw.Draw(base).text((20, 8), text, font=self.f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(60, 40, 90))
        ImageDraw.Draw(hi).text((20, 8), text, font=self.f, fill=(255, 214, 10), stroke_width=8, stroke_fill=(200, 40, 90))
        # 음절별 오른쪽 경계와 가운데 x
        bounds, centers, acc = [], [], ""
        for ch in text:
            prev = d.textlength(acc, font=self.f)
            acc += ch
            if ch.strip():
                right = d.textlength(acc, font=self.f)
                bounds.append(20 + right)
                centers.append(20 + (prev + right) / 2)
        self.cache[text] = (base, hi, bounds, centers)
        return self.cache[text]

    def draw(self, frame, events, t):
        """events: 이 노래 구간의 음절 이벤트(상대 시각)"""
        cur = None
        for i, e in enumerate(events):
            if e["start"] <= t:
                cur = i
        if cur is None:
            cur_e, k, lead = events[0], -1, True
        else:
            cur_e, lead = events[cur], False
            k = cur_e["syl"]
            if t > cur_e["end"] + 0.15 and cur + 1 < len(events) and events[cur + 1]["line"] != cur_e["line"] \
                    and events[cur + 1]["start"] - t < 0.25:
                cur_e, k = events[cur + 1], -1
        vi = sorted({e["verse"] for e in events}).index(cur_e["verse"])
        line_text = self.lines[vi][cur_e["line"]]
        base, hi, bounds, centers = self._line_imgs(line_text)
        W = self.ctx.W
        band_h = int(self.size * 2.6)
        band = Image.new("RGBA", (W, band_h), (40, 20, 70, 150))
        frame.alpha_composite(band, (0, self.y - int(self.size * 0.35)))
        x0 = (W - base.width) // 2
        frame.alpha_composite(base, (x0, self.y))
        if k >= 0:
            cut = int(bounds[k])
            frame.alpha_composite(hi.crop((0, 0, cut, hi.height)), (x0, self.y))
        # 다음 줄
        nxt = None
        nl = cur_e["line"] + 1
        if nl < len(self.lines[vi]):
            nxt = self.lines[vi][nl]
        elif vi + 1 < len(self.lines):
            nxt = self.lines[vi + 1][0]
        if nxt:
            d = ImageDraw.Draw(frame)
            tw = d.textlength(nxt, font=self.fs)
            d.text(((W - tw) / 2, self.y + self.size * 1.32), nxt, font=self.fs, fill=(230, 230, 245),
                   stroke_width=5, stroke_fill=(60, 40, 90))
        # 통통 튀는 공
        if not lead and k >= 0:
            prev_x = centers[k - 1] if k > 0 else centers[0]
            p = min(1.0, (t - cur_e["start"]) / max(0.12, (cur_e["end"] - cur_e["start"]) * 0.6))
            bx = x0 + prev_x + (centers[k] - prev_x) * min(1, p)
            by = self.y - 18 - 46 * math.sin(math.pi * min(1, p))
            r = self.size * 0.17
            ImageDraw.Draw(frame).ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 90, 140), outline=(255, 255, 255), width=4)


# ── 구간(세그먼트) 만들기 ──
def talk_segment(ctx, bg, cast, lines, props=(), bgm_path=None, overlay=None):
    """lines: [(화자 or None, 문장)]. cast: [{name,x,ground,scale,pose,prop}]"""
    gap = 0.35
    audio_parts, subs, t = [], [], 0.3
    for spk, text in lines:
        a = speak(ctx, text, spk)
        subs.append({"start": t, "end": t + len(a) / SR, "text": text, "speaker": spk})
        audio_parts.append((t, a))
        t += len(a) / SR + gap
    dur = t + 0.3
    audio = np.zeros((int(dur * SR) + 1, 2), dtype=np.float32)
    for st, a in audio_parts:
        i = int(st * SR)
        audio[i:i + len(a)] += a[: len(audio) - i]
    if bgm_path:
        audio += 0.10 * bgm_loop(dur + 0.1, bgm_path)[: len(audio)]
    for s in subs:
        s["png"] = Image.open(graphics.subtitle_png(s["text"], ctx.out / f"sub_{ctx._n}_{abs(hash(s['text'])) % 10**8}.png",
                                                    ctx.W, ctx.H, "kids")).convert("RGBA")
    return {"type": "talk", "bg": bg, "cast": cast, "subs": subs, "audio": audio, "dur": dur, "props": props,
            "overlay": overlay}


def song_segment(ctx, bg, cast, song_key, verses, count_in=True, props=(), overlay=None, style="dance"):
    audio, events, beats, dur, beat = M.render_song(song_key, verses, count_in=count_in)
    return {"type": "song", "bg": bg, "cast": cast, "events": events, "beats": beats, "beat": beat,
            "audio": audio, "dur": dur, "props": props, "kar": Karaoke(ctx, song_key, verses),
            "style": style, "overlay": overlay}


def intro_segment(ctx, bg, cast, title, series="토토와 친구들", dur=3.2):
    """제목 카드 + 짧은 징글."""
    n = int(dur * SR)
    audio = np.zeros((n, 2), dtype=np.float32)
    for i, note in enumerate(["C5", "E5", "G5", "C6"]):
        b = M.bell(M.hz(note), 0.5, 0.35)
        st = int((0.3 + i * 0.18) * SR)
        audio[st:st + len(b), 0] += b[: n - st]
        audio[st:st + len(b), 1] += b[: n - st]
    W, H = ctx.W, ctx.H
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    big = graphics.font(int(min(W, H) * (0.11 if ctx.vertical else 0.1)))
    sm = graphics.font(int(min(W, H) * 0.05))
    bw = d.textlength(title, font=big)
    sw = d.textlength(series, font=sm)
    y = H * (0.16 if ctx.vertical else 0.12)
    pad = 50
    d.rounded_rectangle([(W - bw) / 2 - pad, y - 20, (W + bw) / 2 + pad, y + big.size * 1.25 + sm.size * 1.5 + 30],
                        radius=40, fill=(255, 255, 255, 235))
    d.text(((W - sw) / 2, y), series, font=sm, fill=(58, 134, 255))
    d.text(((W - bw) / 2, y + sm.size * 1.4), title, font=big, fill=(230, 57, 70))
    return {"type": "intro", "bg": bg, "cast": cast, "audio": audio, "dur": dur, "props": (), "overlay": ov}


# ── 프레임 그리기 ──
def _paste(frame, im, x, y):
    """화면 밖으로 나간 부분은 잘라서 붙이기."""
    sx, sy = max(0, -x), max(0, -y)
    if sx >= im.width or sy >= im.height or x >= frame.width or y >= frame.height:
        return
    if sx or sy:
        im = im.crop((sx, sy, im.width, im.height))
    frame.alpha_composite(im, (max(0, x), max(0, y)))

def _place(ctx, frame, c, t, seg, speaking):
    name, scale = c["name"], c.get("scale", 0.85)
    pose, mouth, prop = c.get("pose", "idle"), "closed", c.get("prop")
    dx = dy = 0.0
    if seg["type"] == "song":
        beat = seg["beat"]
        b = t / beat
        if seg["style"] == "brush" and c.get("brush", True):
            pose, prop = ("brush" if int(b * 2) % 2 == 0 else "brush2"), "brush"
        else:
            pose = ["dance", "dance2", "dance", "dance3"][int(b) % 4]
        dy = -abs(math.sin(math.pi * b)) * 22 * scale
        dx = math.sin(math.pi * b / 2 + c.get("phase", 0)) * 10
        singing = any(e["start"] <= t < e["start"] + min(0.22, e["end"] - e["start"]) for e in seg["events"])
        mouth = "open" if singing else "closed"
    elif seg["type"] == "intro":
        pose = "wave" if int(t * 3) % 2 == 0 else "idle"
        mouth = "open"
        dy = -abs(math.sin(t * 4)) * 8
    else:
        dy = math.sin(t * 2.2 + c.get("phase", 0)) * 3
        if speaking == name:
            mouth = "open" if int(t * 7) % 2 == 0 else "closed"
            dy -= abs(math.sin(t * 7)) * 4
            if pose == "idle":
                pose = "wave" if int(t / 1.2) % 3 == 0 else "idle"
    sp = ctx.sprite(name, pose, mouth, scale, prop)
    x = int(c["x"] - sp.width / 2 + dx)
    y = int(c["ground"] - sp.height + dy)
    _paste(frame, sp, x, y)
    if c.get("hold"):
        hp = ctx.prop(c["hold"], c.get("hold_scale", 0.9))
        (lx, ly), (rx, ry) = A.hands(name, pose if pose in A.POSES else "idle")
        hx = c["x"] - sp.width / 2 + dx + (lx + rx) / 2 * scale
        hy = c["ground"] - sp.height + dy + min(ly, ry) * scale
        _paste(frame, hp, int(hx - hp.width / 2), int(hy - hp.height * 0.75))


def render(ctx, segments, out_name):
    total = sum(s["dur"] for s in segments)
    audio = np.concatenate([s["audio"][: int(s["dur"] * SR)] for s in segments])
    wav = ctx.out / f"{out_name}.wav"
    sf.write(wav, audio, SR)
    video = ctx.out / f"{out_name}_v.mp4"
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{ctx.W}x{ctx.H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", str(video)],
                            stdin=subprocess.PIPE)
    notes = [(i * 0.37 % 1, i * 0.61 % 1, i) for i in range(6)]
    for seg in segments:
        bg = ctx.bg(*seg["bg"]) if isinstance(seg["bg"], tuple) else ctx.bg(seg["bg"])
        nfr = int(round(seg["dur"] * FPS))
        for fi in range(nfr):
            t = fi / FPS
            frame = bg.copy()
            if seg["type"] == "song":  # 떠다니는 음표
                for (u, v, i) in notes:
                    sp = ctx.prop("note", 0.8)
                    nx = int(u * (ctx.W - 100) + 30 * math.sin(t * 1.3 + i))
                    ny = int((v * ctx.H * 0.5 - t * 40 * (1 + i % 3)) % (ctx.H * 0.55))
                    _paste(frame, sp, nx, ny)
            for p in seg.get("props", ()):
                kind, px, py, sc = p
                im = ctx.prop(kind, sc)
                bob = int(math.sin(t * 3 + px) * 4) if seg["type"] == "song" else 0
                _paste(frame, im, int(px - im.width / 2), int(py - im.height + bob))
            speaking = None
            cur_sub = None
            if seg["type"] == "talk":
                for s in seg["subs"]:
                    if s["start"] <= t < s["end"]:
                        speaking, cur_sub = s["speaker"], s
                    elif s["end"] <= t < s["end"] + 0.35:
                        cur_sub = s
            for c in seg["cast"]:
                _place(ctx, frame, c, t, seg, speaking)
            if seg.get("overlay") is not None:
                frame.alpha_composite(seg["overlay"])
            if cur_sub is not None:
                frame.alpha_composite(cur_sub["png"])
            if seg["type"] == "song":
                seg["kar"].draw(frame, seg["events"], t)
            proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close()
    proc.wait()
    out = ctx.out / f"{out_name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "44100", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    return str(out), total
