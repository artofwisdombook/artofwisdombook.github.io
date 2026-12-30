"""Cell-level overlap between his column and hers, for traits, chals and boosts.

THE DEFINITION, stated because two lanes measured this differently on 30 Dec and got answers
2x apart in both directions:
  * words are common.words(), which strips harakat and keeps every script
  * THE CUT, as a rule and not as a number: one- and two-letter words are dropped and every word of
    three letters or more counts. The reason is that day, say, two, you, are and the ARE the content
    of a short English sentence. Cutting three letters as well deletes that content and reports a
    clean file: 2003's d4 traits[3] is his "The day the two sides are actually equal, you say so."
    against her "You say the day the two sides are actually level." - with the three-letter words
    kept it scores 0.89 and is a copy; with them dropped only sides/actually/equal and
    sides/actually/level remain, it scores 0.67, and the measure calls a visible copy clean.
    This docstring said "three letters or fewer" while the code kept three-letter words for a day;
    the code was right and the sentence was wrong. The cut is two letters or fewer, and this is why.
  * overlap is the multiset dice coefficient, 2*|A n B| / (|A| + |B|), and a cell is flagged
    at DICE >= 0.80
  * the Jaccard index on word sets is printed beside it, because a set measure and a multiset
    measure disagree exactly where a cell repeats a word
Two counts are reported because a finished year is reported as both: the cells at DICE >= 0.80 (the
fault) and the cells at exactly 1.00 (the same sentence twice). They are different repairs - one is a
copy that was dressed, the other is the sentence repeated - and a lane that reports only the first has
not said how bad the year was.
Report only, never blocking. Usage: python3 tools/qa_celloverlap.py [name ...] [--all]
  --all  list every flagged cell, not the worst three per section.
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


def words(s, lang="en"):
    toks = common.words_ar(s) if lang in ("ar", "arz") else common.words(s)
    return Counter(w for w in toks if len(w) > 2)


def dice(a, b):
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return 0.0
    return 2 * sum((a & b).values()) / (na + nb)


def jaccard(a, b):
    A, B = set(a), set(b)
    return len(A & B) / len(A | B) if A | B else 0.0


def identical(D):
    """Cells byte-equal between the columns, by section. The list sections (traits, chals, boosts)
    and the dict sections (essence, step) must BOTH be walked - a count that tests every section as
    a dict with "m" and "f" keys silently skips traits, chals and boosts, which is how the 30 Dec
    debt list reported 357 identical cells when the truth was 6,228."""
    out = {}
    for dec in [k for k in D if str(k).isdigit()]:
        det = D[dec].get("detail") or {}
        for sec, val in det.items():
            if isinstance(val, dict) and "m" in val:
                out.setdefault(sec, []).append((dec, common.norm(val.get("m", "")) == common.norm(val.get("f", ""))))
            elif isinstance(val, list):
                for i, item in enumerate(val):
                    if isinstance(item, dict) and "m" in item:
                        out.setdefault(sec, []).append((dec, common.norm(item.get("m", "")) == common.norm(item.get("f", ""))))
    return out


def measure(D, lang="en"):
    out = {}
    for dec in [k for k in D if str(k).isdigit()]:
        for sec in SECTIONS:
            for i, item in enumerate((D[dec].get("detail") or {}).get(sec) or []):
                a, b = item.get("m") or "", item.get("f") or ""
                wa, wb = words(a, lang), words(b, lang)
                out.setdefault(sec, []).append((dec, i, dice(wa, wb), jaccard(wa, wb), a, b))
    return out


def main(argv):
    named = [a for a in argv[1:] if not a.startswith("--")]
    show_all = "--all" in argv
    paths = sorted(glob.glob(os.path.join(common.CONTENT, "*_m*.json")))
    if named:
        paths = [p for p in paths if os.path.basename(p)[:-5] in named]
    grand = 0
    for p in paths:
        name = os.path.basename(p)[:-5]
        D = json.load(open(p))
        m = measure(D, name.split("_")[0])
        parts = []
        total = hits = hits100 = 0
        for sec in SECTIONS:
            rows = m.get(sec, [])
            h = sum(1 for r in rows if r[2] >= THRESHOLD)
            h100 = sum(1 for r in rows if r[2] >= 0.9999)
            parts.append("%s %d/%d" % (sec, h, len(rows)))
            total += len(rows)
            hits += h
            hits100 += h100
        grand += hits
        ident = identical(D)
        ihit = sum(1 for sec in ident for _, same in ident[sec] if same)
        itot = sum(len(ident[sec]) for sec in ident)
        print("%-8s %s  total %d/%d (%.0f%%)  1.00 %d   identical cells %d/%d"
              % (name, "  ".join(parts), hits, total,
                 100.0 * hits / total if total else 0, hits100, ihit, itot))
        if named:
            for sec in SECTIONS:
                rows = sorted(m.get(sec, []), key=lambda r: -r[2])
                rows = [r for r in rows if r[2] >= THRESHOLD] if show_all else rows[:3]
                for dec, i, d, j, a, b in rows:
                    print("   %s d%s[%d] dice %.2f jac %.2f" % (sec, dec, i, d, j))
                    print("     his: %s" % a[:100])
                    print("     her: %s" % b[:100])
    print("cells at dice >= %.2f across %d files: %d" % (THRESHOLD, len(paths), grand))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
