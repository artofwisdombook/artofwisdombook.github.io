# -*- coding: utf-8 -*-
"""sheetcollide - do two entries in the sheet give the same act, quality or remedy in different words?

THE CHECK NOBODY HAD RUN (Main, 1 Jan 19:12). Decans 09 and 15 both carried a "finish one open thing" remedy, so a
reader moving from one card to the next heard the same advice twice - and that is the sheet's doing, in every one of
the thirty registers written from it. Then decans 05 and 28 turned out to carry the same remedy in two wordings.
Neither collision is visible in a single card: it only appears when a reader moves between cards, which is what a
reader does.

Reported as pairs with scores, worst first, for each field the sheet carries. THE JUDGEMENT IS A READER'S: two
decans may legitimately share a quality - only the act may not be shared - so this prints and does not block.
Run it after every amendment to the sheet.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qa_copydice, qa_leafdice

SHEET = os.path.join(HERE, "DECAN_SHEET.md")
FIELDS = (("act", r"^\*\*The one act\.\*\*\s*(.+)$"),
          ("quality", r"^\*\*The quality\.\*\*\s*(.+)$"),
          ("remedy", r"^\*\*The use and the remedy\.\*\*\s*(.+)$"),
          ("object", r"^\*\*The object\.\*\*\s*(.+)$"),
          ("trap", r"^\*\*The trap\.\*\*\s*(.+)$"))
HEAD = re.compile(r"^## (\d\d) · (.+)$", re.M)


def entries():
    text = open(SHEET, encoding="utf-8").read()
    heads = [(m.start(), int(m.group(1)), m.group(2).strip()) for m in HEAD.finditer(text)]
    out = []
    for n, (pos, num, name) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(text)
        block = text[pos:end]
        row = {"decan": num, "name": name}
        for key, pat in FIELDS:
            m = re.search(pat, block, re.M)
            if m:
                row[key] = m.group(1).strip()
        out.append(row)
    return out


def pairs(rows, key, cut=0.30):
    got = []
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            a, b = rows[i].get(key), rows[j].get(key)
            if not a or not b:
                continue
            v = qa_copydice.dice(qa_leafdice.words_strict(a, "en"), qa_leafdice.words_strict(b, "en"))
            if v >= cut:
                got.append((round(float(v), 2), rows[i]["decan"], rows[j]["decan"], a, b))
    got.sort(reverse=True)
    return got


def main():
    rows = entries()
    print("sheet collision check - %d entries, %s" % (len(rows), os.path.basename(SHEET)))
    for key, _ in FIELDS:
        got = pairs(rows, key)
        print("")
        print("%s: %d pair(s) at 0.30 or above" % (key, len(got)))
        for v, a, b, ta, tb in got[:8]:
            print("  %.2f  d%d / d%d" % (v, a, b))
            print("      d%d: %s" % (a, ta[:160]))
            print("      d%d: %s" % (b, tb[:160]))


if __name__ == "__main__":
    main()
