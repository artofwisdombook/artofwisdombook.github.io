#!/usr/bin/env python3
"""Cross-year duplicates: lines that appear verbatim in more than one birth year.

Every birth year is its own reading. A line that appears in two years is served to two
different readers as if it were theirs. Pair checks cannot see this - her column can be
copied from another year and still differ from his in the same year.

Usage:  python3 tools/qa_crossyear.py [en_m11 ...]   (no args = every en_m*.json)
        python3 tools/qa_crossyear.py --baseline     (one line per year: cell count, dupes)
Exit 1 if the worst file is over 20 duplicated cells.
"""
import json, glob, os, sys
from collections import Counter

def cells(path):
    D = json.load(open(path))
    out = []
    for dk in D:
        if not str(dk).isdigit():
            continue
        det = D[dk].get('detail') or {}
        for sec in ('traits', 'chals', 'boosts'):
            for i, it in enumerate(det.get(sec) or []):
                for col in ('m', 'f'):
                    t = it.get(col)
                    if isinstance(t, str) and len(t.strip()) > 12:
                        out.append((dk, sec, i, col, t.strip()))
        for k in ('work', 'love', 'pressure'):
            a = (det.get('life') or {}).get(k) or {}
            for col in ('m', 'f'):
                t = a.get(col)
                if isinstance(t, str) and len(t.strip()) > 12:
                    out.append((dk, 'life.' + k, 0, col, t.strip()))
    return out

def main(argv):
    paths = sorted(glob.glob('app/content/en_m*.json'))
    if any(a.startswith('--') for a in argv[1:]) is False and len(argv) > 1:
        paths = ['app/content/%s.json' % a for a in argv[1:]]
    data = {os.path.basename(p)[:-5]: cells(p) for p in paths}
    baseline = '--baseline' in argv
    worst = 0
    for name, cs in data.items():
        pool = {}
        for other, ocs in data.items():
            if other == name:
                continue
            for dk, sec, i, col, t in ocs:
                pool.setdefault(t, set()).add(other)
        hits = [(dk, sec, i, col, t, pool[t]) for dk, sec, i, col, t in cs if t in pool]
        worst = max(worst, len(hits))
        if baseline:
            print('%-8s cells %4d  shared %3d  %s' % (name, len(cs), len(hits),
                  dict(Counter(y for h in hits for y in h[5]).most_common(3))))
            continue
        print('== %s  cells %d  shared with another year %d  by column %s' %
              (name, len(cs), len(hits), dict(Counter(h[3] for h in hits))))
        for dk, sec, i, col, t, ys in hits[:40]:
            print('   d%-2s %s[%d].%s  %-70s  <- %s' % (dk, sec, i, col, t[:70], ','.join(sorted(ys))))
        if len(hits) > 40:
            print('   ... %d more' % (len(hits) - 40))
    return 1 if (not baseline and worst > 20) else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
