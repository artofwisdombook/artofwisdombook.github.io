# -*- coding: utf-8 -*-
"""regparity - does the act survive all three registers?

The reader found five cells in 1993 where the act dies in one register while the other two keep it: English
passes in all five, so every measure in the book is green on them. The measure here is the DIVERGENCE
between registers, not an absolute count - an absolute count over Arabic will be wrong in ways we cannot
see, and tonight's lesson is that a number we cannot reproduce is worse than no number.

For every cell (decan x slot) it prints the three registers side by side with each one's act reading, and
flags the cells where they disagree. Print only, never blocking.

Test set: 1993 d27 work (ar), d33 work (ar), d34 work (ar), d28 work (arz), d15 work (arz).

Usage: python3 tools/qa_regparity.py [--file en_m09] [--full]
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, qa_acts

SLOTS = ("work", "love", "pressure")
REGS = ("en", "ar", "arz")


def cell(data, decan, slot, g="f"):
    life = (((data.get(str(decan)) or {}).get("detail") or {}).get("life") or {}).get(slot) or {}
    text = life.get(g) if isinstance(life, dict) else ""
    return text if isinstance(text, str) else ""


def measure(cycle):
    """[(decan, slot, {reg: act?}, {reg: text})] for one cycle across the three registers."""
    out = []
    data = {}
    for lang in REGS:
        path = common.content_path(lang, cycle)
        try:
            data[lang] = json.load(open(path, encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data[lang] = {}
    for i in range(36):
        for slot in SLOTS:
            acts, texts = {}, {}
            for lang in REGS:
                if not data[lang]:
                    continue
                t = cell(data[lang], i, slot)
                if not t.strip():
                    continue
                texts[lang] = t
                acts[lang] = qa_acts.has_act(t, lang)
            if len(acts) < 2:
                continue
            out.append((i, slot, acts, texts))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="en_m09")
    ap.add_argument("--full", action="store_true")
    a = ap.parse_args()
    cycle = int(a.file.split("_m")[1])
    rows = measure(cycle)
    diverge = [r for r in rows if len(set(r[2].values())) > 1]
    print("%s: %d cells, %d disagree between registers" % (a.file, len(rows), len(diverge)))
    for i, slot, acts, texts in diverge:
        print("  d%-2d %-8s %s" % (i, slot, "  ".join("%s %s" % (k, "act" if v else "NO ACT") for k, v in acts.items())))
        for lang in REGS:
            if lang in texts:
                print("        %-4s %s" % (lang, texts[lang][:130]))
    if a.full:
        for i, slot, acts, texts in rows:
            if (i, slot, acts, texts) not in diverge:
                print("  ok d%-2d %-8s %s" % (i, slot, "  ".join("%s %s" % (k, "act" if v else "NO ACT") for k, v in acts.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
