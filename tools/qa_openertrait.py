# -*- coding: utf-8 -*-
"""openertrait - does the FIRST SENTENCE of a life cell restate one of her eleven trait lines?

The whole-cell measure (qa_lifetrait) divides by the whole cell, so the second sentence dilutes the mean and a
cell that opens on a trait line reads clean. On 1 Jan 1987 came back from the reader with a whole-cell mean of
0.19 and no cell at 0.40, and the reader measured the first sentence alone and found 28 cells at 0.45 or above,
worst 0.74. The fault is the one the rulebook names: the trait line with one noun changed.

This measure reads sentence one only. PRINT ONLY until a threshold is decided on the evidence of two or three
cycles; nothing here blocks a build.

  python3 tools/qa_openertrait.py --cycle 3 --lang en --col f     per cell, with its number
  python3 tools/qa_openertrait.py                                  the retrospective table
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, qa_copydice

SLOTS = ("work", "love", "pressure")
SHOW = 0.48      # set by Main 1 Jan 02:58: the candidate line. Calibrated against the reader's sixteen on
                 # the 1987 bytes (0.46 to 0.71, median 0.57) against the other ninety-two (median 0.35,
                 # max 0.56): 15 of the sixteen and five extras. These are CANDIDATES, not faults.
WATCH = 0.40     # the whole-cell gate's line, kept so the two can be read together


def first_sentence(text):
    parts = [p for p in re.split(r"(?<=[.!?\u061f])\s+", (text or "").strip()) if p.strip()]
    return parts[0] if parts else ""


def measure(data, lang, col, cross=False):
    """[(score, decan, slot, trait_index, trait_text, sentence)] one row per cell.

    cross=True compares against every trait line in the cycle, not only the decan's own eleven - a cell can
    restate a trait from the next decan. Both cuts are printed because the reader's count decides which one
    the threshold is set on.
    """
    rows = []
    pool = None
    if cross:
        pool = [t.get(col) or "" for i in range(36)
                for t in (((data.get(str(i)) or data.get(i) or {}).get("detail") or {}).get("traits") or [])]
    for i in range(36):
        dec = data.get(str(i)) or data.get(i) or {}
        det = dec.get("detail") or {}
        traits = det.get("traits") or []
        life = det.get("life") or {}
        for slot in SLOTS:
            got = life.get(slot)
            text = got.get(col) if isinstance(got, dict) else ""
            if not isinstance(text, str) or not text.strip():
                continue
            sent = first_sentence(text)
            mine = qa_copydice.words(sent, lang)
            best, at, ttext = 0.0, -1, ""
            for j, t in enumerate(traits if pool is None else pool):
                other = (t.get(col) if isinstance(t, dict) else t) if pool is None else t
                d = qa_copydice.dice(mine, qa_copydice.words(other or "", lang))
                if d > best:
                    best, at, ttext = d, j, other
            rows.append((round(best, 4), i, slot, at, ttext, sent))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cycle", type=int)
    ap.add_argument("--lang", default="en")
    ap.add_argument("--col", default="f")
    ap.add_argument("--cycles", default="")
    ap.add_argument("--cross", action="store_true")
    a = ap.parse_args()
    if a.cycle is not None:
        rows = measure(common.load_content(a.lang, a.cycle), a.lang, a.col, a.cross)
        rows.sort(reverse=True)
        for r in rows:
            if r[0] >= WATCH:
                print("candidate %.2f  d%-2d %-8s trait%d  %s\n                  cell: %s" % (r[0], r[1], r[2], r[3], r[4][:110], r[5][:110]))
        print("cells %d | at %.2f+ %d | at %.2f+ %d | max %.2f | mean %.3f"
              % (len(rows), SHOW, sum(1 for r in rows if r[0] >= SHOW), WATCH,
                 sum(1 for r in rows if r[0] >= WATCH), rows[0][0], sum(r[0] for r in rows) / len(rows)))
        return 0
    cycles = [int(x) for x in a.cycles.split(",")] if a.cycles else [46, 21, 9, 3, 1, 48, 44, 47, 4, 0]
    print("cycle  lang col | cells  at .45+  at .40+  max   mean")
    for c in cycles:
        for lang in ("en", "ar", "arz"):
            for col in ("f", "m"):
                rows = measure(common.load_content(lang, c), lang, col, a.cross)
                if not rows:
                    continue
                vals = [r[0] for r in rows]
                print("m%02d    %-4s %s  | %5d  %6d  %6d  %.2f  %.3f"
                      % (c, lang, col, len(rows), sum(1 for v in vals if v >= SHOW),
                         sum(1 for v in vals if v >= WATCH), max(vals), sum(vals) / len(vals)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
