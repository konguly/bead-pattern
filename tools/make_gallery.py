"""產生原創可愛圖庫：python3 tools/make_gallery.py js/gallery.js [--preview]"""
import math, json
from PIL import Image, ImageDraw

COL = {
 'K':'#1E1E1E','W':'#FFFFFF','w':'#F3ECDC','g':'#C8C8C8','G':'#8E8E8E','D':'#555555',
 'p':'#F9C9D6','P':'#F38BB1','m':'#E4407D','R':'#D7262D','r':'#8E1F2C','o':'#F9B27A','O':'#F07A25',
 's':'#F7DCC4','S':'#EDB88E','t':'#C9A27C','b':'#A3714B','B':'#6E4528','y':'#FBEA92','Y':'#F7D21B',
 'J':'#E9A81C','l':'#B9E39A','L':'#7DC243','N':'#2E9B47','n':'#1D5E33','c':'#A9D7F2','C':'#4FAEE6',
 'U':'#2462C5','u':'#1C2F6E','v':'#CDB6E6','V':'#8A57C2','h':'#43291A','k':'#F27B6B','e':'#7E8B3A','d':'#4D2A7C','q':'#2DB5A6','x':'#9EE0C9','z':'#E3A5D9'}

class G:
    def __init__(s, w=16, h=16): s.w, s.h = w, h; s.a = [['.']*w for _ in range(h)]
    def inb(s, x, y): return 0 <= x < s.w and 0 <= y < s.h
    def px(s, x, y, c):
        if s.inb(x, y): s.a[y][x] = c
    def pts(s, c, *xy):
        for i in range(0, len(xy), 2): s.px(xy[i], xy[i+1], c)
    def ell(s, cx, cy, rx, ry, c, only=None):
        for y in range(s.h):
            for x in range(s.w):
                if ((x+.5-cx)/rx)**2 + ((y+.5-cy)/ry)**2 <= 1:
                    if only is None or s.a[y][x] in only: s.a[y][x] = c
    def rect(s, x0, y0, x1, y1, c):
        for y in range(y0, y1+1):
            for x in range(x0, x1+1): s.px(x, y, c)
    def poly(s, P, c):
        for y in range(s.h):
            for x in range(s.w):
                X, Y = x+.5, y+.5; ins = False; j = len(P)-1
                for i in range(len(P)):
                    xi, yi = P[i]; xj, yj = P[j]
                    if (yi > Y) != (yj > Y) and X < (xj-xi)*(Y-yi)/(yj-yi)+xi: ins = not ins
                    j = i
                if ins: s.a[y][x] = c
    def outline(s, c='K', diag=False):
        add = []
        for y in range(s.h):
            for x in range(s.w):
                if s.a[y][x] != '.': continue
                nb = [(1,0),(-1,0),(0,1),(0,-1)] + ([(1,1),(1,-1),(-1,1),(-1,-1)] if diag else [])
                for dx, dy in nb:
                    X, Y = x+dx, y+dy
                    if s.inb(X, Y) and s.a[Y][X] not in '.' + c:
                        add.append((x, y)); break
        for x, y in add: s.a[y][x] = c
    def rows(s): return [''.join(r) for r in s.a]

D = []
def add(cat, name, g): D.append({'cat': cat, 'name': name, 'rows': g.rows()})

def face(g, ex1, ex2, ey, mouth=None, blush=None, tall=True):
    g.pts('K', ex1, ey, ex2, ey)
    if tall: g.pts('K', ex1, ey+1, ex2, ey+1)
    if blush: g.pts(blush[0], *blush[1:])
    if mouth: g.pts('K', *mouth)

# ---------- 萌萌小怪獸（原創） ----------
g = G(); g.ell(8, 10, 6.6, 3.8, 'W'); g.ell(5.6, 7.6, 3.2, 3.0, 'W'); g.ell(10.2, 6.8, 3.6, 3.6, 'W'); g.outline()
face(g, 5, 10, 8, mouth=(7,10, 8,10), blush=('P', 4,10, 11,10)); add('monster', '雲朵寶寶', g)

g = G(); g.ell(8, 10.2, 5.4, 4.8, 't'); g.ell(8, 11.6, 3.2, 2.6, 'w', only='t')
g.rect(7, 3, 8, 5, 'N'); g.ell(5.4, 3.4, 2.2, 1.3, 'L'); g.ell(10.6, 3.4, 2.2, 1.3, 'L'); g.outline()
face(g, 5, 10, 8, mouth=(7,11, 8,11), blush=('P', 4,10, 11,10)); add('monster', '芽芽球', g)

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
face(g, 6, 9, 9, mouth=(7,12, 8,12), blush=('P', 4,11, 11,11)); add('monster', '長耳團子', g)

g = G(); g.ell(8, 8.6, 3.8, 3.8, 'V')
g.poly([(4.6,6.8),(0.4,4.6),(1.2,8.2),(0.6,11.2),(3.4,10.2),(5,11.4)], 'V')
g.poly([(11.4,6.8),(15.6,4.6),(14.8,8.2),(15.4,11.2),(12.6,10.2),(11,11.4)], 'V')
g.pts('V', 5,4, 10,4); g.outline()
g.pts('W', 6,7, 9,7); g.pts('K', 6,8, 9,8); g.pts('W', 7,10, 8,10); add('monster', '小蝙蝠', g)

g = G(); g.ell(8, 9.5, 6.4, 5.6, 'x'); g.ell(8, 11, 3.6, 3, 'W', only='x')
g.poly([(3.2,5.4),(4.6,1.6),(6.4,4.6)], 'q'); g.poly([(12.8,5.4),(11.4,1.6),(9.6,4.6)], 'q'); g.outline()
face(g, 5, 10, 7, mouth=(7,9, 8,9), blush=('P', 4,9, 11,9)); g.pts('W', 7,10); add('monster', '薄荷小角獸', g)

# ---------- 方塊小人（原創） ----------
g = G()
g.rect(4, 1, 11, 2, 'N'); g.rect(3, 2, 12, 2, 'N'); g.rect(4, 3, 11, 7, 'S'); g.rect(4, 3, 11, 3, 'B')
g.pts('K', 6,5, 9,5); g.pts('W', 5,5, 10,5); g.rect(7, 7, 8, 7, 'b')
g.rect(4, 8, 11, 11, 'O'); g.rect(2, 8, 3, 11, 'O'); g.rect(12, 8, 13, 11, 'O'); g.rect(2, 12, 3, 12, 'S'); g.rect(12, 12, 13, 12, 'S')
g.rect(4, 12, 11, 13, 'D'); g.rect(4, 14, 6, 14, 'D'); g.rect(9, 14, 11, 14, 'D'); g.rect(4, 15, 6, 15, 'K'); g.rect(9, 15, 11, 15, 'K')
g.rect(7, 9, 8, 10, 'Y'); add('block', '方塊勇者', g)

g = G()
g.rect(7, 0, 8, 0, 'R'); g.rect(7, 1, 8, 1, 'G'); g.rect(3, 2, 12, 8, 'g'); g.rect(3, 2, 12, 2, 'G'); g.rect(3, 8, 12, 8, 'G')
g.rect(5, 4, 6, 5, 'C'); g.rect(9, 4, 10, 5, 'C'); g.rect(6, 7, 9, 7, 'D')
g.rect(4, 9, 11, 13, 'G'); g.rect(6, 10, 9, 12, 'D'); g.pts('R', 7,11); g.pts('Y', 8,11)
g.rect(2, 9, 3, 12, 'g'); g.rect(12, 9, 13, 12, 'g'); g.rect(5, 14, 6, 15, 'D'); g.rect(9, 14, 10, 15, 'D'); add('block', '方塊機器人', g)

g = G()
g.rect(2, 4, 13, 13, 'O'); g.rect(2, 1, 4, 3, 'O'); g.rect(11, 1, 13, 3, 'O'); g.pts('p', 3,2, 12,2)
g.rect(2, 4, 13, 4, 'O'); g.rect(4, 10, 11, 13, 'w')
g.rect(4, 6, 5, 7, 'K'); g.rect(10, 6, 11, 7, 'K'); g.pts('W', 4,6, 10,6); g.rect(7, 9, 8, 9, 'P'); g.pts('K', 7,10, 8,10)
g.rect(2, 4, 13, 4, 'O'); g.pts('J', 6,4, 9,4, 7,5, 8,5)
add('block', '方塊小狐狸', g)

g = G()
g.rect(2, 4, 13, 13, 'B'); g.rect(1, 2, 4, 5, 'B'); g.rect(11, 2, 14, 5, 'B'); g.rect(2, 3, 3, 4, 'b'); g.rect(12, 3, 13, 4, 'b')
g.rect(5, 9, 10, 13, 't'); g.rect(4, 7, 5, 8, 'K'); g.rect(10, 7, 11, 8, 'K'); g.rect(7, 9, 8, 10, 'K'); g.rect(7, 12, 8, 12, 'B')
add('block', '方塊小熊', g)

# ---------- 動物 ----------
g = G(); g.ell(8, 9.6, 5.8, 5.4, 'Y'); g.ell(8, 4.6, 1.2, 1.4, 'Y'); g.outline()
face(g, 6, 9, 8, tall=True); g.pts('O', 7,10, 8,10, 7,11, 8,11); g.pts('o', 4,11, 11,11)
g.pts('O', 6,15, 9,15); g.pts('J', 3,11, 12,11); add('animal', '小雞', g)

g = G(); g.ell(8, 10.6, 5.8, 4.8, 'W'); g.ell(5.4, 4.4, 1.6, 3.8, 'W'); g.ell(10.6, 4.4, 1.6, 3.8, 'W')
g.rect(5, 2, 5, 6, 'p'); g.rect(10, 2, 10, 6, 'p'); g.outline()
face(g, 5, 10, 9); g.pts('P', 7,11, 8,11); g.pts('p', 4,12, 11,12); add('animal', '小白兔', g)

g = G(); g.ell(8, 9, 5.6, 6.4, 'u'); g.ell(8, 10.4, 3.8, 4.6, 'W', only='u'); g.ell(6.2, 6.6, 1.8, 2, 'W', only='u'); g.ell(9.8, 6.6, 1.8, 2, 'W', only='u')
g.outline(); g.pts('K', 6,6, 9,6, 6,7, 9,7); g.pts('O', 7,8, 8,8); g.pts('P', 5,9, 10,9)
g.pts('O', 5,15, 6,15, 9,15, 10,15); add('animal', '企鵝', g)

g = G(); g.ell(8, 9, 6.6, 6, 'W'); g.ell(3.4, 3.6, 2, 2, 'K'); g.ell(12.6, 3.6, 2, 2, 'K'); g.outline()
g.ell(5.2, 8.4, 1.6, 2, 'K', only='W'); g.ell(10.8, 8.4, 1.6, 2, 'K', only='W'); g.pts('W', 5,8, 10,8)
g.pts('K', 7,11, 8,11); g.pts('P', 3,11, 12,11); add('animal', '熊貓', g)

g = G()
for cx, cy in ((4,6),(8,4.6),(12,6),(3.6,10),(12.4,10),(5.4,13),(10.6,13),(8,13.4)): g.ell(cx, cy, 2.8, 2.6, 'w')
g.ell(8, 9.4, 4.2, 4.4, 'S'); g.outline()
g.pts('t', 3,8, 12,8, 2,9, 13,9)
face(g, 6, 9, 9); g.pts('P', 5,11, 10,11); g.pts('b', 7,11, 8,11); add('animal', '小綿羊', g)

g = G(); g.ell(8, 9.4, 6, 5.6, 'o'); g.ell(3.2, 6, 1.8, 3.8, 'B'); g.ell(12.8, 6, 1.8, 3.8, 'B'); g.ell(8, 11.6, 3, 2.2, 'w', only='o'); g.outline()
face(g, 5, 10, 8); g.pts('K', 7,10, 8,10); g.pts('P', 8,12); add('animal', '小狗', g)

# ---------- 食物 ----------
g = G(); g.poly([(2.6,5),(13.4,5),(12.6,9),(8,15.4),(3.4,9)], 'R'); g.ell(8, 6, 5.4, 2.6, 'R'); g.outline()
g.rect(5, 2, 10, 3, 'N'); g.pts('N', 4,3, 11,3, 7,1, 8,1); g.pts('L', 6,2, 9,2)
g.pts('y', 5,7, 9,7, 7,9, 11,8, 4,9, 6,11, 9,11, 8,13); add('food', '草莓', g)

g = G(); g.ell(8, 3.5, 7.6, 10.2, 'N', only=None)
g2 = G(); g2.ell(8, 3.5, 7.6, 10.2, 'x'); 
g = G(); g.ell(8, 3.4, 7.5, 10, 'N'); g.ell(8, 3.4, 6.5, 9, 'x', only='N'); g.ell(8, 3.4, 5.7, 8.2, 'R', only='x')
for y in range(0, 4): 
    for x in range(16): g.a[y][x] = '.'
g.outline(); g.pts('K', 5,6, 8,5, 11,6, 7,8, 10,8, 8,10); add('food', '西瓜', g)

g = G(); g.ell(8, 8, 6.8, 6.8, 't'); g.ell(8, 7.6, 6.2, 6, 'P', only='t'); g.ell(8, 8, 2, 2, '.'); g.outline()
g.pts('Y', 4,5, 10,4, 12,8, 6,11, 9,12, 3,8, 7,3); g.pts('C', 6,4, 11,10, 4,10, 9,3, 12,6); g.pts('W', 8,4)
add('food', '甜甜圈', g)

g = G(); g.poly([(4,8.6),(12,8.6),(8,15.6)], 'J'); g.ell(8, 6.6, 4.6, 3.6, 'P'); g.ell(8, 3.4, 2.6, 2.4, 'W'); g.outline()
g.pts('t', 6,10, 9,10, 7,12, 8,11); g.pts('R', 8,1); g.pts('K', 6,6, 9,6); g.pts('m', 5,7, 10,7)
add('food', '冰淇淋', g)

g = G(); g.poly([(8,1.4),(14.6,13.6),(1.4,13.6)], 'W'); g.ell(8, 11.4, 6, 3.4, 'W'); g.rect(5, 11, 10, 14, 'K'); g.outline()
g.pts('K', 6,7, 9,7); g.pts('P', 5,8, 10,8); g.pts('K', 7,9, 8,9); add('food', '飯糰', g)

# ---------- 節慶、符號 ----------
g = G(); g.ell(4.9, 5.6, 3.3, 3.3, 'R'); g.ell(11.1, 5.6, 3.3, 3.3, 'R'); g.poly([(1.7,6.4),(14.3,6.4),(8,14.4)], 'R'); g.rect(7, 4, 8, 6, 'R'); g.outline()
g.pts('W', 3,4, 3,5, 4,3); add('fest', '愛心', g)

g = G(); g.poly([(8,1.2),(12.6,7),(10.4,7),(14,11.6),(2,11.6),(5.6,7),(3.4,7)], 'N'); g.rect(7, 12, 8, 14, 'B'); g.outline()
g.pts('Y', 7,0, 8,0); g.pts('R', 7,5, 10,9, 5,10); g.pts('Y', 9,7, 6,8); g.pts('C', 8,10, 11,11); add('fest', '聖誕樹', g)

g = G(); g.ell(8, 7.6, 3.4, 3.2, 'W'); g.ell(8, 12.2, 5, 3.6, 'W'); g.outline()
g.pts('K', 7,7, 9,7); g.pts('O', 8,8); g.rect(4, 10, 11, 10, 'R'); g.pts('R', 10,11, 10,12); g.pts('K', 8,12, 8,14)
g.rect(5, 3, 10, 3, 'u'); g.rect(6, 1, 9, 2, 'u'); add('fest', '雪人', g)

g = G(); g.ell(8, 9.6, 7.2, 5.6, 'O'); g.rect(7, 2, 8, 4, 'n'); g.outline()
g.poly([(3.4,8.6),(6.4,8.6),(4.9,6.4)], 'K'); g.poly([(9.6,8.6),(12.6,8.6),(11.1,6.4)], 'K')
g.rect(4, 11, 11, 12, 'K'); g.pts('O', 6,11, 9,12); g.pts('L', 9,3); add('fest', '南瓜燈', g)

g = G(); g.ell(8, 8.4, 6.6, 5.2, 'R'); g.rect(6, 1, 9, 2, 'J'); g.rect(6, 14, 9, 14, 'J'); g.outline()
g.rect(7, 3, 8, 3, 'J')
for y in range(4, 13):
    if g.a[y][4] == 'R': g.a[y][4] = 'r'
    if g.a[y][11] == 'R': g.a[y][11] = 'r'
g.pts('Y', 7,15, 8,15); g.rect(6, 7, 9, 9, 'Y'); add('fest', '紅燈籠', g)

g = G(); g.ell(8, 8, 6.4, 6.4, 'Y'); g.outline(); g.ell(8, 8, 6.4, 6.4, 'Y', only='Y')
g.pts('K', 5,6, 10,6, 5,7, 10,7); g.pts('K', 4,10, 11,10, 5,11, 10,11, 6,12, 7,12, 8,12, 9,12); g.pts('o', 3,9, 12,9)
add('fest', '笑臉', g)

# ---------- 自然風景（原創，29×29＝一片板子） ----------
N = 29
def bands(g, *b):
    """由上往下鋪色：(結束列, 顏色)…"""
    y = 0
    for end, c in b:
        g.rect(0, y, N-1, end, c); y = end+1
def hill(g, f, c, bottom=N-1, only=None):
    for x in range(N):
        for y in range(max(0, int(round(f(x)))), bottom+1):
            if only is None or g.a[y][x] in only: g.a[y][x] = c
def cloud(g, x, y, c='W'):
    g.rect(x, y+1, x+6, y+1, c); g.rect(x+1, y, x+4, y, c); g.rect(x+2, y-1, x+3, y-1, c)
def pine(g, x, y, h, c='n', hi=None, trunk='B'):
    """x 中心、y 樹底、h 樹高"""
    for i in range(h):
        w = (i % 3) + i//3 + (0 if i < 3 else 0)
        w = min(w, 1 + i//2)
        for dx in range(-w, w+1): g.px(x+dx, y-h+i, c)
        if hi and w: g.px(x-w, y-h+i, hi)
    g.px(x, y, trunk)

# 雪山湖景
g = G(N, N); bands(g, (5,'C'), (17,'c'), (28,'U')); cloud(g, 1, 3); cloud(g, 21, 5)
hill(g, lambda x: 11 + abs(x-25)*0.8, 'v', 17); hill(g, lambda x: 12 + abs(x-3)*0.7, 'v', 17)
for y in range(3, 18):
    w = (y-3)*0.95 + 1
    for x in range(N):
        if abs(x-14) <= w:
            snow = y < 9 + [0, 2, 1, 3, 1, 0, 2][x % 7]
            g.a[y][x] = ('W' if x < 15 else 'g') if snow else ('V' if x < 15 else 'd')
hill(g, lambda x: 16, 'N', 17)
for x, h in ((2,7),(6,5),(23,5),(26,8)): pine(g, x, 17, h, 'n', 'N')
for x in range(N):
    for y in range(18, 29):
        d = y-18
        if abs(x-14) < 12-d*1.15: g.a[y][x] = 'C' if d > 6 else 'c'
        if (x*3 + y*7) % 11 == 0 and y % 2 == 0: g.a[y][x] = 'C' if g.a[y][x] == 'U' else 'W'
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
add('nature', '海上夕陽', g)

# 椰子沙灘
g = G(N, N); bands(g, (12,'c'), (18,'C'), (28,'y')); g.ell(5, 5, 2.8, 2.8, 'Y'); cloud(g, 9, 4)
g.rect(0, 13, 28, 14, 'U')
hill(g, lambda x: 19 + 1.6*math.sin(x/4.0), 'y'); 
for x in range(N):
    y = int(round(19 + 1.6*math.sin(x/4.0))); g.px(x, y-1, 'W'); g.px(x, y, 'w')
for y in range(9, 25):
    x = int(round(23 - (y-9)*0.02*(24-y) - 1.2)); g.px(x, y, 'b'); g.px(x+1, y, 'B' if y % 3 == 0 else 'b')
cx, cy = 22, 8
for dx, dy in ((-1,-1),(-2,-2),(-3,-2),(-4,-2),(-5,-1),(-6,0),(1,-1),(2,-2),(3,-2),(4,-2),(5,-1),(6,0),
               (-1,0),(-2,0),(-3,1),(-4,2),(-4,3),(1,0),(2,0),(3,1),(4,2),(4,3),(0,-1),(0,-2),(-1,-3),(-2,-4),(1,-3),(2,-4),(0,0)):
    g.px(cx+dx, cy+dy, 'N'); g.px(cx+dx, cy+dy+1, 'n') if g.inb(cx+dx, cy+dy+1) and g.a[cy+dy+1][cx+dx] != 'N' else None
g.pts('B', 21,9, 23,9, 22,10)
# 遮陽傘
g.rect(7, 19, 7, 26, 'B'); g.ell(7.5, 21.5, 5.6, 6.2, 'R')
for y in range(29):
    for x in range(1, 14):
        if y > 20 and g.a[y][x] == 'R': g.a[y][x] = 'B' if x == 7 else 'y'
        elif g.a[y][x] == 'R' and x in (4, 5, 9, 10): g.a[y][x] = 'Y'
g.pts('P', 15,25, 14,26, 15,26, 16,26, 15,27); g.pts('S', 2,24, 13,23, 18,27, 26,26, 1,27, 11,27, 20,24)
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
for y in range(6, 23):
    for x in range(10, 19): g.a[y][x] = 'C' if x in (10, 18) else ('W' if (x*2 + (y//4)*3) % 5 < 2 else 'c')
g.rect(0, 22, 28, 28, 'q'); g.ell(14.5, 23, 7.5, 2.4, 'W'); g.ell(14.5, 23.6, 5, 1.5, 'c')
for x, y in ((3,25),(6,27),(12,27),(20,26),(24,28),(25,24),(16,28)): g.pts('x', x,y, x+1,y, x+2,y)
for cx, cy, r in ((1.5,22,3),(5,23.2,2),(27.5,22,3),(24,23.4,1.8)): g.ell(cx, cy, r, r*.75, 'n'); g.ell(cx-.6, cy-.6, r*.55, r*.4, 'N')
add('nature', '森林瀑布', g)

# 向日葵田
g = G(N, N); bands(g, (14,'c'), (28,'N')); cloud(g, 3, 4); cloud(g, 18, 7)
hill(g, lambda x: 12 + 1.5*math.sin(x/4.5), 'L', 15)
for y in range(15, 18):
    for x in range(N): g.a[y][x] = ('Y' if (x + y) % 3 else 'B') if y < 17 else 'N'
def sunflower(cx, cy, r):
    for i in range(12):
        a = i*math.pi/6; g.ell(cx+.5+math.cos(a)*r*.72, cy+.5+math.sin(a)*r*.72, r*.34, r*.34, 'Y' if i % 2 else 'J')
    g.ell(cx+.5, cy+.5, r*.72, r*.72, 'Y'); g.ell(cx+.5, cy+.5, r*.48, r*.48, 'B'); g.px(cx, cy, 'h')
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
add('nature', '櫻花樹', g)

# 秋天楓林
g = G(N, N); bands(g, (15,'c'), (28,'J')); cloud(g, 11, 3)
hill(g, lambda x: 10 + 2*math.sin(x/4.0+.8), 'o', 17); hill(g, lambda x: 14 + 1.2*math.sin(x/3.0), 'e', 17)
def maple(x, base, top, r, c, hi):
    g.rect(x, top, x+1, base, 'B')
    for dx, dy, k in ((0,0,1),(-r*.55,r*.55,.75),(r*.55,r*.55,.75)): g.ell(x+1+dx, top+dy, r*k, r*k*.95, c)
    for dx, dy in ((-1,-2),(1,-1),(-2,1),(2,2),(0,1)): g.px(int(x+dx), int(top+dy), hi)
maple(13, 20, 11, 4, 'Y', 'W'); maple(4, 23, 10, 5, 'R', 'O'); maple(23, 23, 10, 5, 'O', 'Y')
for y in range(18, 29):
    w = 1 + (y-18)*.55; m = 14 + math.sin(y/3.0)*1.6
    for x in range(N):
        if abs(x-m) <= w: g.a[y][x] = 'w' if abs(x-m) <= w-1 else 't'
for x, y, c in ((2,25,'R'),(6,27,'O'),(8,24,'R'),(4,28,'r'),(25,25,'R'),(22,27,'r'),(27,27,'O'),(20,25,'O'),(1,22,'O'),(13,24,'R'),(16,27,'O')): g.px(x, y, c)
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
add('nature', '沙漠仙人掌', g)

# 極光
g = G(N, N); bands(g, (13,'u'), (19,'d'), (28,'c'))
for x in range(N):
    a = 7 + 3*math.sin(x/4.0); b = 13 + 2.4*math.sin(x/3.6+2)
    for i, c in enumerate(('q','q','x','x','l','L')): g.px(x, int(round(a-5+i + (x % 3 == 0)*-1)), c)
    for i, c in enumerate(('V','z','x','q')): g.px(x, int(round(b-2+i)), c)
for x, y in ((2,1),(12,1),(20,3),(26,1),(7,11),(17,12),(27,10)): g.px(x, y, 'W')
hill(g, lambda x: 17 + abs((x % 14)-7)*.7, 'U', 22, only='dqxVzu'); 
for x in range(N):
    for y in range(17, 20):
        if g.a[y][x] == 'U' and abs((x % 14)-7) < 4-(y-17)*.4: g.a[y][x] = 'W'
hill(g, lambda x: 22 + 1.1*math.sin(x/4.0), 'W')
for x, h in ((3,8),(8,5),(25,8),(20,5)): pine(g, x, 25, h, 'n', 'W')
for x, y in ((1,26),(2,26),(11,27),(12,27),(13,27),(22,27),(23,27),(16,25),(17,25)): g.px(x, y, 'c')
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
add('nature', '海底珊瑚', g)

import sys
out = sys.argv[1] if len(sys.argv) > 1 else 'js/gallery.js'
with open(out, 'w') as f:
    f.write('// 原創可愛圖庫（tools/make_gallery.py 產生，不要手改）\n')
    f.write('export var GALLERY = ' + json.dumps({'colors': COL, 'items': D}, ensure_ascii=False, indent=0) + ';\n')
for it in D:
    assert len({len(r) for r in it['rows']}) == 1 and all(ch == '.' or ch in COL for r in it['rows'] for ch in r), it['name']
if '--preview' in sys.argv:
    T = 232; cols = 6; rows = (len(D)+cols-1)//cols
    im = Image.new('RGB', (cols*(T+20)+20, rows*(T+20)+20), '#FFF8EE'); d = ImageDraw.Draw(im)
    for i, it in enumerate(D):
        S = T//len(it['rows'])
        ox = 20 + (i % cols)*(T+20); oy = 20 + (i//cols)*(T+20)
        for y, row in enumerate(it['rows']):
            for x, ch in enumerate(row):
                d.rectangle((ox+x*S, oy+y*S, ox+x*S+S-1, oy+y*S+S-1), fill='#ECE8E0' if ch == '.' else COL[ch])
    im.save('gallery-preview.png')
print(len(D), 'items')
