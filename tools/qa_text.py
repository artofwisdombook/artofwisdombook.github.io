# -*- coding: utf-8 -*-
"""Punctuation and whitespace gate: the defects that pass every other check.

Found in December 2026: 192 lines of 2011 carried the observation's final period
with the new instruction glued after it ("not yours.. Name whose calm"), and the
frame check, the pair screen and the build all passed the file.

Checks every string field of every decan, both columns:
  doubled period   ". ." or ".."
  space before punctuation   " ." " ," " !" " ?" " ؟"
  double space     two or more spaces
  edge space       leading or trailing whitespace

usage: python3 qa_text.py [file.json ...]   (default: every file in app/content)
"""
import json, os, re, sys

DOUBLED = re.compile(r"\.\s*\.")
SPACE_PUNCT = re.compile(r"\s+[.,!?؟؛:]")
DOUBLE_SPACE = re.compile(r"  +")


def scan(text):
    hits = []
    if DOUBLED.search(text):
        hits.append("doubled period")
    if SPACE_PUNCT.search(text):
        hits.append("space before punctuation")
    if DOUBLE_SPACE.search(text):
        hits.append("double space")
    if text != text.strip():
        hits.append("leading/trailing space")
    return hits


def walk(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items():
            walk(v, path + "/" + str(k), out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, path + "[%d]" % i, out)
    elif isinstance(node, str):
        for h in scan(node):
            out.append((path, h, node[:120]))


def check_file(data):
    out = []
    for k in sorted(data.keys(), key=lambda x: (len(x), x)):
        walk(data[k], "d%s" % k, out)
    return out


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import common
    files = sys.argv[1:]
    if not files:
        files = [common.content_path(l, c) for l in common.LANGS for c in range(7, 28)]
    total = 0
    for path in files:
        data = json.load(open(path, encoding="utf-8"))
        out = check_file(data)
        total += len(out)
        print("%s: %d" % (os.path.basename(path), len(out)))
        for p, h, t in out[:5]:
            print("   %s %s: %s" % (p, h, t))
    print("total: %d" % total)
    sys.exit(1 if total else 0)
