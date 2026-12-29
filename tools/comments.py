"""우리 채널 댓글 확인·답글 등록.
  python tools/comments.py list  CHANNEL [DAYS]   답글이 필요한 댓글만 results/list.json 에 (읽기 전용)
  python tools/comments.py reply CHANNEL          환경변수 REPLIES='[{"id":"댓글ID","text":"답글"}]' 를 등록
답글은 사용자가 문구를 확인하고 승인한 것만 넣는다. 자동 실행(schedule)에서 reply를 부르지 않는다.
토큰에 youtube.force-ssl 권한이 필요하다(get_token.py로 다시 발급). 작성자 이름은 저장하지 않는다(저장소가 공개라서).
"""
import datetime as dt
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
OUT = Path("results")
MAX_REPLIES, MAX_LEN = 10, 500
# 토큰이 엉뚱한 채널 것이면 멈춘다(다른 채널 이름으로 답글이 달리는 사고 방지)
EXPECT = {"news": "UCKKr0Fm9GzvB0eTvj8SQAMw", "kids": "UCuCjVGmVUazOVm5c4Q8mczw", "free": "UCzXKqqXc0x5wV20DXF-IRNQ",
          "short": "UC9Q4HajJ_ZoG1AGlVQJKCLA"}


def when(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def why(e):
    """HttpError → 짧은 이유. 권한 부족이면 need_scope."""
    try:
        j = json.loads(e.content)["error"]
        r = [x.get("reason") for x in j.get("errors", [])]
        scope = "insufficientPermissions" in r or "insufficient authentication scopes" in j.get("message", "").lower()
        return {"code": j.get("code"), "reason": r, "message": j.get("message", "")[:300], "need_scope": scope}
    except Exception:  # noqa: BLE001
        return {"message": f"{type(e).__name__}: {e}"[:300], "need_scope": False}


def author(c):
    return (c["snippet"].get("authorChannelId") or {}).get("value")


def replies_of(yt, th):
    """스레드의 답글 전부(시간순). 목록 응답에는 일부만 들어 있어서 모자라면 따로 읽는다."""
    got = (th.get("replies") or {}).get("comments", [])
    if th["snippet"].get("totalReplyCount", 0) > len(got):
        got, tok = [], None
        while True:
            r = yt.comments().list(part="snippet", parentId=th["id"], maxResults=100, textFormat="plainText",
                                   pageToken=tok).execute()
            got += r.get("items", [])
            tok = r.get("nextPageToken")
            if not tok:
                break
    return sorted(got, key=lambda c: when(c["snippet"]["publishedAt"]))


def state(me, top, reps):
    """new = 아직 답 안 함 / follow_up = 우리 답 뒤에 시청자가 또 씀 / done = 답할 것 없음"""
    seq = [top] + reps
    mine = [i for i, c in enumerate(seq) if author(c) == me]
    if not mine:
        return "new"
    return "follow_up" if mine[-1] < len(seq) - 1 and len(seq) > 1 else "done"


def text(c):
    s = c["snippet"]
    return s.get("textOriginal") or s.get("textDisplay") or ""


def do_list(yt, me, channel, days):
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    items, tok, seen = [], None, 0
    while True:
        r = yt.commentThreads().list(part="snippet,replies", allThreadsRelatedToChannelId=me, maxResults=100,
                                     order="time", textFormat="plainText", pageToken=tok).execute()
        for th in r.get("items", []):
            seen += 1
            top = th["snippet"]["topLevelComment"]
            reps = replies_of(yt, th)
            last = max(when(c["snippet"]["publishedAt"]) for c in [top] + reps)
            st = state(me, top, reps)
            if st == "done" or last < since:
                continue
            vid = th["snippet"].get("videoId")
            items.append({"id": th["id"], "state": st, "video": vid, "at": top["snippet"]["publishedAt"],
                          "likes": top["snippet"].get("likeCount", 0), "text": text(top),
                          "by_us": author(top) == me,
                          "thread": [{"us": author(c) == me, "at": c["snippet"]["publishedAt"], "text": text(c)}
                                     for c in reps],
                          "link": f"https://www.youtube.com/watch?v={vid}&lc={th['id']}" if vid else None})
        tok = r.get("nextPageToken")
        if not tok or seen >= 1000:
            break
    vids = sorted({i["video"] for i in items if i["video"]})
    title = {}
    for i in range(0, len(vids), 50):
        for v in yt.videos().list(part="snippet", id=",".join(vids[i:i + 50])).execute().get("items", []):
            title[v["id"]] = v["snippet"]["title"]
    for i in items:
        i["title"] = title.get(i["video"])
    return {"checked_threads": seen, "need_reply": len(items), "items": items}


def parse(raw):
    data = json.loads(raw)
    if not isinstance(data, list) or not data:
        raise ValueError("REPLIES는 비어 있지 않은 목록이어야 함")
    if len(data) > MAX_REPLIES:
        raise ValueError(f"한 번에 {MAX_REPLIES}개까지")
    out = []
    for d in data:
        cid, t = str(d["id"]).strip(), str(d["text"]).strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]{10,100}", cid):
            raise ValueError(f"최상위 댓글 ID가 아님: {cid[:40]}")
        if not t or len(t) > MAX_LEN:
            raise ValueError(f"답글 길이 1~{MAX_LEN}자: {cid}")
        out.append((cid, t))
    if len({c for c, _ in out}) != len(out):
        raise ValueError("같은 댓글이 두 번 들어 있음")
    return out


def do_reply(yt, me, todo, gap=3):
    res = []
    for n, (cid, t) in enumerate(todo):
        try:
            its = yt.commentThreads().list(part="snippet,replies", id=cid, textFormat="plainText").execute()["items"]
            if not its:
                raise LookupError("댓글이 없거나 지워짐")
            th = its[0]
            if th["snippet"].get("channelId") != me:
                raise PermissionError("우리 채널 영상의 댓글이 아님")
            if state(me, th["snippet"]["topLevelComment"], replies_of(yt, th)) == "done":
                res.append({"id": cid, "status": "skipped", "why": "이미 답글이 있음"})
                continue
        except Exception as e:  # noqa: BLE001
            res.append({"id": cid, "status": "failed", "error": why(e)})
            continue
        if n:
            time.sleep(gap)
        try:  # 결과가 불확실하면 다시 보내지 않는다(중복 등록 방지)
            r = yt.comments().insert(part="snippet", body={"snippet": {"parentId": cid, "textOriginal": t}}).execute()
            res.append({"id": cid, "status": "posted", "reply_id": r["id"], "text": t})
        except Exception as e:  # noqa: BLE001
            res.append({"id": cid, "status": "failed_check_studio", "error": why(e)})
    return res


def main():
    from autotube.uploader import _client
    mode, channel = sys.argv[1], sys.argv[2]
    OUT.mkdir(exist_ok=True)
    rep = {"mode": mode, "channel": channel, "run": os.environ.get("GITHUB_RUN_ID"),
           "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    ok = True
    try:
        if mode not in ("list", "reply"):
            raise ValueError("mode는 list 또는 reply")
        todo = parse(os.environ.get("REPLIES", "")) if mode == "reply" else None
        yt = _client(channel)
        ch = yt.channels().list(part="snippet", mine=True).execute()["items"][0]
        me = ch["id"]
        rep["channel_title"], rep["channel_ok"] = ch["snippet"]["title"], EXPECT.get(channel, me) == me
        if not rep["channel_ok"]:
            raise PermissionError(f"토큰이 다른 채널 것임: {ch['snippet']['title']}")
        if mode == "list":
            rep.update(do_list(yt, me, channel, int(sys.argv[3]) if len(sys.argv) > 3 else 30))
        else:
            rep["results"] = do_reply(yt, me, todo)
            ok = all(r["status"] in ("posted", "skipped") for r in rep["results"])
    except Exception as e:  # noqa: BLE001
        ok, rep["error"] = False, why(e)
    (OUT / f"{mode}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "items"}, ensure_ascii=False, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
