"""예약 공개 취소: 영상을 비공개로 두고 공개 예약 시각을 지웁니다. python tools/unschedule.py CHANNEL VIDEO_ID ..."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from autotube.uploader import _client  # noqa: E402

ch, ids = sys.argv[1], sys.argv[2:]
yt = _client(ch)
ok = True
for vid in ids:
    try:
        v = yt.videos().list(part="status,snippet", id=vid).execute()["items"][0]
        st = v["status"]
        before = f"{st.get('privacyStatus')} publishAt={st.get('publishAt')}"
        body = {"id": vid, "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": st.get("madeForKids", False),
                                      "embeddable": st.get("embeddable", True), "license": st.get("license", "youtube"),
                                      "publishAt": None}}
        yt.videos().update(part="status", body=body).execute()
        after = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
        print(f"OK {vid} {v['snippet']['title']} | 전: {before} → 후: {after.get('privacyStatus')} publishAt={after.get('publishAt')}")
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"FAIL {vid}: {e}")
sys.exit(0 if ok else 1)
