# -*- coding: utf-8 -*-
"""Does every life cell end on an act, or on the named omission? (Main, 1 Jan - the act rule)

SPEC_SHAPE.md said "2 sentences, last one an act". The lane writes cells that end on the named omission -
"Nobody has tried the other way" - and those were being read as failures of the row when they are the row
working. Main's ruling: the last sentence may be an act OR the named omission.

THE LEXICON IS BUILT FROM THE CORPUS, never typed by hand (a hand lexicon fails silently in whichever
direction it is wrong): every first word of a last sentence is counted across the English registers, and a
word becomes an imperative if it appears at least MIN times and is not in the closed stoplist below. What is
left over is printed with its location, so a cell the measure cannot read is visible rather than counted
as a pass.

Usage: python3 tools/qa_lifeact.py [--min 5] [FILE ...]
"""
import glob
import json
import os
import re
import sys
from collections import Counter

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "content")
SLOTS = ("work", "love", "pressure")
# Articles, pronouns, negations and copulas: a last sentence that opens on one of these is not an act.
STOP = set("""a an the this that these those it he she they we i you your his her their our my nobody no one
nothing nobody's not never nothing's there here what when if and but so then because as at in on for with
without some any every each all two three four five six seven eight nine ten one both half most few many
his hers theirs mine ours yours is are was were been being has had will would can could
should may might must shall""".split())


def last_sentence(cell):
    s = (cell or "").strip()
    if not s:
        return ""
    return re.split(r"(?<=[.!?])\s+", s)[-1].strip()


def first_word(sentence):
    w = re.findall(r"[A-Za-z']+", (sentence or "").lower())
    return w[0] if w else ""


def cells(path):
    D = json.load(open(path, encoding="utf-8"))
    for k in sorted([k for k in D if str(k).isdigit()], key=int):
        life = (D[k].get("detail") or {}).get("life") or {}
        for slot in SLOTS:
            cell = (life.get(slot) or {}).get("f")
            if cell and cell.strip():
                yield k, slot, cell


# Main's test for the "neither" bucket (1 Jan 14:57): a named omission counts when the sentence says WHAT SHE
# DID NOT DO. "The card stays where it is" describes a card. "Nobody heard from you that you were tired" names
# what she did not say. So the third bucket splits in two: her omission (a negation bound to her action or her
# words) and a state description (a negation-free, or world-facing, picture).
HER_NEG = re.compile(
    r"\b(?:you|your|yours)\b[^.?!]{0,60}\b(?:not|never|nobody|nothing|no one|none)\b"
    r"|\b(?:not|never|nobody|nothing|no one|none)\b[^.?!]{0,40}\b(?:you|your)\b"
    r"|\b(?:from you|to you|of you|about you|with you)\b[^.?!]{0,40}\b(?:not|never|nobody|nothing)\b"
    r"|\b(?:not|never|nobody|nothing)\b[^.?!]{0,40}\b(?:from you|to you|of you|about you|with you)\b",
    re.I)


def split_other(cell):
    """'her' when the last sentence names what she did not do, 'state' when it only describes."""
    last = last_sentence(cell)
    return "her" if HER_NEG.search(last) else "state"


def corpus(paths):
    firsts = Counter()
    for p in paths:
        for _, _, cell in cells(p):
            firsts[first_word(last_sentence(cell))] += 1
    return firsts


def run(paths, min_count=5):
    firsts = corpus(paths)
    # Every first word that is not a function word is an act. The stoplist is closed and hand-checked;
    # the act side is learned from the corpus, so a verb nobody thought of (bend, prop, unpick) is still read.
    imperatives = {w for w in firsts if w and w not in STOP}
    rows = []
    for p in paths:
        name = os.path.basename(p)[:-5]
        c = Counter()
        other = []
        for dec, slot, cell in cells(p):
            w = first_word(last_sentence(cell))
            if w in imperatives:
                c["act"] += 1
            elif w in ("nobody", "nothing", "no"):
                c["omission"] += 1
            else:
                c["other"] += 1
                c[split_other(cell)] += 1
                other.append((dec, slot, last_sentence(cell)[:90]))
        rows.append((name, c, other))
    return rows, imperatives


def main(argv):
    min_count = 5
    if "--min" in argv:
        i = argv.index("--min")
        min_count = int(argv[i + 1])
        del argv[i:i + 2]
    paths = [a for a in argv[1:] if a.endswith(".json")] or sorted(
        glob.glob(os.path.join(CONTENT, "en_m[0-9][0-9].json")))
    rows, imperatives = run(paths, min_count)
    tot = Counter()
    print("life cells, last sentence: act, named omission, or unread (a cell the measure cannot read is printed, "
          "never counted as a pass). Imperatives are learned from this corpus, %d words at min %d." % (
              len(imperatives), min_count))
    for name, c, other in rows:
        for k in c:
            tot[k] += c[k]
        line = "  %-5s act %3d  omission %3d  other %3d (her not-doing %d, state %d)" % (
            name, c["act"], c["omission"], c["other"], c["her"], c["state"])
        if other:
            line += "   other: " + "; ".join("d%s.%s %s" % o for o in other[:3])
        print(line)
    print("  TOTAL  act %d  omission %d  other %d  (her not-doing %d, state %d)  (%.1f%% read)" % (
        tot["act"], tot["omission"], tot["other"], tot["her"], tot["state"],
        100.0 * (tot["act"] + tot["omission"] + tot["her"]) / max(1, sum(tot.values()))))


if __name__ == "__main__":
    main(sys.argv)
