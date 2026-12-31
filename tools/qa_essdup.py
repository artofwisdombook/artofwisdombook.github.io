#!/usr/bin/env python3
"""essdup - an essence that repeats one of the first three traits of the same column.

The reader meets the essence under the name and then again as the opening line of the
strengths card. The copy dice compares his column against hers, so a repeat inside one
column was invisible to it. This measures essence against traits[0], [1] and [2] in the
same column, at the corpus measure: content words only, three letters or fewer dropped,
multiset dice, flag at 0.80 and above.

Usage: python3 tools/qa_essdup.py FILE [--near 0.80]
Exit 0 clean, 1 if any column carries a flagged pair.
"""
import json, sys
from collections import Counter


def _norm(s):
    return [w for w in ''.join(ch if (ch.isalnum() or ch.isspace()) else ' ' for ch in (s or '').lower()).split()
            if len(w) > 3]


def dice(a, b):
    A, B = Counter(_norm(a)), Counter(_norm(b))
    na, nb = sum(A.values()), sum(B.values())
    if not na or not nb:
        return 0.0
    return 2 * sum((A & B).values()) / (na + nb)


def measure(data, flag=0.80):
    """Return [(decan, column, trait_index, score, essence, trait)] at or above flag."""
    out = []
    for dec in sorted([k for k in data if str(k).isdigit()], key=int):
        det = data[dec].get('detail') or {}
        ess = det.get('essence') or {}
        traits = det.get('traits') or []
        for col in ('m', 'f'):
            e = ess.get(col) or ''
            for i in range(min(3, len(traits))):
                t = (traits[i] or {}).get(col) or ''
                v = dice(e, t)
                if v >= flag:
                    out.append((dec, col, i, v, e, t))
    return out


def main():
    flag = 0.80
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    for i, a in enumerate(sys.argv[1:]):
        if a == '--near':
            flag = float(sys.argv[i + 2])
    if not args:
        print(__doc__)
        return 2
    path = args[0]
    data = json.load(open(path, encoding='utf-8'))
    hits = measure(data, flag)
    print("%s  essence vs traits 0-2, same column, flag %.2f: %d" % (path, flag, len(hits)))
    for dec, col, i, v, e, t in hits:
        print("  %.2f  d%s %s  essence: %s" % (v, dec, col, e))
        print("        t%d: %s" % (i, t))
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main())
