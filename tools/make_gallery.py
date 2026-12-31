"""產生原創可愛圖庫：python3 tools/make_gallery.py js/gallery.js [--preview]"""
import math, json
from PIL import Image, ImageDraw

COL = {
 'K':'#1E1E1E','W':'#FFFFFF','w':'#F3ECDC','g':'#C8C8C8','G':'#8E8E8E','D':'#555555',
 'p':'#F9C9D6','P':'#F38BB1','m':'#E4407D','R':'#D7262D','r':'#8E1F2C','o':'#F9B27A','O':'#F07A25',
 's':'#F7DCC4','S':'#EDB88E','t':'#C9A27C','b':'#A3714B','B':'#6E4528','y':'#FBEA92','Y':'#F7D21B',
 'J':'#E9A81C','l':'#B9E39A','L':'#7DC243','N':'#2E9B47','n':'#1D5E33','c':'#A9D7F2','C':'#4FAEE6',
 'U':'#2462C5','u':'#1C2F6E','v':'#CDB6E6','V':'#8A57C2','q':'#2DB5A6','x':'#9EE0C9','z':'#E3A5D9'}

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

import sys
out = sys.argv[1] if len(sys.argv) > 1 else 'js/gallery.js'
with open(out, 'w') as f:
    f.write('// 原創可愛圖庫（tools/make_gallery.py 產生，不要手改）\n')
    f.write('export var GALLERY = ' + json.dumps({'colors': COL, 'items': D}, ensure_ascii=False, indent=0) + ';\n')
if '--preview' in sys.argv:
    S = 14; cols = 7; rows = (len(D)+cols-1)//cols
    im = Image.new('RGB', (cols*(16*S+20)+20, rows*(16*S+40)+20), '#FFF8EE'); d = ImageDraw.Draw(im)
    for i, it in enumerate(D):
        ox = 20 + (i % cols)*(16*S+20); oy = 20 + (i//cols)*(16*S+40)
        for y, row in enumerate(it['rows']):
            for x, ch in enumerate(row):
                d.rectangle((ox+x*S, oy+y*S, ox+x*S+S-1, oy+y*S+S-1), fill='#ECE8E0' if ch == '.' else COL[ch])
    im.save('gallery-preview.png')
print(len(D), 'items')
