# -*- coding: utf-8 -*-
"""qa_selfcopy - one card repeating itself: the same sentence twice in one column of one decan.

THE FAULT (Main, 2 Jan 2027, from the en_m00 pass). His boosts[0] was verbatim his own traits[3]. It was
found by a reader and by nothing else, because every duplicate check we own compares across a boundary
that this fault sits inside of:

  qa_dups       one decan: his line against HERS (a cross-column copy)
                one file:  a line repeated ACROSS DECANS
  qa_dup        a draft against a reference YEAR
  qa_actscreen  her cell against his, in the same slot

None of them compares one column of one decan with ITSELF across sections. A card that says the same
thing in traits and again in boosts is a card with one fewer idea, and it reads as padding.

This is a REPORT, never a gate. Some repeats are legitimate - a section may deliberately restate the
card's own act - so the reader decides; the tool orders the reading and prints the pair.

  python3 tools/qa_selfcopy.py              # every register, worst first
  python3 tools/qa_selfcopy.py --file en_m20
  python3 tools/qa_selfcopy.py --self-test  # known cells, both directions
"""
import argparse, collections, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")
W = re.compile(r"[^\w\u0600-\u06FF]+")
MIN_WORDS = 5


def norm(s):
    return W.sub(" ", (s or "").lower()).strip()


def cells(det, col):
    """(location, text) for every cell of one column of one decan."""
    out = []
    for sec, val in det.items():
        if isinstance(val, dict) and isinstance(val.get(col), str):
            out.append((sec, val[col]))
        elif isinstance(val, list):
            for i, it in enumerate(val):
                if isinstance(it, dict) and isinstance(it.get(col), str):
                    out.append(("%s[%d]" % (sec, i), it[col]))
        elif isinstance(val, dict):
            for sub, g in val.items():
                if isinstance(g, dict) and isinstance(g.get(col), str):
                    out.append(("%s.%s" % (sec, sub), g[col]))
    return out


def scan(D):
    hits = []
    for dk, v in D.items():
        det = (v or {}).get("detail") or {}
        for col in ("f", "m"):
            seen = collections.defaultdict(list)
            for loc, t in cells(det, col):
                n = norm(t)
                if len(n.split()) >= MIN_WORDS:
                    seen[n].append((loc, t))
            for n, where in seen.items():
                if len(where) > 1:
                    hits.append((dk, col, [w[0] for w in where], where[0][1]))
    return hits


SELF_TEST = [
    ("You take the number and pay it the same day.", "You take the number and pay it the same day.", True,
     "the same sentence twice"),
    ("You take the number and pay it the same day.", "You pay it the same day and keep the number.", False,
     "the same words in another order is not a self-copy"),
]


def self_test():
    bad = 0
    print("control: known cells, both directions")
    for a, b, want, why in SELF_TEST:
        got = norm(a) == norm(b) and len(norm(a).split()) >= MIN_WORDS
        ok = got == want
        bad += 0 if ok else 1
        print("  %-4s %-58s got %-5s want %-5s" % ("PASS" if ok else "FAIL", why, got, want))
    print("  %d of %d behaved" % (len(SELF_TEST) - bad, len(SELF_TEST)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--limit", type=int, default=40)
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    paths = sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json")))
    if a.file:
        paths = [p for p in paths if os.path.basename(p)[:-5] == a.file]
    per_file, rows = {}, []
    for p in paths:
        name = os.path.basename(p)[:-5]
        hits = scan(json.load(open(p, encoding="utf-8")))
        if hits:
            per_file[name] = len(hits)
            rows.extend((name,) + h for h in hits)
    print("self-copy - one column of one decan repeating itself across sections, %d+ words" % MIN_WORDS)
    print("a REPORT, never a gate: a section may restate the card's own act, and a reader decides")
    print("scope: %d register(s), %d self-cop(ies) in %d of them" % (len(paths), len(rows), len(per_file)))
    print("")
    print("%-10s %6s" % ("file", "self-copies"))
    for f, n in sorted(per_file.items(), key=lambda kv: (-kv[1], kv[0])):
        print("%-10s %6d" % (f, n))
    print("")
    for name, dk, col, locs, text in rows[:a.limit]:
        print("  %-9s d%-3s %s  %s" % (name, dk, col, " == ".join(locs)))
        print("      %s" % text[:120])
    print("")
    print("TOTAL %d self-cop(ies)" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
