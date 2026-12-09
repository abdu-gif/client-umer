import sys, json, wave, numpy as np
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
w = wave.open(src); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=6)
res = []; CH = 16000*240
off = 0
while off < len(a):
    # cut at a quiet spot near the chunk end
    end = min(len(a), off + CH)
    if end < len(a):
        win = a[end-16000*5:end]; e = np.convolve(np.abs(win), np.ones(800)/800, 'same')
        end = end-16000*5 + int(np.argmin(e))
    segs, _ = m.transcribe(a[off:end], word_timestamps=True, language="en")
    t0 = off/16000
    for s in segs:
        res.append({"start": s.start+t0, "end": s.end+t0, "text": s.text.strip(), "words": [[x.start+t0, x.end+t0, x.word] for x in s.words]})
        print(f"{s.start+t0:7.2f} {s.text.strip()[:70]}", flush=True)
    off = end
json.dump(res, open(out, "w"), indent=1)
print("DONE")
