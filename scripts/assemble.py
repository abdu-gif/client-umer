import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render
R = os.environ.get("DOC_ROOT", os.getcwd()).replace("\\", "/")
edl = json.load(open(R + "/render/edl.json"))
TS = R + "/render/ts"; os.makedirs(TS, exist_ok=True)
parts = []
for s in edl:
    seg = render.seg_path(s); assert os.path.exists(seg), (s["id"], seg)
    ts = os.path.join(TS, os.path.basename(seg)[:-4] + ".ts")
    if not os.path.exists(ts):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", seg, "-c", "copy", "-bsf:v", "h264_mp4toannexb", "-f", "mpegts", ts], check=True)
    parts.append(ts)
lst = R + "/render/concat.txt"
# concat protocol via list of files: chain through ffconcat to avoid command-line length limits
with open(lst, "w") as f:
    for p in parts: f.write(f"file '{p}'\n")
video = R + "/render/video_only.mp4"
big = R + "/render/all.ts"
with open(big, "wb") as o:
    for p in parts:
        with open(p, "rb") as f: o.write(f.read())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", big, "-c", "copy", video], check=True)
out = sys.argv[1]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", R + "/audio/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
print("wrote", out)
