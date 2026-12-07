"""오프라인 한국어 음성 모델(Supertonic 3, sherpa-onnx 변환본)을 npm 저장소에서 받아 models/supertonic3 에 복원합니다.
필요: node/npm (GitHub Actions 기본 탑재). 약 140MB.
모델 라이선스: OpenRAIL-M (상업적 이용 가능, 사용 제한 조항 있음) — https://huggingface.co/Supertone/supertonic-3
"""
import base64
import json
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "models" / "supertonic3"
PKGS = ["@3sln/donki-lle-voice-multi@0.1.1", "@3sln/donki-lle-voice-multi-2@0.1.1",
        "@3sln/donki-lle-voice-multi-3@0.1.1"]


def main():
    if (DEST / "vocoder.onnx").exists():
        print("이미 설치됨:", DEST)
        return
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for p in PKGS:  # 패키지 코드는 실행하지 않고 tarball만 받습니다
            subprocess.run(["npm", "pack", p, "--silent", "--pack-destination", str(tmp)], check=True)
        roots = {}
        for tgz in tmp.glob("*.tgz"):
            name = tgz.name.rsplit("-", 1)[0]          # 3sln-donki-lle-voice-multi-2
            d = tmp / name
            with tarfile.open(tgz) as t:
                t.extractall(d, filter="data")
            roots[name] = d / "package"
        manifest = (roots["3sln-donki-lle-voice-multi"] / "voice.js").read_text()
        files = json.loads(manifest[manifest.index("{"):manifest.rindex("}") + 1])["files"]
        for fname, info in files.items():
            buf = b""
            for ref in info["parts"]:
                pkg, rest = ref.rsplit("@", 1)
                rel = rest.split("/", 1)[1]
                txt = (roots[pkg.lstrip("@").replace("/", "-")] / rel).read_text()
                buf += base64.b64decode(re.search(r'"([A-Za-z0-9+/=]+)"', txt).group(1))
            if len(buf) != info["size"]:
                raise RuntimeError(f"{fname} 크기 불일치")
            (DEST / fname).write_bytes(buf)
            print(f"{fname}: {len(buf) / 1e6:.1f} MB")
    print("완료:", DEST)


if __name__ == "__main__":
    main()
