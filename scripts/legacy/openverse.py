import sys, json, os, time, subprocess, urllib.parse
UA = "GolfDocEditor/1.0 (personal documentary edit)"
def curl(url, t=120):
    for i in range(3):
        r = subprocess.run(["curl","-sfL","--max-time",str(t),"-A",UA,url],capture_output=True)
        if r.returncode == 0: return r.stdout
        time.sleep(4)
    raise RuntimeError("curl failed")
out_dir, spec = sys.argv[1], json.load(open(sys.argv[2]))
os.makedirs(out_dir, exist_ok=True)
mf = os.path.join(out_dir, "manifest.json")
manifest = json.load(open(mf)) if os.path.exists(mf) else []
done = {m["key"] for m in manifest}
for key, (query, n) in spec.items():
    if key in done: continue
    q = urllib.parse.urlencode({"q": query, "license_type": "commercial,modification", "page_size": 40, "mature": "false"})
    try: res = json.loads(curl("https://api.openverse.org/v1/images/?" + q))["results"]
    except Exception as e: print("ERR", key, e, flush=True); time.sleep(10); continue
    got = 0
    for r in res:
        w, h = r.get("width") or 0, r.get("height") or 0
        if w < 1200 or h < 700 or r.get("license") in ("nd","by-nd","by-nc","by-nc-sa","by-nc-nd"): continue
        ext = (r.get("filetype") or "jpg").lower()
        if ext not in ("jpg","jpeg","png"): continue
        fn = f"{key}_{got+1:02d}.{ext}"
        try: data = curl(r["url"])
        except Exception as e: continue
        if len(data) < 50000: continue
        open(os.path.join(out_dir, fn), "wb").write(data)
        manifest.append({"file": fn, "key": key, "title": r.get("title"), "license": f'{r.get("license")} {r.get("license_version") or ""}',
                         "creator": r.get("creator"), "source": r.get("foreign_landing_url"), "provider": r.get("source"), "w": w, "h": h})
        got += 1
        if got >= n: break
    print(key, got, len(res), flush=True)
    json.dump(manifest, open(mf, "w"), indent=1)
    time.sleep(2)
