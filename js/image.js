// 圖片 → 拚豆格子（預設 29×29）
import { rgbToLab, deltaE, nearest, srgbToLinear, linearToSrgb } from './palette.js?v=1';

var SS = 12; // 每格取樣 12×12 點
var work = null;

// crop: {zoom, cx, cy}，zoom=1 表示短邊剛好放滿正方形
export function cropRect(img, crop) {
  var iw = img.naturalWidth || img.width, ih = img.naturalHeight || img.height;
  var s = Math.min(iw, ih) / crop.zoom;
  return { x: crop.cx * iw - s / 2, y: crop.cy * ih - s / 2, s: s, iw: iw, ih: ih };
}

export function drawCrop(ctx, img, crop, size) {
  var r = cropRect(img, crop), k = size / r.s;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, size, size);
  ctx.imageSmoothingEnabled = true;
  if ('imageSmoothingQuality' in ctx) ctx.imageSmoothingQuality = 'high';
  ctx.setTransform(k, 0, 0, k, -r.x * k, -r.y * k);
  ctx.drawImage(img, 0, 0, r.iw, r.ih);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}

var LUT = null;
function lut() {
  if (!LUT) { LUT = new Float32Array(256); for (var i = 0; i < 256; i++) LUT[i] = srgbToLinear(i); }
  return LUT;
}

// 取出每格的顏色與不透明度。mode 'edge'：格子裡有兩種顏色時取佔比較多的那種（邊緣比較清楚）；'mean'：取平均
function sample(img, crop, N, mode) {
  var W = N * SS, L = lut();
  if (!work) work = document.createElement('canvas');
  work.width = W; work.height = W;
  var ctx = work.getContext('2d', { willReadFrequently: true });
  drawCrop(ctx, img, crop, W);
  var d = ctx.getImageData(0, 0, W, W).data;
  var out = [], n = SS * SS;
  var R = new Float32Array(n), G = new Float32Array(n), B = new Float32Array(n), A = new Float32Array(n);
  for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) {
    var a = 0, mr = 0, mg = 0, mb = 0, k = 0;
    for (var y = 0; y < SS; y++) {
      var o = ((r * SS + y) * W + c * SS) * 4;
      for (var x = 0; x < SS; x++, o += 4, k++) {
        var al = d[o + 3] / 255;
        R[k] = L[d[o]]; G[k] = L[d[o + 1]]; B[k] = L[d[o + 2]]; A[k] = al;
        a += al; mr += R[k] * al; mg += G[k] * al; mb += B[k] * al;
      }
    }
    if (a <= 0) { out.push({ rgb: [255, 255, 255], a: 0 }); continue; }
    mr /= a; mg /= a; mb /= a;
    if (mode === 'edge') {
      var res = twoMeans(R, G, B, A, n, mr, mg, mb);
      if (res) { mr = res[0]; mg = res[1]; mb = res[2]; }
    }
    out.push({ rgb: [linearToSrgb(mr), linearToSrgb(mg), linearToSrgb(mb)], a: a / n });
  }
  return out;
}

// 把一格裡的取樣分成兩群，回傳比較大那群的平均；兩群很接近時回傳 null
function twoMeans(R, G, B, A, n, mr, mg, mb) {
  function dist(i, r, g, b) { var x = R[i] - r, y = G[i] - g, z = B[i] - b; return x * x + y * y + z * z; }
  var far = -1, fd = -1, i, dd;
  for (i = 0; i < n; i++) if (A[i] > 0.5) { dd = dist(i, mr, mg, mb); if (dd > fd) { fd = dd; far = i; } }
  if (far < 0 || fd < 0.0004) return null;
  var c1 = [R[far], G[far], B[far]], far2 = far;
  fd = -1;
  for (i = 0; i < n; i++) if (A[i] > 0.5) { dd = dist(i, c1[0], c1[1], c1[2]); if (dd > fd) { fd = dd; far2 = i; } }
  var c2 = [R[far2], G[far2], B[far2]], w1 = 0, w2 = 0;
  for (var it = 0; it < 5; it++) {
    var s1 = [0, 0, 0], s2 = [0, 0, 0];
    w1 = 0; w2 = 0;
    for (i = 0; i < n; i++) {
      if (A[i] <= 0.5) continue;
      if (dist(i, c1[0], c1[1], c1[2]) <= dist(i, c2[0], c2[1], c2[2])) { s1[0] += R[i]; s1[1] += G[i]; s1[2] += B[i]; w1++; }
      else { s2[0] += R[i]; s2[1] += G[i]; s2[2] += B[i]; w2++; }
    }
    if (w1) c1 = [s1[0] / w1, s1[1] / w1, s1[2] / w1];
    if (w2) c2 = [s2[0] / w2, s2[1] / w2, s2[2] / w2];
  }
  var dx = c1[0] - c2[0], dy = c1[1] - c2[1], dz = c1[2] - c2[2];
  if (dx * dx + dy * dy + dz * dz < 0.004) return null;
  return w1 >= w2 ? c1 : c2;
}

function adjust(rgb, o) {
  var r = rgb[0], g = rgb[1], b = rgb[2];
  var k = 1 + o.contrast / 100, add = o.bright * 2.55;
  r = (r - 128) * k + 128 + add; g = (g - 128) * k + 128 + add; b = (b - 128) * k + 128 + add;
  var y = 0.299 * r + 0.587 * g + 0.114 * b, s = 1 + o.sat / 100;
  r = y + (r - y) * s; g = y + (g - y) * s; b = y + (b - y) * s;
  function cl(v) { return Math.max(0, Math.min(255, v)); }
  return [cl(r), cl(g), cl(b)];
}

// 從四邊往內，把跟背景很像的格子拿掉
function removeBackground(labs, empty, N, tol) {
  var border = [];
  for (var i = 0; i < N; i++) {
    border.push(i, (N - 1) * N + i, i * N, i * N + N - 1);
  }
  border = border.filter(function (i) { return !empty[i]; });
  if (!border.length) return;
  // 找四邊最常見的顏色當背景
  var best = null, bestCount = -1;
  border.forEach(function (i) {
    var cnt = 0;
    border.forEach(function (j) { if (deltaE(labs[i], labs[j]) < tol) cnt++; });
    if (cnt > bestCount) { bestCount = cnt; best = labs[i]; }
  });
  var seen = new Uint8Array(N * N), stack = [];
  border.forEach(function (i) { if (deltaE(labs[i], best) < tol) { stack.push(i); seen[i] = 1; } });
  while (stack.length) {
    var i = stack.pop();
    empty[i] = 1;
    var r = (i / N) | 0, c = i % N;
    var nb = [];
    if (r > 0) nb.push(i - N);
    if (r < N - 1) nb.push(i + N);
    if (c > 0) nb.push(i - 1);
    if (c < N - 1) nb.push(i + 1);
    nb.forEach(function (j) {
      if (!seen[j] && !empty[j] && deltaE(labs[j], best) < tol) { seen[j] = 1; stack.push(j); }
    });
  }
}

// o: sampling('edge'|'mean'), maxColors, dither, removeBg, bgTol, bright, contrast, sat, denoise, fill(-1 = 不放豆)
// pal: {labs, enabled:[idx...]}
export function buildImageGrid(img, crop, N, o, pal) {
  var s = sample(img, crop, N, o.sampling), n = N * N;
  var labs = new Array(n), empty = new Uint8Array(n);
  for (var i = 0; i < n; i++) {
    var rgb = adjust(s[i].rgb, o);
    labs[i] = rgbToLab(rgb[0], rgb[1], rgb[2]);
    if (s[i].a < 0.5) empty[i] = 1;
  }
  if (o.removeBg) removeBackground(labs, empty, N, o.bgTol);

  var enabled = pal.enabled;
  var cells = new Int16Array(n).fill(-1);
  // 1. 先找最接近的顏色
  var count = {};
  for (i = 0; i < n; i++) {
    if (empty[i]) continue;
    var k = nearest(labs[i], pal.labs, enabled);
    cells[i] = k; count[k] = (count[k] || 0) + 1;
  }
  // 2. 顏色太多時，把用最少的顏色併到最接近的其他顏色
  var used = Object.keys(count).map(Number);
  var maxC = Math.max(1, o.maxColors);
  while (used.length > maxC) {
    used.sort(function (a, b) { return count[a] - count[b]; });
    var drop = used.shift();
    for (i = 0; i < n; i++) if (cells[i] === drop) {
      var k2 = nearest(labs[i], pal.labs, used);
      cells[i] = k2; count[k2]++;
    }
    delete count[drop];
  }
  // 3. 混色（抖色）
  if (o.dither && used.length > 1) {
    var err = labs.map(function (l) { return l.slice(); });
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) {
      i = r * N + c;
      if (empty[i]) continue;
      var k3 = nearest(err[i], pal.labs, used);
      cells[i] = k3;
      var e = [err[i][0] - pal.labs[k3][0], err[i][1] - pal.labs[k3][1], err[i][2] - pal.labs[k3][2]];
      var spread = [[0, 1, 7 / 16], [1, -1, 3 / 16], [1, 0, 5 / 16], [1, 1, 1 / 16]];
      for (var t = 0; t < 4; t++) {
        var rr = r + spread[t][0], cc = c + spread[t][1];
        if (rr < N && cc >= 0 && cc < N && !empty[rr * N + cc]) {
          var q = err[rr * N + cc], f = spread[t][2] * 0.75;
          q[0] += e[0] * f; q[1] += e[1] * f; q[2] += e[2] * f;
        }
      }
    }
  }
  // 4. 清掉孤立的單顆雜點
  if (o.denoise) {
    var copy = cells.slice();
    for (r = 0; r < N; r++) for (c = 0; c < N; c++) {
      i = r * N + c;
      var v = copy[i], nb = [];
      if (r > 0) nb.push(copy[i - N]);
      if (r < N - 1) nb.push(copy[i + N]);
      if (c > 0) nb.push(copy[i - 1]);
      if (c < N - 1) nb.push(copy[i + 1]);
      if (nb.indexOf(v) >= 0) continue;
      var tally = {}, top = null, topN = 0;
      nb.forEach(function (x) { tally[x] = (tally[x] || 0) + 1; if (tally[x] > topN) { topN = tally[x]; top = x; } });
      if (topN >= 3) cells[i] = top;
    }
  }
  if (o.fill >= 0) for (i = 0; i < n; i++) if (cells[i] < 0) cells[i] = o.fill;

  var blocks = [];
  var B = 29;
  if (N > B && N % B === 0) {
    for (r = 0; r < N; r += B) for (c = 0; c < N; c += B) blocks.push({ x: c, y: r, w: B, h: B });
  }
  return { w: N, h: N, cells: cells, blocks: blocks, kind: 'image' };
}
