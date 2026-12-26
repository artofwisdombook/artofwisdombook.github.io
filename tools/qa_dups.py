"""Gate: duplicate lines.

  * inside one decan, a line must not be shared between the male and the female reading
  * inside one content file, a line must not repeat across decans
  * across exact-date readings, no line may be shared between two dates
    (two dates must never share a sentence)
"""
import sys
from collections import defaultdict

import common


def norm(line):
    return " ".join(line.split()).strip(" .!؟?،,").strip()


def main():
    problems = 0
    # legacy files repeat lines freely; only the file named on the command line
    # (and the date readings) are held to zero duplicates
    scope = sys.argv[1] if len(sys.argv) > 1 else None

    # 1 + 2: content files
    for lang in common.LANGS:
        for cycle in common.CYCLES:
            if scope and scope != "%s_m%d" % (lang, cycle):
                continue
            try:
                data = common.load_content(lang, cycle)
            except FileNotFoundError:
                continue
            seen = defaultdict(set)
            for decan in sorted(data, key=lambda x: int(x)):
                block = data[decan]
                gl = common.gender_lines(block)
                mset = {norm(t) for l, t in gl["m"] if "themes" not in l.lower()}
                fset = {norm(t) for l, t in gl["f"] if "themes" not in l.lower()}
                shared = mset & fset
                for line in sorted(shared):
                    print("PROBLEM %s_m%d decan %s: same line in both genders: %s" % (lang, cycle, decan, line))
                    problems += 1
                for line in mset | fset:
                    seen[line].add(decan)
            for line, decans in seen.items():
                if len(decans) > 1:
                    print("PROBLEM %s_m%d: line in decans %s: %s" % (lang, cycle, sorted(decans, key=int), line))
                    problems += 1

    # 3: exact dates
    dates = common.load_dates()
    owners = defaultdict(set)
    for key, entry in dates.items():
        for lang in ("arz", "ar", "en"):
            block = entry.get(lang)
            if not isinstance(block, dict):
                continue
            for g in ("m", "f"):
                for label, text in common.decan_lines(block, g):
                    if "themes" in label.lower():
                        continue  # short section labels, meant to repeat
                    owners[norm(text)].add(key)
    for line, keys in owners.items():
        if len(keys) > 1:
            print("PROBLEM dates %s share a line: %s" % (sorted(keys), line))
            problems += 1

    print("qa_dups: %d problems" % problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
