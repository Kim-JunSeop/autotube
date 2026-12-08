"""uploads/manifest.json 에 적힌 영상들을 지정한 채널에 업로드하고, publish_at 시각에 예약 공개합니다."""
import json
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from autotube import uploader  # noqa: E402

up = ROOT / "uploads"
out = ROOT / "results"
out.mkdir(exist_ok=True)
lines, ok = [], True
for item in json.loads((up / "manifest.json").read_text(encoding="utf-8")):
    try:
        vid = uploader.upload(str(up / item["file"]), str(up / item["thumb"]) if item.get("thumb") else None,
                              item["title"], item["description"], item["tags"], item.get("category", "27"),
                              item.get("made_for_kids", True), item.get("privacy", "private"),
                              channel=item.get("channel", "kids"), publish_at=item.get("publish_at"))
        when = item.get("publish_at") or item.get("privacy", "private")
        lines.append(f"OK\t{item.get('channel')}\t{item['file']}\t{when}\thttps://youtu.be/{vid}\t{item['title']}")
    except Exception as e:
        ok = False
        traceback.print_exc()
        lines.append(f"FAIL\t{item['file']}\t{e}")
    print(lines[-1], flush=True)
(out / "uploaded.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
sys.exit(0 if ok else 1)
