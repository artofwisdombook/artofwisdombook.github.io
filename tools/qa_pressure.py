# -*- coding: utf-8 -*-
"""Pressure echo: her trait cells against her own decan's pressure cell.

REPORTING ONLY - this line never blocks a build. It exists because a register translated with the
pressure cell open can hand a trait the cell's own opening, and no measure we had could see it:
the 0.80 copy index looks the other way, and the frame counts read the column, not the decan.

Per register, her column, for every decan:
  cells   her trait cells whose multiset dice against her own decan's life.pressure cell is >= 0.40
  open3   her trait cells opening with the same three words as that cell
  open4   the same at four words

words are common.words_ar for ar/arz and common.words for en, keeping three letters or more - the
same cut qa_celloverlap states, so a dice here means what a dice means there.

Usage: python3 tools/qa_pressure.py [--all] [--top N]
"""
import glob
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

THRESHOLD = 0.40
CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "content")


def words(s, lang):
    toks = common.words_ar(s) if lang in ("ar", "arz") else common.words(s)
    return Counter(w for w in toks if len(w) > 2)


def dice(a, b):
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return 0.0
    return 2 * sum((a & b).values()) / (na + nb)


def norm_words(s):
    return " ".join((common.words_ar(s) if True else common.words(s)).__iter__())


def opening(s, n, lang):
    toks = common.words_ar(s) if lang in ("ar", "arz") else common.words(s)
    toks = [t for t in toks if len(t) > 2]
    return " ".join(toks[:n])


def text(node, g="f"):
    if isinstance(node, dict):
        v = node.get(g)
        return v if isinstance(v, str) else ""
    return node if isinstance(node, str) else ""


def measure(D, lang, slots=None):
    """-> dict(cells, open3, open4, worst, hits=[(decan, index, dice, why), ...])

    slots=None measures every trait slot; slots=6 measures only her t6 trait, which is the narrower
    reading Main asked for. The wider one is printed beside it because the cell that survived the
    first m50 pass sits at traits[7], and a t6-only line would not have printed it."""
    cells = open3 = open4 = 0
    worst = 0.0
    hits = []
    for dec in [k for k in D if str(k).isdigit()]:
        det = (D[dec].get("detail") or {})
        life = det.get("life") or {}
        pcell = text(life.get("pressure"), "f")
        if not pcell:
            continue
        pw = words(pcell, lang)
        p3, p4 = opening(pcell, 3, lang), opening(pcell, 4, lang)
        for i, t in enumerate(det.get("traits") or []):
            if slots is not None and i != slots:
                continue
            tx = text(t, "f")
            if not tx:
                continue
            d = dice(words(tx, lang), pw)
            o3 = opening(tx, 3, lang) == p3 and p3 != ""
            o4 = opening(tx, 4, lang) == p4 and p4 != ""
            if d >= THRESHOLD:
                cells += 1
            if o3:
                open3 += 1
            if o4:
                open4 += 1
            if d > worst:
                worst = d
            if d >= THRESHOLD or o3 or o4:
                hits.append((dec, i, round(d, 2), "cell" if d >= THRESHOLD else ("open4" if o4 else "open3")))
    return {"cells": cells, "open3": open3, "open4": open4, "worst": worst, "hits": hits}


def registers():
    out = []
    for p in sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json"))):
        name = os.path.basename(p)[:-5]
        lang, cyc = name.split("_m")
        out.append((lang, cyc, p))
    return out


def survey(slots=None):
    rows = []
    for lang, cyc, p in registers():
        D = json.load(open(p, encoding="utf-8"))
        m = measure(D, lang, slots)
        if m["cells"] or m["open3"] or m["open4"]:
            rows.append((m["cells"], m["open3"], m["open4"], m["worst"], "%s_m%s" % (lang, cyc), m["hits"]))
    rows.sort(key=lambda r: (-r[3], -r[0]))
    return rows


def main():
    argv = sys.argv[1:]
    top = None
    if "--top" in argv:
        top = int(argv[argv.index("--top") + 1])
    rows = survey()
    total = sum(r[0] for r in rows)
    print("pressure echo (reporting only): her trait cells against her own decan's pressure cell, dice >= %.2f"
          % THRESHOLD)
    print("  %d register(s) with any hit, %d cell(s) at or over %.2f" % (len(rows), total, THRESHOLD))
    shown = rows if (top is None or "--all" in argv) else rows[:top]
    for cells, o3, o4, worst, name, hits in shown:
        print("  %-9s cells %2d  open3 %2d  open4 %2d  worst %.2f  %s"
              % (name, cells, o3, o4, worst,
                 " ".join("d%s[%d]%s%.2f" % (h[0], h[1], "" if h[3] == "cell" else h[3], h[2]) for h in hits[:8])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
