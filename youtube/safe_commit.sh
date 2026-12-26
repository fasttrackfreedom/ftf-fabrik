#!/bin/bash
# Sicherer Commit fertiger Videos: bei Konflikten neu auf main aufsetzen und die Warteschlange neu eintragen.
# youtube/safe_commit.sh <slug> <vNN> "<Nachricht>"   (QUEUE wird hier eingetragen, nicht im Produzenten)
set -u; S=$1; V=$2; MSG=$3; T=$(mktemp -d)
mkdir -p $T/site $T/src
cp -r site/yt/$S/$V $T/site/ 2>/dev/null; cp site/yt/$S/$V.thumb.jpg $T/ 2>/dev/null
cp youtube/$S/$V/produced.json youtube/$S/$V/metadaten.json $T/src/ 2>/dev/null
git config user.name "FTF Fabrik"; git config user.email "fabrik@users.noreply.github.com"
for i in 1 2 3 4 5 6; do
  git fetch -q origin main && git reset -q --hard origin/main
  mkdir -p site/yt/$S youtube/$S/$V; rm -rf site/yt/$S/$V; cp -r $T/site/$V site/yt/$S/
  [ -f $T/$V.thumb.jpg ] && cp $T/$V.thumb.jpg site/yt/$S/
  cp $T/src/* youtube/$S/$V/ 2>/dev/null
  [ "${SKIP_QUEUE:-0}" = "1" ] || python3 youtube/queue_add.py . $S $V
  git add -A site/yt/$S youtube/$S
  git commit -qm "$MSG" || { echo "nichts zu committen"; exit 0; }
  git push -q origin HEAD:main && { echo "gepusht"; exit 0; }
  sleep $((i*7))
done
echo "PUSH FEHLGESCHLAGEN"; exit 1
