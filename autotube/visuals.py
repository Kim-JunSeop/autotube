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


def _strip(text):
    import html as _h
    t = re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", "", text or ""))).strip()
    return re.sub(r"(Unknown author\s*)+", "Unknown author", t).strip()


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


YELLOW = (255, 225, 77)


def _hl_lines(d, text, f, maxw, keys):
    """줄바꿈한 줄들과, 각 줄에서 형광펜 칠할 (시작,끝) 글자 구간."""
    marks = [False] * len(text)
    for kw in keys or []:
        i = text.find(kw)
        while i >= 0:
            for j in range(i, i + len(kw)):
                marks[j] = True
            i = text.find(kw, i + len(kw))
    lines, pos = [], 0
    for ln in wrap(d, text, f, maxw):
        start = text.find(ln, pos)
        if start < 0:
            start = pos
        lines.append((ln, marks[start:start + len(ln)]))
        pos = start + len(ln)
    return lines


def _draw_hl(d, x, y, ln, mk, f, color=(20, 20, 24)):
    i = 0
    while i < len(ln):
        if mk[i] if i < len(mk) else False:
            j = i
            while j < len(ln) and j < len(mk) and mk[j]:
                j += 1
            a = x + d.textlength(ln[:i], font=f)
            b = x + d.textlength(ln[:j], font=f)
            d.rectangle([a - 4, y + f.size * 0.08, b + 4, y + f.size * 1.12], fill=YELLOW)
            i = j
        else:
            i += 1
    d.text((x, y), ln, font=f, fill=color)


def _clip(img, spec, x0, y0, x1, y1, k):
    W, H = img.size
    vertical = H > W
    pw = int((x1 - x0) * (1.0 if vertical else 0.9))
    if vertical:
        y0 += 110  # 날짜 배지 자리
    ft, fh, fb, fm = font(int(34 * k)), font(int(50 * k)), font(int(36 * k)), font(int(28 * k))
    pad = int(48 * k)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    head = _hl_lines(tmp, spec.get("title", ""), fh, pw - 2 * pad, spec.get("hl"))
    body = []
    for para in spec.get("lines", []):
        body.append(_hl_lines(tmp, para, fb, pw - 2 * pad, spec.get("hl")))
    ph = pad + ft.size * 1.6 + len(head) * fh.size * 1.35 + 30 + sum(len(b) * fb.size * 1.55 + 22 for b in body) + pad
    ph = int(min(ph, (y1 - y0) * 1.02))
    paper = Image.new("RGBA", (pw, ph), (250, 249, 245, 255))
    pd = ImageDraw.Draw(paper)
    y = pad
    pd.text((pad, y), spec.get("site", ""), font=ft, fill=(20, 20, 24))
    dt = spec.get("date", "")
    pd.text((pw - pad - pd.textlength(dt, font=ft), y), dt, font=ft, fill=(120, 120, 128))
    y += ft.size * 1.6
    pd.line([pad, y - 12, pw - pad, y - 12], fill=(30, 30, 34), width=3)
    for ln, mk in head:
        _draw_hl(pd, pad, y, ln, mk, fh)
        y += fh.size * 1.35
    y += 30
    for b in body:
        for ln, mk in b:
            if y + fb.size * 1.5 > ph - pad * 0.6:
                break
            if y + fb.size * 3.05 > ph - pad * 0.6 and ln != b[-1][0]:
                ln = ln.rstrip() + "…"
            _draw_hl(pd, pad, y, ln, mk, fb, (55, 55, 62))
            y += fb.size * 1.55
        y += 22
    ang = spec.get("tilt", -1.2)
    rot = paper.rotate(ang, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", rot.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), mask=rot.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    px = x0 + ((x1 - x0) - rot.width) // 2
    py = y0 + max(0, ((y1 - y0) - rot.height) // 2)
    img.paste(sh, (px + 14, py + 22), sh)
    img.paste(rot, (px, py), rot)
    d = ImageDraw.Draw(img)
    src = f"출처: {spec.get('site', '')} {spec.get('date', '')}"
    fs = font(int(26 * k))
    d.text((x1 - d.textlength(src, font=fs), min(H - 40, py + rot.height + 12)), src, font=fs, fill=GREY)


def date_badge(path, date, vertical):
    """장면 왼쪽 위 노란 날짜 배지."""
    if not date:
        return
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    f = font(58 if vertical else 50)
    x = 60 if vertical else 48
    y = int(im.height * 0.165) if vertical else 40
    w = d.textlength(date, font=f)
    d.rectangle([x, y, x + w + 36, y + f.size * 1.45], fill=YELLOW)
    d.text((x + 18, y + f.size * 0.18), date, font=f, fill=(10, 10, 12))
    im.save(path, quality=92) if str(path).endswith(".jpg") else im.save(path)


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
    if spec.get("full"):  # 사진으로 화면을 꽉 채움 (가운데 기준, focus 로 좌우·상하 위치 0~1)
        fx, fy = spec.get("focus", [0.5, 0.5])
        s = max(W / raw.width, H / raw.height)
        cw, ch = W / s, H / s
        x0, y0 = (raw.width - cw) * fx, (raw.height - ch) * fy
        im = raw.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
        out = Path(out_dir) / f"photo_{idx:03d}.jpg"
        im.save(out, quality=92)
        log(f"사진(꽉 채움): {spec['commons']} ({info['license']}, {info['artist']})")
        return {"path": str(out), "kind": "image", "zoom": 1.08, "id": spec["commons"], "query": spec["commons"],
                "credit": f"{info['artist']} / {info['license']}", "url": info["page"], "source": "commons"}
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
    box_h = int(H * (0.38 if vertical else 0.80))
    box_w = int(W * (0.88 if vertical else 0.80))
    if spec.get("logo"):
        box_h, box_w = int(box_h * 0.45), int(box_w * 0.45)
    s = min(box_w / raw.width, box_h / raw.height)
    fg = raw.resize((max(1, int(raw.width * s)), max(1, int(raw.height * s))), Image.LANCZOS)
    x = (W - fg.width) // 2
    y = int(H * 0.23) if vertical else int(H * 0.05)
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
    return 140, 150, W - 140, int(H * 0.78)


def _photo_bg(title, W, H):
    """카드 뒤에 깔 관련 사진 (어둡게, 살짝 흐리게)."""
    info = commons_info(title)
    raw = Image.open(io.BytesIO(_get(info["src"]).content)).convert("RGB")
    s = max(W / raw.width, H / raw.height)
    raw = raw.resize((int(raw.width * s) + 1, int(raw.height * s) + 1), Image.LANCZOS)
    raw = raw.crop(((raw.width - W) // 2, (raw.height - H) // 2, (raw.width - W) // 2 + W, (raw.height - H) // 2 + H))
    raw = raw.filter(ImageFilter.GaussianBlur(5))
    return Image.blend(raw, Image.new("RGB", (W, H), (6, 8, 14)), 0.62), info


def card_frame(spec, out_dir, idx, W, H):
    bg_info = None
    if spec.get("bg"):
        img, bg_info = _photo_bg(spec["bg"], W, H)
    else:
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
    elif t == "big":  # 검은 화면 큰 글씨 (예: 37일)
        if not bg_info:
            img.paste((8, 8, 10), [0, 0, W, H])
        fb = font(int(spec.get("size", 190) * k))
        fs = font(int(50 * k))
        big = wrap(d, spec.get("big", ""), fb, cw)
        small = wrap(d, spec.get("small", ""), fs, cw)
        total = len(big) * fb.size * 1.15 + (40 + len(small) * fs.size * 1.3 if small else 0)
        y = y0 + (ch - total) / 2
        y = center(big, fb, y, WHITE, 1.15)
        if small:
            center(small, fs, y + 40, GREY, 1.3)
    elif t == "clip":  # 기사 발췌 카드 (실제 제목·문장 인용 + 출처·날짜 + 노란 형광펜)
        _clip(img, spec, x0, y0, x1, y1, k)
    if spec.get("source"):
        fs = font(int(28 * k))
        txt = "출처: " + spec["source"]
        d.text((x1 - d.textlength(txt, font=fs), y1 + 14), txt, font=fs, fill=GREY)
    out = Path(out_dir) / f"card_{idx:03d}.png"
    img.save(out)
    m = {"path": str(out), "kind": "image", "zoom": 1.02, "id": f"card{idx}", "query": t, "credit": "", "url": ""}
    if bg_info:
        m.update({"zoom": 1.05, "credit": f"{bg_info['artist']} / {bg_info['license']}", "url": bg_info["page"],
                  "source": "commons"})
    return m


def clip_media(spec, out_dir, idx):
    """미리 고른 무료 스톡 영상(Pexels)을 그대로 씀. spec: {"id", "url", "by", "page", "ss"(시작 초)}"""
    from .common import run

    raw = Path(out_dir) / f"clip_{idx:03d}_raw.mp4"
    with requests.get(spec["url"], headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(raw, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    out = raw
    if spec.get("ss"):
        out = Path(out_dir) / f"clip_{idx:03d}.mp4"
        run(["ffmpeg", "-ss", str(spec["ss"]), "-i", str(raw), "-an", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "18", str(out)])
    log(f"고른 영상: {spec['id']} ({spec['by']})")
    return {"path": str(out), "kind": "video", "id": f"v{spec['id']}", "query": "clip",
            "credit": f"{spec['by']} (Pexels)", "url": spec["page"]}


def scene_visual(sc, out_dir, idx, W, H):
    """scene 에 clip/image/card 가 있으면 그 화면을, 없으면 None."""
    m = None
    if sc.get("clip"):
        return clip_media(sc["clip"], out_dir, idx)
    if sc.get("card"):
        m = card_frame(sc["card"], out_dir, idx, W, H)
    elif sc.get("image"):
        m = photo_frame(sc["image"], out_dir, idx, W, H)
    if m and sc.get("date"):
        date_badge(m["path"], sc["date"], H > W)
    return m
