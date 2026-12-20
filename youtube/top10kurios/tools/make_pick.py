import json, os, sys, glob
D = sys.argv[1]; S = json.load(open(f"{D}/script.json"))
bad = set(json.load(open(f"{D}/bad.json"))) if os.path.exists(f"{D}/bad.json") else set()
allimg = sorted(os.path.basename(p)[:-4] for p in glob.glob(f"{D}/small/*.jpg") if os.path.basename(p)[:-4] not in bad)
pick = {}
for s in S["segments"]:
    own = [i for i in allimg if i.startswith(s["id"] + "_")][:5]
    if not own:  # Ersatz: Bilder aus Intro oder Nachbarsegment
        own = [i for i in allimg if i.startswith("intro_")][:3] or allimg[:3]
    pick[s["id"]] = own
json.dump(pick, open(f"{D}/pick.json", "w"), indent=1)
print({k: len(v) for k, v in pick.items()})
