"""내 PC에서 실행: 유튜브 채널 권한(업로드 + 분석 읽기 + 댓글 답글)을 승인하고 refresh token을 발급받습니다.

준비: Google Cloud 콘솔에서 받은 OAuth 클라이언트(데스크톱 앱) JSON을 client_secret.json 으로 저장
      같은 프로젝트에서 'YouTube Analytics API'를 사용 설정
실행: pip install google-auth-oauthlib && python get_token.py
브라우저가 열리면 토큰을 바꿀 채널(브랜드 계정)을 골라 승인한다.
"""
import json

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube",
          "https://www.googleapis.com/auth/yt-analytics.readonly",   # 분석(시청 지속·유입 경로) 읽기
          "https://www.googleapis.com/auth/youtube.force-ssl"]       # 댓글 읽기·답글 (tools/comments.py)

flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")

with open("client_secret.json", encoding="utf-8") as f:
    info = json.load(f)
info = info.get("installed") or info.get("web")

print("\n=== GitHub 저장소 Settings → Secrets and variables → Actions 에 아래 3개를 등록하세요 ===\n")
print("YT_CLIENT_ID     =", info["client_id"])
print("YT_CLIENT_SECRET =", info["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
print("\n※ 채널별 토큰이면 이름 끝에 채널을 붙여 등록 (예: Far Corner → YT_REFRESH_TOKEN_NEWS, Weird Rule Town → YT_REFRESH_TOKEN_KIDS 를 위 값으로 '수정')")
print("\n※ 이 값들은 비밀번호와 같습니다. 다른 곳에 공유하지 마세요.")
