# -*- coding: utf-8 -*-
"""qa_mirror - his cell and her cell in the same slot, clause by clause.

THE FAULT THIS EXISTS FOR (the reader, 2 Jan 06:19). A trait pair where his sentence and hers share
a clause, and a pass took the currency out of both without separating them:

  HIS  "You know the cost of a thing and you say it straight."
  HER  "You know the cost of a thing and you give the figure."      the shared half is untouched

  HIS  "You know what things cost."
  HER  "You know what things cost, to the smallest part."           hers is his sentence with a tail

A word-level scanner cannot see it, because the fault is a structure and the word it was looking for
has gone. The measure is the same one the pass uses to stop a substitution closing a pair: the
longest run of consecutive words the two cells share. Three words is a clause; four is a sentence
starting to repeat.

  python3 tools/qa_mirror.py --all                  # every English register
  python3 tools/qa_mirror.py --diff 546c4d2         # only registers whose bytes changed since a rev
  python3 tools/qa_mirror.py --all --min 4          # only the longer runs

It reports; it does not decide. A shared clause can be the section's own frame ("At work you ..."),
which is why the first run of each cell is listed separately as a frame and not counted.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")
STOP = set("a an the and or but to of in on at for with from by as is are was were be been being "
           "you your it its that this these those he him his she her they them their i me my we us our "
           "not no do does did have has had will would can could so if then than there here what which "
           "who whom when where how all any each every some none one two three".split())


def words(text):
    return re.findall(r"[a-z']+", (text or "").lower())


def pairs(data):
    """(slot, his, hers) for every cell that carries both columns."""
    for decan, cell in data.items():
        det = (cell or {}).get("detail") or {}
        for sec in ("traits", "chals", "boosts"):
            for i, it in enumerate(det.get(sec) or []):
                if isinstance(it, dict) and isinstance(it.get("m"), str) and isinstance(it.get("f"), str):
                    yield decan, "%s[%d]" % (sec, i), it["m"], it["f"]
        life = det.get("life") or {}
        for sec in ("work", "love", "pressure"):
            v = life.get(sec)
            if isinstance(v, dict) and isinstance(v.get("m"), str) and isinstance(v.get("f"), str):
                yield decan, "life." + sec, v["m"], v["f"]


def content(run):
    return [w for w in run if w not in STOP and len(w) > 2]


def shared(hers, his, n):
    """The longest run of n+ consecutive words her cell shares with his, and where it starts.

    A mid-sentence run needs two content words: three or four words of grammar is how English is
    built, not a copy. An OPENING run needs only one, because two cells that open on the same four
    words open the same way whatever the rest does - "You know what a thing is worth" against "You
    know what a press is worth" was one of the reader's eight, and its shared run carries a single
    content word ("know").
    """
    a, b = words(hers), words(his)
    for size in range(min(len(a), len(b)), n - 1, -1):
        for i in range(len(a) - size + 1):
            run = a[i:i + size]
            need = 1 if i == 0 else 2
            if len(content(run)) < need:
                continue
            for j in range(len(b) - size + 1):
                if b[j:j + size] == run:
                    if i == 0 and j != 0 and len(content(run)) < 2:
                        continue
                    return size, i, j, " ".join(run)
    return 0, -1, -1, ""


OPEN_N = 6          # words of the opening compared
OPEN_DICE = 0.80    # two cells that open on the same six words this closely open the same way
COVER = 0.60        # a shared run covering this much of the shorter cell is that cell, not a copy of it


def opening_dice(hers, his):
    a, b = words(hers)[:OPEN_N], words(his)[:OPEN_N]
    if not a or not b:
        return 0.0
    from collections import Counter
    common = sum((Counter(a) & Counter(b)).values())
    return 2.0 * common / (len(a) + len(b))


def scan(path, n=3, frames=True):
    """Two shapes, because the reader's eight were two shapes:

      OPENS  the two cells open on the same words - "A challenge gets you moving" against "A
             challenge gets you moving faster". The shared run is the opening, whatever follows.
      CARRIES the shared run covers most of the shorter cell - hers is his sentence with a tail
             ("You know what things cost, to the smallest part").

    A life cell's opening frame ("In the worst week") is the section's label and is excluded: it is
    shared by every register by design (Main, 29 Dec 12:40).
    """
    data = json.load(open(path, encoding="utf-8"))
    hits, frame_hits = [], []
    for decan, slot, his, hers in pairs(data):
        size, i, j, run = shared(hers, his, n)
        is_life = slot.startswith("life.")
        if size and i == 0 and j == 0 and frames and is_life:
            frame_hits.append((decan, slot, size, run))
            continue
        covers = bool(size) and size >= min(len(words(hers)), len(words(his))) * COVER
        opens = bool(size) and i == 0 and j == 0
        if not (covers or opens):
            continue
        why = []
        if opens:
            why.append("same opening %d words" % size)
        if covers:
            why.append("carries %d of %d" % (size, min(len(words(hers)), len(words(his)))))
        hits.append((decan, slot, size, run or " ".join(words(hers)[:OPEN_N]), i, j, his, hers, ", ".join(why)))
    return hits, frame_hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--diff", metavar="REV", help="only registers whose file changed since REV")
    ap.add_argument("--min", type=int, default=4)
    ap.add_argument("--frames", action="store_true", help="print the shared-opening frames too")
    a = ap.parse_args()
    paths = sorted(p for p in __import__("glob").glob(os.path.join(CONTENT, "en_m*.json")))
    if a.diff:
        changed = subprocess.run(["git", "diff", "--name-only", a.diff, "--", "app/content"],
                                 cwd=os.path.dirname(HERE), capture_output=True, text=True).stdout.split()
        keep = {os.path.basename(p) for p in changed}
        paths = [p for p in paths if os.path.basename(p) in keep]
    if not (a.all or a.diff):
        ap.error("give --all or --diff REV")
    total = 0
    regs = 0
    for p in paths:
        hits, frames = scan(p, a.min, True)
        if hits:
            regs += 1
            print("%s  %d cell pair(s) sharing %d+ consecutive words" % (os.path.basename(p), len(hits), a.min))
            for decan, slot, size, run, i, j, his, hers, why in sorted(hits, key=lambda h: (-h[2], h[0])):
                print("  d%-3s %-12s %s  %r" % (decan, slot, why, run))
                print("     HIS : %s" % his[:120])
                print("     HER : %s" % hers[:120])
            total += len(hits)
        if a.frames and frames:
            for decan, slot, size, run in frames:
                print("  FRAME d%-3s %-12s %d words %r" % (decan, slot, size, run))
    print("TOTAL %d pair(s) in %d register(s), %d+ consecutive words" % (total, regs, a.min))


if __name__ == "__main__":
    sys.exit(main())
