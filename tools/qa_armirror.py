#!/usr/bin/env python3
"""Arabic-register mirror screen.

The dice gate reads words the same way in every language, so a her cell that is
his cell with the ending moved scores about 0.67 and passes. This screen strips
Arabic clitics and inflection before comparing, so moving the ending no longer
counts as writing.

Reports every cell where her line and his line reduce to the same stems.
Theme names are shared by design and are skipped.

Usage:
  python3 tools/qa_armirror.py                 report every ar and arz file
  python3 tools/qa_armirror.py FILE...         report only these files
  python3 tools/qa_armirror.py --check         gate mode: compare every file with
                                               tools/armirror_baseline.json, exit 1
                                               on a file above its recorded count
  python3 tools/qa_armirror.py --save-base     re-derive the baseline file
  python3 tools/qa_armirror.py --fail FILE...  exit 1 if any named file has a hit

The baseline holds a count per file keyed by the file's sha256, the way
qa_essdup does. A file that is not in the baseline must read 0. An edited file
keeps its recorded ceiling until someone re-derives the baseline, so a year
being rebuilt can only go down.
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

CONTENT = Path(__file__).resolve().parent.parent / "app" / "content"
BASELINE = Path(__file__).resolve().parent / "armirror_baseline.json"

HARAKAT = re.compile(r"[\u064B-\u0652\u0670\u0640]")
PUNCT = re.compile(r"[.,،؛:!?؟\"'()\-\u2013\u2014]")
SPACE = re.compile(r"\s+")

CLITIC = ("وال", "بال", "كال", "فال", "لل", "ال", "و", "ف", "ب", "ك", "ل")
SUFFIX = ("ها", "هم", "هن", "كم", "كن", "نا", "ين", "ون", "ات", "ان", "ه", "ك", "ي", "ا")
PREFIX = ("بت", "هت", "ات", "ست", "ت", "ي", "ب", "ه", "ن")

SHARED = re.compile(r"/detail/(chal)?[Tt]hemes\[\d+\]/name$")


def norm(s):
    s = HARAKAT.sub("", s.strip())
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    s = s.replace("ى", "ي").replace("ة", "ه")
    s = PUNCT.sub(" ", s)
    return SPACE.sub(" ", s).strip()


def stem_word(w):
    for p in CLITIC:
        if w.startswith(p) and len(w) - len(p) >= 3:
            w = w[len(p):]
            break
    for p in PREFIX:
        if w.startswith(p) and len(w) - len(p) >= 3:
            w = w[len(p):]
            break
    for s in SUFFIX:
        if w.endswith(s) and len(w) - len(s) >= 3:
            w = w[:-len(s)]
            break
    return w


def stem(s):
    return " ".join(stem_word(w) for w in norm(s).split())


def dice(a, b):
    A, B = Counter(a.split()), Counter(b.split())
    if not A or not B:
        return 0.0
    return 2 * sum((A & B).values()) / (sum(A.values()) + sum(B.values()))


def pairs(obj, path=""):
    if isinstance(obj, dict):
        if {"m", "f"} <= set(obj) and isinstance(obj["m"], str):
            yield path, obj["m"], obj["f"]
            return
        for k, v in obj.items():
            yield from pairs(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from pairs(v, f"{path}[{i}]")


def count_file(f):
    data = json.loads(f.read_text(encoding="utf-8"))
    hits = []
    for decan, entry in data.items():
        for path, m, fcell in pairs(entry):
            if SHARED.search(path):
                continue
            a, b = stem(m), stem(fcell)
            score = 1.0 if a == b else dice(a, b)
            if score >= 0.85:
                hits.append((decan, path, round(score, 2), m, fcell))
    return hits


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def all_files():
    seen = {}
    for f in sorted(CONTENT.glob("ar*.json")) + sorted(CONTENT.glob("arz*.json")):
        seen[f.name] = f
    return [seen[k] for k in sorted(seen)]


def main(argv):
    args = argv[1:]
    if "--save-base" in args:
        base = {f.name: {"sha256": sha(f), "cells": len(count_file(f))} for f in all_files()}
        BASELINE.write_text(json.dumps(base, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print(f"baseline written: {len(base)} files, {sum(v['cells'] for v in base.values())} cells")
        return 0
    if "--check" in args:
        base = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
        bad = 0
        total = 0
        for f in all_files():
            n = len(count_file(f))
            total += n
            recorded = base.get(f.name, {}).get("cells", 0)
            if n > recorded:
                print(f"FAIL {f.name}: {n} mirrored cells, baseline {recorded}")
                bad += 1
        print(f"armirror: {bad} files above baseline, {total} cells across {len(all_files())} files")
        return 1 if bad else 0
    files = [Path(a) for a in args if not a.startswith("--")] or all_files()
    total = 0
    for f in files:
        hits = count_file(f)
        if hits:
            print(f"\n{f.name}: {len(hits)}")
            for decan, path, score, m, fcell in hits:
                print(f"  d{decan} {path} {score}")
                print(f"    m: {m}")
                print(f"    f: {fcell}")
        total += len(hits)
    print(f"\n{total} mirrored cells across {len(files)} files")
    if "--fail" in args:
        return 1 if total else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
