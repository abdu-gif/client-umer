import json, sys, subprocess, os, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
edl_p = sys.argv[1]; workers = int(sys.argv[2]) if len(sys.argv) > 2 else 3
edl = json.load(open(edl_p))
import render
here = os.path.dirname(os.path.abspath(__file__))
todo = [i for i, s in enumerate(edl) if not (os.path.exists(render.seg_path(s)) and s.get("trans") != "dissolve")]
first = [i for i in todo if edl[i].get("trans") != "dissolve"]; last = [i for i in todo if edl[i].get("trans") == "dissolve"]
for i in last:
    p = render.seg_path(edl[i])
    if os.path.exists(p): os.remove(p)
print(f"{len(todo)} to render ({len(last)} dissolves last)", flush=True)
t0 = time.time(); done = [0]
def job(i):
    r = subprocess.run([sys.executable, "-I", os.path.join(here, "render.py"), edl_p, str(i)], capture_output=True, text=True)
    done[0] += 1
    print(f"[{done[0]}/{len(todo)} {time.time()-t0:.0f}s] {r.stdout.strip()} {r.stderr.strip()[-300:]}", flush=True)
for batch in (first, last):
    with ThreadPoolExecutor(workers) as ex: list(ex.map(job, batch))
print("ALLDONE", flush=True)
