"""예약 공개 취소: 영상을 비공개로 두고 공개 예약 시각을 지웁니다. python tools/unschedule.py CHANNEL VIDEO_ID ...
환경변수 PRIVACY=public 이면 반대로 공개로 되돌립니다.
환경변수 PUBLISH="2026-12-23T18:45 2026-12-24T18:45 …"(한국 시각, 영상 ID 순서와 같게)를 주면
비공개 영상에 그 시각 자동 공개 예약을 겁니다.
이미 공개된 영상은 비공개로 바꾸지 않습니다(실수 방지) — 꼭 내려야 하면 FORCE=1."""
import datetime as dt
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from autotube.uploader import _client  # noqa: E402

ch, ids = sys.argv[1], sys.argv[2:]
yt = _client(ch)
ok = True
times = (os.environ.get("PUBLISH") or "").split()
if times and len(times) != len(ids):
    sys.exit(f"PUBLISH 시각 {len(times)}개와 영상 {len(ids)}개 수가 다름")
KST = dt.timezone(dt.timedelta(hours=9))
for i, vid in enumerate(ids):
    try:
        v = yt.videos().list(part="status,snippet", id=vid).execute()["items"][0]
        st = v["status"]
        before = f"{st.get('privacyStatus')} publishAt={st.get('publishAt')}"
        target = os.environ.get("PRIVACY") or "private"
        pub = None
        if times:
            if st.get("privacyStatus") == "public":
                print(f"SKIP {vid} {v['snippet']['title']} | 이미 공개 상태라 예약 안 함")
                continue
            t = dt.datetime.fromisoformat(times[i]).replace(tzinfo=KST)
            if t < dt.datetime.now(KST) + dt.timedelta(minutes=15):
                raise ValueError(f"예약 시각이 너무 가까움/지남: {times[i]}")
            target, pub = "private", t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if target == "private" and st.get("privacyStatus") == "public" and not os.environ.get("FORCE"):
            print(f"SKIP {vid} {v['snippet']['title']} | 이미 공개 상태라 그대로 둠")
            continue
        body = {"id": vid, "status": {"privacyStatus": target, "selfDeclaredMadeForKids": st.get("madeForKids", False),
                                      "embeddable": st.get("embeddable", True), "license": st.get("license", "youtube"),
                                      "publishAt": pub}}
        res = yt.videos().update(part="status", body=body).execute()
        if pub:
            print(f"   요청 publishAt={pub} → 응답 status={res.get('status')}")
        after = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
        print(f"OK {vid} {v['snippet']['title']} | 전: {before} → 후: {after.get('privacyStatus')} publishAt={after.get('publishAt')}")
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"FAIL {vid}: {e}")
sys.exit(0 if ok else 1)
