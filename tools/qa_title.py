#!/usr/bin/env python3
"""qa_title - prove one year file's decan titles before you deliver it.

A lane can run this on its own file and see exactly what the gate will say about its titles.
It imports the fold and the comparison from build.py, so there is one fold in the tree and
this tool cannot drift from the gate.

  python3 tools/qa_title.py app/content/ar_m14.json          # one file, or several
  python3 tools/qa_title.py --all                            # every ar and arz file
  python3 tools/qa_title.py --all --count                    # just the per-file counts

Prints every decan where her title is his title with the gender moved, which is the fault
ruled on 30 Dec 20:50, and exits 1 if the file carries any. Exit 0 means the gate will pass
your titles. This checks titles only; it is not a substitute for the gate.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build


def check(path):
    with open(path) as fh:
        data = json.load(fh)
    hits = []
    for d in sorted([k for k in data if k.isdigit()], key=int):
        nm = (data[d] or {}).get("name") or {}
        m, f = nm.get("m") or "", nm.get("f") or ""
        if m and f and build.ar_title_copy(m, f):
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
    total = 0
    bad = 0
    for path in args:
        name = os.path.basename(path)[:-5]
        hits = check(path)
        total += len(hits)
        if hits:
            bad += 1
        print("%s: %d of 36 decan titles are his with the gender moved" % (name, len(hits)))
        if hits and not counts_only:
            for d, m, f in hits:
                print("   d%s  his: %s" % (d, m))
                print("        hers: %s" % f)
    print("total %d title(s) in %d file(s)" % (total, bad))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
