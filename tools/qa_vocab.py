# -*- coding: utf-8 -*-
"""qa_vocab - the British vocabulary class: words whose American counterpart is a DIFFERENT OBJECT.

WHY THIS EXISTS (Main, 2 Jan 06:51). Spelling is closed. What the reader found next is not spelling: it is
vocabulary. "A woman on a pavement with a bag" is a woman standing in the road to an American reader, because
pavement there means the road surface and the walking strip is the sidewalk. A loaf of bread on the pavement and
forty children on the pavement are the same fault: the picture changes, not the spelling.

So this class is built the same way the spelling class is built, with one difference: the table is a MEANING
table. Each entry is a British word whose American counterpart is a different object. Inflections are generated
by pattern from the head word (-s, -es, -ies), and multiword forms are listed, because "in the post" is not the
word "post".

WHAT IT DOES NOT DO. It does not swap. A word is reported with its whole cell and the reader decides: some cells
take the American word, some need rewriting because the object is in the scene (a pavement in a picture of a
street is a place, and "sidewalk" may not fit the sentence's rhythm), and some are the ordinary word in both
countries (flat, lift, queue) and must not be touched on a count. The counts are on the served files, with the
version string printed beside them.

  python3 tools/qa_vocab.py --live            # fetch the served files with a cache-buster, count, print
  python3 tools/qa_vocab.py --dir /tmp/live   # count on a directory already fetched
  python3 tools/qa_vocab.py --tree            # count on app/content (this tree, not the served files)
  python3 tools/qa_vocab.py --live --word pavement
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")
BASE_URL = "https://artofwisdombook.github.io/app"

# British head word -> American counterpart. Only words whose counterpart is a different OBJECT. Ordinary words
# that happen to be British (flat, lift, queue, autumn) are deliberately absent: a substitution wrecks them.
MEANING = {
    "pavement": "sidewalk",
    "fortnight": "two weeks",
    "queue": "line",
    "trolley": "cart",
    "bin": "trash can",
    "bonnet": "hood",
    "roadworks": "construction",
    "trousers": "pants",
    "letterbox": "mail slot",
    "lorry": "truck",
    "petrol": "gas",
    "rubbish": "trash",
    "biscuit": "cookie",
    "motorway": "highway",
    "chemist": "pharmacy",
    "pram": "stroller",
    "torch": "flashlight",
    "nappy": "diaper",
    "cot": "crib",
    "cooker": "stove",
    "postman": "mail carrier",
    "postbox": "mailbox",
    "postcode": "zip code",
    "car park": "parking lot",
    "zebra crossing": "crosswalk",
    "windscreen": "windshield",
    "number plate": "license plate",
    "dual carriageway": "divided highway",
    "flyover": "overpass",
    "lay-by": "pull-off",
    "sweets": "candy",
    "jumper": "sweater",
    "plaster": "band-aid",
    "paracetamol": "acetaminophen",
    "solicitor": "lawyer",
    "chemist's": "pharmacy",
}

# Multiword forms that are British idiom rather than a head word. Each one is a phrase to count on its own.
PHRASES = {
    "a fortnight": "two weeks",
    "in the post": "in the mail",
    "by post": "by mail",
    "in post": "in the mail",
    "the post": "the mail",
    "post a letter": "mail a letter",
    "post it": "mail it",
    "car boot": "trunk",
    "car boot sale": "swap meet",
    "off licence": "liquor store",
    "dual carriageway": "divided highway",
    "zebra crossing": "crosswalk",
}

# Words Main ruled OUT of the class by name (queue came back IN on 2 Jan 07:00: every cell he read meant a line
# of people), kept here so the count prints them as excluded rather than
# silently missing. A number nobody can find is worse than a number that says why it is not counted.
EXCLUDED = {"flat", "lift", "autumn"}
# REPORT ONLY, not fixes: the American counterpart is the same object or the word is understood in the US.
# These are counted and shown so the number is visible, but no cell is touched on the strength of the count.
REPORT_ONLY = {"jug", "tin", "tap", "cupboard", "shop", "term", "mark", "holiday", "revision", "wardrobe",
               "nursery", "primary school", "secondary school", "headmaster", "mobile phone", "hoover",
               "telly", "bin liner", "estate agent", "dummy", "trainers", "courgette", "aubergine",
               "takeaway", "serviette", "crisps", "chips", "chemist's"}

# THE SYMBOL CLASS (Main, 2 Jan 06:55). The currency class counted words - pound, pence, dollar, sterling - and
# two cells carried the money in a glyph, so "0 currency" was true about the words and false about the money.
# A symbol is a character, not a word, so it gets its own pattern and its own line in the count.
CURRENCY_SYMBOL = re.compile(r"[\u00a3\u0024\u20ac\u00a5\u20b9\u20a4]|\b(?:GBP|USD|EUR|EGP|SAR|AED)\b")

PLURAL = re.compile(r"(?:s|es|ies)$")


def inflections(head):
    """The forms of a head word this class should count: the word, its plural, and the -es/-ies forms."""
    forms = {head}
    if head.endswith("y"):
        forms.add(head[:-1] + "ies")
    if head.endswith(("s", "x", "ch", "sh")):
        forms.add(head + "es")
    forms.add(head + "s")
    if head.endswith("s"):
        forms.add(head)
    return forms


def convert(text):
    """The meaning map applied to a string: inflected head words and phrases, case preserved.

    Used by the re-record check to prove that a containment rise came from this pass and not from a rewrite."""
    def cased(src, repl):
        if src.isupper() and len(src) > 1:
            return repl.upper()
        return repl[0].upper() + repl[1:] if src[0].isupper() else repl
    out = text
    for phrase, repl in sorted(PHRASES.items(), key=lambda kv: -len(kv[0])):
        out = re.sub(r"\b" + re.escape(phrase) + r"\b", lambda m: cased(m.group(0), repl), out, flags=re.I)
    forms = {}
    for head in MEANING:
        if head in EXCLUDED:
            continue
        for f in inflections(head):
            forms[f] = MEANING[head]
    for form, repl in sorted(forms.items(), key=lambda kv: -len(kv[0])):
        out = re.sub(r"\b" + re.escape(form) + r"\b", lambda m: cased(m.group(0), repl), out, flags=re.I)
    return out


def walk_strings(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, "%s.%s" % (path, k) if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, "%s[%d]" % (path, i))
    elif isinstance(obj, str):
        yield path, obj


def column_of(path):
    last = path.rsplit(".", 1)[-1].split("[")[0]
    return last if last in ("f", "m") else ""


def fetch_live(dest):
    os.makedirs(dest, exist_ok=True)
    cb = subprocess.check_output(["date", "+%s%N"]).decode().strip()
    sw = subprocess.check_output(["curl", "-fsS", "%s/sw.js?cb=%s" % (BASE_URL, cb)]).decode("utf-8", "replace")
    version = re.search(r"aow-app-v\d+", sw)
    names = [os.path.basename(p) for p in
             sorted(glob.glob(os.path.join(CONTENT, "en_*.json")))
             + [os.path.join(CONTENT, "dates.json"), os.path.join(CONTENT, "rel.json")]]
    for n in names:
        raw = subprocess.check_output(["curl", "-fsS", "%s/content/%s?cb=%s" % (BASE_URL, n, cb)])
        open(os.path.join(dest, n), "wb").write(raw)
    return version.group(0) if version else "version string not found", cb, len(names)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--dir")
    ap.add_argument("--tree", action="store_true")
    ap.add_argument("--word")
    a = ap.parse_args()
    if a.live:
        dest = "/tmp/live_vocab"
        version, cb, n = fetch_live(dest)
        print("SERVED FILES: %d fetched with a cache-buster, sw.js says %s (cb=%s)" % (n, version, cb))
    elif a.dir:
        dest = a.dir
        print("DIRECTORY: %s (not the served files unless it was fetched with a cache-buster)" % dest)
    elif a.tree:
        dest = CONTENT
        print("THIS TREE: app/content, not the served files")
    else:
        ap.error("give --live, --dir or --tree")
    paths = sorted(glob.glob(os.path.join(dest, "*.json")))
    heads = [h for h in MEANING if h not in EXCLUDED]
    forms = {}
    for h in heads:
        for f in inflections(h):
            forms.setdefault(f, set()).add(h)
    for p in PHRASES:
        forms.setdefault(p, set()).add(p)
    if a.word:
        forms = {k: v for k, v in forms.items() if a.word in k or a.word in v}
    rx = re.compile(r"\b(" + "|".join(sorted((re.escape(f) for f in forms), key=len, reverse=True)) + r")\b", re.I)
    print("SCOPE: %d files, %d head words in the meaning table, %d forms after inflection, %d phrases; "
          "excluded by name: %s" % (len(paths), len(heads), len(forms), len(PHRASES),
                                    ", ".join(sorted(EXCLUDED))))
    counts = {}
    cells = {}
    fields = 0
    for p in paths:
        data = json.load(open(p, encoding="utf-8"))
        for field, text in walk_strings(data):
            fields += 1
            for m in rx.finditer(text):
                head = sorted(forms[m.group(0).lower()])[0]
                key = (head, m.group(0).lower())
                counts[key] = counts.get(key, 0) + 1
                cells.setdefault(key, []).append((os.path.basename(p), field, column_of(field), text))
    print("FIELDS WALKED: %d" % fields)
    syms = []
    for p in paths:
        data = json.load(open(p, encoding="utf-8"))
        for field, text in walk_strings(data):
            for m in CURRENCY_SYMBOL.finditer(text):
                syms.append((os.path.basename(p), field, column_of(field), m.group(0), text))
    print("CURRENCY SYMBOLS, searched as characters: %d occurrence(s)" % len(syms))
    for reg, field, col, sym, text in syms:
        print("   %-14s %-34s %-3s %s  | %s" % (reg, field, col or "-", sym, text))
    print("")
    total = 0
    for (head, form), n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
        total += n
        print("%-14s %-14s %3d  -> %s" % (form, "(%s)" % head if form != head else "", n, MEANING.get(head, "")))
    print("TOTAL %d occurrence(s) over %d distinct form(s)" % (total, len(counts)))
    print("")
    for (head, form), rows in sorted(cells.items(), key=lambda kv: -len(kv[1])):
        print("== %s -> %s  (%d cell(s))" % (form, MEANING.get(head, ""), len(rows)))
        for reg, field, col, text in rows:
            print("   %-14s %-34s %-3s %s" % (reg, field, col or "-", text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
