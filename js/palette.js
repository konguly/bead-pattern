// 色盤：預設通用色、儲存、色差計算
export var DEFAULT_PALETTE = [
  ['01', '白', '#FFFFFF'], ['02', '米白', '#F3ECDC'], ['03', '淺灰', '#C8C8C8'],
  ['04', '灰', '#8E8E8E'], ['05', '深灰', '#555555'], ['06', '黑', '#1E1E1E'],
  ['07', '淺粉', '#F9C9D6'], ['08', '粉紅', '#F38BB1'], ['09', '桃紅', '#E4407D'],
  ['10', '紅', '#D7262D'], ['11', '酒紅', '#8E1F2C'], ['12', '珊瑚紅', '#F27B6B'],
  ['13', '淺橘', '#F9B27A'], ['14', '橘', '#F07A25'], ['15', '淺膚', '#F7DCC4'],
  ['16', '膚色', '#EDB88E'], ['17', '奶茶', '#C9A27C'], ['18', '淺咖啡', '#A3714B'],
  ['19', '咖啡', '#6E4528'], ['20', '深咖啡', '#43291A'], ['21', '淺黃', '#FBEA92'],
  ['22', '黃', '#F7D21B'], ['23', '金黃', '#E9A81C'], ['24', '淺綠', '#B9E39A'],
  ['25', '草綠', '#7DC243'], ['26', '綠', '#2E9B47'], ['27', '深綠', '#1D5E33'],
  ['28', '橄欖綠', '#7E8B3A'], ['29', '薄荷綠', '#9EE0C9'], ['30', '湖水綠', '#2DB5A6'],
  ['31', '淺藍', '#A9D7F2'], ['32', '天藍', '#4FAEE6'], ['33', '藍', '#2462C5'],
  ['34', '深藍', '#1C2F6E'], ['35', '淺紫', '#CDB6E6'], ['36', '紫', '#8A57C2'],
  ['37', '深紫', '#4D2A7C'], ['38', '粉紫', '#E3A5D9']
];

var KEY = 'bead.palette.v1';

export function defaultPalette() {
  return DEFAULT_PALETTE.map(function (c) { return { code: c[0], name: c[1], hex: c[2], on: true }; });
}

export function loadPalette() {
  try {
    var s = localStorage.getItem(KEY);
    if (s) {
      var arr = JSON.parse(s);
      if (Array.isArray(arr) && arr.length) {
        return arr.filter(function (c) { return c && /^#[0-9a-fA-F]{6}$/.test(c.hex); }).map(function (c) {
          return { code: String(c.code || ''), name: String(c.name || ''), hex: c.hex.toUpperCase(), on: c.on !== false };
        });
      }
    }
  } catch (e) { }
  return defaultPalette();
}

export function savePalette(p) {
  try { localStorage.setItem(KEY, JSON.stringify(p)); } catch (e) { }
}

export function hexToRgb(hex) {
  var n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

export function rgbToHex(r, g, b) {
  function h(v) { v = Math.max(0, Math.min(255, Math.round(v))); return (v < 16 ? '0' : '') + v.toString(16); }
  return ('#' + h(r) + h(g) + h(b)).toUpperCase();
}

function lin(c) { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
export function srgbToLinear(c) { return lin(c); }
export function linearToSrgb(v) {
  v = v <= 0.0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - 0.055;
  return Math.max(0, Math.min(255, v * 255));
}

export function rgbToLab(r, g, b) {
  var R = lin(r), G = lin(g), B = lin(b);
  var X = (R * 0.4124564 + G * 0.3575761 + B * 0.1804375) / 0.95047;
  var Y = (R * 0.2126729 + G * 0.7151522 + B * 0.0721750);
  var Z = (R * 0.0193339 + G * 0.1191920 + B * 0.9503041) / 1.08883;
  function f(t) { return t > 0.008856 ? Math.cbrt(t) : (7.787 * t + 16 / 116); }
  var fx = f(X), fy = f(Y), fz = f(Z);
  return [116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)];
}

// CIEDE2000
export function deltaE(l1, l2) {
  var L1 = l1[0], a1 = l1[1], b1 = l1[2], L2 = l2[0], a2 = l2[1], b2 = l2[2];
  var rad = Math.PI / 180;
  var C1 = Math.sqrt(a1 * a1 + b1 * b1), C2 = Math.sqrt(a2 * a2 + b2 * b2);
  var Cm = (C1 + C2) / 2, Cm7 = Math.pow(Cm, 7);
  var G = 0.5 * (1 - Math.sqrt(Cm7 / (Cm7 + 6103515625)));
  var a1p = a1 * (1 + G), a2p = a2 * (1 + G);
  var C1p = Math.sqrt(a1p * a1p + b1 * b1), C2p = Math.sqrt(a2p * a2p + b2 * b2);
  var h1p = Math.atan2(b1, a1p) / rad; if (h1p < 0) h1p += 360;
  var h2p = Math.atan2(b2, a2p) / rad; if (h2p < 0) h2p += 360;
  var dL = L2 - L1, dC = C2p - C1p, dh = 0;
  if (C1p * C2p !== 0) {
    dh = h2p - h1p;
    if (dh > 180) dh -= 360; else if (dh < -180) dh += 360;
  }
  var dH = 2 * Math.sqrt(C1p * C2p) * Math.sin(dh * rad / 2);
  var Lm = (L1 + L2) / 2, Cmp = (C1p + C2p) / 2, hm = h1p + h2p;
  if (C1p * C2p !== 0) {
    if (Math.abs(h1p - h2p) > 180) hm = (h1p + h2p + (h1p + h2p < 360 ? 360 : -360)) / 2;
    else hm = (h1p + h2p) / 2;
  }
  var T = 1 - 0.17 * Math.cos((hm - 30) * rad) + 0.24 * Math.cos(2 * hm * rad) +
    0.32 * Math.cos((3 * hm + 6) * rad) - 0.20 * Math.cos((4 * hm - 63) * rad);
  var dTh = 30 * Math.exp(-Math.pow((hm - 275) / 25, 2));
  var Cmp7 = Math.pow(Cmp, 7);
  var RC = 2 * Math.sqrt(Cmp7 / (Cmp7 + 6103515625));
  var Lm50 = (Lm - 50) * (Lm - 50);
  var SL = 1 + 0.015 * Lm50 / Math.sqrt(20 + Lm50);
  var SC = 1 + 0.045 * Cmp, SH = 1 + 0.015 * Cmp * T;
  var RT = -Math.sin(2 * dTh * rad) * RC;
  var x = dL / SL, y = dC / SC, z = dH / SH;
  return Math.sqrt(x * x + y * y + z * z + RT * y * z);
}

// 在指定的色號清單（palette 索引）裡找最接近的顏色
export function nearest(lab, labs, idxList) {
  var best = -1, bd = 1e9;
  for (var k = 0; k < idxList.length; k++) {
    var i = idxList[k];
    var d = deltaE(lab, labs[i]);
    if (d < bd) { bd = d; best = i; }
  }
  return best;
}

export function paletteLabs(p) {
  return p.map(function (c) { var rgb = hexToRgb(c.hex); return rgbToLab(rgb[0], rgb[1], rgb[2]); });
}

// 文字放在這個顏色上時要用黑字還是白字
export function textOn(hex) {
  var rgb = hexToRgb(hex);
  var y = 0.2126 * lin(rgb[0]) + 0.7152 * lin(rgb[1]) + 0.0722 * lin(rgb[2]);
  return y > 0.36 ? '#222' : '#fff';
}

// 匯入文字清單：每行「色號 名稱 #RRGGBB」，名稱可省略
export function parsePaletteText(txt) {
  var out = [];
  txt.split(/\r?\n/).forEach(function (line) {
    var m = line.match(/#?([0-9a-fA-F]{6})\b/);
    if (!m) return;
    var hex = '#' + m[1].toUpperCase();
    var rest = line.replace(m[0], ' ').replace(/[,，\t]/g, ' ').trim().split(/\s+/).filter(Boolean);
    var code = rest[0] || String(out.length + 1);
    var name = rest.slice(1).join(' ') || code;
    out.push({ code: code, name: name, hex: hex, on: true });
  });
  return out;
}
