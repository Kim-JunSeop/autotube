"""공통 유틸: 설정, 오프라인 모드, ffmpeg 실행, 로깅."""
import json
import os
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def load_config(path=None):
    with open(path or ROOT / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f)


def is_offline() -> bool:
    """AUTOTUBE_OFFLINE=1 이면 API 없이 더미 데이터로 편집 과정만 테스트합니다."""
    return os.environ.get("AUTOTUBE_OFFLINE") == "1"


def log(*args):
    print("[autotube]", *args, flush=True)


def run(cmd, quiet=True):
    """ffmpeg 등 외부 명령 실행. 실패하면 마지막 에러 출력을 보여줍니다."""
    cmd = [str(c) for c in cmd]
    if cmd[0] == "ffmpeg":
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + cmd[1:]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"명령 실패: {' '.join(cmd[:8])} ...\n{res.stderr[-3000:]}")
    if not quiet:
        print(res.stdout)
    return res.stdout


def probe_duration(path) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=noprint_wrappers=1:nokey=1", path])
    return float(out.strip())


def read_json(path, default):
    p = Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
