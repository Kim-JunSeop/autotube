"""남의 영상·채널 공개 정보 분석(읽기 전용). python tools/analyze_videos.py VIDEO_ID ..."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from autotube.uploader import _client  # noqa: E402

yt = _client("kids")
out = {}
for vid in sys.argv[1:]:
    v = yt.videos().list(part="snippet,contentDetails,statistics,status,topicDetails", id=vid).execute()["items"][0]
    ch_id = v["snippet"]["channelId"]
    ch = yt.channels().list(part="snippet,statistics,contentDetails,brandingSettings", id=ch_id).execute()["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items = yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=30).execute()["items"]
    ids = [i["contentDetails"]["videoId"] for i in items]
    recent = yt.videos().list(part="snippet,contentDetails,statistics", id=",".join(ids)).execute()["items"]
    caps = []
    try:
        caps = [c["snippet"] for c in yt.captions().list(part="snippet", videoId=vid).execute().get("items", [])]
    except Exception as e:  # noqa: BLE001
        caps = [str(e)[:200]]
    out[vid] = {
        "video": {k: v["snippet"].get(k) for k in ("title", "description", "tags", "publishedAt", "categoryId",
                                                   "defaultAudioLanguage", "channelTitle")}
        | {"duration": v["contentDetails"]["duration"], "stats": v["statistics"],
           "madeForKids": v["status"].get("madeForKids"), "containsSyntheticMedia": v["status"].get("containsSyntheticMedia")},
        "captions": caps,
        "channel": {"title": ch["snippet"]["title"], "description": ch["snippet"].get("description"),
                    "publishedAt": ch["snippet"]["publishedAt"], "stats": ch["statistics"],
                    "keywords": ch.get("brandingSettings", {}).get("channel", {}).get("keywords")},
        "recent": [{"title": r["snippet"]["title"], "publishedAt": r["snippet"]["publishedAt"],
                    "duration": r["contentDetails"]["duration"], "views": r["statistics"].get("viewCount"),
                    "likes": r["statistics"].get("likeCount"), "comments": r["statistics"].get("commentCount")}
                   for r in recent],
    }
Path("results").mkdir(exist_ok=True)
Path("results/analysis.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("ok")
