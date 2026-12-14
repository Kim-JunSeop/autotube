"""YouTube Data API v3 업로드."""
import os
import re
import time

from .common import log

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube"]


def _refresh_token(channel=None):
    """채널별 토큰(YT_REFRESH_TOKEN_KIDS / _NEWS)이 있으면 그걸, 없으면 공용 YT_REFRESH_TOKEN 사용."""
    if channel:
        tok = os.environ.get(f"YT_REFRESH_TOKEN_{channel.upper()}")
        if tok:
            return tok
    return os.environ["YT_REFRESH_TOKEN"]


def _client(channel=None):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials(
        None,
        refresh_token=_refresh_token(channel),
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
    )  # scopes 생략: 승인받은 권한 그대로 사용 (youtube.upload만 승인했어도 동작)
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def _clean_title(t):
    return re.sub(r"[<>]", "", t).strip()[:100]


def _fit_tags(tags, limit=450):
    out, total = [], 0
    for t in dict.fromkeys(x.strip().replace(",", " ") for x in tags if x and x.strip()):
        cost = len(t) + (2 if " " in t else 0) + 1
        if total + cost > limit:
            break
        out.append(t)
        total += cost
    return out


def upload(video_path, thumb_path, title, description, tags, category_id, made_for_kids, privacy, channel=None,
           publish_at=None, language="ko"):
    """publish_at(UTC, 예: 2026-12-08T00:00:00Z)이 있으면 비공개로 올린 뒤 그 시각에 유튜브가 자동 공개합니다."""
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    yt = _client(channel)
    body = {
        "snippet": {
            "title": _clean_title(title),
            "description": re.sub(r"[<>]", "", description)[:4900],
            "tags": _fit_tags(tags),
            "categoryId": category_id,
            "defaultLanguage": language or "ko",          # 영어 채널(Weird Rule Town)은 meta.json에 "language": "en"
            "defaultAudioLanguage": language or "ko",
        },
        "status": {
            "privacyStatus": "private" if publish_at else privacy,
            "selfDeclaredMadeForKids": bool(made_for_kids),
            "embeddable": True,
        },
    }
    if publish_at:
        body["status"]["publishAt"] = publish_at
    media = MediaFileUpload(video_path, mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=True)

    response, retries = None, 0
    while response is None:
        try:
            status, response = req.next_chunk()
            if status:
                log(f"업로드 {int(status.progress() * 100)}%")
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and retries < 5:
                retries += 1
                time.sleep(2 ** retries)
                continue
            raise
    video_id = response["id"]
    log(f"업로드 완료: https://youtu.be/{video_id}")

    if thumb_path:
        try:
            yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(thumb_path)).execute()
            log("썸네일 설정 완료")
        except HttpError as e:  # 채널 전화번호 인증 전이면 실패할 수 있음
            log(f"썸네일 설정 실패(영상은 정상 업로드됨): {e}")
    return video_id
