#!/usr/bin/env python3
"""qa_genderref - strings in one column that are about the other sex.

WHAT IT COUNTS
  her column: every cell under name / bridge / detail whose text names a man.
  his column: every cell whose text names a woman.
  A cell is a leaf that carries m and f. Theme and challenge-group LABELS are skipped: a label is the
  card's shared heading and reads the same in both columns by design (the 216-baseline fact), so a
  label that says "him" is a label fault, not a column fault. Everything else is read, including
  essence and step, which the cell dice does not walk.

WHY THIS DEFINITION
  Run on the four years Main named, this reads the reader's own numbers: en_m09 119, en_m54 112,
  en_m24 79, en_m14 51 - before 1993's theme labels were excluded it read 132, and the difference was
  exactly the 13 labels. The number in the report and the number in the reader's message are the same
  number, which is the only reason a zero from this tool means what Main asked for.

  The word lists are the narrow ones the reader used (he him his himself man men / she her hers
  herself woman women), not a list of every male noun. They are a floor: a line can be about a man
  without containing one of these words, and only a person reading the card catches that.

  Arabic is read with a person list, because the Arabic third-person suffix -ه is also the object
  pronoun for "it" ("تحتاجينه" is "you need it"), and a suffix rule would flag half the corpus.

USAGE
  python3 tools/qa_genderref.py en 9            counts, both columns
  python3 tools/qa_genderref.py en 9 --list     every hit, with its path
  python3 tools/qa_genderref.py en 9 --column f --list
  python3 tools/qa_genderref.py en 9 --json
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

MALE_EN = re.compile(r"\b(he|him|his|himself|man|men)\b", re.I)
FEM_EN = re.compile(r"\b(she|her|hers|herself|woman|women)\b", re.I)

# Arabic: person words only. The bare suffixes are left out on purpose (see the docstring), and the
# list is written for both registers (MSA and Egyptian spellings side by side).
AR_PERSON = (
    "رجل", "الرجل", "رجال", "شاب", "الشاب", "شباب", "ولد", "الولد",
    "صاحب", "صاحبه", "صاحبها", "صحابه", "صاحبي",
    "زميل", "زميله", "زميلها", "الزميل",
    "زوج", "زوجها", "جوزها", "الزوج",
    "أخ", "أخوها", "أخوه", "اخوها", "اخوه", "أخيها",
    "أب", "أبوها", "أبوه", "ابوها", "ابوه", "باباها",
    "ابن", "ابنها", "ابنه", "ابنيها",
    "جد", "جدها", "جدو",
    "عم", "خال", "عمها", "خالها",
    "معاه", "معه", "لوحده", "وحده", "نفسه",
    "جسمه", "صحته", "تعبه", "خوفه", "كلامه", "شغله", "بيته", "إيده", "ايده",
    "رجله", "كتفه", "وجهه", "وقته", "قراره", "زعله", "رفضه", "صوته", "عمره",
    "باله", "شكله", "اسمه", "دوره", "طلبه", "عمله", "حاجته", "بتاعته", "أهله", "اهله",
)
AR_RE = re.compile(r"(?<![\u0621-\u064A])(%s)(?![\u0621-\u064A])" % "|".join(AR_PERSON))

LABEL = re.compile(r"\.(themes|chalThemes)\[\d+\]\.name$")


def leaves(block, path=""):
    """Every m/f leaf under a decan, with its path. Missing fields are simply not there - this walks
    what the file carries and never indexes a field by name, so a year without detail.use or
    detail.cost reads the same as one with them."""
    if isinstance(block, dict):
        m, f = block.get("m"), block.get("f")
        if isinstance(m, (str, list)) and isinstance(f, (str, list)):
            yield path, m, f
            return
        for k, v in block.items():
            yield from leaves(v, "%s.%s" % (path, k) if path else k)
    elif isinstance(block, list):
        for i, v in enumerate(block):
            yield from leaves(v, "%s[%d]" % (path, i))


def text(v):
    if isinstance(v, list):
        return " ".join(x for x in v if isinstance(x, str))
    return v if isinstance(v, str) else ""


def hits(data, lang, column):
    rx = (MALE_EN if column == "f" else FEM_EN) if lang == "en" else AR_RE
    out = []
    for decan in sorted(data, key=lambda d: int(d)):
        for path, m, f in leaves(data[decan]):
            if LABEL.search(path):
                continue
            val = text(f if column == "f" else m)
            found = rx.findall(val)
            if found:
                out.append((decan, path, val, sorted(set(found))))
    return out


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    lang, cycle = argv[1], int(argv[2])
    as_list = "--list" in argv
    as_json = "--json" in argv
    columns = ["f", "m"]
    if "--column" in argv:
        columns = [argv[argv.index("--column") + 1]]
    data = common.load_content(lang, cycle)
    common.guard_script([t for _, _, t, _ in hits(data, lang, "f")], "qa_genderref")
    report = {}
    for column in columns:
        h = hits(data, lang, column)
        report[column] = h
        if not as_json:
            print("%s_m%02d column %s: %d string(s)" % (lang, cycle, column, len(h)))
            if as_list:
                for decan, path, val, words in h:
                    print("  d%-2s %-28s [%s] %s" % (decan, path, ",".join(words), val))
    if as_json:
        print(json.dumps({k: [{"decan": d, "path": p, "text": t, "words": w} for d, p, t, w in v]
                          for k, v in report.items()}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv)
