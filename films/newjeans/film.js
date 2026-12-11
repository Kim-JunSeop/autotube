// 민희진과 하이브, 그리고 뉴진스 — Visual Investigation 스타일, 1920×1080, 30fps
// 어두운 조사 책상: 날짜 판독값 · 양측 카드(같은 크기·같은 색) · 실제 장면 패널(영상은 ffmpeg 합성).
import { clamp, seg, eo, lerp, hash } from '/core/lib.js';

const W = 1920, H = 1080;
const C = { ground: '#0B0C0E', panel: '#141619', hair: '#2E3238', text: '#ECEAE4', sec: '#8B9097', tick: '#4A4F57', acc: '#FF4A2E', paper: '#E4E0D4', ink: '#1D1D1B' };
const KR = '"Noto Sans KR"', SERIF = '"Noto Serif KR"', MONO = '"IBM Plex Mono"';

const CUES = await (await fetch('out/cues.json')).json();
const CLIPS = (await (await fetch('out/clips.json')).json()).clips;   // 실제 장면 구간 (영상 합성은 ffmpeg)
const SC = {}; for (const c of CUES) { (SC[c.g] ||= { t0: c.t0, t1: c.t1, L: [] }); SC[c.g].t1 = c.t1; SC[c.g].L.push(c); }
const S = k => SC[k];
const Ln = (k, m) => SC[k].L[Math.min(m, SC[k].L.length - 1)];
const DUR = +(CUES[CUES.length - 1].t1 + 3.0).toFixed(3);
const SCN = Object.keys(SC).map(k => ({ id: k }));

const SRC = await (await fetch('film.js')).text();
const allText = CUES.map(c => c.text).join('') + JSON.stringify(CLIPS) + SRC;
for (const f of [`700 60px ${KR}`, `500 30px ${KR}`, `500 30px ${SERIF}`, `400 22px ${MONO}`, `600 80px ${MONO}`]) await document.fonts.load(f, allText);
await document.fonts.ready;

const cv = document.getElementById('c'), g = cv.getContext('2d');
let TXT = [], EV = [];
const ev = (t, type, extra = {}) => EV.push({ t: +t.toFixed(3), type, ...extra });

// ———————— 기본 도구 ————————
const inA = (t, t0, t1 = 1e9) => t < t0 || t >= t1 ? 0 : Math.min(1, (t - t0) / .1);
function flash(t, t0, x, y, w, h) { const f = 1 - seg(t, t0, t0 + .13); if (t >= t0 && f > 0) { g.globalAlpha = f * .55; g.fillStyle = '#fff'; g.fillRect(x, y, w, h); g.globalAlpha = 1; } }
function text(s, x, y, font, color, a = 1, align = 'left', report = true) {
  if (a <= .01) return 0; g.globalAlpha = a; g.font = font; g.fillStyle = color; g.textAlign = align; g.textBaseline = 'alphabetic'; g.fillText(s, x, y);
  const w = g.measureText(s).width, sz = parseFloat(font.split(' ')[1]); const x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  if (report && a > .5) TXT.push({ id: s.slice(0, 12), text: s, x0, y0: y - sz, x1: x0 + w, y1: y + sz * .25 });
  g.globalAlpha = 1; return w;
}
const width = (s, font) => { g.font = font; return g.measureText(s).width; };
function rect(x, y, w, h, fill, stroke, a = 1, lw = 1, dash) { if (a <= .01) return; g.globalAlpha = a; if (fill) { g.fillStyle = fill; g.fillRect(x, y, w, h); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.setLineDash(dash || []); g.strokeRect(x + .5, y + .5, w - 1, h - 1); g.setLineDash([]); } g.globalAlpha = 1; }
function line(pts, a, color = C.acc, w = 2, prog = 1, dash) {
  if (a <= .01 || prog <= 0) return; g.globalAlpha = a; g.strokeStyle = color; g.lineWidth = w; g.setLineDash(dash || []); g.beginPath();
  let tot = 0; const segs = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); segs.push(d); tot += d; }
  let left = tot * prog; g.moveTo(...pts[0]);
  for (let i = 1; i < pts.length && left > 0; i++) { const d = segs[i - 1], f = Math.min(1, left / d); g.lineTo(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)); left -= d; }
  g.stroke(); g.setLineDash([]); g.globalAlpha = 1;
}
function circle(cx, cy, r, t, t0, a = 1) { const p = eo(seg(t, t0, t0 + .5)); if (p <= 0) return; g.globalAlpha = a; g.strokeStyle = C.acc; g.lineWidth = 2.5; g.beginPath(); g.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); g.stroke(); g.globalAlpha = 1; }
function tag(x, y, s, a) { if (a <= .01) return; rect(x, y - 14, 6, 12, C.acc, null, a); text(s, x + 14, y - 3, `400 20px ${MONO}`, C.sec, a); }
function wrap(s, font, maxW) {
  g.font = font; const out = []; let cur = '', start = 0, i = 0;
  const words = s.split(/(\s+)/);
  for (const w of words) { const nx = cur + w; if (g.measureText(nx).width > maxW && cur.trim()) { out.push({ s: cur.replace(/\s+$/, ''), start }); start = i; cur = w.replace(/^\s+/, ''); if (cur !== w) start += w.length - cur.length; } else cur = nx; i += w.length; }
  if (cur) out.push({ s: cur, start }); return out;
}
// 기사 발췌 카드 (재조판). hl 구절은 빨간 형광으로 왼쪽에서 오른쪽으로 칠함
function paper(t, t0, x, y, w, d, opt = {}) {
  const a = inA(t, t0, opt.until); if (a <= .01) return 0;
  const pad = 30, fT = `700 ${opt.ts || 30}px ${KR}`, fB = `500 ${opt.bs || 27}px ${SERIF}`, iw = w - pad * 2;
  const tl = wrap(d.title || '', fT, iw), body = (d.lines || []).map(s => wrap(s, fB, iw));
  const lhT = (opt.ts || 30) * 1.42, lhB = (opt.bs || 27) * 1.62;
  const h = pad + 34 + tl.length * lhT + 16 + body.reduce((s, b) => s + b.length * lhB + 10, 0) + pad - 10;
  rect(x, y, w, h, C.paper, null, a);
  text(`기사 발췌 · ${d.site} · ${d.date}`, x + pad, y + pad + 14, `400 19px ${MONO}`, 'rgba(29,29,27,.62)', a, 'left', false);
  const hlP = opt.hlT != null ? eo(seg(t, opt.hlT, opt.hlT + .7)) : 0;
  const drawBlock = (lines, font, lh, y0) => {
    lines.forEach((ln, li) => {
      const yy = y0 + li * lh;
      if (hlP > 0) for (const ph of d.hl || []) {
        let idx = (lines.full || '').indexOf(ph); if (idx < 0) continue;
        const s0 = Math.max(idx, ln.start), s1 = Math.min(idx + ph.length, ln.start + ln.s.length); if (s1 <= s0) continue;
        g.font = font; const x0 = x + pad + g.measureText(ln.s.slice(0, s0 - ln.start)).width, x1 = x + pad + g.measureText(ln.s.slice(0, s1 - ln.start)).width;
        g.globalAlpha = a * .6; g.globalCompositeOperation = 'multiply'; g.fillStyle = C.acc; g.fillRect(x0 - 2, yy - lh * .62, (x1 - x0 + 4) * hlP, lh * .78); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
      }
      text(ln.s, x + pad, yy, font, C.ink, a);
    });
  };
  tl.full = d.title || ''; let yy = y + pad + 34 + lhT * .8;
  drawBlock(tl, fT, lhT, yy); yy += tl.length * lhT + 16;
  body.forEach((b, i) => { b.full = d.lines[i]; drawBlock(b, fB, lhB, yy + lhB * .55); yy += b.length * lhB + 10; });
  flash(t, t0, x, y, w, h); return h;
}
function panel(t, t0, x, y, w, h, opt = {}) { const a = inA(t, t0, opt.until); if (a <= .01) return 0; rect(x, y, w, h, C.panel, opt.dash ? C.acc : C.hair, a, 1, opt.dash); flash(t, t0, x, y, w, h); return a; }
function readout(t, t0, s, sub, x = 60, y = 150, until) { const a = inA(t, t0, until); if (a <= .01) return; text(s, x, y, `600 84px ${MONO}`, C.text, a); if (sub) text(sub, x + 4, y + 40, `400 22px ${MONO}`, C.sec, a); flash(t, t0, x, y - 76, width(s, `600 84px ${MONO}`), 90); }
function heading(t, t0, s, x, y, size = 64, color = C.text, until) { const a = inA(t, t0, until); if (a <= .01) return 0; const w = text(s, x, y, `700 ${size}px ${KR}`, color, a); flash(t, t0, x, y - size, w, size * 1.2); return w; }
function lower3(t, t0, name, sub, x, y, until) { const a = inA(t, t0, until); if (a <= .01) return; rect(x, y - 44, 8, 64, C.acc, null, a); text(name, x + 26, y, `700 44px ${KR}`, C.text, a); if (sub) text(sub, x + 28, y + 34, `400 22px ${MONO}`, C.sec, a); flash(t, t0, x, y - 46, 520, 86); }
function quoteCard(t, t0, s, by, x, y, w, until, hlT) {
  const a = inA(t, t0, until); if (a <= .01) return 0; const f = `500 42px ${SERIF}`, ls = wrap(s, f, w - 80); const h = 70 + ls.length * 64 + 60;
  rect(x, y, w, h, C.panel, C.hair, a); text('“', x + 26, y + 70, `500 80px ${SERIF}`, C.acc, a, 'left', false);
  ls.forEach((l, i) => text(l.s, x + 56, y + 92 + i * 64, f, C.text, a));
  const hp = hlT != null ? eo(seg(t, hlT, hlT + .6)) : 0; if (hp > 0) line([[x + 56, y + 108 + (ls.length - 1) * 64], [x + 56 + (w - 120) * hp, y + 108 + (ls.length - 1) * 64]], a, C.acc, 3);
  tag(x + 56, y + h - 18, by, a); flash(t, t0, x, y, w, h); return h;
}
function chip(t, t0, s, x, y, opt = {}) { const a = inA(t, t0, opt.until); if (a <= .01) return [x, y, 0, 0]; const f = `${opt.weight || 500} ${opt.size || 30}px ${KR}`, w = width(s, f) + 40, h = (opt.size || 30) + 30;
  rect(x, y, w, h, opt.fill || C.panel, opt.stroke || C.hair, a, opt.lw || 1, opt.dash); text(s, x + 20, y + h / 2 + (opt.size || 30) * .36, f, opt.color || C.text, a); flash(t, t0, x, y, w, h); return [x, y, w, h]; }
function tick(x, y, a) { if (a <= .01) return; rect(x, y, 34, 34, C.acc, null, a); line([[x + 8, y + 18], [x + 15, y + 25], [x + 27, y + 10]], a, '#fff', 3.5); }
function cross(x, y, a, s = 34) { if (a <= .01) return; rect(x, y, s, s, null, C.acc, a, 2.5); line([[x + 9, y + 9], [x + s - 9, y + s - 9]], a, C.acc, 3); line([[x + s - 9, y + 9], [x + 9, y + s - 9]], a, C.acc, 3); }
// ———————— 장면 배치 ————————
const SECTIONS = [];
const ORDER = CUES.reduce((a, c) => (a.includes(c.g) ? a : [...a, c.g]), []);
const sec = (k, fn) => SECTIONS.push({ t0: S(k).t0 - .05, fn });
// 실제 장면 패널: 페이지는 검은 바탕·테두리·출처만 그리고, 장면은 ffmpeg가 이 자리에 얹는다
const P = { x: 580, y: 120, w: 1280, h: 720 };
const activeClip = t => CLIPS.find(c => t >= c.t0 - .05 && t < c.t0 + c.dur);
function clipPanel(t) {
  const c = activeClip(t); if (!c) return false;
  rect(P.x - 1, P.y - 1, P.w + 2, P.h + 2, '#000', C.hair, 1);
  tag(P.x, P.y - 14, c.label + ' · 원음 없음', 1); return true;
}
const LX = 60, RX = 640;
const clipEnd = k => Math.max(0, ...CLIPS.filter(c => c.g === k).map(c => c.t0 + c.dur));
const clipStart = k => Math.min(1e9, ...CLIPS.filter(c => c.g === k).map(c => c.t0));
// 오른쪽 문서 카드: 제목줄 + 항목 줄(왼쪽 라벨 회색, 오른쪽 값 흰색)
function docCard(t, t0, x, y, w, head, sub, rows, opt = {}) {
  const h = 150 + rows.length * 86 + 40; const a = panel(t, t0, x, y, w, h); if (!a) return;
  text(head, x + 40, y + 74, `700 44px ${KR}`, C.text, a); text(sub, x + 40, y + 118, `500 26px ${MONO}`, C.sec, a);
  rect(x + 40, y + 140, w - 80, 1, C.hair, null, a);
  rows.forEach((r, i) => { const yy = y + 210 + i * 86, ai = a * inA(t, t0 + .35 + i * .35);
    text(r[0], x + 40, yy, `500 28px ${KR}`, C.sec, ai); text(r[1], x + (opt.vx || 300), yy, `600 36px ${KR}`, r[2] ? C.acc : C.text, ai); });
}           // 왼쪽 글 / 오른쪽(장면 없을 때) 글
const SEC = k => [S(k).t0, S(k).t1];
// 날짜 줄: 큰 날짜 + 작은 설명
function dateRow(t, t0, d, s, x, y, opt = {}) { const a = inA(t, t0, opt.until); if (a <= .01) return; text(d, x, y, `600 ${opt.ds || 44}px ${MONO}`, opt.hot ? C.acc : C.text, a); text(s, x, y + (opt.gap || 44), `500 ${opt.ss || 30}px ${KR}`, opt.hot ? C.acc : C.sec, a); flash(t, t0, x, y - 44, 600, 90); }
// 양측 카드: 같은 크기 · 같은 색. side 이름은 회색 MONO, 내용은 흰색
function sideCard(t, t0, x, y, w, h, who, lines, src) {
  const a = panel(t, t0, x, y, w, h); if (!a) return;
  text(who, x + 36, y + 66, `700 40px ${KR}`, C.text, a);
  rect(x + 36, y + 88, 60, 4, C.sec, null, a);
  let yy = y + 160; for (const s of lines) { for (const l of wrap(s, `500 36px ${SERIF}`, w - 72)) { text(l.s, x + 36, yy, `500 36px ${SERIF}`, C.text, a); yy += 54; } yy += 14; }
  if (src) tag(x + 36, y + h - 24, src, a);
}
// 멤버 다섯 자리 (사진 없이 이름 원)
const MEM = ['민지', '하니', '다니엘', '해린', '혜인'];
function members(t, t0, x, y, r, hot = [], dim = [], sub = {}) {
  const a = inA(t, t0); if (a <= .01) return;
  MEM.forEach((m, i) => { const cx = x + i * (r * 2 + 40) + r, on = hot.includes(m), off = dim.includes(m);
    g.globalAlpha = a * (off ? .35 : 1); g.strokeStyle = on ? C.acc : C.text; g.lineWidth = on ? 4 : 2; g.beginPath(); g.arc(cx, y, r, 0, 7); g.stroke(); g.globalAlpha = 1;
    text(m, cx, y + 12, `700 ${Math.round(r * .42)}px ${KR}`, on ? C.acc : C.text, a * (off ? .35 : 1), 'center');
    if (sub[m]) text(sub[m], cx, y + r + 46, `500 26px ${KR}`, on ? C.acc : C.sec, a, 'center'); });
  flash(t, t0, x, y - r, 5 * (r * 2 + 40), r * 2);
}

sec('hook', t => {
  readout(t, S('hook').t0, '2026.12.08', '어도어 공지 · 위버스', 60, 170);
  const h1 = Ln('hook', 1).t0, h2 = Ln('hook', 2).t0;
  members(t, S('hook').t0 + .4, 260, 470, 110, t >= h1 ? ['해린', '혜인'] : [], t >= h1 && t < h2 ? ['민지', '하니', '다니엘'] : []);
  chip(t, h1 + .3, '새 앨범 참여 · 해린 · 혜인', 260, 680, { size: 34, stroke: C.acc, color: C.acc });
  const a = inA(t, h2); if (a > .01) { text('2022 데뷔 · 5명', 260, 860, `600 52px ${MONO}`, C.text, a); flash(t, h2, 260, 800, 520, 80); }
});
sec('open', t => {
  members(t, S('open').t0, 260, 330, 110, ['해린', '혜인'], [], { 민지: '연기', 하니: '솔로 음악', 다니엘: '소송 중', 해린: '새 앨범', 혜인: '새 앨범' });
  heading(t, Ln('open', 1).t0, '민희진 · 하이브 · 뉴진스', 260, 700, 64);
  const a = inA(t, Ln('open', 1).t0 + .4); if (a > .01) text('2024.04 → 2026.12', 260, 780, `600 40px ${MONO}`, C.sec, a);
});
sec('who', t => {
  clipPanel(t);
  heading(t, S('who').t0, '어도어 지분', LX, 230, 52);
  const a = inA(t, S('who').t0 + .3); if (a > .01) { const p = eo(seg(t, S('who').t0 + .3, S('who').t0 + 1.2));
    rect(LX, 300, 440 * .8 * p, 60, C.text, null, a); text('하이브 80%', LX, 400, `600 34px ${MONO}`, C.text, a); }
  const b = inA(t, Ln('who', 1).t0); if (b > .01) { rect(LX + 352, 300, 440 * .18, 60, C.sec, null, b); text('민희진 18%', LX, 450, `600 34px ${MONO}`, C.sec, b); }
  tag(LX, 500, '2024년 4월 기준 · 보도', inA(t, S('who').t0 + .3));
  dateRow(t, Ln('who', 2).t0, '2022.07.22', '뉴진스 데뷔', LX, 640);
  if (!activeClip(t)) { const t0 = clipEnd('who'), a = inA(t, t0); if (a > .01) {
    const box = (s, x, y, w, col, aa) => { rect(x, y, w, 110, C.panel, col, aa); text(s, x + w / 2, y + 72, `700 46px ${KR}`, col, aa, 'center'); };
    box('하이브', 700, 180, 380, C.text, a); box('민희진', 1420, 180, 380, C.text, a);
    line([[890, 290], [1230, 470]], a, C.text, 3, eo(seg(t, t0, t0 + .6))); line([[1610, 290], [1430, 470]], a, C.sec, 3, eo(seg(t, t0 + .2, t0 + .8)));
    text('80%', 960, 400, `600 44px ${MONO}`, C.text, a); text('18%', 1560, 400, `600 44px ${MONO}`, C.sec, a);
    box('어도어', 1140, 470, 380, C.text, a);
    const b = inA(t, Math.max(t0 + .4, Ln('who', 2).t0)); if (b > .01) { line([[1330, 580], [1330, 700]], b, C.acc, 3, eo(seg(t, Ln('who', 2).t0, Ln('who', 2).t0 + .5))); box('뉴진스', 1140, 700, 380, C.acc, b); tag(1140, 850, '2022.07.22 데뷔 · 5명', b); }
  } }
});
sec('audit', t => {
  clipPanel(t);
  dateRow(t, S('audit').t0, '2024.04.22', '하이브 · 어도어 감사 착수', LX, 260);
  chip(t, Ln('audit', 1).t0, '경영권 탈취 시도 의혹', LX, 380, { size: 30 }); tag(LX, 480, '하이브 주장', inA(t, Ln('audit', 1).t0));
  if (!activeClip(t)) docCard(t, clipEnd('audit'), 700, 220, 1140, '어도어 경영진 감사', '하이브 · 2024.04.22', [['감사 주체', '하이브 (최대주주)'], ['대상', '민희진 대표 등 어도어 경영진'], ['사유', '경영권 탈취 시도 의혹 (하이브 주장)', 1]]);
});
sec('presser', t => {
  clipPanel(t);
  dateRow(t, S('presser').t0, '2024.04.25', '민희진 긴급 기자회견', LX, 260);
  chip(t, Ln('presser', 1).t0, '경영권 탈취 의혹 부인', LX, 380, { size: 30 }); tag(LX, 480, '민희진 대표 측', inA(t, Ln('presser', 1).t0));
  chip(t, Ln('presser', 2).t0, '12개 항목 반박 · 4.26', LX, 560, { size: 30 }); tag(LX, 660, '하이브 측', inA(t, Ln('presser', 2).t0));
  if (!activeClip(t)) { sideCard(t, clipEnd('presser'), 700, 200, 560, 340, '민희진 대표', ['경영권 탈취 의혹 부인'], '기자회견 · 2024.04.25'); sideCard(t, clipEnd('presser') + .3, 1300, 200, 560, 340, '하이브', ['12개 항목으로 반박'], '입장문 · 2024.04.26'); }
});
sec('may', t => {
  clipPanel(t);
  dateRow(t, S('may').t0, '2024.05.30', '법원 · 하이브 의결권 행사 금지', LX, 260);
  dateRow(t, Ln('may', 1).t0, '2024.05.31', '임시주총', LX, 420);
  chip(t, Ln('may', 1).t0 + .3, '민희진 대표 유지', LX, 520, { size: 30 }); chip(t, Ln('may', 1).t0 + 1.3, '측근 이사 2명 교체', LX, 610, { size: 30 });
  if (!activeClip(t)) {
    if (t < clipStart('may')) docCard(t, S('may').t0 + .3, 700, 220, 1140, '의결권 행사 금지 가처분', '서울중앙지법 · 2024.05.30', [['신청', '민희진 대표'], ['결정', '인용', 1], ['효과', '하이브, 민 대표 해임에 찬성 불가']]);
    else docCard(t, clipEnd('may'), 700, 220, 1140, '어도어 임시주주총회', '2024.05.31', [['대표이사', '민희진 · 유지'], ['측근 이사 2명', '교체', 1], ['새 이사', '하이브 측 인사']]);
  }
});
sec('aug', t => {
  const on = clipPanel(t);
  dateRow(t, S('aug').t0, '2024.07', '하이브 · 주주 간 계약 해지 통보', LX, 260);
  dateRow(t, Ln('aug', 1).t0, '2024.08.27', '어도어 이사회 · 대표이사 해임', LX, 420);
  lower3(t, Ln('aug', 2).t0, '김주영', '새 대표 · 하이브 최고인사책임자', LX, 640);
  if (!on) { const a = inA(t, S('aug').t0 + .3); if (a > .01) { text('민희진', 1060, 500, `700 80px ${KR}`, C.text, a); const b = inA(t, Ln('aug', 1).t0 + .5); if (b > .01) { line([[1040, 470], [1400, 470]], b, C.acc, 6, eo(seg(t, Ln('aug', 1).t0 + .5, Ln('aug', 1).t0 + 1))); text('대표이사 해임', 1060, 590, `500 36px ${KR}`, C.acc, b); } } }
});
sec('live', t => {
  dateRow(t, S('live').t0, '2024.09.11', '뉴진스 · 유튜브 라이브', LX, 200);
  const a = inA(t, Ln('live', 1).t0); if (a > .01) { text('09.25', LX, 400, `600 120px ${MONO}`, C.acc, a); text('까지', LX + 360, 400, `700 48px ${KR}`, C.acc, a); flash(t, Ln('live', 1).t0, LX, 290, 520, 130); }
  sideCard(t, Ln('live', 1).t0 + .3, 60, 480, 880, 400, '뉴진스 요구', ['민희진 대표 복귀'], '라이브 방송 · 2024.09.11');
  sideCard(t, Ln('live', 2).t0, 980, 480, 880, 400, '어도어 제안', ['대표 복귀 대신', '남은 계약 5년 동안 프로듀싱'], '어도어 · 2024.09');
});
sec('hanni', t => {
  clipPanel(t);
  dateRow(t, S('hanni').t0, '2024.10.15', '국회 환노위 국정감사', LX, 260, { ss: 28 });
  lower3(t, S('hanni').t0 + .6, '하니', '참고인', LX, 440);
  chip(t, Ln('hanni', 1).t0 + .3, '“무시해” 들었다는 증언', LX, 520, { size: 28 });
  lower3(t, Ln('hanni', 2).t0, '김주영', '어도어 대표 · 증인', LX, 720);
  chip(t, Ln('hanni', 2).t0 + .6, '입증 자료 아직 확보 못해', LX, 800, { size: 28 });
});
sec('presser2', t => {
  const on = clipPanel(t);
  dateRow(t, S('presser2').t0, '2024.11.13', '내용증명 · 14일 안에 시정 요구', LX, 260, { ss: 28 });
  dateRow(t, Ln('presser2', 1).t0, '2024.11.28', '기자회견 · 전속계약 해지 선언', LX, 420, { hot: true, ss: 28 });
  chip(t, Ln('presser2', 2).t0, '어도어·하이브 계약 위반', LX, 540, { size: 28 }); tag(LX, 640, '멤버 측 주장', inA(t, Ln('presser2', 2).t0));
  if (!on) { const a = inA(t, S('presser2').t0 + .3); if (a > .01) { text('14', 1100, 560, `600 260px ${MONO}`, C.text, a); text('일', 1440, 560, `700 80px ${KR}`, C.text, a); } }
});
sec('court', t => {
  const on = clipPanel(t);
  dateRow(t, S('court').t0, '2024.12', '어도어 · 전속계약 유효 확인 소송', LX, 260, { ss: 28 });
  chip(t, Ln('court', 1).t0, 'NJZ · 2025.02', LX, 380, { size: 30 });
  dateRow(t, Ln('court', 2).t0, '2025.03.07', '가처분 심문 · 5명 직접 출석', LX, 560, { ss: 28 });
  if (!on && t < Ln('court', 2).t0) { sideCard(t, S('court').t0 + .3, 980, 230, 880, 300, '어도어', ['계약은 그대로 유효'], '소송 제기 · 2024.12'); sideCard(t, Ln('court', 1).t0, 980, 570, 880, 300, '멤버', ['새 이름 NJZ로 활동'], '2025.02'); }
});
sec('inj', t => {
  heading(t, S('inj').t0, '2025년 법원 결정', LX, 160, 52);
  dateRow(t, S('inj').t0 + .2, '03.21', '가처분 인용 · 회사 승인 없는 독자 활동 금지', LX, 300, { ds: 64, gap: 54 });
  dateRow(t, Ln('inj', 1).t0, '03.23', '홍콩 무대 · 활동 잠시 중단 발표', LX, 520, { ds: 64, gap: 54 });
  dateRow(t, Ln('inj', 2).t0, '05.29', '간접강제 · 위반 1회당 1명 10억 원', LX, 740, { ds: 64, gap: 54, hot: true });
});
sec('police', t => {
  heading(t, S('police').t0, '수사 결과', LX, 160, 52);
  sideCard(t, Ln('police', 1).t0, 60, 230, 880, 520, '불송치 · 2025.07', ['경영권 탈취 · 배임', '(하이브 고발)'], '용산경찰서');
  sideCard(t, Ln('police', 2).t0, 980, 230, 880, 520, '송치 · 2026.10 / 11', ['아일릿 관련 명예훼손·업무방해', '계약 해지 관련 업무상 배임', '(어도어 고소)'], '용산 · 마포경찰서');
  chip(t, Ln('police', 3).t0, '민 전 대표 측 · 혐의 부인 · “수사기관의 잠정적 판단”', 60, 800, { size: 30 });
});
sec('ruling', t => {
  dateRow(t, S('ruling').t0, '2025.10.30', '서울중앙지법 · 전속계약 유효 확인 1심', LX, 200, { ss: 30 });
  const a = inA(t, Ln('ruling', 1).t0); if (a > .01) { text('계약 유효', LX, 420, `700 110px ${KR}`, C.text, a); flash(t, Ln('ruling', 1).t0, LX, 310, 560, 130); }
  sideCard(t, Ln('ruling', 2).t0, LX, 500, 1300, 300, '판결 취지 (요약)', ['민 전 대표에 대한 신뢰만으로는, 계약을 깰 중대한 사유가 되기 어렵다'], '서울중앙지법 · 2025.10.30');
  chip(t, Ln('ruling', 3).t0, '항소 없음 → 확정', 1420, 560, { size: 34 });
});
sec('back', t => {
  heading(t, S('back').t0, '복귀, 그리고 해지', LX, 160, 52);
  dateRow(t, S('back').t0 + .2, '2025.11.12', '해린 · 혜인 복귀 (어도어 발표)', LX, 290);
  dateRow(t, Ln('back', 1).t0, '2025.11.12', '민지 · 하니 · 다니엘 복귀 의사 (변호인 통해)', LX, 450);
  dateRow(t, Ln('back', 2).t0, '2025.12.29', '하니 복귀 확정', LX, 610);
  dateRow(t, Ln('back', 3).t0, '2025.12.29', '다니엘 · 계약 해지 통보', LX, 770, { hot: true });
});
sec('suit', t => {
  heading(t, S('suit').t0, '어도어 손해배상 청구', LX, 160, 52);
  ['다니엘', '가족 1명', '민희진'].forEach((s, i) => chip(t, S('suit').t0 + .3 + i * .3, s, LX + i * 260, 220, { size: 30 }));
  const a = inA(t, S('suit').t0 + 1.2); if (a > .01) text('431억', LX, 460, `600 120px ${MONO}`, t >= Ln('suit', 1).t0 ? C.sec : C.text, a);
  const b = inA(t, Ln('suit', 1).t0); if (b > .01) { line([[LX, 420], [LX + 380, 420]], b, C.acc, 6, eo(seg(t, Ln('suit', 1).t0, Ln('suit', 1).t0 + .5))); text('→  331억', LX + 420, 460, `600 120px ${MONO}`, C.acc, b); tag(LX, 520, '2026.06 청구액 조정 · 재판 진행 중', b); }
  sideCard(t, Ln('suit', 2).t0, 60, 580, 880, 300, '다니엘 측', ['어도어가 재판을 끌고 있다'], '변론 · 2026');
  sideCard(t, Ln('suit', 2).t0 + 1.6, 980, 580, 880, 300, '어도어', ['지연할 이유가 없다'], '변론 · 2026');
});
sec('put', t => {
  const on = clipPanel(t);
  dateRow(t, Ln('put', 1).t0, '2026.02.12', '풋옵션 소송 1심 · 민희진 승소', LX, 220, { ss: 28 });
  const a = inA(t, Ln('put', 1).t0 + .6); if (a > .01) { text('약 255억 원', LX, 380, `600 64px ${MONO}`, C.text, a); flash(t, Ln('put', 1).t0 + .6, LX, 320, 420, 80); }
  dateRow(t, Ln('put', 2).t0, '2026.02.25', '기자회견 · 대금 포기, 소송 중단 제안', LX, 520, { ss: 26 });
  dateRow(t, Ln('put', 3).t0, '2026.12.09', '하이브 항소 · 항소심 첫 변론', LX, 700, { ss: 28 });
  if (!on && t >= clipEnd('put') && clipEnd('put') > 0) docCard(t, clipEnd('put'), 700, 200, 1140, '풋옵션 소송 진행', '민희진 vs 하이브', [['2024.11', '민 전 대표 · 대금 청구 소송'], ['2026.02.12', '1심 · 민 전 대표 승소'], ['2026.02', '하이브 항소'], ['2026.12.09', '항소심 첫 변론', 1]]);
  if (!on && t < Ln('put', 2).t0) { const b = inA(t, S('put').t0); if (b > .01) { text('민희진', 1000, 520, `700 72px ${KR}`, C.text, b); text('vs', 1290, 515, `600 40px ${MONO}`, C.sec, b); text('하이브', 1390, 520, `700 72px ${KR}`, C.text, b); } }
});
sec('nyt', t => {
  dateRow(t, S('nyt').t0, '2026.11.05', '뉴욕타임스 · 2022년 전속계약서 보도', LX, 200, { ss: 30 });
  const a = inA(t, S('nyt').t0 + .5); if (a > .01) tag(LX, 300, '계약 당시 멤버 14~17세', a);
  sideCard(t, Ln('nyt', 1).t0, 60, 380, 880, 440, '하이브 · 어도어', ['계약 당시 대표는 민희진'], '입장문 · 2026.11.06');
  sideCard(t, Ln('nyt', 2).t0, 980, 380, 880, 440, '민희진 측', ['계약서 작성 · 승인은 하이브'], '입장 · 2026.11');
});
sec('now', t => {
  readout(t, Ln('now', 1).t0, '2026.12.08', '어도어 공지 · 위버스', 60, 170);
  members(t, Ln('now', 1).t0 + .3, 260, 470, 110, ['해린', '혜인'], ['다니엘'], { 민지: '연기', 하니: '솔로 음악', 다니엘: '소송 중', 해린: '새 앨범', 혜인: '새 앨범' });
  chip(t, Ln('now', 1).t0 + .8, '2027 상반기 · 새 앨범', 260, 700, { size: 32 });
  chip(t, Ln('now', 2).t0 + 1, '4명이 함께할 가능성은 열어 둠', 260, 800, { size: 32 });
});
sec('react', t => {
  heading(t, S('react').t0, '엇갈린 전망', LX, 160, 52);
  sideCard(t, S('react').t0 + .1, 60, 230, 880, 520, '어도어', ['각자 역량을 쌓는 새 출발', '함께할 가능성 열어 둠'], '공식 입장 · 2026.12.08');
  sideCard(t, Ln('react', 1).t0, 980, 230, 880, 520, '평론가 전망', ['4명이 다시 모이긴 어렵다'], '코리아헤럴드 인용 · 2026.12.09');
});
sec('end', t => {
  const on = clipPanel(t);
  heading(t, S('end').t0, '2024.04 → 2026.12', LX, 200, 44);
  if (!on && t < clipStart('end')) docCard(t, S('end').t0 + .2, 700, 220, 1140, '법원의 판단', '2년 8개월', [['전속계약', '유효 · 2025.10.30 확정'], ['풋옵션 1심', '민 전 대표 승소 · 항소심 중'], ['독자 활동', '금지 · 2025.03.21 가처분']]);
  const a = inA(t, Ln('end', 1).t0); if (a > .01) { text('5', LX, 640, `600 200px ${MONO}`, C.sec, a); text('→', LX + 150, 620, `600 90px ${MONO}`, C.sec, a); text('2', LX + 300, 640, `600 200px ${MONO}`, C.acc, a); }
  if (!on) {
    const t2 = Ln('end', 2).t0;
    docCard(t, Math.max(clipEnd('end'), t2), 700, 220, 1140, '남은 재판', '2026.12 기준', [['다니엘 손해배상', '2027.01 변론 예정'], ['풋옵션', '항소심 진행 중'], ['주주 간 계약 해지 확인', '항소심 진행 중'], ['뉴진스', '? 명', 1]], { vx: 420 });
  }
});
// ———————— 자막 ————————
const FS = `700 36px ${KR}`, SUBS = [];
for (const c of CUES) {
  const words = c.text.split(' '), parts = []; let cur = '';
  for (const wd of words) { const nx = cur ? cur + ' ' + wd : wd; if (width(nx, FS) > 1500 && cur) { parts.push(cur); cur = wd; } else cur = nx; } parts.push(cur);
  const tot = parts.reduce((s, p) => s + p.length, 0); let tt = c.t0; for (const p of parts) { const d = (c.t1 - c.t0) * p.length / tot; SUBS.push({ text: p, t0: tt, t1: tt + d }); tt += d; }
}
function subtitles(t) {
  for (let j = 0; j < SUBS.length; j++) { const c = SUBS[j], nx = SUBS[j + 1]; const end = nx ? Math.min(Math.max(c.t1 + .3, c.t0 + 1.0), nx.t0) : c.t1 + .6;
    if (t < c.t0 || t >= end) continue; g.save(); g.shadowColor = 'rgba(0,0,0,.95)'; g.shadowBlur = 10; text(c.text, W / 2, 1000, FS, C.text, 1, 'center', false); g.restore(); }
}

// 소리 사건: 장면 요소가 들어올 때(종이·클릭), 강조선(연필), 장 전환(쿵)
for (const k of ORDER) ev(S(k).t0, 'cut');
for (const k of ['live', 'police', 'suit', 'nyt', 'react']) ev(S(k).t0 + .4, 'paper');
for (const k of ['hook', 'audit', 'presser', 'may', 'aug', 'hanni', 'presser2', 'court', 'ruling', 'put', 'nyt']) ev(S(k).t0, 'readout');

window.DUR = DUR;
window.render = t => { g.clearRect(0, 0, W, H); g.fillStyle = C.ground; g.fillRect(0, 0, W, H); TXT = [];
  let cur = SECTIONS[0]; for (const s of SECTIONS) if (t >= s.t0) cur = s; cur.fn(t); subtitles(t); };
window.TEXTS = t => { window.render(t); return TXT; };
window.EV = EV.sort((a, b) => a.t - b.t);
window.render(0);
window.READY = true;
