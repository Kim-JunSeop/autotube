"""소재 수집: Pexels(무료 사용 가능한 영상/사진) + 해외 뉴스 RSS."""
import html
import os
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from .common import is_offline, log, run

PEXELS_VIDEO = "https://api.pexels.com/videos/search"
PEXELS_PHOTO = "https://api.pexels.com/v1/search"


def _pexels_headers():
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        raise RuntimeError("PEXELS_API_KEY 환경변수가 없습니다")
    return {"Authorization": key}


def _download(url, out_path):
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(out_path, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)
    return out_path


def _pick_video_file(files, portrait=False):
    """가로: 너비 1280~1920, 세로: 높이 1280~1920 중 가장 큰 mp4 선택."""
    cands = [f for f in files if f.get("file_type") == "video/mp4" and f.get("width") and f.get("height")]
    if portrait:
        good = [f for f in cands if 1280 <= f["height"] <= 1920 and f["height"] > f["width"]]
        key = lambda f: f["height"]  # noqa: E731
    else:
        good = [f for f in cands if 1280 <= f["width"] <= 1920 and f["width"] >= f["height"]]
        key = lambda f: f["width"]  # noqa: E731
    pool = good or cands
    return max(pool, key=key) if pool else None


def _offline_media(query, out_dir, idx, portrait=False):
    out = Path(out_dir) / f"media_{'v' if portrait else ''}{idx:02d}.mp4"
    hue = (idx * 47) % 360
    size = "720x1280" if portrait else "1280x720"
    run(["ffmpeg", "-f", "lavfi", "-i", f"testsrc2=size={size}:rate=30:duration=6",
         "-vf", f"hue=h={hue}", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", out])
    return {"path": str(out), "kind": "video", "id": f"offline-{idx}",
            "credit": "테스트 화면", "url": ""}


PIXABAY_VIDEO = "https://pixabay.com/api/videos/"
PIXABAY_PHOTO = "https://pixabay.com/api/"


def _pixabay_media(query, used_ids, out_dir, idx, min_duration, portrait):
    """Pixabay: 무료·상업적 이용 가능. 세로 영상이 없으면 가로 영상을 가운데로 잘라 씁니다."""
    key = os.environ["PIXABAY_API_KEY"]
    tag = "v" if portrait else ""
    words = query.split()
    for q in [query, " ".join(words[:2]), words[0] if words else query, "nature"]:
        try:
            r = requests.get(PIXABAY_VIDEO, timeout=30, params={
                "key": key, "q": q[:100], "per_page": 30, "safesearch": "true", "video_type": "film"})
            r.raise_for_status()
            hits = [h for h in r.json().get("hits", [])
                    if f"x{h['id']}" not in used_ids and h.get("duration", 0) >= min_duration]
            if portrait:  # 세로 영상을 먼저
                hits.sort(key=lambda h: h["videos"]["medium"]["height"] <= h["videos"]["medium"]["width"])
            for h in hits:
                v = h["videos"]
                rend = next((v[k] for k in ("medium", "large", "small")
                             if v.get(k, {}).get("url") and 1280 <= max(v[k]["width"], v[k]["height"]) <= 1920), None)
                rend = rend or next((v[k] for k in ("medium", "small", "large") if v.get(k, {}).get("url")), None)
                if not rend:
                    continue
                out = Path(out_dir) / f"media_{tag}{idx:02d}.mp4"
                _download(rend["url"], out)
                used_ids.add(f"x{h['id']}")
                return {"path": str(out), "kind": "video", "id": f"x{h['id']}",
                        "credit": f"{h.get('user', 'Pixabay')} (Pixabay)", "url": h.get("pageURL", "")}

            r = requests.get(PIXABAY_PHOTO, timeout=30, params={
                "key": key, "q": q[:100], "per_page": 30, "safesearch": "true", "image_type": "photo",
                "orientation": "vertical" if portrait else "horizontal"})
            r.raise_for_status()
            for h in r.json().get("hits", []):
                if f"y{h['id']}" in used_ids:
                    continue
                out = Path(out_dir) / f"media_{tag}{idx:02d}.jpg"
                _download(h.get("largeImageURL") or h["webformatURL"], out)
                used_ids.add(f"y{h['id']}")
                return {"path": str(out), "kind": "image", "id": f"y{h['id']}",
                        "credit": f"{h.get('user', 'Pixabay')} (Pixabay)", "url": h.get("pageURL", "")}
        except requests.RequestException as e:
            log(f"Pixabay 검색 오류({q}): {e}")
            time.sleep(2)
    raise RuntimeError(f"소재를 찾지 못했습니다: {query}")


def get_media(query: str, used_ids: set, out_dir, idx: int, min_duration=5, portrait=False):
    """검색어로 영상(우선) 또는 사진을 받아옵니다. 이미 쓴 소재는 피합니다. portrait=True 면 쇼츠용 세로.
    PIXABAY_API_KEY 가 있으면 Pixabay, 없으면 Pexels 를 씁니다."""
    if is_offline():
        return _offline_media(query, out_dir, idx, portrait)
    if os.environ.get("PIXABAY_API_KEY"):
        return _pixabay_media(query, used_ids, out_dir, idx, min_duration, portrait)
    orient = "portrait" if portrait else "landscape"
    tag = "v" if portrait else ""

    headers = _pexels_headers()
    for q in [query, query.split()[0] if query.split() else query, "nature"]:
        try:
            r = requests.get(PEXELS_VIDEO, headers=headers, timeout=30,
                             params={"query": q, "orientation": orient, "per_page": 20})
            r.raise_for_status()
            for v in r.json().get("videos", []):
                vid = f"v{v['id']}"
                if vid in used_ids or v.get("duration", 0) < min_duration:
                    continue
                f = _pick_video_file(v.get("video_files", []), portrait)
                if not f:
                    continue
                out = Path(out_dir) / f"media_{tag}{idx:02d}.mp4"
                _download(f["link"], out)
                used_ids.add(vid)
                return {"path": str(out), "kind": "video", "id": vid,
                        "credit": v.get("user", {}).get("name", "Pexels"), "url": v.get("url", "")}

            r = requests.get(PEXELS_PHOTO, headers=headers, timeout=30,
                             params={"query": q, "orientation": orient, "per_page": 20})
            r.raise_for_status()
            for p in r.json().get("photos", []):
                pid = f"p{p['id']}"
                if pid in used_ids:
                    continue
                out = Path(out_dir) / f"media_{tag}{idx:02d}.jpg"
                _download(p["src"]["portrait" if portrait else "large2x"], out)
                used_ids.add(pid)
                return {"path": str(out), "kind": "image", "id": pid,
                        "credit": p.get("photographer", "Pexels"), "url": p.get("url", "")}
        except requests.RequestException as e:
            log(f"Pexels 검색 오류({q}): {e}")
            time.sleep(2)
    raise RuntimeError(f"소재를 찾지 못했습니다: {query}")


def _clean(text, limit=500):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def fetch_news(feeds, lookback_hours=30, exclude_links=()):
    """RSS에서 최근 기사 제목/요약/링크만 가져옵니다 (본문은 가져오지 않음)."""
    if is_offline():
        return [
            {"source": "Sample Wire", "title": f"Sample headline {i}",
             "summary": "Offline sample summary for testing the pipeline.",
             "link": f"https://example.com/{i}", "published": ""}
            for i in range(1, 9)
        ]

    import feedparser

    cutoff = datetime.now(timezone.utc) - timedelta(hours=lookback_hours)
    exclude = set(exclude_links)
    items, seen_titles = [], set()
    for feed in feeds:
        try:
            resp = requests.get(feed["url"], timeout=30,
                                headers={"User-Agent": "Mozilla/5.0 (AutoTube news digest)"})
            parsed = feedparser.parse(resp.content)
        except Exception as e:
            log(f"RSS 실패 {feed['name']}: {e}")
            continue
        for e in parsed.entries[:30]:
            link = e.get("link", "")
            title = _clean(e.get("title", ""), 200)
            if not title or link in exclude or title.lower() in seen_titles:
                continue
            ts = e.get("published_parsed") or e.get("updated_parsed")
            if ts:
                dt = datetime(*ts[:6], tzinfo=timezone.utc)
                if dt < cutoff:
                    continue
                published = dt.isoformat()
            else:
                published = ""
            seen_titles.add(title.lower())
            items.append({"source": feed["name"], "title": title,
                          "summary": _clean(e.get("summary", "")), "link": link,
                          "published": published})
    log(f"수집한 기사 후보: {len(items)}건")
    return items
