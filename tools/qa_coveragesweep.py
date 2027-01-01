# -*- coding: utf-8 -*-
"""The directional sweep: how much of HIS cell is reproduced inside HERS, in every live register.

RULED 1 Jan 16:00 (Main, after the cycle 00 lane read four cells as a reader and found all four were his
sentence - first clause verbatim, the feminine ending moved, one clause bolted on the end, including the one
that looked like a re-ordering). The fault is HIS SENTENCE SURVIVING IN HER COLUMN, so:

  CONTAINMENT  the share of his tokens (two letters or more, every diacritic stripped INCLUDING THE KASRA, his
               side needs three or more) that reappear in hers. Flag 0.60.
  OPENING      his first three such tokens verbatim at the start of hers. Containment is blunt on short cells and
               this catches the shape directly.

Names are excluded: a decan's name is the same card for a man and a woman, so name.m and name.f are supposed to
be parallel and flagging them is noise. That is why the population is 972 and not 1008.

No fixing, no rewriting, no shipping - this prints the map. Usage: python3 tools/qa_coveragesweep.py [--out FILE]
"""
import glob
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa_leafdice as L

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "app", "content")
CUT = 0.60
MINLEN, MINCOUNT = 2, 3
_MARKS = re.compile(r"[\u064b-\u0652\u0670\u0640]")
_AR = re.compile(r"[\u0600-\u06ff]+")
_EN = re.compile(r"[a-z']+")


def toks(s, lang):
    s = (s or "").lower()
    if lang in ("ar", "arz"):
        return _AR.findall(_MARKS.sub("", s))
    return _EN.findall(s)


DF_MAX = 0.15          # a token in more than 15% of his cells is the language's furniture, not his sentence


def his_tokens(paths):
    """Document frequency over his cells, per language: the stoplist is built from the corpus, never typed by
    hand. A raw token measure fires on 849 of 972 English cells because the, you, and, that are in every cell -
    the measure has to count what he SAID, not the grammar he said it in."""
    df = {}
    n = {}
    for path in paths:
        name = os.path.basename(path)[:-5]
        lang = name.split("_")[0]
        D = json.load(open(path, encoding="utf-8"))
        n[lang] = n.get(lang, 0) + 1
        seen = set()
        for sec, loc, hers, his in L.pairs(D, lang):
            for t in set(toks(his, lang)):
                if len(t) >= MINLEN:
                    seen.add(t)
        for t in seen:
            df.setdefault(lang, Counter())[t] += 1
    stop = {}
    for lang, c in df.items():
        stop[lang] = {t for t, k in c.items() if k > DF_MAX * n[lang]}
    return stop


STOP = {}


def containment(hers, his, lang):
    h = [t for t in toks(his, lang) if len(t) >= MINLEN]
    if len(h) < MINCOUNT:
        return None
    m = toks(hers, lang)
    return sum((Counter(h) & Counter(m)).values()) / float(len(h))


def opening(hers, his, lang):
    """His first three tokens, in order, at the start of hers."""
    h = [t for t in toks(his, lang) if len(t) >= MINLEN]
    if len(h) < MINCOUNT:
        return False
    m = toks(hers, lang)
    return m[:MINCOUNT] == h[:MINCOUNT]


def cells(D, lang):
    for sec, loc, hers, his in L.pairs(D, lang):
        if not hers.strip() or not his.strip():
            continue
        yield sec, loc, hers, his


def measure(path):
    name = os.path.basename(path)[:-5]
    lang = name.split("_")[0]
    D = json.load(open(path, encoding="utf-8"))
    over = opening_hits = 0
    n = 0
    worst = (0.0, "")
    for sec, loc, hers, his in cells(D, lang):
        v = containment(hers, his, lang)
        if v is None:
            continue
        n += 1
        if v >= CUT:
            over += 1
        if opening(hers, his, lang):
            opening_hits += 1
        if v > worst[0]:
            worst = (v, "%s %s" % (sec, loc))
    return {"register": name, "lang": lang, "measured": n, "over": over,
            "opening": opening_hits, "worst": round(worst[0], 2), "worst_at": worst[1]}


def main(argv):
    out = "/tmp/coverage_sweep.md"
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    paths = sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json")))
    global STOP
    print("tokens: two letters or more, every diacritic stripped including the kasra, his side three or more, "
          "multiset containment, flag 0.60 (the cut Main accepted as the gate's)")
    rows = [measure(p) for p in paths]
    rows.sort(key=lambda r: (-(r["over"] + r["opening"]), -r["worst"]))
    lines = ["# The directional sweep, every live register", "",
             "Containment: the share of HIS cell reproduced inside hers, tokens of two letters or more, every "
             "diacritic stripped including the kasra, his side needs three or more, flag 0.60.",
             "Opening: his first three such tokens verbatim at the start of hers. Names excluded (972 cells).", "",
             "| register | measured | containment over 0.60 | opening | worst | worst cell |",
             "| --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        lines.append("| %s | %d | %d | %d | %.2f | %s |" % (r["register"], r["measured"], r["over"],
                                                             r["opening"], r["worst"], r["worst_at"]))
    clean = [r["register"] for r in rows if r["over"] == 0 and r["opening"] == 0]
    lines += ["", "**Clean on both tests: %d of %d registers**%s" % (
        len(clean), len(rows), (" - " + ", ".join(clean)) if clean else ""), "",
        "Totals: %d cells over containment, %d caught by the opening test, across %d measured cells." % (
            sum(r["over"] for r in rows), sum(r["opening"] for r in rows), sum(r["measured"] for r in rows))]
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump(rows, open(out.replace(".md", ".json"), "w"), indent=0)
    print("\n".join(lines[:12]))
    print("...")
    print("clean:", len(clean), "of", len(rows), "| totals:", sum(r["over"] for r in rows), "over,",
          sum(r["opening"] for r in rows), "opening")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv)
