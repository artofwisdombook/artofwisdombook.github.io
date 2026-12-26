"""Gate: readability and gender rules on the exact-date readings.

Rules live in rules.py: word counts, commas, questions, doubled words, the
English "an" rule with word boundaries and silent-h words, and gendered wording
on male lines. A sentence break never excuses a doubled word.
"""
import sys

import common
import rules


def main():
    dates = common.load_dates()
    flags = 0
    errors = 0
    for key in sorted(dates):
        entry = dates[key]
        gender = entry.get("gender", "both")
        genders = ["m", "f"] if gender == "both" else [gender]
        for lang in ("arz", "ar", "en"):
            block = entry.get(lang)
            if not isinstance(block, dict):
                continue
            for g in genders:
                lines = common.decan_lines(block, g)
                for label, text, sev, msg in rules.check_lines(lines, lang, g):
                    flags += 1
                    if sev == "error":
                        errors += 1
                    print("%s %s/%s %s %s\n    %s\n    %s" % (
                        sev.upper(), key, lang, g, label, msg, text))
    print("qa_dates_read: %d flags, %d errors" % (flags, errors))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
