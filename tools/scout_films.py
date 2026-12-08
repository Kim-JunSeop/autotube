"""영화 후보를 훑어 시각이 적힌 장면 격자(contact sheet)를 만듭니다. python tools/scout_films.py ID[:step] ..."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from autotube.films import archive_source, contact_sheets, local_copy  # noqa: E402

out = Path("results")
out.mkdir(exist_ok=True)
info = {}
for arg in sys.argv[1:]:
    ident, _, step = arg.partition(":")
    try:
        src = archive_source(ident)
        sheets = contact_sheets(local_copy(src, "/tmp"), 0, src["length"], float(step or 20), out, ident)
        info[ident] = {**src, "sheets": [str(p.name) for p, _ in sheets]}
        print(f"OK {ident}: {len(sheets)} sheets", flush=True)
    except Exception as e:  # noqa: BLE001
        info[ident] = {"error": str(e)}
        print(f"FAIL {ident}: {e}", flush=True)
(out / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
