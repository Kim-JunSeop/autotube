"""위키미디어 커먼즈에서 자유 라이선스 사진 찾기 (읽기 전용).
사용: python tools/commons_search.py "검색어1" "Category:이름" ...
결과: results/commons.json (파일명·라이선스·저작자·원본 URL) + results/sheet_N.jpg (번호 붙인 썸네일 모음)"""
import io
import json
import sys
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

API = "https://commons.wikimedia.org/w/api.php"
S = requests.Session()
S.headers["User-Agent"] = "autotube-research/1.0 (https://github.com/Kim-JunSeop/autotube; research bot)"


def call(method, url, **kw):
    for k in range(6):
        r = S.request(method, url, timeout=30, **kw)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 * (k + 1))
            continue
        return r
    return r
OUT = Path("results")
OUT.mkdir(exist_ok=True)


def titles_for(q):
    if q.startswith("Category:"):
        r = call("GET", API, params={"action": "query", "list": "categorymembers", "cmtitle": q, "cmtype": "file",
                               "cmlimit": 50, "format": "json"}).json()
        return [m["title"] for m in r.get("query", {}).get("categorymembers", [])]
    r = call("GET", API, params={"action": "query", "list": "search", "srsearch": q, "srnamespace": 6,
                           "srlimit": 25, "format": "json"}).json()
    return [m["title"] for m in r.get("query", {}).get("search", [])]


def info(titles):
    out = []
    for i in range(0, len(titles), 20):
        resp = call("POST", API, data={"action": "query", "titles": "|".join(titles[i:i + 20]), "prop": "imageinfo",
                                 "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 400, "format": "json"},
                      )
        try:
            r = resp.json()
        except ValueError:
            print("info fail", resp.status_code, resp.text[:300])
            time.sleep(5)
            continue
        time.sleep(1)
        for p in r.get("query", {}).get("pages", {}).values():
            ii = (p.get("imageinfo") or [{}])[0]
            if not ii.get("mime", "").startswith("image/"):
                continue
            md = ii.get("extmetadata", {})
            g = lambda k: (md.get(k, {}) or {}).get("value", "")  # noqa: E731
            out.append({"title": p["title"], "url": ii.get("url"), "thumb": ii.get("thumburl"),
                        "w": ii.get("width"), "h": ii.get("height"), "license": g("LicenseShortName"),
                        "artist": g("Artist"), "date": g("DateTimeOriginal") or g("DateTime"),
                        "desc": g("ImageDescription")[:200], "page": ii.get("descriptionurl")})
    return out


def main():
    seen, items = set(), []
    for q in sys.argv[1:]:
        for t in titles_for(q):
            if t not in seen:
                seen.add(t)
                items.append((q, t))
    found = []
    titles = [t for _, t in items]
    meta = {m["title"]: m for m in info(titles)}
    for q, t in items:
        if t in meta:
            found.append({"query": q, **meta[t]})
    for n, m in enumerate(found):
        m["n"] = n
    (OUT / "commons.json").write_text(json.dumps(found, ensure_ascii=False, indent=1), encoding="utf-8")
    # 썸네일 시트 (한 장에 20개)
    try:
        fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    except OSError:
        fnt = ImageFont.load_default()
    for s in range(0, len(found), 20):
        sheet = Image.new("RGB", (5 * 300, 4 * 300), "black")
        for k, m in enumerate(found[s:s + 20]):
            try:
                im = Image.open(io.BytesIO(call("GET", m["thumb"]).content)).convert("RGB")
                im.thumbnail((296, 296))
                x, y = (k % 5) * 300, (k // 5) * 300
                sheet.paste(im, (x + 2, y + 2))
                d = ImageDraw.Draw(sheet)
                d.rectangle([x, y, x + 60, y + 36], fill="red")
                d.text((x + 6, y + 2), str(m["n"]), font=fnt, fill="white")
                time.sleep(0.5)
            except Exception as e:  # noqa: BLE001
                print("thumb fail", m["title"], e)
        sheet.save(OUT / f"sheet_{s // 20}.jpg", quality=85)
    print(len(found), "files")


if __name__ == "__main__":
    main()
