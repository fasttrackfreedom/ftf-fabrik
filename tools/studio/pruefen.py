"""Pruef Agent: laesst nur saubere Reels durch. python3 pruefen.py video.mp4 reel_ordner"""
import json, re, subprocess, sys
V, P = sys.argv[1:3]
ff = lambda *a: subprocess.run(["ffmpeg", "-hide_banner", "-i", V, *a, "-f", "null", "-"], capture_output=True, text=True).stderr
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=codec_type,width,height", "-of", "json", V], capture_output=True, text=True).stdout)
dur = float(pr["format"]["duration"]); soll = json.load(open(f"{P}/audio/timing.json"))["duration"]; F = []
v = [s for s in pr["streams"] if s["codec_type"] == "video"]
if not v or (v[0]["width"], v[0]["height"]) != (1080, 1920): F.append("Format nicht 1080x1920")
if not any(s["codec_type"] == "audio" for s in pr["streams"]): F.append("kein Ton")
if not 15 <= dur <= 88 or abs(dur - soll) > .5: F.append(f"Länge {dur:.1f} s, erwartet {soll:.1f} s")
m = re.search(r"mean_volume: (-?[\d.]+)", ff("-vn", "-af", "volumedetect"))
if not m or not -26 < float(m[1]) < -8: F.append(f"Lautstärke {m and m[1]}")
if "black_start" in ff("-an", "-vf", "blackdetect=d=0.3:pix_th=0.06"): F.append("schwarze Bilder")
if "freeze_start" in ff("-an", "-vf", "freezedetect=n=0.0003:d=1.5"): F.append("Standbild länger als 1,5 s")
if int(pr["format"]["size"]) > 95e6: F.append("Datei zu groß")
print("PRÜFUNG", V, "OK" if not F else F); sys.exit(1 if F else 0)
