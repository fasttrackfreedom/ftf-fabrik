import json, os, subprocess, sys, urllib.request, urllib.parse, time
B = os.path.expanduser("~/ftf-yt/v1")
os.makedirs(B + "/audio", exist_ok=True)
os.makedirs(B + "/img", exist_ok=True)
S = json.load(open(B + "/script.json"))
V = os.path.expanduser("~/ftf-yt/voices/de_DE-thorsten-high.onnx")
UA = {"User-Agent": "FactsVideoBot/1.0"}
credits = []


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


for s in S["segments"]:
    wav = f"{B}/audio/{s['id']}.wav"
    if not os.path.exists(wav):
        subprocess.run([sys.executable, "-m", "piper", "-m", V, "-f", wav, "--length-scale", "0.95",
                        "--sentence-silence", "0.25"], input=s["text"].encode(), check=True, capture_output=True)
    n = 0
    for q in s["q"]:
        base = {"q": q, "license_type": "commercial,modification", "page_size": 10, "mature": "false"}
        res = []
        for extra in ({"aspect_ratio": "wide", "size": "large"}, {}):
            try:
                res = json.loads(get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode({**base, **extra})))["results"]
            except Exception as e:
                print("api", q, e)
            if len(res) >= 3:
                break
        k = 0
        for r in res:
            if k >= 3:
                break
            try:
                data = get(r["url"])
                if len(data) < 40000:
                    continue
                fn = f"{B}/img/{s['id']}_{n:02d}.jpg"
                open(fn, "wb").write(data)
                credits.append({"file": os.path.basename(fn), "title": r.get("title"), "creator": r.get("creator"),
                                "license": r.get("license"), "license_version": r.get("license_version"),
                                "url": r.get("foreign_landing_url")})
                n += 1
                k += 1
            except Exception as e:
                print("img", e)
        time.sleep(1)
    print(s["id"], "imgs", n, flush=True)
json.dump(credits, open(B + "/credits.json", "w"), ensure_ascii=False, indent=1)
print("FERTIG")
