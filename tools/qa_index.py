# -*- coding: utf-8 -*-
"""qa_index - a theme that points at a cell that is not there, or misses one that is.

THE FAULT (the cycle-6 lane, 2 Jan 2027). d13's second chalTheme listed index 7 on a card with seven
challenges numbered 0 to 6. An index past the end renders a blank challenge - the reader gets a heading
with nothing under it - and no measure we run looks at the reference at all. This is a different kind of
gap from the self-copy: that one is a cell repeating itself, this one is a pointer to a cell that does
not exist, or a cell no pointer reaches.

WHAT IT CHECKS, per card (one decan of one content file):
  RANGE     every index in chalThemes/themes is an integer inside 0..n-1 for its own section
  DUPES     no index appears twice in one section's themes
  COVERAGE  every cell of the section is referenced by exactly one theme - a cell nothing points at
            renders under no heading
  NAME      every theme carries a name in both columns

  python3 tools/qa_index.py               # every content file, faults first
  python3 tools/qa_index.py --self-test   # known cards, both directions
"""
import argparse, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")
PAIRS = (("chals", "chalThemes"), ("traits", "themes"))


def check_card(det):
    out = []
    for sec, ref in PAIRS:
        cells = det.get(sec)
        themes = det.get(ref)
        if not isinstance(cells, list) or not isinstance(themes, list):
            continue
        n = len(cells)
        seen = []
        for t, th in enumerate(themes):
            name = th.get("name") or {}
            if not isinstance(name, dict) or not (name.get("f") and name.get("m")):
                out.append(("NAME", "%s[%d] has no name in one column" % (ref, t)))
            for i in (th.get("items") or []):
                if not isinstance(i, int) or i < 0 or i >= n:
                    out.append(("RANGE", "%s[%d] points at %r on a card of %d" % (ref, t, i, n)))
                else:
                    seen.append(i)
        dupes = sorted({i for i in seen if seen.count(i) > 1})
        if dupes:
            out.append(("DUPES", "%s: index(es) %s referenced twice" % (ref, dupes[:6])))
        missing = [i for i in range(n) if i not in seen]
        if missing:
            out.append(("COVERAGE", "%s: cell(s) %s under no theme" % (ref, missing[:8])))
    return out


SELF_TEST = [
    ({"chals": [{}, {}], "chalThemes": [{"name": {"f": "a", "m": "b"}, "items": [0, 1]}]}, 0, "a clean card"),
    ({"chals": [{}, {}], "chalThemes": [{"name": {"f": "a", "m": "b"}, "items": [0, 1, 2]}]}, 1,
     "an index past the end"),
    ({"chals": [{}, {}], "chalThemes": [{"name": {"f": "a", "m": "b"}, "items": [0]}]}, 1,
     "a cell under no theme"),
    ({"chals": [{}, {}], "chalThemes": [{"name": {"f": "a", "m": "b"}, "items": [0, 1, 1]}]}, 1,
     "an index twice"),
]


def self_test():
    bad = 0
    print("control: known cards, both directions")
    for card, want_min, why in SELF_TEST:
        got = len(check_card(card))
        ok = (got == 0) if want_min == 0 else (got >= want_min)
        bad += 0 if ok else 1
        print("  %-4s %-28s faults %d, wanted %s" % ("PASS" if ok else "FAIL", why, got,
                                                     "none" if want_min == 0 else "at least %d" % want_min))
    print("  %d of %d behaved" % (len(SELF_TEST) - bad, len(SELF_TEST)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--file")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    paths = sorted(glob.glob(os.path.join(CONTENT, "*.json")))
    if a.file:
        paths = [p for p in paths if os.path.basename(p)[:-5] == a.file]
    rows, cards = [], 0
    for p in paths:
        try:
            D = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        name = os.path.basename(p)[:-5]
        for dk, v in (D.items() if isinstance(D, dict) else []):
            det = (v or {}).get("detail") if isinstance(v, dict) else None
            if not isinstance(det, dict):
                continue
            cards += 1
            for kind, msg in check_card(det):
                rows.append((name, dk, kind, msg))
    print("index check - a theme pointing at a cell that is not there, or missing one that is")
    print("scope: %d card(s) across %d content file(s)" % (cards, len(paths)))
    print("")
    for name, dk, kind, msg in rows[:40]:
        print("  %-9s d%-3s %-9s %s" % (name, dk, kind, msg))
    print("")
    print("TOTAL %d fault(s)" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
