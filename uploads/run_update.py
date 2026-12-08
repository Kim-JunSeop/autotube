"""uploads/updates.json 의 영상 설명란을 고칩니다: 요약(첫 문단) + 원작 표기 + 해시태그만 남김."""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from autotube.uploader import _client  # noqa: E402

cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
lib = {e["id"]: e for e in cfg["shortflix"]["library"]}
items = json.loads((ROOT / "uploads" / "updates.json").read_text(encoding="utf-8"))
ok = True
for it in items:
    try:
        yt = _client(it["channel"])
        v = yt.videos().list(part="snippet", id=it["video_id"]).execute()["items"][0]
        sn = v["snippet"]
        old = sn.get("description", "")
        summary = old.split("\n\n🎬")[0].strip()
        tags = [l for l in old.splitlines() if l.startswith("#")]
        new = summary + "\n\n" + lib[it["work"]]["credit"] + ("\n\n" + tags[-1] if tags else "")
        body = {"id": it["video_id"], "snippet": {"title": sn["title"], "description": new,
                                                  "categoryId": sn["categoryId"], "tags": sn.get("tags", []),
                                                  "defaultLanguage": sn.get("defaultLanguage", "ko")}}
        yt.videos().update(part="snippet", body=body).execute()
        print(f"OK {it['video_id']}\n{new}\n---", flush=True)
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"FAIL {it['video_id']}: {e}", flush=True)
sys.exit(0 if ok else 1)
