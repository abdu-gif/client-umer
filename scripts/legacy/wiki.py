import sys, json, os, re, time, subprocess, urllib.parse
UA = "GolfDocEditor/1.0 (personal documentary edit)"
API = "https://en.wikipedia.org/w/api.php"
OK = re.compile(r"^(CC BY|CC-BY|CC0|Public domain|PD)", re.I)
BADNAME = re.compile(r"(logo|icon|flag|signature|map|svg|commons-|wiki|symbol|crest|seal|emblem|locator|edit-)", re.I)
def curl(url):
    for i in range(3):
        r = subprocess.run(["curl","-sfL","--max-time","180","-A",UA,url],capture_output=True)
        if r.returncode == 0: return r.stdout
        time.sleep(5)
    raise RuntimeError("curl failed")
def api(**p): return json.loads(curl(API + "?" + urllib.parse.urlencode({**p, "format": "json"})))
out_dir, spec = sys.argv[1], json.load(open(sys.argv[2]))
os.makedirs(out_dir, exist_ok=True)
mf = os.path.join(out_dir, "manifest.json")
manifest = json.load(open(mf)) if os.path.exists(mf) else []
have = {m["title"] for m in manifest}
for key, (articles, n) in spec.items():
    got = sum(1 for m in manifest if m["key"] == key)
    for art in articles:
        if got >= n: break
        try:
            files = [i["title"] for i in api(action="query", titles=art, prop="images", imlimit=100, redirects=1)["query"]["pages"].popitem()[1].get("images", [])]
        except Exception as e: print("ERR", key, art, e, flush=True); continue
        files = [f for f in files if re.search(r"\.(jpe?g|png)$", f, re.I) and not BADNAME.search(f) and f not in have]
        for i in range(0, len(files), 40):
            if got >= n: break
            info = api(action="query", titles="|".join(files[i:i+40]), prop="imageinfo", iiprop="url|size|extmetadata|mime", iiurlwidth=2560)["query"]["pages"]
            for p in info.values():
                if got >= n: break
                ii = (p.get("imageinfo") or [None])[0]
                if not ii: continue
                md = ii.get("extmetadata", {}); lic = md.get("LicenseShortName", {}).get("value", "")
                if not OK.match(lic) or ii["width"] < 1000 or ii["height"] < 600: continue
                fn = f"{key}_{got+1:02d}." + ("png" if ii["mime"] == "image/png" else "jpg")
                try: data = curl(ii.get("thumburl") or ii["url"])
                except Exception: continue
                open(os.path.join(out_dir, fn), "wb").write(data)
                manifest.append({"file": fn, "key": key, "article": art, "title": p["title"], "license": lic,
                    "artist": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()[:120],
                    "desc": re.sub("<[^>]+>", "", md.get("ImageDescription", {}).get("value", "")).strip()[:200],
                    "source": ii["descriptionurl"], "w": ii["width"], "h": ii["height"]})
                have.add(p["title"]); got += 1
                time.sleep(0.4)
    print(key, got, flush=True)
    json.dump(manifest, open(mf, "w"), indent=1)
