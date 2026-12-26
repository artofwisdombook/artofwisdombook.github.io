"""Gate: line rules on a corpus file. usage: qa_read.py <lang> <cycle>"""
import sys
import common
import rules

lang = sys.argv[1] if len(sys.argv) > 1 else "ar"
cycle = int(sys.argv[2]) if len(sys.argv) > 2 else 14
data = common.load_content(lang, cycle)
flags = errors = 0
for decan in sorted(data, key=lambda x: int(x)):
    for g in ("m", "f"):
        for label, text in common.decan_lines(data[decan], g):
            for sev, msg in rules.check_line(text, lang, g):
                flags += 1
                if sev == "error":
                    errors += 1
                print("%s %s_m%d d%s %s %s %s\n    %s" % (sev.upper(), lang, cycle, decan, g, label, msg, text))
print("qa_read %s %d: %d flags, %d errors" % (lang, cycle, flags, errors))
sys.exit(1 if errors else 0)
