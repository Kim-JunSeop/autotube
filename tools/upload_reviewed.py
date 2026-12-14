"""검수 통과한 결과물(meta.json + 영상)을 그대로 업로드. python tools/upload_reviewed.py DIR [--publish "2026-12-09 18:00"]"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from autotube import uploader  # noqa: E402
from autotube.common import load_config, log  # noqa: E402
from autotube.pipeline import next_publish_time  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("dir")
ap.add_argument("--publish", default="", help="한국 시간 'YYYY-MM-DD HH:MM' (비우면 바로 공개)")
ap.add_argument("--only", default="", help="이 파일만 올리기 (예: long.mp4)")
a = ap.parse_args()
cfg = load_config()
d = Path(a.dir)
ok = True
for m in json.loads((d / "meta.json").read_text(encoding="utf-8")):
    if a.only and m["file"] != a.only:
        continue
    try:
        publish_at, local = next_publish_time(cfg, {"publish_time": a.publish}) if a.publish else (None, None)
        privacy = "private" if publish_at else m.get("privacy", "public")
        thumb = str(d / m["thumb"]) if m.get("thumb") and (d / m["thumb"]).exists() else None
        desc = html.unescape(m["description"])
        desc = re.sub(r"(Unknown author\s*)+", "Unknown author ", desc)
        vid = uploader.upload(str(d / m["file"]), thumb, m["title"], desc, m["tags"], m["category"],
                              m["made_for_kids"], privacy, m["channel"], publish_at=publish_at,
                              language=m.get("language", "ko"))
        log(f"OK {m['file']} https://youtu.be/{vid} ({local:%m월 %d일 %H:%M} 공개 예약)" if local else
            f"OK {m['file']} https://youtu.be/{vid} ({privacy})")
    except Exception as e:  # noqa: BLE001
        ok = False
        log(f"FAIL {m['file']}: {e}")
sys.exit(0 if ok else 1)
