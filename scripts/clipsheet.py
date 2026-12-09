import sys, os, subprocess
from PIL import Image, ImageDraw
d, out, lst = sys.argv[1], sys.argv[2], sys.argv[3]
names = [l.split()[0] + "_" + l.split()[1] for l in open(lst) if l.strip()]
names = [n for n in names if os.path.exists(os.path.join(d, n + ".mp4"))]
W, tw, th = 8, 320, 200
im = Image.new("RGB", (W * tw, ((len(names) + W - 1) // W) * th), "black"); dr = ImageDraw.Draw(im)
tmp = os.path.join(os.path.dirname(out), "_t.jpg")
for i, n in enumerate(names):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "3", "-i", os.path.join(d, n + ".mp4"), "-frames:v", "1", "-vf", "scale=310:-2", tmp])
    try:
        t = Image.open(tmp); t.load(); t.thumbnail((tw - 6, th - 22))
        im.paste(t, ((i % W) * tw + 3, (i // W) * th + 3))
    except Exception: pass
    dr.text(((i % W) * tw + 4, (i // W) * th + th - 18), n, fill="yellow")
im.save(out, quality=80); print(len(names))
