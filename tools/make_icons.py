"""產生 App 圖示：python3 tools/make_icons.py"""
from PIL import Image, ImageDraw

HEART = [
    ".........",
    ".XX...XX.",
    "XXXX.XXXX",
    "XXXXXXXXX",
    "XXXXXXXXX",
    ".XXXXXXX.",
    "..XXXXX..",
    "...XXX...",
    "....X....",
]
TEAL = (23, 101, 106)
PEG = (44, 128, 133)
ORANGE = (240, 122, 37)
LIGHT = (249, 178, 122)
CREAM = (255, 248, 238)

def bead(d, cx, cy, r, col, hole=True):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    if hole:
        h = r * 0.36
        dark = tuple(int(c * 0.62) for c in col)
        d.ellipse((cx - h, cy - h, cx + h, cy + h), fill=dark)

def make(size, rounded):
    S = 4
    W = size * S
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if rounded:
        d.rounded_rectangle((0, 0, W - 1, W - 1), radius=int(W * 0.22), fill=TEAL)
    else:
        d.rectangle((0, 0, W, W), fill=TEAL)
    n = 9
    margin = W * 0.12
    step = (W - 2 * margin) / n
    for r in range(n):
        for c in range(n):
            cx = margin + step * (c + 0.5)
            cy = margin + step * (r + 0.55)
            on = HEART[r][c] == 'X'
            if on:
                col = LIGHT if (r, c) in ((1, 1), (2, 1), (1, 2), (2, 2)) else ORANGE
                bead(d, cx, cy, step * 0.46, col)
            else:
                bead(d, cx, cy, step * 0.16, PEG, hole=False)
    return im.resize((size, size), Image.LANCZOS)

make(512, False).convert('RGB').save('icons/icon-512.png')
make(192, False).convert('RGB').save('icons/icon-192.png')
make(180, False).convert('RGB').save('icons/apple-touch-icon.png')
make(32, True).save('icons/favicon-32.png')
fav = make(64, True)
fav.save('favicon.ico', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
print('ok')
