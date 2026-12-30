#!/usr/bin/env python3
"""qa_carried - what a ship carried over from the file it replaces.

A rebuild that keeps a year's scene legitimately keeps some of its card face, so this is a
REPORT and never blocks. It exists because five of the seven years shipped on 29 Dec carried
their step, essence and image cells through the rebuild untouched - 1996, 1998, 2000 and
1971 at 72 of 72 identical to the file they replaced, 2007 at 36 of 72 - and every measure
we had was blind to it: those lines are stale, not copied, so a line list cannot see them.
The only thing that can is the comparison with the file being replaced, which is in git.

Usage: python3 tools/qa_carried.py CYCLE [--lang en] [--against HEAD]
Prints, per field, how many cells are identical to the same field in the replaced file, and
names the version it compared against, because "72/72 identical to v560" is a sentence a
reader can act on and "essence 1" is not. Always exits 0.
"""
import json, re, subprocess, sys

FIELDS = (('name', 1), ('image', 1), ('essence', 1), ('step', 1), ('bridge', 1),
          ('traits', 11), ('chals', 7), ('boosts', 3),
          ('life.work', 1), ('life.love', 1), ('life.pressure', 1))


def norm(s):
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', '', (s or '').lower())).strip()


def get(dec, field):
    det = dec.get('detail') or {}
    if field in ('name', 'bridge'):
        return det if False else None
    if field.startswith('life.'):
        v = (det.get('life') or {}).get(field.split('.')[1]) or {}
        return v if isinstance(v, dict) else None
    if field in ('image', 'essence', 'step'):
        v = det.get(field) or {}
        return v if isinstance(v, dict) else None
    return None


def cells(D, field, n):
    out = []
    for dec in sorted([k for k in D if str(k).isdigit()], key=int):
        if field == 'name':
            for g in ('m', 'f'):
                t = (D[dec].get('name') or {}).get(g)
                if isinstance(t, str):
                    out.append((dec, g, t))
        elif field == 'bridge':
            for g in ('m', 'f'):
                t = (D[dec].get('bridge') or {}).get(g)
                if isinstance(t, str):
                    out.append((dec, g, t))
        elif field.startswith('life.') or field in ('image', 'essence', 'step'):
            v = get(D[dec], field)
            if v:
                for g in ('m', 'f'):
                    t = v.get(g)
                    if isinstance(t, str):
                        out.append((dec, g, t))
        else:
            for i, it in enumerate((D[dec].get('detail') or {}).get(field) or []):
                if isinstance(it, dict):
                    for g in ('m', 'f'):
                        t = it.get(g)
                        if isinstance(t, str):
                            out.append(('%s[%d]' % (dec, i), g, t))
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 0
    cycle = argv[1]
    lang = argv[argv.index('--lang') + 1] if '--lang' in argv else 'en'
    rev = argv[argv.index('--against') + 1] if '--against' in argv else 'HEAD'
    path = 'app/content/%s_m%s.json' % (lang, cycle)
    try:
        new = json.load(open(path, encoding='utf-8'))
    except OSError:
        print("carried: %s not in the tree, nothing to compare" % path)
        return 0
    try:
        old_raw = subprocess.check_output(['git', 'show', '%s:%s' % (rev, path)], stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        print("carried: %s is new in this ship, nothing to compare" % path)
        return 0
    old = json.loads(old_raw)
    try:
        sw = subprocess.check_output(['git', 'show', '%s:app/sw.js' % rev], stderr=subprocess.DEVNULL).decode()
        ver = re.search(r"const V='([^']*)'", sw)
        ver = ver.group(1) if ver else rev
    except subprocess.CalledProcessError:
        ver = rev
    print("carried: %s against %s (%s), cells identical to the file it replaces" % (path, rev, ver))
    carried_total = 0
    for field, _n in FIELDS:
        a, b = cells(new, field, _n), cells(old, field, _n)
        bmap = {(d, g): norm(t) for d, g, t in b}
        same = sum(1 for d, g, t in a if bmap.get((d, g)) == norm(t))
        if not a:
            continue
        if same:
            carried_total += same
            print("  %-14s %3d of %d identical" % (field, same, len(a)))
        else:
            print("  %-14s   0 of %d rewritten" % (field, len(a)))
    print("  total carried: %d cells" % carried_total)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
