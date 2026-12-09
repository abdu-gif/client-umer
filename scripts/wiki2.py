import sys, json, os, re, time, subprocess, urllib.parse
UA = "GolfDocEditor/1.0 (personal documentary edit)"
OK = re.compile(r"^(CC BY|CC-BY|CC0|Public domain|PD)", re.I)
BAD = re.compile(r"(logo|icon|flag|signature|map|svg|mugshot|arrest|tussaud|wax|scarecrow|signed|collage|obama|trump|president|biden|bush|clinton|white.?house|fan_|with_a_fan|medal|cartoon|poster|stamp|statue|figure|caricature|_pdf|\.pdf|\.tif|\.gif|\.webm|\.ogv)", re.I)
def curl(url):
    for i in range(5):
        r = subprocess.run(["curl","-sfL","--connect-timeout","20","--max-time","90","-A",UA,url],capture_output=True)
        if r.returncode == 0: return r.stdout
        time.sleep(12 * (i + 1))
    raise RuntimeError("curl failed")
def prefix(q, n=60):
    u = "https://api.wikimedia.org/core/v1/commons/search/title?" + urllib.parse.urlencode({"q": "File:" + q, "limit": n})
    return ["File:" + p["key"][5:].replace("_", " ") for p in json.loads(curl(u))["pages"]]
def info(titles):
    u = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({"action":"query","titles":"|".join(titles),"prop":"imageinfo",
         "iiprop":"url|size|extmetadata|mime","iiurlwidth":3840,"format":"json"})
    return json.loads(curl(u))["query"]["pages"].values()
out_dir, spec = sys.argv[1], json.load(open(sys.argv[2]))
os.makedirs(out_dir, exist_ok=True)
mf = os.path.join(out_dir, "manifest.json")
manifest = json.load(open(mf)) if os.path.exists(mf) else []
have = {m["title"] for m in manifest}
for key, (queries, n) in spec.items():
    got = sum(1 for m in manifest if m["key"] == key)
    for q in queries:
        if got >= n: break
        try: files = [f for f in prefix(q) if not BAD.search(f) and f not in have and re.search(r"\.(jpe?g|png)$", f, re.I)]
        except Exception as e: print("ERR", key, q, e, flush=True); continue
        perq = 0
        for i in range(0, len(files), 40):
            if got >= n or perq >= 4: break
            for p in info(files[i:i+40]):
                if got >= n or perq >= 4: break
                ii = (p.get("imageinfo") or [None])[0]
                if not ii: continue
                md = ii.get("extmetadata", {}); lic = md.get("LicenseShortName", {}).get("value", "")
                if not OK.match(lic) or ii["width"] < 1400 or ii["height"] < 900: continue
                fn = f"{key}_{got+1:02d}." + ("png" if ii["mime"] == "image/png" else "jpg")
                try: data = curl(ii.get("thumburl") or ii["url"])
                except Exception: continue
                open(os.path.join(out_dir, fn), "wb").write(data)
                manifest.append({"file": fn, "key": key, "title": p["title"], "license": lic,
                    "artist": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()[:120],
                    "desc": re.sub("<[^>]+>", "", md.get("ImageDescription", {}).get("value", "")).strip()[:200],
                    "source": ii["descriptionurl"], "w": ii["width"], "h": ii["height"]})
                have.add(p["title"]); got += 1; perq += 1; print('  ', fn, flush=True)
                time.sleep(0.3)
    print(key, got, flush=True)
    json.dump(manifest, open(mf, "w"), indent=1)
