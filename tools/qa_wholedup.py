# -*- coding: utf-8 -*-
"""A line that passes alone but is wrong beside its neighbour: the same sentence in two slots.

THE CLASS (Main, 1 Jan 14:40, from the en_m22 lane's whole-file check): three of its chals were verbatim
copies of that decan's own life cell, and two decans had a boost identical to the step. Every one of those
lines passed the per-decan dice, because the cell it copied was already inside the ceiling, and passed the
his-versus-hers check, because the copy was inside her own column. Only a whole-file check across every
rendered leaf found them. This is that check.

WHAT IT MEASURES, per register, per column: every rendered leaf - name, essence, step, bridge, the eleven
traits, the seven chals, the three boosts and the three life cells - split into sentences, normalised, and
grouped. Any sentence that appears in two different slots of the same column is a repeat, printed with both
locations. Blocking on NEW repeats only; carried ones are held at their recorded count, the same rule as
every other baseline here, because the book as served has repeats of its own.

Sentences shorter than MIN_WORDS are ignored: a two-word line like "Ask first." is a legitimate refrain and
would flag every register.

Usage: python3 tools/qa_wholedup.py [FILE ...] [--save-base] [--all]
"""
import glob
import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "content")
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wholedup_baseline.json")
MIN_WORDS = 7
SECTIONS = ("traits", "chals", "boosts", "life.work", "life.love", "life.pressure")


def sentences(s):
    return [x.strip() for x in re.split(r"(?<=[.!?؟])\s+", (s or "").strip()) if x.strip()]


def norm(s):
    return common.norm(s)


def leaves(D, g):
    """(location, text) for every rendered leaf of one column"""
    for key in sorted([k for k in D if str(k).isdigit()], key=int):
        dec = D[key]
        det = dec.get("detail") or {}
        for field in ("name", "essence", "step", "bridge"):
            node = dec.get(field) if field in ("name", "bridge") else det.get(field)
            if isinstance(node, dict) and isinstance(node.get(g), str):
                yield ("d%s/%s" % (key, field), node[g])
        for sec in SECTIONS:
            if sec.startswith("life."):
                node = (det.get("life") or {}).get(sec.split(".")[1]) or {}
                if isinstance(node, dict) and isinstance(node.get(g), str):
                    yield ("d%s/%s" % (key, sec), node[g])
            else:
                for i, item in enumerate(det.get(sec) or []):
                    if isinstance(item, dict) and isinstance(item.get(g), str):
                        yield ("d%s/%s[%d]" % (key, sec, i), item[g])


def measure(D, g):
    """{sentence: [locations]}. Callers decide what blocks: a repeat inside one decan is a fault a reader
    meets; the same sentence in two different decans is a data-quality report, because a reader only ever
    sees one decan (Main, 1 Jan 14:47)."""
    where = defaultdict(list)
    for loc, text in leaves(D, g):
        for s in sentences(text):
            n = norm(s)
            if len(n.split()) < MIN_WORDS:
                continue
            where[n].append(loc)
    dups = {s: locs for s, locs in where.items() if len(locs) > 1}
    return dups


def decans_of(locs):
    return {l.split("/")[0] for l in locs}


def survey(paths=None):
    out = {}
    for p in (paths or sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json")))):
        name = os.path.basename(p)[:-5]
        D = json.load(open(p, encoding="utf-8"))
        got = {}
        for g in ("m", "f"):
            d = measure(D, g)
            if d:
                got[g] = d
        if got:
            out[name] = got
    return out


def main():
    argv = sys.argv[1:]
    files = [a for a in argv if a.endswith(".json")]
    got = survey(files or None)
    if "--save-base" in argv:
        json.dump(got, open(BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("baseline saved: %d register(s), %d duplicate sentence(s)"
              % (len(got), sum(len(v) for cols in got.values() for v in cols.values())))
        return 0
    base = {}
    if os.path.exists(BASE):
        base = json.load(open(BASE, encoding="utf-8"))
    total_new = 0
    for name in sorted(got):
        for g, dups in sorted(got[name].items()):
            carried = (base.get(name, {}).get(g) or {})
            new = [s for s in dups if s not in carried and len(decans_of(dups[s])) == 1]
            if not new:
                continue
            total_new += len(new)
            print("%s %s: %d new repeat(s), %d carried" % (name, g, len(new), len(dups) - len(new)))
            for s in sorted(new)[: (len(new) if "--all" in argv else 3)]:
                print("    %r at %s" % (s[:70], ", ".join(dups[s][:4])))
    print("whole-file repeats: %d new same-decan repeat(s) across %d register(s) (cross-decan repeats are "
          "reported, never blocking - a reader sees one decan)" % (total_new, len(got)))
    return 1 if total_new else 0


if __name__ == "__main__":
    sys.exit(main())
