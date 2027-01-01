# -*- coding: utf-8 -*-
"""The decan screen - the cheap pre-filter in front of the reader's certification (Main, 1 Jan 16:05).

THE CLASS: a register can be written from the cycle's animal across all 36 positions with the decan never consulted.
Cycles 51 and 53 have 6 and 4 decans on their own card, 8 and 8 on a different decan and 22 and 24 on no decan at
all - and every copy measure passes it, because hers is not his, no cell repeats itself, and all three registers
agree cell for cell. The page prints the decan name above the card, so a reader is handed a different person's card
under the right name.

WHAT THIS IS: a pre-filter, never a certification. IDF cosine of the register's card text against all 36 decan names
of that cycle, own decan nearest, plus the mean rank of the own decan. It is allowed to false-alarm at the top edge
(the safe direction); it produced no false all-clear on the 30 registers it put at 3 or below, every one of which
failed the anchor read.

THE ORDER OF WORK IT SETS: screen on every build, six-anchor read by a reader for anything not clearly clear, and a
full 36-cell read for anything missing more than one anchor. A register with no certification gets no prose lane and
does not ship. Certification is a reader's judgement with a name and a date - it is not a number and must never be
reduced to one.

Usage: python3 tools/qa_decanscreen.py [--json]
"""
import csv
import glob
import json
import math
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONTENT = os.path.join(ROOT, "app", "content")
NAMES = os.path.join(HERE, "decan-names-by-position.csv")
CLEAR_RANK = 3.0
CLEAR_SHARE = 0.50
_MARKS = re.compile(r"[\u064b-\u0652\u0670\u0640]")
_TOK = re.compile(r"[\u0600-\u06ff]+|[a-z']+")


def toks(s):
    return _TOK.findall(_MARKS.sub("", (s or "").lower()))


def load_names():
    out = {}
    with open(NAMES, encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            out.setdefault(row["cycle"], {})[int(row["position"])] = {
                "en": row["en"], "ar": row["ar"], "arz": row["arz"]}
    return out


def card_text(D, lang):
    """The card's own prose, her column: traits, chals, boosts, life, step, essence, bridge."""
    parts = []
    for k in [str(i) for i in range(36)]:
        d = D.get(k) or {}
        det = d.get("detail") or {}
        for sec in ("traits", "chals", "boosts"):
            for t in det.get(sec) or []:
                parts.append((t or {}).get("f") or "")
        for slot in ("work", "love", "pressure"):
            parts.append(((det.get("life") or {}).get(slot) or {}).get("f") or "")
        for f in ("step", "essence"):
            parts.append(((det.get(f) or {}).get("f")) or "")
        parts.append(((d.get("bridge") or {}).get("f")) or "")
    return parts


def screen(D, lang, names, cycle):
    """Per decan: the rank of the own decan name among the 36, by IDF cosine against that decan's card text."""
    docs = card_text(D, lang)
    df = Counter()
    for t in docs:
        df.update(set(toks(t)))
    n = max(1, len(docs))
    idf = {w: math.log(1.0 + n / (1.0 + c)) for w, c in df.items()}

    def vec(s):
        c = Counter(toks(s))
        return {w: v * idf.get(w, 1.0) for w, v in c.items()}

    def cos(a, b):
        num = sum(a[w] * b.get(w, 0.0) for w in a)
        da = math.sqrt(sum(v * v for v in a.values()))
        db = math.sqrt(sum(v * v for v in b.values()))
        return num / (da * db) if da and db else 0.0

    ranks = []
    for pos in range(36):
        mine = vec(docs[pos] if pos < len(docs) else "")
        scored = []
        for j in range(36):
            nm = names.get(cycle, {}).get(j, {}).get(lang) or ""
            scored.append((cos(mine, vec(nm)), j))
        scored.sort(reverse=True)
        rank = [j for _, j in scored].index(pos) + 1
        ranks.append(rank)
    mean_rank = sum(ranks) / float(len(ranks))
    share = sum(1 for r in ranks if r == 1) / float(len(ranks))
    if mean_rank <= CLEAR_RANK and share >= CLEAR_SHARE:
        verdict = "clear"
    elif mean_rank <= 6.0:
        verdict = "read anchors"
    else:
        verdict = "full read"
    return {"mean_rank": round(mean_rank, 2), "own_nearest": round(share, 2),
            "verdict": verdict, "ranks": ranks}


CERTIFIED = ("m11", "m12", "m16", "m20", "m21", "m22", "m40")


def card_at(D, lang, pos):
    d = D.get(str(pos)) or {}
    det = d.get("detail") or {}
    parts = []
    for sec in ("traits", "chals", "boosts"):
        for t in det.get(sec) or []:
            parts.append((t or {}).get("f") or "")
    for slot in ("work", "love", "pressure"):
        parts.append(((det.get("life") or {}).get(slot) or {}).get("f") or "")
    for f in ("step", "essence"):
        parts.append(((det.get(f) or {}).get("f")) or "")
    parts.append(((d.get("bridge") or {}).get("f")) or "")
    return " ".join(parts)


def reference(paths, lang):
    """Per decan position, the centroid of the CERTIFIED registers in that language: the reader's own anchors,
    used as the reference the screen ranks against. A register written from one idea will not sit nearest its own
    decan; a register on its decans will."""
    acc = {i: Counter() for i in range(36)}
    n = 0
    for p in paths:
        name = os.path.basename(p)[:-5]
        l2, cyc = name.split("_m")
        if l2 != lang or cyc not in CERTIFIED:
            continue
        D = json.load(open(p, encoding="utf-8"))
        n += 1
        for i in range(36):
            acc[i].update(set(toks(card_at(D, lang, i))))
    return acc, n


def screen_ref(D, lang, ref, nref):
    """Rank of the own decan against the certified centroids, IDF weighted."""
    df = Counter()
    for i in range(36):
        df.update(ref[i])
    idf = {w: math.log(1.0 + 36.0 / (1.0 + c)) for w, c in df.items()}

    def vec(s):
        return {w: v * idf.get(w, 1.0) for w, v in Counter(toks(s)).items()}

    rv = {i: vec(" ".join(ref[i])) for i in range(36)}
    ranks = []
    for pos in range(36):
        mine = vec(card_at(D, lang, pos))
        scored = sorted(((sum(mine[w] * rv[j].get(w, 0.0) for w in mine), j) for j in range(36)), reverse=True)
        ranks.append([j for _, j in scored].index(pos) + 1)
    mean_rank = sum(ranks) / float(len(ranks))
    share = sum(1 for r in ranks if r == 1) / float(len(ranks))
    # IT DOES NOT DISCRIMINATE ON THIS CORPUS AND IT SAYS SO. Every register comes back at the same mean rank
    # (18.50, own decan nearest 3%), certified and failed alike - the centroids of seven certified registers share
    # the book's whole vocabulary, so the ordering is flat. A screen that returns a constant is worse than no
    # screen, because it looks like a map. Until a reference exists that separates the 7 anchor-pass registers from
    # the 10 anchor-fail ones, the verdict is "inconclusive" and certification is the reader's, as Main ruled.
    if share < 0.10 and mean_rank > 15.0:
        verdict = "inconclusive - the screen does not separate certified from failed on this corpus"
    else:
        verdict = "clear" if (mean_rank <= 4.0 and share >= 0.30) else ("read anchors" if mean_rank <= 12.0 else "full read")
    return {"mean_rank": round(mean_rank, 2), "own_nearest": round(share, 2), "verdict": verdict, "ranks": ranks}


def main(argv):
    paths = sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json")))
    refs = {}
    for lang in ("en", "ar", "arz"):
        refs[lang] = reference(paths, lang)
    out = {}
    for p in paths:
        name = os.path.basename(p)[:-5]
        lang, cyc = name.split("_m")
        D = json.load(open(p, encoding="utf-8"))
        ref, nref = refs[lang]
        out[name] = screen_ref(D, lang, ref, nref)
    if "--json" in argv:
        print(json.dumps(out, indent=0))
        return
    for name in sorted(out, key=lambda n: -out[n]["mean_rank"]):
        r = out[name]
        print("%-9s mean rank %5.2f  own nearest %3.0f%%  %s" % (
            name, r["mean_rank"], 100 * r["own_nearest"], r["verdict"]))


if __name__ == "__main__":
    main(sys.argv)
