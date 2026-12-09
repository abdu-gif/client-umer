import sys, os
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]; names = sys.argv[3:]
fs = [f for f in sorted(os.listdir(d)) if f.endswith('.jpg') and any(f.startswith(n) for n in names)]
W = 6; tw, th = 400, 260
im = Image.new('RGB', (W*tw, ((len(fs)+W-1)//W)*th), 'black'); dr = ImageDraw.Draw(im)
for i, f in enumerate(fs):
    t = Image.open(os.path.join(d, f)).convert('RGB'); t.thumbnail((tw-6, th-30))
    x, y = (i%W)*tw, (i//W)*th; im.paste(t, (x+3, y+3)); dr.text((x+5, y+th-24), f, fill='yellow')
im.save(out, quality=80); print(len(fs))
