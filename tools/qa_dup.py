#!/usr/bin/env python3
"""The copy measure, exactly as the reader runs it. No approximation.

SPEC, so a number from anyone means the same thing:
  tokenise      every [a-z']+ word, lowercased
  stoplist      the 120-word list below is dropped, plus every token of 2 letters or fewer
  bag           the WHOLE cell, both sentences and the act, not just the last sentence
  score         Dice = 2 * |A and B| / (|A| + |B|) over the two content-word sets
  alignment     same decan, same section, same index; his against his, hers against hers
  scope         all six sections unless --sections names some
  threshold     --min, default 0.70
  count         cells of the DRAFT that have a match in the reference year at or above it

Why the life cells are reported separately: that is where a shared draft hid in 1996. Fourteen of
its 108 life cells were 2000's cell with the section frame swapped ("In love" to "At home"), and
the 0.80 line missed every one. Across all six sections the same line returns about 120 cells for a
rebuilt year against its neighbour, because traits and challenges are short lines where a shared
construction scores high; the life cells are long and there a 0.70 match is a copy.

usage: python3 tools/qa_dup.py <draft.json> --ref app/content/en_m16.json [--min 0.70]
                                [--sections life] [--list]
  --sections life    the 108 life cells only (work, love, pressure)
  --sections all     every section (default)
Exit 1 if any cell is at or above the line.
"""
import argparse, json, re, sys

STOP = set("""a an the and or but if then than that this these those to of in on at for with without from by as
is are was were be been being do does did doing have has had you your yours yourself he him his she her hers they
them their it its i we us our not no so up out down off over under again still just only also very too more most
less least when while after before until because about into onto through what which who whom whose there here one
some any all both each every many much few other another same own will would can could shall should may might must
let lets get got""".split())

SECTIONS = {
    "traits": 11, "chals": 7, "boosts": 3,
    "life.work": 1, "life.love": 1, "life.pressure": 1,
    # added 30 Dec 2026: the card face. Five of the seven years shipped on 29 Dec carried
    # their old step, essence and image cells through a rebuild because no check walked
    # them and no sheet mentioned them; 1996, 1998, 2000 and 1971 were 72 of 72 identical
    # to the file they replaced, 2007 was 36 of 72, and only 2008 and 2009 rewrote them.
    "step": 1, "essence": 1, "image": 1,
}
LIFE = ("life.work", "life.love", "life.pressure")


def words(s):
    return set(w for w in re.findall(r"[a-z']+", (s or "").lower()) if w not in STOP and len(w) > 2)


def dice(a, b):
    A, B = words(a), words(b)
    if not A or not B:
        return 0.0
    return 2 * len(A & B) / (len(A) + len(B))


def cell(d, dec, sec, i, g):
    if dec not in d:
        return None
    det = d[dec].get("detail") or {}
    if sec.startswith("life."):
        v = (det.get("life") or {}).get(sec.split(".")[1])
        return v.get(g) if isinstance(v, dict) else v
    if sec in ("step", "essence", "image"):
        v = det.get(sec) or {}
        return v.get(g) if isinstance(v, dict) else v
    v = det.get(sec) or []
    if i >= len(v):
        return None
    v = v[i]
    return v.get(g) if isinstance(v, dict) else v


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("--ref", required=True)
    ap.add_argument("--min", type=float, default=0.70)
    ap.add_argument("--sections", default="all", choices=("all", "life"))
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv[1:])
    D = json.load(open(a.draft, encoding="utf-8"))
    R = json.load(open(a.ref, encoding="utf-8"))
    secs = LIFE if a.sections == "life" else tuple(SECTIONS)
    decans = sorted((k for k in D if str(k).isdigit()), key=int)
    hits = []
    for g in ("m", "f"):
        for dec in decans:
            for sec in secs:
                for i in range(SECTIONS[sec]):
                    x = cell(D, dec, sec, i, g)
                    y = cell(R, dec, sec, i, g)
                    if not isinstance(x, str) or not isinstance(y, str):
                        continue
                    s = dice(x, y)
                    if s >= a.min:
                        hits.append((g, int(dec), sec, i, round(s, 3), x, y))
    print("%s against %s, whole-cell Dice >= %.2f, %s"
          % (a.draft, a.ref, a.min, "life cells only" if a.sections == "life" else "all sections"))
    for g in ("m", "f"):
        print("  %s: %d" % ("his" if g == "m" else "hers", sum(1 for h in hits if h[0] == g)))
    by = {}
    for h in hits:
        by.setdefault(h[2], 0)
        by[h[2]] += 1
    if by:
        print("  by section: " + ", ".join("%s %d" % (k, v) for k, v in sorted(by.items())))
    if a.list:
        for g, dec, sec, i, s, x, y in hits:
            print("  d%s %-13s %s[%d] %.3f\n    draft: %s\n    ref  : %s" % (dec, sec, g, i, s, x, y))
    print("  total %d" % len(hits))
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
