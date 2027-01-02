# -*- coding: utf-8 -*-
"""qa_bookenglish - the register reads in the book's English, in BOTH columns.

THREE CLASSES, all checkable against the book itself, so none of them has a legitimate case:

  CURRENCY   pound, piastre, dollar, penny, sterling. The book names no currency at all
             (pound 0, piastre 0, dollar 0, penny 0). ENGLISH ONLY - the Arabic registers
             keep جنيه and قرش, because that is their money and stripping it makes them read
             translated (Main, 2 Jan 06:20).
  SPELLING   the book is American: practice 21, practise 0, organize, recognize. British forms
             are faults in the English registers.
  READER-SHE  the card addresses her as "you" everywhere except the bridge, which is third
             person on purpose. So inside a cell (everything except the bridge):
               - a she/her that means somebody else in the scene  -> fine
               - a she/her that a reader could take for herself  -> AMBIGUOUS, gets named
               - a she/her that plainly means the reader         -> LEAK
             This script lists every she/her inside a cell for a human read; it does not decide.

WHY IT NOW WALKS BOTH COLUMNS (Main, 2 Jan 06:14). This script read her column only - every
cell it yielded took the "f" string - and printed one number per register. The number was true
about half the file, and it was the number certifying a ship: "currency 0" while his column still
carried five, "You remember every pound that left your hand", "over four pounds", "to the piastre".
A count that covers part of a file has to say which part, or it is a count of nothing. So every
cell is read in both columns, every line prints f and m separately, and the total prints both and
their sum.

  python3 tools/qa_bookenglish.py app/content/en_m41.json      # one register
  python3 tools/qa_bookenglish.py --all                        # every English register
  python3 tools/qa_bookenglish.py --all --col m                # his column only
"""
import argparse, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")

# penny and pennies are OUT of the class by Main's ruling (2 Jan 06:14): a penny is an American coin
# and "They will accuse you of counting pennies" works. pence is British and stays in.
CURRENCY = re.compile(r"\b(pounds?|piastres?|dollars?|pence|sterling|egp)\b", re.I)

# A BRITISH MONEY NOUN THAT READS AS AN ORDINARY WORD IN AMERICAN (Main, 2 Jan 06:14). "put one note
# away" is a banknote until the text is American, and then it is a piece of paper and the act has lost
# the thing it was holding. A currency list will never see these, so they get their own class.
#
# THE FIRST VERSION OF THIS CLASS COUNTED EVERY "note" IN THE TREE - three hundred of them, most of
# them the verb ("note what the drive costs") or written notes ("the delivery notes"). That is the same
# fault as the column: a class that counts something that is not the thing. So the shape is narrow and
# it is the shape a banknote actually takes - a counted note ("one note", "two notes"), "in notes",
# a note in a wallet or a purse, and the four unambiguous slang nouns.
UK_MONEY = re.compile(r"\b(?:one|two|three|four|five|ten|twenty)\s+notes?\b"
                      r"|\bin notes\b"
                      r"|\bnotes?\b[^.]{0,24}\b(?:wallet|purse)\b"
                      r"|\b(?:quid|tenner|fiver|dosh)\b", re.I)

BRITISH = re.compile(r"""\b(
    practis(?:e|es|ed|ing)|organis(?:e|es|ed|ing|ation)|recognis(?:e|es|ed|ing)|realis(?:e|es|ed|ing)|apologis(?:e|es|ed|ing)|criticis(?:e|es|ed|ing)|emphasis(?:e|es|ed|ing)
  | colour\w*|favour(?:s|ed|ing|ite|ites|itism)?|behaviour\w*|flavour\w*|humour\w*|honour\w*|labour\w*|neighbour\w*
  | rumour\w*|savour\w*|armour\w*|centre\w*|metre\w*|litre\w*|theatre\w*|fibre\w*
  | licence|defence|offence|pretence|analyse\w*|paralyse\w*
  | travell\w*|cancell\w*|counsell\w*|modell\w*|signall\w*|fuell\w*|labell\w*
  | learnt|whilst|amongst|programme\w*|catalogue\w*|dialogue\w*|grey|jewellery
  | fulfil|enrol|instalment|skilful|wilful|judgement|ageing
)\b""", re.I | re.X)

SHE = re.compile(r"\b(she|her|hers|herself)\b", re.I)


def cells(data, cols=("f", "m")):
    """(decan, field, column, text) for every cell of a register, both columns, bridge excluded."""
    for decan, cell in data.items():
        if not isinstance(cell, dict) or "detail" not in cell:
            continue
        det = cell["detail"]
        for f in ("essence", "step"):
            v = det.get(f)
            if isinstance(v, dict):
                for g in cols:
                    if isinstance(v.get(g), str):
                        yield decan, f, g, v[g]
        for f in ("traits", "chals", "boosts"):
            for i, item in enumerate(det.get(f) or []):
                if isinstance(item, dict):
                    for g in cols:
                        if isinstance(item.get(g), str):
                            yield decan, "%s[%d]" % (f, i), g, item[g]
        life = det.get("life")
        if isinstance(life, dict):
            for f in ("work", "love", "pressure"):
                v = life.get(f)
                if isinstance(v, dict):
                    for g in cols:
                        if isinstance(v.get(g), str):
                            yield decan, "life." + f, g, v[g]
        for f in ("themes", "chalThemes"):
            for item in det.get(f) or []:
                nm = item.get("name") if isinstance(item, dict) else None
                if isinstance(nm, dict):
                    for g in cols:
                        if isinstance(nm.get(g), str):
                            yield decan, "theme", g, nm[g]


def scan(path, cols=("f", "m")):
    data = json.load(open(path, encoding="utf-8"))
    cur, brit, she, ukm = [], [], [], []
    for decan, field, col, text in cells(data, cols):
        if CURRENCY.search(text):
            cur.append((decan, field, col, text))
        if UK_MONEY.search(text):
            ukm.append((decan, field, col, text))
        if BRITISH.search(text):
            brit.append((decan, field, col, text))
        if SHE.search(text):
            she.append((decan, field, col, text))
    return cur, brit, she, ukm


def split(rows):
    f = [r for r in rows if r[2] == "f"]
    m = [r for r in rows if r[2] == "m"]
    return f, m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--she", action="store_true", help="list every she/her inside a cell for a read")
    ap.add_argument("--col", choices=["f", "m", "both"], default="both",
                    help="which column(s) to read - default both, and the total says what it read")
    a = ap.parse_args()
    cols = ("f",) if a.col == "f" else ("m",) if a.col == "m" else ("f", "m")
    paths = ([a.file] if a.file else
             sorted(glob.glob(os.path.join(CONTENT, "en_m*.json"))) if a.all else [])
    if not paths:
        ap.error("give a file or --all")
    tot = {"cur": [0, 0], "brit": [0, 0], "she": [0, 0], "ukm": 0}
    for p in paths:
        cur, brit, she, ukm = scan(p, cols)
        name = os.path.basename(p)
        cf, cm = split(cur)
        bf, bm = split(brit)
        sf, sm = split(she)
        print("%-14s currency: his %3d, hers %3d | non-book spelling: his %3d, hers %3d | "
              "she/her in a cell: his %3d, hers %3d | UK money noun to read: %3d"
              % (name, len(cm), len(cf), len(bm), len(bf), len(sm), len(sf), len(ukm)))
        for label, rows in (("CUR", cur), ("SPELL", brit), ("UKM", ukm)) + ((("SHE", she),) if a.she else ()):
            for decan, field, col, text in rows:
                print("    %-5s %s d%-2s %-12s %s" % (label, col, decan, field, text[:110]))
        tot["cur"][0] += len(cf); tot["cur"][1] += len(cm)
        tot["brit"][0] += len(bf); tot["brit"][1] += len(bm)
        tot["she"][0] += len(sf); tot["she"][1] += len(sm)
        tot["ukm"] += len(ukm)
    if len(paths) > 1:
        print("TOTAL over %d register(s), column(s) read: %s" % (len(paths), "+".join(cols)))
        print("  currency           his %4d, hers %4d" % (tot["cur"][1], tot["cur"][0]))
        print("  non-book spelling  his %4d, hers %4d" % (tot["brit"][1], tot["brit"][0]))
        print("  she/her in a cell  his %4d, hers %4d" % (tot["she"][1], tot["she"][0]))
        print("  UK money noun, to read not to count: %4d (a banknote and a memo look the same to a regex)"
              % tot["ukm"])


if __name__ == "__main__":
    sys.exit(main())
