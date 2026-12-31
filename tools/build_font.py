"""Build 16x16 bitmap chunks from GNU Unifont (OpenType) for the bead generator.

Usage: python3 tools/build_font.py /usr/share/fonts/opentype/unifont/unifont.otf font

Each chunk file font/uXX.bin covers 1024 code points (XX = cp >> 10, hex):
  256 bytes header: 2 bits per code point (0 = no glyph, 1 = narrow 8x16, 2 = wide 16x16),
                    code point i of the chunk uses bits (i%4)*2 of byte i//4.
  1024 * 32 bytes : 16 rows x 2 bytes per glyph, MSB = leftmost column.
"""
import sys, os
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
tt = TTFont(src)
upem = tt['head'].unitsPerEm
asc_px = round(tt['hhea'].ascent / upem * 16)
cmap = tt.getBestCmap()
hmtx = tt['hmtx']
S = 4
font = ImageFont.truetype(src, 16 * S, layout_engine=ImageFont.Layout.BASIC)
im = Image.new('L', (16 * S, 16 * S), 0)
draw = ImageDraw.Draw(im)

chunks = {}
for cp, gname in sorted(cmap.items()):
    if cp > 0xFFFF or cp < 0x20 or 0xD800 <= cp <= 0xDFFF:
        continue
    adv = round(hmtx[gname][0] / upem * 16)
    kind = 2 if adv > 8 else 1
    draw.rectangle((0, 0, 16 * S, 16 * S), fill=0)
    draw.text((0, asc_px * S), chr(cp), font=font, fill=255, anchor='ls')
    px = im.load()
    rows = bytearray(32)
    any_on = False
    for r in range(16):
        for c in range(16):
            if px[c * S + S // 2, r * S + S // 2] > 127:
                any_on = True
                rows[2 * r + (c >> 3)] |= 0x80 >> (c & 7)
    ch = cp >> 10
    if ch not in chunks:
        chunks[ch] = (bytearray(256), bytearray(1024 * 32))
    head, body = chunks[ch]
    i = cp & 1023
    head[i >> 2] |= kind << ((i & 3) * 2)
    body[i * 32:(i + 1) * 32] = rows

total = 0
for ch, (head, body) in sorted(chunks.items()):
    with open(os.path.join(outdir, 'u%02x.bin' % ch), 'wb') as f:
        f.write(head + body)
    total += len(head) + len(body)
print('chunks', len(chunks), 'bytes', total)
