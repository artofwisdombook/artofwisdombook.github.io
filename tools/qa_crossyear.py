# -*- coding: utf-8 -*-
"""qa_crossyear - no register may hand one reader another reader's cell.

FOUND 2 JAN 2027 in the year lane: 1999 and 2000 shared three cells WORD FOR WORD (d34 love,
d35 love, d35 work) and 29 and 37 cells sat over 0.60 similarity. Every other fault that night
made a reading weaker; this one makes the product a lie - two people pay for two readings and
get identical sentences.

THE RULE, CALIBRATED 2 JAN 2027 ON A KNOWN COPY (1999 and 2000, which shared three cells word for
word): SPLIT EACH CELL AT ITS LAST FULL STOP AND MEASURE THE REMEDY CLAUSE ALONE - the instruction
the reader acts on - against the same decan and slot in every other register. Block at 0.85.
The situation is the wrapper and the remedy is the product: two readings can start in different
places and end by telling the reader to do the same thing, and that is the one a reader notices.
On the calibration pair, remedy-only said 8 and all 8 were real; whole-sentence said 14 and 6 were
shared frames ("a box that is not yours" against "a story that is not yours"). The whole-sentence
row is kept as a report and never blocks.

  python3 tools/qa_crossyear.py                 # English registers, worst pair per register
  python3 tools/qa_crossyear.py --all-pairs     # every pair over the line, not just the worst
  python3 tools/qa_crossyear.py --lang ar       # another language column
"""
import argparse, difflib, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")
REMEDY_LINE = 0.85
WHOLE_REPORT_LINE = 0.60


def slots(path):
    """{(decan, slot): text} for one register, bridge excluded (bridges are compared separately)."""
    d = json.load(open(path, encoding="utf-8"))
    out = {}
    for decan, cell in d.items():
        if not isinstance(cell, dict) or "detail" not in cell:
            continue
        det = cell["detail"]
        for f in ("essence", "step"):
            v = det.get(f)
            if isinstance(v, dict) and isinstance(v.get("f"), str):
                out[(decan, f)] = v["f"]
        for f in ("traits", "chals", "boosts"):
            for i, item in enumerate(det.get(f) or []):
                if isinstance(item, dict) and isinstance(item.get("f"), str):
                    out[(decan, "%s[%d]" % (f, i))] = item["f"]
        life = det.get("life")
        if isinstance(life, dict):
            for f in ("work", "love", "pressure"):
                v = life.get(f)
                if isinstance(v, dict) and isinstance(v.get("f"), str):
                    out[(decan, "life." + f)] = v["f"]
    return out


def remedy(s):
    """The last sentence of a cell: the instruction the reader acts on."""
    parts = [p for p in re.split(r"(?<=[.!?])\s+", s.strip()) if p.strip()]
    return parts[-1] if parts else s


def words(s):
    return set(w.lower() for w in s.split() if len(w) > 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="en")
    ap.add_argument("--all-pairs", action="store_true")
    a = ap.parse_args()
    paths = sorted(glob.glob(os.path.join(CONTENT, "%s_m[0-9][0-9].json" % a.lang)))
    regs = [os.path.basename(p)[len(a.lang) + 1:-5] for p in paths]
    data = {r: slots(p) for r, p in zip(regs, paths)}
    worst = {}
    pairs = []
    for slot in set().union(*[set(d) for d in data.values()]):
        rows = [(r, data[r][slot]) for r in regs if slot in data[r]]
        for i in range(len(rows)):
            for j in range(i + 1, len(rows)):
                r1, t1 = rows[i]
                r2, t2 = rows[j]
                r1t, r2t = remedy(t1), remedy(t2)
                ratio = difflib.SequenceMatcher(None, r1t.split(), r2t.split()).ratio()
                if ratio <= REMEDY_LINE:
                    continue
                pairs.append((ratio, slot, r1, r2, t1, t2))
                for r, other in ((r1, r2), (r2, r1)):
                    if ratio > worst.get(r, (0,))[0]:
                        worst[r] = (ratio, other, slot, t1, t2)
    pairs.sort(reverse=True)
    for r in regs:
        if r in worst:
            ratio, other, slot, t1, t2 = worst[r]
            print("%s  worst remedy %.2f  vs %s  d%s %s" % (r, ratio, other, slot[0], slot[1]))
            print("     %s" % t1[:110])
            print("     %s" % t2[:110])
    print("\n%d remedy pair(s) over %.2f across %d %s registers" % (len(pairs), REMEDY_LINE, len(regs), a.lang))
    if a.all_pairs:
        for ratio, slot, r1, r2, t1, t2 in pairs:
            print("%.2f %s d%s %s | %s" % (ratio, r1, slot[0], slot[1], r2))
    return 0 if not pairs else 1


if __name__ == "__main__":
    sys.exit(main())
