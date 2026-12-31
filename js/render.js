// 畫排列圖、豆子預覽、匯出圖片、列印
import { textOn, hexToRgb } from './palette.js?v=7';

export var BEAD_MM = 2.6;

export function countColors(grid) {
  var m = {};
  for (var i = 0; i < grid.cells.length; i++) {
    var v = grid.cells[i];
    if (v >= 0) m[v] = (m[v] || 0) + 1;
  }
  return Object.keys(m).map(function (k) { return { idx: +k, count: m[k] }; })
    .sort(function (a, b) { return b.count - a.count || a.idx - b.idx; });
}

export function sizeText(grid) {
  function cm(n) { return (n * BEAD_MM / 10).toFixed(1); }
  return grid.w + ' × ' + grid.h + ' 顆，成品約 ' + cm(grid.w) + ' × ' + cm(grid.h) + ' 公分';
}

function shade(hex, k) {
  var c = hexToRgb(hex);
  return 'rgb(' + Math.round(c[0] * k) + ',' + Math.round(c[1] * k) + ',' + Math.round(c[2] * k) + ')';
}

// o: cell, x0, y0, cols, rows, ox, oy, style('flat'|'bead'), codes, numbers, numSize
export function drawGrid(ctx, grid, pal, o) {
  var cs = o.cell, x0 = o.x0 || 0, y0 = o.y0 || 0;
  var cols = o.cols || grid.w, rows = o.rows || grid.h, ox = o.ox || 0, oy = o.oy || 0;
  var bead = o.style === 'bead';
  ctx.fillStyle = bead ? '#F3EEE4' : '#FFFFFF';
  ctx.fillRect(ox, oy, cols * cs, rows * cs);
  var showCodes = o.codes && !bead && cs >= 14;
  if (showCodes) {
    ctx.font = '600 ' + Math.max(7, Math.floor(cs * (cs >= 22 ? 0.42 : 0.46))) + 'px -apple-system,"Segoe UI",Arial,sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
  }
  for (var r = 0; r < rows; r++) {
    for (var c = 0; c < cols; c++) {
      var v = grid.cells[(y0 + r) * grid.w + x0 + c];
      var x = ox + c * cs, y = oy + r * cs;
      if (bead) {
        if (v < 0) {
          ctx.fillStyle = 'rgba(0,0,0,0.10)';
          ctx.beginPath(); ctx.arc(x + cs / 2, y + cs / 2, Math.max(0.8, cs * 0.12), 0, Math.PI * 2); ctx.fill();
          continue;
        }
        var hex = pal[v].hex;
        ctx.fillStyle = hex;
        ctx.beginPath(); ctx.arc(x + cs / 2, y + cs / 2, cs * 0.47, 0, Math.PI * 2); ctx.fill();
        if (cs >= 6) {
          ctx.strokeStyle = 'rgba(0,0,0,0.12)'; ctx.lineWidth = Math.max(0.5, cs * 0.04); ctx.stroke();
          ctx.fillStyle = shade(hex, 0.62);
          ctx.beginPath(); ctx.arc(x + cs / 2, y + cs / 2, cs * 0.16, 0, Math.PI * 2); ctx.fill();
        }
      } else if (v < 0) {
        ctx.fillStyle = '#EFECE6';
        ctx.fillRect(x, y, cs, cs);
        if (cs >= 8) {
          ctx.fillStyle = 'rgba(0,0,0,0.14)';
          ctx.beginPath(); ctx.arc(x + cs / 2, y + cs / 2, Math.max(0.8, cs * 0.08), 0, Math.PI * 2); ctx.fill();
        }
      } else {
        ctx.fillStyle = pal[v].hex;
        ctx.fillRect(x, y, cs, cs);
        if (showCodes) {
          ctx.fillStyle = textOn(pal[v].hex);
          ctx.fillText(pal[v].code, x + cs / 2, y + cs / 2 + 0.5);
        }
      }
    }
  }
  if (!bead) {
    // 細格線（格子很小時畫細、畫淡，圖才看得清楚）
    var tiny = cs < 6, dark = tiny ? 'rgba(0,0,0,0.28)' : 'rgba(0,0,0,0.55)', light = tiny ? 'rgba(0,0,0,0.10)' : 'rgba(0,0,0,0.18)', thin = tiny ? 0.5 : 1;
    for (var k = 0; k <= cols; k++) {
      var gx = x0 + k;
      ctx.strokeStyle = gx % 5 === 0 ? dark : light;
      ctx.lineWidth = gx % 5 === 0 ? Math.max(thin, cs / 14) : thin;
      ctx.beginPath(); ctx.moveTo(ox + k * cs + 0.5, oy); ctx.lineTo(ox + k * cs + 0.5, oy + rows * cs); ctx.stroke();
    }
    for (k = 0; k <= rows; k++) {
      var gy = y0 + k;
      ctx.strokeStyle = gy % 5 === 0 ? dark : light;
      ctx.lineWidth = gy % 5 === 0 ? Math.max(thin, cs / 14) : thin;
      ctx.beginPath(); ctx.moveTo(ox, oy + k * cs + 0.5); ctx.lineTo(ox + cols * cs, oy + k * cs + 0.5); ctx.stroke();
    }
  }
  // 每片（每個字）的外框
  if (grid.blocks && grid.blocks.length > 1) {
    ctx.strokeStyle = bead ? 'rgba(23,101,106,0.55)' : '#17656A';
    ctx.lineWidth = Math.max(cs < 6 ? 1 : 2, cs / 7);
    grid.blocks.forEach(function (b) {
      var bx = b.x - x0, by = b.y - y0;
      if (bx >= cols || by >= rows || bx + b.w <= 0 || by + b.h <= 0) return;
      ctx.strokeRect(ox + bx * cs, oy + by * cs, b.w * cs, b.h * cs);
    });
  }
  if (o.numbers) {
    var ns = o.numSize || Math.max(8, Math.min(14, Math.floor(cs * 0.55)));
    ctx.fillStyle = '#666';
    ctx.font = ns + 'px -apple-system,"Segoe UI",Arial,sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    var every = cs >= 16 ? 1 : 5;
    for (c = 0; c < cols; c++) {
      var n = x0 + c + 1;
      if (every === 1 || n % 5 === 0 || n === 1) ctx.fillText(String(n), ox + c * cs + cs / 2, oy - ns * 0.9);
    }
    ctx.textAlign = 'right';
    for (r = 0; r < rows; r++) {
      n = y0 + r + 1;
      if (every === 1 || n % 5 === 0 || n === 1) ctx.fillText(String(n), ox - ns * 0.45, oy + r * cs + cs / 2);
    }
  }
}

export function numberMargin(grid, cs) {
  var ns = Math.max(8, Math.min(14, Math.floor(cs * 0.55)));
  var digits = String(Math.max(grid.w, grid.h)).length;
  return { top: Math.ceil(ns * 1.6), left: Math.ceil(ns * (0.62 * digits + 0.8)), ns: ns };
}

// 匯出用的完整圖片（標題 + 排列圖 + 顏色清單）
export function exportCanvas(grid, pal, title) {
  var maxSide = Math.max(grid.w, grid.h);
  var cs = Math.max(6, Math.min(32, Math.floor(3600 / maxSide)));
  var m = numberMargin(grid, cs);
  var pad = 24, gridW = grid.w * cs, gridH = grid.h * cs;
  var list = countColors(grid);
  var W = Math.max(gridW + m.left + pad * 2, 640);
  var colW = 210, ncol = Math.max(1, Math.floor((W - pad * 2) / colW));
  var legendRows = Math.ceil(list.length / ncol);
  var titleH = 76, legendH = legendRows * 36 + 70;
  var H = titleH + m.top + gridH + pad + legendH;
  var cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  var ctx = cv.getContext('2d');
  ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = '#17656A';
  ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  ctx.font = '700 28px -apple-system,"PingFang TC","Microsoft JhengHei",sans-serif';
  ctx.fillText(title || '拚豆排列圖', pad, 40);
  ctx.fillStyle = '#555';
  ctx.font = '18px -apple-system,"PingFang TC","Microsoft JhengHei",sans-serif';
  ctx.fillText(sizeText(grid) + '（每顆 ' + BEAD_MM + ' mm）', pad, 66);
  var gx = pad + m.left + Math.max(0, (W - pad * 2 - m.left - gridW) / 2);
  drawGrid(ctx, grid, pal, { cell: cs, ox: gx, oy: titleH + m.top, codes: true, numbers: true, numSize: m.ns });
  ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  var ly = titleH + m.top + gridH + pad + 20;
  var total = list.reduce(function (s, x) { return s + x.count; }, 0);
  ctx.fillStyle = '#222';
  ctx.font = '700 20px -apple-system,"PingFang TC","Microsoft JhengHei",sans-serif';
  ctx.fillText('需要的豆子（共 ' + total + ' 顆，' + list.length + ' 色）', pad, ly);
  ly += 18;
  ctx.font = '17px -apple-system,"PingFang TC","Microsoft JhengHei",sans-serif';
  list.forEach(function (it, i) {
    var col = i % ncol, row = Math.floor(i / ncol);
    var x = pad + col * colW, y = ly + row * 36;
    var c = pal[it.idx];
    ctx.fillStyle = c.hex; ctx.fillRect(x, y + 6, 26, 26);
    ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 1; ctx.strokeRect(x + 0.5, y + 6.5, 25, 25);
    ctx.fillStyle = '#222'; ctx.textBaseline = 'middle';
    ctx.fillText(c.code + ' ' + c.name + '  × ' + it.count, x + 34, y + 20);
  });
  return cv;
}

// 列印：每格剛好 2.6 mm，太大就切成幾張
export function buildPrint(area, grid, pal, title) {
  area.innerHTML = '';
  var maxCols = 68, maxRows = 90, cs = 24;
  var h = document.createElement('div');
  h.className = 'p-head';
  h.innerHTML = '<b></b><span></span>';
  h.firstChild.textContent = title || '拚豆排列圖';
  h.lastChild.textContent = sizeText(grid) + '。列印時請把縮放設成 100%（實際大小），每格就是 ' + BEAD_MM + ' mm。';
  area.appendChild(h);
  var tiles = [];
  for (var y = 0; y < grid.h; y += maxRows) for (var x = 0; x < grid.w; x += maxCols) tiles.push({ x: x, y: y });
  tiles.forEach(function (t, i) {
    var cols = Math.min(maxCols, grid.w - t.x), rows = Math.min(maxRows, grid.h - t.y);
    var m = numberMargin(grid, cs);
    var cv = document.createElement('canvas');
    cv.width = m.left + cols * cs + 4; cv.height = m.top + rows * cs + 4;
    var ctx = cv.getContext('2d');
    ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, cv.width, cv.height);
    drawGrid(ctx, grid, pal, { cell: cs, x0: t.x, y0: t.y, cols: cols, rows: rows, ox: m.left, oy: m.top, codes: true, numbers: true, numSize: m.ns });
    cv.style.width = (cv.width / cs * BEAD_MM).toFixed(2) + 'mm';
    cv.style.height = (cv.height / cs * BEAD_MM).toFixed(2) + 'mm';
    var box = document.createElement('div');
    box.className = 'p-tile';
    if (tiles.length > 1) {
      var cap = document.createElement('div');
      cap.className = 'p-cap';
      cap.textContent = '第 ' + (i + 1) + ' / ' + tiles.length + ' 張（第 ' + (t.x + 1) + '–' + (t.x + cols) + ' 欄，第 ' + (t.y + 1) + '–' + (t.y + rows) + ' 列）';
      box.appendChild(cap);
    }
    box.appendChild(cv);
    area.appendChild(box);
  });
  var list = countColors(grid);
  var total = list.reduce(function (s, x) { return s + x.count; }, 0);
  var tb = document.createElement('div');
  tb.className = 'p-legend';
  var html = '<div class="p-lt">需要的豆子（共 ' + total + ' 顆，' + list.length + ' 色）</div><div class="p-items">';
  list.forEach(function (it) {
    var c = pal[it.idx];
    html += '<span class="p-it"><i style="background:' + c.hex + '"></i>' + esc(c.code + ' ' + c.name) + ' × ' + it.count + '</span>';
  });
  tb.innerHTML = html + '</div>';
  area.appendChild(tb);
}

export function esc(s) {
  return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; });
}
