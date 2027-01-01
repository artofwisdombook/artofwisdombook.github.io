# -*- coding: utf-8 -*-
"""The worst single decan: the most times one three-word frame appears inside ONE decan of her column.

REPORTING ONLY. The column-level frame count says how many decans share a run; that number maps to a
lane's work, not to a reader. This one maps to a reader: a person reads one decan, and five of eleven
challenges opening the same way is something they hear without being told to look for it. It would have
surfaced en_m06's chals weeks ago (5x 'and you will' in decan 5, of 7 cells).

Two numbers per register, because they answer different questions:
  per section  the most times one run repeats inside one decan's traits, chals or boosts (her column).
               THIS is the flagged number, at 3 or over.
  any slot     the same count with every section of that decan pooled. It is printed because it is the
               literal reading of "any slot", but it flags 125 of 144 registers and is dominated by
               ordinary phrases ("the one who", "in your head"), so it is not the flag.

Usage: python3 tools/qa_decanframe.py [--all]
"""
import glob
import json
import os
import sys
import collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa_skel

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "content")
SECTIONS = ("traits", "chals", "boosts")
FLAG = 3


def one_register(D):
    best = (0, None, None, None, 0)
    pooled = (0, None, None)
    for key in [k for k in D if str(k).isdigit()]:
        dec = D[key]
        allcnt = collections.Counter()
        for sec in SECTIONS:
            lines = [l for l in qa_skel.SECTIONS[sec](dec, "f") if l]
            cnt = collections.Counter()
            for line in lines:
                for run in qa_skel.skel(line, 3):
                    cnt[run] += 1
                    allcnt[run] += 1
            if cnt:
                run, n = max(cnt.items(), key=lambda x: (x[1], x[0]))
                if n > best[0]:
                    best = (n, key, sec, run, len(lines))
        if allcnt:
            run, n = max(allcnt.items(), key=lambda x: (x[1], x[0]))
            if n > pooled[0]:
                pooled = (n, key, run)
    return {"n": best[0], "dec": best[1], "sec": best[2], "run": best[3], "cells": best[4],
            "pooled_n": pooled[0], "pooled_dec": pooled[1], "pooled_run": pooled[2]}


def survey():
    rows = []
    for p in sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json"))):
        name = os.path.basename(p)[:-5]
        r = one_register(json.load(open(p, encoding="utf-8")))
        r["name"] = name
        rows.append(r)
    rows.sort(key=lambda r: (-r["n"], -r["pooled_n"], r["name"]))
    return rows


def main():
    rows = survey()
    over = [r for r in rows if r["n"] >= FLAG]
    print("worst single decan (reporting only): most repeats of one three-word frame inside one decan of her "
          "column - %d of %d register(s) at %d or over, worst %d"
          % (len(over), len(rows), FLAG, rows[0]["n"] if rows else 0))
    shown = rows if "--all" in sys.argv else over
    for r in shown:
        print("  %-9s %dx %r in d%s %s.f of %d cells | any slot pooled in one decan %dx %r in d%s"
              % (r["name"], r["n"], r["run"], r["dec"], r["sec"], r["cells"],
                 r["pooled_n"], r["pooled_run"], r["pooled_dec"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
