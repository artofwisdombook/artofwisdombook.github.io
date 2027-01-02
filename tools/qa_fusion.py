# -*- coding: utf-8 -*-
"""qa_fusion - the second question: is this cell this decan in this year?

WHY THIS EXISTS (Main, 2 Jan 07:01). Containment answers "is this hers" and nothing else. A cell can be
entirely her own sentence and still have no decan and no year in it: move it to another decan in the same
cycle and it reads the same, or move it to the same decan in another cycle and it reads the same. The spec
(SPEC_SHAPE.md) is explicit that a reading is the intersection of the decan's stance and the year's working
style, and neither alone is the reading.

So this prints two numbers per leaf, side by side with containment:
  HERS   the share of HIS tokens that reappear in hers (the directional copy measure, flag 0.60)
  DECAN  the share of the leaf's own content words that this decan's entry in {lang}_decans.json uses
  YEAR   the same against the year's entry in {lang}_animals.json
and, for the swap test, the decan in the file whose entry matches the leaf best: if that is not the decan the
leaf sits in, the leaf has more of another decan in it than of its own.

The word lists are mechanical and therefore only a screen: a leaf can carry a decan's stance in words the
decan's own entry never uses. A low number is a question to read, not a verdict, and the report says so.

  python3 tools/qa_fusion.py --file en_m41 --from 26 --to 35
  python3 tools/qa_fusion.py --file en_m41 --from 26 --to 35 --full
"""
import argparse
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")
STOP = set("""the a an and or but of to in on at for with from by as is are was were be been being you your
yours it its this that these those they them their there here not no do does did done have has had will would
can could may might must shall should i me my we our us he she his her him one ones if then than so such
what which who whom when where why how all any both each few more most other some only own same too very
just about after again against before between into through during above below off over under once""".split())


def words(text):
    return [w for w in re.findall(r"[a-z']+", (text or "").lower()) if w not in STOP and len(w) > 2]


def load(name):
    return json.load(open(os.path.join(CONTENT, name + ".json"), encoding="utf-8"))


def entry_words(obj):
    out = set()
    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str):
            out.update(words(o))
    walk(obj)
    return out


def leaves_of(decan):
    det = decan.get("detail", {})
    out = {}
    for f in ("essence", "step", "image"):
        if isinstance(det.get(f), dict):
            out[f] = det[f].get("f", "")
    for f in ("traits", "chals", "boosts"):
        for i, it in enumerate(det.get(f, []) or []):
            if isinstance(it, dict):
                out["%s[%d]" % (f, i)] = it.get("f", "")
    for sec, v in (det.get("life") or {}).items():
        if isinstance(v, dict):
            out["life." + sec] = v.get("f", "")
    if isinstance(decan.get("bridge"), dict):
        out["bridge"] = decan["bridge"].get("f", "")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="register name, e.g. en_m41")
    ap.add_argument("--from", dest="lo", type=int, default=0)
    ap.add_argument("--to", dest="hi", type=int, default=35)
    ap.add_argument("--full", action="store_true")
    a = ap.parse_args()
    lang, cycle = a.file.split("_m")
    data = load(a.file)
    decans = load("%s_decans" % lang)
    year = load("%s_animals" % lang)[str(int(cycle))]
    dec_words = {k: entry_words(v) for k, v in decans.items()}
    year_words = entry_words(year)
    print("SCOPE: %s decans %d-%d, her column; year entry %d = %s" % (a.file, a.lo, a.hi, int(cycle),
                                                                     year.get("title", {}).get("f", "")))
    print("  decan entries: %d, year entry words: %d" % (len(dec_words), len(year_words)))
    print("")
    rows = []
    for i in range(a.lo, a.hi + 1):
        dec = data.get(str(i))
        if not dec:
            continue
        his = leaves_of(dec)
        det = dec.get("detail", {})
        pairs = {}
        for f in ("essence", "step", "image"):
            if isinstance(det.get(f), dict):
                pairs[f] = det[f].get("m", "")
        for f in ("traits", "chals", "boosts"):
            for j, it in enumerate(det.get(f, []) or []):
                if isinstance(it, dict):
                    pairs["%s[%d]" % (f, j)] = it.get("m", "")
        for sec, v in (det.get("life") or {}).items():
            if isinstance(v, dict):
                pairs["life." + sec] = v.get("m", "")
        if isinstance(dec.get("bridge"), dict):
            pairs["bridge"] = dec["bridge"].get("m", "")
        for slot, text in leaves_of(dec).items():
            mine = set(words(text))
            if not mine:
                continue
            hist = set(words(pairs.get(slot, "")))
            hers = (len(hist & mine) / len(hist)) if len(hist) >= 3 else None
            dw = dec_words.get(str(i), set())
            dshare = len(mine & dw) / len(mine)
            yshare = len(mine & year_words) / len(mine)
            best = max(dec_words.items(), key=lambda kv: (len(mine & kv[1]) / len(mine)) if mine else 0)
            rows.append((i, slot, hers, dshare, yshare, best[0], text))
    for i, slot, hers, dshare, yshare, best, text in rows:
        flag = []
        if hers is not None and hers >= 0.60:
            flag.append("COPY")
        if yshare == 0:
            flag.append("no-year")
        if best != str(i):
            flag.append("fits-d%s" % best)
        if a.full or flag:
            print("d%-3d %-14s hers %s decan %.2f year %.2f %s" % (
                i, slot, ("%.2f" % hers) if hers is not None else "  - ", dshare, yshare,
                (" ".join(flag)) if flag else ""))
            if a.full or "no-year" in flag or "fits-d" in flag:
                print("      %s" % text)
    n = len(rows)
    copy = sum(1 for r in rows if r[2] is not None and r[2] >= 0.60)
    noyear = sum(1 for r in rows if r[4] == 0)
    wrongdecan = sum(1 for r in rows if r[5] != str(r[0]))
    print("")
    print("TOTAL %d leaf(s): %d at or over the copy flag, %d with no year word in them, %d that match another"
          " decan's entry better than their own" % (n, copy, noyear, wrongdecan))
    print("A low number is a question to read, not a verdict: the screen matches words, and a cell can carry"
          " the decan's stance in words the decan's entry never uses.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
