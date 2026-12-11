"""이미 올라간 영상의 썸네일만 바꿉니다.

python tools/set_thumbnail.py <영상 ID> <이미지 경로> --channel short
(channel: kids / news / short / free / shortflix → YT_REFRESH_TOKEN_<채널>)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from googleapiclient.http import MediaFileUpload  # noqa: E402

from autotube.uploader import _client  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_id")
    ap.add_argument("image")
    ap.add_argument("--channel", default=None)
    a = ap.parse_args()
    yt = _client(a.channel)
    res = yt.thumbnails().set(videoId=a.video_id, media_body=MediaFileUpload(a.image, mimetype="image/jpeg")).execute()
    url = (res.get("items") or [{}])[0].get("maxres", {}).get("url") or (res.get("items") or [{}])[0].get("high", {}).get("url")
    print(f"[autotube] THUMB OK {a.video_id} {url}")


if __name__ == "__main__":
    main()
