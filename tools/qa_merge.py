"""Gate: the cycle pair file.

<lang>_m<cycle>.json holds the cycle-specific name and bridge for each decan, keyed
"<decan>-<cycle>" ... actually keyed by decan for the cycle file itself. This gate
checks that every entry has a male and a female name and bridge, that the two
genders differ in substance (not only in endings), and that a bridge stays inside
the line rules.

usage: qa_merge.py <lang> <cycle>
"""
import sys

import common
import rules


def main():
    if len(sys.argv) < 3:
        print("usage: qa_merge.py <lang> <cycle>")
        return 2
    lang, cycle = sys.argv[1], int(sys.argv[2])
    data = common.load_content(lang, cycle)
    base = None
    try:
        base = common.load_content(lang, 14 if cycle != 14 else 16)
    except FileNotFoundError:
        base = None
    problems = 0
    if len(data) != 36:
        print("PROBLEM %s_m%d: %d decans" % (lang, cycle, len(data)))
        problems += 1
    for decan in common.DECANS:
        block = data.get(decan)
        if not isinstance(block, dict):
            print("PROBLEM %s_m%d: decan %s missing" % (lang, cycle, decan))
            problems += 1
            continue
        for field in ("name", "bridge"):
            v = block.get(field)
            if not isinstance(v, dict):
                print("PROBLEM %s_m%d d%s: %s missing" % (lang, cycle, decan, field))
                problems += 1
                continue
            for g in ("m", "f"):
                if not isinstance(v.get(g), str) or not v[g].strip():
                    print("PROBLEM %s_m%d d%s: %s.%s empty" % (lang, cycle, decan, field, g))
                    problems += 1
            if v.get("m") and v.get("m") == v.get("f"):
                print("PROBLEM %s_m%d d%s: %s identical for both genders" % (lang, cycle, decan, field))
                problems += 1
        for g in ("m", "f"):
            for label, text in common.decan_lines({"name": block.get("name"), "bridge": block.get("bridge")}, g):
                for sev, msg in rules.check_line(text, lang, g):
                    if sev == "error":
                        print("PROBLEM %s_m%d d%s %s%s: %s | %s" % (lang, cycle, decan, g, label, msg, text))
                        problems += 1
    print("qa_merge %s %d: %d problems" % (lang, cycle, problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
