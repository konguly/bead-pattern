"""圖庫的圖案。由 make_gallery.py 用 SC = 1、2、3 各執行一次：
SC=1 是原尺寸；SC=2、3 用同一組座標，以更細的格子重新畫，再加上只有高解析度才有的細節。"""
import hashlib, math, struct
SC = globals().get('SC', 1)
SIZE = globals().get('SIZE', {})   # 原尺寸算出的畫布大小，精細版要一樣

DARK = dict(p for p in ('Wg ws gG GD DK pP Pm mr Rr rh oO Ob sS St tb bB Bh yY YJ Jb lL LN Nn nK cC CU Uu uK vV Vd qn xq zV kR eh du'.split()))
LIGHT = dict(p for p in ('wW gW Gg DG pW Pp mP Rk rR os Oo Ss tS bt Bb yW Yy JY lW Ll NL nN cW Cc UC uU vW Vv xW qx zp ko KD hB eL dV'.split()))
# 天空、海水這類可以漸層的相鄰顏色；其他交界（海平面、沙灘）保持清楚
BLEND = {'Cc', 'Vz', 'zP', 'Po', 'oO', 'ud', 'dV', 'oy', 'cC', 'CU', 'Uv', 'vz', 'zo', 'VP'}

def rnd(x, y, k=0):
    """固定的假亂數 0～1，每次產生的圖都一樣"""
    return int.from_bytes(hashlib.md5(struct.pack('<iii', x, y, k)).digest()[:2], 'little') / 65536

class Row:
    def __init__(s, g, y): s.g, s.y = g, y
    def __getitem__(s, x): return s.g.b[(s.y+s.g.p)*SC + SC//2][(x+s.g.p)*SC + SC//2]
    def __setitem__(s, x, c):
        """換掉這一格裡和中心同色的部分，保留細緻的邊緣"""
        old = s[x]
        y = s.y + s.g.p; x += s.g.p
        for Y in range(y*SC, y*SC+SC):
            for X in range(x*SC, x*SC+SC):
                if s.g.b[Y][X] == old: s.g.b[Y][X] = c
class Cells:
    def __init__(s, g): s.g = g
    def __getitem__(s, y): return Row(s.g, y)

class G:
    def __init__(s, w=16, h=16, pad=None):
        """pad：四周多留的空間，主角不會被切到；add() 時再置中、裁成剛好的大小"""
        s.p = (3 if w == 16 else 0) if pad is None else pad; s.ymax = 999
        s.w, s.h = w, h; s.W, s.H = (w+2*s.p)*SC, (h+2*s.p)*SC
        s.b = [['.']*s.W for _ in range(s.H)]; s.a = Cells(s); s.m = set(); s.line = set()
    def inb(s, x, y): return -s.p <= x < s.w+s.p and -s.p <= y < min(s.h+s.p, s.ymax)
    def px(s, x, y, c):
        if not s.inb(x, y): return
        x += s.p; y += s.p; s.m.add((x, y))
        for Y in range(y*SC, y*SC+SC):
            for X in range(x*SC, x*SC+SC): s.b[Y][X] = c; s.line.discard((X, Y))
    def pts(s, c, *xy):
        for i in range(0, len(xy), 2): s.px(xy[i], xy[i+1], c)
    def dot(s, c, *xy):
        """高解析度才有的單顆細節，座標用原尺寸的小數"""
        if SC == 1: return
        for i in range(0, len(xy), 2):
            X, Y = int((xy[i]+s.p)*SC), int((xy[i+1]+s.p)*SC)
            if 0 <= X < s.W and 0 <= Y < s.bot(): s.b[Y][X] = c
    def bot(s): return min(s.H, (s.ymax+s.p)*SC)
    def cut(s, y):
        """半身像：第 y 列以下不畫，外框會沿著切口收好"""
        s.ymax = y
        for Y in range(s.bot(), s.H): s.b[Y] = ['.']*s.W
    def center(s, size):
        """裁掉空白後置中"""
        ys = [y for y, r in enumerate(s.b) if any(c != '.' for c in r)]; xs = [x for x in range(s.W) if any(r[x] != '.' for r in s.b)]
        y0, y1, x0, x1 = ys[0], ys[-1]+1, xs[0], xs[-1]+1; n = size*SC
        t = (n-(y1-y0))//2; l = (n-(x1-x0))//2
        assert min(t, l, n-(y1-y0)-t, n-(x1-x0)-l) >= 1, (x1-x0, y1-y0, n)
        s.b = [['.']*n for _ in range(t)] + [['.']*l + s.b[y][x0:x1] + ['.']*(n-l-(x1-x0)) for y in range(y0, y1)] + [['.']*n for _ in range(n-t-(y1-y0))]
    def seg(s, c, x0, y0, x1, y1, w=0):
        """高解析度才有的細線"""
        if SC == 1: return
        n = int(max(abs(x1-x0), abs(y1-y0))*SC)+1
        for i in range(n+1):
            x, y = x0+(x1-x0)*i/n, y0+(y1-y0)*i/n
            if w: s.ell(x, y, w, w, c)
            else: s.dot(c, x, y)
    def ell(s, cx, cy, rx, ry, c, only=None):
        cx += s.p; cy += s.p
        for Y in range(s.bot()):
            v = (((Y+.5)/SC-cy)/ry)**2
            if v > 1: continue
            for X in range(s.W):
                if (((X+.5)/SC-cx)/rx)**2 + v <= 1:
                    if only is None or s.b[Y][X] in only: s.b[Y][X] = c; s.line.discard((X, Y))
    def rect(s, x0, y0, x1, y1, c):
        for y in range(y0, y1+1):
            for x in range(x0, x1+1): s.px(x, y, c)
    def poly(s, P, c, only=None):
        P = [(x+s.p, y+s.p) for x, y in P]
        for Yy in range(s.bot()):
            for Xx in range(s.W):
                X, Y = (Xx+.5)/SC, (Yy+.5)/SC; ins = False; j = len(P)-1
                for i in range(len(P)):
                    xi, yi = P[i]; xj, yj = P[j]
                    if (yi > Y) != (yj > Y) and X < (xj-xi)*(Y-yi)/(yj-yi)+xi: ins = not ins
                    j = i
                if ins and (only is None or s.b[Yy][Xx] in only): s.b[Yy][Xx] = c; s.line.discard((Xx, Yy))
    def outline(s, c='K', diag=False):
        s.round()
        for _ in range({1: 1, 2: 1, 3: 2}[SC]):
            add = []
            for y in range(s.H):
                for x in range(s.W):
                    if s.b[y][x] != '.': continue
                    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        X, Y = x+dx, y+dy
                        if 0 <= X < s.W and 0 <= Y < s.H and s.b[Y][X] != '.' and (s.b[Y][X] != c or (X, Y) in s.line):
                            add.append((x, y)); break
            for x, y in add: s.b[y][x] = c; s.line.add((x, y))
    def round(s):
        """把方方的格子修成圓角、斜線（只處理逐格畫的部分）"""
        if SC == 1 or not s.m: s.m = set(); return
        src = [r[:] for r in s.b]; near = {(x+dx, y+dy) for x, y in s.m for dx in (-1,0,1) for dy in (-1,0,1)}
        def at(x, y): return src[y][x] if 0 <= x < s.W and 0 <= y < s.H else None
        e = SC-1; mid = SC//2
        for x, y in near:
            if not (0 <= x < s.W//SC and 0 <= y < s.H//SC): continue
            X, Y = x*SC, y*SC; c = src[Y+mid][X+mid]
            if any(src[Y+j][X+i] != c for i in range(SC) for j in range(SC)): continue
            u, d, l, r = at(X+mid, Y-1), at(X+mid, Y+SC), at(X-1, Y+mid), at(X+SC, Y+mid)
            for p, q, o1, o2, cx, cy, sx, sy in ((u,l,d,r,0,0,1,1),(u,r,d,l,e,0,-1,1),(d,l,u,r,0,e,1,-1),(d,r,u,l,e,e,-1,-1)):
                if p is None or p != q or p == c: continue
                if o1 == p and o2 == p and not (SC == 3 and c in 'Wy' and p in 'ud'): continue   # 單獨一顆：只有星星修成十字
                if at(X+mid+(cx and SC or -SC), Y+mid+(cy and SC or -SC)) == c: continue   # 斜線要連著
                s.b[Y+cy][X+cx] = p
        s.m = set()
    def each(s, fn):
        """逐顆處理：fn(x, y, 目前顏色) 回傳新顏色或 None；x、y 是原尺寸座標（高解析度時有小數）"""
        for Y in range(s.H):
            for X in range(s.W):
                c = fn(X-s.p if SC == 1 else X/SC-s.p, Y-s.p if SC == 1 else Y/SC-s.p, s.b[Y][X])
                if c: s.b[Y][X] = c; s.m.discard((X//SC, Y//SC))
    def rows(s): return [''.join(r) for r in s.b]

    # ---- 高解析度的細節 ----
    def shade(s):
        """左上受光、右下陰影"""
        if SC == 1: return
        src = [r[:] for r in s.b]; dep = SC
        def out(x, y): return not (0 <= x < s.W and 0 <= y < s.H) or src[y][x] == '.' or (x, y) in s.line
        for y in range(s.H):
            for x in range(s.W):
                c = src[y][x]
                if c == '.' or (x, y) in s.line: continue
                if y+dep < s.H and x+dep < s.W and any(out(x+k, y+k) for k in range(1, dep+1)) and not any(out(x-k, y-k) for k in range(1, dep+1)):
                    if c in DARK and c != 'n': s.b[y][x] = DARK[c]
                elif c in LIGHT and x >= dep and y >= dep and not out(x-1, y-1) and out(x-2, y-2) and rnd(x//(SC*2), y//(SC*2), 3) > .25:
                    s.b[y][x] = LIGHT[c]
    def tex(s, c, kind, k=1.0, y0=0):
        """在顏色 c 的區域加材質"""
        if SC == 1: return
        src = [r[:] for r in s.b]; lo, hi = DARK.get(c, c), LIGHT.get(c, c)
        def ok(*P): return all(0 <= x < s.W and 0 <= y < s.H and src[y][x] == c for x, y in P)
        def put(P, col):
            for x, y in P:
                if 0 <= x < s.W and 0 <= y < s.H and src[y][x] == c: s.b[y][x] = col
        for y in range(int(y0*SC), s.H):
            for x in range(s.W):
                if src[y][x] != c: continue
                q = rnd(x, y, ord(c))
                if kind == 'fur':
                    P = [(x, y), (x, y+1)] + ([(x+1, y+2)] if SC == 3 else [])
                    pad = [(x+i, y+j) for i in (-1, 0, 1, 2) for j in (-1, 0, 1, 2, 3)]
                    if q < .05*k and ok(*pad): put(P, lo)
                    elif q > 1-.02*k and ok(*pad): put(P, hi)
                elif kind == 'water':
                    n = 2 + int(rnd(x, y, 9)*SC*2)
                    if q < .022*k and ok(*[(x+i, y) for i in range(n)]): put([(x+i, y) for i in range(n)], hi)
                    elif q > 1-.022*k and ok(*[(x+i, y) for i in range(n)]): put([(x+i, y) for i in range(n)], lo)
                elif kind == 'grass':
                    if q < .05*k: put([(x, y), (x, y-1)] + ([(x+1, y-2)] if SC == 3 else []), lo)
                    elif q > 1-.05*k: put([(x, y), (x+1, y-1)], hi)
                elif kind == 'leaf':
                    if q < .055*k: put([(x, y), (x+1, y), (x, y+1)], lo)
                    elif q > 1-.06*k: put([(x, y), (x-1, y)] + ([(x, y-1)] if SC == 3 else []), hi)
                elif kind == 'rock':
                    if q < .03*k: put([(x, y), (x+1, y+1), (x+1, y+2)] + ([(x+2, y+3)] if SC == 3 else []), lo)
                    elif q > 1-.03*k: put([(x, y), (x+1, y)], hi)
                elif kind == 'sand':
                    if q < .035*k: put([(x, y)], lo)
                    elif q > 1-.03*k: put([(x, y)], hi)
                elif kind == 'layer':   # 岩層
                    if (y + int(1.4*math.sin(x/(3.0*SC)))) % (2*SC+1) == 0 and q > .25: put([(x, y)], lo)

N = 29
D = []
def add(cat, name, g, *tex):
    """tex：('顏色', '材質'[, 密度])，高解析度時才畫"""
    if cat != 'block': g.round()
    if cat != 'nature': g.shade()
    for t in tex: g.tex(*t)
    for y in range(1, g.H-1) if g.p else ():   # 拿掉沒有連著的單顆
        for x in range(1, g.W-1):
            if g.b[y][x] != '.' and g.b[y-1][x] == g.b[y+1][x] == g.b[y][x-1] == g.b[y][x+1] == '.': g.b[y][x] = '.'
    if g.p:   # 主角圖案：置中並留白；大圖固定 29（一片板子），小圖至少 18
        n = SIZE.get(name)
        if not n:
            ys = [y for y, q in enumerate(g.b) if any(c != '.' for c in q)]; xs = [x for x in range(g.W) if any(q[x] != '.' for q in g.b)]
            n = max(29 if g.w == N else 18, ys[-1]-ys[0]+3, xs[-1]-xs[0]+3); SIZE[name] = n
        g.center(n)
    D.append({'cat': cat, 'name': name, 'rows': g.rows()})

def face(g, ex1, ex2, ey, mouth=None, blush=None, tall=True):
    g.pts('K', ex1, ey, ex2, ey)
    if tall: g.pts('K', ex1, ey+1, ex2, ey+1)
    if tall: g.dot('W', ex1+.34, ey+.34, ex2+.34, ey+.34)
    if blush: g.pts(blush[0], *blush[1:])
    if mouth: g.pts('K', *mouth)

# ---------- 萌萌小怪獸（原創） ----------
g = G(); g.ell(8, 10, 6.6, 3.8, 'W'); g.ell(5.6, 7.6, 3.2, 3.0, 'W'); g.ell(10.2, 6.8, 3.6, 3.6, 'W'); g.outline()
face(g, 5, 10, 8, mouth=(7,10, 8,10), blush=('P', 4,10, 11,10)); add('monster', '雲朵寶寶', g)

g = G(); g.ell(8, 10.2, 5.4, 4.8, 't'); g.ell(8, 11.6, 3.2, 2.6, 'w', only='t')
g.rect(7, 3, 8, 5, 'N'); g.ell(5.4, 3.4, 2.2, 1.3, 'L'); g.ell(10.6, 3.4, 2.2, 1.3, 'L'); g.outline()
face(g, 5, 10, 8, mouth=(7,11, 8,11), blush=('P', 4,10, 11,10)); add('monster', '芽芽球', g, ('t', 'fur', 1), ('L', 'fur', 1))

g = G()
P = []
for i in range(10):
    ang = -math.pi/2 + i*math.pi/5; r = 7.4 if i % 2 == 0 else 3.3
    P.append((8 + r*math.cos(ang), 8.8 + r*math.sin(ang)))
g.poly(P, 'z'); g.outline()
g.pts('K', 6,8, 9,8); g.pts('K', 7,10, 8,10); g.pts('P', 5,10, 10,10); add('monster', '星星精靈', g)

g = G(); g.ell(8, 7.2, 5.4, 5.2, 'W'); g.rect(3, 7, 12, 13, 'W')
for x in (3, 6, 9, 12): g.px(x, 13, '.')
for x in (4, 7, 10): g.px(x, 13, 'W')
g.outline()
face(g, 6, 9, 7, mouth=(7,10, 8,10), blush=('p', 5,9, 10,9)); add('monster', '小幽靈', g)

g = G(); g.ell(8, 10.8, 5.6, 4.6, 'v'); g.ell(4.8, 4.8, 1.4, 3.6, 'v'); g.ell(11.2, 4.8, 1.4, 3.6, 'v')
g.rect(4, 3, 4, 5, 'z'); g.rect(11, 3, 11, 5, 'z'); g.outline()
face(g, 6, 9, 9, mouth=(7,12, 8,12), blush=('P', 4,11, 11,11)); add('monster', '長耳團子', g, ('v', 'fur', 1))

g = G(); g.ell(8, 8.6, 3.8, 3.8, 'V')
g.poly([(4.6,6.8),(0.4,4.6),(1.2,8.2),(0.6,11.2),(3.4,10.2),(5,11.4)], 'V')
g.poly([(11.4,6.8),(15.6,4.6),(14.8,8.2),(15.4,11.2),(12.6,10.2),(11,11.4)], 'V')
g.pts('V', 5,4, 10,4); g.outline()
g.pts('W', 6,7, 9,7); g.pts('K', 6,8, 9,8); g.pts('W', 7,10, 8,10); add('monster', '小蝙蝠', g, ('V', 'fur', 1))

g = G(); g.ell(8, 9.5, 6.4, 5.6, 'x'); g.ell(8, 11, 3.6, 3, 'W', only='x')
g.poly([(3.2,5.4),(4.6,1.6),(6.4,4.6)], 'q'); g.poly([(12.8,5.4),(11.4,1.6),(9.6,4.6)], 'q'); g.outline()
face(g, 5, 10, 7, mouth=(7,9, 8,9), blush=('P', 4,9, 11,9)); g.pts('W', 7,10); add('monster', '薄荷小角獸', g, ('x', 'fur', 1))

# ---------- 方塊小人（原創） ----------
g = G()
g.rect(4, 1, 11, 2, 'N'); g.rect(3, 2, 12, 2, 'N'); g.rect(4, 3, 11, 7, 'S'); g.rect(4, 3, 11, 3, 'B')
g.pts('K', 6,5, 9,5); g.pts('W', 5,5, 10,5); g.rect(7, 7, 8, 7, 'b')
g.rect(4, 8, 11, 11, 'O'); g.rect(2, 8, 3, 11, 'O'); g.rect(12, 8, 13, 11, 'O'); g.rect(2, 12, 3, 12, 'S'); g.rect(12, 12, 13, 12, 'S')
g.rect(4, 12, 11, 13, 'D'); g.rect(4, 14, 6, 14, 'D'); g.rect(9, 14, 11, 14, 'D'); g.rect(4, 15, 6, 15, 'K'); g.rect(9, 15, 11, 15, 'K')
g.rect(7, 9, 8, 10, 'Y'); 
if SC > 1:
    for x in (5, 9): g.seg('b', x, 4.4, x+1.9, 4.4)
    g.seg('b', 4, 11.5, 12, 11.5); g.rect(7, 11, 8, 11, 'J'); g.dot('L', 5,2.2, 6,2.2, 7,2.2); g.seg('r', 7.9, 8, 7.9, 9)
add('block', '方塊勇者', g)

g = G()
g.rect(7, 0, 8, 0, 'R'); g.rect(7, 1, 8, 1, 'G'); g.rect(3, 2, 12, 8, 'g'); g.rect(3, 2, 12, 2, 'G'); g.rect(3, 8, 12, 8, 'G')
g.rect(5, 4, 6, 5, 'C'); g.rect(9, 4, 10, 5, 'C'); g.rect(6, 7, 9, 7, 'D')
g.rect(4, 9, 11, 13, 'G'); g.rect(6, 10, 9, 12, 'D'); g.pts('R', 7,11); g.pts('Y', 8,11)
g.rect(2, 9, 3, 12, 'g'); g.rect(12, 9, 13, 12, 'g'); g.rect(5, 14, 6, 15, 'D'); g.rect(9, 14, 10, 15, 'D'); 
if SC > 1:
    for x in (3.4, 12.2): g.dot('D', x, 2.4, x, 8.4)
    for x in (5, 9): g.dot('W', x+.2, 4.2, x+.6, 4.2); g.seg('U', x, 5.7, x+1.9, 5.7)
    for k in range(5): g.seg('G', 6.2+k*.8, 7, 6.2+k*.8, 7.8)
    g.seg('G', 6.4, 12.4, 9.4, 12.4); g.dot('L', 7,10.4, 8,10.4, 9,10.4)
add('block', '方塊機器人', g)

g = G()
g.rect(2, 4, 13, 13, 'O'); g.rect(2, 1, 4, 3, 'O'); g.rect(11, 1, 13, 3, 'O'); g.pts('p', 3,2, 12,2)
g.rect(2, 4, 13, 4, 'O'); g.rect(4, 10, 11, 13, 'w')
g.rect(4, 6, 5, 7, 'K'); g.rect(10, 6, 11, 7, 'K'); g.pts('W', 4,6, 10,6); g.rect(7, 9, 8, 9, 'P'); g.pts('K', 7,10, 8,10)
g.rect(2, 4, 13, 4, 'O'); g.pts('J', 6,4, 9,4, 7,5, 8,5)
add('block', '方塊小狐狸', g, ('O', 'fur', 1), ('w', 'fur', 0.6))

g = G()
g.rect(2, 4, 13, 13, 'B'); g.rect(1, 2, 4, 5, 'B'); g.rect(11, 2, 14, 5, 'B'); g.rect(2, 3, 3, 4, 'b'); g.rect(12, 3, 13, 4, 'b')
g.rect(5, 9, 10, 13, 't'); g.rect(4, 7, 5, 8, 'K'); g.rect(10, 7, 11, 8, 'K'); g.rect(7, 9, 8, 10, 'K'); g.rect(7, 12, 8, 12, 'B')
add('block', '方塊小熊', g, ('B', 'fur', 1.4), ('t', 'fur', 0.8))

# ---------- 動物 ----------
g = G(); g.ell(8, 9.6, 5.8, 5.4, 'Y'); g.ell(8, 4.6, 1.2, 1.4, 'Y'); g.outline()
face(g, 6, 9, 8, tall=True); g.pts('O', 7,10, 8,10, 7,11, 8,11); g.pts('o', 4,11, 11,11)
g.pts('O', 6,15, 9,15); g.pts('J', 3,11, 12,11); add('animal', '小雞', g, ('Y', 'fur', 1))

g = G(); g.ell(8, 10.6, 5.8, 4.8, 'W'); g.ell(5.4, 4.4, 1.6, 3.8, 'W'); g.ell(10.6, 4.4, 1.6, 3.8, 'W')
g.rect(5, 2, 5, 6, 'p'); g.rect(10, 2, 10, 6, 'p'); g.outline()
face(g, 5, 10, 9); g.pts('P', 7,11, 8,11); g.pts('p', 4,12, 11,12); add('animal', '小白兔', g, ('W', 'fur', 0.6))

g = G(); g.ell(8, 9, 5.6, 6.4, 'u'); g.ell(8, 10.4, 3.8, 4.6, 'W', only='u'); g.ell(6.2, 6.6, 1.8, 2, 'W', only='u'); g.ell(9.8, 6.6, 1.8, 2, 'W', only='u')
g.outline(); g.pts('K', 6,6, 9,6, 6,7, 9,7); g.pts('O', 7,8, 8,8); g.pts('P', 5,9, 10,9)
g.pts('O', 5,15, 6,15, 9,15, 10,15); add('animal', '企鵝', g, ('u', 'fur', 1.6), ('W', 'fur', 0.4))

g = G(); g.ell(8, 9, 6.6, 6, 'W'); g.ell(3.4, 3.6, 2, 2, 'K'); g.ell(12.6, 3.6, 2, 2, 'K'); g.outline()
g.ell(5.2, 8.4, 1.6, 2, 'K', only='W'); g.ell(10.8, 8.4, 1.6, 2, 'K', only='W'); g.pts('W', 5,8, 10,8)
g.pts('K', 7,11, 8,11); g.pts('P', 3,11, 12,11); add('animal', '熊貓', g, ('W', 'fur', 0.6), ('K', 'fur', 1))

g = G()
for cx, cy in ((4,6),(8,4.6),(12,6),(3.6,10),(12.4,10),(5.4,13),(10.6,13),(8,13.4)): g.ell(cx, cy, 2.8, 2.6, 'w')
g.ell(8, 9.4, 4.2, 4.4, 'S'); g.outline()
g.pts('t', 3,8, 12,8, 2,9, 13,9)
face(g, 6, 9, 9); g.pts('P', 5,11, 10,11); g.pts('b', 7,11, 8,11); add('animal', '小綿羊', g, ('w', 'leaf', 1))

g = G(); g.ell(8, 9.4, 6, 5.6, 'o'); g.ell(3.2, 6, 1.8, 3.8, 'B'); g.ell(12.8, 6, 1.8, 3.8, 'B'); g.ell(8, 11.6, 3, 2.2, 'w', only='o'); g.outline()
face(g, 5, 10, 8); g.pts('K', 7,10, 8,10); g.pts('P', 8,12); add('animal', '小狗', g, ('o', 'fur', 1), ('B', 'fur', 1.4))

# ---------- 食物 ----------
g = G(); g.poly([(2.6,5),(13.4,5),(12.6,9),(8,15.4),(3.4,9)], 'R'); g.ell(8, 6, 5.4, 2.6, 'R'); g.outline()
g.rect(5, 2, 10, 3, 'N'); g.pts('N', 4,3, 11,3, 7,1, 8,1); g.pts('L', 6,2, 9,2)
g.pts('y', 5,7, 9,7, 7,9, 11,8, 4,9, 6,11, 9,11, 8,13); add('food', '草莓', g, ('R', 'sand', 0.7), ('N', 'fur', 1.4))

g = G(); g.ell(8, 3.5, 7.6, 10.2, 'N', only=None)
g2 = G(); g2.ell(8, 3.5, 7.6, 10.2, 'x'); 
g = G(); g.ell(8, 3.4, 7.5, 10, 'N'); g.ell(8, 3.4, 6.5, 9, 'x', only='N'); g.ell(8, 3.4, 5.7, 8.2, 'R', only='x')
g.rect(-3, -3, 18, 3, '.')
g.outline(); g.pts('K', 5,6, 8,5, 11,6, 7,8, 10,8, 8,10); add('food', '西瓜', g, ('R', 'sand', 1))

g = G(); g.ell(8, 8, 6.8, 6.8, 't'); g.ell(8, 7.6, 6.2, 6, 'P', only='t'); g.ell(8, 8, 2, 2, '.'); g.outline()
g.pts('Y', 4,5, 10,4, 12,8, 6,11, 9,12, 3,8, 7,3); g.pts('C', 6,4, 11,10, 4,10, 9,3, 12,6); g.pts('W', 8,4)

if SC > 1:
    for i in range(26):
        a = i*2.4; q = 3.2+rnd(i, 71)*2; g.seg('WYCLm'[i % 5], 8+math.cos(a)*q, 7.8+math.sin(a)*q*.95, 8.4+math.cos(a)*q, 7.8+math.sin(a)*q*.95+(.4 if i % 2 else 0))
add('food', '甜甜圈', g)

g = G(); g.poly([(4,8.6),(12,8.6),(8,15.6)], 'J'); g.ell(8, 6.6, 4.6, 3.6, 'P'); g.ell(8, 3.4, 2.6, 2.4, 'W'); g.outline()
g.pts('t', 6,10, 9,10, 7,12, 8,11); g.pts('R', 8,1); g.pts('K', 6,6, 9,6); g.pts('m', 5,7, 10,7)

if SC > 1:
    for k in range(-3, 6): g.poly([(3+k*1.7,9.6),(3.35+k*1.7,9.6),(9.35+k*1.7,16),(9+k*1.7,16)], 'b', only='Jt'); g.poly([(13-k*1.7,9.6),(12.65-k*1.7,9.6),(6.65-k*1.7,16),(7-k*1.7,16)], 'b', only='Jt')
    for i in range(12): g.dot('CYmL'[i % 4], 6.4+rnd(i,81)*3.2, 2+rnd(i,82)*2.6)
add('food', '冰淇淋', g)

g = G(); g.poly([(8,1.4),(14.6,13.6),(1.4,13.6)], 'W'); g.ell(8, 11.4, 6, 3.4, 'W'); g.rect(5, 11, 10, 14, 'K'); g.outline()
g.pts('K', 6,7, 9,7); g.pts('P', 5,8, 10,8); g.pts('K', 7,9, 8,9); add('food', '飯糰', g, ('W', 'leaf', 0.45), ('K', 'sand', 1))

# ---------- 節慶、符號 ----------
g = G(); g.ell(4.9, 5.6, 3.3, 3.3, 'R'); g.ell(11.1, 5.6, 3.3, 3.3, 'R'); g.poly([(1.7,6.4),(14.3,6.4),(8,14.4)], 'R'); g.rect(7, 4, 8, 6, 'R'); g.outline()
g.pts('W', 3,4, 3,5, 4,3); add('fest', '愛心', g)

g = G(); g.poly([(8,1.2),(12.6,7),(10.4,7),(14,11.6),(2,11.6),(5.6,7),(3.4,7)], 'N'); g.rect(7, 12, 8, 14, 'B'); g.outline()
g.pts('Y', 7,0, 8,0); g.pts('R', 7,5, 10,9, 5,10); g.pts('Y', 9,7, 6,8); g.pts('C', 8,10, 11,11); add('fest', '聖誕樹', g, ('N', 'leaf', 1.6), ('B', 'fur', 2))

g = G(); g.ell(8, 7.6, 3.4, 3.2, 'W'); g.ell(8, 12.2, 5, 3.6, 'W'); g.outline()
g.pts('K', 7,7, 9,7); g.pts('O', 8,8); g.rect(4, 10, 11, 10, 'R'); g.pts('R', 10,11, 10,12); g.pts('K', 8,12, 8,14)
g.rect(5, 3, 10, 3, 'u'); g.rect(6, 1, 9, 2, 'u'); 
if SC > 1:
    g.seg('B', 3.4, 11, .8, 8.6, .36); g.seg('B', 1.7, 9.4, .8, 10, .36); g.seg('B', 12.6, 11, 15.2, 8.6, .36); g.seg('B', 14.3, 9.4, 15.2, 10, .36); g.dot('r', 5,10.6, 7,10.6, 9,10.6, 11,10.6); g.seg('R', 6, 2.7, 9.9, 2.7)
    for i in range(5): g.dot('K', 6.4+i*.7, 9+math.sin(i*.8)*.5)
add('fest', '雪人', g, ('W', 'sand', 0.5))

g = G(); g.ell(8, 9.6, 7.2, 5.6, 'O'); g.rect(7, 2, 8, 4, 'n'); g.outline()
g.poly([(3.4,8.6),(6.4,8.6),(4.9,6.4)], 'K'); g.poly([(9.6,8.6),(12.6,8.6),(11.1,6.4)], 'K')
g.rect(4, 11, 11, 12, 'K'); g.pts('O', 6,11, 9,12); g.pts('L', 9,3); 
if SC > 1:
    for k, w in ((3.2,1.8),(5.4,1),(10.4,-1),(12.6,-1.8)):
        for i in range(24): t = i/23; y = 4.8+t*9.2; x = k - w*math.sin(t*math.pi)*.6; g.dot('b', x, y) if g.b[int((y+g.p)*SC)][int((x+g.p)*SC)] == 'O' else None
    g.poly([(4.3,8.5),(5.5,8.5),(4.9,7.5)], 'Y'); g.poly([(10.5,8.5),(11.7,8.5),(11.1,7.5)], 'Y')
add('fest', '南瓜燈', g)

g = G(); g.ell(8, 8.4, 6.6, 5.2, 'R'); g.rect(6, 1, 9, 2, 'J'); g.rect(6, 14, 9, 14, 'J'); g.outline()
g.rect(7, 3, 8, 3, 'J')
for y in range(4, 13):
    if g.a[y][4] == 'R': g.a[y][4] = 'r'
    if g.a[y][11] == 'R': g.a[y][11] = 'r'
g.pts('Y', 7,15, 8,15); g.rect(6, 7, 9, 9, 'Y'); 
if SC > 1:
    for y in (5, 6.2, 10.4, 11.6): g.each(lambda x, Y, c: 'J' if c == 'R' and y <= Y < y+1/SC else None)
    g.each(lambda x, y, c: 'J' if c == 'Y' and 6 <= x < 10 and 7 <= y < 10 and (x < 6.3 or x > 9.6 or y < 7.3 or y > 9.6) else None)
    g.poly([(8,7),(9.5,8.5),(8,10),(6.5,8.5)], 'R')
add('fest', '紅燈籠', g)

g = G(); g.ell(8, 8, 6.4, 6.4, 'Y'); g.outline(); g.ell(8, 8, 6.4, 6.4, 'Y', only='Y')
g.pts('K', 5,6, 10,6, 5,7, 10,7); g.pts('K', 4,10, 11,10, 5,11, 10,11, 6,12, 7,12, 8,12, 9,12); g.pts('o', 3,9, 12,9)
add('fest', '笑臉', g)

# ---------- 自然風景（原創，29×29＝一片板子） ----------
N = 29
def bands(g, *b, sea=None):
    """由上往下鋪色：(結束列, 顏色)…"""
    y = 0
    for end, c in b:
        for Y in range(y*SC, min(g.H, (end+1)*SC)): g.b[Y] = [c]*g.W
        y = end+1
    if SC == 1: return
    y = 0
    for (end, c), (_, c2) in zip(b, b[1:]):   # 色帶交界用交錯的豆子做漸層
        if c+c2 not in BLEND or sea == end: continue
        e = (end+1)*SC; n = SC
        for i in range(-n, n):
            t = (i+n+.5)/(2*n)
            for x in range(g.W):
                if (([0, 2, 1, 3][x % 4] + (2 if (e+i) % 2 else 0)) % 4 + .5)/4 < t: g.b[e+i][x] = c2
                else: g.b[e+i][x] = c
def hill(g, f, c, bottom=N-1, only=None):
    for x in range(N*SC):
        for y in range(max(0, int(round(f(x/SC)*SC))), (bottom+1)*SC):
            if only is None or g.b[y][x] in only: g.b[y][x] = c; g.m.discard((x//SC, y//SC))
def cloud(g, x, y, c='W'):
    if SC > 1:
        g.ell(x+3.5, y+1.5, 3.7, .9, c); g.ell(x+2.2, y+.9, 1.5, 1.2, c); g.ell(x+3.8, y+.2, 1.7, 1.5, c); g.ell(x+5.2, y+1, 1.2, 1, c)
        g.seg('g' if c == 'W' else c, x+1.2, y+2.1, x+5.8, y+2.1); return
    g.rect(x, y+1, x+6, y+1, c); g.rect(x+1, y, x+4, y, c); g.rect(x+2, y-1, x+3, y-1, c)
def pine(g, x, y, h, c='n', hi=None, trunk='B'):
    """x 中心、y 樹底、h 樹高"""
    if SC > 1:
        g.poly([(x+.1,y-.3),(x+.9,y-.3),(x+.9,y+1),(x+.1,y+1)], trunk); n = max(2, h//2)
        for i in range(n):
            t = y-h + i*h*.8/n; b = min(y+.2, t+h*.95/n+.6); w = .9 + i*(h*.42-.6)/max(1, n-1)
            g.poly([(x+.5,t),(x+.5+w,b),(x+.5-w,b)], c)
            for j in range(int(w*2)+1): g.dot(LIGHT.get(c, c) if not hi else hi, x+.5-w*.75+j*.42, b-.45-j*.12)
        return
    for i in range(h):
        w = (i % 3) + i//3 + (0 if i < 3 else 0)
        w = min(w, 1 + i//2)
        for dx in range(-w, w+1): g.px(x+dx, y-h+i, c)
        if hi and w: g.px(x-w, y-h+i, hi)
    g.px(x, y, trunk)

# 雪山湖景
g = G(N, N); bands(g, (5,'C'), (17,'c'), (28,'U')); cloud(g, 1, 3); cloud(g, 21, 5)
hill(g, lambda x: 11 + abs(x-25)*0.8, 'v', 17); hill(g, lambda x: 12 + abs(x-3)*0.7, 'v', 17)
def peak(x, y, c):
    if not 3 <= y < 18 or abs(x-14) > (y-3)*0.95 + (1 if SC == 1 else .5): return
    ridge = 15 if SC == 1 else 14.6 + .8*math.sin(y*1.3)
    if y < 9 + [0, 2, 1, 3, 1, 0, 2][int(x) % 7] - (0 if SC == 1 else abs(x % 1 - .5)*2.5): return 'W' if x < ridge else 'g'
    return 'V' if x < ridge else 'd'
g.each(peak)
hill(g, lambda x: 16, 'N', 17)
for x, h in ((2,7),(6,5),(23,5),(26,8)): pine(g, x, 17, h, 'n', 'N')
def lake(x, y, c):
    if y < 18: return
    if SC == 1:
        d = y-18; k = ('C' if d > 6 else 'c') if abs(x-14) < 12-d*1.15 else c
        return ('C' if k == 'U' else 'W') if (x*3 + y*7) % 11 == 0 and y % 2 == 0 else k
    # 高解析度：湖面真的映出雪山和森林
    d = (y-18)*1.25; w = math.sin(y*5)*.5; X = x + w
    if d < 1.4: return 'n'
    if abs(X-14) <= 14.3-d*.95 and d < 15: return ('c' if X < 14.6 else 'g') if d > 8.6 + math.sin(X*2)*.8 else ('v' if X < 14.6 else 'V')
    return 'C' if d < 9 else 'U'
g.each(lake); g.tex('U', 'water', 2, 18); g.tex('C', 'water', 1.5, 18); g.tex('v', 'water', 1.5); g.tex('V', 'water', .4); g.tex('N', 'grass')
if SC > 1:
    g.ell(8, 24.6, 2.6, .7, 'B'); g.ell(8, 24.1, 2.2, .5, 'b'); g.seg('K', 8, 21.6, 8, 24); g.poly([(8.3,21.4),(8.3,23.7),(10.4,23.7)], 'W'); g.poly([(7.7,22),(7.7,23.7),(6.4,23.7)], 'R')
add('nature', '雪山湖景', g)

# 海上夕陽
g = G(N, N); bands(g, (3,'V'), (6,'z'), (9,'P'), (12,'o'), (15,'O'), (28,'u'))
g.ell(14.5, 14.5, 6, 6, 'Y'); g.ell(14.5, 14.5, 4, 4, 'y')
g.rect(0, 16, 28, 28, 'U'); g.rect(0, 22, 28, 28, 'u')
for y, w in ((16,6),(17,5),(18,6),(19,3),(20,5),(21,2),(22,4),(23,2),(24,3),(25,1),(26,2)):
    g.rect(14-w, y, 14+w, y, 'O' if y % 2 else 'Y')
g.rect(1, 8, 6, 8, 'W'); g.rect(3, 7, 8, 7, 'W'); g.rect(21, 5, 27, 5, 'W'); g.rect(20, 6, 25, 6, 'W')
for x, y in ((6,12),(23,10)): g.pts('K', x-2,y-1, x-1,y-1, x,y, x+1,y-1, x+2,y-1)
for x, y in ((2,18),(4,18),(22,17),(24,17),(26,20),(1,21),(5,24),(6,24),(23,24),(24,24),(2,27),(26,27)): g.pts('C', x,y, x+1,y)
if SC > 1:
    g.tex('U', 'water', 2.2); g.tex('u', 'water', 2); g.tex('O', 'water', .5)
    g.poly([(22.6,15.6),(26.4,15.6),(25.8,16.6),(23.2,16.6)], 'K'); g.seg('K', 24.4, 12.4, 24.4, 15.6); g.poly([(24.7,12.4),(24.7,15.2),(26.6,15.2)], 'W'); g.poly([(24.2,13),(24.2,15.2),(22.8,15.2)], 'w')
add('nature', '海上夕陽', g)

# 椰子沙灘
g = G(N, N); bands(g, (12,'c'), (18,'C'), (28,'y')); g.ell(5, 5, 2.8, 2.8, 'Y'); cloud(g, 9, 4)
g.rect(0, 13, 28, 14, 'U')
hill(g, lambda x: 19 + 1.6*math.sin(x/4.0), 'y'); 
for x in range(N):
    y = int(round(19 + 1.6*math.sin(x/4.0))); g.px(x, y-1, 'W'); g.px(x, y, 'w')
for y in range(9, 25):
    x = int(round(22 - (y-9)*0.02*(24-y) - 1.2)); g.px(x, y, 'b'); g.px(x+1, y, 'B' if y % 3 == 0 else 'b')
cx, cy = 21, 8
for dx, dy in ((-1,-1),(-2,-2),(-3,-2),(-4,-2),(-5,-1),(-6,0),(1,-1),(2,-2),(3,-2),(4,-2),(5,-1),(6,0),
               (-1,0),(-2,0),(-3,1),(-4,2),(-4,3),(1,0),(2,0),(3,1),(4,2),(4,3),(0,-1),(0,-2),(-1,-3),(-2,-4),(1,-3),(2,-4),(0,0)):
    g.px(cx+dx, cy+dy, 'N'); g.px(cx+dx, cy+dy+1, 'n') if g.inb(cx+dx, cy+dy+1) and g.a[cy+dy+1][cx+dx] != 'N' else None
g.pts('B', 20,9, 22,9, 21,10)
# 遮陽傘
g.rect(7, 19, 7, 26, 'B'); g.ell(7.5, 21.5, 5.6, 6.2, 'R')
def parasol(x, y, c):
    if c != 'R' or not 1 <= x < 14: return
    if y > 20.99: return 'B' if 7 <= x < 8 else 'y'
    k = 5 + (x-7.5)/max(.35, 1-((y-21.5)/6.2)**2)**.5 if SC > 1 else x
    if SC > 1: return 'Y' if int(k*.62+20) % 2 else None
    if x in (4, 5, 9, 10): return 'Y'
g.each(parasol)
g.pts('P', 15,25, 14,26, 15,26, 16,26, 15,27); g.pts('S', 2,24, 13,23, 18,27, 26,26, 1,27, 11,27, 20,24)
if SC > 1:
    g.tex('y', 'sand', 1.6); g.tex('C', 'water', 2); g.tex('U', 'water', 2); g.tex('b', 'sand', 2); g.tex('N', 'leaf', .8)
    for i in range(12): a = i*math.pi/6; g.seg('Y', 5+math.cos(a)*3.4, 5+math.sin(a)*3.4, 5+math.cos(a)*4.3, 5+math.sin(a)*4.3)
    g.ell(20.2, 10.6, .8, .8, 'B'); g.ell(22, 10.8, .8, .8, 'B'); g.dot('t', 20,10.4, 21.8,10.6)
    g.poly([(13.4,14.4),(16.6,14.4),(16.1,15.2),(13.9,15.2)], 'R'); g.poly([(15,11.4),(15,14.2),(16.8,14.2)], 'W')
add('nature', '椰子沙灘', g)

# 彩虹草原
g = G(N, N); bands(g, (28,'c'))
for i, c in enumerate('ROYLCV'): g.ell(14.5, 19, 13.4-i*1.25, 14.6-i*1.25, c)
g.ell(14.5, 19, 5.9, 7.1, 'c')
hill(g, lambda x: 18 + 1.8*math.sin(x/5.0+2.6), 'L'); hill(g, lambda x: 22 - 1.8*math.sin(x/6.0), 'N')
hill(g, lambda x: 18, 'L', 21, only='ROYLCVc')
cloud(g, 0, 17); cloud(g, 22, 17); g.rect(1, 16, 5, 16, 'W'); g.rect(23, 16, 27, 16, 'W')
for x, y, c in ((3,24,'W'),(8,26,'P'),(13,25,'Y'),(18,27,'W'),(23,26,'P'),(26,24,'Y')):
    g.pts(c, x-1,y, x+1,y, x,y-1, x,y+1); g.px(x, y, 'O' if c != 'Y' else 'W')
if SC > 1:
    g.tex('L', 'grass', 1.6, 19); g.tex('N', 'grass', 1.6)
    for x, y in ((9,20.6),(14,20),(19,21.2)): g.ell(x, y, .5, .5, 'W'); g.ell(x+.9, y+.1, .5, .5, 'W'); g.ell(x+.4, y-.4, .5, .4, 'W'); g.dot('D', x-.5,y, x+.2,y+.6, x+.9,y+.6)   # 小羊
    for x, y in ((12,15.4),(17,14.6)): g.dot('K', x,y, x-.4,y-.35, x+.4,y-.35, x-.75,y-.1, x+.75,y-.1)
add('nature', '彩虹草原', g)

# 星空月夜
g = G(N, N); bands(g, (9,'u'), (15,'d'), (20,'V'), (28,'n'))
g.ell(21.5, 6.5, 4.4, 4.4, 'y'); g.ell(23.4, 5.4, 3.7, 3.7, 'u')
for x, y in ((3,3),(11,2),(16,8),(6,9),(27,13),(1,14),(12,12),(24,1)): g.px(x, y, 'W')
for x, y in ((8,5),(19,14)): g.pts('Y', x,y, x-1,y, x+1,y, x,y-1, x,y+1); g.px(x, y, 'W')
hill(g, lambda x: 17 + 2.2*math.sin(x/4.2+1), 'u'); hill(g, lambda x: 23 + 1.2*math.sin(x/5.0), 'n')
for x, h in ((2,9),(6,7),(26,9),(22,6)): pine(g, x, 25, h, 'K')
g.poly([(14.5,17.5),(19.6,26),(9.4,26)], 'O'); g.poly([(14.5,20.5),(16.8,26),(12.2,26)], 'Y'); g.px(14, 17, 'O')
g.rect(9, 26, 19, 26, 'B')
if SC > 1:
    for i in range(46):
        x, y = rnd(i, 1)*29, rnd(i, 2)*15
        X, Y = int(x*SC), int(y*SC)
        if g.b[Y][X] in 'udV': g.dot('W' if i % 3 else 'c', x, y)
    for x, y, q in ((19.6,5.4,.7),(19,8,.5),(21,9.4,.6)): g.ell(x, y, q, q, 'Y')
    g.tex('n', 'grass', 1.2); g.seg('B', 14.5, 17.4, 14.5, 26); g.seg('J', 12.2, 21.4, 10.4, 25.8); g.seg('J', 16.8, 21.4, 18.6, 25.8)
    g.ell(22, 26.6, 1, .5, 'B'); g.poly([(22,24.4),(22.9,26.4),(21.1,26.4)], 'O'); g.poly([(22,25.2),(22.5,26.4),(21.5,26.4)], 'Y')
add('nature', '星空月夜', g)

# 森林瀑布
g = G(N, N); bands(g, (6,'c'), (28,'G'))
hill(g, lambda x: 4 + (1 if x % 4 < 2 else 0) + (3 if 10 <= x <= 18 else 0), 'G')
for y in range(6, 23):
    for x in range(N):
        if (x*5 + y*3) % 13 == 0 or (x + y*4) % 17 == 0: g.a[y][x] = 'D'
        if (x*7 + y*5) % 19 == 0 and g.a[y][x] == 'G': g.a[y][x] = 'g'
hill(g, lambda x: 3 + 1.2*math.sin(x*1.3) + (20 if 9 <= x <= 19 else 0), 'N', 8)
for x in range(N):
    if x < 9 or x > 19:
        for y in range(3, 10):
            if g.a[y][x] == 'N' and (x*3 + y*5) % 7 < 2: g.a[y][x] = 'L'
        if x % 3 == 0: g.rect(x, 9, x, 10 + x % 4, 'N')
def fall(x, y, c):
    if not (6 <= y < 23 and 10 <= x < 19): return
    if SC == 1: return 'C' if x in (10, 18) else ('W' if (x*2 + (y//4)*3) % 5 < 2 else 'c')
    X, Y = int(x*SC), int(y*SC); q = rnd(X, (Y + X*5)//(3*SC), 7)
    if x < 10.7 or x > 18.2: return 'C'
    return 'W' if q < .45 else ('c' if q < .85 else 'C')
if SC > 1:
    g.each(lambda x, y, c: 'G' if c in 'Dg' else None)
    g.tex('G', 'rock', 2); g.tex('G', 'layer')
    g.each(lambda x, y, c: 'N' if c == 'L' else None)
g.each(fall)
g.rect(0, 22, 28, 28, 'q'); g.ell(14.5, 23, 7.5, 2.4, 'W'); g.ell(14.5, 23.6, 5, 1.5, 'c')
for x, y in ((3,25),(6,27),(12,27),(20,26),(24,28),(25,24),(16,28)): g.pts('x', x,y, x+1,y, x+2,y)
for cx, cy, r in ((1.5,22,3),(5,23.2,2),(27.5,22,3),(24,23.4,1.8)): g.ell(cx, cy, r, r*.75, 'n'); g.ell(cx-.6, cy-.6, r*.55, r*.4, 'N')
if SC > 1:
    g.tex('N', 'leaf', 1.8); g.tex('n', 'leaf', 1.4); g.tex('q', 'water', 2.4)
    for i in range(26): g.dot('W', 7+rnd(i, 5)*15, 20+rnd(i, 6)*3)
add('nature', '森林瀑布', g)

# 向日葵田
g = G(N, N); bands(g, (14,'c'), (28,'N')); cloud(g, 3, 4); cloud(g, 18, 7)
hill(g, lambda x: 12 + 1.5*math.sin(x/4.5), 'L', 15)
for y in range(15, 18):
    for x in range(N): g.a[y][x] = ('Y' if (x + y) % 3 else 'B') if y < 17 else 'N'
def sunflower(cx, cy, r):
    for i in range(12):
        a = i*math.pi/6; g.ell(cx+.5+math.cos(a)*r*.72, cy+.5+math.sin(a)*r*.72, r*.34, r*.34, 'Y' if i % 2 else 'J')
    if SC > 1:
        for i in range(18):
            a = i*math.pi/9
            for k in range(5): q = r*(.45+k*.12); g.ell(cx+.5+math.cos(a)*q, cy+.5+math.sin(a)*q, r*(.13-.018*k), r*(.13-.018*k), 'Y' if i % 2 else 'J')
            g.seg('O', cx+.5+math.cos(a)*r*.5, cy+.5+math.sin(a)*r*.5, cx+.5+math.cos(a)*r*.62, cy+.5+math.sin(a)*r*.62)
        g.ell(cx+.5, cy+.5, r*.48, r*.48, 'B'); g.ell(cx+.5, cy+.5, r*.24, r*.24, 'h')
        for i in range(30):
            a = i*2.39996; q = r*.45*(i/30)**.5; g.dot('b' if i % 2 else 'J', cx+.5+math.cos(a)*q, cy+.5+math.sin(a)*q)
        return
    g.ell(cx+.5, cy+.5, r*.72, r*.72, 'Y'); g.ell(cx+.5, cy+.5, r*.48, r*.48, 'B'); g.px(cx, cy, 'h')
if SC > 1:
    g.rect(0, 15, 28, 17, 'N')
    for k, (y, q) in enumerate(((14.6,.55),(15.8,.75),(17.2,1))):   # 遠方一排排的小花
        for i in range(24):
            x = i*(1.25+k*.3) + (k % 2)*.7; g.ell(x, y+.3*math.sin(i*2), q, q*.8, 'Y'); g.ell(x, y+.3*math.sin(i*2), q*.42, q*.38, 'B')
    g.tex('N', 'grass', 1.6); g.tex('L', 'grass', .8)
for x in (5, 14, 23): g.rect(x, 20, x, 28, 'n')
for x, y in ((8,26),(11,25),(17,26),(20,25),(2,27),(26,27)): g.ell(x+.5, y+.5, 1.9, 1.2, 'L')
sunflower(5, 20, 4.4); sunflower(23, 20, 4.4); sunflower(14, 18, 5.6)
add('nature', '向日葵田', g)

# 櫻花樹
g = G(N, N); bands(g, (22,'c'), (28,'L')); hill(g, lambda x: 19 + 1.5*math.sin(x/5.0), 'x', 22)
g.rect(0, 23, 28, 23, 'N')
g.poly([(12.5,25),(13.4,13),(16.4,13),(17.5,25)], 'B'); g.poly([(14,18),(7,12),(8,11),(15,15)], 'B'); g.poly([(16,17),(22,11),(23,12),(16,19)], 'B')
g.rect(11, 25, 18, 25, 'B'); g.rect(13, 15, 13, 24, 'b')
for cx, cy, rx, ry in ((8,9,6.4,4.6),(20.5,9,6.6,4.6),(14.5,5.6,7.2,4.6),(14.5,10,6,3.2)): g.ell(cx, cy, rx, ry, 'P')
for cx, cy, rx, ry in ((7,7.6,4.6,2.8),(20,7.4,4.8,2.8),(13.6,4.2,5.2,2.8)): g.ell(cx, cy, rx, ry, 'p')
for x, y in ((5,7),(9,6),(13,3),(17,5),(21,6),(24,9),(11,9),(16,9),(6,11),(20,11)): g.px(x, y, 'W')
for x, y in ((4,11),(10,12),(18,12),(25,11),(12,7),(17,8),(23,8),(8,10)): g.px(x, y, 'm')
for x, y in ((3,16),(6,19),(21,17),(25,20),(9,17),(4,25),(8,27),(20,26),(24,25),(15,27),(26,28),(1,28),(11,26)): g.px(x, y, 'P')
if SC > 1:
    g.tex('P', 'leaf', 1.6); g.tex('p', 'leaf', 1.6); g.tex('L', 'grass', 1.6); g.tex('B', 'fur', 2.5); g.tex('N', 'grass')
    for i in range(34): x, y = rnd(i, 11)*29, 14+rnd(i, 12)*14; g.dot('P' if i % 3 else 'W', x, y); g.dot('p', x+.4, y)
add('nature', '櫻花樹', g)

# 秋天楓林
g = G(N, N); bands(g, (15,'c'), (28,'J')); cloud(g, 11, 3)
hill(g, lambda x: 10 + 2*math.sin(x/4.0+.8), 'o', 17); hill(g, lambda x: 14 + 1.2*math.sin(x/3.0), 'e', 17)
def maple(x, base, top, r, c, hi):
    g.rect(x, top, x+1, base, 'B')
    for dx, dy, k in ((0,0,1),(-r*.55,r*.55,.75),(r*.55,r*.55,.75)): g.ell(x+1+dx, top+dy, r*k, r*k*.95, c)
    for dx, dy in ((-1,-2),(1,-1),(-2,1),(2,2),(0,1)): g.px(int(x+dx), int(top+dy), hi)
maple(13, 20, 11, 4, 'Y', 'W'); maple(4, 23, 10, 5, 'R', 'O'); maple(23, 23, 10, 5, 'O', 'Y')
def path(x, y, c):
    if y < 18: return
    w = 1 + (y-18)*.55; d = abs(x - (14 + math.sin(y/3.0)*1.6))
    if d <= w: return 'w' if d <= w-(1 if SC == 1 else .6) else 't'
g.each(path)
for x, y, c in ((2,25,'R'),(6,27,'O'),(8,24,'R'),(4,28,'r'),(25,25,'R'),(22,27,'r'),(27,27,'O'),(20,25,'O'),(1,22,'O'),(13,24,'R'),(16,27,'O')): g.px(x, y, c)
if SC > 1:
    for c in 'ROY': g.tex(c, 'leaf', 1.8)
    g.tex('B', 'fur', 3); g.tex('J', 'sand', 2.5); g.tex('w', 'sand', 1.5); g.tex('o', 'leaf', .8); g.tex('e', 'leaf', 1.2)
    for i in range(44): x, y = rnd(i, 21)*29, 17+rnd(i, 22)*12; g.dot('ROrY'[i % 4], x, y, x+.35, y)
add('nature', '秋天楓林', g)

# 沙漠仙人掌
g = G(N, N); bands(g, (6,'o'), (12,'y'), (28,'S')); g.ell(22, 7, 3.6, 3.6, 'O')
hill(g, lambda x: 11 + (0 if 2 <= x <= 8 else 9), 'k', 17); g.rect(1, 12, 9, 17, 'k'); g.rect(0, 15, 10, 17, 'k'); g.rect(8, 11, 9, 17, 'b'); g.rect(10, 15, 10, 17, 'b'); g.pts('b', 3,13, 5,14, 2,16, 6,16)
hill(g, lambda x: 16 + 2*math.sin(x/5.0), 'S'); hill(g, lambda x: 21 + 1.8*math.sin(x/4.0+2), 't')
hill(g, lambda x: 23 + 1.8*math.sin(x/4.0+2), 'J')
def cactus(x, base, h, a1, a2):
    g.rect(x-1, base-h, x+1, base, 'N'); g.rect(x, base-h-1, x, base-h-1, 'N'); g.rect(x+1, base-h, x+1, base, 'n')
    g.rect(x-4, base-a1, x-2, base-a1+1, 'N'); g.rect(x-4, base-a1-4, x-3, base-a1, 'N')
    g.rect(x+2, base-a2, x+4, base-a2+1, 'N'); g.rect(x+3, base-a2-4, x+4, base-a2, 'N'); g.rect(x+4, base-a2-4, x+4, base-a2+1, 'n')
    for y in range(base-h+1, base, 3): g.px(x, y, 'L')
    g.px(x, base-h-2, 'P'); g.px(x-1, base-h-1, 'P'); g.px(x+1, base-h-1, 'P')
cactus(16, 24, 14, 6, 8)
g.ell(24.5, 24, 2.4, 2.2, 'N'); g.pts('L', 23,23, 25,23, 24,25); g.pts('P', 24,21)
g.ell(5, 26, 2.2, 1.4, 'b'); g.pts('t', 4,25)
if SC > 1:
    g.tex('J', 'sand', 2); g.tex('S', 'sand', 1.6); g.tex('t', 'sand', 2); g.tex('k', 'layer'); g.tex('b', 'layer'); g.tex('O', 'sand', .4)
    for y in range(11, 24): g.dot('W', 15.1, y+.4, 16.6, y+.7); g.dot('n', 16.4, y)
    for y in range(15, 19): g.dot('W', 12.2, y+.2)
    for i in range(10): g.dot('b', 6+i*1.9, 27.6+math.sin(i)*.5); g.dot('t', 3+i*2.4, 26+math.sin(i*1.2)*.5, 3.5+i*2.4, 26+math.sin(i*1.2)*.5)
add('nature', '沙漠仙人掌', g)

# 極光
g = G(N, N); bands(g, (13,'u'), (19,'d'), (28,'c'))
if SC == 1:
    for x in range(N):
        a = 7 + 3*math.sin(x/4.0); b = 13 + 2.4*math.sin(x/3.6+2)
        for i, c in enumerate(('q','q','x','x','l','L')): g.px(x, int(round(a-5+i + (x % 3 == 0)*-1)), c)
        for i, c in enumerate(('V','z','x','q')): g.px(x, int(round(b-2+i)), c)
else:   # 光簾：每一直行長短不同，越往上越淡
    def aurora(x, y, c):
        if y > 17: return
        X = int(x*SC); Y = int(y*SC); q = rnd(X//2, 3, 1)
        for base, cols, h in ((10 + 3*math.sin(x/4.0), 'Llxxqq', 6.4 + q*2.4), (15 + 2.2*math.sin(x/3.6+2), 'xzzVV', 3.6 + q*1.8)):
            d = base - y
            if 0 <= d < h:
                t = d/h
                if t > .66 and (X + Y) % 2: continue
                return cols[int(t*len(cols))]
    g.each(aurora)
    for i in range(40): x, y = rnd(i, 31)*29, rnd(i, 32)*15; g.dot('W', x, y) if g.b[int(y*SC)][int(x*SC)] in 'ud' else None
for x, y in ((2,1),(12,1),(20,3),(26,1),(7,11),(17,12),(27,10)): g.px(x, y, 'W')
hill(g, lambda x: 17 + abs((x % 14)-7)*.7, 'U', 22, only='dqxVzuW' if SC > 1 else 'dqxVzu'); 
g.each(lambda x, y, c: 'W' if c == 'U' and 17 <= y < (20 if SC == 1 else 19 + math.sin(x*4)*.8) and abs((x % 14)-7) < 4-(y-17)*.4 else None)
hill(g, lambda x: 22 + 1.1*math.sin(x/4.0), 'W')
for x, h in ((3,8),(8,5),(25,8),(20,5)): pine(g, x, 25, h, 'n', 'W')
for x, y in ((1,26),(2,26),(11,27),(12,27),(13,27),(22,27),(23,27),(16,25),(17,25)): g.px(x, y, 'c')
if SC > 1:
    g.tex('W', 'sand', .7); g.tex('U', 'rock', 2)
    g.rect(13, 23, 16, 24, 'B'); g.poly([(12.2,23.2),(15,20.8),(17.8,23.2)], 'W'); g.rect(14, 23, 14, 24, 'Y'); g.seg('b', 13, 24, 17, 24); g.seg('c', 12.4, 23.2, 17.6, 23.2)
add('nature', '極光雪地', g)

# 海底珊瑚
g = G(N, N); bands(g, (6,'c'), (14,'C'), (23,'U'), (28,'y'))
for x0 in (4, 13, 22):
    for y in range(0, 13): g.px(x0 - y//3, y, 'W' if y < 5 else 'c'); g.px(x0+1 - y//3, y, 'c')
hill(g, lambda x: 23.5 + 1.2*math.sin(x/4.0), 'y'); 
for x, y in ((3,27),(9,26),(14,28),(19,26),(25,27)): g.px(x, y, 'J')
def weed(x, y0, y1, c):
    for y in range(y0, y1+1): g.px(x + (1 if (y//2) % 2 else 0), y, c)
weed(1, 15, 25, 'N'); weed(3, 18, 25, 'L'); weed(26, 14, 25, 'N'); weed(24, 18, 25, 'L')
for x, y0, y1 in ((9,19,25),(7,17,21),(11,16,21),(9,15,19)): g.rect(x, y0, x, y1, 'k')
g.rect(7, 21, 11, 21, 'k'); g.pts('k', 6,17, 12,16, 8,15, 10,15)
g.ell(18.5, 23.4, 3.4, 3, 'V'); g.pts('z', 17,22, 19,21, 20,23, 18,24, 16,24)
def fish(x, y, c, s, d=1):
    g.ell(x+.5, y+.5, 3, 2, c); g.rect(x, y-1, x, y+1, s)
    for i in range(3): g.rect(x-d*(3+i), y-i+(1 if i == 2 else 0), x-d*(3+i), y+i-(1 if i == 2 else 0), c)
    g.px(x+d*2, y, 'K')
fish(21, 8, 'O', 'W'); fish(6, 11, 'Y', 'u', -1); g.pts('W', 26,6, 25,4, 1,9, 2,7)
fish(18, 17, 'P', 'W', -1)
g.pts('R', 13,25, 12,26, 13,26, 14,26, 13,27)
if SC > 1:
    g.tex('y', 'sand', 2); g.tex('U', 'water', .8); g.tex('C', 'water', .8); g.tex('V', 'leaf', 1.2); g.tex('k', 'sand', 3)
    for x, y, q in ((25.6,11,.7),(26.4,9.4,.45),(13.4,13,.6),(13,11.4,.4),(3.4,8.4,.5),(14.6,22,.5)): g.ell(x, y, q, q, 'W'); g.ell(x+.1, y+.1, q*.5, q*.5, 'C')
    for x, y, c in ((23,8,'b'),(4,11,'J'),(16,17,'m')): g.dot('W', x, y+.1)
add('nature', '海底珊瑚', g)

# ---------- 台灣風景（原創，29×29） ----------
def lerp_disc(g, P, c, only=None):
    """沿著 (x, y, 半徑) 的折線畫粗線"""
    for (x0,y0,r0),(x1,y1,r1) in zip(P, P[1:]):
        for i in range(13):
            t = i/12; g.ell(x0+(x1-x0)*t, y0+(y1-y0)*t, max(.55, r0+(r1-r0)*t), max(.55, r0+(r1-r0)*t), c, only)
def mir(g, c, *xy):
    for i in range(0, len(xy), 2): g.px(xy[i], xy[i+1], c); g.px(28-xy[i], xy[i+1], c)

# 日月潭：山巒、慈恩塔、拉魯島、遊湖小船
g = G(N, N); bands(g, (4,'o'), (14,'y'), (28,'C')); g.ell(8.5, 6.5, 2.8, 2.8, 'O')
hill(g, lambda x: 9 + 2.2*math.sin(x/3.6+3.6), 'v', 14); hill(g, lambda x: 11.4 + 1.6*math.sin(x/3.0+.4), 'q', 14)
hill(g, lambda x: 7.5 + abs(x-22)*.75, 'N', 14); hill(g, lambda x: 13 + (x % 3 == 0), 'n', 14)
for i in range(4):  # 塔
    y = 7 - i*2; w = 2 if i < 2 else 1
    g.rect(22-w, y+1, 22+w, y+1, 'w'); g.rect(22-w-1, y, 22+w+1, y, 'R')
g.px(22, 0, 'J')
for x, y, w in ((1,16,4),(8,18,3),(20,16,5),(3,21,3),(22,21,4),(14,17,3),(1,26,4),(20,27,5),(25,24,3),(11,27,4)): g.rect(x, y, x+w, y, 'c')
for x, y, w in ((6,16,1),(7,17,3),(6,19,3),(7,20,1)): g.rect(x, y, x+w, y, 'y')
g.ell(18.5, 20.2, 4.6, 1.5, 'n'); g.ell(17, 18.6, 1.9, 2, 'N'); g.ell(20, 18.4, 1.7, 2.2, 'N'); g.ell(18.6, 17.4, 1.4, 1.9, 'L')
g.rect(14, 21, 22, 21, 'S')
g.rect(3, 24, 11, 24, 'W'); g.rect(4, 25, 10, 25, 'R'); g.rect(5, 22, 9, 22, 'O'); g.pts('W', 5,23, 7,23, 9,23); g.pts('u', 6,23, 8,23); g.rect(3, 26, 9, 26, 'U')
if SC > 1:
    g.tex('C', 'water', 2); g.tex('N', 'leaf', 1.8); g.tex('n', 'leaf', 1.4); g.tex('q', 'leaf', 1); g.tex('L', 'leaf', 1.4); g.tex('v', 'leaf', .5)
    for i in range(4):
        y = 7 - i*2; w = 3 if i < 2 else 2
        g.seg('J', 22-w, y+.7, 23+w-.1, y+.7); g.dot('R', 21.6-w, y-.1, 23.2+w, y-.1); g.dot('B', 21.6, y+1.4, 22.4, y+1.4, 23.2, y+1.4)
    g.seg('g', 3, 23.4, 11, 23.4); g.seg('W', 10, 20.6, 10, 22); g.poly([(10.3,20.4),(12,20.9),(10.3,21.5)], 'R'); g.dot('W', 2,26.6, 2.6,27, 11.4,26.4)
    for x, y in ((15,3),(17,4.4),(12.6,5)): g.dot('K', x,y, x-.4,y-.35, x+.4,y-.35, x-.75,y-.1, x+.75,y-.1)
add('nature', '日月潭', g)

# 阿里山日出：雲海、神木、小火車
g = G(N, N); bands(g, (3,'U'), (6,'v'), (9,'z'), (12,'o'), (28,'y'))
for i in range(0, 16):
    a = math.pi + i*math.pi/15
    if SC > 1: g.seg('y', 14.5+math.cos(a)*5.6, 12+math.sin(a)*5.6, 14.5+math.cos(a)*(9 if i % 2 else 7), 12+math.sin(a)*(9 if i % 2 else 7)); continue
    if i % 2: continue
    for r in (6.6, 7.6, 8.6): g.px(int(14.5+math.cos(a)*r), int(12+math.sin(a)*r), 'y')
g.ell(14.5, 12, 5, 5, 'O'); g.ell(14.5, 12, 3.9, 3.9, 'Y'); g.ell(14.5, 12, 2.2, 2.2, 'y')
hill(g, lambda x: 12 + 1.5*math.sin(x/2.6+1), 'V', 16); hill(g, lambda x: 13.4 + 1.3*math.sin(x/2.0), 'd', 17)
hill(g, lambda x: 17, 'p', 23)
for x, y, rx, c in ((3,17,4,'W'),(10,17.6,4,'W'),(18,17,5,'W'),(26,17.6,4,'W'),(6,20.4,5,'W'),(15,20.6,5,'W'),(24,20.4,5,'W')): g.ell(x, y, rx, 1.7, c)
for x, y in ((1,19),(2,19),(13,19),(14,19),(21,19),(22,19),(9,22),(10,22),(19,22),(20,22)): g.px(x, y, 'z')
hill(g, lambda x: 23 + (x % 4 == 0)*-1, 'n')
g.rect(0, 27, 28, 27, 'D'); g.rect(0, 28, 28, 28, 'b')
for x in range(0, 29, 3): g.px(x, 28, 'B')
g.rect(1, 23, 8, 26, 'R'); g.rect(1, 23, 8, 23, 'r'); g.rect(10, 23, 17, 26, 'R'); g.rect(10, 23, 17, 23, 'r'); g.px(9, 26, 'D')
for x in (2, 5, 11, 14): g.rect(x, 24, x+1, 24, 'y')
g.rect(16, 24, 17, 24, 'c'); g.rect(1, 26, 8, 26, 'w'); g.rect(10, 26, 17, 26, 'w'); g.px(18, 25, 'Y')
g.rect(23, 6, 25, 26, 'B'); g.rect(23, 8, 23, 26, 'h'); g.poly([(22,27),(23,21),(26,21),(27.6,27)], 'B')
for x, y, w in ((21,6,6),(20,9,4),(23,8,4),(22,4,4),(23,2,2),(24,12,3),(19,13,4)): g.rect(x, y, x+w, y, 'n'); g.rect(x+1, y-1, x+w-1, y-1, 'N')
if SC > 1:
    g.tex('n', 'leaf', 1.8); g.tex('N', 'leaf', 1.4); g.tex('B', 'fur', 4); g.tex('d', 'leaf', .8); g.tex('V', 'leaf', .8); g.tex('W', 'water', 1); g.tex('p', 'water', 1.4)
    for x0 in (1, 10):
        g.seg('J', x0, 25.6, x0+7.9, 25.6)
        for i in range(3): g.ell(x0+1.4+i*2.6, 27, .55, .55, 'K'); g.dot('g', x0+1.4+i*2.6, 27)
        for x in ((2, 5) if x0 == 1 else (11, 14)): g.seg('r', x+.9, 24, x+.9, 24.9)
add('nature', '阿里山日出', g)

# 太魯閣峽谷
g = G(N, N); bands(g, (28,'c')); cloud(g, 11, 3)
hill(g, lambda x: 9 + abs(x-14)*-.2, 'q', 14); hill(g, lambda x: 11 + (x % 3 == 1), 'N', 15)
if SC == 1:
    for y in range(N):
        l = 10.5 - abs(y-13)*.18 + math.sin(y*1.1)*.9 - (y < 5)*(5-y)*1.0
        rr = 18 + abs(y-15)*.16 + math.sin(y*.9+1)*.9 + (y < 4)*(4-y)*1.2
        for x in range(N):
            s = x if x <= l else (28-x if x >= rr else None)
            if s is None: continue
            k = (y + (x if x < 14 else -x)//2) % 7
            g.a[y][x] = 'W' if k == 0 and (x+y) % 3 else ('G' if k == 3 else 'g')
            if (x*5+y*3) % 31 == 0: g.a[y][x] = 'G'
            if x <= l and x > l-1.2 or x >= rr and x < rr+1.2: g.a[y][x] = 'G' if x < 14 else 'D'
    for y in range(16, N):
        for x in range(N):
            if g.a[y][x] in 'cNq': g.a[y][x] = 'q'
            if g.a[y][x] == 'q' and y > 17 and y % 3 == 0 and (x + y) % 6 < 3: g.a[y][x] = 'W' if y % 2 else 'x'
else:
    def cliff(x, y, c):
        l = 10.5 - abs(y-13)*.18 + math.sin(y*1.1)*.9 + math.sin(y*3.7)*.35 - (y < 5)*(5-y)*1.0
        q = 18 + abs(y-15)*.16 + math.sin(y*.9+1)*.9 + math.sin(y*4.1)*.35 + (y < 4)*(4-y)*1.2
        if l < x < q:
            if y < 16: return
            X, Y = int(x*SC), int(y*SC); n = rnd(X//(2*SC), Y, 4)
            return 'W' if n < .1 else ('x' if n < .28 else ('n' if n > .95 else 'q'))
        k = (y + .55*(x if x < 14 else 28-x) + .5*math.sin(x*1.7)) % 5
        if l-.8 < x <= l: return 'G'
        if q <= x < q+.9: return 'D'
        return 'W' if k < .5 else ('G' if 2 < k < 2.5 else ('D' if 3.4 < k < 3.75 else 'g'))
    g.each(cliff); g.tex('g', 'rock', 2)
for cx, cy, r in ((2,1.5,3.4),(6,3.4,2.2),(26.5,1.5,3.2),(1,12,2),(28,13,2.2),(23,3,1.8)): g.ell(cx, cy, r, r*.7, 'n'); g.ell(cx-.4, cy-.6, r*.6, r*.4, 'L')
g.rect(7, 15, 22, 16, 'R'); g.rect(7, 17, 22, 17, 'r')
for x in range(7, 23, 3): g.rect(x, 13, x, 14, 'R')
g.rect(7, 12, 22, 12, 'R')
if SC > 1:
    g.tex('n', 'leaf', 1.6); g.tex('N', 'leaf', 1.6); g.tex('L', 'leaf', 1); g.seg('k', 7, 15.1, 23, 15.1); g.seg('W', 7, 12.1, 23, 12.1)
    g.poly([(20.6,10.6),(21.4,10.6),(21.4,12),(20.6,12)], 'u'); g.ell(21, 10.2, .55, .55, 'S')
    for i in range(14): g.dot('L', 1+rnd(i, 41)*6, 8+rnd(i, 42)*18, 22+rnd(i, 43)*6, 6+rnd(i, 44)*20)
add('nature', '太魯閣峽谷', g)

# 墾丁燈塔
g = G(N, N); bands(g, (13,'c'), (18,'U'), (28,'L')); cloud(g, 2, 4); cloud(g, 21, 8)
g.rect(0, 14, 28, 14, 'C')
for x, y in ((2,16),(8,15),(22,16),(26,17),(5,17)): g.pts('c', x,y, x+1,y)
hill(g, lambda x: 19 + 1.4*math.sin(x/4.0+4), 'L'); hill(g, lambda x: 24.5 - 1.2*math.sin(x/5.0), 'N')
g.poly([(11.6,23),(12.6,8),(17.4,8),(18.4,23)], 'W')
for y in range(8, 23):
    for x in range(11, 19):
        if g.a[y][x] == 'W' and x >= 16: g.a[y][x] = 'g'
g.rect(11, 8, 18, 8, 'D'); g.rect(13, 5, 16, 7, 'y'); g.pts('Y', 14,6, 15,6); g.rect(12, 5, 12, 7, 'K'); g.rect(17, 5, 17, 7, 'K'); g.rect(12, 4, 17, 4, 'K'); g.rect(13, 3, 16, 3, 'K'); g.rect(14, 2, 15, 2, 'K')
g.pts('U', 14,11, 15,11, 14,16, 15,16); g.rect(14, 20, 15, 22, 'B')
g.rect(3, 21, 10, 23, 'W'); g.rect(2, 20, 11, 20, 'R'); g.rect(3, 19, 10, 19, 'R'); g.pts('U', 5,22, 8,22)
for x in range(N): 
    if x % 2 == 0 and not 2 <= x <= 18: g.px(x, 23, 'W')
g.ell(23.5, 21.5, 2.6, 2.2, 'n'); g.ell(26.5, 22.2, 2, 1.8, 'n'); g.pts('N', 23,20, 22,21, 26,21)
for x, y, c in ((3,26,'P'),(8,27,'W'),(14,26,'Y'),(20,27,'P'),(25,26,'W')): g.pts(c, x,y-1, x-1,y, x+1,y, x,y+1); g.px(x, y, 'O')
if SC > 1:
    g.tex('U', 'water', 2.4); g.tex('L', 'grass', 1.6); g.tex('N', 'grass', 1.8); g.tex('n', 'leaf', 2)
    for y in (10, 13, 15, 18.4): g.seg('g', 13, y, 16.4, y)
    for y in range(19, 21): g.seg('r', 2, y+.8, 11.9, y+.8)
    g.poly([(13,5.6),(13,6.8),(4,8.6),(4,4.6)], 'y', only='c'); g.poly([(17.8,5.6),(17.8,6.8),(25,8),(25,4.8)], 'y', only='c')
    g.poly([(21.6,14.8),(25,14.8),(24.4,15.8),(22.2,15.8)], 'R'); g.poly([(23.2,12.2),(23.2,14.6),(24.9,14.6)], 'W'); g.poly([(22.9,12.8),(22.9,14.6),(21.7,14.6)], 'w')
add('nature', '墾丁燈塔', g)

# 野柳奇岩
g = G(N, N); bands(g, (15,'c'), (21,'C'), (28,'S')); cloud(g, 1, 4); cloud(g, 21, 3)
g.rect(0, 16, 28, 17, 'U'); hill(g, lambda x: 11 + (28-x)*.55, 'N', 16); hill(g, lambda x: 13 + (28-x)*.55, 'e', 16)
hill(g, lambda x: 21 + 1.1*math.sin(x/3.0), 'S')
for x in range(N): g.px(x, int(round(21 + 1.1*math.sin(x/3.0)))-1, 'W')
lerp_disc(g, [(13.5,25,3),(13.8,20,2),(14,15,1.5)], 'b'); lerp_disc(g, [(12.6,25,2),(13,20,1),(13.4,15,.8)], 't')
g.ell(14.5, 10, 6.6, 4.6, 'b'); g.ell(13.4, 9.2, 5, 3.4, 't'); g.ell(17.5, 5.8, 3.4, 2, 'b'); g.ell(16.8, 5.4, 2.2, 1.2, 't')
g.ell(13.5, 28.4, 6, 2, 'S'); g.pts('b', 7,11, 8,12, 9,13); g.pts('B', 10,9, 13,7, 16,10, 12,11, 18,8, 15,12, 11,13, 19,11)
for cx, cy, w in ((24.5,21.5,2.8),(4.5,22.5,2.4)):
    g.rect(int(cx)-1, int(cy), int(cx)+1, int(cy)+4, 't'); g.ell(cx, cy-1, w, 2, 'b'); g.ell(cx-.6, cy-1.6, w*.6, .9, 't')
for x, y in ((1,27),(8,28),(19,27),(27,28),(21,25)): g.pts('t', x,y, x+1,y)
if SC > 1:
    g.tex('t', 'rock', 1.6); g.tex('b', 'rock', 1.6); g.tex('b', 'sand', 2); g.tex('S', 'sand', 2); g.tex('C', 'water', 2); g.tex('U', 'water', 2); g.tex('N', 'leaf', 1.4); g.tex('e', 'rock', 1.6)
    for y in (17, 19, 21.4, 23.6): g.seg('b', 12.8, y+.3, 14.6, y)
    for x, y in ((6,6.6),(8,7.6),(23,7)): g.dot('K', x,y, x-.4,y-.35, x+.4,y-.35, x-.75,y-.1, x+.75,y-.1)
add('nature', '野柳奇岩', g)

# 高美濕地：夕陽、風車、木棧道
g = G(N, N); bands(g, (3,'V'), (6,'P'), (10,'o'), (13,'O'), (28,'o')); g.ell(8.5, 12, 3.6, 3.6, 'Y'); g.ell(8.5, 12, 2.2, 2.2, 'y')
g.rect(0, 14, 28, 14, 'u'); g.rect(0, 15, 28, 28, 'z')
bandsw = ((15,17,'O'),(18,20,'o'),(21,24,'P'),(25,28,'V'))
for a, b, c in bandsw: g.rect(0, a, 28, b, c)
for y in range(15, 25) if SC == 1 else (): g.rect(8-(y % 3), y, 8+((y+1) % 3), y, 'Y')
if SC > 1:
    g.each(lambda x, y, c: 'zPov'[int(rnd(int(x/2.2), int(y*SC), 5)*4)] if y >= 15 and rnd(int(x/2.2), int(y*SC), 6) < .3 else None)
    g.each(lambda x, y, c: ('Y' if abs(x-8.5) < 1 else 'y') if 15 <= y < 26 and abs(x-8.5) < (.9 + 1.6*rnd(1, int(y*SC), 8)) else None)
def mill(x, top, r, base=14):
    if SC > 1:
        g.poly([(x+.25,top),(x+.75,top),(x+.95,base+1),(x+.05,base+1)], 'W'); g.seg('g', x+.7, top+1, x+.85, base+.6)
        for a in (-90, 30, 150):
            a = math.radians(a+12); r2 = r+.6
            g.poly([(x+.5,top+.5),(x+.5+math.cos(a+.22)*r2*.35,top+.5+math.sin(a+.22)*r2*.35),(x+.5+math.cos(a)*r2,top+.5+math.sin(a)*r2),(x+.5+math.cos(a-.08)*r2*.4,top+.5+math.sin(a-.08)*r2*.4)], 'W')
            g.seg('W', x+.5, top+.5, x+.5+math.cos(a)*r2, top+.5+math.sin(a)*r2)
        g.ell(x+.5, top+.5, .5, .5, 'g'); return
    g.rect(x, top, x, base, 'W')
    for a in (-90, 30, 150):
        for i in range(1, r+1): g.px(int(round(x+math.cos(math.radians(a))*i)), int(round(top+math.sin(math.radians(a))*i)), 'W')
    g.px(x, top, 'g')
mill(23, 5, 4); mill(16, 8, 3); mill(2, 9, 2)
for x, y, w in ((0,17,4),(20,16,6),(13,19,3),(1,22,4),(24,20,4),(0,27,3),(12,16,2)): g.rect(x, y, x+w, y, 'v')
def boardwalk(x, y, c):
    if y < 18 or abs(x-(20-(y-18)*.35)) > .8 + (y-18)*.38: return
    if SC > 1 and y*SC % 3 < 1: return 'h'
    return 'B' if int(y) % 2 else 'b'
g.each(boardwalk)
if SC > 1:
    for k in range(6):   # 棧道欄杆和看夕陽的人
        y = 19+k*1.8; w = .8+(y-18)*.38; h = .8+k*.28; cx = 20-(y-18)*.35; g.seg('h', cx-w, y-h, cx-w, y); g.seg('h', cx+w, y-h, cx+w, y)
    g.seg('h', 19, 18.2, 14.6, 25.8); g.seg('h', 20.4, 18.2, 20.6+.8, 25.6)
    g.ell(18.2, 21.4, .55, .6, 'K'); g.poly([(17.7,22),(18.8,22),(18.9,24.4),(17.6,24.4)], 'K'); g.ell(19.7, 21.8, .5, .55, 'K'); g.poly([(19.2,22.3),(20.2,22.3),(20.4,24.4),(19.1,24.4)], 'm')
for x, y in ((3,24),(5,25),(26,26),(10,26),(27,23)): g.pts('n', x,y, x,y-1, x-1,y-2, x+1,y-2)
add('nature', '高美濕地', g)

# ---------- 大尺寸動物（原創，29×29） ----------
def eye2(g, x, y, c='K'):
    """左右對稱的 2×3 眼睛，x 是左眼左邊那格"""
    for x0 in (x, 27-x): g.rect(x0, y, x0+1, y+2, c); g.px(x0, y, 'W')

g = G(N, N, 3)  # 鯨魚
g.poly([(18,17),(21.4,9),(23.8,9),(24.2,18),(20.6,23)], 'U'); g.ell(20.4, 7.6, 2.8, 2, 'U'); g.ell(24.2, 7.4, 2.2, 2.2, 'U')
g.ell(12.5, 17.5, 10.9, 7.7, 'U'); g.ell(10.5, 22, 9.4, 4.6, 'c', only='U')
for y in (21, 23, 25): 
    for x in range(1, 20):
        if g.a[y][x] == 'c' and x > 3: g.a[y][x] = 'W'
g.ell(15.5, 21.4, 2.2, 3, 'u'); g.outline()
g.rect(6, 15, 7, 17, 'K'); g.px(6, 15, 'W'); g.pts('P', 4,18, 5,18); g.pts('K', 3,19, 4,20, 5,20, 6,20, 7,19)
g.pts('C', 9,11, 10,11, 11,11, 8,12, 13,12)
# 水柱要和身體相連，燙好才不會散掉
g.rect(11, 3, 12, 8, 'C'); g.rect(8, 2, 15, 2, 'C'); g.rect(7, 2, 7, 5, 'C'); g.rect(16, 2, 16, 5, 'C'); g.rect(9, 1, 14, 1, 'c'); g.rect(6, 4, 6, 5, 'c'); g.rect(17, 4, 17, 5, 'c'); g.rect(8, 3, 15, 3, 'c'); g.rect(11, 3, 12, 3, 'C')

if SC > 1:
    g.ell(12, 9.3, .9, 1, 'C')
    for k in range(4): g.seg('C', 4.6+k*.6, 20.8+k*1.1, 13-k*.3, 21.2+k*1.1)
    g.ell(15.2, 21, 1.4, 2, 'U'); g.seg('U', 16.4, 20.4, 15.8, 23.4)
add('animal', '鯨魚', g, ('U', 'sand', 0.7))

g = G(N, N, 3)  # 邊境牧羊犬：半立耳、耳尖下垂、白鼻樑、蓬鬆的白圍脖
g.poly([(3.4,29),(4.4,23),(8,19),(21,19),(24.6,23),(25.6,29)], 'K')
g.poly([(9,18),(20,18),(21.4,23),(19.6,23.4),(20,26),(17.6,26),(16.6,29),(12.4,29),(11.4,26),(9,26),(9.4,23.4),(7.6,23)], 'W')
g.poly([(5,10),(4.4,4.4),(7,1.4),(12.4,5.4)], 'K'); g.poly([(24,10),(24.6,4.4),(22,1.4),(16.6,5.4)], 'K')
g.ell(14.5, 11.4, 9, 7.8, 'K'); g.poly([(5.6,11),(3,15.6),(5,15.6),(4,18.6),(6.4,18),(6.4,20.6),(11,20)], 'K'); g.poly([(23.4,11),(26,15.6),(24,15.6),(25,18.6),(22.6,18),(22.6,20.6),(18,20)], 'K')
g.poly([(13,3),(16,3),(16.6,8),(18,13),(11,13),(12.4,8)], 'W'); g.ell(14.5, 15.6, 5.4, 4.4, 'W')
g.poly([(7,1.4),(2,3),(2,8),(3.6,9),(6,5.4)], 'D'); g.poly([(22,1.4),(27,3),(27,8),(25.4,9),(23,5.4)], 'D'); g.cut(27)
mir(g, 'D', 9,5, 8,6, 9,6)
for x0 in (8, 18): g.rect(x0, 10, x0+2, 12, 'b'); g.rect(x0+1, 10, x0+1, 12, 'K'); g.px(x0+1, 10, 'W')
g.rect(13, 13, 15, 14, 'K'); g.pts('K', 14,15, 14,16, 11,16, 12,17, 13,17, 15,17, 16,17, 17,16)
g.rect(13, 18, 15, 20, 'P'); g.pts('m', 14,18, 14,19); g.outline()
mir(g, 'D', 5,25, 6,26, 5,27, 6,16, 7,17); mir(g, 'g', 11,22, 12,24, 9,21)

if SC > 1:
    mir_seg = lambda c, a, b, d, e: (g.seg(c, a, b, d, e), g.seg(c, 29-a, b, 29-d, e))
    for cx in (9.5, 19.5): g.ell(cx, 11.5, 1.6, 1.7, 'b'); g.ell(cx, 11.6, 1, 1.2, 'K'); g.dot('W', cx-.5, 10.9)
    g.dot('g', 13.4,13.4, 13.8,13.4); mir_seg('D', 3, 5, 5.6, 3)
    for a, b in ((10,24),(11.6,26),(12.4,22.4),(9.6,21.6)): mir_seg('g', a, b, a+.5, b+1.1)
add('animal', '邊境牧羊犬', g, ('K', 'fur', 2), ('W', 'fur', 0.9), ('D', 'fur', 1.4))

g = G(N, N, 3)  # 柴犬
g.ell(14.5, 28, 8.4, 6, 'O'); g.ell(14.5, 28, 5, 5.4, 'w')
g.poly([(4,12),(5,1.6),(12,6)], 'O'); g.poly([(25,12),(24,1.6),(17,6)], 'O'); g.ell(14.5, 13, 10.4, 8.8, 'O')
g.ell(8.4, 17, 4.6, 4.4, 'w', only='O'); g.ell(20.6, 17, 4.6, 4.4, 'w', only='O'); g.ell(14.5, 17.4, 5, 4.4, 'w', only='O'); g.cut(27); g.outline()
mir(g, 'p', 6,5, 6,6, 7,6, 6,7, 7,7); mir(g, 'w', 9,8, 10,8)
eye2(g, 8, 11); g.rect(13, 14, 15, 15, 'K'); g.pts('K', 14,16, 12,17, 13,17, 15,17, 16,17); g.rect(13, 18, 15, 18, 'P'); mir(g, 'P', 6,16, 7,16)
g.rect(8, 22, 20, 22, 'R'); g.rect(14, 23, 14, 24, 'Y')
add('animal', '柴犬', g, ('O', 'fur', 1), ('w', 'fur', 0.7))

g = G(N, N, 3)  # 橘貓
g.ell(14.5, 27.5, 7.4, 6.5, 'o'); g.ell(14.5, 27.5, 4, 5, 'W')
lerp_disc(g, [(21,27,1.4),(25,25,1.4),(26,21,1.3),(24.6,19,1.2)], 'o')
g.poly([(4,12),(4.6,2),(11.6,6)], 'o'); g.poly([(25,12),(24.4,2),(17.4,6)], 'o'); g.ell(14.5, 13, 10.2, 8.2, 'o'); g.ell(14.5, 17, 4.8, 3.6, 'W', only='o'); g.cut(27); g.outline()
mir(g, 'P', 6,5, 6,6, 7,6, 6,7, 7,7, 8,7); g.rect(14, 5, 14, 8, 'O'); mir(g, 'O', 12,5, 12,6, 12,7, 5,14, 6,14, 7,14, 5,12, 6,12)
eye2(g, 9, 11); g.pts('P', 13,15, 14,15, 15,15); g.pts('K', 14,16, 13,17, 15,17, 12,16, 16,16); mir(g, 'P', 7,16, 8,16)
g.pts('O', 24,22, 25,22, 26,22, 24,25, 25,26); mir(g, 'O', 8,24, 9,24, 8,26, 9,26)

if SC > 1:
    for k in (0, 1): g.seg('b', 9.6, 16.4+k*.9, 5, 16+k*1.5); g.seg('b', 19.4, 16.4+k*.9, 24, 16+k*1.5)
add('animal', '橘貓', g, ('o', 'fur', 1), ('W', 'fur', 0.6), ('O', 'fur', 0.8))

g = G(N, N, 3)  # 海豚
lerp_disc(g, [(4.5,15,1),(7,13,1.6),(9,11.4,3.6),(14,10,4.7),(19,12.4,3.9),(23,17,2.2),(24.6,21,1.2)], 'C')
g.poly([(13,7),(17.6,1.6),(18.6,8)], 'C'); g.poly([(24,20),(18.6,23.6),(20,25),(25,23),(28,26),(28.4,23.6),(25.6,20)], 'C'); g.poly([(11,13),(8.6,20),(11,20),(15.6,14)], 'U')
lerp_disc(g, [(5,16,.7),(9,14.6,1.6),(14,14,1.7),(18,15.4,1.2)], 'W', only='C')
g.poly([(11.6,14),(8.6,20),(11,20),(15.6,14)], 'U'); g.outline()
g.rect(8, 10, 9, 11, 'K'); g.px(8, 10, 'W'); g.pts('K', 4,14, 5,14, 6,14, 7,13); g.pts('P', 10,12, 11,12); g.pts('c', 12,7, 13,7, 14,7, 17,9)

if SC > 1:
    g.seg('U', 9, 7.6, 14, 5.6); g.seg('U', 15, 5.8, 21, 11); g.seg('c', 21, 13, 23.4, 18)
    g.ell(16.8, 4.6, .5, 1.4, 'c'); g.seg('K', 3.4, 15, 7.6, 14.2); g.seg('u', 10.6, 15, 9.6, 19); g.seg('C', 12.6, 15, 10.8, 19)
    g.seg('U', 21.4, 22.6, 24.4, 21.6); g.seg('U', 25, 21.8, 27, 24.6)
add('animal', '海豚', g)

g = G(N, N, 3)  # 海龜
lerp_disc(g, [(10,11,2),(5.4,8,2.2),(3.2,12,1)], 'x'); lerp_disc(g, [(19,11,2),(23.6,8,2.2),(25.8,12,1)], 'x')
lerp_disc(g, [(10,21,1.6),(6,25,1.4)], 'x'); lerp_disc(g, [(19,21,1.6),(23,25,1.4)], 'x'); g.ell(14.5, 5.6, 3.6, 3.8, 'x'); g.poly([(13,24),(16,24),(14.5,27)], 'x')
g.ell(14.5, 16, 7.8, 9, 'n'); g.ell(14.5, 16, 6.8, 8, 'N', only='n'); g.outline()
for cx, cy, rx, ry in ((14.5,11,2.4,2),(14.5,16,2.8,2.2),(14.5,21,2.4,2),(9.6,13.4,1.4,1.8),(19.4,13.4,1.4,1.8),(9.6,18.6,1.4,1.8),(19.4,18.6,1.4,1.8)): g.ell(cx, cy, rx, ry, 'L', only='N')
mir(g, 'K', 12,4, 12,5); mir(g, 'P', 12,6); g.pts('K', 14,7); mir(g, 'q', 5,8, 6,9, 4,10, 7,8, 7,24)

if SC > 1:
    for cx, cy, rx, ry in ((14.5,11,2.4,2),(14.5,16,2.8,2.2),(14.5,21,2.4,2),(9.6,13.4,1.4,1.8),(19.4,13.4,1.4,1.8),(9.6,18.6,1.4,1.8),(19.4,18.6,1.4,1.8)):
        g.ell(cx, cy, rx*.66, ry*.66, 'l'); g.ell(cx, cy, rx*.36, ry*.36, 'L'); g.dot('W', cx-rx*.4, cy-ry*.4)
    g.dot('W', 12.3,4.3, 16.3,4.3)
add('animal', '海龜', g, ('x', 'leaf', 1.6), ('N', 'sand', 1.5))

g = G(N, N, 3)  # 台灣黑熊
g.ell(14.5, 28, 10, 8, 'K'); g.cut(28); g.ell(6.4, 5, 3.4, 3.4, 'K'); g.ell(22.6, 5, 3.4, 3.4, 'K'); g.ell(14.5, 11.6, 9.8, 8.6, 'K')
mir(g, 'b', 5,4, 6,4, 5,5, 6,5); g.ell(14.5, 14.8, 4.8, 3.8, 't'); g.rect(13, 12, 15, 13, 'K'); g.pts('K', 14,14, 14,15, 12,16, 13,16, 15,16, 16,16)
for x0 in (7, 18): g.rect(x0, 9, x0+3, 11, 'B'); g.rect(x0+1, 8, x0+2, 12, 'B'); g.rect(x0+1, 9, x0+2, 11, 'K'); g.px(x0+1, 9, 'W')
mir(g, 'P', 7,14, 8,14)
for i in range(6): mir(g, 'W', 8+i, 22+i//1 if i < 5 else 26); mir(g, 'W', 9+i, 22+i if i < 5 else 26)
g.rect(13, 26, 15, 27, 'W'); mir(g, 'D', 5,24, 5,25)
add('animal', '台灣黑熊', g, ('K', 'fur', 1.8), ('t', 'fur', 1), ('W', 'fur', 0.8))

g = G(N, N, 3)  # 大象
g.ell(6.8, 11, 4.9, 7.4, 'G'); g.ell(22.2, 11, 4.9, 7.4, 'G'); g.ell(5.8, 11, 3.4, 5.2, 'p'); g.ell(23.2, 11, 3.4, 5.2, 'p')
g.ell(14.5, 10.4, 7.8, 8.4, 'g'); lerp_disc(g, [(14.5,14,3.4),(14.5,20,2.6),(15,24,2.2),(18.6,25.6,1.8),(20.6,23.4,1.4)], 'g'); g.poly([(9,16),(11.6,17),(11,21),(9.6,22)], 'W'); g.poly([(20,16),(17.4,17),(18,21),(19.4,22)], 'W'); g.outline()
eye2(g, 9, 9); mir(g, 'P', 8,13, 9,13)
for y in (15, 17, 19, 21, 23): g.rect(13, y, 15, y, 'G')
g.pts('G', 12,4, 13,4, 15,4, 16,4, 13,5, 14,5, 15,5)

if SC > 1:
    for k in range(4): g.seg('G', 9.4+k*.3, 5.4+k*.8, 11.6+k*.2, 5+k*.8); g.seg('G', 19.6-k*.3, 5.4+k*.8, 17.4-k*.2, 5+k*.8)
    for a in (4, 6, 7.4): g.seg('P', a, 8+a*.2, a+.4, 13); g.seg('P', 29-a, 8+a*.2, 28.6-a, 13)
add('animal', '大象', g, ('g', 'rock', 0.6))

g = G(N, N, 3)  # 長頸鹿
g.rect(11, 15, 17, 28, 'Y'); g.rect(9, 1, 10, 5, 'J'); g.rect(18, 1, 19, 5, 'J'); g.rect(8, 0, 10, 1, 'B'); g.rect(18, 0, 20, 1, 'B')
g.ell(5.4, 8, 3.4, 1.8, 'Y'); g.ell(23.6, 8, 3.4, 1.8, 'Y'); g.ell(14.5, 9.6, 6.6, 6.4, 'Y'); g.ell(14.5, 15, 5.4, 4, 'w'); g.cut(25); g.outline()
mir(g, 'P', 4,8, 5,8, 6,8); eye2(g, 9, 8); mir(g, 'B', 13,14); g.pts('K', 12,16, 13,17, 14,17, 15,17, 16,16); mir(g, 'P', 10,14)
g.pts('b', 13,4, 14,4, 15,4, 14,5, 13,5, 14,6, 15,5)
for x, y, w, h in ((11,20,2,2),(15,20,2,3),(12,24,2,2),(16,25,1,2),(11,27,1,1),(14,27,1,1)): g.rect(x, y, x+w-1+(w>1), y+h-1, 'b')

if SC > 1:
    for x in (9.2, 18.8): g.seg('b', x+.4, 2, x+.4, 5)
    for x0 in (9, 18): g.seg('K', x0, 7.8, x0-.5 if x0 == 9 else x0, 7.2); g.seg('K', x0+1.9, 7.8, x0+1.9 if x0 == 9 else x0+2.4, 7.2)
add('animal', '長頸鹿', g, ('Y', 'fur', 0.8), ('b', 'fur', 1.6), ('w', 'fur', 0.5))

g = G(N, N, 3)  # 獅子
for i in range(14):
    a = i*2*math.pi/14; g.ell(14.5+math.cos(a)*9.6, 14.5+math.sin(a)*9.6, 3.3, 3.3, 'b' if i % 2 else 'B')
g.ell(14.5, 14, 10, 10, 'b'); g.ell(8.4, 7, 2.6, 2.6, 'J'); g.ell(20.6, 7, 2.6, 2.6, 'J'); g.ell(14.5, 14.4, 7.8, 7.4, 'J'); g.ell(14.5, 18, 4.4, 3.2, 'w'); g.outline()
mir(g, 'o', 8,6, 8,7, 7,7); eye2(g, 9, 11); g.rect(13, 15, 15, 16, 'B'); g.pts('K', 14,17, 14,18, 12,18, 13,19, 15,19, 16,18); mir(g, 'P', 8,16, 9,16); mir(g, 'O', 13,8, 13,9); g.rect(14, 7, 14, 9, 'O')

if SC > 1:
    for i in range(64):
        a = i*math.pi/32 + .1; q = 8.4 + rnd(i, 51)*1.4; t = q + 1.6 + rnd(i, 52)*1.6
        P = (14.5+math.cos(a)*q, 14.5+math.sin(a)*q, 14.5+math.cos(a+.08)*t, 14.5+math.sin(a+.08)*t)
        if abs(P[0]-14.5) > 7.9 or P[1] > 21.5 or P[1] < 6.4: g.seg(('h', 't', 'B')[i % 3], *P)
    for k in (0, 1): g.dot('b', 11.6, 17.4+k*.7, 12.4, 17.7+k*.7, 17.2, 17.4+k*.7, 16.4, 17.7+k*.7)
add('animal', '獅子', g, ('J', 'fur', 1))

g = G(N, N, 3)  # 無尾熊
g.ell(14.5, 28, 7.6, 6.6, 'G'); g.ell(14.5, 28.4, 4.6, 5, 'W')
g.ell(6.8, 9, 4.9, 5.4, 'G'); g.ell(22.2, 9, 4.9, 5.4, 'G'); g.ell(5.8, 9.4, 3, 3.4, 'p'); g.ell(23.2, 9.4, 3, 3.4, 'p'); g.ell(14.5, 13.4, 9, 8.6, 'g'); g.cut(27); g.outline()
eye2(g, 9, 11); g.ell(14.5, 15, 1.9, 3, 'K'); g.px(14, 13, 'D'); g.pts('K', 13,19, 14,19, 15,19); mir(g, 'P', 8,16, 9,16)
add('animal', '無尾熊', g, ('g', 'fur', 1.1), ('G', 'fur', 1.4), ('W', 'fur', 0.8))

g = G(N, N, 3)  # 貓頭鷹
g.ell(14.5, 16, 9.4, 11, 'b'); g.poly([(5,10),(5,1.6),(12,6)], 'b'); g.poly([(24,10),(24,1.6),(17,6)], 'b'); g.ell(14.5, 21, 6, 6.4, 'w', only='b')
g.ell(5.6, 18, 2.2, 6, 'B'); g.ell(23.4, 18, 2.2, 6, 'B'); g.outline()
g.ell(9.9, 11, 4.4, 4.4, 'w'); g.ell(19.1, 11, 4.4, 4.4, 'w')
for cx in (10.5, 18.5): g.ell(cx, 11, 2.9, 2.9, 'Y'); g.ell(cx, 11, 1.7, 1.7, 'K'); g.px(int(cx)-1, 10, 'W')
g.poly([(12.8,13),(16.2,13),(14.5,17)], 'O'); g.pts('O', 14,16)
for x, y in ((11,19),(14,19),(17,19),(12,21),(16,21),(11,23),(14,23),(17,23),(13,25),(15,25)): g.px(x, y, 't')
mir(g, 'J', 10,27, 11,27, 12,27)

if SC > 1:
    for y0 in range(16, 27):   # 胸口羽毛
        for k in range(5):
            x = 9.6 + k*2.3 + (y0 % 2)*1.1; y = y0
            if y0 % 1 == 0 and ((x+.5-14.5)/5)**2 + ((y+.5-21)/5.4)**2 < 1: g.dot('t', x, y+.3, x+.4, y+.65, x+.8, y+.3)
    for y in range(13, 24, 2):
        for a in (4.4, 6): g.seg('b', a, y+.2, a+.8, y+1.2); g.seg('b', 29-a, y+.2, 28.2-a, y+1.2)
    for i in range(20): a = i*math.pi/10; g.seg('t', 9.9+math.cos(a)*3.4, 11+math.sin(a)*3.4, 9.9+math.cos(a)*4.1, 11+math.sin(a)*4.1); g.seg('t', 19.1+math.cos(a)*3.4, 11+math.sin(a)*3.4, 19.1+math.cos(a)*4.1, 11+math.sin(a)*4.1)
add('animal', '貓頭鷹', g, ('b', 'fur', 1.2))

