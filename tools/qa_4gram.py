# -*- coding: utf-8 -*-
"""His sentence with her nouns: the shared four-word run.

THE MEASURE (Main, 1 Jan 14:17, after the m19 lane proved it): for each decan, pair her line with his line
in the SAME slot, and count the four-word runs the two share. A decan carries the shape when it shares two
or more such runs. Not a dice between registers - in m19 the Arabic and the Egyptian are translations of
the same English, so all three registers carry the fault and agree with each other; the agreement is the
symptom, not the evidence. The n-gram compares her line with HIS LINE, inside one register.

PROOF IT WAS BUILT TO REPRODUCE: en_m19 per decan, d3 eight, d1 six, d2 six, d5 five, d4 five, d33 two,
d32 two, zero on the other twenty-eight. The reader's own verdict on that register named eight decans.

THE GUARD THAT MAKES IT USABLE (Main, 1 Jan 14:21): a shared 4-gram counts only when at least two of its
four words are content words. Without that guard the measure fires on 110 of 144 registers, 62 of them at
36 of 36 decans, on runs like "and you will be" - a measure that fires on most of the book is not
measuring. The guard is the same lesson as the pooled frame count and the loose opening definition; do not
remove it to make a number look stronger.

IT UNDERCOUNTS, and the number is a floor, not a total: a decan that is his idea with her nouns and no
shared wording shares no 4-gram and reads zero. m19 has at least one of those (d16).

Report only. Usage: python3 tools/qa_4gram.py [--file NAME] [--show N] [--all]
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "content")
N = 4
CARRY = 2


def toks(line, lang):
    raw = common.words_ar(line) if lang in ("ar", "arz") else common.words(line)
    out = []
    for t in raw:
        t = t.lower()
        if lang in ("ar", "arz"):
            t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي")
            if t.endswith("ة"):
                t = t[:-1] + "ه"
        if t:
            out.append(t)
    return out


def runs(tokens, n=N):
    return [tuple(tokens[i:i + n]) for i in range(max(0, len(tokens) - n + 1))]


def shared(a, b, n=N):
    """shared four-word runs between two lines, distinct, longest first"""
    ra, rb = runs(a, n), set(runs(b, n))
    seen, out = set(), []
    for r in ra:
        if r in rb and r not in seen:
            seen.add(r)
            out.append(r)
    return out


def measure(D, lang):
    decans = {}
    for i in range(36):
        dec = D.get(str(i)) or {}
        traits = ((dec.get("detail") or {}).get("traits") or [])
        total, best = 0, (0, None, None)
        for j, t in enumerate(traits):
            if not isinstance(t, dict):
                continue
            hers, his = (t.get("f") or ""), (t.get("m") or "")
            if not hers.strip() or not his.strip():
                continue
            sh = shared(toks(hers, lang), toks(his, lang))
            total += len(sh)
            if sh and len(sh) > best[0]:
                best = (len(sh), j, " ".join(sh[0]))
        decans[i] = {"count": total, "slot": best[1], "run": best[2]}
    carrying = [i for i in decans if decans[i]["count"] >= CARRY]
    return decans, carrying


def main():
    argv = sys.argv[1:]
    show = 3
    if "--show" in argv:
        show = int(argv[argv.index("--show") + 1])
    only = None
    if "--file" in argv:
        only = argv[argv.index("--file") + 1]
    rows = []
    for p in sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json"))):
        name = os.path.basename(p)[:-5]
        if only and name != only:
            continue
        lang = name.split("_")[0]
        D = json.load(open(p, encoding="utf-8"))
        decans, carrying = measure(D, lang)
        rows.append((len(carrying), name, decans, carrying, D, lang))
    rows.sort(reverse=True)
    print("shared four-word runs, her line against his in the same slot (reporting only; a FLOOR, not a "
          "total - a decan that is his idea with her nouns shares no run and reads zero): a decan carries "
          "the shape at %d or more runs" % CARRY)
    print("  %d register(s) with any; worst %d decans of 36"
          % (sum(1 for r in rows if r[0]), rows[0][0] if rows else 0))
    for n, name, decans, carrying, D, lang in rows:
        if not n and not only:
            continue
        print("  %-9s %2d/36 decans" % (name, n))
        for d in sorted(carrying, key=lambda x: -decans[x]["count"])[:show]:
            j = decans[d]["slot"]
            t = D[str(d)]["detail"]["traits"][j]
            print("      d%-2s %d run(s), longest %r (slot %d)" % (d, decans[d]["count"], decans[d]["run"], j))
            print("        her: %s" % t.get("f"))
            print("        his: %s" % t.get("m"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
