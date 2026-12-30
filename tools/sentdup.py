#!/usr/bin/env python3
"""sentdup - the same sentence served to both readers.

Splits every cell into sentences and compares his column against hers across
the whole file (any decan, any section, any index). Scope defaults to the
sections that must differ between the two columns: traits, chals, boosts and
the three life sections. step, essence and image are shared by design across
the corpus and are measured only with --scope all.

Identical sentences (Dice 1.00) are the fault and exit non-zero.
0.85 to 0.99 are reported as near-misses and never fail.

Usage: python3 tools/sentdup.py FILE [--scope diff|life|all] [--near 0.85] [--quiet-count]
Every item prints with decan, section, index and the sentence itself.
"""
import json, re, sys
from collections import Counter

# THE LIFE SECTIONS ARE NOT IN THE DIFF SCOPE (30 Dec, Main's 17:20 ruling made general): the shared
# life-cell observation sentence is design, exactly like step, essence and image - 36 decans x 3 life
# cells x 2 columns is the book's own baseline, not a fault. Holding that number in a file keyed by
# sha broke twice on 30 Dec: once when a one-cell repair changed en_m20's sha and voided its recorded
# 108, once when en_m21 was never run at all. A rule in the checker cannot drift; an entry in a file
# can. The life sections are still measured with --scope life, and reported, but they do not block.
SECT = {'diff': ('traits','chals','boosts'),
        'life': ('life.work','life.love','life.pressure'),
        'all':  ('traits','chals','boosts','life.work','life.love','life.pressure',
                 'step','essence','image')}

def sentences(s):
    return [x.strip() for x in re.split(r'(?<=[.!?])\s+', (s or '').strip()) if x.strip()]

_FEMININE = re.compile(r'([\u0621-\u064A])[\u0651]*\u0650(?![\u0621-\u064A])')


def norm(s):
    # keep the feminine kasra (30 Dec): a correctly feminised line must not compare equal to his
    s = _FEMININE.sub(r'\1F', s or '')
    # keep every script (30 Dec): the a-z-only version normalised every Arabic sentence to ''
    # and then compared all of them equal, which read as a perfect score.
    s = re.sub(r'[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]', '', s.lower())
    return re.sub(r'\s+', ' ', re.sub(r'[^\w ]', '', s)).strip()

def words(s):
    return [w for w in norm(s).split() if len(w) > 2]

def dice(a, b):
    A, B = Counter(a), Counter(b)
    na, nb = sum(A.values()), sum(B.values())
    if not na or not nb:
        return 0.0
    return 2 * sum((A & B).values()) / (na + nb)

def cells(D, sections):
    out = []
    for dec in sorted([k for k in D if str(k).isdigit()], key=int):
        d = D[dec].get('detail') or {}
        for sec in sections:
            if sec.startswith('life.'):
                c = (d.get('life') or {}).get(sec.split('.')[1]) or {}
                out.append((dec, sec, '-', c.get('m'), c.get('f')))
            elif sec in ('traits', 'chals', 'boosts'):
                for i, c in enumerate(d.get(sec) or []):
                    if isinstance(c, dict):
                        out.append((dec, sec, str(i), c.get('m'), c.get('f')))
            else:
                c = d.get(sec) or {}
                out.append((dec, sec, '-', c.get('m'), c.get('f')))
    return out

def collect(D, sections):
    his, her = [], []
    for dec, sec, i, m, f in cells(D, sections):
        if isinstance(m, str):
            his += [(dec, sec, i, s, norm(s), words(s)) for s in sentences(m)]
        if isinstance(f, str):
            her += [(dec, sec, i, s, norm(s), words(s)) for s in sentences(f)]
    return his, her

def measure(D, scope='diff', near=0.85):
    """near=None skips the near-miss pass (the gate runs identical-only on shipped years)."""
    sections = SECT[scope]
    his, her = collect(D, sections)
    index = {}
    for h in her:
        for w in h[5]:
            index.setdefault(w, []).append(h)
    identical, nears = [], []
    bynorm = {}
    for g in her:
        bynorm.setdefault(g[4], []).append(g)
    for h in his:
        for g in bynorm.get(h[4], ()):
            identical.append((h, g))
            break
    if near is None:
        return identical, [], len(his), len(her)
    seen = set((h[4], g[4]) for h, g in identical)
    for h in his:
        cand = set()
        for w in set(h[5]):
            cand.update(id(x) for x in index.get(w, ()))
        for g in her:
            if id(g) not in cand or h[4] == g[4]:
                continue
            d = dice(h[5], g[5])
            if d >= near and (h[4], g[4]) not in seen:
                seen.add((h[4], g[4]))
                nears.append((h, g, round(d, 2)))
    nears.sort(key=lambda x: -x[2])
    return identical, nears, len(his), len(her)

def show(items, near=False):
    for it in items:
        h, g = it[0], it[1]
        d = it[2] if near else 1.0
        print("  %-5s his d%-2s %-13s[%s] %s" % ("%.2f" % d, h[0], h[1], h[2], h[3]))
        print("        her d%-2s %-13s[%s] %s" % (g[0], g[1], g[2], g[3]))

def main():
    args = [a for a in sys.argv[1:]]
    path = args[0]
    scope = 'diff'
    near = 0.85
    quiet = '--quiet-count' in args
    if '--scope' in args:
        scope = args[args.index('--scope') + 1]
    if '--near' in args:
        near = float(args[args.index('--near') + 1])
    D = json.load(open(path, encoding='utf-8'))
    identical, nears, nh, nf = measure(D, scope, near)
    print("%s  scope=%s  his sentences %d, her sentences %d" % (path, scope, nh, nf))
    print("IDENTICAL (blocking): %d" % len(identical))
    if not quiet:
        show(identical)
    print("NEAR %.2f-0.99 (reported): %d" % (near, len(nears)))
    if not quiet:
        show(nears, near=True)
    sys.exit(1 if identical else 0)

if __name__ == '__main__':
    main()
