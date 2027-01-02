# -*- coding: utf-8 -*-
"""qa_replace - prove that a file replace changed only the cells it was supposed to change.

WHY THIS EXISTS (Main, 2 Jan 07:18). A lane with no GitHub access sends a rebuilt file; this lane pushes it.
The danger is the exact failure this night has been about: a whole-file replace silently reverting somebody
else's fix, with nobody seeing it happen. So the push is not made on trust. Before the commit, this walks the
file being REPLACED (the served bytes, or any earlier revision) against the file being WRITTEN, field by
field, and:

  * prints every changed field with its before and after, whole;
  * refuses if any changed field is outside the allowed set (default: her love and work cells);
  * refuses if any changed field is in the male column;
  * refuses if the two files disagree on structure (a missing decan, a section that lost entries);
  * prints the sha256 of both, so the record says which bytes were compared.

  python3 tools/qa_replace.py --old /tmp/live/en_m23.json --new /downloads/en_m23.json \
      --allow life.work.f,life.love.f
"""
import argparse
import hashlib
import json
import os
import sys


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk(v, "%s.%s" % (path, k) if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, "%s[%d]" % (path, i))
    elif isinstance(obj, str):
        yield path, obj


def shape(obj, path="", out=None):
    """The set of every path in the file, so a lost section is visible even when no string differs."""
    if out is None:
        out = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            shape(v, "%s.%s" % (path, k) if path else str(k), out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            shape(v, "%s[%d]" % (path, i), out)
    else:
        out.add(path)
    return out


def class_of(path):
    """The field class of a leaf, with the decan and the slot index kept, for the allow rule."""
    parts = path.split(".")
    return parts


def allowed(path, allow):
    """True when the leaf is inside one of the allowed classes, e.g. 'life.work.f'.

    The first version of this refused every allowed field, because it only handled one- and two-segment
    classes and the classes it was given have three. A guard that refuses the right answer is as useless as
    one that never fires, and only running it on a case whose answer is known shows which you have."""
    return any(path.endswith("." + a) for a in allow)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", required=True, help="the file being replaced (served bytes or a revision)")
    ap.add_argument("--new", required=True, help="the file being written")
    ap.add_argument("--allow", default="life.work.f,life.love.f")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    allow = [x.strip() for x in a.allow.split(",") if x.strip()]
    old = json.load(open(a.old, encoding="utf-8"))
    new = json.load(open(a.new, encoding="utf-8"))
    print("OLD %s  sha256 %s" % (a.old, sha(a.old)))
    print("NEW %s  sha256 %s" % (a.new, sha(a.new)))
    print("ALLOWED TO CHANGE: %s" % ", ".join(allow))
    so, sn = shape(old), shape(new)
    lost = sorted(so - sn)
    gained = sorted(sn - so)
    od, nd = dict(walk(old)), dict(walk(new))
    changed = [(k, od.get(k, ""), nd.get(k, "")) for k in nd if od.get(k) != nd.get(k)]
    print("")
    print("STRUCTURE: %d leaf path(s) in the old file, %d in the new; %d lost, %d gained"
          % (len(so), len(sn), len(lost), len(gained)))
    for k in lost[:20]:
        print("  LOST    %s" % k)
    for k in gained[:20]:
        print("  GAINED  %s" % k)
    print("")
    print("CHANGED: %d field(s)" % len(changed))
    bad = []
    for k, o, n in changed:
        ok = allowed(k, allow)
        male = k.endswith(".m")
        if not ok or male:
            bad.append(k)
        if not a.quiet:
            print("  %-40s %s" % (k, "OK" if ok and not male else "REFUSED"))
            print("      BEFORE: %s" % o)
            print("      AFTER:  %s" % n)
    print("")
    if lost or gained:
        print("REFUSED: the structure differs. A file replace that loses or gains a leaf is not a cell rewrite.")
        return 1
    if bad:
        print("REFUSED: %d change(s) outside the allowed set or in the male column: %s"
              % (len(bad), ", ".join(sorted(bad)[:10])))
        return 1
    print("PASS: every changed field is inside %s, none is in the male column, and the structure is identical."
          % ", ".join(allow))
    return 0


if __name__ == "__main__":
    sys.exit(main())
