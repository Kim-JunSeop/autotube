// 조진웅과 두 번째 시그널의 1년 — Visual Investigation 스타일, 1920×1080, 30fps
// 어두운 조사 책상: 기사 발췌(재조판) · 날짜 판독값 · 주장/반박 카드 · 데이터 · 마지막 증거 지도. 인물 사진·드라마 장면 없음.
import { clamp, seg, eo, lerp, hash } from '/core/lib.js';

const W = 1080, H = 1920;
const C = { ground: '#0B0C0E', panel: '#141619', hair: '#2E3238', text: '#ECEAE4', sec: '#8B9097', tick: '#4A4F57', acc: '#FF4A2E', paper: '#E4E0D4', ink: '#1D1D1B' };
const KR = '"Noto Sans KR"', SERIF = '"Noto Serif KR"', MONO = '"IBM Plex Mono"';

const CUES = await (await fetch('out/cues.json')).json();
const OLD = (await (await fetch('old_script.json')).json()).scenes;   // 기사 발췌 데이터
const CLIPS = await (await fetch('out/clips.json')).json();            // 드라마 장면 구간 (영상 합성은 ffmpeg)
const SC = {}; for (const c of CUES) { (SC[c.g] ||= { t0: c.t0, t1: c.t1, L: [] }); SC[c.g].t1 = c.t1; SC[c.g].L.push(c); }
const S = k => SC[k];
const Ln = (k, m) => SC[k].L[Math.min(m, SC[k].L.length - 1)];
const DUR = +(CUES[CUES.length - 1].t1 + 2.4).toFixed(3);
const clip = k => OLD[k].card;
const SCN = Object.keys(SC).map(k => ({ id: k }));

const allText = CUES.map(c => c.text).join('') + JSON.stringify(OLD) + '기사발췌재조판보도인정부인조사보드시청자의판단증거지도무전과거현재대본작가시즌정지방영촬영후반작업완료적용불가테스트제작발표회없음비판기대새로합류부작최종회회차배우형사프로파일러잇는사람교화징벌주장반박법조문소년법조항닐슨코리아전국유료플랫폼일간스포츠보도→←·…✕✓■●○—“”‘’「」%.,:?!()0123456789';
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
// 무전 파형 (schematic)
function wave(t, t0, x, y, w, amp, color, dur = 1.2, seed = 1, a0 = 1) {
  const p = seg(t, t0, t0 + dur); if (p <= 0) return; g.globalAlpha = a0; g.strokeStyle = color; g.lineWidth = 2; g.beginPath();
  const n = Math.floor(240 * p); for (let i = 0; i <= n; i++) { const u = i / 240, xx = x + u * w; const env = Math.sin(Math.PI * u) ** .6; const yy = y + amp * env * (Math.sin(u * 60 + seed + t * 4) * .6 + (hash(i * 3.1 + seed + Math.floor(t * 12)) - .5) * .8); i ? g.lineTo(xx, yy) : g.moveTo(xx, yy); }
  g.stroke(); g.globalAlpha = 1;
}
// 일반 무전기 선화 (schematic, 특정 소품 아님)
function radio(t, t0, x, y, s = 1, until) {
  const a = inA(t, t0, until); if (a <= .01) return; g.globalAlpha = a; g.strokeStyle = C.text; g.lineWidth = 2.2;
  g.beginPath(); g.roundRect(x, y + 90 * s, 150 * s, 300 * s, 18 * s); g.stroke();
  g.beginPath(); g.moveTo(x + 30 * s, y + 90 * s); g.lineTo(x + 30 * s, y); g.stroke();
  g.beginPath(); g.roundRect(x + 22 * s, y - 6 * s, 16 * s, 24 * s, 4 * s); g.stroke();
  for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(x + 30 * s, y + (130 + i * 16) * s); g.lineTo(x + 120 * s, y + (130 + i * 16) * s); g.stroke(); }
  g.beginPath(); g.roundRect(x + 30 * s, y + 260 * s, 90 * s, 50 * s, 6 * s); g.stroke();
  g.beginPath(); g.arc(x + 110 * s, y + 105 * s, 8 * s, 0, 7); g.stroke();
  g.globalAlpha = 1; const blink = Math.floor(t * 2) % 2 === 0 ? 1 : .25; rect(x + 108 * s, y + 340 * s, 14 * s, 14 * s, C.acc, null, a * blink);
  text('무전기 · schematic', x, y + 430 * s, `400 18px ${MONO}`, C.tick, a, 'left', false); flash(t, t0, x - 10, y - 10, 170 * s, 420 * s);
}


// ———————— 쇼츠 배치 (1080×1920) ————————
const SECTIONS = [];
const ORDER = CUES.reduce((a, c) => (a.includes(c.g) ? a : [...a, c.g]), []);
const sec = (k, fn) => SECTIONS.push({ t0: S(k).t0 - .05, fn });
const P = { x: 40, y: 560, w: 1000, h: 562 };
const MX = 70;
function top(t) { text('조진웅 · 두 번째 시그널', W / 2, 250, `500 30px ${MONO}`, C.sec, 1, 'center', false); }
sec('hook', t => {
  top(t);
  const a = inA(t, S('hook').t0 + .1); if (a > .01) { text('“거기도 그럽니까?”', W / 2, 470, `500 76px ${SERIF}`, C.text, a, 'center'); }
  const pa = inA(t, S('hook').t0); rect(P.x - 1, P.y - 1, P.w + 2, P.h + 2, '#000', C.hair, pa); tag(P.x, P.y - 14, 'tvN 〈시그널〉(2016) · 장면 인용 · 원음 없음', pa);
  lower3(t, Ln('hook', 1).t0, '이재한', '〈시그널〉 속 형사', MX, 1230);
  lower3(t, Ln('hook', 2).t0, '조진웅', '배우 · 이재한 역', MX, 1340);
});
sec('news', t => {
  top(t);
  readout(t, S('news').t0, '2025.12.05', '보도 · 경향신문', MX, 520);
  chip(t, S('news').t0 + .5, '고교 시절 소년보호처분 보도', MX, 620, { size: 40 });
  tag(MX, 760, '소속사: 미성년 시절 잘못 인정 · 성폭행 관련은 부인', inA(t, S('news').t0 + 1.2));
  readout(t, Ln('news', 1).t0, '2025.12.06', '조진웅 입장문', MX, 920);
  chip(t, Ln('news', 1).t0 + .4, '은퇴 선언 · 데뷔 21년', MX, 1020, { size: 44, weight: 700, stroke: C.acc, color: C.acc, lw: 3 });
});
sec('air', t => {
  top(t);
  readout(t, S('air').t0, '2026.12.07', 'tvN · 「두번째 시그널」 1회', MX, 520);
  chip(t, Ln('air', 1).t0, '편집 없이 방송', MX, 600, { size: 44, weight: 700 });
  const items = [['두번째 시그널 1회', 4.8, true], ['시그널 최종회 (2016)', 12.5, false]], X = MX, Wb = 900, maxV = 13;
  const t0 = Ln('air', 2).t0; tag(MX, 800, '닐슨코리아 · 전국 유료플랫폼', inA(t, t0));
  items.forEach(([n, v, hot], i) => { const ti = t0 + i * .7, a = inA(t, ti); if (a <= .01) return; const y = 850 + i * 170, p = eo(seg(t, ti, ti + .7));
    text(n, X, y + 30, `500 34px ${KR}`, hot ? C.text : C.sec, a); rect(X, y + 50, Wb * v / maxV * p, 64, hot ? C.acc : '#3A3F46', null, a);
    text(v.toFixed(1) + '%', X + Wb * v / maxV * p + (v > 10 ? -150 : 18), y + 98, `600 44px ${MONO}`, hot ? C.acc : C.text, a); });
});
sec('react', t => {
  top(t); heading(t, S('react').t0, '지금의 반응', MX, 520, 64);
  let a = panel(t, S('react').t0 + .2, MX, 600, 940, 210); if (a) { text('작품은 작품으로', MX + 40, 690, `700 52px ${KR}`, C.text, a); text('봐야 한다', MX + 40, 760, `700 52px ${KR}`, C.text, a); }
  a = panel(t, Ln('react', 1).t0, MX, 850, 940, 210); if (a) { text('몰입하기', MX + 40, 940, `700 52px ${KR}`, C.text, a); text('어렵다', MX + 40, 1010, `700 52px ${KR}`, C.text, a); }
  tag(MX, 1110, '보도·시청자 반응 인용', inA(t, Ln('react', 1).t0));
});
sec('ask', t => {
  top(t);
  heading(t, S('ask').t0, '여러분은', MX, 820, 96, C.acc); heading(t, S('ask').t0 + .2, '어떻게', MX, 940, 96, C.acc); heading(t, S('ask').t0 + .4, '생각하시나요?', MX, 1060, 96, C.acc);
  wave(t, S('ask').t0 + .6, MX, 1180, 940, 24, C.acc, 1.4, 11);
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
ev(S('news').t0, 'readout'); ev(Ln('news', 1).t0, 'readout'); ev(S('air').t0, 'readout');
window.DUR = DUR;
window.render = t => { g.clearRect(0, 0, W, H); g.fillStyle = C.ground; g.fillRect(0, 0, W, H); TXT = [];
  let cur = SECTIONS[0]; for (const s of SECTIONS) if (t >= s.t0) cur = s; cur.fn(t); subtitles(t); };
window.TEXTS = t => { window.render(t); return TXT; };
window.EV = EV.sort((a, b) => a.t - b.t);
window.render(0);
window.READY = true;
