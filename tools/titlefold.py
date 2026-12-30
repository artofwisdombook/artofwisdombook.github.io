#!/usr/bin/env python3
"""titlefold - the one Arabic decan-title check in the tree.

The fault it exists for: her decan title is his title with the gender moved - "الذي يُقال عنه متهور"
against "التي يُقال عنها متهورة". The content-word dice cannot see it (on a short title the gendered
words ARE the title, so the pair scores 0.33), and plain string identity cannot see it either. So both
titles are folded down to the words that do not carry gender and compared as multisets.

The fold is the MSA lane's, adopted 30 Dec 23:23 as the only fold in the tree, after mine was measured
against it over the corpus: mine stripped ـها only on words longer than four letters, so عنها never met
عنه, and the whole pronoun-moved class read clean - 499 cells against 966.

Used by build.py's gate and by tools/qa_title.py. A lane must run this, not a copy of it.

    python3 tools/titlefold.py app/content/ar_m14.json
    python3 tools/titlefold.py --all --count
"""
import json, os, re, sys
from collections import Counter

_MARKS = re.compile(r"[\u064B-\u0652]")


def fold(t):
    """Fold one word. Order matters in one place: the ـين test runs before any prefix strip, or
    تذهبين loses its ت and the test can never fire."""
    t = _MARKS.sub("", t or "")
    t = t.replace("التي", "الذي").replace("هي", "هو").replace("هذه", "هذا")
    if len(t) > 3 and t.endswith("ين") and (t[:1] in ("ت", "ي") or t[:2] == "ست"):
        t = t[:-2]
    if t[:2] in ("ست", "سي"):
        t = t[1:]
    if len(t) > 2 and t[:1] in ("ت", "ي"):
        t = t[1:]
    t = t.replace("ة", "").replace("اء", "ا")
    if t.endswith("ها") and len(t) > 3:
        t = t[:-2] + "ه"
    for suf in ("ون", "ات"):
        if t.endswith(suf) and len(t) > 3:
            t = t[:-2]
    return t


def words(s):
    return Counter(w for w in (fold(x) for x in re.findall(r"[\u0621-\u064A]+", s or "")) if len(w) > 1)


def copy(a, b):
    """True when her title is his title with the gender moved."""
    A, B = words(a), words(b)
    return bool(A) and A == B


def check(path):
    with open(path) as fh:
        data = json.load(fh)
    hits = []
    for d in sorted([k for k in data if k.isdigit()], key=int):
        nm = (data[d] or {}).get("name") or {}
        m, f = nm.get("m") or "", nm.get("f") or ""
        if m and f and copy(m, f):
            hits.append((d, m, f))
    return hits


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("-")]
    counts_only = "--count" in argv
    if "--all" in argv:
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "content")
        args = sorted(os.path.join(root, b) for b in os.listdir(root)
                      if b.startswith(("ar_m", "arz_m")) and b.endswith(".json"))
    if not args:
        print(__doc__)
        return 2
    total = bad = 0
    for path in args:
        hits = check(path)
        total += len(hits)
        if hits:
            bad += 1
        print("%s: %d of 36 decan titles are his with the gender moved" % (os.path.basename(path)[:-5], len(hits)))
        if hits and not counts_only:
            for d, m, f in hits:
                print("   d%s  his:  %s" % (d, m))
                print("        hers: %s" % f)
    print("total %d title(s) in %d file(s)" % (total, bad))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
