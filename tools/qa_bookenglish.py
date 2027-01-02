# -*- coding: utf-8 -*-
"""qa_bookenglish - the register reads in the book's English, and it talks to her.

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

  python3 tools/qa_bookenglish.py app/content/en_m41.json      # one register
  python3 tools/qa_bookenglish.py --all                        # every English register
"""
import argparse, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")

CURRENCY = re.compile(r"\b(pounds?|piastres?|dollars?|penn(?:y|ies|ce)|sterling|egp)\b", re.I)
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


def cells(data):
    """(decan, field, text) for every cell except the bridge."""
    for decan, cell in data.items():
        if not isinstance(cell, dict) or "detail" not in cell:
            continue
        det = cell["detail"]
        for f in ("essence", "step"):
            v = det.get(f)
            if isinstance(v, dict) and isinstance(v.get("f"), str):
                yield decan, f, v["f"]
        for f in ("traits", "chals", "boosts"):
            for i, item in enumerate(det.get(f) or []):
                if isinstance(item, dict) and isinstance(item.get("f"), str):
                    yield decan, "%s[%d]" % (f, i), item["f"]
        life = det.get("life")
        if isinstance(life, dict):
            for f in ("work", "love", "pressure"):
                v = life.get(f)
                if isinstance(v, dict) and isinstance(v.get("f"), str):
                    yield decan, "life." + f, v["f"]
        for f in ("themes", "chalThemes"):
            for item in det.get(f) or []:
                nm = item.get("name") if isinstance(item, dict) else None
                if isinstance(nm, dict) and isinstance(nm.get("f"), str):
                    yield decan, "theme", nm["f"]


def scan(path):
    data = json.load(open(path, encoding="utf-8"))
    cur, brit, she = [], [], []
    for decan, field, text in cells(data):
        if CURRENCY.search(text):
            cur.append((decan, field, text))
        if BRITISH.search(text):
            brit.append((decan, field, text))
        if SHE.search(text):
            she.append((decan, field, text))
    return cur, brit, she


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--she", action="store_true", help="list every she/her inside a cell for a read")
    a = ap.parse_args()
    paths = ([a.file] if a.file else
             sorted(glob.glob(os.path.join(CONTENT, "en_m*.json"))) if a.all else [])
    if not paths:
        ap.error("give a file or --all")
    tot = [0, 0, 0]
    for p in paths:
        cur, brit, she = scan(p)
        name = os.path.basename(p)
        print("%-14s currency %3d | non-book spelling %3d | she/her in a cell %3d" % (name, len(cur), len(brit), len(she)))
        for label, rows in (("CUR", cur), ("SPELL", brit)) + ((("SHE", she),) if a.she else ()):
            for decan, field, text in rows:
                print("    %-5s d%-2s %-12s %s" % (label, decan, field, text[:110]))
        tot[0] += len(cur); tot[1] += len(brit); tot[2] += len(she)
    if len(paths) > 1:
        print("TOTAL currency %d | spelling %d | she/her %d" % tuple(tot))


if __name__ == "__main__":
    sys.exit(main())
