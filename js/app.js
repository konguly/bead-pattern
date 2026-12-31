// 拚豆產生器 主程式
import { loadPalette, savePalette, defaultPalette, paletteLabs, nearest, rgbToLab, hexToRgb, parsePaletteText } from './palette.js?v=7';
import { ready } from './font.js?v=7';
import { buildTextGrid, unifontOk } from './text.js?v=7';
import { buildImageGrid, drawCrop, cropRect, boardBlocks } from './image.js?v=7';
import { drawGrid, numberMargin, exportCanvas, buildPrint, countColors, sizeText, esc } from './render.js?v=7';
import { GALLERY } from './gallery.js?v=7';

function $(id) { return document.getElementById(id); }
function store(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { } }
function load(k, d) { try { var s = localStorage.getItem(k); if (s) return Object.assign({}, d, JSON.parse(s)); } catch (e) { } return d; }

var isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent) ||
  (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);

function clampSize(v, d) { v = Math.round(+v); return isFinite(v) && v >= 4 ? Math.min(150, v) : d; }
var S = {
  tab: 'text', mode: 'text', view: 'flat', codes: true,
  pal: loadPalette(), labs: null, enabled: [],
  text: load('bead.text', { txt: '拚豆', size: 16, font: 'unifont', dir: 'h', fg: -2, bg: -2, per: 0, gap: 0, bold: false, narrow: false }),
  io: load('bead.img', { sampling: 'edge', w: 29, h: 29, max: 12, fill: -1, removeBg: false, tol: 12, bright: 0, contrast: 0, sat: 0, denoise: false, dither: false }),
  gal: load('bead.gal', { cat: 'all', item: 0, scale: 1, fill: -1 }),
  img: null, crop: { zoom: 1, cx: 0.5, cy: 0.5 }, galMap: null,
  grid: null, big: false, editing: false, brush: -1, undo: [],
  gen: 0, blob: null, blobVer: -1, ver: 0
};

/* ---------- 色盤 ---------- */
function findCode(code, fallback) {
  for (var i = 0; i < S.pal.length; i++) if (S.pal[i].code === code) return i;
  return fallback;
}
function refreshPalette() {
  S.labs = paletteLabs(S.pal);
  S.enabled = [];
  S.pal.forEach(function (c, i) { if (c.on) S.enabled.push(i); });
  if (!S.enabled.length) S.enabled = S.pal.map(function (c, i) { return i; });
  // 預設字用最深的顏色、底用最淺的顏色
  var dark = S.enabled[0], light = S.enabled[0];
  S.enabled.forEach(function (i) { if (S.labs[i][0] < S.labs[dark][0]) dark = i; if (S.labs[i][0] > S.labs[light][0]) light = i; });
  if (S.text.fg < 0 || S.text.fg >= S.pal.length) S.text.fg = findCode('06', dark);
  if (S.text.bg === -2 || S.text.bg >= S.pal.length) S.text.bg = findCode('01', light === dark ? -1 : light);
  if (S.io.fill >= S.pal.length) S.io.fill = -1;
  if (S.gal.fill >= S.pal.length) S.gal.fill = -1;
  S.galMap = null;
  fillSelects();
}
function colorOptions(sel, withNone, value) {
  var html = withNone ? '<option value="-1">不放豆（空白）</option>' : '';
  var list = S.enabled.slice();
  if (value >= 0 && list.indexOf(value) < 0) list.unshift(value);
  list.forEach(function (i) {
    var c = S.pal[i];
    html += '<option value="' + i + '">' + esc(c.code + ' ' + c.name) + '</option>';
  });
  sel.innerHTML = html;
  sel.value = String(value);
}
function fillSelects() {
  colorOptions($('tFg'), false, S.text.fg);
  colorOptions($('tBg'), true, S.text.bg);
  colorOptions($('iFill'), true, S.io.fill);
  colorOptions($('gFill'), true, S.gal.fill);
  var m = $('iMax'), n = Math.max(2, S.enabled.length), html = '';
  for (var k = 2; k <= n; k++) html += '<option value="' + k + '">' + k + ' 色</option>';
  m.innerHTML = html;
  m.value = String(Math.min(S.io.max, n));
}
function colorToIdx(rgb) { return nearest(rgbToLab(rgb[0], rgb[1], rgb[2]), S.labs, S.enabled); }

/* ---------- 產生 ---------- */
function genText() {
  var t = S.text, token = ++S.gen;
  store('bead.text', t);
  var txt = t.txt;
  if (!txt.trim()) { setGrid(null, '請先輸入文字'); return; }
  ready(txt).then(function () {
    if (token !== S.gen) return;
    var g = buildTextGrid(txt, {
      size: +t.size, font: t.font, bold: t.bold, narrowLatin: t.narrow, perLine: +t.per, gap: +t.gap,
      vertical: t.dir === 'v', fg: +t.fg, bg: +t.bg, colorToIdx: colorToIdx
    });
    setGrid(g, '請先輸入文字');
  });
}
function genImage() {
  store('bead.img', S.io);
  if (!S.img) { setGrid(null, '請先選一張圖片'); return; }
  var o = S.io;
  var g = buildImageGrid(S.img, S.crop, +o.w, +o.h, {
    sampling: o.sampling, maxColors: +o.max, dither: o.dither, removeBg: o.removeBg, bgTol: +o.tol,
    bright: +o.bright, contrast: +o.contrast, sat: +o.sat, denoise: o.denoise, fill: +o.fill
  }, { labs: S.labs, enabled: S.enabled });
  setGrid(g);
}
/* ---------- 圖庫 ---------- */
function galleryMap() {
  if (S.galMap) return S.galMap;
  var m = {};
  Object.keys(GALLERY.colors).forEach(function (ch) { m[ch] = colorToIdx(hexToRgb(GALLERY.colors[ch])); });
  return (S.galMap = m);
}
var HD = {}, SIZE_NAMES = { 1: '簡單', 2: '精細', 3: '超精細' };
// 精細版是另外重新畫的（不是把豆子放大），選到時才下載
function loadHD(k) {
  if (HD[k]) return;
  HD[k] = { rows: null };
  fetch('js/gallery-x' + k + '.json?v=7').then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) { HD[k].rows = d; if (S.mode === 'gallery' && +S.gal.scale === k) regen(); })
    .catch(function () { HD[k] = null; if (S.mode === 'gallery' && +S.gal.scale === k) setGrid(null, '精細版下載失敗，請確認網路後再選一次大小。'); });
}
function genGallery() {
  store('bead.gal', S.gal);
  var i = GALLERY.items[S.gal.item] ? S.gal.item : 0, it = GALLERY.items[i], n = it.rows.length;
  var k = Math.max(1, Math.min(3, +S.gal.scale)), map = galleryMap();
  Array.prototype.forEach.call($('gScale').options, function (o) { o.textContent = SIZE_NAMES[o.value] + '（' + n * o.value + ' × ' + n * o.value + '）'; });
  if (k > 1) loadHD(k);
  var rows = k === 1 ? it.rows : (HD[k] && HD[k].rows && HD[k].rows[i]);
  if (!rows) { setGrid(null, '正在載入精細版…'); return; }
  var H = rows.length, W = rows[0].length, cells = new Int16Array(W * H);
  for (var r = 0; r < H; r++) for (var c = 0; c < W; c++) {
    var ch = rows[r].charAt(c);
    cells[r * W + c] = ch === '.' ? +S.gal.fill : map[ch];
  }
  setGrid({ w: W, h: H, cells: cells, blocks: boardBlocks(W, H), kind: 'gallery', name: it.name });
}
var CATS = [['all', '全部'], ['monster', '萌萌小怪獸'], ['block', '方塊小人'], ['animal', '動物'], ['food', '食物'], ['fest', '節慶'], ['nature', '自然風景']];
var thumbs = null;
function thumb(it) {
  var c = document.createElement('canvas'), h = it.rows.length, w = it.rows[0].length;
  c.width = w * 6; c.height = h * 6;
  var ctx = c.getContext('2d');
  it.rows.forEach(function (row, y) {
    for (var x = 0; x < w; x++) {
      var ch = row.charAt(x);
      if (ch === '.') continue;
      ctx.fillStyle = GALLERY.colors[ch]; ctx.fillRect(x * 6, y * 6, 6, 6);
    }
  });
  return c.toDataURL();
}
function drawGallery() {
  if (!thumbs) thumbs = GALLERY.items.map(thumb);
  $('gCats').innerHTML = CATS.map(function (c) {
    return '<button type="button" data-cat="' + c[0] + '"' + (S.gal.cat === c[0] ? ' class="on"' : '') + '>' + c[1] + '</button>';
  }).join('');
  var html = '';
  GALLERY.items.forEach(function (it, i) {
    if (S.gal.cat !== 'all' && it.cat !== S.gal.cat) return;
    html += '<button type="button" class="gItem' + (i === S.gal.item ? ' on' : '') + '" data-i="' + i + '"><img src="' + thumbs[i] + '" alt=""><span>' + esc(it.name) + '</span></button>';
  });
  $('gList').innerHTML = html;
}
function bindGallery() {
  $('gScale').value = String(S.gal.scale);
  $('gCats').addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    S.gal.cat = b.getAttribute('data-cat');
    store('bead.gal', S.gal);
    drawGallery();
  });
  $('gList').addEventListener('click', function (e) {
    var b = e.target.closest('.gItem');
    if (!b) return;
    S.gal.item = +b.getAttribute('data-i');
    drawGallery();
    regen();
  });
  $('gScale').addEventListener('change', function () { S.gal.scale = +this.value; regen(); });
  $('gFill').addEventListener('change', function () { S.gal.fill = +this.value; regen(); });
}

var raf = 0;
function regen() {
  if (raf) return;
  raf = requestAnimationFrame(function () {
    raf = 0;
    if (S.mode === 'text') genText(); else if (S.mode === 'gallery') genGallery(); else genImage();
  });
}

function setGrid(g, emptyMsg) {
  S.grid = g;
  S.undo = [];
  $('emptyMsg').hidden = !!g;
  $('emptyMsg').textContent = g ? '' : (emptyMsg || '');
  render();
}

/* ---------- 顯示 ---------- */
var view = $('view'), layout = null, BIG = 16, fitCell = 40;
function setBig(on) {
  if (S.big === on) return;
  S.big = on;
  drawView();
  var w = $('gridWrap');
  w.scrollLeft = on ? (w.scrollWidth - w.clientWidth) / 2 : 0;
}

function render() {
  S.ver++;
  var g = S.grid;
  $('gridWrap').hidden = !g;
  if (!g) $('zoomBtn').hidden = true;
  $('sizeInfo').textContent = g ? sizeText(g) + '（每顆 2.6 mm）' : '';
  drawView();
  drawLegend();
  if (S.editing) drawBrushes();
  scheduleBlob();
}
function drawView() {
  var g = S.grid;
  if (!g) return;
  var avail = Math.max(200, $('gridWrap').clientWidth || 320);
  var cs = 40, m, dpr = Math.min(3, window.devicePixelRatio || 1);
  // 預設縮到整張看得完，才能和上面的照片對照；要看色號再按「放大」
  for (var k = 0; k < 3; k++) {
    m = numberMargin(g, cs);
    var left = cs >= 9 ? m.left : 2, f = (avail - left - 4) / g.w;
    cs = Math.max(2, Math.min(40, f >= 6 ? Math.floor(f) : Math.floor(f * dpr) / dpr));
  }
  fitCell = cs;
  $('zoomBtn').hidden = cs >= BIG;
  $('zoomBtn').textContent = S.big ? '看整張' : '🔍 放大';
  if (S.big) cs = Math.max(cs, BIG);
  m = numberMargin(g, cs);
  var showNum = cs >= 9;
  var ox = showNum ? m.left : 2, oy = showNum ? m.top : 2;
  var W = ox + g.w * cs + 4, H = oy + g.h * cs + 4;
  dpr = Math.min(dpr, Math.sqrt(8e6 / (W * H))); // iPhone 的畫布有面積上限
  view.width = Math.round(W * dpr); view.height = Math.round(H * dpr);
  view.style.width = W + 'px'; view.style.height = H + 'px';
  var ctx = view.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H);
  drawGrid(ctx, g, S.pal, { cell: cs, ox: ox, oy: oy, style: S.view, codes: S.codes, numbers: showNum, numSize: m.ns });
  layout = { cs: cs, ox: ox, oy: oy };
}
function drawLegend() {
  var g = S.grid;
  if (!g) { $('legend').innerHTML = ''; $('legendTitle').textContent = ''; return; }
  var list = countColors(g), total = 0, html = '';
  list.forEach(function (it) {
    total += it.count;
    var c = S.pal[it.idx];
    html += '<div class="it"><i style="background:' + c.hex + '"></i><span>' + esc(c.code + ' ' + c.name) + '</span><b>' + it.count + ' 顆</b></div>';
  });
  $('legendTitle').textContent = '需要的豆子：共 ' + total + ' 顆，' + list.length + ' 色';
  $('legend').innerHTML = html;
}

/* ---------- 下載、列印 ---------- */
function title() {
  if (S.mode === 'text') {
    var t = S.text.txt.replace(/\s+/g, ' ').trim();
    if (Array.from(t).length > 16) t = Array.from(t).slice(0, 16).join('') + '…';
    return '拚豆排列圖：' + t;
  }
  if (S.mode === 'gallery' && S.grid && S.grid.name) return '拚豆排列圖：' + S.grid.name;
  return '拚豆排列圖（圖片 ' + S.io.w + '×' + S.io.h + '）';
}
function fileName() {
  var g = S.grid, d = new Date();
  function two(n) { return (n < 10 ? '0' : '') + n; }
  var stamp = d.getFullYear() + two(d.getMonth() + 1) + two(d.getDate()) + '-' + two(d.getHours()) + two(d.getMinutes());
  return 'pindou_' + S.mode + '_' + g.w + 'x' + g.h + '_' + stamp + '.png';
}
var blobTimer = 0;
function scheduleBlob() {
  clearTimeout(blobTimer);
  S.blob = null;
  if (!S.grid) return;
  var v = S.ver;
  blobTimer = setTimeout(function () {
    var cv = exportCanvas(S.grid, S.pal, title());
    cv.toBlob(function (b) { if (v === S.ver) { S.blob = b; S.blobVer = v; } }, 'image/png');
  }, 500);
}
function saveBlob(blob, name) {
  var url = URL.createObjectURL(blob);
  var a = document.createElement('a');
  a.href = url; a.download = name;
  document.body.appendChild(a); a.click();
  setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 5000);
  $('dlHint').textContent = isMobile ? '' : '已下載：' + name;
}
function download() {
  if (!S.grid) return;
  var name = fileName();
  var go = function (blob) {
    if (!blob) return;
    var file = null;
    try { file = new File([blob], name, { type: 'image/png' }); } catch (e) { }
    if (isMobile && file && navigator.canShare && navigator.canShare({ files: [file] })) {
      navigator.share({ files: [file] }).catch(function (err) {
        if (!err || err.name !== 'AbortError') saveBlob(blob, name);
      });
      return;
    }
    saveBlob(blob, name);
  };
  if (S.blob && S.blobVer === S.ver) go(S.blob);
  else exportCanvas(S.grid, S.pal, title()).toBlob(go, 'image/png');
}
function doPrint() {
  if (!S.grid) return;
  buildPrint($('printArea'), S.grid, S.pal, title());
  window.print();
}

/* ---------- 手動修改 ---------- */
function drawBrushes() {
  var used = {};
  if (S.grid) countColors(S.grid).forEach(function (it) { used[it.idx] = 1; });
  var list = S.enabled.slice();
  Object.keys(used).forEach(function (k) { if (list.indexOf(+k) < 0) list.push(+k); });
  var html = '<button type="button" class="brush erase' + (S.brush === -1 ? ' on' : '') + '" data-i="-1"><i></i>拿掉</button>';
  list.forEach(function (i) {
    var c = S.pal[i];
    html += '<button type="button" class="brush' + (S.brush === i ? ' on' : '') + '" data-i="' + i + '"><i style="background:' + c.hex + '"></i>' + esc(c.code) + '</button>';
  });
  $('brushes').innerHTML = html;
}
function setEditing(on) {
  S.editing = on;
  $('editBar').hidden = !on;
  $('editBtn').classList.toggle('on', on);
  $('gridWrap').classList.toggle('editing', on);
  if (on && fitCell < 10) setBig(true); // 格子太小點不到
  if (on) {
    if (S.brush === -1 || S.brush >= S.pal.length) {
      var list = S.grid ? countColors(S.grid) : [];
      S.brush = S.mode === 'text' ? +S.text.fg : (list.length ? list[0].idx : S.enabled[0]);
    }
    drawBrushes();
  }
}
var painting = false, fingers = {}, pan = null, paintRaf = 0;
function middle() {
  var ids = Object.keys(fingers), x = 0, y = 0;
  ids.forEach(function (k) { x += fingers[k].x; y += fingers[k].y; });
  return { x: x / ids.length, y: y / ids.length };
}
function cellAt(e) {
  if (!layout || !S.grid) return -1;
  var rect = view.getBoundingClientRect();
  var x = e.clientX - rect.left - layout.ox, y = e.clientY - rect.top - layout.oy;
  var c = Math.floor(x / layout.cs), r = Math.floor(y / layout.cs);
  if (c < 0 || r < 0 || c >= S.grid.w || r >= S.grid.h) return -1;
  return r * S.grid.w + c;
}
function paint(e) {
  var i = cellAt(e);
  if (i < 0 || S.grid.cells[i] === S.brush) return;
  S.grid.cells[i] = S.brush;
  S.ver++;
  if (!paintRaf) paintRaf = requestAnimationFrame(function () { paintRaf = 0; drawView(); });
}
view.addEventListener('pointerdown', function (e) {
  if (!S.editing || !S.grid) return;
  e.preventDefault();
  fingers[e.pointerId] = { x: e.clientX, y: e.clientY };
  if (Object.keys(fingers).length > 1) {
    // 第二根手指放下：改成捲動頁面，並取消第一根手指剛畫的
    if (painting) { painting = false; S.grid.cells = S.undo.pop(); S.ver++; drawView(); drawLegend(); scheduleBlob(); }
    pan = middle();
    return;
  }
  S.undo.push(S.grid.cells.slice());
  if (S.undo.length > 40) S.undo.shift();
  painting = true;
  try { view.setPointerCapture(e.pointerId); } catch (err) { }
  paint(e);
});
view.addEventListener('pointermove', function (e) {
  if (painting) { paint(e); return; }
  if (!pan || !(e.pointerId in fingers)) return;
  fingers[e.pointerId] = { x: e.clientX, y: e.clientY };
  var m = middle();
  window.scrollBy(0, pan.y - m.y);
  $('gridWrap').scrollLeft += pan.x - m.x;
  pan = m;
});
function endPaint(e) {
  delete fingers[e.pointerId];
  pan = Object.keys(fingers).length ? middle() : null;
  if (!painting) return;
  painting = false;
  drawLegend(); drawBrushes(); scheduleBlob();
}
view.addEventListener('pointerup', endPaint);
view.addEventListener('pointercancel', endPaint);
$('brushes').addEventListener('click', function (e) {
  var b = e.target.closest('.brush');
  if (!b) return;
  S.brush = +b.getAttribute('data-i');
  drawBrushes();
});
$('undoBtn').addEventListener('click', function () {
  if (!S.undo.length || !S.grid) return;
  S.grid.cells = S.undo.pop();
  S.ver++;
  drawView(); drawLegend(); drawBrushes(); scheduleBlob();
});
$('editBtn').addEventListener('click', function () { setEditing(!S.editing); });
$('editDone').addEventListener('click', function () { setEditing(false); setBig(false); });
$('zoomBtn').addEventListener('click', function () { setBig(!S.big); });

/* ---------- 分頁 ---------- */
function setTab(tab) {
  S.tab = tab;
  Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (b) {
    b.classList.toggle('on', b.getAttribute('data-tab') === tab);
  });
  $('tab-text').hidden = tab !== 'text';
  $('tab-image').hidden = tab !== 'image';
  $('tab-gallery').hidden = tab !== 'gallery';
  $('tab-colors').hidden = tab !== 'colors';
  if (tab !== 'image') stopCamera();
  $('result').hidden = tab === 'colors';
  if (tab === 'colors') { drawPalette(); return; }
  if (S.mode !== tab) { S.mode = tab; setEditing(false); }
  if (tab === 'image') drawCropView();
  if (tab === 'gallery') drawGallery();
  regen();
}
document.querySelector('.tabs').addEventListener('click', function (e) {
  var b = e.target.closest('button');
  if (b) setTab(b.getAttribute('data-tab'));
});
document.querySelector('.seg').addEventListener('click', function (e) {
  var b = e.target.closest('button');
  if (!b) return;
  S.view = b.getAttribute('data-view');
  Array.prototype.forEach.call(document.querySelectorAll('.seg button'), function (x) { x.classList.toggle('on', x === b); });
  drawView();
});
$('showCodes').addEventListener('change', function () { S.codes = this.checked; drawView(); });
$('dlBtn').addEventListener('click', download);
$('printBtn').addEventListener('click', doPrint);

/* ---------- 文字分頁 ---------- */
function sizeHint() { $('tSizeHint').hidden = !(S.text.font === 'unifont' && !unifontOk(+S.text.size)); }
function bindText() {
  var t = S.text;
  $('txt').value = t.txt;
  $('tSize').value = String(t.size); sizeHint();
  $('tFont').value = t.font; $('tDir').value = t.dir; $('tPer').value = String(t.per); $('tGap').value = String(t.gap);
  $('tBold').checked = !!t.bold; $('tNarrow').checked = !!t.narrow;
  var timer = 0;
  $('txt').addEventListener('input', function () {
    t.txt = this.value;
    clearTimeout(timer);
    timer = setTimeout(regen, 250);
  });
  [['tSize', 'size'], ['tFont', 'font'], ['tDir', 'dir'], ['tPer', 'per'], ['tGap', 'gap'], ['tFg', 'fg'], ['tBg', 'bg']].forEach(function (p) {
    $(p[0]).addEventListener('change', function () {
      t[p[1]] = (p[1] === 'font' || p[1] === 'dir') ? this.value : +this.value;
      sizeHint();
      regen();
    });
  });
  $('tBold').addEventListener('change', function () { t.bold = this.checked; regen(); });
  $('tNarrow').addEventListener('change', function () { t.narrow = this.checked; regen(); });
}

/* ---------- 圖片分頁 ---------- */
var cropCv = $('crop');
function aspect() { return S.io.w / S.io.h; }
// 直式的框不能比畫面高：框會吃掉手指滑動，太高就捲不到下面的按鈕。
// 高度只在寬度改變（轉向）時重新量，避免網址列收合時框忽大忽小。
var vpW = 0, vpH = 0;
function setRatio(sp, cap) {
  if (window.innerWidth !== vpW) { vpW = window.innerWidth; vpH = window.innerHeight; }
  sp.style.paddingTop = (S.io.h / S.io.w * 100).toFixed(3) + '%';
  sp.parentNode.style.maxWidth = Math.max(40, Math.min(cap, Math.floor(vpH * 0.5 * aspect()))) + 'px';
}
function scrollToResult() {
  var top = $('result').getBoundingClientRect().top + window.pageYOffset - document.querySelector('header.top').offsetHeight - 10;
  window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
}
function drawCropView() {
  setRatio($('cropSp'), 340);
  if (S.cam) drawCamGrid();
  if (!S.img) return;
  var rect = cropCv.getBoundingClientRect();
  var cw = rect.width || 300, ch = rect.height || cw / aspect();
  var dpr = Math.min(3, window.devicePixelRatio || 1), pw = Math.round(cw * dpr), ph = Math.round(ch * dpr);
  if (cropCv.width !== pw || cropCv.height !== ph) { cropCv.width = pw; cropCv.height = ph; }
  var ctx = cropCv.getContext('2d');
  drawCrop(ctx, S.img, S.crop, pw, ph);
  gridLines(ctx, pw, ph);
}
function gridLines(ctx, pw, ph) {
  var W = S.io.w, H = S.io.h, sx = pw / W, sy = ph / H, k, p;
  ctx.lineWidth = 1;
  if (sx >= 4) {
    ctx.strokeStyle = 'rgba(255,255,255,0.35)';
    ctx.beginPath();
    for (k = 1; k < W; k++) { p = Math.round(k * sx) + 0.5; ctx.moveTo(p, 0); ctx.lineTo(p, ph); }
    for (k = 1; k < H; k++) { p = Math.round(k * sy) + 0.5; ctx.moveTo(0, p); ctx.lineTo(pw, p); }
    ctx.stroke();
  }
  ctx.strokeStyle = 'rgba(0,0,0,0.3)';
  ctx.beginPath();
  for (k = 5; k < W; k += 5) { p = Math.round(k * sx) + 0.5; ctx.moveTo(p, 0); ctx.lineTo(p, ph); }
  for (k = 5; k < H; k += 5) { p = Math.round(k * sy) + 0.5; ctx.moveTo(0, p); ctx.lineTo(pw, p); }
  ctx.stroke();
}
function setZoom(z) {
  S.crop.zoom = Math.max(0.5, Math.min(4, z));
  $('iZoom').value = String(Math.round(S.crop.zoom * 100));
  $('iZoomV').textContent = Math.round(S.crop.zoom * 100) + '%';
}
function clampCrop() {
  S.crop.cx = Math.max(0, Math.min(1, S.crop.cx));
  S.crop.cy = Math.max(0, Math.min(1, S.crop.cy));
}
var cropFrame = 0;
function cropChanged() {
  S.big = false;
  if (cropFrame) return;
  cropFrame = requestAnimationFrame(function () { cropFrame = 0; drawCropView(); genImage(); });
}
function useImage(img, fromCamera) {
  S.img = img;
  S.crop = { zoom: 1, cx: 0.5, cy: 0.5 };
  setZoom(1);
  S.big = false;
  $('cropWrap').hidden = false;
  drawCropView();
  genImage();
  if (fromCamera) setTimeout(scrollToResult, 60);
}
function loadFile(f, fromCamera) {
  if (!f) return;
  var url = URL.createObjectURL(f), img = new Image();
  img.onload = function () { useImage(img, fromCamera); };
  img.onerror = function () { alert('這個檔案打不開，請換一張圖片（JPG 或 PNG）。'); };
  img.src = url;
}
function setSize(w, h) {
  S.io.w = clampSize(w, S.io.w); S.io.h = clampSize(h, S.io.h);
  $('iW').value = String(S.io.w); $('iH').value = String(S.io.h);
  var v = S.io.w + 'x' + S.io.h, sel = $('iPreset');
  sel.value = Array.prototype.some.call(sel.options, function (o) { return o.value === v; }) ? v : '';
  if (S.cam) setRatio($('camSp'), 420);
  S.big = false;
  drawCropView();
  regen();
}

/* ---------- 拍照 ---------- */
S.cam = null; S.facing = 'environment';
function stopCamera() {
  if (S.cam) { S.cam.getTracks().forEach(function (t) { t.stop(); }); S.cam = null; }
  $('camVideo').srcObject = null;
  $('camWrap').hidden = true;
}
function startCamera() {
  var md = navigator.mediaDevices;
  if (!md || !md.getUserMedia) { $('iCam').click(); return; }
  stopCamera();
  $('camWrap').hidden = false;
  $('camMsg').textContent = '正在打開相機…';
  setRatio($('camSp'), 420);
  md.getUserMedia({ video: { facingMode: { ideal: S.facing }, width: { ideal: 1920 }, height: { ideal: 1920 } }, audio: false })
    .then(function (stream) {
      S.cam = stream;
      var v = $('camVideo');
      v.srcObject = stream;
      v.classList.toggle('mirror', S.facing === 'user');
      var p = v.play();
      if (p && p.catch) p.catch(function () { });
      $('camMsg').textContent = '把要做的東西放進框裡再按「拍照」。';
      setTimeout(drawCamGrid, 300);
    })
    .catch(function () {
      $('camWrap').hidden = true;
      // 不能用網頁相機時，改用手機內建的拍照
      $('iCam').click();
    });
}
function drawCamGrid() {
  var c = $('camGrid'), r = c.getBoundingClientRect();
  if (!r.width) return;
  var dpr = Math.min(3, window.devicePixelRatio || 1);
  c.width = Math.round(r.width * dpr); c.height = Math.round(r.height * dpr);
  var ctx = c.getContext('2d');
  ctx.clearRect(0, 0, c.width, c.height);
  gridLines(ctx, c.width, c.height);
}
function snap() {
  var v = $('camVideo'), vw = v.videoWidth, vh = v.videoHeight;
  if (!S.cam || !vw) return;
  var a = aspect(), sw = vw, sh = vh;
  if (vw / vh > a) sw = vh * a; else sh = vw / a;
  var c = document.createElement('canvas');
  c.width = Math.round(sw); c.height = Math.round(sh);
  c.getContext('2d').drawImage(v, (vw - sw) / 2, (vh - sh) / 2, sw, sh, 0, 0, c.width, c.height);
  stopCamera();
  var img = new Image();
  img.onload = function () { useImage(img, true); };
  img.src = c.toDataURL('image/jpeg', 0.92);
}

function bindImage() {
  var o = S.io;
  if (o.size) { o.w = o.h = o.size; }
  delete o.size;
  $('iW').value = String(o.w); $('iH').value = String(o.h);
  setSize(o.w, o.h);
  $('iSampling').value = o.sampling;
  $('iRemoveBg').checked = o.removeBg; $('tolWrap').hidden = !o.removeBg;
  $('iDenoise').checked = o.denoise; $('iDither').checked = o.dither;
  [['iTol', 'tol'], ['iBright', 'bright'], ['iContrast', 'contrast'], ['iSat', 'sat']].forEach(function (p) {
    var el = $(p[0]);
    el.value = String(o[p[1]]); $(p[0] + 'V').textContent = String(o[p[1]]);
    el.addEventListener('input', function () {
      o[p[1]] = +this.value; $(p[0] + 'V').textContent = this.value;
      regen();
    });
  });
  $('iResetAdj').addEventListener('click', function () {
    ['bright', 'contrast', 'sat'].forEach(function (k) { o[k] = 0; });
    $('iBright').value = $('iContrast').value = $('iSat').value = '0';
    $('iBrightV').textContent = $('iContrastV').textContent = $('iSatV').textContent = '0';
    regen();
  });
  $('iW').addEventListener('change', function () { setSize(this.value, o.h); });
  $('iH').addEventListener('change', function () { setSize(o.w, this.value); });
  $('iPreset').addEventListener('change', function () {
    if (!this.value) return;
    var p = this.value.split('x');
    setSize(+p[0], +p[1]);
  });
  $('iSampling').addEventListener('change', function () { o.sampling = this.value; regen(); });
  $('iMax').addEventListener('change', function () { o.max = +this.value; regen(); });
  $('iFill').addEventListener('change', function () { o.fill = +this.value; regen(); });
  $('iRemoveBg').addEventListener('change', function () { o.removeBg = this.checked; $('tolWrap').hidden = !this.checked; regen(); });
  $('iDenoise').addEventListener('change', function () { o.denoise = this.checked; regen(); });
  $('iDither').addEventListener('change', function () { o.dither = this.checked; regen(); });
  $('iZoom').addEventListener('input', function () { setZoom(this.value / 100); cropChanged(); });

  $('cropDone').addEventListener('click', scrollToResult);

  $('iFile').addEventListener('change', function () { loadFile(this.files && this.files[0], false); this.value = ''; });
  $('iCam').addEventListener('change', function () { loadFile(this.files && this.files[0], true); this.value = ''; });
  $('camBtn').addEventListener('click', startCamera);
  $('camShot').addEventListener('click', snap);
  $('camCancel').addEventListener('click', stopCamera);
  $('camFlip').addEventListener('click', function () {
    S.facing = S.facing === 'environment' ? 'user' : 'environment';
    startCamera();
  });

  // 拖動、雙指縮放、滑鼠滾輪
  var pts = {}, start = null;
  function snapshot() {
    var ids = Object.keys(pts);
    var r = S.img ? cropRect(S.img, S.crop, aspect()) : null;
    start = { crop: Object.assign({}, S.crop), pts: JSON.parse(JSON.stringify(pts)), n: ids.length, r: r };
    if (ids.length >= 2) {
      var a = pts[ids[0]], b = pts[ids[1]];
      start.dist = Math.hypot(a.x - b.x, a.y - b.y) || 1;
      start.mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
    }
  }
  cropCv.addEventListener('pointerdown', function (e) {
    if (!S.img) return;
    e.preventDefault();
    try { cropCv.setPointerCapture(e.pointerId); } catch (err) { }
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    snapshot();
  });
  cropCv.addEventListener('pointermove', function (e) {
    if (!pts[e.pointerId] || !start) return;
    pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    var size = cropCv.getBoundingClientRect().width || 300;
    var ids = Object.keys(pts), r = start.r, k = r.w / size;
    if (ids.length >= 2 && start.n >= 2) {
      var a = pts[ids[0]], b = pts[ids[1]];
      var d = Math.hypot(a.x - b.x, a.y - b.y) || 1;
      setZoom(start.crop.zoom * d / start.dist);
      var mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
      S.crop.cx = start.crop.cx - (mid.x - start.mid.x) * k / r.iw;
      S.crop.cy = start.crop.cy - (mid.y - start.mid.y) * k / r.ih;
    } else if (start.n === 1) {
      var p0 = start.pts[e.pointerId];
      if (!p0) return;
      S.crop.cx = start.crop.cx - (e.clientX - p0.x) * k / r.iw;
      S.crop.cy = start.crop.cy - (e.clientY - p0.y) * k / r.ih;
    }
    clampCrop();
    cropChanged();
  });
  function up(e) { delete pts[e.pointerId]; snapshot(); }
  cropCv.addEventListener('pointerup', up);
  cropCv.addEventListener('pointercancel', up);
  cropCv.addEventListener('wheel', function (e) {
    if (!S.img) return;
    e.preventDefault();
    setZoom(S.crop.zoom * (e.deltaY < 0 ? 1.08 : 1 / 1.08));
    cropChanged();
  }, { passive: false });
}

/* ---------- 我的豆子顏色 ---------- */
function drawPalette() {
  var html = '';
  S.pal.forEach(function (c, i) {
    html += '<div class="palRow" data-i="' + i + '">' +
      '<input type="checkbox" class="on"' + (c.on ? ' checked' : '') + ' aria-label="有這個顏色">' +
      '<input type="color" class="hex" value="' + c.hex.toLowerCase() + '" aria-label="顏色">' +
      '<input type="text" class="code" value="' + esc(c.code) + '" aria-label="色號">' +
      '<input type="text" class="name" value="' + esc(c.name) + '" aria-label="名稱">' +
      '<button type="button" class="del" aria-label="刪除">×</button></div>';
  });
  $('palList').innerHTML = html;
}
var palTimer = 0;
function paletteChanged(redraw) {
  savePalette(S.pal);
  refreshPalette();
  if (redraw) drawPalette();
  clearTimeout(palTimer);
  palTimer = setTimeout(regen, 200);
}
function bindPalette() {
  var list = $('palList');
  list.addEventListener('input', function (e) {
    var row = e.target.closest('.palRow');
    if (!row) return;
    var c = S.pal[+row.getAttribute('data-i')];
    if (e.target.classList.contains('hex')) c.hex = e.target.value.toUpperCase();
    else if (e.target.classList.contains('code')) c.code = e.target.value;
    else if (e.target.classList.contains('name')) c.name = e.target.value;
    paletteChanged(false);
  });
  list.addEventListener('change', function (e) {
    var row = e.target.closest('.palRow');
    if (!row || !e.target.classList.contains('on')) return;
    S.pal[+row.getAttribute('data-i')].on = e.target.checked;
    paletteChanged(false);
  });
  list.addEventListener('click', function (e) {
    if (!e.target.classList.contains('del')) return;
    var i = +e.target.closest('.palRow').getAttribute('data-i');
    if (S.pal.length <= 2) return;
    S.pal.splice(i, 1);
    fixAfterDelete(i);
    paletteChanged(true);
  });
  $('palAll').addEventListener('click', function () { S.pal.forEach(function (c) { c.on = true; }); paletteChanged(true); });
  $('palNone').addEventListener('click', function () { S.pal.forEach(function (c) { c.on = false; }); paletteChanged(true); });
  $('palAdd').addEventListener('click', function () {
    S.pal.push({ code: String(S.pal.length + 1), name: '新顏色', hex: '#888888', on: true });
    paletteChanged(true);
  });
  $('palReset').addEventListener('click', function () {
    if (!confirm('要恢復內建的 38 色嗎？你改過的顏色會不見。')) return;
    S.pal = defaultPalette();
    S.text.fg = -2; S.text.bg = -2; S.io.fill = -1; S.gal.fill = -1;
    paletteChanged(true);
  });
  function importText(replace) {
    var arr = parsePaletteText($('palText').value);
    if (!arr.length) { alert('沒有讀到顏色。每行要有一個色碼，例如 #FFFFFF。'); return; }
    if (replace) { S.pal = arr; S.text.fg = -2; S.text.bg = -2; S.io.fill = -1; S.gal.fill = -1; }
    else S.pal = S.pal.concat(arr);
    paletteChanged(true);
    alert('已加入 ' + arr.length + ' 個顏色。');
  }
  $('palReplace').addEventListener('click', function () { importText(true); });
  $('palAppend').addEventListener('click', function () { importText(false); });
}
function fixAfterDelete(i) {
  function f(v) { return v === i ? -2 : (v > i ? v - 1 : v); }
  S.text.fg = f(S.text.fg);
  var b = f(S.text.bg); S.text.bg = b === -2 ? -1 : b;
  var fl = f(S.io.fill); S.io.fill = fl === -2 ? -1 : fl;
  var gf = f(S.gal.fill); S.gal.fill = gf === -2 ? -1 : gf;
  if (S.brush === i) S.brush = -1; else if (S.brush > i) S.brush--;
  if (S.grid) {
    for (var k = 0; k < S.grid.cells.length; k++) {
      var v = S.grid.cells[k];
      if (v === i) S.grid.cells[k] = -1; else if (v > i) S.grid.cells[k] = v - 1;
    }
  }
}

/* ---------- 開始 ---------- */
refreshPalette();
bindText();
bindImage();
bindGallery();
bindPalette();
var rt = 0;
window.addEventListener('resize', function () {
  clearTimeout(rt);
  rt = setTimeout(function () { drawView(); if (S.tab === 'image') drawCropView(); }, 150);
});
regen();
window.APP_READY = true;
