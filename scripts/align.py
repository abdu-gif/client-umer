import json, re, sys, difflib
tr = json.load(open(sys.argv[1])); script = open(sys.argv[2], encoding="utf-8").read()
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
tw = [(w[0], w[1], norm(w[2])) for s in tr for w in s["words"] if norm(w[2])]
paras = [p.strip() for p in script.split("\n") if p.strip()]
sents = []
for pi, p in enumerate(paras, 1):
    for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"'])", p):
        if s.strip(): sents.append((pi, s.strip()))
sw, owner = [], []
for i, (_, s) in enumerate(sents):
    for w in re.split(r"[\s\-]+", s):
        n = norm(w)
        if n: sw.append(n); owner.append(i)
m = difflib.SequenceMatcher(None, sw, [t[2] for t in tw], autojunk=False)
map_ = {}
for a, b, size in m.get_matching_blocks():
    for k in range(size): map_[a + k] = b + k
out = []
for i, (pi, s) in enumerate(sents):
    idx = [j for j, o in enumerate(owner) if o == i]
    hits = [map_[j] for j in idx if j in map_]
    if hits:
        st, en = tw[min(hits)][0], tw[max(hits)][1]
    else:
        st = en = None
    out.append({"i": i, "p": pi, "start": st, "end": en, "text": s, "cov": round(len(hits) / max(1, len(idx)), 2)})
# fill gaps by interpolation
for i, o in enumerate(out):
    if o["start"] is None:
        prev = next((out[k]["end"] for k in range(i - 1, -1, -1) if out[k]["end"]), 0)
        nxt = next((out[k]["start"] for k in range(i + 1, len(out)) if out[k]["start"]), prev + 3)
        o["start"], o["end"] = prev + 0.1, nxt - 0.1
json.dump({"sentences": out, "words": tw}, open(sys.argv[3], "w"), indent=0)
low = [o for o in out if o["cov"] < 0.6]
print(len(out), "sentences; low coverage:", len(low)); [print(o["i"], o["cov"], o["text"][:60]) for o in low]
print("last end", out[-1]["end"])
