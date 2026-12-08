"""메신저 숏드라마 렌더러: 대화가 한 줄씩 올라오고, 인물마다 다른 AI 목소리로 읽어 줍니다 (세로 1080x1920).
특정 메신저 앱 디자인을 흉내 내지 않은 채널 자체 디자인입니다."""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from .common import ROOT, log, probe_duration, run
from .graphics import clean, font, wrap
from .tts import synthesize

W, H = 1080, 1920
BG_TOP, BG_BOT = (16, 18, 26), (28, 22, 40)
ME_BUBBLE = (92, 84, 255)
OTHER_BUBBLE = (44, 47, 60)
SYS_PILL = (60, 60, 72)
TEXT = (245, 245, 250)
SUB = (160, 165, 180)
ACCENT = (255, 214, 10)
CHAT_TOP, CHAT_BOT = 520, 1640
PAD_X, BUB_MAX = 48, 690
F_MSG, F_NAME, F_SYS = font(46), font(30), font(34)


def _bg():
    base = Image.new("RGB", (W, H), BG_TOP)
    bot = Image.new("RGB", (W, H), BG_BOT)
    mask = Image.linear_gradient("L").resize((W, H))
    return Image.composite(bot, base, mask)


def _header(img, hook, contact, badge="SHORTFLIX"):
    d = ImageDraw.Draw(img)
    # 상단 후킹 제목
    fnt = font(80)
    lines = wrap(d, clean(hook), fnt, 960)[:2]
    y = 110
    for l in lines:
        tw = d.textlength(l, font=fnt)
        d.text(((W - tw) / 2, y), l, font=fnt, fill=ACCENT, stroke_width=8, stroke_fill=(10, 10, 16))
        y += 100
    # 대화방 머리
    top = 360
    d.rounded_rectangle((32, top, W - 32, top + 120), 28, fill=(30, 32, 44))
    d.ellipse((60, top + 22, 136, top + 98), fill=(120, 110, 200))
    ini = clean(contact)[:1] or "?"
    iw = d.textlength(ini, font=font(40))
    d.text((98 - iw / 2, top + 34), ini, font=font(40), fill=(255, 255, 255))
    d.text((160, top + 22), clean(contact), font=font(44), fill=TEXT)
    d.text((160, top + 76), "대화 중", font=font(26), fill=SUB)
    bw = d.textlength(badge, font=font(28))
    d.text((W - 60 - bw, top + 44), badge, font=font(28), fill=ACCENT)
    # 하단 입력창 모양
    d.rounded_rectangle((32, 1700, W - 32, 1800), 50, fill=(30, 32, 44))
    d.text((80, 1728), "메시지 입력", font=font(34), fill=(110, 112, 128))
    return img


def _measure(msg, names):
    """말풍선 하나의 (높이, 그리기 함수)"""
    dd = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    kind = msg["from"]
    text = clean(msg["text"])
    if kind == "sys":
        tw = dd.textlength(text, font=F_SYS)
        h = 70

        def draw(d, y):
            x0 = (W - tw) / 2 - 30
            d.rounded_rectangle((x0, y, x0 + tw + 60, y + 58), 29, fill=SYS_PILL)
            d.text((x0 + 30, y + 9), text, font=F_SYS, fill=(225, 225, 235))
        return h + 22, draw
    lines = wrap(dd, text, F_MSG, BUB_MAX - 60)
    lh = 62
    bw = max(dd.textlength(l, font=F_MSG) for l in lines) + 60
    bh = lh * len(lines) + 34
    show_name = kind != "me"
    h = bh + (42 if show_name else 0)

    def draw(d, y):
        if kind == "me":
            x1 = W - PAD_X
            x0 = x1 - bw
            fill = ME_BUBBLE
        else:
            x0 = PAD_X
            x1 = x0 + bw
            fill = OTHER_BUBBLE
            d.text((x0 + 8, y), clean(names.get(kind, kind)), font=F_NAME, fill=SUB)
            y += 42
        d.rounded_rectangle((x0, y, x1, y + bh), 30, fill=fill)
        ty = y + 14
        for l in lines:
            d.text((x0 + 30, ty), l, font=F_MSG, fill=TEXT)
            ty += lh
    return h + 26, draw


def _typing(d, y, name, names):
    d.text((PAD_X + 8, y), clean(names.get(name, name)), font=F_NAME, fill=SUB)
    y += 42
    d.rounded_rectangle((PAD_X, y, PAD_X + 150, y + 80), 30, fill=OTHER_BUBBLE)
    for i in range(3):
        cx = PAD_X + 42 + i * 33
        d.ellipse((cx - 9, y + 31, cx + 9, y + 49), fill=(170, 172, 190))


def _frame(base, items, upto, typing_for=None, names=None):
    """upto 개까지 말풍선을 그린 장면. 넘치면 최근 것만 아래로 맞춰 보여 줌."""
    img = base.copy()
    d = ImageDraw.Draw(img)
    shown = items[:upto]
    extra = 150 if typing_for else 0
    total, start = extra, len(shown)
    for k in range(len(shown) - 1, -1, -1):
        if total + shown[k][0] > CHAT_BOT - CHAT_TOP:
            break
        total += shown[k][0]
        start = k
    y = CHAT_TOP if start == 0 else CHAT_BOT - total
    for h, draw in shown[start:]:
        draw(d, y)
        y += h
    if typing_for:
        _typing(d, y, typing_for, names)
    return img


def render(script, work: Path, voices: dict, rate: str, bgm=None, out_name="short.mp4"):
    """script: {hook_title, contact_name, names:{key:이름}, messages:[{from, text}]}  voices: {key: voice}"""
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    names = script.get("names", {})
    base = _header(_bg(), script["hook_title"], script.get("contact_name", ""))
    items = [_measure(m, names) for m in script["messages"]]

    frames, audio = [], []  # (png, dur) / (wav, dur)

    def silence(sec, tag):
        p = work / f"sil_{tag}.wav"
        run(["ffmpeg", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{sec:.3f}", str(p)])
        return str(p)

    first = _frame(base, items, 0)
    fp = work / "f_000.png"
    first.save(fp)
    frames.append((str(fp), 0.8))
    audio.append((silence(0.8, "start"), 0.8))
    for i, m in enumerate(script["messages"]):
        who = m["from"]
        if who not in ("me", "sys"):
            tp = work / f"f_{i + 1:03d}_t.png"
            _frame(base, items, i, typing_for=who, names=names).save(tp)
            t_d = 0.5
            frames.append((str(tp), t_d))
            audio.append((silence(t_d, f"t{i}"), t_d))
        v = voices.get(who) or voices.get("sys") or "supertonic:1"
        vp = work / f"v_{i:03d}.mp3"
        if any(ch.isalnum() for ch in clean(m["text"])):
            synthesize(clean(m["text"]), v, rate, vp)
            vd = probe_duration(vp)
        else:  # "..." 같은 줄은 읽지 않고 잠깐 멈춤
            run(["ffmpeg", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "1.0", str(vp)])
            vd = 1.0
        p = work / f"f_{i + 1:03d}.png"
        _frame(base, items, i + 1).save(p)
        hold = vd + 0.3
        frames.append((str(p), hold))
        wav = work / f"v_{i:03d}.wav"
        run(["ffmpeg", "-i", str(vp), "-af", f"apad=whole_dur={hold:.3f}", "-ar", "44100", "-ac", "2", str(wav)])
        audio.append((str(wav), hold))
    # 마지막 장면 잠깐 정지
    frames.append((frames[-1][0], 1.4))
    audio.append((silence(1.4, "end"), 1.4))

    lst = work / "frames.txt"
    lst.write_text("".join(f"file '{p}'\nduration {d:.3f}\n" for p, d in frames) + f"file '{frames[-1][0]}'\n",
                   encoding="utf-8")
    alst = work / "audio.txt"
    alst.write_text("".join(f"file '{p}'\n" for p, _ in audio), encoding="utf-8")
    total = sum(d for _, d in frames)
    voice = work / "voice.wav"
    run(["ffmpeg", "-f", "concat", "-safe", "0", "-i", str(alst), "-c:a", "pcm_s16le", str(voice)])
    out = work / out_name
    inputs = ["-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(voice)]
    if bgm:
        inputs += ["-stream_loop", "-1", "-i", str(bgm)]
        af = (f"[2:a]volume=0.10,afade=t=out:st={total - 1.2:.2f}:d=1.2[b];"
              f"[1:a][b]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    else:
        af = "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    run(["ffmpeg", *inputs, "-filter_complex", af, "-map", "0:v", "-map", "[a]",
         "-vf", "fps=30,format=yuv420p", "-t", f"{total:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", str(out)])
    log(f"메신저 드라마 완성: {out} ({total:.1f}초)")
    return str(out), total
