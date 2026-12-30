#!/usr/bin/env python3
"""qa_column - is the second column written at all? Two numbers, always together.

Whole-cell identity alone cannot tell "a list column printed twice" from "no column at all":
a cell whose sentences are all hers but whose last clause differs is not identical as a cell
and is entirely hers as text. 1983 measures 756 whole cells and 977 identical sentences at
the same slot, and 221 of those sentences are in the LIFE cells, which are 0 identical as
cells. So this prints both, per section, for every year:

  cells  his cell and her cell at the same decan, section and index are the same text
  sents  sentences that appear in both cells at that same slot, counted once each

Usage: python3 tools/qa_column.py [FILE ...]   (default: every served en year)
Both numbers per section, then the decans touched. Never blocks; this is a report.
"""
import glob, json, os, re, sys
from collections import Counter

SECT = (('traits', 11), ('chals', 7), ('boosts', 3))
LIFE = ('work', 'love', 'pressure')


def sents(s):
    return [re.sub(r'\s+', ' ', x).strip() for x in re.split(r'(?<=[.!?])\s+', (s or '').strip()) if x.strip()]


def norm(s):
    # keep every script: an Arabic cell used to normalise to '' and compare equal to every other
    # Arabic cell, which read as 864 identical cells in every ar and arz year (30 Dec).
    return re.sub(r'\s+', ' ', re.sub(r'[^\w ]', '', (s or '').lower())).strip()


def measure(D):
    cells = Counter(); sents_same = Counter(); decs = []
    for dec in sorted([k for k in D if str(k).isdigit()], key=int):
        det = D[dec].get('detail') or {}
        slots = []
        for sec, n in SECT:
            for it in (det.get(sec) or [])[:n]:
                if isinstance(it, dict) and isinstance(it.get('m'), str) and isinstance(it.get('f'), str):
                    slots.append((sec, it['m'], it['f']))
        for s in LIFE:
            v = (det.get('life') or {}).get(s) or {}
            if isinstance(v.get('m'), str) and isinstance(v.get('f'), str):
                slots.append(('life', v['m'], v['f']))
        touched = False
        for sec, m, f in slots:
            if norm(m) == norm(f):
                cells[sec] += 1
                touched = True
            hm = Counter(norm(x) for x in sents(m))
            hf = Counter(norm(x) for x in sents(f))
            n = sum((hm & hf).values())
            if n:
                sents_same[sec] += n
                touched = True
        if touched:
            decs.append(int(dec))
    return cells, sents_same, decs


def main(argv):
    paths = [a for a in argv[1:] if not a.startswith('-')]
    if not paths:
        paths = sorted(glob.glob(os.path.join('app', 'content', 'en_m*.json')))
    print("%-8s %-28s %-34s %s" % ("year", "cells identical by section", "identical sentences by section", "decans"))
    rows = []
    for p in paths:
        try:
            D = json.load(open(p, encoding='utf-8'))
        except (OSError, json.JSONDecodeError):
            continue
        if len([k for k in D if str(k).isdigit()]) != 36:
            continue
        cells, ss, decs = measure(D)
        name = os.path.basename(p)[:-5]
        rows.append((sum(cells.values()), sum(ss.values()), name, cells, ss, decs))
    rows.sort(reverse=True)
    for c, s, name, cells, ss, decs in rows:
        cs = " ".join("%s %d" % (k, cells[k]) for k in ('traits', 'chals', 'boosts', 'life') if cells[k])
        sstr = " ".join("%s %d" % (k, ss[k]) for k in ('traits', 'chals', 'boosts', 'life') if ss[k])
        print("%-8s %-28s %-34s %d of 36" % (name, cs or "-", sstr or "-", len(decs)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
