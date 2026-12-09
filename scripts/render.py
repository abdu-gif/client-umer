"""Render one documentary shot (from edl.json) to a 3840x2160/30fps H.264 segment.
usage: python render.py edl.json shot_index [shot_index ...]"""
import json, os, subprocess, sys, shutil
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx, diagrams

FPS = 30
W, H = 3840, 2160
ROOT = os.environ.get("DOC_ROOT", os.getcwd()).replace("\\", "/")
SEG = os.path.join(ROOT, "render", "segments")
LAY = os.path.join(ROOT, "render", "layers")
GRADE = "eq=contrast=1.06:saturation=0.94:brightness=-0.025:gamma=0.97,vignette=angle=PI/5.5"
ENC = ["-c:v", "libx264", "-preset", "faster", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high",
       "-r", str(FPS), "-video_track_timescale", "15360", "-g", "60", "-bf", "2", "-an", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def frames_of(t):
    return int(round(t * FPS))


def probe_dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def build_layer(shot_id, k, ov):
    """Create PNG(s) for an overlay; returns (input_args, is_sequence, n_frames)."""
    kind = ov["kind"]; a = ov.get("args", {})
    d = os.path.join(LAY, f"{shot_id:03d}_{k}")
    os.makedirs(d, exist_ok=True)
    if kind in ("counter", "bars"):
        frames = gfx.counter_frames(**a) if kind == "counter" else gfx.bar_frames(**a)
        gfx.save_frames(frames, d)
        return ["-framerate", str(FPS), "-i", os.path.join(d, "%04d.png")], True, len(frames)
    if kind == "title": im = gfx.title_center(**a)
    elif kind == "ll": im = gfx.lower_left(**a)
    elif kind == "box": im = gfx.keybox(parts=[tuple(p) for p in a["parts"]], kicker=a.get("kicker"), **{x: a[x] for x in ("cx", "cy", "size") if x in a})
    elif kind == "loc": im = gfx.location(**a)
    elif kind == "check": im = gfx.checklist_layers(a["kicker"], a["items"])[a["idx"]]
    elif kind == "dim":
        im = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * a.get("amount", 0.4))))
    elif kind == "track":  # thin illustrative trajectory line, drawn progressively
        frames = []
        pts = a["points"]; n = a.get("n", 40)
        import math
        for i in range(n + 1):
            im = gfx.blank(); dr = ImageDraw.Draw(im)
            m = max(2, int(len(pts) * gfx.ease(i / n)))
            dr.line([tuple(p) for p in pts[:m]], fill=gfx.GOLD + (255,), width=7, joint="curve")
            frames.append(im)
        gfx.save_frames(frames, d)
        return ["-framerate", str(FPS), "-i", os.path.join(d, "%04d.png")], True, len(frames)
    else:
        raise ValueError(kind)
    p = os.path.join(d, "l.png"); im.save(p, compress_level=1)
    return ["-loop", "1", "-framerate", str(FPS), "-i", p], False, 0


def base_chain(shot, dur, idx):
    """Returns (input_args, filter_string producing [b0])."""
    t = shot["type"]
    if t == "video":
        src = shot["src"]; ss = shot.get("ss", 0.0)
        avail = probe_dur(src) - ss - 0.1
        speed = shot.get("speed")
        if speed is None:
            speed = 1.0 if avail >= dur else max(0.4, avail / dur)
        fx, fy = shot.get("focus", (0.5, 0.5))
        need = dur * speed + 0.2
        inp = ["-ss", f"{ss:.3f}", "-t", f"{need:.3f}", "-i", src]
        flip = ",hflip" if shot.get("hflip") else ""
        f = (f"[{idx}:v]setpts=(PTS-STARTPTS)/{speed:.4f},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
             f"crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy}{flip},setsar=1,{GRADE},trim=0:{dur:.4f},setpts=PTS-STARTPTS"
             f"{',gblur=sigma=28' if shot.get('blur') else ''}[b0]")
        return inp, f
    if t == "photo":
        src = shot["src"]
        im = Image.open(src); iw, ih = im.size
        z0, z1 = {"in": (1.0, 1.07), "out": (1.07, 1.0), "none": (1.02, 1.02)}[shot.get("kb", "in")]
        fx, fy = shot.get("focus", (0.5, 0.5))
        fit = shot.get("fit") or ("cover" if iw / ih >= 1.3 else "blurfill")
        inp = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur + 0.1:.3f}", "-i", src]
        zexpr = f"({z0}+({z1}-{z0})*(t/{dur:.3f}))"
        if fit == "cover":
            pre = f"[{idx}:v]scale={W * 1.12:.0f}:{H * 1.12:.0f}:force_original_aspect_ratio=increase:flags=lanczos,crop={W * 1.12:.0f}:{H * 1.12:.0f}:(iw-{W * 1.12:.0f})*{fx}:(ih-{H * 1.12:.0f})*{fy},setsar=1[p0];"
        else:  # contained photo over a blurred, darkened copy of itself: no stretching, no black bars
            fh = int(H * 1.12 * 0.9)
            pre = (f"[{idx}:v]split[pa][pb];[pa]scale={W * 1.12:.0f}:{H * 1.12:.0f}:force_original_aspect_ratio=increase,crop={W * 1.12:.0f}:{H * 1.12:.0f},"
                   f"gblur=sigma=60,eq=brightness=-0.18:saturation=0.8[pbg];[pb]scale=-2:{fh}:flags=lanczos[pfg];"
                   f"[pbg][pfg]overlay=(W-w)/2:(H-h)/2,setsar=1[p0];")
        f = (pre + f"[p0]fps={FPS},scale=w='trunc({W}*{zexpr}/2)*2':h=-2:eval=frame:flags=bicubic,"
             f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2,setsar=1,{GRADE},trim=0:{dur:.4f},setpts=PTS-STARTPTS"
             f"{',gblur=sigma=28' if shot.get('blur') else ''}[b0]")
        return inp, f
    if t == "diagram":
        d = os.path.join(LAY, f"{shot['id']:03d}_diag")
        if not os.path.exists(os.path.join(d, "0000.png")):
            gfx.save_frames(diagrams.render(shot["name"], shot.get("n", 45)), d)
        inp = ["-framerate", str(FPS), "-i", os.path.join(d, "%04d.png")]
        push = ""
        if shot.get("push"):  # slow push-in so a long diagram hold never reads as a frozen frame
            z = f"(1+0.06*t/{dur:.3f})"
            push = f",scale=w='trunc({W}*{z}/2)*2':h=-2:eval=frame:flags=bicubic,crop={W}:{H}:(iw-{W})/2:(ih-{H})/2"
        f = (f"[{idx}:v]format=rgb24,tpad=stop_mode=clone:stop_duration={dur + 1:.2f},"
             f"trim=0:{dur:.4f},setpts=PTS-STARTPTS{push},setsar=1[b0]")
        return inp, f
    raise ValueError(t)


def seg_path(shot):
    import hashlib
    sh = {k: v for k, v in shot.items() if k != "id"}
    return os.path.join(SEG, hashlib.sha1(json.dumps(sh, sort_keys=True).encode()).hexdigest()[:14] + ".mp4")


def render_shot(edl, i):
    shot = edl[i]; sid = shot["id"]
    out = seg_path(shot)
    key = json.dumps(shot, sort_keys=True)
    side = out[:-4] + ".json"
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return out
    for stale in (os.path.join(LAY, f"{sid:03d}_diag"),):
        if os.path.isdir(stale): shutil.rmtree(stale)
    nf = frames_of(shot["end"]) - frames_of(shot["start"])
    dur = nf / FPS
    inputs, filt = base_chain(shot, dur, 0)
    chains = [filt]; cur = "b0"; idx = 1
    for k, ov in enumerate(shot.get("overlays", [])):
        args, seq, n = build_layer(sid, k, ov)
        inputs += args
        a = max(0.0, ov.get("at", 0.0)); b = min(dur, ov.get("until", dur))
        fin, fout = ov.get("fin", 0.45), ov.get("fout", 0.4)
        lab = f"o{k}"
        if seq:
            chains.append(f"[{idx}:v]format=rgba,setpts=PTS-STARTPTS+{a:.3f}/TB,tpad=stop_mode=clone:stop_duration={dur:.2f},"
                          f"fade=t=out:st={max(a, b - fout):.3f}:d={fout}:alpha=1[{lab}]")
            ychg = "0"
        else:
            chains.append(f"[{idx}:v]format=rgba,trim=0:{dur:.4f},setpts=PTS-STARTPTS,"
                          f"fade=t=in:st={a:.3f}:d={fin}:alpha=1,fade=t=out:st={max(a + fin, b - fout):.3f}:d={fout}:alpha=1[{lab}]")
            rise = ov.get("rise", 24 if ov["kind"] not in ("dim",) else 0)
            ychg = f"'{rise}*pow(max(0,1-(t-{a:.3f})/{fin + 0.2:.2f}),3)'" if rise else "0"
        chains.append(f"[{cur}][{lab}]overlay=x=0:y={ychg}:eval=frame:enable='between(t,{a:.3f},{b:.3f})'[v{k}]")
        cur = f"v{k}"; idx += 1
    # dissolve in from the previous shot's last frame
    if shot.get("trans") == "dissolve" and i > 0:
        prev = seg_path(edl[i - 1])
        last = os.path.join(LAY, f"{sid:03d}_prevlast.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", prev, "-frames:v", "1", "-update", "1", last], check=True)
        dd = shot.get("dissolve", 0.5)
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dd:.3f}", "-i", last]
        chains.append(f"[{idx}:v]format=yuv420p,setsar=1,fps={FPS}[pl];[{cur}]format=yuv420p,trim=0:{dur - dd:.4f},setpts=PTS-STARTPTS[cx];"
                      f"[cur_full]null[ignore]".replace("[cur_full]null[ignore]", ""))
        # simple approach: blend still into the opening of the current shot
        chains[-1] = (f"[{idx}:v]format=yuv420p,setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration={dur:.2f},trim=0:{dur:.4f}[pl];"
                      f"[{cur}]format=yuv420p[cc];[pl][cc]blend=all_expr='A*(1-min(1,T/{dd}))+B*min(1,T/{dd})'[vd]")
        cur = "vd"; idx += 1
    if shot.get("fade_in"):
        chains.append(f"[{cur}]fade=t=in:st=0:d={shot['fade_in']}[fi]"); cur = "fi"
    if shot.get("fade_out"):
        chains.append(f"[{cur}]fade=t=out:st={dur - shot['fade_out']:.3f}:d={shot['fade_out']}[fo]"); cur = "fo"
    chains.append(f"[{cur}]scale=out_range=tv:out_color_matrix=bt709:flags=bicubic,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709,trim=end_frame={nf}[vout]")
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(chains), "-map", "[vout]",
                                                     "-frames:v", str(nf)] + ENC + [out + ".tmp.mp4"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"shot {sid}: {r.stderr[-1500:]}")
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries",
                              "stream=nb_read_packets", "-of", "csv=p=0", out + ".tmp.mp4"], capture_output=True, text=True).stdout.strip() or 0)
    if got != nf:
        raise RuntimeError(f"shot {sid}: frame count {got} != {nf}")
    os.replace(out + ".tmp.mp4", out)
    open(side, "w").write(key)
    return out


if __name__ == "__main__":
    edl = json.load(open(sys.argv[1]))
    os.makedirs(SEG, exist_ok=True); os.makedirs(LAY, exist_ok=True)
    for a in sys.argv[2:]:
        i = int(a)
        try:
            print("rendered", render_shot(edl, i), flush=True)
        except Exception as e:
            print("ERROR", i, str(e)[-800:], flush=True)
