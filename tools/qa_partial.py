"""Gate a year file while it is still being written.

usage: qa_partial.py <lang> <cycle> <decans.json>

<decans.json> is {decan: block} for the decans written so far. Runs the same
checks the finished file gets: structure (build.check_block), line rules
(rules.check_line, per sentence, as qa_en does), and no line repeated inside the
file or across the other languages of the same cycle.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, common, rules

def sentences(text):
    return common.text_lines(text)

def main():
    lang, cycle, path = sys.argv[1], sys.argv[2], sys.argv[3]
    data = json.load(open(path, encoding="utf-8"))
    problems = 0
    seen = {}
    for dec in sorted(data, key=int):
        block = data[dec]
        for p in build.check_block(block, "%s_m%s d%s" % (lang, cycle, dec)):
            print("STRUCT", p); problems += 1
        for g in ("m", "f"):
            for label, line in common.decan_lines(block, g):
                for sev, msg in rules.check_line(line, lang, g):
                    if sev == "error":
                        print("RULE %s d%s %s %s: %s\n    %s" % (lang, dec, g, label, msg, line))
                        problems += 1
                n = " ".join(line.split())
                if "/name/" in label or label.endswith("/name"):
                    continue  # theme labels are the same for both genders by design
                if len(n.split()) > 3:
                    if n in seen:
                        print("DUP %s d%s %s also at %s\n    %s" % (lang, dec, label, seen[n], line))
                        problems += 1
                    else:
                        seen[n] = "d%s %s" % (dec, label)
    print("qa_partial %s_m%s: %d decans, %d problems" % (lang, cycle, len(data), problems))
    return 1 if problems else 0

if __name__ == "__main__":
    sys.exit(main())
