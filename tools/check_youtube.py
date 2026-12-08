"""유튜브 연결만 확인합니다 (업로드 안 함): 채널별 토큰 갱신 → 승인된 권한 → 채널 이름."""
import os
import sys

import requests
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

if not (os.environ.get("YT_CLIENT_ID") and os.environ.get("YT_CLIENT_SECRET")):
    print("FAIL: YT_CLIENT_ID / YT_CLIENT_SECRET 없음")
    sys.exit(1)

tokens = sorted((var, val) for var, val in os.environ.items() if var.startswith("YT_REFRESH_TOKEN") and val)
if not tokens:
    print("FAIL: Refresh token 이 하나도 없습니다")
    sys.exit(1)

ok = True
for label, tok in tokens:
    try:
        creds = Credentials(None, refresh_token=tok, client_id=os.environ["YT_CLIENT_ID"],
                            client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token")
        creds.refresh(Request())
    except Exception as e:
        print(f"FAIL [{label}]: 토큰 갱신 실패 → {e}")
        ok = False
        continue
    info = requests.get("https://oauth2.googleapis.com/tokeninfo", params={"access_token": creds.token}, timeout=20).json()
    r = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "snippet,statistics", "mine": "true"},
                     headers={"Authorization": f"Bearer {creds.token}"}, timeout=20)
    if r.ok and r.json().get("items"):
        it = r.json()["items"][0]
        name = f"{it['snippet']['title']} ({it['snippet'].get('customUrl', '')}, id={it['id']}, 영상 {it['statistics'].get('videoCount')}개)"
    elif r.ok:
        name = "(없음 — 이 계정/브랜드 계정에 유튜브 채널이 아직 없습니다)"
    else:
        err = r.json().get("error", {})
        reason = (err.get("errors") or [{}])[0].get("reason", "")
        name = f"(조회 불가 HTTP {r.status_code} {reason}: {err.get('message', '')[:200]})"
    print(f"OK [{label}]: 토큰 정상 · 채널 = {name} · 권한 = {info.get('scope')}")


def list_uploads():
    """채널별 업로드 목록(제목·공개 상태·예약 시각)을 출력합니다."""
    for var, tok in tokens:
        try:
            creds = Credentials(None, refresh_token=tok, client_id=os.environ["YT_CLIENT_ID"],
                                client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token")
            creds.refresh(Request())
            h = {"Authorization": f"Bearer {creds.token}"}
            ch = requests.get("https://www.googleapis.com/youtube/v3/channels",
                              params={"part": "snippet,contentDetails", "mine": "true"}, headers=h, timeout=20).json()["items"][0]
            up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
            items = requests.get("https://www.googleapis.com/youtube/v3/playlistItems",
                                 params={"part": "contentDetails", "playlistId": up, "maxResults": 50},
                                 headers=h, timeout=20).json().get("items", [])
            ids = [i["contentDetails"]["videoId"] for i in items]
            print(f"\n== [{var}] {ch['snippet']['title']} ({ch['snippet'].get('customUrl', '')}) — 영상 {len(ids)}개")
            if ids:
                vs = requests.get("https://www.googleapis.com/youtube/v3/videos",
                                  params={"part": "snippet,status", "id": ",".join(ids)}, headers=h, timeout=20).json()
                for v in vs.get("items", []):
                    st = v["status"]
                    print(f"   VIDEO\t{var}\t{v['id']}\t{st.get('privacyStatus')}\t{st.get('publishAt', '-')}\t{v['snippet']['title']}")
        except Exception as e:  # noqa: BLE001
            print(f"   목록 조회 실패 [{var}]: {e}")


list_uploads()
sys.exit(0 if ok else 1)
