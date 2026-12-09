"""관련 이미지 장면: 위키미디어 공용(자유 라이선스) 사진 + 직접 그린 정보 카드.

scene 에 쓰는 법
  "image": {"commons": "File:....jpg", "label": "조진웅"}          → 사진(흐린 배경 위에 원본 비율로)
  "card":  {"type": "date",  "big": "2025.12.05", "small": "디스패치 보도"}
           {"type": "quote", "text": "...", "by": "조진웅 입장문"}
           {"type": "bars",  "title": "첫 회 시청률", "unit": "%", "items": [["1회", 4.8], ...], "highlight": 0}
           {"type": "versus","left": ["제목", "줄", ...], "right": ["제목", "줄", ...]}
           {"type": "list",  "title": "...", "items": ["...", "..."]}
           {"type": "text",  "big": "...", "small": "..."}
"""
import io
import re
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter

from .common import log
from .graphics import font, wrap

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "autotube/1.0 (https://github.com/Kim-JunSeop/autotube)"}

NAVY1, NAVY2 = (18, 24, 44), (6, 9, 18)
ACCENT = (230, 57, 70)
WHITE, GREY = (255, 255, 255), (170, 178, 196)


def _get(url, **kw):
    for k in range(6):
        r = requests.get(url, headers=UA, timeout=40, **kw)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(8 * (k + 1))
            continue
        r.raise_for_status()
        return r
    r.raise_for_status()
    return r


def _strip(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()


def commons_info(title):
    r = _get(API, params={"action": "query", "titles": title, "prop": "imageinfo",
                          "iiprop": "url|size|extmetadata", "iiurlwidth": 2000, "format": "json"}).json()
    page = next(iter(r["query"]["pages"].values()))
    ii = page["imageinfo"][0]
    md = ii.get("extmetadata", {})
    lic = (md.get("LicenseShortName") or {}).get("value", "")
    artist = _strip((md.get("Artist") or {}).get("value", "")) or "Unknown"
    url = ii.get("thumburl") if ii.get("width", 0) > 2000 or title.lower().endswith(".svg") else ii["url"]
    return {"src": url, "page": ii["descriptionurl"], "license": lic, "artist": artist[:80]}


def _gradient(W, H):
    img = Image.new("RGB", (W, H), NAVY2)
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY1[i] * (1 - k) + NAVY2[i] * k) for i in range(3)))
    return img


def _label(d, text, x, y, size):
    f = font(size)
    w = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + w + size * 1.2, y + size * 1.6], radius=size // 3, fill=ACCENT)
    d.text((x + size * 0.6, y + size * 0.22), text, font=f, fill=WHITE)


def photo_frame(spec, out_dir, idx, W, H):
    """자유 라이선스 사진을 받아 W×H 프레임으로 합성."""
    info = commons_info(spec["commons"])
    raw = Image.open(io.BytesIO(_get(info["src"]).content))
    if raw.mode in ("RGBA", "LA", "P"):
        raw = raw.convert("RGBA")
        bgw = Image.new("RGBA", raw.size, (255, 255, 255, 255) if spec.get("white") else (20, 24, 40, 255))
        raw = Image.alpha_composite(bgw, raw)
    raw = raw.convert("RGB")
    if spec.get("crop"):  # [x0,y0,x1,y1] 비율
        x0, y0, x1, y1 = spec["crop"]
        raw = raw.crop((int(x0 * raw.width), int(y0 * raw.height), int(x1 * raw.width), int(y1 * raw.height)))
    # 배경: 같은 사진을 꽉 채워 흐리게
    bg = raw.copy()
    s = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * s) + 1, int(bg.height * s) + 1))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
    if spec.get("logo"):
        bg = _gradient(W, H)
    # 앞: 원본 비율 유지 (가로 영상은 자막 자리 위까지, 세로 영상은 제목·자막 사이)
    vertical = H > W
    box_h = int(H * (0.42 if vertical else 0.80))
    box_w = int(W * (0.88 if vertical else 0.80))
    if spec.get("logo"):
        box_h, box_w = int(box_h * 0.45), int(box_w * 0.45)
    s = min(box_w / raw.width, box_h / raw.height)
    fg = raw.resize((max(1, int(raw.width * s)), max(1, int(raw.height * s))), Image.LANCZOS)
    x = (W - fg.width) // 2
    y = int(H * 0.17) if vertical else int(H * 0.05)
    if spec.get("logo"):
        y = int(H * (0.25 if vertical else 0.28))
    shadow = Image.new("RGBA", (fg.width + 60, fg.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([30, 30, 30 + fg.width, 30 + fg.height], fill=(0, 0, 0, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    bg.paste(shadow, (x - 30, y - 18), shadow)
    bg.paste(fg, (x, y))
    d = ImageDraw.Draw(bg)
    if spec.get("label"):
        sz = 44 if vertical else 40
        _label(d, spec["label"], x + 24, y + 24, sz)
    out = Path(out_dir) / f"photo_{idx:03d}.jpg"
    bg.save(out, quality=92)
    log(f"사진: {spec['commons']} ({info['license']}, {info['artist']})")
    return {"path": str(out), "kind": "image", "zoom": 1.06, "id": spec["commons"], "query": spec["commons"],
            "credit": f"{info['artist']} / {info['license']}", "url": info["page"], "source": "commons"}


def _area(W, H):
    """카드 내용이 들어갈 영역 (자막·쇼츠 제목 피함)."""
    if H > W:
        return 90, int(H * 0.16), W - 90, int(H * 0.56)
    return 140, 90, W - 140, int(H * 0.76)


def card_frame(spec, out_dir, idx, W, H):
    img = _gradient(W, H)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = _area(W, H)
    cw, ch = x1 - x0, y1 - y0
    vertical = H > W
    k = 1.3 if not vertical else 1.25
    t = spec.get("type", "text")

    def center(lines, f, top, color=WHITE, gap=1.25):
        y = top
        for ln in lines:
            w = d.textlength(ln, font=f)
            d.text((x0 + (cw - w) / 2, y), ln, font=f, fill=color)
            y += int(f.size * gap)
        return y

    if t in ("date", "text"):
        fb = font(int((150 if t == "date" else 96) * k))
        fs = font(int(54 * k))
        big = wrap(d, spec.get("big", ""), fb, cw)
        small = wrap(d, spec.get("small", ""), fs, cw)
        total = len(big) * fb.size * 1.2 + 40 + len(small) * fs.size * 1.3
        y = y0 + (ch - total) / 2
        y = center(big, fb, y, WHITE, 1.2)
        d.rectangle([x0 + cw / 2 - 60, y + 10, x0 + cw / 2 + 60, y + 18], fill=ACCENT)
        center(small, fs, y + 40, GREY, 1.3)
    elif t == "quote":
        fq = font(int(64 * k))
        fb = font(int(40 * k))
        lines = wrap(d, spec["text"], fq, cw - 120)
        total = len(lines) * fq.size * 1.45 + 90
        y = y0 + (ch - total) / 2 + fq.size
        fm = font(int(130 * k))
        center(["“"], fm, y - fm.size * 1.25, ACCENT)
        y = center(lines, fq, y, WHITE, 1.45)
        center([f"— {spec.get('by', '')}"], fb, y + 30, GREY)
    elif t == "bars":
        ft, fl, fv = font(int(52 * k)), font(int(40 * k)), font(int(50 * k))
        items = spec["items"]
        vmax = max(v for _, v in items) * 1.05
        if vertical:  # 라벨을 막대 위에
            row = fl.size * 1.7 + 80
            block = ft.size * 2 + row * len(items)
            yy = y0 + (ch - block) / 2
            d.text((x0, yy), spec.get("title", ""), font=ft, fill=WHITE)
            yy += ft.size * 2
            for i, (lab, v) in enumerate(items):
                hi = i == spec.get("highlight", -1)
                d.text((x0, yy), lab, font=fl, fill=WHITE if hi else GREY)
                by = yy + fl.size * 1.6
                bw = (cw - 190) * v / vmax
                d.rounded_rectangle([x0, by, x0 + bw, by + 52], radius=10, fill=ACCENT if hi else (88, 104, 140))
                d.text((x0 + bw + 18, by + (52 - fv.size) / 2 - 4), f"{v:g}{spec.get('unit', '')}", font=fv, fill=WHITE)
                yy += row
        else:
            row = 120 * k
            block = ft.size * 2 + row * len(items)
            yy = y0 + (ch - block) / 2
            d.text((x0, yy), spec.get("title", ""), font=ft, fill=WHITE)
            top = yy + ft.size * 2
            lw = max(d.textlength(lab, font=fl) for lab, _ in items) + 40
            for i, (lab, v) in enumerate(items):
                yy = top + i * row
                hi = i == spec.get("highlight", -1)
                bh = row * 0.6
                d.text((x0, yy + (bh - fl.size) / 2 - 4), lab, font=fl, fill=WHITE if hi else GREY)
                bw = (cw - lw - 220) * v / vmax
                d.rounded_rectangle([x0 + lw, yy, x0 + lw + bw, yy + bh], radius=10,
                                    fill=ACCENT if hi else (88, 104, 140))
                d.text((x0 + lw + bw + 20, yy + (bh - fv.size) / 2 - 4), f"{v:g}{spec.get('unit', '')}", font=fv,
                       fill=WHITE)
    elif t == "versus":
        fh, fl = font(int(56 * k)), font(int(42 * k))
        cols = [spec["left"], spec["right"]]
        colors = [(66, 135, 245), ACCENT]
        bw_ = cw if vertical else cw / 2 - 20

        def lines_of(col):
            out = []
            for ln in col[1:]:
                out += wrap(d, "· " + ln, fl, bw_ - 72)
            return out
        hs = [30 + fh.size * 1.7 + len(lines_of(c)) * fl.size * 1.45 + 30 for c in cols]
        if vertical:
            total = hs[0] + hs[1] + 30
            yy = y0 + (ch - total) / 2
            boxes = [(x0, yy, x1, yy + hs[0]), (x0, yy + hs[0] + 30, x1, yy + hs[0] + 30 + hs[1])]
        else:
            h = max(hs)
            yy = y0 + (ch - h) / 2
            boxes = [(x0, yy, x0 + bw_, yy + h), (x1 - bw_, yy, x1, yy + h)]
        for (bx0, by0, bx1, by1), col, c in zip(boxes, cols, colors):
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=24, fill=(26, 34, 58), outline=c, width=4)
            d.text((bx0 + 36, by0 + 30), col[0], font=fh, fill=c)
            ly = by0 + 30 + fh.size * 1.7
            for w_ in lines_of(col):
                d.text((bx0 + 36, ly), w_, font=fl, fill=WHITE)
                ly += int(fl.size * 1.45)
    elif t == "list":
        ft, fl = font(int(60 * k)), font(int(46 * k))
        n = sum(len(wrap(d, it, fl, cw - 60)) for it in spec["items"])
        block = ft.size * 2.1 + n * fl.size * 1.4 + len(spec["items"]) * 18
        ty = y0 + max(0, (ch - block) / 2)
        d.text((x0, ty), spec.get("title", ""), font=ft, fill=WHITE)
        d.rectangle([x0, ty + ft.size * 1.35, x0 + 120, ty + ft.size * 1.35 + 8], fill=ACCENT)
        yy = ty + ft.size * 2.1
        for it in spec["items"]:
            for j, w_ in enumerate(wrap(d, it, fl, cw - 60)):
                if j == 0:
                    d.ellipse([x0, yy + fl.size * 0.4, x0 + 18, yy + fl.size * 0.4 + 18], fill=ACCENT)
                d.text((x0 + 44, yy), w_, font=fl, fill=WHITE)
                yy += int(fl.size * 1.4)
            yy += 18
    if spec.get("source"):
        fs = font(int(28 * k))
        txt = "출처: " + spec["source"]
        d.text((x1 - d.textlength(txt, font=fs), y1 + 14), txt, font=fs, fill=GREY)
    out = Path(out_dir) / f"card_{idx:03d}.png"
    img.save(out)
    return {"path": str(out), "kind": "image", "zoom": 1.02, "id": f"card{idx}", "query": t, "credit": "", "url": ""}


def scene_visual(sc, out_dir, idx, W, H):
    """scene 에 image/card 가 있으면 그 화면을, 없으면 None."""
    if sc.get("card"):
        return card_frame(sc["card"], out_dir, idx, W, H)
    if sc.get("image"):
        return photo_frame(sc["image"], out_dir, idx, W, H)
    return None
