import sys, json, os, re, time, subprocess, urllib.parse
UA = {"User-Agent": "GolfDocEditor/1.0 (personal documentary edit; python urllib)"}
API = "https://commons.wikimedia.org/w/api.php"
OK = re.compile(r"^(CC BY|CC-BY|CC0|Public domain|PD|Attribution)", re.I)
def get(params):
    q = urllib.parse.urlencode({**params, "format": "json"})
    return json.loads(curl(API + "?" + q))
def curl(url):
    for i in range(3):
        r = subprocess.run(["curl","-sfL","--max-time","120","-A",UA["User-Agent"],url],capture_output=True)
        if r.returncode == 0: return r.stdout
        time.sleep(3)
    raise RuntimeError("curl failed %s" % url)
out_dir, spec = sys.argv[1], json.load(open(sys.argv[2]))
os.makedirs(out_dir, exist_ok=True)
manifest = []
for key, (query, n) in spec.items():
    try:
      r = get({"action": "query", "generator": "search", "gsrsearch": query + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 30,
             "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 2400})
    except Exception as e:
      print("ERR", key, e); continue
    pages = sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    got = 0
    for p in pages:
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        if not OK.match(lic) or ii["width"] < 1100 or ii["mime"] not in ("image/jpeg", "image/png"): continue
        url = ii.get("thumburl") or ii["url"]
        fn = f"{key}_{got+1:02d}." + ("png" if ii["mime"] == "image/png" else "jpg")
        try:
            data = curl(url)
        except Exception as e:
            print("ERR", key, e); continue
        open(os.path.join(out_dir, fn), "wb").write(data)
        artist = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()
        manifest.append({"file": fn, "key": key, "title": p["title"], "license": lic, "artist": artist,
                         "source": ii["descriptionurl"], "w": ii["width"], "h": ii["height"]})
        got += 1; time.sleep(0.5)
        if got >= n: break
    print(key, got, flush=True)
json.dump(manifest, open(os.path.join(out_dir, "manifest.json"), "w"), indent=1)
