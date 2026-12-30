"""Cell-level overlap between his column and hers, for traits, chals and boosts.

THE DEFINITION, stated because two lanes measured this differently on 30 Dec and got answers
2x apart in both directions:
  * words are common.words(), which strips harakat and keeps every script
  * words of three letters or fewer are dropped, so English function words and the Arabic
    prepositions (في، من، أن) do not count as shared content
  * overlap is the multiset dice coefficient, 2*|A n B| / (|A| + |B|), and a cell is flagged
    at DICE >= 0.80
  * the Jaccard index on word sets is printed beside it, because a set measure and a multiset
    measure disagree exactly where a cell repeats a word
Report only, never blocking. Usage: python3 tools/qa_celloverlap.py [name ...]
"""
import glob
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

SECTIONS = ("traits", "chals", "boosts")
THRESHOLD = 0.80


def words(s):
    return Counter(w for w in common.words(s) if len(w) > 2)


def dice(a, b):
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return 0.0
    return 2 * sum((a & b).values()) / (na + nb)


def jaccard(a, b):
    A, B = set(a), set(b)
    return len(A & B) / len(A | B) if A | B else 0.0


def measure(D):
    out = {}
    for dec in [k for k in D if str(k).isdigit()]:
        for sec in SECTIONS:
            for i, item in enumerate((D[dec].get("detail") or {}).get(sec) or []):
                a, b = item.get("m") or "", item.get("f") or ""
                wa, wb = words(a), words(b)
                out.setdefault(sec, []).append((dec, i, dice(wa, wb), jaccard(wa, wb), a, b))
    return out


def main(argv):
    named = [a for a in argv[1:] if not a.startswith("--")]
    paths = sorted(glob.glob(os.path.join(common.CONTENT, "*_m*.json")))
    if named:
        paths = [p for p in paths if os.path.basename(p)[:-5] in named]
    grand = 0
    for p in paths:
        name = os.path.basename(p)[:-5]
        D = json.load(open(p))
        m = measure(D)
        parts = []
        total = hits = 0
        for sec in SECTIONS:
            rows = m.get(sec, [])
            h = sum(1 for r in rows if r[2] >= THRESHOLD)
            parts.append("%s %d/%d" % (sec, h, len(rows)))
            total += len(rows)
            hits += h
        grand += hits
        print("%-8s %s  total %d/%d (%.0f%%)" % (name, "  ".join(parts), hits, total,
                                                 100.0 * hits / total if total else 0))
        if named:
            for sec in SECTIONS:
                for dec, i, d, j, a, b in sorted(m.get(sec, []), key=lambda r: -r[2])[:3]:
                    print("   %s d%s[%d] dice %.2f jac %.2f" % (sec, dec, i, d, j))
                    print("     his: %s" % a[:100])
                    print("     her: %s" % b[:100])
    print("cells at dice >= %.2f across %d files: %d" % (THRESHOLD, len(paths), grand))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
