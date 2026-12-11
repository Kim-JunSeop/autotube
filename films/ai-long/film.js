// AI가 쓰는 전기와 물 — Data Physicalization 롱폼, 1920×1080
// 긴 작업대 위 받침대 4개(S1 질문 1개 · S2 세계 데이터센터 전기 · S3 질문 1개의 물 · S4 구글의 물)를 한 번의 테이크로 지나간다
import * as THREE from 'three';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { clamp, seg, eo, lerp, hash, track } from '/core/lib.js';

const W = 1920, H = 1080;
const Q = new URLSearchParams(location.search);
const INK = '#1c1d20', INK2 = 'rgba(28,29,32,.62)', ACC = '#d4521c', BGC = '#c4beb4';
const KR = '"Noto Sans KR"', NUM = 'Inter', MONO = '"IBM Plex Mono"';

// ———————— 대사 타이밍 ————————
let CUES = null;
try { const r = await fetch('out/cues.json'); if (r.ok) CUES = await r.json(); } catch (e) {}
if (!CUES) { const r = await fetch('lines.json'); const LINES = await r.json(); let t = .4; CUES = LINES.map((text, i) => { const d = .9 + text.length * .085, c = { i, text, t0: t, t1: t + d }; t += d + .35; return c; }); }
const L = i => CUES[i];
const DUR = +(L(CUES.length - 1).t1 + 2.2).toFixed(3);

// ———————— 세트 ————————
const S1 = { x: 0, z: 0, w: 1.2, d: .7, h: .06 };
const S2 = { x: 3.4, z: 0, w: 3.0, d: 1.4, h: .1 };
const S3 = { x: 7.0, z: 0, w: 1.5, d: .8, h: .06 };
const S4 = { x: 10.4, z: 0, w: 2.7, d: 1.45, h: .1 };
const COIN = { x: -.17, z: .06, r: .055, h: .008 }, DROP = { x: .17, z: .06, r: .055, h: .008 };
const PUCK = { x: 10.4, z: .45, r: .34, h: .05 };
const ST = {
  e24: { base: S2, x: 2.55, z: -.12, size: .5, th: .012, n: 83, mat: 'alu' },
  e25: { base: S2, x: 3.4, z: -.12, size: .5, th: .012, n: 97, mat: 'alu' },
  e30: { base: S2, x: 4.25, z: -.12, size: .5, th: .012, n: 190, mat: 'frost' },
  oa: { base: S3, x: 6.62, z: 0, size: .32, th: .02, n: 2, mat: 'frost' },
  re: { base: S3, x: 7.38, z: 0, size: .32, th: .02, n: 50, mat: 'teal' },
  g24: { base: S4, x: 9.68, z: -.05, size: .62, th: .026, n: 81, mat: 'frost' },
  g25: { base: S4, x: 11.12, z: -.05, size: .62, th: .026, n: 109, mat: 'teal' },
};
for (const k in ST) ST[k].y0 = ST[k].base.h;
const SLIVER = { x: 3.4, z: .5, size: .5, th: .012 * .8 };

// ———————— 쌓는 일정 ————————
const T = {
  coin: L(0).t0 + .45, drop: L(0).t0 + 1.0,
  e24: [L(8).t0 + .3, L(8).t0 + 2.1],
  e25c: [L(10).t0 + .05, L(10).t0 + .9], e25f: L(10).t0 + 1.25, eStep: .1,
  e30: [L(12).t0 + .35, Math.max(L(12).t1, L(12).t0 + 2.8)],
  sliver: L(15).t0 + 1.3,
  re: [L(22).t0 + .6, Math.max(L(22).t1 - .2, L(22).t0 + 2.6)],
  oa: L(23).t0 + .3,
  g24: [L(31).t0 + .3, L(31).t0 + 2.0],
  g25c: [L(32).t0 + .05, L(32).t0 + .95], g25f: L(32).t0 + 1.35, gStep: .07,
  puck: L(45).t0 + .8,
};
T.e25End = T.e25f + 13 * T.eStep + .38; T.g25End = T.g25f + 27 * T.gStep + .38;
const PIECES = [], EVENTS = [];
const cascade = (key, t0, t1, n0 = 0, n1 = ST[key].n) => { for (let k = n0; k < n1; k++) { const land = t0 + (t1 - t0) * Math.pow((k - n0 + 1) / (n1 - n0), .85); PIECES.push({ key, k, land, t0: land - .12, mode: 'c' }); } };
const feed = (key, t0, step, n0, n1) => { for (let k = n0; k < n1; k++) { const s = t0 + (k - n0) * step; PIECES.push({ key, k, t0: s, land: s + .38, mode: 'd' }); } };
cascade('e24', ...T.e24); cascade('e25', ...T.e25c, 0, 83); feed('e25', T.e25f, T.eStep, 83, 97); cascade('e30', ...T.e30);
cascade('re', ...T.re); feed('oa', T.oa, .28, 0, 2);
cascade('g24', ...T.g24); cascade('g25', ...T.g25c, 0, 81); feed('g25', T.g25f, T.gStep, 81, 109);
const KEYID = { e24: 0, e25: 300, e30: 600, oa: 900, re: 1000, g24: 1100, g25: 1300 };
for (const p of PIECES) {
  const s = p.s = ST[p.key]; p.brass = (p.k + 1) % 10 === 0;
  const id = p.k + KEYID[p.key];
  p.jx = (hash(id * 1.31) - .5) * .006; p.jz = (hash(id * 2.17) - .5) * .006; p.ja = (hash(id * 3.7) - .5) * .03; p.shade = .92 + hash(id * 5.3) * .1;
  EVENTS.push({ t: +p.land.toFixed(3), type: p.brass ? 'brass' : s.mat, big: s.base === S4 || s.base === S2, feed: p.mode === 'd' });
}
const landed = (key, t) => { let c = 0; for (const p of PIECES) if (p.key === key && p.land <= t) c++; return c; };
const topOf = (key, t) => ST[key].y0 + landed(key, t) * ST[key].th;

// ———————— 렌더러 ————————
const allText = CUES.map(c => c.text).join('') + '질문하나전기물한회사맞바꾸기어디서결론판장놋쇠블록억갤런톤올림픽수영장개가구하루최대냉각절약잔디미만민물소비되채움전망세계데이터센터전용배일본년검색바꿔도얼마나모이고쓰이느냐오픈발표기준연구계산범위방법비공개발전소포함자료구글환경보고서조지아대블로그국제에너지기구샘올트먼리외리버사이드·=~()+%?.,';
for (const f of [`500 44px ${KR}`, `700 64px ${KR}`]) await document.fonts.load(f, allText);
await Promise.all([`200 150px ${NUM}`, `300 60px ${NUM}`, `400 24px ${MONO}`, `500 26px ${MONO}`].map(f => document.fonts.load(f, '0123456789.,%+−-~TWhmLgal')));
await document.fonts.ready;

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.06;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById('stage').appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(BGC); scene.fog = new THREE.Fog(new THREE.Color(BGC), 18, 42);
const camera = new THREE.PerspectiveCamera(30, W / H, .03, 80);

const hdr = await new RGBELoader().loadAsync('/core/assets/polyhaven/photo_studio_loft_hall_2k.hdr');
hdr.mapping = THREE.EquirectangularReflectionMapping;
scene.environment = hdr; scene.environmentIntensity = .75; scene.environmentRotation = new THREE.Euler(0, 1.2, 0);
const key = new THREE.DirectionalLight('#fff1dc', 3.0); key.position.set(-.8, 4.4, 3.4); key.castShadow = true;
key.shadow.mapSize.set(4096, 2048);
Object.assign(key.shadow.camera, { left: -7.6, right: 7.6, top: 4.2, bottom: -3.2, near: .5, far: 22 });
key.shadow.bias = -.00015; key.shadow.normalBias = .004; key.shadow.radius = 3;
key.target.position.set(5.2, .5, -.3); key.position.set(5.2 - 5.6, 4.4, 3.4);
const rim = new THREE.DirectionalLight('#b9d2ff', 2.0); rim.position.set(12, 3, -5);
const rim2 = new THREE.DirectionalLight('#c6dbff', 1.0); rim2.position.set(9, 2.4, 6);
const topL = new THREE.DirectionalLight('#eef2f8', .45); topL.position.set(5, 8, 3);
scene.add(key, key.target, rim, rim2, topL);

const TL = new THREE.TextureLoader();
const tex = async (u, srgb, rx, ry) => { const t = await TL.loadAsync(u); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.repeat.set(rx, ry); if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const [wD, wN, wR] = await Promise.all([tex('/core/assets/polyhaven/walnut_diff.jpg', true, 1.4, .8), tex('/core/assets/polyhaven/walnut_nor.jpg', false, 1.4, .8), tex('/core/assets/polyhaven/walnut_rough.jpg', false, 1.4, .8)]);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.MeshStandardMaterial({ color: '#bfb8ad', roughness: .95 }));
floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);

function inlay(base, draw, color) {
  const C = 2048, c = document.createElement('canvas'); c.width = C; c.height = Math.round(C * base.d / base.w);
  const x = c.getContext('2d'); x.strokeStyle = x.fillStyle = '#fff';
  const px = (wx, wz) => [(wx - base.x + base.w / 2) / base.w * c.width, (wz - base.z + base.d / 2) / base.d * c.height];
  draw(x, px, c.width / base.w);
  const t = new THREE.CanvasTexture(c); t.anisotropy = 8;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(base.w, base.d), new THREE.MeshStandardMaterial({ color, alphaMap: t, transparent: true, roughness: .55, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(base.x, base.h + .0005, base.z); m.receiveShadow = true; scene.add(m);
}
const slab = (base, mat) => { const m = new THREE.Mesh(new THREE.BoxGeometry(base.w, base.h, base.d), mat); m.position.set(base.x, base.h / 2, base.z); m.castShadow = m.receiveShadow = true; scene.add(m); };
const stone = new THREE.MeshStandardMaterial({ color: '#4a4c4f', roughness: .62 });
const walnut = new THREE.MeshStandardMaterial({ map: wD, normalMap: wN, roughnessMap: wR, roughness: 1, color: '#a88d78', normalScale: new THREE.Vector2(.6, .6) });
slab(S1, stone); slab(S2, walnut); slab(S3, stone); slab(S4, walnut);
const sq = (x, px, s, half, dash) => { const [a0, b0] = px(s.x - half, s.z - half), [a1, b1] = px(s.x + half, s.z + half); x.setLineDash(dash || []); x.strokeRect(a0, b0, a1 - a0, b1 - b0); x.setLineDash([]); };
const frame = (x, px, b, m, lw) => { x.lineWidth = lw; const [c0, d0] = px(b.x - b.w / 2 + m, b.z - b.d / 2 + m), [c1, d1] = px(b.x + b.w / 2 - m, b.z + b.d / 2 - m); x.strokeRect(c0, d0, c1 - c0, d1 - d0); };
const lab = (x, px, u, s, wx, wz, size, align = 'center') => { x.font = `500 ${Math.round(size * u)}px ${MONO}`; x.textAlign = align; x.textBaseline = 'middle'; const [a, b] = px(wx, wz); x.fillText(s, a, b); };
inlay(S1, (x, px, u) => { frame(x, px, S1, .03, 2); lab(x, px, u, '1 QUERY', S1.x, S1.z + .27, .045); lab(x, px, u, 'Wh', COIN.x, COIN.z - .15, .035); lab(x, px, u, 'mL', DROP.x, DROP.z - .15, .035); }, '#d9dcdc');
inlay(S2, (x, px, u) => {
  frame(x, px, S2, .05, 3); x.lineWidth = 4;
  for (const k of ['e24', 'e25']) sq(x, px, ST[k], .29); sq(x, px, ST.e30, .29, [18, 12]); sq(x, px, SLIVER, .29, [6, 10]);
  lab(x, px, u, '2024', ST.e24.x, ST.e24.z + .42, .07); lab(x, px, u, '2025', ST.e25.x, ST.e25.z + .42, .07); lab(x, px, u, '2030 (IEA)', ST.e30.x, ST.e30.z + .42, .06);
  lab(x, px, u, '1 PLATE = 5 TWh', S2.x - S2.w / 2 + .12, S2.z - .6, .045, 'left');
}, '#efe4cf');
inlay(S3, (x, px, u) => { frame(x, px, S3, .03, 2); x.lineWidth = 3; sq(x, px, ST.oa, .19, [14, 10]); sq(x, px, ST.re, .19); lab(x, px, u, 'OPENAI · 50Q', ST.oa.x, S3.z + .3, .05); lab(x, px, u, 'UCR 2023 · 50Q', ST.re.x, S3.z + .3, .05); lab(x, px, u, '1 PLATE = 10 mL', S3.x + S3.w / 2 - .08, S3.z - .34, .036, 'right'); }, '#d9dcdc');
inlay(S4, (x, px, u) => { frame(x, px, S4, .05, 3); x.lineWidth = 4; sq(x, px, ST.g24, .35, [18, 12]); sq(x, px, ST.g25, .35); lab(x, px, u, '2024', ST.g24.x, S4.z + .5, .075); lab(x, px, u, '2025', ST.g25.x, S4.z + .5, .075); lab(x, px, u, '1 BLOCK = 100,000,000 gal', S4.x - S4.w / 2 + .1, S4.z - .58, .045, 'left'); }, '#efe4cf');

const MAT = {
  alu: new THREE.MeshStandardMaterial({ color: '#e3e8ee', metalness: .82, roughness: .38 }),
  frost: new THREE.MeshPhysicalMaterial({ color: '#cfdde2', roughness: .34, clearcoat: 1, clearcoatRoughness: .1, sheen: .3, sheenColor: new THREE.Color('#ffffff') }),
  teal: new THREE.MeshPhysicalMaterial({ color: '#79c3c7', roughness: .2, clearcoat: 1, clearcoatRoughness: .05, specularIntensity: 1, ior: 1.49 }),
  brass: new THREE.MeshStandardMaterial({ color: '#d2b07a', metalness: 1, roughness: .27 }),
};
const groups = {};
for (const p of PIECES) { p.g = (p.brass ? 'brass' : p.s.mat) + '|' + p.s.size + '|' + p.s.th; (groups[p.g] ||= []).push(p); p.idx = groups[p.g].length - 1; }
const meshes = {};
for (const g in groups) {
  const [mat, sz, th] = g.split('|'); const m = new THREE.InstancedMesh(new THREE.BoxGeometry(+sz, +th * .97, +sz), MAT[mat], groups[g].length);
  m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
  for (const p of groups[g]) m.setColorAt(p.idx, new THREE.Color(p.shade, p.shade, p.shade));
  m.instanceColor.needsUpdate = true; scene.add(m); meshes[g] = m;
}
const coin = new THREE.Mesh(new THREE.CylinderGeometry(COIN.r, COIN.r, COIN.h, 64), MAT.alu); coin.castShadow = true; scene.add(coin);
const drop = new THREE.Mesh(new THREE.CylinderGeometry(DROP.r, DROP.r, DROP.h, 64), MAT.teal); drop.castShadow = true; scene.add(drop);
const sliver = new THREE.Mesh(new THREE.BoxGeometry(SLIVER.size, SLIVER.th, SLIVER.size), MAT.frost); sliver.castShadow = sliver.receiveShadow = true; scene.add(sliver);
const pc = document.createElement('canvas'); pc.width = pc.height = 1024; { const x = pc.getContext('2d');
  x.fillStyle = '#fff'; x.fillRect(0, 0, 1024, 1024); x.strokeStyle = x.fillStyle = '#3b2a12';
  x.lineWidth = 5; x.beginPath(); x.arc(512, 512, 470, 0, 7); x.stroke(); x.lineWidth = 2; x.beginPath(); x.arc(512, 512, 446, 0, 7); x.stroke();
  for (let a = 0; a < 120; a++) { const g = a / 120 * Math.PI * 2, r1 = a % 10 ? 428 : 410; x.lineWidth = a % 10 ? 2 : 4; x.beginPath(); x.moveTo(512 + 446 * Math.sin(g), 512 + 446 * Math.cos(g)); x.lineTo(512 + r1 * Math.sin(g), 512 + r1 * Math.cos(g)); x.stroke(); }
  x.textAlign = 'center'; x.font = `700 230px ${KR}`; x.fillText('어디서?', 512, 600); x.font = `500 50px ${MONO}`; x.fillText('WATER · POWER', 512, 330); }
const ptex = new THREE.CanvasTexture(pc); ptex.colorSpace = THREE.SRGBColorSpace; ptex.anisotropy = 8;
const puck = new THREE.Mesh(new THREE.CylinderGeometry(PUCK.r, PUCK.r, PUCK.h, 128), [MAT.brass, new THREE.MeshStandardMaterial({ color: '#dcbd86', map: ptex, metalness: 1, roughness: .26 }), MAT.brass]);
puck.castShadow = puck.receiveShadow = true; scene.add(puck);
const PUCK_YAW = Q.has('py') ? +Q.get('py') : 1.55;

const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1), ZERO = new THREE.Vector3();
function pose(p, t) {
  if (t < p.t0) return M4.compose(P.set(0, -5, 0), QQ.identity(), ZERO);
  const s = p.s; let y = s.y0 + s.th * (p.k + .5), yaw = p.ja, tilt = 0;
  const u = seg(t, p.t0, p.land);
  if (p.mode === 'c') y += .08 * (1 - eo(u));
  else { const f = Math.pow(1 - u, 5); y += (s.size > .4 ? .9 : .45) * f; yaw += (hash(p.k * 13.7) > .5 ? 1 : -1) * (.4 + hash(p.k * 2.9) * .3) * f; tilt = (hash(p.k * 5.1) - .5) * .12 * f; }
  P.set(s.x + p.jx, y, s.z + p.jz); QQ.setFromEuler(E.set(tilt, yaw, tilt * .6, 'YXZ')); return M4.compose(P, QQ, ONE);
}
const fall = (mesh, o, tl, y0, h, height, bounce = .006) => {
  const u = seg(tl.t, tl.at - .5, tl.at); mesh.visible = tl.t > tl.at - .5;
  let y = y0 + h / 2 + height * (1 - u * u); if (tl.t > tl.at) { const b = tl.t - tl.at; y += bounce * Math.exp(-b * 9) * Math.abs(Math.sin(b * 26)); }
  mesh.position.set(o.x, y, o.z);
};
function updateSet(t) {
  for (const p of PIECES) meshes[p.g].setMatrixAt(p.idx, pose(p, t));
  for (const g in meshes) meshes[g].instanceMatrix.needsUpdate = true;
  fall(coin, COIN, { t, at: T.coin }, S1.h, COIN.h, .35); fall(drop, DROP, { t, at: T.drop }, S1.h, DROP.h, .35);
  fall(sliver, SLIVER, { t, at: T.sliver }, S2.h, SLIVER.th, .6, .004);
  fall(puck, PUCK, { t, at: T.puck }, S4.h, PUCK.h, 2.4, .014);
  puck.rotation.set(0, PUCK_YAW + (1 - eo(seg(t, T.puck - .55, T.puck))) * .9, 0);
}

// ———————— 카메라 [위치, 바라보는 점] ————————
const e30Top = S2.h + 190 * .012, g24Top = S4.h + 81 * .026, g25Top = S4.h + 109 * .026;
const CAMK = [
  [0, [.33, .18, .66, 0, .045, .06]],                                 // 콜드 오픈: 돌판 매크로
  [L(4).t1, [.25, .16, .54, 0, .04, .06]],
  [L(5).t0 + .3, [.15, .55, 1.9, -.38, .1, 0]],                        // 제목: 뒤로 빠짐, 받침대는 오른쪽
  [L(5).t1 + .2, [.12, .6, 2.0, -.4, .12, 0]],
  [L(7).t0, [3.4, 1.55, 4.9, 3.4, .75, 0]],                            // S2 전체
  [L(8).t0 + .3, [3.05, .9, 3.3, 2.65, .5, 0]],                       // 2024 쌓임
  [L(9).t1, [3.1, 1.3, 3.8, 2.7, .7, 0]],
  [L(10).t0 + .2, [3.65, 1.4, 3.3, 3.25, .85, 0]],                     // 2025 피드
  [L(11).t1, [3.7, 1.45, 3.35, 3.25, .9, 0]],
  [L(12).t0 + .4, [4.75, 1.1, 3.5, 4.1, .95, 0]],                      // 2030 전망 크레인
  [T.e30[1], [4.85, e30Top + .3, 4.0, 4.0, e30Top - .7, 0]],
  [L(13).t1, [3.4, 2.5, 7.4, 3.4, 1.2, 0]],                            // 세 더미
  [L(15).t0 + .5, [3.78, .34, 1.55, 3.4, .11, .5]],                    // 검색 조각 매크로
  [L(16).t1, [3.72, .32, 1.45, 3.4, .11, .5]],
  [L(18).t0 + .3, [3.4, 2.5, 7.6, 3.4, 1.2, 0]],
  [L(19).t0 + .6, [7.0, 1.25, 3.6, 7.0, .45, 0]],                      // S3
  [L(22).t0 + .5, [7.7, .6, 2.5, 7.35, .25, 0]],
  [T.re[1], [7.8, 1.45, 2.8, 7.35, .85, 0]],
  [L(23).t0 + .3, [7.25, 1.4, 3.8, 7.0, .5, 0]],
  [L(25).t1, [7.2, 1.38, 3.75, 7.0, .5, 0]],
  [L(26).t0 + .2, [6.3, .95, 3.5, 7.0, .45, 0]],
  [L(28).t1, [7.7, .95, 3.5, 7.0, .45, 0]],
  [L(29).t1, [10.4, 3.0, 8.4, 10.4, 1.2, 0]],                          // S4 전체
  [L(31).t0 + .3, [10.6, 1.6, 4.4, 9.72, .9, 0]],
  [T.g24[1], [10.7, g24Top + .5, 4.7, 9.75, g24Top - 1.0, 0]],
  [L(32).t0 + .3, [12.0, 2.1, 4.8, 11.0, 1.5, 0]],
  [T.g25End, [12.2, g25Top + .6, 5.4, 10.95, g25Top - 1.3, 0]],
  [L(34).t0 + .3, [12.4, 3.1, 8.4, 9.7, 1.45, 0]],                     // 카드 구간: 더미는 오른쪽
  [L(36).t1, [11.6, 3.0, 8.8, 9.5, 1.45, 0]],
  [L(41).t1, [9.6, 2.9, 8.9, 9.4, 1.4, 0]],
  [L(42).t0 + .6, [11.5, 1.9, 5.6, 10.4, .75, .2]],                    // 장소: 퍽 자리로 내려감
  [T.puck - .2, [10.95, 1.05, 2.9, 10.4, .25, .44]],
  [L(45).t1 + .2, [10.9, 1.02, 2.8, 10.4, .25, .44]],
  [L(46).t0 + .5, [8.2, 1.7, 3.6, 6.4, .8, 0]],                         // 작업대를 따라 첫 받침대로 돌아감
  [L(46).t1 + .4, [1.6, .9, 2.4, .2, .2, 0]],
  [L(47).t0 + .4, [.4, .3, 1.05, 0, .04, .05]],
  [L(47).t1 + .1, [.35, .28, .98, 0, .04, .05]],
  [L(48).t1, [3.0, 6.6, 10.4, 4.0, .6, 0]],                              // 전체가 하나의 설치물
  [DUR, [3.3, 7.3, 11.0, 3.9, .6, 0]],
];
const CAM = track(CAMK);
function setCamera(t) { const c = CAM(t); camera.position.set(c[0], c[1], c[2]); camera.lookAt(c[3], c[4], c[5]); camera.updateMatrixWorld(); }
const proj = (x, y, z) => { const p = new THREE.Vector3(x, y, z).project(camera); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H, p.z]; };

// ———————— 2D 오버레이 ————————
const ov = document.getElementById('ov'), g = ov.getContext('2d');
let TXT = [], REPORT = true;
function text(id, s, x, y, font, color, a = 1, align = 'left', report = s) {
  if (a <= .01) return 0;
  g.globalAlpha = a; g.font = font; g.fillStyle = color; g.textAlign = align; g.fillText(s, x, y);
  const w = g.measureText(s).width, sz = parseFloat(font.split(' ')[1]);
  const x0 = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  if (REPORT && a > .5) TXT.push({ id, text: report, x0, y0: y - sz, x1: x0 + w, y1: y + sz * .25 });
  g.globalAlpha = 1; return w;
}
const width = (s, font) => { g.font = font; return g.measureText(s).width; };
function line(pts, a, color = INK, w = 1.6) { if (a <= .01) return; g.globalAlpha = a; g.strokeStyle = color; g.lineWidth = w; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); g.globalAlpha = 1; }
function dot(x, y, a, color = INK, r = 4) { if (a <= .01) return; g.globalAlpha = a; g.fillStyle = color; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1; }
function plate(x, y, w, h, a) { if (a <= .01) return; g.globalAlpha = a * .86; g.fillStyle = '#efebe4'; g.beginPath(); g.roundRect(x, y, w, h, 6); g.fill(); g.globalAlpha = 1; }
function swatch(x, y, mat, a) { if (a <= .01) return; g.globalAlpha = a; g.fillStyle = { frost: '#cfdde2', teal: '#79c3c7', alu: '#aeb3b9', brass: '#d2b07a' }[mat]; g.strokeStyle = INK; g.lineWidth = 1; g.fillRect(x, y - 16, 16, 16); g.strokeRect(x + .5, y - 15.5, 15, 15); g.globalAlpha = 1; }
const fade = (t, a, b, fi = .3, fo = .3) => Math.min(seg(t, a, a + fi), 1 - seg(t, b - fo, b));
const BOX = [60, 300, W - 60, 880];   // 읽기 표시가 머무는 영역 (자막·제목 피함)
function reading(id, anchor, box, tag, mat, val, unit, a, opt = {}) {
  if (a <= .01) return;
  const [ax, ay] = anchor, k = eo(a), fV = `300 ${opt.size || 72}px ${NUM}`, fU = `500 26px ${MONO}`, fT = `500 26px ${KR}`;
  const fX = `500 30px ${KR}`, wx = opt.extra ? width(opt.extra, fX) : 0;
  const wv = width(val, fV), wu = width(unit, fU), wt = 26 + width(tag, fT), tw = Math.max(wv + 12 + wu, wt, wx), h = (opt.size || 72) + 54 + (opt.extra ? 46 : 0);
  const x0 = clamp(box[0], BOX[0], BOX[2] - tw), y0 = clamp(box[1], BOX[1], BOX[3] - h);
  plate(x0 - 16, y0 - 12, tw + 32, h + 16, a);
  const lx = ax < x0 ? x0 - 16 : ax > x0 + tw ? x0 + tw + 16 : ax, ly = ay < y0 ? y0 - 12 : y0 + h + 4;
  dot(ax, ay, a); line([[ax, ay], [lerp(ax, lx, k), lerp(ay, ly, k)]], a * .85);
  swatch(x0, y0 + 26, mat, a); text(id + 't', tag, x0 + 26, y0 + 26, fT, INK2, a);
  const vy = y0 + (opt.size || 72) + 44;
  const w = text(id + 'v', val, x0 - 3, vy, fV, opt.color || INK, a, 'left', opt.report || val);
  text(id + 'u', unit, x0 + w + 10, vy - 4, fU, opt.color || INK2, a);
  if (opt.extra) text(id + 'x', opt.extra, x0, vy + 46, fX, INK, a * (opt.extraA ?? 1));
}
function verdict(id, s, a, x = 90, y = 200) { if (a <= .01) return; const f = `700 58px ${KR}`, w = width(s, f); plate(x - 24, y - 74, w + 48, 106, a); line([[x, y + 18], [x + w * eo(a), y + 18]], a, ACC, 3); text(id, s, x, y, f, ACC, a); }
function note(id, s, anchor, x, y, a) { if (a <= .01) return; const f = `500 32px ${KR}`, w = width(s, f); const x0 = clamp(x, 60, W - 60 - w); plate(x0 - 16, y - 44, w + 32, 60, a); dot(anchor[0], anchor[1], a, ACC); line([[anchor[0], anchor[1]], [clamp(anchor[0], x0, x0 + w), y + 16]], a * .8, ACC, 1.6); text(id, s, x0, y, f, INK, a); }
function unitTag(id, s, a, x = 90, y = 830) { if (a <= .01) return; const f = `500 34px ${KR}`; plate(x - 16, y - 46, width(s, f) + 32, 62, a); text(id, s, x, y, f, INK, a); }
// 카드: 실물로 만들지 않은 사실 (환산·주장). 큰 숫자 + 설명 + 출처
function card(id, big, cap, src, a, x = 90, y = 320, accent = false) {
  if (a <= .01) return;
  const fB = `300 96px ${NUM}`, fBK = `700 74px ${KR}`, fC = `500 36px ${KR}`, fS = `400 22px ${MONO}`;
  const isNum = /^[\d.,~≈<+%\s]+/.test(big) && !/[가-힣]/.test(big.slice(0, 2));
  const fb = isNum ? fB : fBK, wb = width(big, fb), wc = width(cap, fC), ws = width(src, fS), w = Math.max(wb, wc, ws);
  const r = 14 * (1 - eo(a));
  plate(x - 30, y - 20 + r, w + 60, 230, a);
  text(id + 'b', big, x, y + 86 + r, fb, accent ? ACC : INK, a);
  text(id + 'c', cap, x, y + 146 + r, fC, INK, a);
  text(id + 's', src, x, y + 190 + r, fS, INK2, a, 'left');
}

// 자막
const FS = `500 44px ${KR}`, SUB_X = 90, SUB_Y = 985, SUB_SAFE = 1450;
const SUBS = [];
for (const c of CUES) {
  const words = c.text.split(' '), parts = []; let cur = '';
  for (const wd of words) { const nx = cur ? cur + ' ' + wd : wd; if (width(nx, FS) > SUB_SAFE && cur) { parts.push(cur); cur = wd; } else cur = nx; }
  parts.push(cur);
  const tot = parts.reduce((s, p) => s + p.length, 0); let t = c.t0;
  for (const p of parts) { const d = (c.t1 - c.t0) * p.length / tot; SUBS.push({ text: p, t0: t, t1: t + d }); t += d; }
}
function subtitles(t) {
  for (let j = 0; j < SUBS.length; j++) {
    const c = SUBS[j], nx = SUBS[j + 1];
    const end = nx ? Math.min(Math.max(c.t1 + .3, c.t0 + 1.0), nx.t0) : c.t1 + .6;
    const a = seg(t, c.t0 - .06, c.t0 + .06) * (1 - seg(t, end - .06, end));
    if (a <= .01) continue;
    const w = width(c.text, FS);
    g.globalAlpha = a * .8; const gr = g.createLinearGradient(SUB_X - 30, 0, SUB_X + w + 120, 0);
    gr.addColorStop(0, 'rgba(236,232,224,.94)'); gr.addColorStop(.8, 'rgba(236,232,224,.8)'); gr.addColorStop(1, 'rgba(236,232,224,0)');
    g.fillStyle = gr; g.fillRect(SUB_X - 30, SUB_Y - 56, w + 150, 80); g.globalAlpha = 1;
    line([[SUB_X - 14, SUB_Y - 44], [SUB_X - 14, SUB_Y + 12]], a, INK, 3);
    const save = REPORT; REPORT = false; text('sub', c.text, SUB_X, SUB_Y, FS, INK, a); REPORT = save;
  }
}
window.SUBCHECK = { safe: SUB_SAFE, ok: SUBS.every(c => width(c.text, FS) <= SUB_SAFE) };

const CHAPTERS = [[0, '질문 하나'], [L(6).t0, '전기'], [L(19).t0, '물, 질문 하나의'], [L(29).t0, '한 회사의 물'], [L(37).t0, '물과 전기의 맞바꾸기'], [L(42).t0, '어디서'], [L(46).t0, '결론']];
const SRC = [
  [L(1).t0, L(6).t0, '자료: 샘 올트먼 블로그 「The Gentle Singularity」(2025.06)'],
  [L(7).t0, L(19).t0, '자료: IEA 「Energy and AI」(2025) · 「Key questions on energy and AI」(2026)'],
  [L(20).t0, L(29).t0, '자료: 샘 올트먼 블로그(2025.06) · 리 외, UC리버사이드(2023)'],
  [L(30).t0, L(35).t0, '자료: 구글 환경보고서 2025·2026 (Axios 2026.06 보도)'],
  [L(35).t0, L(37).t0, '자료: 미국 조지아대 농업환경과학대 보고서'],
  [L(38).t0, L(42).t0, '자료: 구글 블로그 「water stewardship」(2025) · 구글 환경보고서 2026'],
];
function overlay(t) {
  g.clearRect(0, 0, W, H); TXT = [];
  // 장 이름 (왼쪽 위)
  for (let i = 0; i < CHAPTERS.length; i++) {
    const [t0, name] = CHAPTERS[i], t1 = i + 1 < CHAPTERS.length ? CHAPTERS[i + 1][0] : DUR + 1;
    const a = i === 0 ? fade(t, L(5).t1, t1) : fade(t, t0 + .2, t1);
    if (a > .01) { text('chn' + i, String(i + 1).padStart(2, '0'), 90, 78, `500 24px ${MONO}`, ACC, a); text('ch' + i, name, 136, 80, `500 28px ${KR}`, INK, a); }
  }
  for (const [a0, a1, s] of SRC) text('src', s, W - 60, 80, `500 22px ${KR}`, INK2, fade(t, a0, a1), 'right', s);

  // ① 콜드 오픈: 동전(전기)과 물 조각
  {
    const [cx, cy] = proj(COIN.x, S1.h + COIN.h, COIN.z), [dx, dy] = proj(DROP.x, S1.h + DROP.h, DROP.z);
    reading('coin', [cx, cy], [cx - 480, cy - 330], '질문 1개 · 전기', 'alu', '0.34', 'Wh', fade(t, L(2).t0, L(5).t0 + .2), { extra: '= 오븐 1초 남짓', extraA: seg(t, L(2).t0 + .8, L(2).t0 + 1.1) });
    reading('drop', [dx, dy], [dx + 120, dy - 330], '질문 1개 · 물', 'teal', '0.32', 'mL', fade(t, L(3).t0, L(5).t0 + .2), { extra: '= 티스푼의 1/15', extraA: seg(t, L(3).t0 + .8, L(3).t0 + 1.1) });
    // 제목
    const a = fade(t, L(5).t0 + .2, L(6).t0 + .3, .4, .4);
    if (a > .01) { const r = 18 * (1 - eo(a)); text('title', 'AI가 쓰는 전기와 물', 120, 470 + r, `700 96px ${KR}`, INK, a); line([[120, 512 + r], [120 + 560 * eo(a), 512 + r]], a, ACC, 3); text('title2', '질문 하나에서 데이터센터까지', 122, 572 + r, `500 40px ${KR}`, INK2, a); }
  }
  // ② 전기
  unitTag('u5', '판 1장 = 5TWh · 놋쇠 = 50TWh', fade(t, L(7).t0, L(9).t1));
  {
    const R = (key, a, tag, mat, val, unit, dx, dy, opt) => { const s = ST[key], [x, y] = proj(s.x, topOf(key, t), s.z); reading(key, [x, y], [x + dx, y + dy], tag, mat, val, unit, a, opt); };
    const n24 = landed('e24', t), n25 = landed('e25', t), n30 = landed('e30', t);
    R('e24', fade(t, L(8).t0 + .4, L(14).t0 + .2), '2024년 데이터센터 전기', 'alu', String(n24 * 5), 'TWh', -480, -150, { report: '415' });
    verdict('v15', '세계 전기의 1.5%', fade(t, L(9).t0, L(10).t0 + .2));
    R('e25', fade(t, L(10).t0 + .3, L(14).t0 + .2), '2025년', 'alu', n25 > 83 ? String(Math.min(485, 415 + (n25 - 83) * 5)) : '415', 'TWh', 110, -260, { report: '485', color: n25 > 83 ? ACC : INK });
    verdict('v17', '1년 새 +17%', fade(t, T.e25End + .1, L(11).t0 + .2));
    verdict('v50', 'AI 전용 데이터센터 +50%', fade(t, L(11).t0 + .2, L(12).t0 + .3));
    R('e30', fade(t, L(12).t0 + .5, L(14).t0 + .2), '2030년 전망 (IEA)', 'frost', String(Math.min(950, n30 * 5)), 'TWh', 120, 60, { report: '950' });
    verdict('v2x', '5년 만에 2배 ≈ 일본 1년 전력', fade(t, L(13).t0 + .1, L(14).t1));
    const sa = fade(t, T.sliver + .2, L(18).t0 + .6);
    const [sx, sy] = proj(SLIVER.x, S2.h + SLIVER.th, SLIVER.z);
    reading('sl', [sx, sy], [sx + 160, sy - 340], '모든 검색을 AI 질문으로 바꾸면', 'frost', '< 4', 'TWh / 년', sa, { color: ACC, report: '4' });
    verdict('v1p', '판 1장도 안 된다', fade(t, L(16).t0, L(17).t0 + .4));
    verdict('vuse', '질문 하나가 아니라 쓰임새', fade(t, L(17).t0 + .6, L(19).t0 + .2));
  }
  // ③ 질문 하나의 물
  unitTag('u10', '판 1장 = 10mL · 놋쇠 = 100mL', fade(t, T.re[0] + .2, L(24).t0));
  {
    const nr = landed('re', t), [rx, ry] = proj(ST.re.x, topOf('re', t), ST.re.z), [ox, oy] = proj(ST.oa.x, topOf('oa', t), ST.oa.z);
    reading('re', [rx, ry], [rx + 90, ry - 300], '연구 기준 · 질문 50개', 'teal', String(nr * 10), 'mL', fade(t, L(22).t0 + .6, L(29).t0 + .2), { report: '500' });
    reading('oa', [ox, oy], [ox - 520, oy - 280], '오픈AI 기준 · 질문 50개', 'frost', '16', 'mL', fade(t, L(23).t0 + .5, L(29).t0 + .2));
    const b = fade(t, L(21).t0, L(22).t0 + .5); if (b > .01) card('c032', '0.32 mL', '오픈AI가 밝힌 질문 1개의 물', '샘 올트먼 블로그 (2025.06)', b);
    verdict('v30', '30배 넘게 차이', fade(t, L(23).t1 - .3, L(26).t0 + .2));
    const pr = proj(ST.re.x + .16, ST.re.y0 + 30 * .02, ST.re.z + .16), po = proj(ST.oa.x - .16, ST.oa.y0 + .02, ST.oa.z + .16);
    note('nre', '냉각수 + 발전소에서 쓰는 물', pr, pr[0] + 40, 720, fade(t, L(26).t0 + .2, L(29).t0 + .2));
    note('noa', '계산 방법 비공개', po, po[0] - 380, 640, fade(t, L(27).t0, L(29).t0 + .2));
    verdict('vcnt', '무엇까지 세느냐', fade(t, L(28).t0, L(29).t1));
  }
  // ④ 한 회사의 물
  unitTag('u1e', '블록 1개 = 1억 갤런 · 놋쇠 = 10억', fade(t, L(30).t0, L(32).t0 + .3));
  {
    const n24 = landed('g24', t), n25 = landed('g25', t);
    const [ax, ay] = proj(ST.g24.x, topOf('g24', t), ST.g24.z), [bx, by] = proj(ST.g25.x, topOf('g25', t), ST.g25.z);
    reading('g24', [ax, ay], [ax - 520, ay - 120], '구글 2024년 물 소비', 'frost', String(n24), '억 갤런', fade(t, L(31).t0 + .4, L(34).t0 + .2), { report: '81' });
    reading('g25', [bx, by], [bx + 120, by - 200], '구글 2025년 물 소비', 'teal', String(n25), '억 갤런', fade(t, L(32).t0 + .3, L(34).t0 + .2), { report: '109', color: n25 > 81 ? ACC : INK });
    verdict('v34', '1년 새 +34%', fade(t, T.g25End + .1, L(33).t1 + .3));
    card('cpool', '≈ 4,100만 톤', '올림픽 수영장 1만 6천 개 (구글 2025년 물 소비)', '109억 갤런 × 3.785L, 수영장 1개 2,500톤으로 환산', fade(t, L(34).t0 + .1, L(35).t0 + .1));
    card('chh', '30만 갤런 / 하루', '중간 규모 데이터센터 냉각수 (최대) ≈ 미국 1,000가구', '미국 조지아대 농업환경과학대', fade(t, L(35).t0 + .1, L(37).t0 + .1));
  }
  // ⑤ 맞바꾸기 (카드)
  {
    const a = fade(t, L(37).t0 + .1, L(38).t0 + .2); if (a > .01) verdict('vtr', '물을 안 쓰면 해결?', a);
    card('c10', '전기 약 10% 절약', '물로 식히면 (공기 냉각 대비, 구글 설명)', '구글 블로그 (2025)', fade(t, L(38).t0, L(40).t0 + .1));
    verdict('vswap', '물 ↔ 전기, 맞바꾸기', fade(t, L(39).t0, L(40).t0 + .1), 90, 200);
    card('clawn', '< 1%', '미국 데이터센터 물 ÷ 미국 잔디에 주는 물 (구글 주장)', '구글 블로그 (2025)', fade(t, L(40).t0, L(41).t0 + .1));
    card('c78', '78%', '2025년 구글 민물 소비 중 되채운 비율', '구글 환경보고서 2026', fade(t, L(41).t0, L(42).t0 + .2));
  }
  // ⑥ 어디서
  verdict('vplace', '합계보다 장소', fade(t, L(42).t0 + .2, L(45).t0 + .2));
  {
    const a = fade(t, L(43).t0 + .1, L(44).t1); if (a > .01) card('cwire', '물 ≠ 전기', '전기는 멀리 보낼 수 있지만, 물은 그 동네에서 끌어 쓴다', '', a);
    const b = seg(t, T.puck + .2, T.puck + .55) * (1 - seg(t, L(46).t0 + .3, L(46).t0 + .6));
    if (b > .01) { const [px, py] = proj(PUCK.x, S4.h + PUCK.h, PUCK.z - PUCK.r * .85); const f = `700 56px ${KR}`, s = '데이터센터가 어디에 들어서느냐', w = width(s, f);
      plate(90 - 24, 200 - 72, w + 48, 104, b); text('pk', s, 90, 200, f, ACC, b); line([[90 + w * .5, 220], [lerp(90 + w * .5, px, eo(b)), lerp(220, py - 8, eo(b))]], b, ACC, 2); dot(px, py - 8, b, ACC, 5); }
  }
  // ⑦ 결론
  {
    const [cx, cy] = proj(COIN.x, S1.h + COIN.h, COIN.z), [dx, dy] = proj(DROP.x, S1.h + DROP.h, DROP.z);
    reading('coin2', [cx, cy], [cx - 480, cy - 330], '질문 1개 · 전기', 'alu', '0.34', 'Wh', fade(t, L(47).t0, L(48).t0 + .4));
    reading('drop2', [dx, dy], [dx + 120, dy - 330], '질문 1개 · 물', 'teal', '0.32', 'mL', fade(t, L(47).t0 + .2, L(48).t0 + .4));
    const a = fade(t, L(49).t0, DUR + 1, .5);
    if (a > .01) { const r = 16 * (1 - eo(a)); text('end0', '결론', 120, 170 + r, `500 34px ${KR}`, ACC, a); text('end1', '얼마나 모이고,', 120, 262 + r, `700 84px ${KR}`, INK, a); text('end2', '어디서 쓰이느냐', 120, 356 + r, `700 84px ${KR}`, ACC, a); }
  }
  subtitles(t);
}

window.DUR = DUR;
window.render = t => { updateSet(t); setCamera(t); renderer.render(scene, camera); if (Q.get('clean') === '1') g.clearRect(0, 0, W, H); else overlay(t); };
window.TEXTS = t => { window.render(t); return TXT; };
window.EV = [...EVENTS,
  { t: T.coin, type: 'coin' }, { t: T.drop, type: 'drop' }, { t: T.sliver, type: 'drop' },
  { t: L(6).t0, type: 'whoosh', d: 1.6, v: .5 }, { t: L(19).t0, type: 'whoosh', d: 1.6, v: .5 }, { t: L(29).t0, type: 'whoosh', d: 1.8, v: .55 },
  { t: L(46).t0 + .3, type: 'whoosh', d: 2.6, v: .6 }, { t: L(48).t0, type: 'whoosh', d: 2.4, v: .5 },
  { t: T.puck - .6, type: 'suck', d: .6 }, { t: T.puck, type: 'puck' },
].sort((a, b) => a.t - b.t);
window.render(0);
window.READY = true;
