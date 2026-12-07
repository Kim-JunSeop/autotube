"""선택: 텔레그램으로 결과/오류 알림 (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID 설정 시)."""
import os

import requests

from .common import log


def send(text: str):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return
    try:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id": chat, "text": text[:4000]}, timeout=20)
    except requests.RequestException as e:
        log(f"알림 전송 실패: {e}")
