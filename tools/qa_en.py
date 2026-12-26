"""Gate: English reading rules for one cycle file.

usage: qa_en.py <cycle>
"""
import sys

import common
import rules


def main():
    cycle = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    data = common.load_content("en", cycle)
    flags = 0
    errors = 0
    for decan in sorted(data, key=lambda x: int(x)):
        block = data[decan]
        for g in ("m", "f"):
            for label, text in common.decan_lines(block, g):
                for sev, msg in rules.check_line(text, "en", g):
                    flags += 1
                    if sev == "error":
                        errors += 1
                    print("%s en_m%d d%s %s %s\n    %s\n    %s" % (
                        sev.upper(), cycle, decan, g, label, msg, text))
    print("qa_en %d: %d flags, %d errors" % (cycle, flags, errors))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
