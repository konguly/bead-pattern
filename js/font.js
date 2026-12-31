// 點陣字（GNU Unifont 16×16）讀取，與手機內建字型的點陣化
var FONT_VER = 1;
var chunks = {};   // chunk id -> Promise<Uint8Array|null>

function loadChunk(id) {
  if (!chunks[id]) {
    var name = (id < 16 ? '0' : '') + id.toString(16);
    chunks[id] = fetch('font/u' + name + '.bin?v=' + FONT_VER).then(function (r) {
      if (!r.ok) return null;
      return r.arrayBuffer().then(function (b) { return new Uint8Array(b); });
    }).catch(function () { delete chunks[id]; return null; });
  }
  return chunks[id];
}

// 同步取字（必須先等 ready(text) 完成）。回傳 {w, h, px: Uint8Array(w*h)} 或 null（沒有這個字）
export function unifontGlyph(cp) {
  if (cp > 0xFFFF) return null;
  var p = chunks[cp >> 10];
  if (!p || !p.__data) return null;
  var d = p.__data, i = cp & 1023;
  var kind = (d[i >> 2] >> ((i & 3) * 2)) & 3;
  if (!kind) return null;
  var w = kind === 2 ? 16 : 8, px = new Uint8Array(w * 16), off = 256 + i * 32;
  for (var r = 0; r < 16; r++) {
    for (var c = 0; c < w; c++) {
      if (d[off + 2 * r + (c >> 3)] & (0x80 >> (c & 7))) px[r * w + c] = 1;
    }
  }
  return { w: w, h: 16, px: px };
}

// preload 完成後把資料掛上去，讓 unifontGlyph 可以同步使用
export function ready(text) {
  var ids = {};
  Array.from(text).forEach(function (ch) {
    var cp = ch.codePointAt(0);
    if (cp <= 0xFFFF) ids[cp >> 10] = 1;
  });
  return Promise.all(Object.keys(ids).map(function (k) {
    var p = loadChunk(+k);
    return p.then(function (data) { if (data) p.__data = data; return data; });
  }));
}

// 粗體：往右多描一格
export function bolden(g) {
  var w = g.w, h = g.h, px = new Uint8Array(w * h);
  for (var r = 0; r < h; r++) for (var c = 0; c < w; c++) {
    if (g.px[r * w + c] || (c > 0 && g.px[r * w + c - 1])) px[r * w + c] = 1;
  }
  return { w: w, h: h, px: px, color: g.color };
}

var devCanvas = null;
var DEV_FONT = '"PingFang TC","Heiti TC","Microsoft JhengHei","Noto Sans TC","Noto Sans CJK TC",system-ui,sans-serif';

// 用手機或電腦內建的字型畫字，再縮成 16×16。彩色字（emoji）保留顏色。
export function deviceGlyph(ch, size, bold) {
  var S = 12, W = size * S;
  if (!devCanvas) devCanvas = document.createElement('canvas');
  devCanvas.width = W; devCanvas.height = W;
  var ctx = devCanvas.getContext('2d', { willReadFrequently: true });
  ctx.clearRect(0, 0, W, W);
  ctx.fillStyle = '#000';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = (bold ? '900 ' : '700 ') + Math.round(W * 0.92) + 'px ' + DEV_FONT;
  ctx.fillText(ch, W / 2, W / 2 + W * 0.02);
  var data = ctx.getImageData(0, 0, W, W).data;
  var px = new Uint8Array(size * size), color = null, colored = false;
  var cols = new Array(size * size);
  for (var r = 0; r < size; r++) for (var c = 0; c < size; c++) {
    var a = 0, rr = 0, gg = 0, bb = 0;
    for (var y = 0; y < S; y++) for (var x = 0; x < S; x++) {
      var o = ((r * S + y) * W + c * S + x) * 4, al = data[o + 3];
      a += al; rr += data[o] * al; gg += data[o + 1] * al; bb += data[o + 2] * al;
    }
    var cov = a / (255 * S * S);
    if (cov >= 0.42) {
      px[r * size + c] = 1;
      rr /= a; gg /= a; bb /= a;
      cols[r * size + c] = [rr, gg, bb];
      if (Math.abs(rr - gg) > 24 || Math.abs(gg - bb) > 24 || Math.max(rr, gg, bb) > 90) colored = true;
    }
  }
  if (colored) color = cols;
  return { w: size, h: size, px: px, color: color };
}
