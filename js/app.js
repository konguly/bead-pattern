// 拚豆產生器 主程式
import { loadPalette, savePalette, defaultPalette, paletteLabs, nearest, rgbToLab, parsePaletteText, textOn } from './palette.js?v=1';
import { ready } from './font.js?v=1';
import { buildTextGrid } from './text.js?v=1';
import { buildImageGrid, drawCrop, cropRect } from './image.js?v=1';
import { drawGrid, numberMargin, exportCanvas, buildPrint, countColors, sizeText, esc } from './render.js?v=1';

function $(id) { return document.getElementById(id); }
function store(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { } }
function load(k, d) { try { var s = localStorage.getItem(k); if (s) return Object.assign({}, d, JSON.parse(s)); } catch (e) { } return d; }

var isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent) ||
  (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);

var S = {
  tab: 'text', mode: 'text', view: 'flat', codes: true,
  pal: loadPalette(), labs: null, enabled: [],
  text: load('bead.text', { txt: '拚豆', font: 'unifont', dir: 'h', fg: -2, bg: -2, per: 0, gap: 0, bold: false, narrow: false }),
  io: load('bead.img', { sampling: 'edge', size: 29, max: 12, fill: -1, removeBg: false, tol: 12, bright: 0, contrast: 0, sat: 0, denoise: false, dither: false }),
  img: null, crop: { zoom: 1, cx: 0.5, cy: 0.5 },
  grid: null, editing: false, brush: -1, undo: [],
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
      font: t.font, bold: t.bold, narrowLatin: t.narrow, perLine: +t.per, gap: +t.gap,
      vertical: t.dir === 'v', fg: +t.fg, bg: +t.bg, colorToIdx: colorToIdx
    });
    setGrid(g, '請先輸入文字');
  });
}
function genImage() {
  store('bead.img', S.io);
  if (!S.img) { setGrid(null, '請先選一張圖片'); return; }
  var o = S.io;
  var g = buildImageGrid(S.img, S.crop, +o.size, {
    sampling: o.sampling, maxColors: +o.max, dither: o.dither, removeBg: o.removeBg, bgTol: +o.tol,
    bright: +o.bright, contrast: +o.contrast, sat: +o.sat, denoise: o.denoise, fill: +o.fill
  }, { labs: S.labs, enabled: S.enabled });
  setGrid(g);
}
var raf = 0;
function regen() {
  if (raf) return;
  raf = requestAnimationFrame(function () {
    raf = 0;
    if (S.mode === 'text') genText(); else genImage();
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
var view = $('view'), layout = null;
function render() {
  S.ver++;
  var g = S.grid;
  $('gridWrap').hidden = !g;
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
  var cs = 40, m;
  for (var k = 0; k < 3; k++) {
    m = numberMargin(g, cs);
    cs = Math.max(6, Math.min(40, Math.floor((avail - m.left - 6) / g.w)));
  }
  m = numberMargin(g, cs);
  var showNum = cs >= 9;
  var ox = showNum ? m.left : 2, oy = showNum ? m.top : 2;
  var W = ox + g.w * cs + 4, H = oy + g.h * cs + 4;
  var dpr = Math.min(3, window.devicePixelRatio || 1);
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
  return '拚豆排列圖（圖片 ' + S.io.size + '×' + S.io.size + '）';
}
function fileName() {
  var g = S.grid, d = new Date();
  function two(n) { return (n < 10 ? '0' : '') + n; }
  var stamp = d.getFullYear() + two(d.getMonth() + 1) + two(d.getDate()) + '-' + two(d.getHours()) + two(d.getMinutes());
  return 'pindou_' + (S.mode === 'text' ? 'text' : 'image') + '_' + g.w + 'x' + g.h + '_' + stamp + '.png';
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
  if (on) {
    if (S.brush === -1 || S.brush >= S.pal.length) {
      var list = S.grid ? countColors(S.grid) : [];
      S.brush = S.mode === 'text' ? +S.text.fg : (list.length ? list[0].idx : S.enabled[0]);
    }
    drawBrushes();
  }
}
var painting = false;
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
  drawView();
}
view.addEventListener('pointerdown', function (e) {
  if (!S.editing || !S.grid) return;
  e.preventDefault();
  S.undo.push(S.grid.cells.slice());
  if (S.undo.length > 40) S.undo.shift();
  painting = true;
  try { view.setPointerCapture(e.pointerId); } catch (err) { }
  paint(e);
});
view.addEventListener('pointermove', function (e) { if (painting) paint(e); });
function endPaint() {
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
$('editDone').addEventListener('click', function () { setEditing(false); });

/* ---------- 分頁 ---------- */
function setTab(tab) {
  S.tab = tab;
  Array.prototype.forEach.call(document.querySelectorAll('.tabs button'), function (b) {
    b.classList.toggle('on', b.getAttribute('data-tab') === tab);
  });
  $('tab-text').hidden = tab !== 'text';
  $('tab-image').hidden = tab !== 'image';
  $('tab-colors').hidden = tab !== 'colors';
  $('result').hidden = tab === 'colors';
  if (tab === 'colors') { drawPalette(); return; }
  if (S.mode !== tab) { S.mode = tab; setEditing(false); }
  if (tab === 'image') drawCropView();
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
function bindText() {
  var t = S.text;
  $('txt').value = t.txt;
  $('tFont').value = t.font; $('tDir').value = t.dir; $('tPer').value = String(t.per); $('tGap').value = String(t.gap);
  $('tBold').checked = !!t.bold; $('tNarrow').checked = !!t.narrow;
  var timer = 0;
  $('txt').addEventListener('input', function () {
    t.txt = this.value;
    clearTimeout(timer);
    timer = setTimeout(regen, 250);
  });
  [['tFont', 'font'], ['tDir', 'dir'], ['tPer', 'per'], ['tGap', 'gap'], ['tFg', 'fg'], ['tBg', 'bg']].forEach(function (p) {
    $(p[0]).addEventListener('change', function () {
      t[p[1]] = (p[1] === 'font' || p[1] === 'dir') ? this.value : +this.value;
      regen();
    });
  });
  $('tBold').addEventListener('change', function () { t.bold = this.checked; regen(); });
  $('tNarrow').addEventListener('change', function () { t.narrow = this.checked; regen(); });
}

/* ---------- 圖片分頁 ---------- */
var cropCv = $('crop');
function drawCropView() {
  if (!S.img) return;
  var box = cropCv.parentNode;
  var size = box.clientWidth || 300;
  var dpr = Math.min(3, window.devicePixelRatio || 1), px = Math.round(size * dpr);
  if (cropCv.width !== px) { cropCv.width = px; cropCv.height = px; }
  var ctx = cropCv.getContext('2d');
  drawCrop(ctx, S.img, S.crop, px);
  var N = +S.io.size, step = px / N;
  ctx.strokeStyle = 'rgba(255,255,255,0.35)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  for (var k = 1; k < N; k++) {
    var p = Math.round(k * step) + 0.5;
    ctx.moveTo(p, 0); ctx.lineTo(p, px); ctx.moveTo(0, p); ctx.lineTo(px, p);
  }
  ctx.stroke();
  ctx.strokeStyle = 'rgba(0,0,0,0.25)';
  ctx.beginPath();
  for (k = 5; k < N; k += 5) {
    p = Math.round(k * step) + 0.5;
    ctx.moveTo(p, 0); ctx.lineTo(p, px); ctx.moveTo(0, p); ctx.lineTo(px, p);
  }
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
  if (cropFrame) return;
  cropFrame = requestAnimationFrame(function () { cropFrame = 0; drawCropView(); genImage(); });
}
function bindImage() {
  var o = S.io;
  $('iSize').value = String(o.size);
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
  $('iSize').addEventListener('change', function () { o.size = +this.value; drawCropView(); regen(); });
  $('iSampling').addEventListener('change', function () { o.sampling = this.value; regen(); });
  $('iMax').addEventListener('change', function () { o.max = +this.value; regen(); });
  $('iFill').addEventListener('change', function () { o.fill = +this.value; regen(); });
  $('iRemoveBg').addEventListener('change', function () { o.removeBg = this.checked; $('tolWrap').hidden = !this.checked; regen(); });
  $('iDenoise').addEventListener('change', function () { o.denoise = this.checked; regen(); });
  $('iDither').addEventListener('change', function () { o.dither = this.checked; regen(); });
  $('iZoom').addEventListener('input', function () { setZoom(this.value / 100); cropChanged(); });

  $('iFile').addEventListener('change', function () {
    var f = this.files && this.files[0];
    if (!f) return;
    var url = URL.createObjectURL(f), img = new Image();
    img.onload = function () {
      S.img = img;
      S.crop = { zoom: 1, cx: 0.5, cy: 0.5 };
      setZoom(1);
      $('cropWrap').hidden = false;
      drawCropView();
      genImage();
    };
    img.onerror = function () { alert('這個檔案打不開，請換一張圖片（JPG 或 PNG）。'); };
    img.src = url;
    this.value = '';
  });

  // 拖動、雙指縮放、滑鼠滾輪
  var pts = {}, start = null;
  function snapshot() {
    var ids = Object.keys(pts);
    var r = S.img ? cropRect(S.img, S.crop) : null;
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
    var ids = Object.keys(pts), r = start.r;
    if (ids.length >= 2 && start.n >= 2) {
      var a = pts[ids[0]], b = pts[ids[1]];
      var d = Math.hypot(a.x - b.x, a.y - b.y) || 1;
      setZoom(start.crop.zoom * d / start.dist);
      var mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
      S.crop.cx = start.crop.cx - (mid.x - start.mid.x) * r.s / size / r.iw;
      S.crop.cy = start.crop.cy - (mid.y - start.mid.y) * r.s / size / r.ih;
    } else if (start.n === 1) {
      var p0 = start.pts[e.pointerId];
      if (!p0) return;
      S.crop.cx = start.crop.cx - (e.clientX - p0.x) * r.s / size / r.iw;
      S.crop.cy = start.crop.cy - (e.clientY - p0.y) * r.s / size / r.ih;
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
    S.text.fg = -2; S.text.bg = -2; S.io.fill = -1;
    paletteChanged(true);
  });
  function importText(replace) {
    var arr = parsePaletteText($('palText').value);
    if (!arr.length) { alert('沒有讀到顏色。每行要有一個色碼，例如 #FFFFFF。'); return; }
    if (replace) { S.pal = arr; S.text.fg = -2; S.text.bg = -2; S.io.fill = -1; }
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
bindPalette();
var rt = 0;
window.addEventListener('resize', function () {
  clearTimeout(rt);
  rt = setTimeout(function () { drawView(); if (S.tab === 'image') drawCropView(); }, 150);
});
regen();
window.APP_READY = true;
