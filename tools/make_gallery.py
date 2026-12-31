"""產生原創圖庫：python3 tools/make_gallery.py [--preview]
輸出 js/gallery.js（原尺寸）、js/gallery-x2.json、js/gallery-x3.json（重新畫過的精細版）"""
import json, os, runpy, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); JS = os.path.join(HERE, '..', 'js')
COL = {
 'K':'#1E1E1E','W':'#FFFFFF','w':'#F3ECDC','g':'#C8C8C8','G':'#8E8E8E','D':'#555555',
 'p':'#F9C9D6','P':'#F38BB1','m':'#E4407D','R':'#D7262D','r':'#8E1F2C','o':'#F9B27A','O':'#F07A25',
 's':'#F7DCC4','S':'#EDB88E','t':'#C9A27C','b':'#A3714B','B':'#6E4528','y':'#FBEA92','Y':'#F7D21B',
 'J':'#E9A81C','l':'#B9E39A','L':'#7DC243','N':'#2E9B47','n':'#1D5E33','c':'#A9D7F2','C':'#4FAEE6',
 'U':'#2462C5','u':'#1C2F6E','v':'#CDB6E6','V':'#8A57C2','h':'#43291A','k':'#F27B6B','e':'#7E8B3A','d':'#4D2A7C','q':'#2DB5A6','x':'#9EE0C9','z':'#E3A5D9'}

def parts(rows):
    todo = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != '.'}; n = []
    while todo:
        st = [todo.pop()]; k = 0
        while st:
            x, y = st.pop(); k += 1
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q in todo: todo.remove(q); st.append(q)
        n.append(k)
    return sorted(n, reverse=True)

SIZE = {}
ALL = {k: runpy.run_path(os.path.join(HERE, 'gallery_art.py'), {'SC': k, 'SIZE': SIZE})['D'] for k in (1, 2, 3)}
for k, D in ALL.items():
    for it, base in zip(D, ALL[1]):
        assert it['name'] == base['name'] and len(it['rows']) == k*len(base['rows'])
        assert len({len(r) for r in it['rows']}) == 1 and all(ch == '.' or ch in COL for r in it['rows'] for ch in r), it['name']
        if it['cat'] != 'nature':   # 主角四邊都要留白，左右、上下置中
            R = it['rows']; xs = [x for r in R for x, ch in enumerate(r) if ch != '.']; ys = [y for y, r in enumerate(R) if r.strip('.')]
            m = (min(xs), len(R[0])-1-max(xs), ys[0], len(R)-1-ys[-1])
            assert min(m) >= 1 and abs(m[0]-m[1]) <= 1 and abs(m[2]-m[3]) <= 1, (k, it['name'], m)
        if len(parts(it['rows'])) > 1: print(k, '倍沒有連在一起：', it['name'], parts(it['rows']))
with open(os.path.join(JS, 'gallery.js'), 'w') as f:
    f.write('// 原創可愛圖庫（tools/make_gallery.py 產生，不要手改）\n')
    f.write('export var GALLERY = ' + json.dumps({'colors': COL, 'items': ALL[1]}, ensure_ascii=False, indent=0) + ';\n')
for k in (2, 3):
    with open(os.path.join(JS, 'gallery-x%d.json' % k), 'w') as f:
        json.dump([it['rows'] for it in ALL[k]], f, separators=(',', ':'))
if '--preview' in sys.argv:
    def draw(D, path, T=348, cols=6):
        rows = (len(D)+cols-1)//cols
        im = Image.new('RGB', (cols*(T+12)+12, rows*(T+12)+12), '#FFF8EE'); d = ImageDraw.Draw(im)
        for i, it in enumerate(D):
            S = T/len(it['rows']); ox = 12 + (i % cols)*(T+12); oy = 12 + (i//cols)*(T+12)
            for y, row in enumerate(it['rows']):
                for x, ch in enumerate(row):
                    d.rectangle((ox+x*S, oy+y*S, ox+x*S+S-1, oy+y*S+S-1), fill='#ECE8E0' if ch == '.' else COL[ch])
        im.save(path)
    for k in ALL: draw(ALL[k], 'gallery-preview-x%d.png' % k)
print(len(ALL[1]), 'items')
