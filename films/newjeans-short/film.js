// 뉴진스 쇼츠 — Visual Investigation 스타일, 1080×1920
// 날짜 판독값 · 양측 카드(같은 크기·같은 색) · 실제 장면 패널(ffmpeg 합성)
import { clamp, seg, eo, lerp, hash } from '/core/lib.js';

const W = 1080, H = 1920;
const C = { ground: '#0B0C0E', panel: '#141619', hair: '#2E3238', text: '#ECEAE4', sec: '#8B9097', tick: '#4A4F57', acc: '#FF4A2E', paper: '#E4E0D4', ink: '#1D1D1B' };
const KR = '"Noto Sans KR"', SERIF = '"Noto Serif KR"', MONO = '"IBM Plex Mono"';

const CUES = await (await fetch('out/cues.json')).json();
const CLIPS = (await (await fetch('out/clips.json')).json()).clips;
const SC = {}; for (const c of CUES) { (SC[c.g] ||= { t0: c.t0, t1: c.t1, L: [] }); SC[c.g].t1 = c.t1; SC[c.g].L.push(c); }
const S = k => SC[k];
const Ln = (k, m) => SC[k].L[Math.min(m, SC[k].L.length - 1)];
const DUR = +(CUES[CUES.length - 1].t1 + 2.4).toFixed(3);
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

// ———————— 쇼츠 배치 (1080×1920) ————————
const SECTIONS = [];
const ORDER = CUES.reduce((a, c) => (a.includes(c.g) ? a : [...a, c.g]), []);
const sec = (k, fn) => SECTIONS.push({ t0: S(k).t0 - .05, fn });
const P = { x: 40, y: 560, w: 1000, h: 562 };
const MX = 70;
const activeClip = t => CLIPS.find(c => t >= c.t0 - .05 && t < c.t0 + c.dur);
function clipPanel(t) { const c = activeClip(t); if (!c) return false; rect(P.x - 1, P.y - 1, P.w + 2, P.h + 2, '#000', C.hair, 1); tag(P.x, P.y - 14, c.label + ' · 원음 없음', 1); return true; }
function top(t) { text('뉴진스 · 민희진 · 하이브', W / 2, 250, `500 30px ${MONO}`, C.sec, 1, 'center', false); }
const MEM = ['민지', '하니', '다니엘', '해린', '혜인'];
function members(t, t0, y, hot = [], dim = [], sub = {}) {
  const a = inA(t, t0); if (a <= .01) return; const r = 82;
  MEM.forEach((m, i) => { const cx = 120 + i * 210, on = hot.includes(m), off = dim.includes(m);
    g.globalAlpha = a * (off ? .35 : 1); g.strokeStyle = on ? C.acc : C.text; g.lineWidth = on ? 4 : 2; g.beginPath(); g.arc(cx, y, r, 0, 7); g.stroke(); g.globalAlpha = 1;
    text(m, cx, y + 12, `700 36px ${KR}`, on ? C.acc : C.text, a * (off ? .35 : 1), 'center');
    if (sub[m]) text(sub[m], cx, y + r + 50, `500 30px ${KR}`, on ? C.acc : C.sec, a, 'center'); });
  flash(t, t0, 30, y - r, 1020, r * 2);
}
function sideCard(t, t0, x, y, w, h, who, lines) {
  const a = panel(t, t0, x, y, w, h); if (!a) return;
  text(who, x + 40, y + 70, `700 44px ${KR}`, C.text, a); rect(x + 40, y + 94, 60, 4, C.sec, null, a);
  let yy = y + 170; for (const s of lines) for (const l of wrap(s, `500 44px ${SERIF}`, w - 80)) { text(l.s, x + 40, yy, `500 44px ${SERIF}`, C.text, a); yy += 62; }
}
sec('hook', t => {
  top(t);
  readout(t, S('hook').t0, '2026.12.08', '어도어 공지', MX, 520);
  const h1 = Ln('hook', 1).t0;
  members(t, S('hook').t0 + .4, 820, t >= h1 ? ['해린', '혜인'] : [], t >= h1 ? ['민지', '하니', '다니엘'] : []);
  const a = inA(t, h1 + .3); if (a > .01) { text('5', MX + 200, 1240, `600 220px ${MONO}`, C.sec, a); text('→', MX + 380, 1210, `600 100px ${MONO}`, C.sec, a); text('2', MX + 560, 1240, `600 220px ${MONO}`, C.acc, a); flash(t, h1 + .3, MX + 180, 1060, 560, 200); }
});
sec('now', t => {
  top(t);
  members(t, S('now').t0, 700, ['해린', '혜인'], [], { 민지: '연기', 하니: '솔로', 해린: '새 앨범', 혜인: '새 앨범' });
  const b = Ln('now', 1).t0;
  const a = inA(t, b); if (a > .01) { text('다니엘', MX, 1020, `700 56px ${KR}`, C.text, a); text('2025.12.29 계약 해지 통보', MX, 1090, `600 34px ${MONO}`, C.acc, a); text('어도어 손해배상 청구 · 331억 원 · 재판 중', MX, 1150, `500 32px ${KR}`, C.sec, a); flash(t, b, MX, 960, 900, 220); }
});
sec('why', t => {
  top(t);
  const on = clipPanel(t);
  readout(t, S('why').t0, '2024.04', '하이브 vs 민희진 대표', MX, 440);
  const b = Ln('why', 1).t0;
  const a = inA(t, b + .2); if (a > .01) { text('2024.11.28  멤버들 · 계약 해지 선언', MX, 1240, `600 34px ${MONO}`, C.text, a); }
  const c = inA(t, b + 2.2); if (c > .01) { text('2025.10.30  법원 · 계약 유효', MX, 1310, `600 34px ${MONO}`, C.acc, c); flash(t, b + 2.2, MX, 1270, 700, 60); }
});
sec('react', t => {
  top(t);
  sideCard(t, S('react').t0, MX, 560, 940, 300, '어도어', ['다시 함께할 가능성 열어 둠']);
  sideCard(t, Ln('react', 1).t0, MX, 900, 940, 300, '평론가 전망', ['다시 모이긴 어렵다']);
});
sec('ask', t => {
  top(t);
  const a = inA(t, S('ask').t0); if (a > .01) { text('5', MX + 200, 900, `600 260px ${MONO}`, C.sec, a); text('→', MX + 400, 870, `600 110px ${MONO}`, C.sec, a); text('2', MX + 600, 900, `600 260px ${MONO}`, C.acc, a); }
  const b = inA(t, Ln('ask', 1).t0 + .4); if (b > .01) { text('남은 재판 뒤엔', MX, 1120, `700 64px ${KR}`, C.text, b); text('?', MX + 470, 1130, `600 90px ${MONO}`, C.acc, b); flash(t, Ln('ask', 1).t0 + .4, MX, 1040, 600, 110); }
});
// 자막
const FS = `700 46px ${KR}`, SUBS = [];
for (const c of CUES) {
  const words = c.text.split(' '), parts = []; let cur = '';
  for (const wd of words) { const nx = cur ? cur + ' ' + wd : wd; if (width(nx, FS) > 940 && cur) { parts.push(cur); cur = wd; } else cur = nx; } parts.push(cur);
  const tot = parts.reduce((s, p) => s + p.length, 0); let tt = c.t0; for (const p of parts) { const d = (c.t1 - c.t0) * p.length / tot; SUBS.push({ text: p, t0: tt, t1: tt + d }); tt += d; }
}
function subtitles(t) {
  for (let j = 0; j < SUBS.length; j++) { const c = SUBS[j], nx = SUBS[j + 1]; const end = nx ? Math.min(Math.max(c.t1 + .3, c.t0 + 1.0), nx.t0) : c.t1 + .6;
    if (t < c.t0 || t >= end) continue; g.save(); g.shadowColor = 'rgba(0,0,0,.95)'; g.shadowBlur = 12; text(c.text, W / 2, 1520, FS, C.text, 1, 'center', false); g.restore(); }
}
for (const k of ORDER) ev(S(k).t0, 'cut');
ev(S('hook').t0, 'readout'); ev(S('why').t0, 'readout');
window.DUR = DUR;
window.render = t => { g.clearRect(0, 0, W, H); g.fillStyle = C.ground; g.fillRect(0, 0, W, H); TXT = [];
  let cur = SECTIONS[0]; for (const s of SECTIONS) if (t >= s.t0) cur = s; cur.fn(t); subtitles(t); };
window.TEXTS = t => { window.render(t); return TXT; };
window.EV = EV.sort((a, b) => a.t - b.t);
window.render(0);
window.READY = true;
