"""Gate: repetition between combinations.

The rule: every combination has its own traits. A sentence, an image or an
action may repeat only where two combinations genuinely share it. Everything
else must differ - the advice, the boosts and the steps included.

Three passes:
  1. exact prose lines shared between two different decans of one year -> PROBLEM
  2. two decans whose prose is largely the same (high line overlap)     -> WARN
  3. the same decan across 1998 and 2000, shared lines                  -> INFO
     (the two years are different combinations, so a shared line is still
     worth seeing, but the pair is reported separately)

Theme names and challenge-theme labels are exempt: they are section labels.
usage: qa_rep.py <lang> <cycle>
"""
import sys
from collections import defaultdict
from itertools import combinations

import common


def norm(line):
    return " ".join(line.split()).strip(" .!؟?،,").strip()


def prose_lines(block, gender):
    return {norm(t) for label, t in common.decan_lines(block, gender)
            if "themes" not in label.lower() and norm(t)}


def main():
    lang = sys.argv[1] if len(sys.argv) > 1 else "arz"
    cycle = int(sys.argv[2]) if len(sys.argv) > 2 else 14
    data = common.load_content(lang, cycle)
    problems = warns = 0

    per_decan = {}
    for decan in data:
        lines = prose_lines(data[decan], "m") | prose_lines(data[decan], "f")
        per_decan[decan] = lines

    # 1: exact shared lines between decans
    for a, b in combinations(sorted(per_decan, key=int), 2):
        shared = per_decan[a] & per_decan[b]
        if shared:
            problems += len(shared)
            for line in sorted(shared):
                print("PROBLEM %s_m%d decans %s and %s share: %s" % (lang, cycle, a, b, line))

    # 2: decans that are largely the same reading
    for a, b in combinations(sorted(per_decan, key=int), 2):
        A, B = per_decan[a], per_decan[b]
        if not A or not B:
            continue
        j = len(A & B) / float(len(A | B))
        if j >= 0.25:
            warns += 1
            print("WARN %s_m%d decans %s and %s overlap %.0f%%" % (lang, cycle, a, b, j * 100))

    # 3: the same decan in the other year
    other = 16 if cycle == 14 else 14
    try:
        data2 = common.load_content(lang, other)
    except FileNotFoundError:
        data2 = {}
    for decan in sorted(set(data) & set(data2), key=int):
        lines2 = prose_lines(data2[decan], "m") | prose_lines(data2[decan], "f")
        shared = per_decan[decan] & lines2
        if shared:
            print("INFO %s decan %s shares %d lines across years %d and %d" % (
                lang, decan, len(shared), cycle, other))
            for line in sorted(shared)[:3]:
                print("     %s" % line)

    print("qa_rep %s %d: %d shared-line problems, %d overlap warnings" % (lang, cycle, problems, warns))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
