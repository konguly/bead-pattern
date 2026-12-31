// 文字 → 拚豆格子（每個字預設 16×16，可調）
import { unifontGlyph, deviceGlyph, bolden } from './font.js?v=7';

function blankGlyph(w, h) { return { w: w, h: h, px: new Uint8Array(w * h), blank: true }; }

function centerTo(g, W) {
  if (g.w >= W) return g;
  var off = (W - g.w) >> 1, px = new Uint8Array(W * g.h), color = g.color ? new Array(W * g.h) : null;
  for (var r = 0; r < g.h; r++) for (var c = 0; c < g.w; c++) {
    px[r * W + c + off] = g.px[r * g.w + c];
    if (color) color[r * W + c + off] = g.color[r * g.w + c];
  }
  return { w: W, h: g.h, px: px, color: color, blank: g.blank };
}

// 點陣字整數倍放大（16 → 32、48）
function scaleGlyph(g, k) {
  if (k === 1) return g;
  var w = g.w * k, h = g.h * k, px = new Uint8Array(w * h);
  for (var r = 0; r < h; r++) for (var c = 0; c < w; c++) px[r * w + c] = g.px[((r / k) | 0) * g.w + ((c / k) | 0)];
  return { w: w, h: h, px: px };
}

// 點陣字只有 16 的整數倍能用
export function unifontOk(size) { return size % 16 === 0; }

function glyphFor(ch, o) {
  var N = o.size, cp = ch.codePointAt(0);
  var isAscii = cp >= 0x20 && cp <= 0x7E;
  var useUni = o.font === 'unifont' && unifontOk(N);
  if (ch === ' ' || ch === '\u3000') return blankGlyph(o.narrowLatin && ch === ' ' ? Math.ceil(N / 2) : N, N);
  var g = null;
  if (useUni) {
    var look = cp;
    if (isAscii && !o.narrowLatin) look = cp + 0xFEE0; // 改用全形字，比較大
    g = unifontGlyph(look) || unifontGlyph(cp);
    if (g && o.bold) g = bolden(g);
    if (g) g = scaleGlyph(g, N / 16);
  }
  if (!g) g = deviceGlyph(ch, N, o.bold);
  if (g.w < N && !(o.narrowLatin && isAscii)) g = centerTo(g, N);
  return g;
}

// opts: size, font, bold, narrowLatin, perLine, gap, vertical, fg, bg(-1 = 不放豆), colorToIdx(rgb)
export function buildTextGrid(text, o) {
  var N = o.size;
  var lines = [];
  text.replace(/\r/g, '').split('\n').forEach(function (line) {
    var chars = Array.from(line);
    if (!chars.length) return;
    if (o.perLine > 0) {
      for (var i = 0; i < chars.length; i += o.perLine) lines.push(chars.slice(i, i + o.perLine));
    } else lines.push(chars);
  });
  lines = lines.map(function (l) { while (l.length && /\s/.test(l[l.length - 1])) l.pop(); return l; })
    .filter(function (l) { return l.length; });
  if (!lines.length) return null;

  var gap = o.gap, placed = [], W = 0, H = 0;
  if (!o.vertical) {
    lines.forEach(function (chars, li) {
      var x = 0, y = li * (N + gap);
      chars.forEach(function (ch, ci) {
        var g = glyphFor(ch, o);
        placed.push({ x: x, y: y, g: g });
        x += g.w + (ci < chars.length - 1 ? gap : 0);
      });
      W = Math.max(W, x); H = y + N;
    });
  } else {
    var n = lines.length;
    lines.forEach(function (chars, li) {
      var x = (n - 1 - li) * (N + gap);
      chars.forEach(function (ch, ci) {
        var g = glyphFor(ch, o);
        if (g.w < N) g = centerTo(g, N);
        var y = ci * (N + gap);
        placed.push({ x: x, y: y, g: g });
        H = Math.max(H, y + N);
      });
    });
    W = n * (N + gap) - gap;
  }

  var cells = new Int16Array(W * H).fill(-1), blocks = [];
  placed.forEach(function (p) {
    var g = p.g;
    // 分開的時候，空白就是空位，不放豆
    if (g.blank && gap > 0) return;
    for (var r = 0; r < g.h; r++) for (var c = 0; c < g.w; c++) {
      var v;
      if (g.px[r * g.w + c]) v = g.color ? o.colorToIdx(g.color[r * g.w + c]) : o.fg;
      else v = o.bg;
      cells[(p.y + r) * W + p.x + c] = v;
    }
    blocks.push({ x: p.x, y: p.y, w: g.w, h: g.h });
  });
  return { w: W, h: H, cells: cells, blocks: blocks, kind: 'text' };
}
