import subprocess, sys, re, os, json
M = os.environ.get("DOC_ROOT", os.getcwd()).replace("\\", "/") + "/music/"
VO = sys.argv[1]; OUT = sys.argv[2]; END = 1747.162
plan = [("Sincerely", 0, 315.2, 0), ("Beauty Flow", 312.2, 613.5, 4), ("Half Mystery", 610.5, 882.0, 2), ("Rising Tide", 879.0, 1060.6, 0),
        ("Stay the Course", 1057.6, 1330.0, 0), ("Late Night Radio", 1327.0, 1567.0, 0), ("Wholesome", 1564.0, END, 8)]
# Optional 3rd argument: a JSON file [[track title, start s, end s, offset into track s], ...] replacing the plan above.
if len(sys.argv) > 3: plan = [tuple(x) for x in json.load(open(sys.argv[3]))]; END = max(p[2] for p in plan)
TARGET = -31.0
def lufs(f):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
args = ["ffmpeg", "-y", "-hide_banner", "-i", VO]; fl = []
for i, (t, a, b, off) in enumerate(plan):
    f = M + t + ".mp3"; g = TARGET - lufs(f); d = b - a
    args += ["-i", f]
    fi = 1.5 if i == 0 else 3.0; fo = 6.0 if i == len(plan) - 1 else 3.0
    fl.append(f"[{i+1}:a]atrim={off}:{off+d},asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo,volume={g:.2f}dB,"
              f"afade=t=in:d={fi},afade=t=out:st={d-fo:.3f}:d={fo},adelay={int(a*1000)}|{int(a*1000)}[m{i}]")
    print(t, f"gain {g:.1f} dB", a, b)
n = len(plan)
fl.append("".join(f"[m{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,atrim=0:{END},apad=whole_dur={END}[bed]")
fl.append("[0:a]asplit=2[vo][key]")
fl.append("[bed][key]sidechaincompress=threshold=0.05:ratio=3:attack=80:release=900:makeup=1[duck]")
fl.append(f"[vo][duck]amix=inputs=2:normalize=0:duration=first,volume=-1.5dB[out]")
args += ["-filter_complex", ";".join(fl), "-map", "[out]", "-c:a", "pcm_f32le", OUT]
subprocess.run(args, check=True)
