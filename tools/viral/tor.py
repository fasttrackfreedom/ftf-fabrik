"""Viral Tor: prüft ein Reel Skript gegen das Regelbuch, bevor gerendert wird. python3 tools/viral/tor.py <id> [<id> ...]
Gilt für Skripte mit datum ab 2026-12-29. Exit 1 = nicht produzieren."""
import datetime as dt, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bad = 0
stand = re.search(r"Stand: (\d{4}-\d\d-\d\d)", open(f"{R}/tools/viral/REGELBUCH.md", encoding="utf-8").read())[1]
alter = (dt.date.today() - dt.date.fromisoformat(stand)).days
for i in sys.argv[1:]:
    d = json.load(open(f"{R}/tools/studio/reels/{i}/script.json", encoding="utf-8")); js = open(f"{R}/tools/studio/reels/{i}/shots.js", encoding="utf-8").read(); F = []
    if d.get("datum", "") < "2026-12-29": print(i, "Altbestand, kein Tor"); continue
    if alter > 4: F.append(f"Regelbuch ist {alter} Tage alt, erst Viral Spion laufen lassen")
    v = d.get("viral") or {}; s = d["sentences"]
    if len(s[0].split()) > 12: F.append(f"Satz 1 hat {len(s[0].split())} Wörter, höchstens 10 bis 12")
    if not v.get("muster") or not v.get("vorbild"): F.append("viral.muster und viral.vorbild (Link oder eigenes Reel) fehlen")
    if not v.get("schlagzeile"): F.append("viral.schlagzeile (Text im ersten Bild) fehlt")
    elif v["schlagzeile"] not in js: F.append("schlagzeile steht nicht in shots.js")
    if v.get("stimmung") not in ("spannend", "neugierig", "witzig", "warm"): F.append("viral.stimmung fehlt")
    if not re.match(r"(Folg|Follow)\b", s[-1]): F.append("letzter Satz muss zum Folgen auffordern (Abspann aus ANLEITUNG.md)")
    if re.search(r"\bbio\b|link", " ".join(s) + d["caption"], re.I): F.append("kein Verweis auf Bio oder Link im Reel")
    if not 3 <= len(d["tags"]) <= 5: F.append("3 bis 5 Hashtags")
    if "sfx(" not in js: F.append("kein betontes Geräusch (sfx) in den Szenen")
    print(i, "OK" if not F else F); bad += bool(F)
sys.exit(1 if bad else 0)
