#!/usr/bin/env python3
"""Two instruments on one page: the same act, and the same world.

A column copied from another column shows up as the same act at the same slot (position-locked,
last sentence at 0.6). Two drafts by one hand a month apart show up as shared distinctive
vocabulary at any position - the same furniture in a different sentence. Neither measure sees what
the other does, so this prints both and splits the cells:

  ACT    the cell's act matches the reference year's cell at the same decan, section and index.
  WORLD  the cell carries a distinctive word the reference year also uses, and the act does not match.

The ACT half is worth rewriting. Most of the WORLD half is not: a shared word in a sound cell is
the ordinary vocabulary of the book, and the writer should keep rewriting from its sheet rather
than chase a count.

usage: python3 tools/qa_world.py <draft.json> [--ref app/content/en_m16.json] [--column m|f|both]
       python3 tools/qa_world.py <draft.json> --ref ... --list      # every cell, by decan
Exit 1 if any ACT cell is found.
"""
import argparse, collections, glob, json, os, re, sys

STOP = set("""a an the and or but if then than that this these those to of in on at for with without from by as
is are was were be been being do does did doing have has had you your yours yourself he him his she her hers they
them their it its i we us our not no so up out down off over under again still just only also very too more most
less least when while after before until because about into onto through what which who whom whose there here one
some any all both each every many much few other another same own will would can could shall should may might must
let lets get got""".split())
SECS = [("traits", 11), ("chals", 7), ("boosts", 3), ("life.work", 1), ("life.love", 1), ("life.pressure", 1)]
DF_MAX = 8          # a word in more years than this is ordinary vocabulary, not furniture
ACT_MIN = 0.6


def words(s):
    return set(w for w in re.findall(r"[a-z']+", (s or "").lower()) if w not in STOP and len(w) > 2)


def last_sentence(s):
    parts = [p for p in re.split(r"(?<=[.!?])\s+", (s or "").strip()) if p]
    return parts[-1] if parts else ""


def overlap(a, b):
    A, B = words(a), words(b)
    if not A or not B:
        return 0.0
    return len(A & B) / min(len(A), len(B))


def cell(d, dec, sec, i, g):
    det = d[dec].get("detail") or {}
    if sec.startswith("life."):
        v = (det.get("life") or {}).get(sec.split(".")[1])
        return v.get(g) if isinstance(v, dict) else v
    v = (det.get(sec) or [])
    if i >= len(v):
        return None
    v = v[i]
    return v.get(g) if isinstance(v, dict) else v


def decans(d):
    return sorted((k for k in d if str(k).isdigit()), key=int)


def document_frequency(paths):
    df = collections.Counter()
    for p in paths:
        D = json.load(open(p, encoding="utf-8"))
        seen = set()
        for dec in decans(D):
            for sec, n in SECS:
                for i in range(n):
                    for g in ("m", "f"):
                        t = cell(D, dec, sec, i, g)
                        if isinstance(t, str):
                            seen |= words(t)
        for w in seen:
            df[w] += 1
    return df


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("--ref", default="app/content/en_m16.json")
    ap.add_argument("--column", default="both", choices=("m", "f", "both"))
    ap.add_argument("--list", action="store_true", help="print every ACT and WORLD cell")
    args = ap.parse_args(argv[1:])

    D = json.load(open(args.draft, encoding="utf-8"))
    R = json.load(open(args.ref, encoding="utf-8"))
    corpus = sorted(glob.glob("app/content/en_m*.json"))
    df = document_frequency(corpus)

    cols = ("m", "f") if args.column == "both" else (args.column,)
    ref_vocab = {}
    for g in cols:
        v = set()
        for dec in decans(R):
            for sec, n in SECS:
                for i in range(n):
                    t = cell(R, dec, sec, i, g)
                    if isinstance(t, str):
                        v |= words(t)
        ref_vocab[g] = v

    acts, world, counts = [], [], collections.defaultdict(lambda: [0, 0, 0])
    for g in cols:
        for dec in decans(D):
            for sec, n in SECS:
                for i in range(n):
                    a = cell(D, dec, sec, i, g)
                    b = cell(R, dec, sec, i, g)
                    if not isinstance(a, str):
                        continue
                    counts[(sec, g)][2] += 1
                    if isinstance(b, str) and overlap(last_sentence(a), last_sentence(b)) >= ACT_MIN:
                        counts[(sec, g)][0] += 1
                        acts.append((dec, sec, i, g, a, b))
                        continue
                    shared = sorted(w for w in words(a) if w in ref_vocab[g] and df[w] <= DF_MAX)
                    if shared:
                        counts[(sec, g)][1] += 1
                        world.append((dec, sec, i, g, a, shared))

    print("draft %s against %s" % (args.draft, args.ref))
    print("  ACT   the same act at the same slot (rewrite these)")
    print("  WORLD a shared distinctive word, different act (mostly leave these)")
    print("")
    print("%-14s %-3s %5s %5s %5s" % ("section", "col", "cells", "ACT", "WORLD"))
    for sec, _n in SECS:
        for g in cols:
            c = counts[(sec, g)]
            print("%-14s %-3s %5d %5d %5d" % (sec, g, c[2], c[0], c[1]))
    ta = sum(counts[(s, g)][0] for s, _ in SECS for g in cols)
    tw = sum(counts[(s, g)][1] for s, _ in SECS for g in cols)
    print("")
    print("total: %d ACT cells, %d WORLD cells" % (ta, tw))

    if args.list:
        print("")
        print("ACT cells:")
        for dec, sec, i, g, a, b in acts:
            print("  d%s %-13s %s[%d]" % (dec, sec, g, i))
            print("    draft: %s" % a)
            print("    ref  : %s" % b)
        print("")
        print("WORLD cells (shared words in brackets):")
        for dec, sec, i, g, a, shared in world:
            print("  d%s %-13s %s[%d] [%s] %s" % (dec, sec, g, i, ", ".join(shared), a))
    return 1 if ta else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
