"""실행: python run.py kids|news|whatif [--offline] [--no-upload]

--offline   : API 키 없이 더미 대본/화면/신호음으로 편집 과정만 테스트
--no-upload : 실제 영상까지 만들고 업로드만 생략
"""
import argparse
import os
import sys
import traceback


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["kids", "news", "whatif"])
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--no-upload", action="store_true")
    args = ap.parse_args()
    if args.offline:
        os.environ["AUTOTUBE_OFFLINE"] = "1"

    from autotube import kids, news, notify, whatif
    from autotube.common import load_config, log

    cfg = load_config()
    module = {"kids": kids, "news": news, "whatif": whatif}[args.kind]
    try:
        result = module.run(cfg, upload=not (args.no_upload or args.offline))
        log(f"완료: {result['title']}")
    except Exception as e:
        traceback.print_exc()
        notify.send(f"❌ [{args.kind}] 자동 제작 실패: {e}"[:3500])
        sys.exit(1)


if __name__ == "__main__":
    main()
