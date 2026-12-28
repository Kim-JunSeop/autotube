"""자막·헤드라인·타이틀카드·썸네일 이미지 생성 (Pillow)."""
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .common import ROOT, run

FONT_CANDIDATES = [
    # (경로, ttc 인덱스) — assets/fonts 에 원하는 폰트를 넣으면 최우선 사용
    *[(str(p), 0) for p in sorted((ROOT / "assets" / "fonts").glob("*.[ot]tf"))],
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 1),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 1),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", 1),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 1),
    ("/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc", 1),
    ("/System/Library/Fonts/AppleSDGothicNeo.ttc", 0),
    ("C:/Windows/Fonts/malgunbd.ttf", 0),
]

STYLES = {
    "kids": {"box": (255, 255, 255, 225), "text": (40, 40, 60), "stroke": None,
             "accent": (255, 186, 8), "accent2": (58, 134, 255), "card_bg": [(255, 214, 102), (255, 140, 105)]},
    "news": {"box": (10, 14, 28, 200), "text": (255, 255, 255), "stroke": None,
             "accent": (230, 57, 70), "accent2": (29, 53, 87), "card_bg": [(20, 33, 61), (8, 12, 24)]},
}


_EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D\u2B00-\u2BFF]")


def clean(text):
    """폰트에 없는 이모지 제거 (영상 속 글자용, 유튜브 제목에는 그대로 남음)."""
    return re.sub(r"\s+", " ", _EMOJI.sub("", text or "")).strip()


def font(size):
    for path, idx in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size, index=idx)
    raise RuntimeError("한글 폰트를 찾지 못했습니다. fonts-noto-cjk 를 설치하거나 assets/fonts 에 폰트를 넣으세요.")


def wrap(draw, text, fnt, max_w):
    """단어 단위 줄바꿈(긴 단어는 글자 단위)."""
    text = clean(text)
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
            continue
        if cur:
            lines.append(cur)
        cur = ""
        for ch in word:
            if draw.textlength(cur + ch, font=fnt) > max_w and cur:
                lines.append(cur)
                cur = ""
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def subtitle_png(text, out_path, W, H, style="kids"):
    s = STYLES[style]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    vertical = H > W
    size = int(W * 0.076) if vertical else int(H * 0.052)
    max_w = int(W * (0.86 if vertical else 0.80))
    min_size = int(W * 0.06) if vertical else int(H * 0.036)
    fnt = font(size)
    lines = wrap(d, text, fnt, max_w)
    while len(lines) > (3 if vertical else 2) and size > min_size:  # 줄이 많으면 글자 줄이기
        size -= 4
        fnt = font(size)
        lines = wrap(d, text, fnt, max_w)
    if vertical and len(lines) > 1:  # 마지막 줄에 한 단어만 남지 않게 줄 길이를 고르게
        for mw in range(max_w, int(max_w * 0.45), -12):
            t = wrap(d, text, fnt, mw)
            if len(t) > len(lines):
                break
            best = t
        lines = best
    lh = int(size * 1.35)
    box_w = max(d.textlength(l, font=fnt) for l in lines) + size * 1.6
    box_h = lh * len(lines) + size * 0.9
    x0 = (W - box_w) / 2
    y0 = (H * 0.71 - box_h / 2) if vertical else (H - box_h - H * 0.06)
    d.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=int(size * 0.5), fill=s["box"])
    if style == "kids":
        d.rounded_rectangle([x0, y0, x0 + box_w, y0 + box_h], radius=int(size * 0.5),
                            outline=s["accent"], width=6)
    y = y0 + size * 0.45
    for l in lines:
        tw = d.textlength(l, font=fnt)
        d.text(((W - tw) / 2, y), l, font=fnt, fill=s["text"])
        y += lh
    img.save(out_path)
    return str(out_path)


def headline_png(label, headline, out_path, W, H, style="news"):
    """뉴스 장면 상단 헤드라인 띠."""
    label = clean(label)
    s = STYLES[style]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    u = min(W, H)  # 가로 영상: 1080(높이), 세로 쇼츠: 1080(너비)
    vertical = H > W
    lab_f = font(int(u * (0.040 if vertical else 0.030)))
    head_f = font(int(u * (0.064 if vertical else 0.046)))
    pad = int(u * (0.06 if vertical else 0.045))
    top = int(H * 0.07) if vertical else pad
    lab_h = u * (0.07 if vertical else 0.055)
    lab_w = d.textlength(label, font=lab_f) + 40
    d.rectangle([pad, top, pad + lab_w, top + lab_h], fill=s["accent"])
    d.text((pad + 20, top + lab_h * 0.16), label, font=lab_f, fill=(255, 255, 255))
    line_h = u * (0.092 if vertical else 0.065)
    lines = wrap(d, headline, head_f, int(W * 0.85))[:3 if vertical else 2]
    y = top + lab_h + u * 0.018
    for l in lines:
        w = d.textlength(l, font=head_f)
        d.rectangle([pad, y, pad + w + 40, y + line_h], fill=(0, 0, 0, 170))
        d.text((pad + 20, y + line_h * 0.08), l, font=head_f, fill=(255, 255, 255))
        y += line_h + u * 0.006
    img.save(out_path)
    return str(out_path)


def shorts_title_png(text, out_path, W, H, style="kids"):
    """쇼츠 상단에 계속 떠 있는 큰 제목(후킹 문구)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fnt = font(int(W * 0.088))
    lines = wrap(d, text, fnt, int(W * 0.88))[:2]
    y = H * 0.085
    for l in lines:
        tw = d.textlength(l, font=fnt)
        fill = (255, 214, 10) if style == "kids" else (255, 255, 255)
        d.text(((W - tw) / 2, y), l, font=fnt, fill=fill, stroke_width=10, stroke_fill=(30, 30, 40))
        y += W * 0.11
    img.save(out_path)
    return str(out_path)


def _gradient(W, H, c1, c2):
    base = Image.new("RGB", (W, H), c1)
    top = Image.new("RGB", (W, H), c2)
    mask = Image.linear_gradient("L").resize((W, H))
    return Image.composite(top, base, mask)


def title_card(title, subtitle, out_path, W, H, style="kids"):
    """인트로/아웃트로용 배경 카드 (이미지 → 편집기에서 천천히 패닝)."""
    s = STYLES[style]
    img = _gradient(W, H, *s["card_bg"]).convert("RGBA")
    d = ImageDraw.Draw(img)
    if style == "kids":  # 동글동글 장식
        for i, (cx, cy, r) in enumerate([(0.1, 0.2, 0.12), (0.88, 0.25, 0.09), (0.15, 0.85, 0.08),
                                          (0.9, 0.8, 0.14), (0.5, 0.08, 0.05)]):
            col = s["accent2"] if i % 2 else (255, 255, 255)
            d.ellipse([W * cx - H * r, H * cy - H * r, W * cx + H * r, H * cy + H * r],
                      fill=(*col, 110))
    else:
        d.rectangle([0, H * 0.78, W, H * 0.80], fill=s["accent"])
    u = min(W, H)
    tf = font(int(u * 0.085))
    lines = wrap(d, title, tf, int(W * 0.82))[:4]
    lh = int(u * 0.11)
    y = H * 0.45 - lh * len(lines) / 2
    for l in lines:
        tw = d.textlength(l, font=tf)
        col = (40, 40, 60) if style == "kids" else (255, 255, 255)
        d.text(((W - tw) / 2, y), l, font=tf, fill=col)
        y += lh
    subtitle = clean(subtitle)
    if subtitle:
        sf = font(int(u * 0.04))
        sw = d.textlength(subtitle, font=sf)
        col = (80, 60, 60) if style == "kids" else (200, 205, 215)
        d.text(((W - sw) / 2, y + u * 0.03), subtitle, font=sf, fill=col)
    img.convert("RGB").save(out_path, quality=95)
    return str(out_path)


def thumbnail(frame_path, text, badge, out_path, style="kids"):
    """1280x720 썸네일: 영상 프레임 + 큰 글자."""
    W, H = 1280, 720
    s = STYLES[style]
    bg = Image.open(frame_path).convert("RGB")
    scale = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * scale) + 1, int(bg.height * scale) + 1))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    img = bg.convert("RGBA")
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for i in range(H // 2):  # 아래쪽 어둡게
        a = int(200 * i / (H // 2))
        sd.line([(0, H // 2 + i), (W, H // 2 + i)], fill=(0, 0, 0, a))
    img = Image.alpha_composite(img, shade)
    d = ImageDraw.Draw(img)
    tf = font(96)
    lines = wrap(d, text, tf, W - 120)[:2]
    y = H - 60 - 115 * len(lines)
    for l in lines:
        d.text((60, y), l, font=tf, fill=(255, 255, 255) if style == "news" else s["accent"],
               stroke_width=8, stroke_fill=(0, 0, 0))
        y += 115
    badge = clean(badge)
    if badge:
        bf = font(44)
        bw = d.textlength(badge, font=bf) + 48
        d.rounded_rectangle([50, 44, 50 + bw, 44 + 74], radius=16, fill=s["accent"] if style == "news" else s["accent2"])
        d.text((74, 52), badge, font=bf, fill=(255, 255, 255))
    img.convert("RGB").save(out_path, quality=92)
    return str(out_path)


def extract_frame(video_path, t, out_path):
    run(["ffmpeg", "-ss", f"{t:.2f}", "-i", video_path, "-frames:v", "1", "-q:v", "2", out_path])
    return str(out_path)
