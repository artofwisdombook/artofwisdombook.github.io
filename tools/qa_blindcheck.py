# -*- coding: utf-8 -*-
"""qa_blindcheck - is a candidate blind sheet actually blind?

    python3 tools/qa_blindcheck.py <file.md>        exits 0 when the file is blind, 1 when it leaks

WHAT IT ASKS, and it is the only question worth asking: is there anywhere in this file a decan name or number
sitting next to an act that is not inside that decan's own entry? A reader holding such a file does not have to
know what a card is about - they find the row whose act looks most like the card, and the test stops measuring
discrimination and starts measuring lookup.

WHY IT IS A SCRIPT AND NOT A PARAGRAPH (Main, 1 Jan 17:21). On the first blind run the entries had been stripped
of their objects and were clean, and the test still came back 36 of 36 - void, because a summary table at the back
carried the number, the name, the quality, the act and the object for all thirty-six. A grep for decan names would
have passed that file. So the check has to fail on the case that actually happened: it looks at every line OUTSIDE
an entry, not at the part somebody edited.

WHAT IS ALLOWED INSIDE AN ENTRY, and must be kept: the opposite, the two decans either side, the trap. Those tell a
reader what a card is NOT, which is the discrimination the test exists to measure.

WHAT IT FLAGS: any line outside the entry block that carries a decan number with a decan name, and any table row
outside the entry block that starts with a decan number - i.e. the summary tables. It does not try to judge prose.
"""
import re
import sys

ENTRY = re.compile(r"^##\s+(\d{2})\s*[·.\-]\s*(.+?)\s*$")
TABLE_ROW = re.compile(r"^\|\s*(\d{2})\s*\|")


def read(path):
    return open(path, encoding="utf-8").read().splitlines()


def entries(lines):
    """{number: (name, start_line, end_line)} for every '## NN · Name' block."""
    out = {}
    marks = []
    for i, ln in enumerate(lines):
        m = ENTRY.match(ln)
        if m:
            marks.append((i, m.group(1), m.group(2)))
    # an entry ends at the NEXT '## ' heading of any kind, not at the next entry heading: the summary table sits
    # under its own '## ' heading after the last entry, and a boundary that only follows entries swallows it.
    heads = [i for i, ln in enumerate(lines) if ln.startswith("## ")]
    for i, num, name in marks:
        nxt = [h for h in heads if h > i]
        out[num] = (name, i, nxt[0] if nxt else len(lines))
    return out


def in_entry(idx, ents):
    return any(start <= idx < end for _, start, end in ents.values())


def check(path):
    lines = read(path)
    ents = entries(lines)
    if len(ents) < 30:
        return ["only %d entry headings found - is this the sheet at all?" % len(ents)]
    names = {num: name for num, (name, _, _) in ents.items()}
    leaks = []
    for i, ln in enumerate(lines):
        if in_entry(i, ents):
            continue
        num = None
        m = TABLE_ROW.match(ln)
        if m:
            num = m.group(1)
        if num is None:
            continue
        has_name = any(nm.split()[0].lower() in ln.lower() for nm in names.values() if nm)
        if has_name or ln.count("|") >= 5:
            leaks.append("line %d: a decan row outside its entry - %s" % (i + 1, ln.strip()[:100]))
    # a decan name and a decan number on the same line outside any entry is the same leak in prose form
    for i, ln in enumerate(lines):
        if in_entry(i, ents):
            continue
        if re.search(r"\b\d{2}\b", ln) and any(nm and nm.lower() in ln.lower() for nm in names.values()):
            msg = "line %d: a decan name beside a decan number outside its entry - %s" % (i + 1, ln.strip()[:100])
            if msg not in leaks:
                leaks.append(msg)
    return leaks


def main(argv):
    if len(argv) < 2:
        print(__doc__.strip().splitlines()[2])
        return 2
    path = argv[1]
    leaks = check(path)
    if leaks:
        print("BLIND CHECK: FAIL - %s is not blind. %d leak(s):" % (path, len(leaks)))
        for l in leaks[:40]:
            print("  " + l)
        print("  strip the summary and opposites tables in full, keep every cross-reference inside the entries,")
        print("  then run this again before sending the file to a reader.")
        return 1
    print("BLIND CHECK: pass - %s carries no decan name or number beside an act outside its own entry." % path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
