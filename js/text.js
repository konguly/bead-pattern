// 文字 → 拚豆格子（每個字 16×16）
import { unifontGlyph, deviceGlyph, bolden } from './font.js?v=1';

var CELL = 16;

function blankGlyph(w) { return { w: w, h: CELL, px: new Uint8Array(w * CELL), blank: true }; }

function centerTo16(g) {
  if (g.w >= CELL) return g;
  var off = (CELL - g.w) >> 1, px = new Uint8Array(CELL * CELL), color = g.color ? new Array(CELL * CELL) : null;
  for (var r = 0; r < CELL; r++) for (var c = 0; c < g.w; c++) {
    px[r * CELL + c + off] = g.px[r * g.w + c];
    if (color) color[r * CELL + c + off] = g.color[r * g.w + c];
  }
  return { w: CELL, h: CELL, px: px, color: color, blank: g.blank };
}

function glyphFor(ch, o) {
  var cp = ch.codePointAt(0);
  var isAscii = cp >= 0x20 && cp <= 0x7E;
  if (ch === ' ' || ch === '\u3000') return blankGlyph(o.narrowLatin && ch === ' ' ? 8 : CELL);
  var g = null;
  if (o.font === 'unifont') {
    var look = cp;
    if (isAscii && !o.narrowLatin) look = cp + 0xFEE0; // 改用全形字，比較大
    g = unifontGlyph(look) || unifontGlyph(cp);
    if (g && o.bold) g = bolden(g);
  }
  if (!g) g = deviceGlyph(ch, CELL, o.bold);
  if (g.w < CELL && !(o.narrowLatin && isAscii)) g = centerTo16(g);
  return g;
}

// opts: font, bold, narrowLatin, perLine, gap, vertical, fg, bg(-1 = 不放豆), colorToIdx(rgb)
export function buildTextGrid(text, o) {
  var lines = [];
  text.replace(/\r/g, '').split('\n').forEach(function (line) {
    var chars = Array.from(line);
    if (!chars.length) return;
    if (o.perLine > 0) {
      for (var i = 0; i < chars.length; i += o.perLine) lines.push(chars.slice(i, i + o.perLine));
    } else lines.push(chars);
  });
  // 去掉每行結尾的空白
  lines = lines.map(function (l) { while (l.length && /\s/.test(l[l.length - 1])) l.pop(); return l; })
    .filter(function (l) { return l.length; });
  if (!lines.length) return null;

  var gap = o.gap, placed = [], W = 0, H = 0;
  if (!o.vertical) {
    lines.forEach(function (chars, li) {
      var x = 0, y = li * (CELL + gap);
      chars.forEach(function (ch, ci) {
        var g = glyphFor(ch, o);
        placed.push({ x: x, y: y, g: g, ch: ch });
        x += g.w + (ci < chars.length - 1 ? gap : 0);
      });
      W = Math.max(W, x); H = y + CELL;
    });
  } else {
    var n = lines.length;
    lines.forEach(function (chars, li) {
      var x = (n - 1 - li) * (CELL + gap);
      chars.forEach(function (ch, ci) {
        var g = glyphFor(ch, o);
        if (g.w < CELL) g = centerTo16(g);
        var y = ci * (CELL + gap);
        placed.push({ x: x, y: y, g: g, ch: ch });
        H = Math.max(H, y + CELL);
      });
    });
    W = n * (CELL + gap) - gap;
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
