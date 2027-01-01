#!/usr/bin/env python3
"""Naechstes offenes HTML Video: Kanal mit dem kleinsten Vorrat (produziert, aber noch nicht eingeplant) zuerst."""
import glob, json, os
cand, stock = [], {}
for d in sorted(glob.glob('youtube/*/v*/')):
    k = d.split('/')[1]; n = d.rstrip('/').split('/')[-1]
    if os.path.exists(f'youtube/{k}/PAUSE') or not os.path.exists(d + 'script.json') or not os.path.exists(d + 'index.html'):
        continue
    if os.path.exists(d + 'produced.json'):
        continue
    cand.append((k, n))
for k in {c[0] for c in cand}:
    try: Q = json.load(open(f'youtube/{k}/QUEUE.json'))
    except Exception: Q = []
    stock[k] = sum(1 for e in Q if not e.get('done_long'))
cand.sort(key=lambda c: (stock.get(c[0], 0), c[0], c[1]))
print(f'{cand[0][0]}:{cand[0][1]}' if cand else '')
