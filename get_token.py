"""최초 1회만 내 PC에서 실행: 유튜브 채널 권한을 승인하고 refresh token을 발급받습니다.

준비: Google Cloud 콘솔에서 받은 OAuth 클라이언트(데스크톱 앱) JSON을 client_secret.json 으로 저장
실행: pip install google-auth-oauthlib && python get_token.py
"""
import json

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube"]

flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")

with open("client_secret.json", encoding="utf-8") as f:
    info = json.load(f)
info = info.get("installed") or info.get("web")

print("\n=== GitHub 저장소 Settings → Secrets and variables → Actions 에 아래 3개를 등록하세요 ===\n")
print("YT_CLIENT_ID     =", info["client_id"])
print("YT_CLIENT_SECRET =", info["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
print("\n※ 이 값들은 비밀번호와 같습니다. 다른 곳에 공유하지 마세요.")
