# -*- coding: utf-8 -*-
"""Join and punctuation gate.

Catches the class of damage a mechanical rewrite does:
  * two words joined with no space (lowercase immediately followed by a capital,
    or an Arabic letter followed directly by a Latin letter and vice versa)
  * a sentence that starts lower-case
  * a sentence that ends without punctuation

usage: python3 qa_join.py <content.json> [--json]
Exit 1 when anything is found.
"""
import json, re, sys

AR = "\u0600-\u06ff"
# camel-case join: a lower-case letter directly followed by an upper-case one
JOIN_CAMEL = re.compile(r"[a-z][A-Z]")
# script join: Arabic letter touching a Latin letter either way
JOIN_SCRIPT = re.compile(r"[%s][A-Za-z]|[A-Za-z][%s]" % (AR, AR))
# a word ending in a letter directly followed by a word-start capital is normal
# after a comma, so only flag when there is no space at all (handled above).
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")
TOKEN = re.compile(r"[A-Za-z][A-Za-z']+")

_WORDS = None
_FREQ = None

def corpus(skip=None):
    """Token frequency over the shipped content (the file under test excluded)."""
    global _WORDS, _FREQ
    if _FREQ is None:
        import os, glob, collections
        freq = collections.Counter()
        here = os.path.dirname(os.path.abspath(__file__))
        for path in glob.glob(os.path.join(here, "..", "app", "content", "*.json")):
            if skip and os.path.abspath(path) == os.path.abspath(skip):
                continue
            try:
                blob = open(path, encoding="utf-8").read()
            except OSError:
                continue
            freq.update(t.lower().strip("'") for t in TOKEN.findall(blob))
        _FREQ = freq
        vocab = set(freq)
        try:
            dict_path = os.path.join(here, "en_words.txt")
            vocab.update(open(dict_path, encoding="utf-8").read().split())
        except OSError:
            pass
        _WORDS = vocab
    return _WORDS, _FREQ

def spliced(word, skip=None):
    """True when a token looks like two words run together ('youtake').

    Precision comes from rarity: a real word repeats across the content, an
    artifact of a bad join appears once and splits into two frequent words.
    """
    w = word.lower().strip("'")
    vocab, freq = corpus(skip)
    if len(w) < 7 or w in vocab or freq.get(w, 0) > 1:
        return False
    for i in range(3, len(w) - 2):
        if freq.get(w[:i], 0) >= 3 and freq.get(w[i:], 0) >= 3:
            return True
    return False

AR_LETTER = re.compile(r"[%s]+" % AR)
LAT_LETTER = re.compile(r"[A-Za-z]+")

def foreign(text, lang):
    """A letter from the other script sitting inside a cell.

    Added 30 Dec after arz d1 read 'تdافعي' and arz_m17 read 'وبت ruh له': a word that has been
    corrupted character by character passes every measure that compares text to text - dice,
    cell identity and the register token scan all compare words to words. The alphabet is its own
    check. JOIN_SCRIPT only sees the two scripts touching; this sees one standing alone.
    """
    out = []
    pat = AR_LETTER if lang == "en" else LAT_LETTER
    name = "Arabic" if lang == "en" else "Latin"
    for m in pat.finditer(text):
        out.append(("%s letter inside a %s cell %r"
                    % (name, lang, text[max(0, m.start()-10):m.end()+10]), "script"))
    return out

LABEL = re.compile(r"(/name/[mf]$|/image/[mf]$|/themes/\[\d+\]/name/[mf]$|/chalThemes/\[\d+\]/name/[mf]$)")

def cells(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from cells(v, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from cells(v, path + "/[%d]" % i)
    elif isinstance(node, str):
        yield path, node

def check(text, label=False, skip=None):
    out = []
    for m in JOIN_CAMEL.finditer(text):
        out.append(("joined words %r" % text[max(0, m.start()-8):m.end()+8], "join"))
    for t in TOKEN.findall(text):
        if spliced(t, skip):
            out.append(("possible words run together %r" % t, "suspect"))
    for m in JOIN_SCRIPT.finditer(text):
        out.append(("script join %r" % text[max(0, m.start()-8):m.end()+8], "join"))
    for s in SENT_SPLIT.split(text.strip()):
        s = s.strip()
        if not s:
            continue
        if s[0].isalpha() and s[0].islower():
            out.append(("sentence starts lower-case %r" % s[:30], "case"))
    t = text.strip()
    if label:
        return out
    if t and t[-1] not in ".!?\u061f\u06d4\u2026\"":
        out.append(("no closing punctuation %r" % t[-30:], "punct"))
    return out

def main():
    path = sys.argv[1]
    lang = path.split("/")[-1].split("_")[0]
    data = json.load(open(path, encoding="utf-8"))
    problems = []
    warns = []
    for decan, block in data.items():
        for sub, text in cells(block, "/d%s" % decan):
            for msg, kind in check(text, bool(LABEL.search(sub)), path) + foreign(text, lang):
                if kind == "suspect":
                    warns.append("%s %s: %s" % (path.split("/")[-1], sub, msg))
                else:
                    problems.append("%s %s: %s" % (path.split("/")[-1], sub, msg))
    for w in warns[:20]:
        print("  warn: " + w)
    if "--json" in sys.argv:
        print(json.dumps({"file": path, "problems": problems}, ensure_ascii=False))
    else:
        for p in problems[:60]:
            print("  " + p)
        print("%s: %d join/punctuation problems" % (path.split("/")[-1], len(problems)))
    sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
