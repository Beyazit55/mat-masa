/* Mat-Masa dijital ikizi.
   Birim: santimetre. Masa düzlemi y = 0; x sağa, z öğrenciye doğru (görüntüde aşağı).
   Ölçüler ayarlar.py ve ciktilar/uret.py ile aynıdır; biri değişirse öteki de değişmeli. */
'use strict';
{
const $ = id => document.getElementById(id);
const T = THREE, PX = 32;                       // doku çözünürlüğü: piksel / cm
const RAD = Math.PI / 180;
const SARI = '#ffc93c', MERCAN = '#ff6f59', YESIL = '#2fb383';
const sozluk = new AR.Dictionary('ARUCO_4X4_1000');
const detektor = new AR.Detector({dictionaryName: 'ARUCO_4X4_1000', maxHammingDistance: 1});

/* ---------- basılı parçalar ---------- */
const SEKIL = {60: ['Kare', [[-5, -5], [5, -5], [5, 5], [-5, 5]]], 61: ['Dikdörtgen', [[-6, -3], [6, -3], [6, 3], [-6, 3]]],
  62: ['Dik üçgen', [[-4, 4], [12, 4], [-4, -8]]]};
const KESIR = {70: ['1/2', 90], 71: ['1/4', 45], 72: ['1/4', 45], 73: ['1/3', 60]};  // ad, yarım açı
const R = 6.5, ISU = 3.82, ISARETCI = 80;
const YUVA = [[-90, 90, '1/2'], [90, 180, '1/4'], [180, 270, '1/4']];
const ALTLIK = {74: [8.5, -4.8], 75: [8.5, 4.8]};  // dairenin merkezine göre
const DAIRE = [-1.8, 0];                         // altlığın ortasına göre dairenin merkezi
const isaretBoyu = id => SEKIL[id] ? 4 : 3;

const dilim = (r, a0, a1, n = 40) => [[0, 0], ...Array.from({length: n + 1}, (_, i) => { const a = (a0 + (a1 - a0) * i / n) * RAD; return [r * Math.cos(a), r * Math.sin(a)]; })];
const dortgen = (x, y, g, h) => [[x, y], [x + g, y], [x + g, y + h], [x, y + h]];

function isaretCiz(c, id, x, y, b) {
  const h = b / 6, kod = sozluk.codeList[id];
  c.fillStyle = '#0b0b0b'; c.fillRect(x - b / 2, y - b / 2, b, b); c.fillStyle = '#fff';
  for (let i = 0; i < 16; i++) if (kod[i] === '1') c.fillRect(x - b / 2 + h * (1 + i % 4), y - b / 2 + h * (1 + (i >> 2)), h + .01, h + .01);
}
function yaz(c, m, x, y, b, renk = '#111', k = 700) { c.fillStyle = renk; c.font = k + ' ' + b + 'px Lexend, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(m, x, y); }
function yol(c, p, kapali = true) { c.beginPath(); p.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); if (kapali) c.closePath(); }

/* Parça tanımı: hat = kesim çizgisi (işaretin veya sayfanın merkezine göre cm), isaret = [id, x, y], ciz = üstündeki baskı */
function tanim(tur, id) {
  if (tur === 'rakam') return {hat: dortgen(-1.95, -1.9, 3.9, 4.5), isaret: [[id, 0, 0]], ciz: c => yaz(c, String(id % 10), 0, 2.14, .85)};
  if (tur === 'sekil') return {hat: SEKIL[id][1], isaret: [[id, 0, 0]], ciz: () => {}};
  if (tur === 'kesir') {
    const [ad, y] = KESIR[id], eksen = {70: -90, 71: -45, 72: -45, 73: -90}[id];
    const d = [ISU * Math.cos(eksen * RAD), ISU * Math.sin(eksen * RAD)];
    return {hat: dilim(R - .1, eksen - y, eksen + y).map(([a, b]) => [a - d[0], b - d[1]]), isaret: [[id, 0, 0]],
      ciz: c => yaz(c, ad, y === 45 ? 2.5 : 2.6, y === 45 ? 1.3 : .2, y === 45 ? .5 : .7)};
  }
  if (tur === 'isaretci') return {hat: [[0, -9], [.7, -7.4], [.7, -3.4], [2.1, -2.2], [2.1, 2.2], [1.2, 3.4], [1.2, 15], [-1.2, 15], [-1.2, 3.4], [-2.1, 2.2], [-2.1, -2.2], [-.7, -3.4], [-.7, -7.4]],
    isaret: [[id, 0, 0]], ciz: () => {}};
  const a4 = dortgen(-10.5, -14.85, 21, 29.7);
  if (tur === 'islem') return {altlik: true, hat: dortgen(-7.1, -9.5, 14.2, 19), isaret: [], ciz: c => {
    ['YÜZLER', 'ONLAR', 'BİRLER'].forEach((m, j) => yaz(c, m, -3.9 + 4.2 * j, -8.3, .4));
    c.strokeStyle = '#b5b5b5'; c.lineWidth = .04;
    for (let r = 0; r < 3; r++) for (let j = 0; j < 3; j++) c.strokeRect(-6 + 4.2 * j, -7.1 + 4.8 * r, 4.2, 4.8);
    c.strokeStyle = '#111'; c.lineWidth = .12; yol(c, [[-6.4, 2.5], [6.8, 2.5]], false); c.stroke(); yaz(c, '+', -6.5, .1, .9);
  }};
  if (tur === 'kesiraltlik') return {altlik: true, hat: dortgen(-8.6, -6.8, 17.2, 13.6), isaret: Object.entries(ALTLIK).map(([k, [x, y]]) => [+k, x + DAIRE[0], y + DAIRE[1]]), ciz: c => {
    c.save(); c.translate(...DAIRE); c.strokeStyle = '#777'; c.lineWidth = .05; c.setLineDash([.3, .2]);
    YUVA.forEach(([a0, a1, ad]) => { yol(c, dilim(R, a0, a1)); c.stroke(); const o = (a0 + a1) / 2 * RAD; yaz(c, ad, 3.5 * Math.cos(o), 3.5 * Math.sin(o), .9, '#c4c4c4'); });
    c.restore();
  }};
  if (tur === 'olcum') return {altlik: true, hat: a4, isaret: Array.from({length: 12}, (_, i) => [40 + i, -6 + (i % 3) * 6, -9.65 + (i / 3 | 0) * 6.2]), ciz: () => {}};
}
const turBul = id => id < 40 ? 'rakam' : SEKIL[id] ? 'sekil' : KESIR[id] ? 'kesir' : id === ISARETCI ? 'isaretci' : null;

/* ---------- sahne ---------- */
const uc = $('uc');
const cizer = new T.WebGLRenderer({canvas: uc, antialias: true});
cizer.setPixelRatio(Math.min(devicePixelRatio, 2));
cizer.shadowMap.enabled = true; cizer.shadowMap.type = T.PCFSoftShadowMap;
const sahne = new T.Scene(); sahne.background = new T.Color('#1b232c');
sahne.add(new T.HemisphereLight('#ffffff', '#8c8f94', 2.1));
const gunes = new T.DirectionalLight('#fff4e0', 1.5); gunes.position.set(-45, 90, 55); gunes.castShadow = true;
gunes.shadow.mapSize.set(2048, 2048); Object.assign(gunes.shadow.camera, {left: -80, right: 80, top: 80, bottom: -80, near: 10, far: 260}); gunes.shadow.bias = -.0004;
sahne.add(gunes);
sahne.traverse(o => o.layers.enableAll());
const mat = (renk, ek = {}) => new T.MeshLambertMaterial({color: renk, ...ek});
function kutu(g, h, d, m, x, y, z, ata, golge = true) { const o = new T.Mesh(new T.BoxGeometry(g, h, d), m); o.position.set(x, y, z); o.castShadow = golge; o.receiveShadow = true; ata.add(o); return o; }

const masa = kutu(130, 3, 76, mat('#8a6a4d'), 0, -1.62, 0, sahne);
[[-60, -33], [60, -33], [-60, 33], [60, 33]].forEach(([x, z]) => kutu(4, 60, 4, mat('#5d4633'), x, -33, z, sahne));

/* yansıtılan ışık: masanın üstünde saydam bir düzlem (yalnız projektörlü sürüm) */
const YG = 72, YD = 46, YPX = 20;
const yCan = Object.assign(document.createElement('canvas'), {width: YG * YPX, height: YD * YPX}), yc = yCan.getContext('2d');
const yDoku = new T.CanvasTexture(yCan); yDoku.colorSpace = T.SRGBColorSpace;
const yansi = new T.Mesh(new T.PlaneGeometry(YG, YD), new T.MeshBasicMaterial({map: yDoku, transparent: true, depthWrite: false}));
yansi.rotation.x = -Math.PI / 2; yansi.position.y = .4; yansi.renderOrder = 5; yansi.layers.set(1); sahne.add(yansi);

/* ---------- parçalar ---------- */
let parcalar = [], secili = null, sayac = 0;
function parcaYap(tur, id) {
  const t = tanim(tur, id), xs = t.hat.map(p => p[0]), ys = t.hat.map(p => p[1]);
  const x0 = Math.min(...xs) - .1, y0 = Math.min(...ys) - .1, g = Math.max(...xs) + .1 - x0, h = Math.max(...ys) + .1 - y0;
  const can = Object.assign(document.createElement('canvas'), {width: Math.round(g * PX), height: Math.round(h * PX)}), c = can.getContext('2d');
  c.setTransform(can.width / g, 0, 0, can.height / h, -x0 * can.width / g, -y0 * can.height / h);
  yol(c, t.hat); c.fillStyle = '#fbfaf6'; c.fill();
  if (!t.altlik) { c.strokeStyle = tur === 'rakam' ? '#c9c9c9' : '#222'; c.lineWidth = .07; c.stroke(); }
  t.ciz(c); t.isaret.forEach(([k, x, y]) => isaretCiz(c, k, x, y, isaretBoyu(k)));
  const doku = new T.CanvasTexture(can); doku.colorSpace = T.SRGBColorSpace; doku.anisotropy = cizer.capabilities.getMaxAnisotropy();
  const geo = new T.PlaneGeometry(g, h); geo.rotateX(-Math.PI / 2); geo.translate(x0 + g / 2, 0, y0 + h / 2);
  const m = new T.Mesh(geo, new T.MeshLambertMaterial({map: doku, alphaTest: .5}));
  m.receiveShadow = true; m.castShadow = !t.altlik; m.layers.enableAll(); sahne.add(m);
  return {tur, id, ...t, m, x: 0, z: 0, don: 0, sira: ++sayac};
}
function koy(p, x, z, don = 0) { p.x = x; p.z = z; p.don = don; yerles(p); return p; }
function yerles(p) {
  p.m.position.set(p.x, p.altlik ? .02 : p.tur === 'isaretci' ? .34 : .14 + (p.sira % 9) * .012, p.z);
  p.m.rotation.y = -p.don * RAD;
}
function ekle(tur, id, x, z, don = 0) { const p = koy(parcaYap(tur, id), x, z, don); parcalar.push(p); return p; }
function kaldir(p) { sahne.remove(p.m); p.m.geometry.dispose(); p.m.material.map.dispose(); p.m.material.dispose(); parcalar = parcalar.filter(q => q !== p); if (secili === p) sec(null); }
function bosalt() { [...parcalar].forEach(kaldir); }
const donustur = (p, x, y) => { const c = Math.cos(p.don * RAD), s = Math.sin(p.don * RAD); return {x: p.x + c * x - s * y, y: p.z + s * x + c * y}; };
function sec(p) { secili = p; $('b-don').disabled = $('b-sil').disabled = !p; }

const DUZEN = {
  1() { ekle('islem', 0, 0, 0); ekle('rakam', 4, .3, -5); ekle('rakam', 17, 4.5, -5); ekle('rakam', 3, .3, -.2); ekle('rakam', 8, 4.5, -.2);
    ekle('rakam', 5, 11, 4.6); ekle('rakam', 18, 16, 4.6); ekle('rakam', 1, 11, 10, 8); },
  2() { ekle('sekil', 62, -5, 2); },
  3() { ekle('kesiraltlik', 0, 0, 0); ekle('kesir', 70, DAIRE[0] + ISU, DAIRE[1], 90); ekle('kesir', 71, 14, -6); ekle('kesir', 72, 14, 5, 12); ekle('kesir', 73, -16, 3); },
  4() { ekle('olcum', 0, 0, 0); }
};
function duzenKur(n) { bosalt(); mesaj3 = ''; DUZEN[n](); $('tarama').innerHTML = ''; }

/* ---------- kurulumlar (sanal kameraya görünmez: katman 1) ---------- */
let kurulum = 'kagit';
const kur = {kagit: new T.Group(), projektor: new T.Group()};
const karton = mat('#b98d5e'), kartonSaydam = mat('#c79c6d', {transparent: true, opacity: .26, side: T.DoubleSide, depthWrite: false});
const koyu = mat('#22282f'), metal = mat('#aeb6bd');
const gozCan = $('goz'), gc = gozCan.getContext('2d', {willReadFrequently: true});
const ekranDoku = new T.CanvasTexture(gozCan); ekranDoku.colorSpace = T.SRGBColorSpace;
{
  const k = kur.kagit;
  k.ust = new T.Group(); k.add(k.ust);
  kutu(48, .4, 36, mat('#c79c6d', {transparent: true, opacity: .5}), 0, .2, 0, k.ust, false);
  kutu(9, 2.6, 3, koyu, 0, 1.8, 0, k.ust);
  const mercek = new T.Mesh(new T.CylinderGeometry(1, 1, 1.2, 24), koyu); mercek.position.y = .5; k.ust.add(mercek);
  k.duvar = [[-24, 0, .4, 36], [24, 0, .4, 36], [0, -18, 48, .4]].map(([x, z, g, d]) => kutu(g, 1, d, kartonSaydam, x, .5, z, k, false));
  k.kose = [[-24, 18], [24, 18], [-24, -18], [24, -18]].map(([x, z]) => kutu(.8, 1, .8, karton, x, .5, z, k));
  // dizüstü: ekranında kameranın gördüğü ve ipuçları
  const l = new T.Group(); l.position.set(46, 0, -14); l.rotation.y = -.5; k.add(l);
  kutu(30, 1.2, 20, mat('#9aa3ab'), 0, .6, 0, l);
  const kapak = new T.Group(); kapak.position.set(0, 1.2, -10); kapak.rotation.x = -.28; l.add(kapak);
  kutu(30, 19, .7, mat('#2b3138'), 0, 9.5, 0, kapak);
  const ek = new T.Mesh(new T.PlaneGeometry(28, 15.75), new T.MeshBasicMaterial({map: ekranDoku})); ek.position.set(0, 10, .4); kapak.add(ek);

  const p = kur.projektor;
  kutu(12, .8, 9, metal, 0, .4, -30, p); p.direk = kutu(2, 1, 2, metal, 0, .5, -30, p);
  p.ust = new T.Group(); p.add(p.ust);
  kutu(2, 2, 40, metal, 0, 6.6, -11, p.ust); kutu(17, .6, 6, metal, 2, 5.2, 0, p.ust);
  kutu(5, 3, 3, koyu, 0, 1.9, 0, p.ust); kutu(9, 8, 9, mat('#e8ebee'), 10, .8, 0, p.ust);
  p.isik = new T.Mesh(new T.ConeGeometry(1, 1, 4, 1, true), new T.MeshBasicMaterial({color: '#ffe9a8', transparent: true, opacity: .07, side: T.DoubleSide, depthWrite: false}));
  p.isik.rotation.y = Math.PI / 4; p.add(p.isik);
  sahne.add(k, p);
}
const alanCizgi = new T.LineSegments(new T.BufferGeometry(), new T.LineBasicMaterial({color: '#ffb52e', transparent: true, opacity: .8}));
sahne.add(alanCizgi);
[kur.kagit, kur.projektor, alanCizgi].forEach(o => o.traverse(q => q.layers.set(1)));

/* ---------- sanal webcam ---------- */
const A = {h: 50, e: 0, k: 0, a: 60, l: 83, c: 1280};
const lux = () => Math.round(10 ** (A.l / 100 * 2 + 1));   // 10 → 16 lx, 83 → 457 lx, 100 → 1000 lx
const gozKam = new T.PerspectiveCamera(36, 16 / 9, 1, 400);
let hedef = null, tampon = null;
function kameraKur() {
  gozKam.fov = 2 * Math.atan(Math.tan(A.a * RAD / 2) * 9 / 16) / RAD;
  gozKam.up.set(0, 0, -1); gozKam.position.set(A.k, A.h, 0); gozKam.lookAt(A.k, 0, A.h * Math.tan(A.e * RAD));
  gozKam.updateProjectionMatrix(); gozKam.updateMatrixWorld(true);
  const w = A.c, h = w * 9 / 16;
  if (!hedef || hedef.width !== w) { hedef?.dispose(); hedef = new T.WebGLRenderTarget(w, h, {samples: 4}); tampon = new Uint8Array(w * h * 4); }
}
const isin = new T.Raycaster(), duzlem = new T.Plane(new T.Vector3(0, 1, 0), 0);
function pikseldenMasaya(x, y) {                          // görüntü pikseli → masa cm
  isin.setFromCamera(new T.Vector2(x / hedef.width * 2 - 1, 1 - y / hedef.height * 2), gozKam);
  const v = isin.ray.intersectPlane(duzlem, new T.Vector3()); return v ? {x: v.x, y: v.z} : null;
}
function masadanPiksele(x, y) { const v = new T.Vector3(x, 0, y).project(gozKam); return {x: (v.x + 1) / 2 * gozCan.width, y: (1 - v.y) / 2 * gozCan.height}; }
const gurultu = new Float32Array(1 << 20);
for (let i = 0; i < gurultu.length; i += 2) { const u = Math.sqrt(-2 * Math.log(1 - Math.random())), v = 2 * Math.PI * Math.random(); gurultu[i] = u * Math.cos(v); gurultu[i + 1] = u * Math.sin(v); }
/* Sahneyi webcam'den çeker; ışığa göre karartır ve sensör gürültüsü ekler. */
function cek() {
  const w = hedef.width, h = hedef.height, g = cizer.shadowMap.autoUpdate;
  yansi.visible = false; cizer.shadowMap.autoUpdate = false;
  cizer.setRenderTarget(hedef); cizer.render(sahne, gozKam); cizer.readRenderTargetPixels(hedef, 0, 0, w, h, tampon); cizer.setRenderTarget(null);
  yansi.visible = kurulum === 'projektor'; cizer.shadowMap.autoUpdate = g;
  const L = lux(), par = .3 + .7 * Math.min(1, L / 250), sig = 2.5 + 95 / Math.sqrt(L);
  const lut = new Uint8ClampedArray(256); for (let i = 0; i < 256; i++) lut[i] = 255 * par * (i / 255) ** (1 / 2.2);
  const im = new ImageData(w, h), d = im.data; let n = Math.random() * gurultu.length | 0;
  for (let y = 0; y < h; y++) {
    let o = y * w * 4, s = (h - 1 - y) * w * 4;
    for (let x = 0; x < w; x++, o += 4, s += 4) {
      const e = gurultu[n = (n + 1) & 0xfffff] * sig;
      d[o] = lut[tampon[s]] + e; d[o + 1] = lut[tampon[s + 1]] + e; d[o + 2] = lut[tampon[s + 2]] + e; d[o + 3] = 255;
    }
  }
  return im;
}
const kenarPx = k => k.reduce((s, p, i) => s + Math.hypot(p.x - k[(i + 1) % 4].x, p.y - k[(i + 1) % 4].y), 0) / 4;
const orta = k => ({x: (k[0].x + k[1].x + k[2].x + k[3].x) / 4, y: (k[0].y + k[1].y + k[2].y + k[3].y) / 4});

/* Kameranın görmesi gereken işaretler: merkezin görüntü içinde olması yeter */
function gercekler() {
  const out = new Map();
  for (const p of parcalar) for (const [id, x, y] of p.isaret) out.set(id, donustur(p, x, y));
  return out;
}
/* Tanıyıcı bir işareti bazen iki kez verir (dış ve iç kenarı); üst üste binenlerden büyüğü kalır */
function tekle(bulunan) {
  const boy = m => Math.hypot(m.corners[1].x - m.corners[0].x, m.corners[1].y - m.corners[0].y), out = [];
  const mrk = m => ({x: m.corners.reduce((t, q) => t + q.x, 0) / 4, y: m.corners.reduce((t, q) => t + q.y, 0) / 4});
  for (const m of [...bulunan].sort((a, b) => boy(b) - boy(a))) {
    const c = mrk(m);
    if (!out.some(o => { const q = mrk(o); return o.id === m.id && Math.hypot(q.x - c.x, q.y - c.y) < boy(o) / 2; })) out.push(m);
  }
  return out;
}
function simOku() {
  const im = cek(), t0 = performance.now(), bul = tekle(detektor.detect(im)), ms = performance.now() - t0;
  const ger = gercekler(), gor = new Map();
  for (const m of bul) if (ger.has(m.id) && !gor.has(m.id)) { const k = m.corners.map(q => pikseldenMasaya(q.x, q.y)); if (k.every(Boolean)) gor.set(m.id, {id: m.id, px: m.corners, k, m: orta(k)}); }
  let hata = 0; for (const [id, g] of gor) { const q = ger.get(id); hata += Math.hypot(g.m.x - q.x, g.m.y - q.y); }
  return {im, ms, toplam: ger.size, gor: [...gor.values()], hata: gor.size ? hata / gor.size * 10 : null};
}

/* ---------- görev mantığı (durumsuz: masada ne varsa ona göre) ---------- */
const BASAMAK = ['Birler', 'Onlar', 'Yüzler', 'Binler'];
const hane = (n, c) => Math.floor(n / 10 ** c) % 10;
const sayiYaz = x => Number.isInteger(x) ? String(x) : x.toFixed(1).replace('.', ',');
let mesaj3 = '';
function coz(n) {
  const cz = [], tur = t => n.filter(k => turBul(k.id) === t);
  const cerceve = (k, renk = SARI, o = 1.25) => cz.push({p: k.k.map(q => [k.m.x + (q.x - k.m.x) * o, k.m.y + (q.y - k.m.y) * o]), renk, kal: .16});
  const uc_ = n.find(k => k.id === ISARETCI);
  if (uc_) { const y = {x: (uc_.k[0].x - uc_.k[3].x) / 3, y: (uc_.k[0].y - uc_.k[3].y) / 3}; cz.push({daire: [uc_.m.x + y.x * 9, uc_.m.y + y.y * 9, .7], renk: MERCAN, kal: .2}); }
  const sk = tur('sekil')[0], alt = n.filter(k => ALTLIK[k.id]), rk = tur('rakam');
  if (sk) return {cz, y: coz2(sk, cz)};
  if (alt.length) return {cz, y: coz3(alt, tur('kesir'), cz)};
  if (rk.length) { rk.forEach(k => cerceve(k)); return {cz, y: coz1(rk, cz)}; }
  if (n.some(k => k.id >= 40 && k.id < 52)) { n.forEach(k => cerceve(k, YESIL, 1.1)); return {cz, y: 'Ölçüm sayfası: ' + n.filter(k => k.id >= 40 && k.id < 52).length + ' / 12 işaret okundu.'}; }
  return {cz, y: 'Masaya bir kart koyun.'};
}
function coz1(ks, cz) {
  const s = [...ks].sort((a, b) => a.m.y - b.m.y), rs = [];
  for (const k of s) { const r = rs.at(-1); if (r && Math.abs(k.m.y - r.at(-1).m.y) < 1.7) r.push(k); else rs.push([k]); }
  rs.forEach(r => r.sort((a, b) => a.m.x - b.m.x));
  if (ks.length > 14 || rs.some(r => r.length > 4)) return ks.length + ' rakam kartı okundu. İşlem için yalnız iki sayının kartlarını alt alta dizin.';
  if (rs.length < 2) return 'İkinci sayıyı birinci sayının altına dizin.';
  const [ua, ub] = rs, a = +ua.map(k => k.id % 10).join(''), b = +ub.map(k => k.id % 10).join('');
  const nb = Math.max(ua.length, ub.length), son = String(a + b).length, ay = ub[0].m.y, uy = ua[0].m.y;
  const sut = [], ara = ua.length > 1 ? (ua.at(-1).m.x - ua[0].m.x) / (ua.length - 1) : ub.length > 1 ? (ub.at(-1).m.x - ub[0].m.x) / (ub.length - 1) : 4.2;
  for (let c = 0; c < 4; c++) { const xs = [ua, ub].map(r => r.at(-1 - c)).filter(Boolean).map(k => k.m.x); sut[c] = xs.length ? xs.reduce((p, q) => p + q) / xs.length : sut[c - 1] - ara; }
  let elde = 0;
  for (let c = 0; c < Math.max(nb, son); c++) {
    const da = hane(a, c), db = hane(b, c), t = da + db + elde, bek = t % 10;
    const k = ks.find(k => k.m.y > ay + 2.4 && Math.abs(k.m.x - sut[c]) < 2.1);
    if (k && k.id % 10 === bek) { elde = Math.floor(t / 10); cz.push({onay: [k.m.x, k.m.y - 2.3]}); continue; }
    const x = sut[c], hy = ay + Math.min(8, Math.max(4.5, ay - uy));   // sonuç satırı, ilk iki satırın aralığı kadar aşağıda
    cz.push({p: dortgen(x - 2.1, uy - 2.3, 4.2, hy - uy + 4.7), renk: SARI, kal: .14, kesik: 1}, {p: dortgen(x - 1.8, hy - 1.75, 3.6, 3.6), renk: SARI, kal: .22, dolgu: 'rgba(255,201,60,.2)'}, {yazi: '?', x, y: hy + .1, b: 1.7, renk: SARI});
    if (elde) cz.push({yazi: '+' + elde, x, y: uy - 3.1, b: 1.2, renk: MERCAN});
    if (t >= 10) cz.push({ok: [[x, uy - 2.7], [x - ara / 2, uy - 4.8], [x - ara, uy - 2.7]], renk: MERCAN, kal: .22});
    if (c >= nb) return 'Elde kalan ' + elde + ' en sola yazılır: sonucun başına ' + elde + ' koyun.';
    const e = elde ? ' + eldeki ' + elde : '';
    return BASAMAK[c] + ' basamağı: ' + da + ' + ' + db + e + ' = ' + t + '. ' + (t >= 10 ? 'On tanesi bir onluk olup sola geçer; sonuca ' + bek + ' koyun.' : 'Sonuca ' + bek + ' koyun.');
  }
  return 'Harika! ' + a + ' + ' + b + ' = ' + (a + b) + '.';
}
function coz2(k, cz) {
  const [ad, cm] = SEKIL[k.id], ex = [(k.k[1].x - k.k[0].x) / 4, (k.k[1].y - k.k[0].y) / 4], ey = [(k.k[3].x - k.k[0].x) / 4, (k.k[3].y - k.k[0].y) / 4];
  const p = cm.map(([a, b]) => [k.m.x + ex[0] * a + ey[0] * b, k.m.y + ex[1] * a + ey[1] * b]), n = p.length;
  const o = [p.reduce((s, v) => s + v[0], 0) / n, p.reduce((s, v) => s + v[1], 0) / n];
  cz.push({p, renk: SARI, kal: .25});
  const kn = cm.map((v, i) => Math.hypot(cm[(i + 1) % n][0] - v[0], cm[(i + 1) % n][1] - v[1]));
  kn.forEach((u, i) => { const q = [(p[i][0] + p[(i + 1) % n][0]) / 2, (p[i][1] + p[(i + 1) % n][1]) / 2], d = Math.hypot(q[0] - o[0], q[1] - o[1]); cz.push({yazi: sayiYaz(u) + ' cm', x: q[0] + (q[0] - o[0]) / d * 2, y: q[1] + (q[1] - o[1]) / d * 1.5, b: 1.2, renk: '#fff'}); });
  const alan = Math.abs(cm.reduce((s, v, i) => s + v[0] * cm[(i + 1) % n][1] - cm[(i + 1) % n][0] * v[1], 0)) / 2;
  return ad + ': çevre ' + sayiYaz(kn.reduce((a, b) => a + b)) + ' cm, alan ' + sayiYaz(alan) + ' birim kare.';
}
function coz3(alt, ks, cz) {
  const k = alt[0], [mx, my] = ALTLIK[k.id];              // altlığın eksenleri: iki işaret varsa ikisinden
  let ex = {x: (k.k[1].x - k.k[0].x) / 3, y: (k.k[1].y - k.k[0].y) / 3};
  if (alt.length === 2) { const [a, b] = alt[0].id === 74 ? alt : [alt[1], alt[0]]; ex = {x: (b.m.y - a.m.y) / 9.6, y: -(b.m.x - a.m.x) / 9.6}; }   // işaretler alt alta, 9,6 cm arayla
  const ey = {x: -ex.y, y: ex.x}, m = {x: k.m.x - ex.x * mx - ey.x * my, y: k.m.y - ex.y * mx - ey.y * my}, o2 = ex.x ** 2 + ex.y ** 2;
  const M = ([x, y]) => [m.x + ex.x * x + ey.x * y, m.y + ex.y * x + ey.y * y];
  const yer = YUVA.map(([a0, a1]) => { const a = (a0 + a1) / 2 * RAD; return [ISU * Math.cos(a), ISU * Math.sin(a)]; }), dolu = new Set();
  let uyari = '';
  for (const q of ks) {
    const dx = q.m.x - m.x, dy = q.m.y - m.y, l = [(dx * ex.x + dy * ex.y) / o2, (dx * ey.x + dy * ey.y) / o2];
    if (Math.hypot(...l) > R * .95) continue;
    const u = yer.map(y => Math.hypot(l[0] - y[0], l[1] - y[1])), i = u.indexOf(Math.min(...u)), ad = KESIR[q.id][0];
    if (ad !== YUVA[i][2]) uyari = ad === '1/3' ? '1/3 parçası bu bütünün hiçbir boşluğuna uymuyor. Başka bir parça seç.' : ad + ' parçası bu boşluğa uymuyor. Boşluk ' + YUVA[i][2] + ' büyüklüğünde.';
    else if (u[i] < R * .25) dolu.add(i); else uyari = 'Doğru boşluk. Parçayı kenarlarına tam oturt.';
  }
  YUVA.forEach(([a0, a1, ad], i) => { cz.push({p: dilim(R, a0, a1).map(M), renk: dolu.has(i) ? YESIL : SARI, kal: dolu.has(i) ? .3 : .16}); if (!dolu.has(i)) { const [x, y] = M(yer[i]); cz.push({yazi: ad, x, y, b: 1.4, renk: SARI}); } });
  if (dolu.size === 3) { const [x, y] = M([0, R + 1.4]); cz.push({yazi: '1/2 + 1/4 + 1/4 = 1', x, y, b: 1.3, renk: YESIL}); return 'Harika! Parçalar bütünü tamamladı: 1/2 + 1/4 + 1/4 = 1.'; }
  return uyari || 'Bütünü tamamlayacak parçaları boşluklara yerleştir. (' + dolu.size + ' / 3)';
}

/* Santimetre cinsinden çizim listesini bir tuvale aktarır; N: cm → piksel, s: piksel / cm */
function ciz(c, liste, N, s) {
  const P = v => { const q = N(v[0], v[1]); return [q.x, q.y]; };
  c.lineJoin = 'round';
  for (const o of liste) {
    c.strokeStyle = o.renk; c.lineWidth = (o.kal || .2) * s; c.setLineDash(o.kesik ? [.5 * s, .4 * s] : []);
    if (o.p) { yol(c, o.p.map(P)); if (o.dolgu) { c.fillStyle = o.dolgu; c.fill(); } c.stroke(); }
    if (o.daire) { const [x, y] = P(o.daire); c.beginPath(); c.arc(x, y, o.daire[2] * s, 0, 7); c.stroke(); }
    if (o.onay) { const [x, y] = P(o.onay); c.strokeStyle = YESIL; c.lineWidth = .4 * s; yol(c, [[x - .9 * s, y], [x - .2 * s, y + .7 * s], [x + s, y - .8 * s]], false); c.stroke(); }
    if (o.ok) { const [a, k, b] = o.ok.map(P); c.beginPath(); c.moveTo(...a); c.quadraticCurveTo(...k, ...b); c.stroke(); yol(c, [[b[0] + .2 * s, b[1] - .9 * s], b, [b[0] + s, b[1] - .3 * s]], false); c.stroke(); }
    if (o.yazi) { const [x, y] = P([o.x, o.y]); c.font = '700 ' + o.b * s + 'px Lexend, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = .28 * s; c.strokeStyle = 'rgba(12,17,22,.85)'; c.strokeText(o.yazi, x, y); c.fillStyle = o.renk; c.fillText(o.yazi, x, y); }
  }
  c.setLineDash([]);
}

/* ---------- kaynaklar ---------- */
let kaynak = 'sim', sonuc = null, taramada = false;
const yonerge = m => { if ($('yon').textContent !== m) $('yon').textContent = m; };
const uyar = m => { $('uyari').textContent = m || ''; $('uyari').hidden = !m; };
function olculer(r) {
  $('o-tan').textContent = r.gor.length + (r.toplam === null ? '' : ' / ' + r.toplam);
  $('o-hata').textContent = r.hata === null || r.hata === undefined ? '–' : r.hata.toFixed(1).replace('.', ',') + ' mm';
  $('o-px').textContent = r.gor.length ? Math.round(Math.min(...r.gor.map(g => kenarPx(g.px)))) + ' px' : '–';
  $('o-ms').textContent = r.ms === null ? '–' : Math.round(r.ms) + ' ms';
}
function yansit(cz) {
  yc.setTransform(1, 0, 0, 1, 0, 0); yc.clearRect(0, 0, yCan.width, yCan.height);
  if (kurulum === 'projektor') ciz(yc, cz, (x, y) => ({x: (x + YG / 2) * YPX, y: (y + YD / 2) * YPX}), YPX);
  yDoku.needsUpdate = true;
}
function simAdim() {
  const r = sonuc = simOku(), {cz, y} = coz(r.gor);
  gozCan.width = r.im.width; gozCan.height = r.im.height; gc.putImageData(r.im, 0, 0);
  const s = Math.hypot(masadanPiksele(1, 0).x - masadanPiksele(0, 0).x, 0) || 20;
  if (kurulum === 'kagit') ciz(gc, cz, masadanPiksele, s);
  else r.gor.forEach(g => { gc.strokeStyle = YESIL; gc.lineWidth = gozCan.width / 320; yol(gc, g.px.map(p => [p.x, p.y])); gc.stroke(); });
  ekranYenile(); yansit(cz); yonerge(r.gor.length ? y : 'Kamera hiçbir işareti okuyamıyor. Yüksekliği, görüş açısını veya ışığı değiştirin.'); olculer(r);
}
let ekranBoy = 0;
function ekranYenile() { if (ekranBoy !== gozCan.width) { ekranDoku.dispose(); ekranBoy = gozCan.width; } ekranDoku.needsUpdate = true; }

/* Canlı: gerçek işaretlerin pikselini, bilinen işaret boyundan santimetreye çevirip 3B masaya yansıtır */
let canliOlcek = 0;
function canliUygula(isaretler, w, h, ms, disYonerge) {
  const v = isaretler.filter(m => turBul(m.id) || ALTLIK[m.id] || (m.id >= 40 && m.id < 52));
  if (v.length) { const o = v.map(m => kenarPx(m.px) / isaretBoyu(m.id)).sort((a, b) => a - b)[v.length >> 1]; canliOlcek = canliOlcek ? canliOlcek * .8 + o * .2 : o; }
  const s = canliOlcek || 20, gor = v.map(m => { const k = m.px.map(p => ({x: (p.x - w / 2) / s, y: (p.y - h / 2) / s})); return {...m, k, m: orta(k)}; });
  const gorunen = new Set();
  for (const g of gor) {
    const tur = turBul(g.id), don = Math.atan2(g.k[1].y - g.k[0].y, g.k[1].x - g.k[0].x) / RAD;
    if (tur) { const p = parcalar.find(p => p.id === g.id && p.tur === tur) || ekle(tur, g.id, 0, 0); koy(p, g.m.x, g.m.y, don); gorunen.add(p); }
    else {                                                 // altlık veya ölçüm sayfası: işaretin sayfadaki yerinden
      const t = ALTLIK[g.id] ? 'kesiraltlik' : 'olcum', p = parcalar.find(p => p.tur === t) || ekle(t, 0, 0, 0);
      if (gorunen.has(p)) continue;
      const [, x, y] = p.isaret.find(i => i[0] === g.id), c = Math.cos(don * RAD), q = Math.sin(don * RAD);
      koy(p, g.m.x - c * x + q * y, g.m.y - q * x - c * y, don); gorunen.add(p);
    }
  }
  for (const p of [...parcalar]) { if (gorunen.has(p)) p.kayip = 0; else if ((p.kayip = (p.kayip || 0) + 1) > 6) kaldir(p); }
  const {cz, y} = coz(gor); yansit(cz);
  yonerge(disYonerge || y); olculer({gor, toplam: null, hata: null, ms});
  return {cz, N: (x, y) => ({x: x * s + w / 2, y: y * s + h / 2}), s};
}
const video = Object.assign(document.createElement('video'), {playsInline: true, muted: true});
let akis = null;
const hatirla = v => { try { v ? sessionStorage.setItem('ikiz-kaynak', v) : sessionStorage.removeItem('ikiz-kaynak'); } catch (e) { /* depolama kapalı olabilir */ } };
/* Tek fotoğraftan okuma: kamera izni gerekmez, telefonda Claude uygulamasında da çalışır */
async function fotoOku(dosya) {
  const im = new Image(), adres = URL.createObjectURL(dosya);
  try {
    im.src = adres; await im.decode();
    akis?.getTracks().forEach(t => t.stop()); akis = null;
    const o = Math.min(1, 1600 / Math.max(im.naturalWidth, im.naturalHeight)), w = Math.round(im.naturalWidth * o), h = Math.round(im.naturalHeight * o);
    const foto = Object.assign(document.createElement('canvas'), {width: w, height: h});
    foto.getContext('2d').drawImage(im, 0, 0, w, h);
    bosalt(); mesaj3 = ''; canliOlcek = 0; uyar('');
    const n = kareIsle(foto, w, h); $('goz-ad').textContent = 'Fotoğraf';
    if (!n) uyar('Fotoğrafta kart bulunamadı. Kartlara yaklaşın, tepeden ve net çekin; siyah karelerin çevresindeki beyaz boşluk görünsün.');
  } catch (e) { uyar('Fotoğraf açılamadı. JPEG veya PNG bir fotoğraf seçin.'); }
  finally { URL.revokeObjectURL(adres); }
}
function kareIsle(kay, w, h) {
  gozCan.width = w; gozCan.height = h; gc.drawImage(kay, 0, 0, w, h);
  const t0 = performance.now(), b = tekle(detektor.detect(gc.getImageData(0, 0, w, h))), ms = performance.now() - t0;
  const r = canliUygula(b.map(m => ({id: m.id, px: m.corners})), w, h, ms);
  ciz(gc, r.cz, r.N, r.s); ekranYenile();
  return b.length;
}
async function kameraAc(id) {
  try {
    akis?.getTracks().forEach(t => t.stop());
    akis = null;
    // Telefonda arka kamera istenir; bilgisayarda bu tercih etkisizdir
    akis = await navigator.mediaDevices.getUserMedia({video: {width: {ideal: 1280}, height: {ideal: 720}, ...(id ? {deviceId: {exact: id}} : {facingMode: {ideal: 'environment'}})}});
    hatirla('');
    video.srcObject = akis; await video.play(); uyar(''); $('goz-ad').textContent = 'Gerçek kamera';
    const cihaz = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput'), simdiki = akis.getVideoTracks()[0].getSettings().deviceId;
    $('kam-sec').replaceChildren(...cihaz.map((d, i) => Object.assign(document.createElement('option'), {value: d.deviceId, textContent: d.label || 'Kamera ' + (i + 1), selected: d.deviceId === simdiki})));
    $('kam-sec').hidden = cihaz.length < 2;
  } catch (e) {
    akis = null;
    // Claude içinde izin verilince sayfa yenilenir; dönünce kamera sekmesi açılsın
    if (e.name === 'NotAllowedError') hatirla('kamera');
    uyar('Kamera burada açılamadı. İzin verdiyseniz "Kamerayı aç" düğmesine bir kez daha basın. Yine açılmazsa "Fotoğraf çek veya seç" düğmesini kullanın.');
  }
}
function kameraAdim() {
  if (!akis || video.readyState < 2) return;
  kareIsle(video, video.videoWidth, video.videoHeight);
}
let pyBekle = false;
async function pythonAdim() {
  if (pyBekle) return; pyBekle = true;
  try {
    const d = await (await fetch(location.port === '8770' ? '/durum' : 'http://localhost:8770/durum', {cache: 'no-store'})).json();
    if (kaynak !== 'python') return;
    if (!d.hazir) { $('py-durum').textContent = 'Bağlandı, ilk kare bekleniyor…'; return; }
    const eski = Date.now() / 1000 - d.zaman > 3;
    $('py-durum').textContent = eski ? 'Yayın durdu: program kapanmış olabilir.' : 'Canlı · Görev ' + d.gorev + ' · ipucu düzeyi ' + d.duzey + ' · ' + String(d.fps).replace('.', ',') + ' kare/sn';
    gozCan.width = d.genislik; gozCan.height = d.yukseklik; gc.fillStyle = '#f1efe9'; gc.fillRect(0, 0, gozCan.width, gozCan.height);
    const r = canliUygula(d.nesneler.map(n => ({id: n.kimlik, px: n.koseler.map(([x, y]) => ({x, y}))})), d.genislik, d.yukseklik, null, d.yonerge);
    d.nesneler.forEach(n => { yol(gc, n.koseler); gc.fillStyle = '#20262d'; gc.fill(); });
    ciz(gc, r.cz, r.N, r.s); ekranYenile(); uyar('');
  } catch (e) { if (kaynak === 'python') $('py-durum').textContent = 'Python yayını bulunamadı.'; }
  finally { pyBekle = false; }
}
function kaynakSec(k) {
  kaynak = k; canliOlcek = 0; uyar('');
  if (k !== 'kamera' && akis) { akis.getTracks().forEach(t => t.stop()); akis = null; }
  document.querySelectorAll('[data-kaynak]').forEach(b => b.setAttribute('aria-pressed', b.dataset.kaynak === k));
  document.querySelectorAll('[data-sim]').forEach(b => b.hidden = k !== 'sim');
  $('k-canli').hidden = k === 'sim'; $('canli-kamera').hidden = k !== 'kamera'; $('canli-python').hidden = k !== 'python';
  $('goz-ad').textContent = {sim: 'Sanal webcam\'in gördüğü', kamera: 'Gerçek kamera', python: 'Python\'dan gelen konumlar (görüntü aktarılmaz)'}[k];
  $('o-hata-ad').parentNode.hidden = k !== 'sim'; $('o-alan').hidden = k !== 'sim'; alanCizgi.visible = k === 'sim';
  sec(null);
  if (k === 'sim') duzenKur(1); else { bosalt(); yansit([]); gc.fillStyle = '#0c1116'; gc.fillRect(0, 0, gozCan.width, gozCan.height); ekranYenile(); yonerge(k === 'kamera' ? 'Kamerayı açın ve kâğıdı kameraya gösterin.' : 'Python yayını bekleniyor.'); olculer({gor: [], toplam: null, ms: null}); }
}

/* ---------- yükseklik denemesi ---------- */
async function tara() {
  if (taramada) return; taramada = true; $('b-tara').disabled = true;
  const eski = A.h, kutular = $('tarama'), sonuclar = []; kutular.innerHTML = '';
  for (let h = 30; h <= 80; h += 5) {
    A.h = h; kameraKur(); let oran = 0, hata = 0, say = 0;
    for (let i = 0; i < 3; i++) { const r = simOku(); oran += r.gor.length / Math.max(1, r.toplam) / 3; if (r.hata !== null) { hata += r.hata; say++; } }
    sonuclar.push({h, oran, hata: say ? hata / say : null});
    const d = document.createElement('div'); d.className = 'bar' + (Math.abs(h - eski) < 2.5 ? ' simdi' : '');
    d.innerHTML = '<span>' + h + ' cm</span><i><b style="width:' + oran * 100 + '%"></b></i><span>%' + Math.round(oran * 100) + (say ? ' · ' + (hata / say).toFixed(1).replace('.', ',') + ' mm' : '') + '</span>';
    kutular.append(d); await new Promise(r => setTimeout(r, 0));
  }
  const iyi = sonuclar.filter(s => s.oran > .999).map(s => s.h);
  $('tarama-not').textContent = iyi.length ? 'Tüm işaretler ' + (iyi.length > 1 ? iyi[0] + '–' + iyi.at(-1) : iyi[0]) + ' cm' + (iyi.length > 1 && iyi.at(-1) - iyi[0] !== (iyi.length - 1) * 5 ? ' arasında (bazı ara değerler hariç)' : '') + ' okundu. Çubuk: okunan işaret oranı; sağda ortalama konum hatası.' : 'Bu ayarlarla hiçbir yükseklikte tüm işaretler okunmadı. Işığı, görüş açısını veya çözünürlüğü değiştirin.';
  A.h = eski; kameraKur(); taramada = false; $('b-tara').disabled = false;
  return sonuclar;
}

/* ---------- arayüz ---------- */
function ayarla() {
  A.h = +$('s-h').value; A.e = +$('s-e').value; A.k = +$('s-k').value; A.a = +$('s-a').value; A.l = +$('s-l').value; A.c = +$('s-c').value;
  $('v-h').textContent = A.h + ' cm'; $('v-e').textContent = A.e + '°'; $('v-k').textContent = A.k + ' cm'; $('v-a').textContent = A.a + '°';
  const L = lux(); $('v-l').textContent = L + ' lüks · ' + (L < 80 ? 'loş' : L < 300 ? 'ev' : L < 650 ? 'sınıf' : 'gün ışığı');
  kameraKur();
  const k = kur.kagit, p = kur.projektor;
  k.ust.position.set(A.k, A.h - .4, 0); k.duvar.concat(k.kose).forEach(d => { d.scale.y = A.h; d.position.y = A.h / 2; }); k.duvar.concat(k.kose).forEach((d, i) => d.position.x = [-24, 24, 0, -24, 24, -24, 24][i] + A.k);
  p.ust.position.set(A.k, A.h, 0); p.direk.scale.y = A.h + 7; p.direk.position.set(A.k, (A.h + 7) / 2, -30); p.children[0].position.x = A.k;
  p.isik.scale.set(A.h * .6, A.h - 3, A.h * .36); p.isik.position.set(A.k + 5, (A.h - 3) / 2, 0);
  k.visible = kurulum === 'kagit'; p.visible = yansi.visible = kurulum === 'projektor';
  const w = hedef.width, h = hedef.height, q = [[0, 0], [w, 0], [w, h], [0, h]].map(([x, y]) => pikseldenMasaya(x, y)), v = [];
  if (q.every(Boolean)) {
    q.forEach((a, i) => { const b = q[(i + 1) % 4]; v.push(a.x, .3, a.y, b.x, .3, b.y, A.k, A.h, 0, a.x, .3, a.y); });
    const g = Math.hypot(q[1].x - q[0].x, q[1].y - q[0].y), g2 = Math.hypot(q[2].x - q[3].x, q[2].y - q[3].y), d = Math.abs(q[3].y - q[0].y);
    const sig = [[-10.5, -14.85], [10.5, -14.85], [10.5, 14.85], [-10.5, 14.85]].every(([x, y]) => { const r = new T.Vector3(x, 0, y).project(gozKam); return Math.abs(r.x) <= 1 && Math.abs(r.y) <= 1; });
    $('o-alan').textContent = 'Görülen alan yaklaşık ' + Math.round((g + g2) / 2) + ' × ' + Math.round(d) + ' cm. ' + (sig ? 'Ortaya konan A4 kâğıt tam sığıyor.' : 'Ortaya konan A4 kâğıt sığmıyor; kamerayı yükseltin.');
  }
  alanCizgi.geometry.dispose(); alanCizgi.geometry = new T.BufferGeometry().setAttribute('position', new T.Float32BufferAttribute(v, 3));
}
['s-h', 's-e', 's-k', 's-a', 's-l', 's-c'].forEach(i => $(i).addEventListener('input', ayarla));
$('b-sifir').addEventListener('click', () => { Object.entries({'s-h': 50, 's-e': 0, 's-k': 0, 's-a': 60, 's-l': 83, 's-c': 1280}).forEach(([k, v]) => $(k).value = v); ayarla(); });
document.querySelectorAll('[data-kur]').forEach(b => b.addEventListener('click', () => { kurulum = b.dataset.kur; document.querySelectorAll('[data-kur]').forEach(q => q.setAttribute('aria-pressed', q === b)); ayarla(); }));
document.querySelectorAll('[data-kaynak]').forEach(b => b.addEventListener('click', () => kaynakSec(b.dataset.kaynak)));
document.querySelectorAll('[data-duzen]').forEach(b => b.addEventListener('click', () => duzenKur(+b.dataset.duzen)));
for (let r = 0; r < 10; r++) { const b = document.createElement('button'); b.textContent = r; b.setAttribute('aria-label', r + ' kartı ekle'); b.addEventListener('click', () => { const id = [0, 1, 2].map(k => k * 10 + r).find(i => !parcalar.some(p => p.tur === 'rakam' && p.id === i)); if (id === undefined) return uyar('Her rakamdan 3 kart basılıyor; hepsi masada.'); uyar(''); sec(ekle('rakam', id, 16 + (sayac % 2) * 7, 12)); }); $('rakamlar').append(b); }
$('b-isaretci').addEventListener('click', () => { const p = parcalar.find(p => p.tur === 'isaretci'); sec(p || ekle('isaretci', ISARETCI, -15, 8)); });
$('b-don').addEventListener('click', () => { if (secili) { secili.don = (secili.don + 15) % 360; yerles(secili); } });
$('b-sil').addEventListener('click', () => { if (secili) kaldir(secili); });
$('b-tara').addEventListener('click', tara);
$('b-kam').addEventListener('click', () => { bosalt(); kameraAc($('kam-sec').value); });
$('b-foto').addEventListener('click', () => $('foto').click());
$('foto').addEventListener('change', e => { const d = e.target.files[0]; e.target.value = ''; if (d) fotoOku(d); });
$('kam-sec').addEventListener('change', e => kameraAc(e.target.value));

/* bakış ve sürükleme */
const kam = new T.PerspectiveCamera(38, 1, 1, 900); kam.layers.enableAll();
const B = {yat: .55, dik: .62, uz: 150, hx: 6, hy: 12, hz: 0};
const BAKIS = {genel: {yat: .55, dik: .62, uz: 150, hx: 8, hy: 14, hz: 0}, ogrenci: {yat: 0, dik: .58, uz: 92, hx: 0, hy: 6, hz: 0}, tepe: {yat: 0, dik: 1.54, uz: 88, hx: 0, hy: 0, hz: 0}};
document.querySelectorAll('[data-bak]').forEach(b => b.addEventListener('click', () => Object.assign(B, BAKIS[b.dataset.bak])));
const fare = new T.Vector2(), isn = new T.Raycaster(); isn.layers.enableAll();
let tut = null; const parmak = new Map();
function masaNoktasi(e) { const r = uc.getBoundingClientRect(); fare.set((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2); isn.setFromCamera(fare, kam); return isn.ray.intersectPlane(duzlem, new T.Vector3()); }
function icinde(p, v) {
  const c = Math.cos(p.don * RAD), s = Math.sin(p.don * RAD), dx = v.x - p.x, dy = v.z - p.z, x = c * dx + s * dy, y = -s * dx + c * dy; let ic = false;
  for (let i = 0, j = p.hat.length - 1; i < p.hat.length; j = i++) { const [a, b] = p.hat[i], [q, r] = p.hat[j]; if ((b > y) !== (r > y) && x < (q - a) * (y - b) / (r - b) + a) ic = !ic; }
  return ic;
}
uc.addEventListener('pointerdown', e => {
  uc.setPointerCapture(e.pointerId); parmak.set(e.pointerId, {x: e.clientX, y: e.clientY});
  const v = masaNoktasi(e), oncelik = p => (p.tur === 'isaretci' ? 1e6 : p.altlik ? -1e6 : 0) + p.sira;
  const p = kaynak === 'sim' && v && parmak.size === 1 ? parcalar.filter(p => icinde(p, v)).sort((a, b) => oncelik(b) - oncelik(a))[0] : null;
  sec(p || null); tut = p ? {p, dx: p.x - v.x, dz: p.z - v.z} : null;
  if (p && !p.altlik) p.sira = ++sayac;
});
uc.addEventListener('pointermove', e => {
  const o = parmak.get(e.pointerId); if (!o) return;
  if (tut) { const v = masaNoktasi(e); if (v) { koy(tut.p, Math.max(-60, Math.min(60, v.x + tut.dx)), Math.max(-34, Math.min(34, v.z + tut.dz)), tut.p.don); if (!tut.p.altlik) tut.p.m.position.y = 1; } }
  else if (parmak.size === 1) { B.yat -= (e.clientX - o.x) * .006; B.dik = Math.max(.12, Math.min(1.54, B.dik + (e.clientY - o.y) * .006)); }
  else { const d = q => { const [a, b] = [...q.values()]; return Math.hypot(a.x - b.x, a.y - b.y); }, once = d(parmak); parmak.set(e.pointerId, {x: e.clientX, y: e.clientY}); B.uz = Math.max(40, Math.min(300, B.uz * once / Math.max(1, d(parmak)))); }
  parmak.set(e.pointerId, {x: e.clientX, y: e.clientY});
});
const birak = e => { parmak.delete(e.pointerId); if (tut) { yerles(tut.p); tut = null; } };
uc.addEventListener('pointerup', birak); uc.addEventListener('pointercancel', birak);
uc.addEventListener('wheel', e => { e.preventDefault(); B.uz = Math.max(40, Math.min(300, B.uz * (1 + e.deltaY * .001))); }, {passive: false});
uc.addEventListener('keydown', e => {
  const y = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[e.key];
  if (y) { e.preventDefault(); if (secili) koy(secili, secili.x + y[0], secili.z + y[1], secili.don); else { B.yat += y[0] * .1; B.dik = Math.max(.12, Math.min(1.54, B.dik - y[1] * .1)); } }
  if (e.key === 'r' && secili) $('b-don').click();
  if ((e.key === 'Delete' || e.key === 'Backspace') && secili) kaldir(secili);
});

let sonAdim = 0;
function dongu(t) {
  requestAnimationFrame(dongu);
  if (taramada || document.hidden) return;
  const g = uc.clientWidth, h = uc.clientHeight, o = cizer.getPixelRatio();
  if (uc.width !== Math.floor(g * o) || uc.height !== Math.floor(h * o)) { cizer.setSize(g, h, false); }
  if (t - sonAdim > 160) { sonAdim = t; if (kaynak === 'sim') simAdim(); else if (kaynak === 'kamera') kameraAdim(); else pythonAdim(); }
  kam.aspect = g / h; const u = B.uz * Math.max(1, 1.25 / kam.aspect);
  kam.position.set(B.hx + u * Math.cos(B.dik) * Math.sin(B.yat), B.hy + u * Math.sin(B.dik), B.hz + u * Math.cos(B.dik) * Math.cos(B.yat));
  kam.lookAt(B.hx, B.hy, B.hz); kam.updateProjectionMatrix(); cizer.render(sahne, kam);
}
ayarla(); $('v-h');
Object.assign(B, BAKIS.genel);
cizer.shadowMap.needsUpdate = true;
let istek = new URLSearchParams(location.search).get('canli');
try { istek ||= sessionStorage.getItem('ikiz-kaynak'); } catch (e) { /* depolama kapalı olabilir */ }
hatirla('');
if (istek === 'python' || istek === 'kamera') kaynakSec(istek); else duzenKur(1);
if (document.fonts?.load) document.fonts.load('700 20px Lexend').then(() => { if (kaynak === 'sim' && sayac < 12) duzenKur(1); }).catch(() => {});
requestAnimationFrame(dongu);
window.IKIZ = {A, ayarla, tara, coz, duzenKur, koy, simOku, kameraKur, get parcalar() { return parcalar; }, get sonuc() { return sonuc; }};
}
