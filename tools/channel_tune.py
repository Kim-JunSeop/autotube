"""채널 설정 손보기 (YouTube Data API).

    python tools/channel_tune.py <config.json> --channel kids [--apply]

--apply 없이 돌리면 지금 상태만 출력합니다(아무것도 바꾸지 않음).
config.json:
{
  "channel": {"description": "...", "keywords": ["..."], "defaultLanguage": "en"},
  "popular_uploads_first": true,
  "videos": {"<id>": {"tags": [...], "categoryId": "24", "defaultLanguage": "en",
                       "localizations": {"ko": {"title": "...", "description": "..."}}}}
}
영상 제목·설명·공개 상태·아동용 설정은 바꾸지 않습니다(목록에 있는 필드만 건드림).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from autotube.uploader import _client  # noqa: E402


def kw_string(words, limit=500):
    out, total = [], 0
    for w in dict.fromkeys(x.strip() for x in words if x.strip()):
        t = '"%s"' % w if " " in w else w
        if total + len(t) + 1 > limit:
            break
        out.append(t)
        total += len(t) + 1
    return " ".join(out)


def fit_tags(tags, limit=480):
    out, total = [], 0
    for t in dict.fromkeys(x.strip().replace(",", " ") for x in tags if x.strip()):
        cost = len(t) + (2 if " " in t else 0) + 1
        if total + cost > limit:
            break
        out.append(t)
        total += cost
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--channel", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    yt = _client(a.channel)

    ch = yt.channels().list(part="snippet,brandingSettings,statistics,status", mine=True).execute()["items"][0]
    print("== channel", ch["id"], "|", ch["snippet"]["title"], "|", ch["snippet"].get("customUrl"),
          "| subs", ch["statistics"].get("subscriberCount"), "| videos", ch["statistics"].get("videoCount"))
    print("   madeForKids(channel):", ch.get("status", {}).get("madeForKids"),
          "selfDeclared:", ch.get("status", {}).get("selfDeclaredMadeForKids"))
    bs = ch.get("brandingSettings", {}).get("channel", {})
    print("   keywords now:", bs.get("keywords"))
    print("   description now:", (ch["snippet"].get("description") or "")[:300].replace("\n", " / "))
    print("   defaultLanguage now:", bs.get("defaultLanguage"))
    try:
        secs = yt.channelSections().list(part="snippet", mine=True).execute().get("items", [])
        print("   sections now:", [(s["snippet"]["type"], s["snippet"].get("position")) for s in secs])
    except Exception as e:  # noqa: BLE001
        secs = None
        print("   sections: cannot read (%s)" % str(e)[:200])

    up = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok:
            break
    for k in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,status,contentDetails", id=",".join(ids[k:k + 50])).execute()["items"]:
            st = v["status"]
            if st.get("privacyStatus") != "public" or v["snippet"]["publishedAt"] >= "2026-12-30":
                print("LIST", v["id"], st.get("privacyStatus"), "| publishAt", st.get("publishAt"), "| published", v["snippet"]["publishedAt"], "|", st.get("uploadStatus"), v["contentDetails"].get("duration"), "|", v["snippet"]["title"])

    for vid in cfg.get("videos", {}):
        v = yt.videos().list(part="snippet,localizations,status", id=vid).execute()["items"]
        if not v:
            print("== video", vid, "not found"); continue
        s = v[0]["snippet"]
        print("== video", vid, "|", s["title"], "| cat", s.get("categoryId"), "| lang", s.get("defaultLanguage"),
              "| tags", len(s.get("tags", [])), "| madeForKids", v[0]["status"].get("madeForKids"),
              "| privacy", v[0]["status"].get("privacyStatus"), "| publishAt", v[0]["status"].get("publishAt"),
              "| localizations", list((v[0].get("localizations") or {}).keys()))

    if not a.apply:
        print("(inspect only; nothing changed)")
        return

    c = cfg.get("channel", {})
    if c:
        body = {"id": ch["id"], "brandingSettings": {"channel": dict(bs)}}
        body["brandingSettings"]["channel"].pop("title", None)
        if "keywords" in c:
            body["brandingSettings"]["channel"]["keywords"] = kw_string(c["keywords"])
        if "description" in c:
            body["brandingSettings"]["channel"]["description"] = c["description"]
        if "defaultLanguage" in c:
            body["brandingSettings"]["channel"]["defaultLanguage"] = c["defaultLanguage"]
        try:
            yt.channels().update(part="brandingSettings", body=body).execute()
            print("OK channel keywords/description/defaultLanguage")
        except Exception as e:  # noqa: BLE001
            print("FAIL channel update:", str(e)[:400])

    if cfg.get("popular_uploads_first") and secs is not None:
        # the API reports the type in lower case ("popularuploads"), so compare without case
        pops = sorted((s for s in secs if s["snippet"]["type"].lower() == "popularuploads"),
                      key=lambda s: s["snippet"].get("position", 0))
        if pops:
            print("OK popularUploads section already there")
            for extra in pops[1:]:  # an earlier run added a second one: keep the top one only
                try:
                    yt.channelSections().delete(id=extra["id"]).execute()
                    print("OK removed duplicate popularUploads section at position",
                          extra["snippet"].get("position"))
                except Exception as e:  # noqa: BLE001
                    print("FAIL removing duplicate section:", str(e)[:400])
        else:
            try:
                yt.channelSections().insert(part="snippet", body={"snippet": {
                    "type": "popularUploads", "style": "horizontalRow", "position": 0}}).execute()
                print("OK added popularUploads section at the top")
            except Exception as e:  # noqa: BLE001
                print("FAIL popularUploads section:", str(e)[:400])

    for vid, want in cfg.get("videos", {}).items():
        v = yt.videos().list(part="snippet,localizations", id=vid).execute()["items"][0]
        sn = v["snippet"]
        if want.get("remove_localizations"):  # only drops these languages; title, tags and schedule stay untouched
            loc = {k: x for k, x in (v.get("localizations") or {}).items() if k not in want["remove_localizations"]}
            if sn.get("defaultLanguage") not in loc:
                print("FAIL video", vid, "default language missing, skipped"); continue
            try:
                yt.videos().update(part="localizations", body={"id": vid, "localizations": loc}).execute()
                print("OK video", vid, "localizations now", list(loc))
            except Exception as e:  # noqa: BLE001
                print("FAIL video", vid, str(e)[:400])
            continue
        snippet = {"title": sn["title"], "description": sn.get("description", ""),
                   "categoryId": want.get("categoryId", sn.get("categoryId")),
                   "tags": fit_tags(want.get("tags", sn.get("tags", []))),
                   "defaultLanguage": want.get("defaultLanguage", sn.get("defaultLanguage") or "en")}
        if sn.get("defaultAudioLanguage"):
            snippet["defaultAudioLanguage"] = sn["defaultAudioLanguage"]
        body = {"id": vid, "snippet": snippet}
        parts = ["snippet"]
        if want.get("localizations"):
            loc = dict(v.get("localizations") or {})
            loc.update(want["localizations"])
            body["localizations"] = loc
            parts.append("localizations")
        try:
            yt.videos().update(part=",".join(parts), body=body).execute()
            print("OK video", vid, "tags", len(snippet["tags"]), "localizations", list(body.get("localizations", {})))
        except Exception as e:  # noqa: BLE001
            print("FAIL video", vid, str(e)[:400])


if __name__ == "__main__":
    main()
