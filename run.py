"""실행: python run.py kids|news|whatif|free|shortflix [--offline] [--no-upload]
      python run.py free --idea "아이디어" [--format auto|long|short]

--offline   : API 키 없이 더미 대본/화면/신호음으로 편집 과정만 테스트
--no-upload : 실제 영상까지 만들고 업로드만 생략
"""
import argparse
import os
import sys
import traceback


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["kids", "news", "whatif", "free", "shortflix"])
    ap.add_argument("--idea", default="")
    ap.add_argument("--script-file", default="", help="FREE: 직접 쓴 대본 JSON")
    ap.add_argument("--format", default="auto", choices=["auto", "long", "short"])
    ap.add_argument("--mode", default="auto", choices=["auto", "classic", "cc"])
    ap.add_argument("--work", default="", help="shortflix 작품 ID 지정")
    ap.add_argument("--count", type=int, default=1, help="shortflix 몇 개 만들지")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--no-upload", action="store_true")
    args = ap.parse_args()
    if args.offline:
        os.environ["AUTOTUBE_OFFLINE"] = "1"

    from autotube import free, kids, news, notify, shortflix, whatif
    from autotube.common import load_config, log

    cfg = load_config()
    module = {"kids": kids, "news": news, "whatif": whatif, "free": free, "shortflix": shortflix}[args.kind]
    extra = {"idea": args.idea.strip(), "fmt": args.format, "script_file": args.script_file or None} \
        if args.kind == "free" else {}
    if args.kind == "shortflix":
        extra = {"mode": args.mode, "work_id": args.work or None, "count": args.count}
    try:
        result = module.run(cfg, upload=not (args.no_upload or args.offline), **extra)
        log(f"완료: {result['title']}")
    except Exception as e:
        traceback.print_exc()
        notify.send(f"❌ [{args.kind}] 자동 제작 실패: {e}"[:3500])
        sys.exit(1)


if __name__ == "__main__":
    main()
