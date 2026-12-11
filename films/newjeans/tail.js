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
