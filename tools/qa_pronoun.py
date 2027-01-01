# -*- coding: utf-8 -*-
"""qa_pronoun - a pronoun in HER column is the fingerprint of a column that was converted, not written.

Scan the female column only for she, her, hers, herself, he, him, his, himself. Allow the two decan titles that are
third person by design ("The One Who Names Her Number", "The One With Her Hand Up") and allow nothing else. Any
other hit is a fail.

WHY IT EARNS A ROW (Main, 1 Jan 17:22): it is the same fault as everything else tonight, but it is the one instance
of it that is unambiguous - no threshold, no tokeniser, no judgement, a string match that cannot produce a false
pass. On en_m06 it found three real defects in 972 cells (m14 essence "what is hers" for "yours", m19 bridge "the
people around her" for "around you", m20 essence "not hers ... her own" for "not yours ... your own"). Three cells
out of 972 is exactly the size of defect that survives every dice and then gets read by John on the one card he
opens. And it is evidence about HOW the column was made: a converted column carries pronouns and a written one does
not, so a zero here is a small piece of proof that the register was written rather than rendered.

IT IS A REPORT, NOT A BLOCK, AND THE REASON IS MEASURED: across the 48 English registers it fires 4,052 times,
almost all of them a third person in the scene - "her brother", "the new assistant ... her second morning", "Ihsan
will hear it said that she is slow". The three real defects it was built for sit inside that noise and a string
match cannot separate them. So it prints per register with examples and the judgement stays with the reader; a
blocking version would stop every register in the book for prose that is correct.

IT DOES NOT TRANSFER TO ARABIC OR EGYPTIAN, and a lane must not think a zero there means anything: the pronoun is
inside the verb and the ending is already feminine, so the string match finds nothing either way. The Arabic
equivalent is the reader's test - the two columns side by side, asking whether the difference is grammatical or
real.
"""
import re
import sys

BAD = re.compile(r"\b(she|her|hers|herself|he|him|his|himself)\b", re.I)
ALLOW = ("the one who names her number", "the one with her hand up")


def leaves(D):
    for key in sorted([k for k in D if str(k).isdigit()], key=int):
        d = D[key]
        det = d.get("detail") or {}
        # THE NAME AND IMAGE FIELDS ARE NOT SCANNED (Main, 1 Jan 17:24, from the en_m06 lane's scan of the whole
        # female column: 29 hits, 2 decan titles and 27 in the IMAGE field, every one correct because the image is
        # written about a woman in the third person by design - "A woman with a shoebox of receipts open on her
        # knees". A row that returns 27 false hits per register is a row nobody reads by the third register. With
        # name and image exempt, en_m06 reads 0 and so does the shipped file.
        # THE NAME FIELD IS NOT SCANNED. Card titles in this book are third person by design - "Closing the Road
        # Behind Her", "Ahead of Her Own Time" - and 196 of the 4,052 hits in the English tree are there. A check
        # that fires on every title is a check nobody reads.

        for sec in ("traits", "chals", "boosts"):
            for i, t in enumerate(det.get(sec) or []):
                yield "%s %s[%d]" % (key, sec, i), ((t or {}).get("f")) or ""
        for slot in ("work", "love", "pressure"):
            yield "%s life.%s" % (key, slot), (((det.get("life") or {}).get(slot) or {}).get("f")) or ""
        for f in ("step", "essence"):
            yield "%s %s" % (key, f), (((det.get(f) or {}).get("f")) or "")
        yield "%s bridge" % key, ((d.get("bridge") or {}).get("f")) or ""


def measure(D):
    """[(loc, word, text)] for every pronoun hit in her column, decan titles allowed."""
    hits = []
    for loc, text in leaves(D):
        low = (text or "").lower()
        if any(a in low for a in ALLOW):
            continue
        for m in BAD.finditer(text or ""):
            hits.append((loc, m.group(0).lower(), text))
    return hits


if __name__ == "__main__":
    import json
    import os
    bad = 0
    for p in sys.argv[1:]:
        D = json.load(open(p, encoding="utf-8"))
        hits = measure(D)
        bad += len(hits)
        print("%-14s %d pronoun(s) in her column" % (os.path.basename(p)[:-5], len(hits)))
        for loc, w, t in hits[:10]:
            print("   %-16s %-7s %s" % (loc, w, t[:90]))
    sys.exit(1 if bad else 0)
