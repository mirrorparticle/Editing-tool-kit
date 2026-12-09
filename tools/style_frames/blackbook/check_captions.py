#!/usr/bin/env python3
"""check_captions.py - every caption stays on screen long enough to read: words / 2.5 + 0.8 s (house rule)."""
import json, os
d = os.path.dirname(os.path.abspath(__file__))
tl = json.load(open(os.path.join(d, 'timeline.json'))); tx = json.load(open(os.path.join(d, 'captions.local.json')))
bad = 0
for s, v in tl.items():
    if s.startswith('_'): continue
    for c in v['cues']:
        if not c.get('cap'): continue
        n = len(tx[s][c['id']].replace('/', ' ').split()); need = n / 2.5 + 0.8; have = c['t1'] - c['t0']
        print(f"{s} {c['id']}: {n:2d} words, needs {need:4.1f} s, has {have:4.1f} s {'OK' if have >= need - 1e-6 else 'TOO SHORT'}"); bad += have < need - 1e-6
print('too short:', bad)
