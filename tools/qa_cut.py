# -*- coding: utf-8 -*-
"""qa_cut - THE copy cut, as a tool, so no lane writes its own copy of it again.

    python3 tools/qa_cut.py app/content/en_m27.json [--lang en|ar|arz] [--json]

It prints the register name, the cells measured, the cells over containment, the cells caught by the opening test,
the worst cell with its decan and its score, and THE FIRST THREE TOKENS OF THE FIRST CELL.

That last line is not decoration. It is the diagnostic that would have caught tonight's null in one glance: a cut
that cannot tokenise a language returns a count that looks like a pass and tokens that are empty.

THE CODE IS qa_leafdice's, imported, never copied. The language branch lives in qa_leafdice.cover_tokens and it is
the ONLY place a language is consulted: Arabic letters with every diacritic stripped for ar and arz, [a-z']+ on
lowercased text for en. Anything else that needs the cut imports it from there.

WHAT THE CUT IS (Main's ruling, 1 Jan 16:00): his cell, tokens of two letters or more, his side needs three or more
tokens, score is the share of HIS tokens that reappear in HERS (directional - the fault is his sentence surviving
in her column), flag 0.60, blocking. Plus the opening test: his first three tokens at the start of hers, blocking at
four tokens, reported at three. Names are excluded, so the population is 972 cells per register, not 1008.

THE FOUR NULLS THIS CUT EXISTS TO PREVENT - each one returned a number that was true about the file and false
about the reader, which is the whole family:
  - THE ARABIC KASRA KEPT AS A TOKEN. common.words kept the feminine -i marker, so انتظرتِ and انتظرت compared as
    different words and the ending, which is the entire fault, disappeared from the comparison.
  - THE THREE-LETTER FLOOR. Dropping tokens of two letters or fewer threw away من، إن، ما، ده - in Arabic those are
    the sentence, and the copy they carried went with them.
  - THE SYMMETRIC DICE. Scoring the pair divided by the union, so every clause she added - exactly what the lanes
    were taught to add - pushed the score down. His five tokens shared out of ten read 0.40 while his sentence sat
    whole inside her cell. It rewarded the fault.
  - THE MIRROR. The cut cannot see a sentence with its clauses swapped: his "being called slow does not trouble you; being
    called easy would" against hers "you would rather be thought slow than be thought easy" is the same sentence
    mirrored, and it scores under 0.60 so the cut passes it. Found by the pilot lane reading two columns side by
    side, not by score. NO MIRROR DETECTOR IS BUILT AND NONE SHOULD BE: a clause-swap test fires on every legitimate
    parallel in the book and would cost a day of tuning. THE READER IS THE INSTRUMENT FOR THIS ONE. What it means
    for the gate: a rebuilt register must be read against its own other column by a person, and a zero from this
    cut is not a certificate that the two columns are two writings.
  - words_ar ON LATIN TEXT. The Arabic tokeniser returns nothing for English, so every English cell was filtered out
    before scoring and "0 of 0 over 0.60 (of 972 measured)" read as a pass. The 972 was the cell count.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa_leafdice as L


def run(path, lang=None):
    name = os.path.basename(path)[:-5]
    if lang is None:
        lang = name.split("_")[0]
    D = json.load(open(path, encoding="utf-8"))
    det = L.coverage_detail(D, lang)
    over = [(v, k) for k, (v, a, b) in det.items() if v >= 0.60]
    # coverage_detail returns (containment, opening at the BLOCKING four tokens, opening at the reported three)
    open4 = [k for k, (v, a, b) in det.items() if a]
    open3 = [k for k, (v, a, b) in det.items() if b]
    worst = max(((v, k) for k, (v, a, b) in det.items()), default=(0.0, ""))
    first = ""
    for sec, loc, hers, his in L.pairs(D, lang):
        if hers.strip() and his.strip():
            first = " ".join(L.cover_tokens(hers, lang)[:3])
            break
    return {"register": name, "lang": lang, "measured": len(det), "over": len(over),
            "opening4": len(open4), "opening3": len(open3),
            "worst": round(worst[0], 2), "worst_at": worst[1], "first_tokens": first}


def main():
    ap = argparse.ArgumentParser(description="the copy cut: his coverage inside hers, plus the opening test")
    ap.add_argument("file")
    ap.add_argument("--lang", choices=["en", "ar", "arz"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = run(a.file, a.lang)
    if a.json:
        print(json.dumps(r, ensure_ascii=False))
        return
    print("%s (%s)" % (r["register"], r["lang"]))
    print("  cells measured           %d" % r["measured"])
    print("  over containment (0.60)  %d" % r["over"])
    print("  opening at four tokens   %d   (at three, reported: %d)" % (r["opening4"], r["opening3"]))
    print("  worst                    %.2f at %s" % (r["worst"], r["worst_at"]))
    print("  first three tokens       %s" % (r["first_tokens"] or "(NONE - the cut cannot tokenise this file)"))


if __name__ == "__main__":
    main()
