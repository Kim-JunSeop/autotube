// 조진웅과 두 번째 시그널의 1년 — Visual Investigation 스타일, 1920×1080, 30fps
// 어두운 조사 책상: 기사 발췌(재조판) · 날짜 판독값 · 주장/반박 카드 · 데이터 · 마지막 증거 지도. 인물 사진·드라마 장면 없음.
import { clamp, seg, eo, lerp, hash } from '/core/lib.js';

const W = 1920, H = 1080;
const C = { ground: '#0B0C0E', panel: '#141619', hair: '#2E3238', text: '#ECEAE4', sec: '#8B9097', tick: '#4A4F57', acc: '#FF4A2E', paper: '#E4E0D4', ink: '#1D1D1B' };
const KR = '"Noto Sans KR"', SERIF = '"Noto Serif KR"', MONO = '"IBM Plex Mono"';

const CUES = await (await fetch('out/cues.json')).json();
const SCRIPT = await (await fetch('script.json')).json();
const SCN = SCRIPT.scenes;
const SC = {}; for (const c of CUES) { (SC[c.scene] ||= { t0: c.t0, t1: c.t1, L: [] }); SC[c.scene].t1 = c.t1; SC[c.scene].L.push(c); }
const S = k => SC[k];
const Ln = (k, m) => SC[k].L[Math.min(m, SC[k].L.length - 1)];
const DUR = +(CUES[CUES.length - 1].t1 + 2.4).toFixed(3);
const clip = k => SCN[k].card;

const allText = CUES.map(c => c.text).join('') + JSON.stringify(SCN) + '기사발췌재조판보도인정부인조사보드시청자의판단증거지도무전과거현재대본작가시즌정지방영촬영후반작업완료적용불가테스트제작발표회없음비판기대새로합류부작최종회회차배우형사프로파일러잇는사람교화징벌주장반박법조문소년법조항닐슨코리아전국유료플랫폼일간스포츠보도→←·…✕✓■●○—“”‘’「」%.,:?!()0123456789';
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

// ———————— 장면 배치 ————————
const SECTIONS = [];
const sec = (k, fn) => SECTIONS.push({ t0: S(k).t0 - .05, fn });

// A. 콜드 오픈 (0–2)
sec(0, t => {
  readout(t, S(0).t0, '2026.12.07 22:00', 'tvN · 「두번째 시그널」 1회 방송', 60, 170);
  const d = clip(0); paper(t, Ln(0, 1).t0 - .2, 980, 120, 860, d, { hlT: Ln(0, 1).t0 + 1.2 });
  lower3(t, S(1).t0, '조진웅', '배우 · 2004 데뷔', 60, 470);
  const a = inA(t, Ln(1, 1).t0); if (a > .01) { text('〈시그널〉(2016) · 과거에서 무전을 보내는 형사 이재한 역', 88, 570, `500 30px ${KR}`, C.text, a); }
  radio(t, Ln(1, 1).t0, 120, 640, .62); wave(t, Ln(1, 1).t0 + .3, 260, 820, 620, 34, C.sec, 1.6, 2);
});
sec(2, t => {
  heading(t, S(2).t0, '과거에서 온 신호', 60, 200, 96);
  const y1 = 430, y2 = 640, x0 = 360, x1 = 1700;
  let a = inA(t, S(2).t0 + .3); text('드라마', 60, y1 + 10, `700 36px ${KR}`, C.sec, a); text('과거', x0 - 20, y1 - 60, `400 22px ${MONO}`, C.sec, a, 'right'); text('현재', x1 + 20, y1 - 60, `400 22px ${MONO}`, C.sec, a);
  wave(t, S(2).t0 + .3, x0, y1, x1 - x0, 50, C.sec, 1.8, 1);
  a = inA(t, Ln(2, 1).t0); text('현실', 60, y2 + 10, `700 36px ${KR}`, C.acc, a); text('2025.12.05 보도', x0 - 20, y2 - 70, `400 22px ${MONO}`, C.acc, a, 'left');
  text('2026.12.07 방송', x1, y2 - 70, `400 22px ${MONO}`, C.acc, a, 'right'); wave(t, Ln(2, 1).t0, x0, y2, x1 - x0, 60, C.acc, 1.8, 7);
  heading(t, Ln(2, 2).t0, '조진웅과 두 번째 시그널, 그 1년', 60, 860, 56);
});
// B. 정의로운 배우 (3–4)
sec(3, t => {
  heading(t, S(3).t0, '정의로운 배우', 60, 150, 56); tag(64, 200, '필모그래피 · 주요 출연작', inA(t, S(3).t0));
  const items = clip(3).items, X0 = 140, X1 = 1780, yr = s => +s.slice(0, 4), x = y => lerp(X0, X1, (y - 2004) / (2018 - 2004)), Y = 560;
  const a0 = inA(t, S(3).t0 + .2); line([[X0, Y], [X1, Y]], a0, C.hair, 2, eo(seg(t, S(3).t0 + .2, S(3).t0 + 1)));
  for (let yy = 2004; yy <= 2018; yy++) { const tx = x(yy); line([[tx, Y - 8], [tx, Y + 8]], a0 * .7, C.tick, 1.5); if (yy % 2 === 0) text(String(yy), tx, Y + 42, `400 20px ${MONO}`, C.tick, a0, 'center', false); }
  items.forEach((it, i) => {
    const ti = S(3).t0 + .6 + i * ((S(3).t1 - S(3).t0 - .6) / items.length), is16 = it.includes('시그널'), up = i % 2 === 0;
    const tx = x(yr(it)), name = it.slice(5), a = inA(t, ti); if (a <= .01) return;
    const hot = is16 && t > S(4).t0; line([[tx, Y], [tx, up ? Y - 110 : Y + 110]], a, hot ? C.acc : C.hair, hot ? 2.5 : 1.5);
    chip(t, ti, name, tx - width(name, `500 30px ${KR}`) / 2 - 20, up ? Y - 180 : Y + 110, { stroke: hot ? C.acc : C.hair, lw: hot ? 2.5 : 1, color: hot ? C.acc : C.text });
  });
  if (t > S(4).t0) { circle(x(2016), Y, 26, t, S(4).t0); lower3(t, S(4).t0 + .4, '형사 이재한', '〈시그널〉 tvN · 2016', 1120, 230); }
  const ra = inA(t, Ln(4, 1).t0); if (ra > .01) { text('맡은 역할', 60, 860, `400 22px ${MONO}`, C.sec, ra); ['독립군', '경찰', '형사'].forEach((s, i) => chip(t, Ln(4, 1).t0 + i * .25, s, 200 + i * 180, 820)); }
});
// C. 무전기 하나로 (5–7)
sec(5, t => {
  heading(t, S(5).t0, '무전기 하나로 시작된 이야기', 60, 150, 56);
  radio(t, S(5).t0 + .2, 870, 330, .78);
  const P = [180, 600], N = [1360, 600];
  const pa = inA(t, Ln(5, 1).t0); chip(t, Ln(5, 1).t0, '과거 · 형사', P[0], P[1] - 180, { size: 28, color: C.sec }); chip(t, Ln(5, 1).t0 + .3, '현재 · 프로파일러', N[0], N[1] - 180, { size: 28, color: C.sec });
  wave(t, Ln(5, 1).t0 + .5, 420, 520, 430, 26, C.acc, 1.0, 3, pa); wave(t, Ln(5, 1).t0 + .5, 1060, 520, 280, 26, C.acc, 1.0, 5, pa);
  lower3(t, S(6).t0, '조진웅', '이재한 · 과거', P[0], P[1] + 40); lower3(t, S(6).t0 + .5, '이제훈', '박해영 · 현재', N[0], N[1] + 40);
  lower3(t, S(6).t0 + 1.4, '김혜수', '차수현 · 두 시간을 잇는 사람', 780, 860);
  if (t > S(7).t0) { chip(t, S(7).t0, '대본 · 김은희 작가', 1340, 200, { size: 28 }); const a = inA(t, Ln(7, 1).t0); line([[1520, 290], [1520, 330]], a, C.hair, 1.5); chip(t, Ln(7, 1).t0, '10년 뒤 · 같은 배우들로 시즌 2', 1180, 330, { size: 28, stroke: C.acc, color: C.acc }); }
});
// D. 2025.12.05 (8)
sec(8, t => {
  readout(t, S(8).t0, '2025.12.05', '보도 · 디스패치 (경향신문 인용)', 60, 170);
  paper(t, S(8).t0 + .4, 60, 280, 820, clip(8), { hlT: Ln(8, 1).t0 + .4 });
  const X = 980; let a = inA(t, Ln(8, 1).t0); text('보도된 내용', X, 250, `700 40px ${KR}`, C.text, a); tag(X, 290, '의혹 · 보도 기준', a);
  const items = [[1, '고교 시절 중범죄로 소년보호처분'], [2, '차량 절도 · 무면허 운전'], [2, '성폭행 연루 의혹'], [3, '성인 이후 폭행 · 음주운전 전력']];
  items.forEach(([m, s], i) => { const ti = Ln(8, m).t0 + (i === 2 ? 1.1 : .2); chip(t, ti, s, X, 330 + i * 110, { size: 32, stroke: i === 2 ? C.acc : C.hair, dash: i === 2 ? [8, 6] : null }); });
});
// E. 소속사의 답 (9–10)
sec(9, t => {
  heading(t, S(9).t0, '소속사의 답', 60, 150, 56); tag(64, 200, '경향신문 · 2025.12.07', inA(t, S(9).t0));
  const cols = [['보도', '소년보호처분 의혹 · 범죄 연루 의혹', S(9).t0 + .3, C.sec], ['인정', '“미성년 시절 잘못한 행동이 있었던 것은 사실”', Ln(9, 1).t0, C.text], ['부인', '“성폭행 관련 행위와는 무관”', Ln(9, 2).t0, C.text]];
  cols.forEach(([h, s, ti, col], i) => {
    const x = 60 + i * 610, y = 260, w = 580, a = panel(t, ti, x, y, w, 330); if (!a) return;
    text(h, x + 30, y + 64, `700 44px ${KR}`, i === 0 ? C.sec : C.acc, a); if (i === 1) tick(x + w - 64, y + 34, a); if (i === 2) cross(x + w - 64, y + 34, a);
    wrap(s, `500 34px ${SERIF}`, w - 60).forEach((l, j) => text(l.s, x + 30, y + 140 + j * 52, `500 34px ${SERIF}`, col, a));
  });
  if (t > S(10).t0 - .05) { heading(t, S(10).t0, '본명 조원준', 60, 760, 84, C.acc); const a = inA(t, S(10).t0 + .4); text('예명 ‘조진웅’ = 아버지의 이름', 64, 830, `500 34px ${KR}`, C.text, a); }
});
// F. 하루 만의 은퇴 (11–12)
sec(11, t => {
  readout(t, S(11).t0, '2025.12.06', '보도 다음 날 · 조진웅 입장문', 60, 170);
  quoteCard(t, S(11).t0 + .4, clip(11).text, '입장문 · 경향신문 2025.12.07 보도', 60, 290, 1100, undefined, Ln(11, 1).t0 + .2);
  const a = inA(t, Ln(11, 1).t0 + .3); text('“배우의 길에 마침표”', 100, 640, `500 36px ${SERIF}`, C.sec, a);
  if (t > S(12).t0 - .05) {
    const a2 = inA(t, S(12).t0); text('21', 1300, 560, `600 260px ${MONO}`, C.acc, a2); text('년', 1660, 560, `700 80px ${KR}`, C.acc, a2);
    line([[1300, 650], [1820, 650]], a2, C.hair, 2); text('2004 데뷔', 1300, 690, `400 22px ${MONO}`, C.sec, a2); text('2025 은퇴', 1820, 690, `400 22px ${MONO}`, C.acc, a2, 'right'); flash(t, S(12).t0, 1290, 330, 540, 380);
  }
});
// G. 장발장 논쟁 (13–14), (15–16)
sec(13, t => {
  heading(t, S(13).t0, '장발장 논쟁', 60, 150, 56); tag(64, 200, '주장', inA(t, S(13).t0));
  paper(t, S(13).t0 + .3, 60, 240, 900, clip(13), { hlT: Ln(13, 2).t0 + .3 });
  const a = inA(t, Ln(13, 3).t0); if (a) { chip(t, Ln(13, 3).t0, '“30년 전 일을 파헤치는 게 알 권리?”', 60, 640, { size: 32, stroke: C.acc }); }
  if (t > S(14).t0 - .05) { tag(1060, 250, '법 조문 · 재조판', inA(t, S(14).t0)); quoteCard(t, S(14).t0 + .2, clip(14).text, clip(14).by, 1040, 270, 820, undefined, Ln(14, 1).t0 + .3); }
});
sec(15, t => {
  heading(t, S(15).t0, '반대쪽 목소리', 60, 150, 56); tag(64, 200, '반박', inA(t, S(15).t0));
  paper(t, S(15).t0 + .3, 60, 240, 900, clip(15), { hlT: Ln(15, 1).t0 + .3 });
  if (t > S(16).t0 - .05) {
    paper(t, S(16).t0, 1020, 240, 840, clip(16), { hlT: Ln(16, 1).t0 + .2, bs: 25, ts: 28 });
    const a = inA(t, Ln(16, 2).t0); if (a > .01) { text('교화', 1060, 800, `700 96px ${KR}`, C.text, a); text('vs', 1330, 790, `600 40px ${MONO}`, C.sec, a); text('징벌', 1460, 800, `700 96px ${KR}`, C.acc, a); flash(t, Ln(16, 2).t0, 1040, 690, 640, 140); }
  }
});
// H. 멈춰 선 시그널 (17–18)
sec(17, t => {
  readout(t, S(17).t0, '2025.12', '「두번째 시그널」 · tvN 개국 20주년 특별기획', 60, 170);
  const steps = [['촬영', 'done'], ['후반 작업', 'stop'], ['방영', 'stop']], y = 430;
  steps.forEach(([s, st], i) => {
    const ti = S(17).t0 + .4 + i * .35, x = 120 + i * 560, a = panel(t, ti, x, y, 420, 170); if (!a) return;
    text(s, x + 36, y + 100, `700 48px ${KR}`, C.text, a);
    if (st === 'done') tick(x + 340, y + 66, a);
    if (i < 2) line([[x + 420, y + 85], [x + 560, y + 85]], a, C.hair, 2);
  });
  const ta = inA(t, Ln(17, 1).t0 + .3); if (ta > .01) { rect(1010, y + 50, 26, 70, C.acc, null, ta); rect(1046, y + 50, 26, 70, C.acc, null, ta); text('논란 발생', 1010, y - 26, `400 22px ${MONO}`, C.acc, ta); }
  if (t > S(18).t0 - .05) { chip(t, S(18).t0 + .3, '방영 무기한 연기', 1240, 700, { size: 52, weight: 700, stroke: C.acc, color: C.acc, lw: 3 }); }
});
// I. AI로도 못 지운 얼굴 (19–20)
sec(19, t => {
  readout(t, S(19).t0, '2026.11.06', 'tvN 편성 발표 · 12월 7일 첫 방송', 60, 170);
  paper(t, S(19).t0 + .4, 60, 280, 880, clip(19), { hlT: Ln(19, 2).t0 + .2, bs: 25 });
  const bx = 1040; const b = [[Ln(19, 1).t0, 'AI 인물 교체 테스트'], [Ln(19, 2).t0, '연기 표현 · 서사 흐름에 한계'], [Ln(19, 2).t0 + 1.2, '최종 적용 안 함']];
  b.forEach(([ti, s], i) => { const y = 290 + i * 170; chip(t, ti, s, bx, y, { size: 36, stroke: i === 2 ? C.acc : C.hair, color: i === 2 ? C.acc : C.text }); if (i) line([[bx + 40, y - 60], [bx + 40, y]], inA(t, ti), C.hair, 2); });
  cross(bx + 470, 290 + 2 * 170 + 13, inA(t, Ln(19, 2).t0 + 1.4));
  if (t > S(20).t0 - .05) { rect(0, 0, W, H, C.ground, null, inA(t, S(20).t0) * .0); }
});
sec(20, t => {
  readout(t, S(20).t0, '2026.12.07', 'tvN 입장 · 일간스포츠 보도', 60, 170);
  quoteCard(t, S(20).t0 + .3, '출연자 개인에 대한 평가와 작품 자체의 가치, 그리고 이에 참여한 창작자들의 노력은 구분해 바라볼 필요가 있다', 'tvN 입장 · 일간스포츠 2026.12.07', 60, 290, 1500, undefined, Ln(20, 1).t0 + .3);
  const a = inA(t, S(20).t0 + .8); if (a > .01) text('“한 사람의 작품이 아니다”', 100, 760, `500 36px ${SERIF}`, C.sec, a);
});
// J. 포스터에서 빠진 얼굴 (21)
sec(21, t => {
  readout(t, S(21).t0, '2026.12.03', '캐릭터 포스터 공개 · 주간경향 보도', 60, 170);
  const names = ['김혜수', '이제훈', '안재홍', '조진웅'];
  names.forEach((n, i) => { const x = 100 + i * 440, y = 300, ti = Ln(21, 1).t0 + i * .3, miss = i === 3; const a = panel(t, ti, x, y, 360, 440, { dash: miss ? [10, 8] : null }); if (!a) return;
    text(miss ? '없음' : '포스터', x + 180, y + 220, `400 22px ${MONO}`, miss ? C.acc : C.tick, a, 'center', false); text(n, x + 180, y + 400, `700 40px ${KR}`, miss ? C.acc : C.text, a, 'center'); if (miss) cross(x + 163, y + 250, a, 34); });
  const a = inA(t, Ln(21, 2).t0); if (a) { chip(t, Ln(21, 2).t0, '제작발표회 · 열리지 않음', 100, 800, { size: 34, stroke: C.acc }); }
});
// K. 첫 방송 4.8% (22–23)
sec(22, t => {
  readout(t, S(22).t0, '2026.12.07', '1·2회 연속 방송', 60, 170);
  tag(64, 250, '닐슨코리아 · 전국 유료플랫폼 (일간스포츠 보도)', inA(t, S(22).t0));
  const items = clip(23).items, X = 640, Wb = 1100, maxV = 14;
  items.forEach(([n, v], i) => {
    const ti = i < 2 ? Ln(22, 1).t0 + i * .5 : i === 2 ? Ln(22, 2).t0 : S(23).t0; const a = inA(t, ti); if (a <= .01) return;
    const y = 330 + i * 130, p = eo(seg(t, ti, ti + .7)), hot = i < 2;
    text(n, X - 30, y + 52, `500 32px ${KR}`, hot ? C.text : C.sec, a, 'right');
    rect(X, y + 14, Wb * v / maxV * p, 56, hot ? C.acc : '#3A3F46', null, a);
    text(v.toFixed(1) + '%', X + Wb * v / maxV * p + 20, y + 56, `600 40px ${MONO}`, hot ? C.acc : C.text, a); flash(t, ti, X, y + 14, Wb * v / maxV, 56);
  });
  if (t > Ln(23, 1).t0) { const a = inA(t, Ln(23, 1).t0); const xh = X + Wb * 12.5 / maxV / 2; line([[xh, 300], [xh, 860]], a, C.acc, 2, eo(seg(t, Ln(23, 1).t0, Ln(23, 1).t0 + .6)), [10, 8]); text('시즌 1 최종회의 절반', xh + 14, 880, `500 30px ${KR}`, C.acc, a); }
});
// L. 엇갈린 반응 (24–26)
sec(24, t => {
  heading(t, S(24).t0, '엇갈린 반응', 60, 150, 56);
  let a = panel(t, S(24).t0 + .2, 60, 230, 880, 560); if (a) { text('비판', 100, 300, `700 44px ${KR}`, C.acc, a); }
  chip(t, Ln(24, 1).t0, '정의로운 형사 역할에 몰입하기 어렵다', 100, 350, { size: 32 }); tag(104, 450, '머니투데이 2026.12.08', inA(t, Ln(24, 1).t0));
  chip(t, Ln(24, 2).t0, '피해자들이 보기 힘들 것', 100, 490, { size: 32 }); tag(104, 590, '온라인 댓글 (보도 인용)', inA(t, Ln(24, 2).t0));
  a = panel(t, S(25).t0, 980, 230, 880, 560); if (a) { text('기대', 1020, 300, `700 44px ${KR}`, C.text, a); }
  chip(t, S(25).t0 + .2, '10년을 기다린 작품', 1020, 350, { size: 32 });
  chip(t, Ln(25, 1).t0, '김혜수 · 이제훈, 작품을 봐야', 1020, 470, { size: 32 }); tag(1024, 570, '시청자 반응 (보도 인용)', inA(t, Ln(25, 1).t0));
  if (t > S(26).t0 - .05) lower3(t, S(26).t0, '안재홍', '새로 합류 · 연기에 관심', 1020, 700);
});
// M. 다시 12월 7일 밤 (27–29)
sec(27, t => {
  readout(t, S(27).t0, '2026.12.07 → 12.28', '「두번째 시그널」 · 8부작', 60, 170);
  const X0 = 160, X1 = 1760, Y = 520; line([[X0, Y], [X1, Y]], inA(t, S(27).t0 + .2), C.hair, 2);
  for (let i = 0; i < 8; i++) { const x = lerp(X0, X1, i / 7), ti = S(27).t0 + .3 + i * .12, a = inA(t, ti); rect(x - 16, Y - 16, 32, 32, i === 7 ? C.acc : C.panel, i === 7 ? C.acc : C.hair, a, 1.5); text(`${i + 1}회`, x, Y + 60, `400 22px ${MONO}`, C.sec, a, 'center', false); }
  const a = inA(t, Ln(27, 1).t0); text('최종회 12.28', X1, Y - 40, `600 30px ${MONO}`, C.acc, a, 'right');
});
sec(28, t => {
  // 증거 지도: 지금까지의 증거를 한 장에 모은다
  const cx = 960, cy = 520, items = [
    [260, 250, '2025.12.05 보도'], [760, 210, '12.06 은퇴'], [1260, 230, '장발장 논쟁'], [1660, 330, '방영 연기'],
    [1600, 730, '11.06 AI 교체 불가'], [1080, 820, '포스터 제외'], [520, 800, '첫 회 4.8%'], [190, 600, '엇갈린 반응']];
  items.forEach(([x, y, s], i) => { const ti = S(28).t0 + i * .22, a = inA(t, ti); if (a <= .01) return; const w = width(s, `500 28px ${KR}`) + 40; chip(t, ti, s, x - w / 2, y - 29, { size: 28 }); line([[x, y], [cx, cy]], a * .9, C.acc, 1.6, eo(seg(t, ti + .2, ti + .8))); });
  const a = inA(t, Ln(28, 1).t0); if (a > .01) { rect(cx - 210, cy - 60, 420, 120, C.ground, C.acc, a, 3); text('바뀌지 않는 과거', cx, cy + 14, `700 40px ${KR}`, C.acc, a, 'center'); }
  const b = inA(t, Ln(28, 2).t0); if (b > .01) { rect(cx - 210, cy - 60, 420, 120, C.ground, C.acc, b, 3); text('시청자의 판단', cx, cy + 14, `700 44px ${KR}`, C.text, b, 'center'); flash(t, Ln(28, 2).t0, cx - 210, cy - 60, 420, 120); }
});
sec(29, t => {
  text('결론', 60, 250, `700 40px ${KR}`, C.acc, inA(t, S(29).t0));
  heading(t, Ln(29, 1).t0, '과거에서 온 신호로 시작하는 드라마,', 60, 420, 72);
  heading(t, Ln(29, 2).t0, '이번엔 주인공의 과거가', 60, 560, 72);
  heading(t, Ln(29, 2).t0 + 1.0, '먼저 신호를 보냈습니다.', 60, 680, 72, C.acc);
  wave(t, Ln(29, 2).t0 + 1.4, 60, 820, 1700, 30, C.acc, 2.0, 11);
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
for (let k = 0; k < SCN.length; k++) if (SC[k]) { ev(S(k).t0, SCN[k].chapter ? 'cut' : 'click'); }
for (const k of [0, 8, 13, 15, 16, 19]) ev(S(k).t0 + .4, 'paper');
for (const k of [8, 11, 17, 19, 20, 21, 22, 27]) ev(S(k).t0, 'readout');

window.DUR = DUR;
window.render = t => { g.clearRect(0, 0, W, H); g.fillStyle = C.ground; g.fillRect(0, 0, W, H); TXT = [];
  let cur = SECTIONS[0]; for (const s of SECTIONS) if (t >= s.t0) cur = s; cur.fn(t); subtitles(t); };
window.TEXTS = t => { window.render(t); return TXT; };
window.EV = EV.sort((a, b) => a.t - b.t);
window.render(0);
window.READY = true;
