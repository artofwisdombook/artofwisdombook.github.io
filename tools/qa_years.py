#!/usr/bin/env python3
"""Invented years, dates and ages in a reading.

Main's rule (29 Dec 2026): no invented years, dates or ages in a reading. A year is a
false memory - the reader did not live it, and for a later birth year the same line is
simply wrong. Keep the object, drop the date.

Flags a cell that names a four-digit year (19xx/20xx) or an age ("at twenty",
"at the age of forty"). Clock times ("at nine", "at twenty to", "at three in the
morning") are not dates and are not flagged.

Usage:  python3 tools/qa_years.py [en_m02 en_m07 ...]   (no args = every en_m*.json)
Exit 1 if any cell is flagged, so a reader can bounce on it.
"""
import json, re, sys, glob, os

YEAR = re.compile(r'\b(?:1[89]|20)\d\d\b')
AGE = re.compile(r"\b(?:at|aged|age of)\s+(?:the age of\s+)?(?:eighteen|sixteen|twenty|thirty|forty|fifty|sixty|"
                 r"twenty-one|twenty-five|thirty-five|forty-five)\b(?!\s+(?:to|past|o'clock)\b)", re.I)

def walk(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items():
            walk(v, '%s/%s' % (path, k), out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, '%s[%d]' % (path, i), out)
    elif isinstance(node, str):
        hit = YEAR.search(node)
        if hit or AGE.search(node):
            out.append((path, node, (hit.group(0) if hit else AGE.search(node).group(0))))

def main(argv):
    names = argv[1:]
    paths = (['app/content/%s.json' % n for n in names] if names
             else sorted(glob.glob('app/content/en_m*.json')))
    total = 0
    for p in paths:
        if not os.path.exists(p):
            print('MISSING %s' % p); total += 1; continue
        out = []
        walk(json.load(open(p)), '', out)
        if out:
            print('== %s  %d flagged' % (os.path.basename(p), len(out)))
            for path, text, hit in out:
                col = 'HER' if path.endswith('/f') else ('HIS' if path.endswith('/m') else '?')
                print('   %-3s %-42s [%s] %s' % (col, path, hit, text[:120]))
            total += len(out)
    print('TOTAL flagged cells: %d over %d file(s)' % (total, len(paths)))
    return 1 if total else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
