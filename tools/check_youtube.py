"""유튜브 연결만 확인합니다 (업로드 안 함): 토큰 갱신 → 승인된 권한 → 채널 이름."""
import os
import sys

import requests
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

missing = [k for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN") if not os.environ.get(k)]
if missing:
    print("FAIL: Secrets 없음:", ", ".join(missing))
    sys.exit(1)
try:
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], client_id=os.environ["YT_CLIENT_ID"],
                        client_secret=os.environ["YT_CLIENT_SECRET"], token_uri="https://oauth2.googleapis.com/token")
    creds.refresh(Request())
    print("OK: 토큰 갱신 성공")
except Exception as e:
    print("FAIL: 토큰 갱신 실패 →", e)
    sys.exit(1)
info = requests.get("https://oauth2.googleapis.com/tokeninfo", params={"access_token": creds.token}, timeout=20).json()
print("승인된 권한:", info.get("scope"))
r = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "snippet", "mine": "true"},
                 headers={"Authorization": f"Bearer {creds.token}"}, timeout=20)
if r.ok and r.json().get("items"):
    print("OK: 연결된 채널 →", r.json()["items"][0]["snippet"]["title"])
else:
    print(f"INFO: 채널 이름 조회 불가 (HTTP {r.status_code}) — youtube.upload 권한만 있으면 정상, 업로드는 가능합니다")
