# -*- coding: utf-8 -*-
"""actfam - how many different acts a cycle has, not just whether it has one.

1971 measured clean on every dice: 0 cells at 0.40 against the nearest trait, every pair inside its decan
under 0.42 - and the reader still found nine decans wrong. The reason is that 37 of its 108 cells ran on
two acts: twenty on putting the figure in writing and leaving it where they will find it, seventeen on
saying the number out loud. The nouns change, the verb does not, and no similarity measure can see two
cells that share a verb and nothing else.

So this counts the leading verb of each cell's final sentence and prints:
  * the distinct verbs with their counts, the top five first and then the whole list;
  * the share of cells sitting on the top two verbs, which is the number that matters - a cycle where two
    verbs cover a third of the cells reads flat however varied its nouns are;
  * the cells whose LAST SENTENCE is not an act, with their text, so a wrong classification can be
    argued with rather than silently counted. The label matters: a cell that opens on the act and closes
    on the observation has an act - it is the no-instruction third the reader blessed - so this counts
    endings, not cells without a move.

Print only, never blocking. A count whose verb list is hidden is the same fault as a digest nobody can
reproduce.

Usage: python3 tools/qa_actfam.py [--file en_m47] [--full]
"""
import argparse, collections, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, qa_acts

SLOTS = ("work", "love", "pressure")
AR_DIAC = re.compile(r"[\u064b-\u0652\u0670\u0640]")
AR_NORM = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})


def leading(text, lang):
    """The verb that leads the cell's last sentence, normalised; '' when there is none."""
    s = qa_acts.last_sentence(text)
    words = [w for w in re.split(r"\s+", s.strip()) if w]
    if lang == "en":
        words = [w.lower().strip(".,;:!?\"'()") for w in words]
        while words and words[0] in qa_acts.EN_LEAD:
            words.pop(0)
        return words[0] if words else ""
    words = [AR_DIAC.sub("", w).translate(AR_NORM).strip("،.,؟!:؛\"'()") for w in words]
    while words and words[0] in qa_acts.AR_LEAD:
        words.pop(0)
    return words[0] if words else ""


def measure(data, lang):
    verbs = collections.Counter()
    ends_observation = []
    cells = 0
    for i in range(36):
        dec = data.get(str(i)) or data.get(i) or {}
        life = (dec.get("detail") or {}).get("life") or {}
        for slot in SLOTS:
            got = life.get(slot)
            text = got.get("f") if isinstance(got, dict) else ""
            if not isinstance(text, str) or not text.strip():
                continue
            cells += 1
            if not qa_acts.has_act(text, lang):
                ends_observation.append((i, slot, text))
                continue
            v = leading(text, lang)
            verbs[v or "(none)"] += 1
    top = verbs.most_common()
    top_two = sum(n for _, n in top[:2])
    return {"verbs": top, "distinct": len(top), "cells": cells, "top_two": top_two,
            "top_two_share": (top_two / cells) if cells else 0.0, "noact": ends_observation}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file")
    ap.add_argument("--full", action="store_true")
    a = ap.parse_args()
    comp = common.load(os.path.join(common.CONTENT, "complete.json"))
    for lang in ("en", "ar", "arz"):
        for cycle in sorted(comp.get(lang, [])):
            name = "%s_m%02d" % (lang, cycle)
            if a.file and name != a.file:
                continue
            data = json.load(open(common.content_path(lang, cycle), encoding="utf-8"))
            got = measure(data, lang)
            print("%-8s %d distinct verbs over %d cells; top two %d (%.0f%%); %d end without an act"
                  % (name, got["distinct"], got["cells"], got["top_two"],
                     got["top_two_share"] * 100, len(got["noact"])))
            print("   top five: " + ", ".join("%s %d" % (v, n) for v, n in got["verbs"][:5]))
            if a.full:
                print("   all verbs: " + ", ".join("%s %d" % (v, n) for v, n in got["verbs"]))
                for i, slot, text in got["noact"]:
                    print("   ends without an act d%d %s: %s" % (i, slot, text[:150]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
