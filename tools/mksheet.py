# -*- coding: utf-8 -*-
"""mksheet - the before/after sheet, with the AFTER column READ OUT OF THE TREE.

WHY THIS EXISTS (Main, 2 Jan 06:59). A v708 sheet row said the AFTER was "the shopping is £11" while the
shipped bytes said "the shopping is 11": the before column had been read from the previous ship and the after
column had been typed by whoever made the change. A sheet whose after column is typed is half a record, and
the row it was wrong on was the row where a judgement call had been made and the record mattered most.

So the AFTER is never written by hand. This reads the base revision and the after revision (or the working
tree) and prints what each one actually holds, one row per changed field, whole field, no fragments.

  python3 tools/mksheet.py --base 1588aed --after 1a5cb8d --title "v708" --out /downloads/v708-vocab.md
  python3 tools/mksheet.py --base HEAD --title "the working tree" --out /tmp/sheet.md
"""
import argparse
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "app", "content")


def load(rev, rel):
    if rev in (None, "", "tree", "worktree"):
        return json.load(open(os.path.join(ROOT, rel), encoding="utf-8"))
    raw = subprocess.check_output(["git", "-C", ROOT, "show", "%s:%s" % (rev, rel)])
    return json.loads(raw.decode("utf-8"))


def walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk(v, "%s.%s" % (path, k) if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, "%s[%d]" % (path, i))
    elif isinstance(obj, str):
        yield path, obj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--after", default="tree")
    ap.add_argument("--title", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--files", default="en_*.json,dates.json,rel.json")
    a = ap.parse_args()
    rels = []
    for pat in a.files.split(","):
        rels += [os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(CONTENT, pat)))]
    rows = []
    for rel in rels:
        try:
            old = load(a.base, rel)
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue
        try:
            new = load(a.after, rel)
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue
        od, nd = dict(walk(old)), dict(walk(new))
        for k in nd:
            if od.get(k) != nd.get(k):
                rows.append((os.path.basename(rel), k, od.get(k, ""), nd.get(k, "")))
    out = ["# %s - %d changed field(s)\n" % (a.title, len(rows)),
           "BEFORE: read out of %s. AFTER: read out of %s. Neither column is typed; both are read.\n"
           % (a.base, a.after if a.after != "tree" else "the working tree")]
    for reg, field, old, new in rows:
        out += ["### %s %s" % (reg, field), "BEFORE: %s" % old, "AFTER:  %s\n" % new]
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("%s: %d changed field(s) written from %s to %s" % (a.out, len(rows), a.base, a.after))
    return 0


if __name__ == "__main__":
    sys.exit(main())
