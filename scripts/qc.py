import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import render
from PIL import Image, ImageDraw
R = os.environ.get("DOC_ROOT", os.getcwd()).replace("\\", "/")
e = json.load(open(R + "/render/edl.json")); a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
tiles = []
for s in e[a:b]:
    p = render.seg_path(s)
    if not os.path.exists(p): continue
    d = s["end"] - s["start"]; ovs = s.get("overlays", [])
    t = min(d - 0.3, (ovs[-1]["at"] + 1.2) if ovs else d * 0.5)
    o = R + f"/render/thumbs/q{s['id']}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1", "-vf", "scale=640:-2", o])
    tiles.append((s["id"], o))
W = 5; im = Image.new("RGB", (W * 640, ((len(tiles) + W - 1) // W) * 380), "black"); dr = ImageDraw.Draw(im)
for k, (i, o) in enumerate(tiles):
    im.paste(Image.open(o), ((k % W) * 640, (k // W) * 380)); dr.text(((k % W) * 640 + 5, (k // W) * 380 + 362), f"{i} {e[i]['asset']} @{e[i]['start']:.0f}s", fill="yellow")
im.save(out, quality=85); print(len(tiles))
