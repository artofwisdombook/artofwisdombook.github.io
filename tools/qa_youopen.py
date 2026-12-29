#!/usr/bin/env python3
"""You-opening rate per column, on all 756 detail lines (traits + chals + boosts).

Main's definition, 29 Dec: the all-detail count, not the trait-only count, which runs
about 25 points high and would pass a column that says nothing to the reader.

A line is addressed when its first word is You or Your. Report both columns and the gap;
a gap of 20 points or more means one column is addressed far less than the other.

usage: python3 tools/qa_youopen.py [app/content/en_m00.json ...]   (default: every year)
"""
import json, glob, re, os, sys

RE = re.compile(r'^(you|your)\b', re.I)


def rate(data, col):
    n = y = 0
    for d in (data.values() if isinstance(data, dict) else data):
        det = d.get('detail') or {}
        for sec in ('traits', 'chals', 'boosts'):
            for it in (det.get(sec) or []):
                if not isinstance(it, dict):
                    continue
                s = it.get(col) or ''
                s = ' '.join(s) if isinstance(s, list) else s
                if not s.strip():
                    continue
                n += 1
                if RE.match(s.strip()):
                    y += 1
    return y, n, (100.0 * y / n if n else 0.0)


paths = sys.argv[1:] or sorted(glob.glob('app/content/en_m*.json'))
rows = []
for p in paths:
    m = re.search(r'_m(\d\d)\.json$', os.path.basename(p))
    if not m:
        continue
    cyc = m.group(1)
    data = json.load(open(p, encoding='utf-8'))
    ym, yn, mr = rate(data, 'm')
    yf, fn, fr = rate(data, 'f')
    rows.append((cyc, mr, fr, fr - mr))
print('file   his %   hers %   gap')
for cyc, mr, fr, gap in rows:
    flag = ''
    if fr < 15:
        flag = '  <-- her column nearly silent'
    elif abs(gap) >= 20:
        flag = '  <-- 20+ point gap'
    print('%s  %5.1f   %5.1f   %+5.1f%s' % (cyc, mr, fr, gap, flag))
if rows:
    print('mean his %.1f  mean hers %.1f  over %d files'
          % (sum(r[1] for r in rows) / len(rows), sum(r[2] for r in rows) / len(rows), len(rows)))
