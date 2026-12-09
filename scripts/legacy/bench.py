import json, sys, os, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render
edl = json.load(open("D:/Golf Documentary Toolkit/Blade vs Cavity Back/render/edl.json"))
shot = edl[int(sys.argv[1])]; dur = 2.0
def run(label, grade, enc_preset, out="NUL", fmt="null"):
    render.GRADE = grade
    inp, f = render.base_chain(shot, dur, 0)
    f += ";[b0]format=yuv420p[v]"
    cmd = ["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", f, "-map", "[v]", "-frames:v", "60"]
    cmd += (["-c:v", "libx264", "-preset", enc_preset, "-crf", "18", "-f", "mp4", "C:/Users/WINDOW~1/AppData/Local/Temp/claude/s/365330747476/scratchpad/b.mp4"] if enc_preset else ["-f", "null", "-"])
    t = time.time(); r = subprocess.run(cmd, capture_output=True, text=True); print(f"{label:30s} {time.time()-t:6.1f}s {r.stderr[-200:]}", flush=True)
G = "eq=contrast=1.06:saturation=0.94:brightness=-0.025:gamma=0.97,vignette=angle=PI/5.5"
run("full grade, no encode", G, None)
run("eq only, no encode", "eq=contrast=1.06:saturation=0.94:brightness=-0.025:gamma=0.97", None)
run("no grade, no encode", "null", None)
run("no grade, x264 faster", "null", "faster")
run("no grade, x264 veryfast", "null", "veryfast")
