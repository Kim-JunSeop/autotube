"""우리 채널 전체 리포트(읽기 전용). python tools/channel_report.py kids news short free shortflix
채널 통계 + 업로드 전체(제목·날짜·길이·조회·좋아요·댓글·언어·카테고리·아동용·태그 수)를 results/report.json에.
YouTube Analytics 권한이 있으면 최근 90일 영상별 시청 지속·유입 경로도 붙입니다(없으면 오류만 기록)."""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from autotube.uploader import _client  # noqa: E402


def analytics(channel):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    import os
    from autotube.uploader import _refresh_token
    creds = Credentials(None, refresh_token=_refresh_token(channel), client_id=os.environ["YT_CLIENT_ID"],
                        client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token")
    creds.refresh(Request())
    return build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)


def _err(e):
    """HttpError면 이유(권한 범위 부족·API 꺼짐 등)까지 남긴다."""
    c = getattr(e, "content", None)
    if c:
        try:
            j = json.loads(c)["error"]
            return {"code": j.get("code"), "message": j.get("message", "")[:500],
                    "reason": [x.get("reason") for x in j.get("errors", [])]}
        except Exception:  # noqa: BLE001
            return str(c)[:800]
    return str(e)[:800]


def one(channel):
    yt = _client(channel)
    ch = yt.channels().list(part="snippet,statistics,contentDetails,status", mine=True).execute()["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok or len(ids) >= 500:
            break
    vids = []
    for i in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,contentDetails,statistics,status",
                                  id=",".join(ids[i:i + 50])).execute()["items"]:
            s, st = v["snippet"], v["statistics"]
            vids.append({"id": v["id"], "title": s["title"], "published": s["publishedAt"],
                         "duration": v["contentDetails"]["duration"], "views": int(st.get("viewCount", 0)),
                         "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0)),
                         "lang": s.get("defaultLanguage"), "audio": s.get("defaultAudioLanguage"),
                         "cat": s.get("categoryId"), "kids": v["status"].get("madeForKids"),
                         "privacy": v["status"].get("privacyStatus"), "tags": len(s.get("tags", [])),
                         "desc_len": len(s.get("description", "")),
                         "region": v["contentDetails"].get("regionRestriction"),
                         "rating": v["contentDetails"].get("contentRating"),
                         "upload": v["status"].get("uploadStatus"), "reject": v["status"].get("rejectionReason"),
                         "embeddable": v["status"].get("embeddable")})
    out = {"channel": {"id": ch["id"], "title": ch["snippet"]["title"], "created": ch["snippet"]["publishedAt"],
                       "handle": ch["snippet"].get("customUrl"), "stats": ch["statistics"],
                       "madeForKids": ch.get("status", {}).get("madeForKids")},
           "videos": vids}
    def q_(name, **kw):
        try:
            out[name] = ya.reports().query(ids="channel==MINE", startDate=start, endDate=end, **kw).execute()
        except Exception as e:  # noqa: BLE001
            out.setdefault("analytics_errors", {})[name] = _err(e)
    try:
        ya = analytics(channel)
        end = dt.date.today().isoformat()
        start = (dt.date.today() - dt.timedelta(days=120)).isoformat()
        q_("analytics_videos", dimensions="video", sort="-views", maxResults=200,
           metrics="views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,"
                   "subscribersGained,likes,shares")
        if "analytics_videos" not in out:   # engagedViews·shares를 못 받는 경우 기본 지표로 다시
            q_("analytics_videos", dimensions="video", sort="-views", maxResults=200,
               metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes")
        q_("analytics_traffic", dimensions="insightTrafficSourceType", metrics="views,estimatedMinutesWatched")
        q_("analytics_country", dimensions="country", metrics="views", sort="-views", maxResults=10)
        q_("analytics_age_gender", dimensions="ageGroup,gender", metrics="viewerPercentage")
        q_("analytics_device", dimensions="deviceType", metrics="views")
        q_("analytics_shorts_vs_long", dimensions="creatorContentType", metrics="views,averageViewPercentage")
        q_("analytics_daily", dimensions="day,video", metrics="views", sort="day", maxResults=200)
        # 영상별: 유입 경로와 시청 지속 곡선(쇼츠 피드에 떴는지, 어디서 넘기는지)
        per = {}
        for v in sorted(vids, key=lambda v: v["published"])[-15:]:
            f = f"video=={v['id']}"
            d = {}
            for name, kw in [("traffic", dict(dimensions="insightTrafficSourceType", metrics="views")),
                             ("retention", dict(dimensions="elapsedVideoTimeRatio",
                                                metrics="audienceWatchRatio,relativeRetentionPerformance"))]:
                try:
                    d[name] = ya.reports().query(ids="channel==MINE", startDate=start, endDate=end,
                                                 filters=f, **kw).execute().get("rows")
                except Exception as e:  # noqa: BLE001
                    d[name + "_error"] = _err(e)
            per[v["id"]] = d
        out["analytics_per_video"] = per
    except Exception as e:  # noqa: BLE001
        out["analytics_error"] = _err(e)
    return out


report = {}
for c in sys.argv[1:]:
    try:
        report[c] = one(c)
        print("OK", c, report[c]["channel"]["title"], len(report[c]["videos"]), "videos",
              "analytics:" , "error" if "analytics_error" in report[c] else "ok")
    except Exception as e:  # noqa: BLE001
        report[c] = {"error": str(e)[:300]}
        print("FAIL", c, str(e)[:300])
Path("results").mkdir(exist_ok=True)
json.dump(report, open("results/report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
