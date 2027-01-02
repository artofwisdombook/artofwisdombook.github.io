# -*- coding: utf-8 -*-
"""qa_bookenglish - the register reads in the book's English, in EVERY field of the file.

THREE CLASSES, all checkable against the book itself, so none of them has a legitimate case:

  CURRENCY   pound, piastre, dollar, pence, sterling. The book names no currency at all. ENGLISH
             ONLY - the Arabic registers keep جنيه and قرش, because that is their money and
             stripping it makes them read translated (Main, 2 Jan 06:20).
  SPELLING   the book is American: practice 21, practise 0, organize, recognize.
  READER-SHE  a she/her inside a cell that a reader could take for herself. Listed for a human read;
             this script does not decide.

WHY IT WALKS THE WHOLE FILE (Main, 2 Jan 06:30). The second version walked "the cells" - detail.essence,
detail.step, traits, chals, boosts, life, theme names - and printed one number per register. That number
was true about the fields it walked and false about the file: v704 shipped with seven currency words still
in it, six in the BRIDGE field and one in a detail.use cell, because neither field was on the list. A field
list is a scope, and a scope that is not the file has to be printed or it is a lie.

So: every string at every depth, the field path printed beside every hit, and a count per field class so
the next reader sees the class before the count.

  python3 tools/qa_bookenglish.py --all                 # every English register, every field
  python3 tools/qa_bookenglish.py --all --col m         # his column only
  python3 tools/qa_bookenglish.py app/content/en_m41.json
"""
import argparse, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")

# penny and pennies are OUT of the class by Main's ruling (2 Jan 06:14): a penny is an American coin
# and "They will accuse you of counting pennies" works. pence is British and stays in.
# THE SYMBOL IS THE CURRENCY TOO (Main, 2 Jan 06:55). Two live cells carried the money in a glyph, so a word
# list that read "pound, pence, dollar, sterling" reported 0 currency and was wrong about the money. A symbol is
# a character, not a word, so it is matched as one.
CURRENCY = re.compile(r"[\u00a3\u0024\u20ac\u00a5\u20b9\u20a4]|\b(pounds?|piastres?|dollars?|pence|sterling|egp|gbp|usd|eur)\b",
                      re.I)

# A BRITISH MONEY NOUN THAT READS AS AN ORDINARY WORD IN AMERICAN (Main, 2 Jan 06:14). "put one note
# away" is a banknote until the text is American, and then it is a piece of paper and the act has lost
# the thing it was holding. A currency list will never see these, so they get their own class - and it
# is a REPORT, not a count: a banknote and a memo look the same to a regex.
UK_MONEY = re.compile(r"\b(?:one|two|three|four|five|ten|twenty)\s+notes?\b"
                      r"|\bin notes\b"
                      r"|\bnotes?\b[^.]{0,24}\b(?:wallet|purse)\b"
                      r"|\b(?:quid|tenner|fiver|dosh)\b", re.I)

# THE SPELLING CLASS IS THE TABLE, NOT A LIST (Main, 2 Jan 06:41). A regex written by hand can only find
# the forms its author thought of; four times tonight that was the whole failure. The class is now the
# app's own vocabulary intersected with the US/UK pairing table in qa_british, so this file and the
# converter cannot disagree about what British means. The table is printed with every count.
sys.path.insert(0, HERE)
from qa_british import TABLE as UK_WORDS, CTABLE as UK_COMPOUNDS  # noqa: E402

SPELL_FORMS = sorted(list(UK_WORDS) + list(UK_COMPOUNDS), key=len, reverse=True)
BRITISH = re.compile(r"\b(" + "|".join(re.escape(w) for w in SPELL_FORMS) + r")\b", re.I)
SHE = re.compile(r"\b(she|her|hers|herself)\b", re.I)


def walk_strings(obj, path=""):
    """(path, text) for EVERY string in the file, at every depth."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, "%s.%s" % (path, k) if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, "%s[%d]" % (path, i))
    elif isinstance(obj, str):
        yield path, obj


def column_of(path):
    """'f' or 'm' when the last path segment is one, else '' - printed so a class is visible."""
    last = path.rsplit(".", 1)[-1].split("[")[0]
    return last if last in ("f", "m") else ""


def scan(path, cols=("f", "m")):
    data = json.load(open(path, encoding="utf-8"))
    cur, brit, she, ukm = [], [], [], []
    for field, text in walk_strings(data):
        col = column_of(field)
        if cols and col and col not in cols:
            continue
        if col == "" and len(cols) == 1:
            # a field with no column is shared by both readers; count it once, only when both are read
            continue
        if CURRENCY.search(text):
            cur.append((field, col, text))
        if UK_MONEY.search(text):
            ukm.append((field, col, text))
        if BRITISH.search(text):
            brit.append((field, col, text))
        if SHE.search(text):
            she.append((field, col, text))
    return cur, brit, she, ukm


def split(rows):
    return [r for r in rows if r[1] == "f"], [r for r in rows if r[1] == "m"], [r for r in rows if r[1] == ""]


def field_class(field):
    """The field a hit lives in, with the decan and the slot index stripped, so classes are visible."""
    parts = field.split(".")
    keep = []
    for p in parts:
        if p.split("[")[0].isdigit():
            keep.append("*")
        elif re.match(r"^(traits|chals|boosts|themes|chalThemes)\[\d+\]$", p):
            keep.append(re.sub(r"\[\d+\]", "[*]", p))
        else:
            keep.append(p)
    return ".".join(keep)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--she", action="store_true", help="list every she/her inside a field for a read")
    ap.add_argument("--col", choices=["f", "m", "both"], default="both")
    ap.add_argument("--fields", action="store_true", help="print the count per field class instead of every hit")
    a = ap.parse_args()
    cols = ("f",) if a.col == "f" else ("m",) if a.col == "m" else ("f", "m")
    # EVERY English content file a reader downloads, not just the registers: dates.json and rel.json are
    # fetched directly by index.html (Main, 2 Jan 06:36) and were outside every scan until now.
    paths = ([a.file] if a.file else
             sorted(glob.glob(os.path.join(CONTENT, "en_*.json"))
                    + [os.path.join(CONTENT, f) for f in ("dates.json", "rel.json")
                       if os.path.exists(os.path.join(CONTENT, f))]) if a.all else [])
    if not paths:
        ap.error("give a file or --all")
    print("spelling table: %d British forms (%d single words, %d two-word compounds), imported from "
          "tools/qa_british.py" % (len(UK_WORDS) + len(UK_COMPOUNDS), len(UK_WORDS), len(UK_COMPOUNDS)))
    tot = {"cur": [0, 0, 0], "brit": [0, 0, 0], "she": [0, 0, 0], "ukm": 0}
    byfield = {}
    for p in paths:
        cur, brit, she, ukm = scan(p, cols)
        name = os.path.basename(p)
        cf, cm, cs = split(cur)
        bf, bm, bs = split(brit)
        sf, sm, ss = split(she)
        print("%-14s currency his %3d hers %3d shared %3d | spelling his %3d hers %3d shared %3d | "
              "she/her his %3d hers %3d | UK money noun %3d"
              % (name, len(cm), len(cf), len(cs), len(bm), len(bf), len(bs), len(sm), len(sf), len(ukm)))
        for label, rows in (("CUR", cur), ("SPELL", brit), ("UKM", ukm)) + ((("SHE", she),) if a.she else ()):
            for field, col, text in rows:
                if label in ("CUR", "SPELL"):
                    fc = field_class(field)
                    byfield.setdefault((label, fc), 0)
                    byfield[(label, fc)] += 1
                if not a.fields:
                    print("    %-5s %-6s %-40s %s" % (label, col or "-", field, text[:100]))
        tot["cur"][0] += len(cf); tot["cur"][1] += len(cm); tot["cur"][2] += len(cs)
        tot["brit"][0] += len(bf); tot["brit"][1] += len(bm); tot["brit"][2] += len(bs)
        tot["she"][0] += len(sf); tot["she"][1] += len(sm); tot["she"][2] += len(ss)
        tot["ukm"] += len(ukm)
    if len(paths) > 1:
        print("TOTAL over %d register(s), column(s) read: %s, EVERY field of the file" % (len(paths), "+".join(cols)))
        print("  currency           his %4d, hers %4d, shared %4d" % tuple(tot["cur"][1::-1] if False else (tot["cur"][1], tot["cur"][0], tot["cur"][2])))
        print("  non-book spelling  his %4d, hers %4d, shared %4d" % (tot["brit"][1], tot["brit"][0], tot["brit"][2]))
        print("  she/her in a cell  his %4d, hers %4d, shared %4d" % (tot["she"][1], tot["she"][0], tot["she"][2]))
        print("  UK money noun, to read not to count: %4d" % tot["ukm"])
        if byfield:
            print("BY FIELD CLASS (so the next reader sees the class before the count):")
            for (label, fc), n in sorted(byfield.items(), key=lambda kv: -kv[1]):
                print("  %-5s %-40s %d" % (label, fc, n))


if __name__ == "__main__":
    sys.exit(main())
