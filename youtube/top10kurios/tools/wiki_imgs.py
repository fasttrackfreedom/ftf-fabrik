# Holt Bilder aus Wikipedia-Artikeln (ohne Suchindex) fuer Segmente mit zu wenig Bildern
import json, os, re, sys, time, glob, subprocess, urllib.request, urllib.parse
B = os.path.expanduser(sys.argv[1]); T = json.load(open(B + "/wiki_titles.json"))
UA = {"User-Agent": "Top10KuriosBot/1.0 (https://fasttrackfreedom.de)"}
def api(params, host="en.wikipedia.org"):
    u = f"https://{host}/w/api.php?" + urllib.parse.urlencode(dict(params, format="json"))
    for i in range(4):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())
        except Exception as e:
            print("api", e); time.sleep(5 * (i + 1))
    return {}
cf = B + "/credits.json"; credits = json.load(open(cf)) if os.path.exists(cf) else []
skip = re.compile(r"logo|map|flag|icon|symbol|coat|signature|locator|\.svg|\.gif|\.tif", re.I)
for seg, titles in T.items():
    have = len(glob.glob(f"{B}/small/{seg}_*.jpg"))
    if have >= 4: continue
    files = []
    for t in titles:
        d = api({"action": "query", "titles": t, "prop": "images", "imlimit": 50, "redirects": 1})
        for p in d.get("query", {}).get("pages", {}).values():
            files += [i["title"] for i in p.get("images", []) if not skip.search(i["title"])]
        time.sleep(1)
    k = have
    for i in range(0, len(files), 20):
        if k >= 6: break
        d = api({"action": "query", "titles": "|".join(files[i:i+20]), "prop": "imageinfo",
                 "iiprop": "url|extmetadata|size", "iiurlwidth": 1280})
        for p in d.get("query", {}).get("pages", {}).values():
            if k >= 6: break
            ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
            lic = m.get("LicenseShortName", {}).get("value") or ""
            if not re.search(r"CC0|Public domain|CC BY", lic, re.I) or re.search(r"NC|ND", lic): continue
            if ii.get("width", 0) < 900 or ii.get("width", 0) < ii.get("height", 1) * 0.9: continue
            fn = f"{seg}_{k:02d}.jpg"
            try:
                data = urllib.request.urlopen(urllib.request.Request(ii["thumburl"], headers=UA), timeout=60).read()
            except Exception as e:
                print("dl", e); time.sleep(3); continue
            open(f"{B}/img/{fn}", "wb").write(data)
            subprocess.run(["sips", "-s", "format", "jpeg", "-Z", "2400", f"{B}/img/{fn}", "--out", f"{B}/small/{fn}"], capture_output=True)
            artist = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value") or "unbekannt").strip()[:60]
            credits.append({"file": fn, "creator": artist, "license": lic, "license_version": "",
                            "foreign_landing_url": ii.get("descriptionurl"), "source": "wikimedia"})
            k += 1; time.sleep(1.5)
    print(seg, "bilder", k, flush=True)
json.dump(credits, open(cf, "w"), ensure_ascii=False, indent=1)
subprocess.run(["rm", "-f", "paket.zip"], cwd=B)
subprocess.run(["zip", "-qr", "paket.zip", "audio", "small", "timing.json", "credits.json"], cwd=B)
print("WIKI FERTIG")
