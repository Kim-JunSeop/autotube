"""기사·공식 문서 원문 화면 캡처 (읽기 전용).
python tools/capture_web.py SPEC.json OUT_DIR
SPEC: [{"id": "a", "url": "...", "snips": ["제목 앞부분", "인용할 문장 조각", ...], "hl": ["형광펜 칠할 말", ...]}]
페이지의 실제 글꼴 그대로, 지정한 제목·문단만 찍어서 한 장의 '오려 붙인 기사'로 합칩니다.
사진·광고·동영상은 찍지 않습니다(인물 사진 노출 방지)."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

JS_PREP = r"""
(hl) => {
  for (const el of document.querySelectorAll('img,picture,figure,video,iframe,ins,canvas')) el.style.visibility = 'hidden';
  for (const el of document.querySelectorAll('body *')) {
    const s = getComputedStyle(el);
    if (s.position === 'fixed' || s.position === 'sticky') el.style.display = 'none';
  }
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
  let n = 0;
  for (const t of nodes) {
    for (const w of hl) {
      const i = t.nodeValue.indexOf(w);
      if (i < 0 || !t.parentElement || t.parentElement.closest('mark,script,style')) continue;
      const r = document.createRange(); r.setStart(t, i); r.setEnd(t, i + w.length);
      const m = document.createElement('mark');
      m.style.cssText = 'background:#ffe14d !important;color:#111 !important;padding:0 2px;border-radius:2px';
      r.surroundContents(m); n++; break;
    }
  }
  return n;
}
"""

JS_FIND = r"""
(snip) => {
  const norm = s => (s || '').replace(/\s+/g, ' ').trim();
  let best = null, bestLen = 1e9;
  for (const el of document.querySelectorAll('body *')) {
    if (!el.offsetHeight || !el.offsetWidth) continue;
    const tx = norm(el.innerText);
    if (!tx.includes(snip)) continue;
    if (tx.length < bestLen) { best = el; bestLen = tx.length; }
  }
  if (!best) return null;
  best.setAttribute('data-cap', '1');
  best.scrollIntoView({block: 'center'});
  return bestLen;
}
"""


def capture(page, item, out):
    page.goto(item["url"], wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(3500)
    marks = page.evaluate(JS_PREP, item.get("hl", []))
    parts = []
    for k, snip in enumerate(item["snips"]):
        page.evaluate("() => document.querySelectorAll('[data-cap]').forEach(e => e.removeAttribute('data-cap'))")
        ln = page.evaluate(JS_FIND, snip)
        if not ln or ln > 900:
            print(f"  [{item['id']}] 못 찾음/너무 김: {snip[:20]} ({ln})")
            continue
        p = out / f"{item['id']}_{k}.png"
        page.locator("[data-cap='1']").first.screenshot(path=str(p))
        parts.append(p)
    print(f"{item['id']}: 형광펜 {marks}곳, 조각 {len(parts)}/{len(item['snips'])}")
    if not parts:
        return
    ims = [Image.open(p).convert("RGB") for p in parts]
    W = max(i.width for i in ims) + 120
    gap = 70
    H = sum(i.height for i in ims) + gap * (len(ims) - 1) + 120
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    y = 60
    for j, im in enumerate(ims):
        sheet.paste(im, (60, y))
        y += im.height
        if j < len(ims) - 1:
            cy = y + gap // 2
            for dx in (-40, 0, 40):  # ⋯ (중략)
                d.ellipse([W // 2 + dx - 7, cy - 7, W // 2 + dx + 7, cy + 7], fill=(170, 170, 170))
            y += gap
    sheet.save(out / f"{item['id']}.png")


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={"width": 1000, "height": 1400}, device_scale_factor=2, locale="ko-KR",
                            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                                       "Chrome/131.0 Safari/537.36")
        for item in spec:
            page = ctx.new_page()
            try:
                capture(page, item, out)
            except Exception as e:  # noqa: BLE001
                print(f"{item['id']}: 실패 {e}")
            page.close()
        b.close()


if __name__ == "__main__":
    main()
