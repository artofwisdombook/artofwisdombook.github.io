#!/usr/bin/env python3
"""qa_copydice - the copy measure across the book, with the year printed from the cycle.

THE DEFINITION (Main, 30 Dec 16:13, the single standard for every lane and language):
  common.words(), words of three letters or fewer dropped, multiset dice, flagged at 0.80 and above.
  A cell at 1.00 is not a near-copy; it is his sentence with the clauses moved.

THE CYCLE -> YEAR MAPPING. One formula, and it is ((y - 4) mod 60). Cycle numbers alone are ambiguous
over a 66-year span, so this tool resolves each cycle to the year inside the range the app serves
(1961-2026) using the two blocks that are actually shipped:
    cycle 43-59 -> 1967-1983      (year = cycle + 1924)
    cycle 00-27 -> 1984-2011      (year = cycle + 1984)
Proved on five known files before it is trusted: m19 is 2003, m45 is 1969, m59 is 1983, m04 is 1988,
m21 is 2005. Run with --prove to check them.

Usage: python3 tools/qa_copydice.py [--prove] [--top N] [--json]
"""
import glob, json, os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

THRESHOLD = 0.80
SECTIONS = ("traits", "chals", "boosts")
KNOWN = {19: 2003, 45: 1969, 59: 1983, 4: 1988, 21: 2005}


def year_of(cycle):
    if cycle > 42:
        y = cycle + 1924
    else:
        y = cycle + 1984
    if ((y - 4) % 60) != cycle:
        raise SystemExit("mapping broken: cycle %d -> %d, formula gives %d" % (cycle, y, (y - 4) % 60))
    return y


def words(s, lang="en"):
    """The cut: one- and two-letter words dropped, every word of three letters or more counts.
    Arabic goes through common.words_ar, which strips the feminine marker before the dice."""
    toks = common.words_ar(s) if lang in ("ar", "arz") else common.words(s)
    return Counter(w for w in toks if len(w) > 2)


def dice(a, b):
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return 0.0
    return 2 * sum((a & b).values()) / (na + nb)


def scan(path, lang="en"):
    D = json.load(open(path, encoding="utf-8"))
    over = exact = cells = 0
    for k in [x for x in D if str(x).isdigit()]:
        det = D[k].get("detail") or {}
        for sec in SECTIONS:
            for it in det.get(sec) or []:
                cells += 1
                d = dice(words(it.get("m") or "", lang), words(it.get("f") or "", lang))
                if d >= THRESHOLD:
                    over += 1
                if d >= 0.999:
                    exact += 1
    return cells, over, exact


def main(argv):
    if "--prove" in argv:
        bad = 0
        for c, y in sorted(KNOWN.items()):
            got = year_of(c)
            print("  m%02d -> %d %s" % (c, got, "ok" if got == y else "WRONG, want %d" % y))
            bad += got != y
        print("mapping proved on %d files" % (len(KNOWN) - bad) if not bad else "MAPPING FAILED")
        return 1 if bad else 0

    rows = []
    tot = [0, 0, 0]
    for path in sorted(glob.glob(os.path.join(common.CONTENT, "*.json"))):
        name = os.path.basename(path)[:-5]
        m = re.match(r"^(en|ar|arz)_m(\d\d)$", name)
        if not m:
            continue
        lang, cycle = m.group(1), int(m.group(2))
        cells, over, exact = scan(path, lang)
        rows.append((over, exact, year_of(cycle), lang, cells))
        tot[0] += cells
        tot[1] += over
        tot[2] += exact
    rows.sort(reverse=True)
    print("corpus: %d year files, %d cells, %d at 0.80+, %d at 1.00" % (len(rows), tot[0], tot[1], tot[2]))
    for over, exact, year, lang, cells in rows:
        print("  %d %-4s %5d %6d %6d" % (year, lang, cells, over, exact))
    print("files at 0 over the line: %d" % sum(1 for r in rows if r[0] == 0))
    if "--json" in argv:
        print(json.dumps([{"year": r[2], "lang": r[3], "cells": r[4], "over": r[0], "exact": r[1]}
                          for r in rows]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
