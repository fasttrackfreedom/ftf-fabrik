import json, sys, os
D = sys.argv[1]; S = json.load(open(f"{D}/script.json")); T = json.load(open(f"{D}/timing.json"))
P = json.load(open(f"{D}/pick.json")); C = {c["file"][:-4]: c for c in json.load(open(f"{D}/credits.json"))}
plan = json.load(open(f"{D}/shorts_plan.json"))
t = 0; ch = []
for s in S["segments"]:
    name = {"intro": "Intro", "outro": "Fazit"}.get(s["id"], f"Platz {s.get('label')}: {s.get('name','')}")
    ch.append(f"{int(t//60)}:{int(t%60):02d} {name}")
    t += sum(x["dur"] + 0.18 for x in T[s["id"]]) + 0.5
used = sorted({i for v in P.values() for i in v})
cred = []
for u in used:
    c = C.get(u)
    if c:
        lic=(c.get('license') or '').strip(); lv=(c.get('license_version') or '').strip()
        if lic and not lic.upper().startswith(('CC','PUBLIC','GEMEIN')): lic='CC '+lic.upper()
        lic=(lic+' '+lv).strip()
        cred.append(f"{(c.get('creator') or 'unbekannt').strip()[:40]} ({lic}) {c.get('url') or c.get('foreign_landing_url') or ''}".strip())
intro = S["segments"][0]["text"].split(". ")
hook = ". ".join(intro[:2]) + "."
desc = f"""{hook}

Dieser Kanal läuft zu 100 % automatisch. Jedes Video wird von KI Agenten recherchiert, gesprochen, geschnitten und hochgeladen. Du willst genauso einen Kanal? Hier startest du: https://fasttrackfreedom.de

Kapitel
{chr(10).join(ch)}

{S.get("hashtags", "#fakten #top10 #wissen")}

Bildnachweise (vollständige Liste: CREDITS_URL)
{chr(10).join(cred)}
"""
sdesc = f"Ausschnitt aus: {S['title']}. Das ganze Video findest du auf dem Kanal.\n\nDieser Kanal läuft zu 100 % automatisch. Du willst genauso einen Kanal? https://fasttrackfreedom.de\n\n#shorts " + S.get("hashtags", "#fakten #wissen")
VN = os.path.basename(os.path.abspath(D))
CRED_NAME = os.environ.get("YT_CRED_NAME", VN)
desc = desc.replace("CREDITS_URL", f"https://claudeweg.vercel.app/yt/credits/{CRED_NAME}.txt")
if len(desc) > 4900: desc = desc[:4900].rsplit("\n", 1)[0]
open(f"{D}/credits.txt", "w").write(f"Bildnachweise: {S['title']}\n\n" + "\n".join(cred) + "\n")
json.dump({"title": S["title"], "description": desc, "seconds": round(t),
           "shorts": [{"file": f"short{i}.mp4", "title": p["title"] + " #shorts", "description": sdesc} for i, p in enumerate(plan["picks"], 1)]},
          open(f"{D}/metadaten.json", "w"), ensure_ascii=False, indent=1)
print(round(t), len(desc))
