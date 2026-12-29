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

WEB_PORT = 8765   # 웹 클라이언트는 주소를 미리 등록해야 해서 포트를 고정한다

with open("client_secret.json", encoding="utf-8-sig") as f:
    raw = json.load(f)
is_web = "installed" not in raw
info = raw.get("installed") or raw["web"]
if is_web:
    print("\n[안내] '웹 애플리케이션' 클라이언트입니다. 구글 클라우드의 이 클라이언트 설정에서")
    print("       '승인된 리디렉션 URI'에 아래 주소가 등록되어 있어야 합니다(끝의 / 포함).")
    print(f"       http://localhost:{WEB_PORT}/\n")

flow = InstalledAppFlow.from_client_config(raw, SCOPES)
creds = flow.run_local_server(port=WEB_PORT if is_web else 0, access_type="offline", prompt="select_account consent")

# 어느 채널의 키인지 먼저 보여 준다(채널을 잘못 고른 채 등록하는 실수 방지)
try:
    from google.auth.transport.requests import AuthorizedSession
    r = AuthorizedSession(creds).get("https://www.googleapis.com/youtube/v3/channels",
                                     params={"part": "snippet", "mine": "true"}, timeout=20)
    r.raise_for_status()
    names = [c["snippet"]["title"] for c in r.json().get("items", [])]
    print("\n##############################################")
    print("  이 키의 채널:", ", ".join(names) or "채널 없음(다시 실행해 채널을 고르세요)")
    print("##############################################")
except Exception as e:  # noqa: BLE001
    print("\n채널 이름을 확인하지 못했습니다:", type(e).__name__)

print("\n=== GitHub 저장소 Settings → Secrets and variables → Actions 에 아래 3개를 등록하세요 ===\n")
print("YT_CLIENT_ID     =", info["client_id"])
print("YT_CLIENT_SECRET =", info["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
print("\n※ 댓글용: YT_REFRESH_TOKEN 값만 YT_REFRESH_TOKEN_NEWS_COMMENTS_FAR 라는 이름으로 등록 (Far Corner)")
print("※ 업로드용 키를 바꿀 때만: 이름 끝에 채널을 붙여 '수정' (예: YT_REFRESH_TOKEN_KIDS)")
print("\n※ 이 값들은 비밀번호와 같습니다. 다른 곳에 공유하지 마세요.")
