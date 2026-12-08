"""shortflix 용 영화 소스: 인터넷 아카이브(퍼블릭 도메인)·CC-BY 작품에서 필요한 구간만 받아 옵니다."""
import json
import math
from pathlib import Path

import requests
from PIL import Image, ImageDraw

from .common import log, run
from .graphics import font

UA = {"User-Agent": "autotube-shortflix/1.0 (+github actions)"}


def archive_source(identifier, prefer_file=None):
    """archive.org 항목에서 쓸 mp4 한 개 고르기 → {url, length, width, height, title, meta}."""
    meta = requests.get(f"https://archive.org/metadata/{identifier}", headers=UA, timeout=60).json()
    files = meta.get("files", [])
    cands = []
    for f in files:
        name = f.get("name", "")
        if prefer_file and name != prefer_file:
            continue
        if not name.lower().endswith((".mp4", ".m4v", ".mov", ".mkv", ".webm")):
            continue
        h = int(float(f.get("height", 0) or 0))
        size = int(f.get("size", 0) or 0)
        length = f.get("length", "0")
        try:
            length = float(length) if ":" not in str(length) else sum(
                float(x) * 60 ** i for i, x in enumerate(reversed(str(length).split(":"))))
        except ValueError:
            length = 0.0
        # 360~1080p 중 용량 작은 것 우선, 너무 작은 건 뒤로
        score = (0 if 360 <= h <= 1080 else 1, size)
        cands.append((score, {"name": name, "height": h, "width": int(float(f.get("width", 0) or 0)),
                              "length": length, "size": size}))
    if not cands:
        raise RuntimeError(f"{identifier}: 쓸 수 있는 영상 파일이 없습니다")
    cands.sort(key=lambda x: x[0])
    f = cands[0][1]
    url = f"https://archive.org/download/{identifier}/{requests.utils.quote(f['name'])}"
    md = meta.get("metadata", {})
    if not f["length"]:
        f["length"] = probe_remote(url)
    log(f"소스: {identifier}/{f['name']} ({f['width']}x{f['height']}, {f['length']:.0f}초, {f['size'] / 1e6:.0f}MB)")
    return {"url": url, **f, "title": md.get("title", identifier), "licenseurl": md.get("licenseurl", ""),
            "date": md.get("date", ""), "identifier": identifier}


def probe_remote(url):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", url])
    try:
        return float(json.loads(out)["format"]["duration"])
    except Exception:  # noqa: BLE001
        return 0.0


def grab(url, t, out, width=480):
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", url, "-frames:v", "1",
         "-vf", f"scale={width}:-2", str(out)])
    return Path(out)


def _ts(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60:02d}:{t % 60:02d}"


def contact_sheets(url, start, end, step, out_dir, prefix, cols=5, rows=6, width=320):
    """start~end 를 step 초마다 캡처해 시각이 적힌 격자 이미지(여러 장)로 만듭니다."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    times = [start + i * step for i in range(int(math.floor((end - start) / step)) + 1) if start + i * step < end - 0.5]
    frames = []
    for i, t in enumerate(times):
        p = out_dir / f"_{prefix}_{i:04d}.jpg"
        try:
            grab(url, t, p, width)
            frames.append((t, p))
        except Exception as e:  # noqa: BLE001
            log(f"캡처 실패 {t:.0f}s: {e}")
    sheets, per = [], cols * rows
    fnt = font(22)
    for s in range(0, len(frames), per):
        chunk = frames[s:s + per]
        ims = [Image.open(p).convert("RGB") for _, p in chunk]
        w, h = width, max(im.height for im in ims)
        sheet = Image.new("RGB", (cols * w, math.ceil(len(chunk) / cols) * (h + 30)), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for k, ((t, _), im) in enumerate(zip(chunk, ims)):
            x, y = (k % cols) * w, (k // cols) * (h + 30)
            sheet.paste(im, (x, y + 30))
            d.text((x + 6, y + 2), _ts(t), font=fnt, fill=(255, 220, 0))
        sp = out_dir / f"{prefix}_sheet{len(sheets) + 1:02d}.jpg"
        sheet.save(sp, quality=80)
        sheets.append((sp, [t for t, _ in chunk]))
    for _, p in frames:
        p.unlink(missing_ok=True)
    return sheets


def cut(url, start, dur, out):
    """원격 영상에서 필요한 구간만 받아 오기 (소리는 버림)."""
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.2f}", "-i", url, "-t", f"{dur:.2f}",
         "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(out)])
    return Path(out)


def local_copy(src, work, max_mb=2500):
    """원격 장면을 하나하나 탐색하면 느리므로, 파일을 한 번에 받아 로컬에서 작업합니다."""
    if src.get("size", 0) and src["size"] > max_mb * 1e6:
        log(f"파일이 커서({src['size'] / 1e6:.0f}MB) 원격으로 작업합니다")
        return src["url"]
    out = Path(work) / ("source" + Path(src["name"]).suffix)
    with requests.get(src["url"], headers=UA, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(out, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    log(f"원본 받기 완료: {out.stat().st_size / 1e6:.0f}MB")
    return str(out)
