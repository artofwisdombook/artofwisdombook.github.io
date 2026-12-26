# -*- coding: utf-8 -*-
"""Per-year, per-column reading of how the text addresses the reader.

Two measures, both taken on the 28 f/m slots per decan (name, image, 11 traits,
7 chals, 3 boosts, life work/love/pressure, essence, step) - the same slot set as
qa_passive.py:

  no_you    lines with no second-person marker at all. English markers: you, your,
            yours, yourself, you're. Arabic/Egyptian: انت, أنت, إنت, and any word
            ending in the 2nd-person suffix ك (a proxy: Arabic carries the person
            on the verb and the suffix, so this under-counts, never over-counts).
  label_mid a line where a section label ("At work", "At home", "Under pressure",
            ... or the Arabic equivalents) appears anywhere except at position 0 -
            the shape of a label that got run into the sentence.

Both were found by reading decans in December 2026: the English f columns of 1993
and 2002 were built by deleting the actor, and a few lines carried a label into
the sentence. Neither is gated; build.py prints them so the shape is visible.

Usage: python3 qa_shape.py [en_m09 ...]   (default: every live year)
"""
import json, os, re, sys

LABELS = (
    "at work", "at home", "in love", "under pressure", "at the workplace",
    "with people close", "with the people you", "close to home",
    "at the family table", "in the shared house", "when the pressure",
    "في العمل", "في البيت", "في الحب", "تحت الضغط", "لما الضغط",
    "حين يزيد الضغط", "مع القريب", "مع اللي قريب", "مع الناس القريبين",
)
YOU_EN = re.compile(r"\byou\b|\byour\b|\byours\b|\byourself\b|\byou're\b", re.I)
YOU_AR = re.compile(r"(?:^|\s)(?:انت|أنت|إنت)(?:\s|$)|[^\s]ك(?:\s|$|[،.!؟])")


def pick(node, g):
    if isinstance(node, dict):
        v = node.get(g)
        return v if isinstance(v, str) else ""
    return node if isinstance(node, str) else ""


def slots(block, g):
    """The 28 slots of one decan, one gender, in a stable order."""
    out = []
    out.append(pick(block["name"], g))
    out.append(pick(block["detail"]["image"], g))
    for key in ("traits", "chals", "boosts"):
        out += [pick(e, g) for e in block["detail"][key]]
    for key in ("work", "love", "pressure"):
        out.append(pick(block["detail"]["life"][key], g))
    out.append(pick(block["detail"]["essence"], g))
    out.append(pick(block["detail"]["step"], g))
    return out


def measure(part, lang, g):
    lines = []
    for k in sorted(part.keys(), key=int):
        lines += [x for x in slots(part[k], g) if isinstance(x, str) and x.strip()]
    no_you = sum(1 for x in lines if not YOU_EN.search(x)) if lang == "en" else None
    label_mid = 0
    for x in lines:
        low = x.lower()
        for lab in LABELS:
            pos = low.find(lab)
            if pos > 0:
                label_mid += 1
                break
    return {"lines": len(lines), "no_you": no_you, "label_mid": label_mid}


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common
    names = sys.argv[1:]
    if not names:
        names = ["%s_m%02d" % (l, c) for l in common.LANGS for c in range(7, 28)]
    for name in names:
        lang = name.split("_")[0]
        data = common.load(common.content_path(lang, int(name.split("_m")[1])))
        for g in ("m", "f"):
            r = measure(data, lang, g)
            if r["no_you"] is None:
                print("%-7s %s  lines=%d  no_you=n/a (Arabic carries person on the verb)"
                      "  label_mid=%d" % (name, g, r["lines"], r["label_mid"]))
            else:
                print("%-7s %s  lines=%d  no_you=%d (%0.1f%%)  label_mid=%d"
                      % (name, g, r["lines"], r["no_you"],
                         100.0 * r["no_you"] / max(1, r["lines"]), r["label_mid"]))
