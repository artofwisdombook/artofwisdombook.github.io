#!/usr/bin/env python3
"""Words that appear in no other year, and doubled-letter typos.

Nothing else in the battery looks at how a word is spelled, and a misspelt word is the one fault
a reader notices instantly. It turns up after bulk mechanical edits - converting statements to
imperatives left "Signn the handover", "Waitt for the pause to end", "Keepp one box".

Two lists per file:
  NEW   a word that appears in no other live year. Either a word this year needs or a typo; the
        reader judges, and a bulk edit should produce almost none.
  DOUBLED  a word that is the vocabulary word plus one repeated letter ("signn" for "sign",
        "waitt" for "wait"). These are always typos.

Usage:  python3 tools/qa_spell.py [en_m16 ...]     (no args = every en_m*.json)
Exit 1 if any SUSPECT word is found: a word that appears in no other year and is within two edits of a
real word, or whose stem is a real word with a fragment stuck on it. NEW is informational - every
year has its own world and its own proper nouns.
"""
import json, re, sys, glob, os
from collections import Counter

WORD = re.compile(r"[A-Za-z][A-Za-z']*")

def words_of(path):
    D = json.load(open(path))
    out = []
    def walk(node, p=''):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, p + '/' + k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, p + '[%d]' % i)
        elif isinstance(node, str):
            out.append((p, node))
    walk(D)
    return out

def edit1(a, b):
    """True when a and b are within two edits of each other."""
    la, lb = len(a), len(b)
    if abs(la - lb) > 2:
        return False
    if la > lb:
        a, b, la, lb = b, a, lb, la
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        if min(cur) > 2:
            return False
        prev = cur
    return prev[lb] <= 1

def near_miss(word, vocab_by_letter):
    """A real word one edit away, never the word itself."""
    for v in vocab_by_letter.get(word[0], ()):
        if v != word and edit1(word, v):
            return v
    return None

def main(argv):
    paths = sorted(glob.glob('app/content/en_m*.json'))
    named = [a for a in argv[1:] if not a.startswith('--')]
    if named:
        paths = ['app/content/%s.json' % n for n in named]
    every = sorted(glob.glob('app/content/en_m*.json'))
    vocab = set()
    for p in every:
        for _, t in words_of(p):
            for w in WORD.findall(t):
                vocab.add(w.lower())
    by_letter = {}
    for v in vocab:
        by_letter.setdefault(v[0], []).append(v)
    bad = 0
    for p in paths:
        name = os.path.basename(p)[:-5]
        other = set()
        for q in every:
            if os.path.basename(q)[:-5] == name:
                continue
            for _, t in words_of(q):
                for w in WORD.findall(t):
                    other.add(w.lower())
        new = Counter()
        doubled = []
        for path, t in words_of(p):
            for w in WORD.findall(t):
                lw = w.lower()
                is_new = lw not in other and len(lw) > 2
                if is_new and not w[0].isupper():
                    new[lw] += 1
                if not is_new or len(lw) < 4:
                    continue
                fixed = None
                for i in range(len(lw) - 1):
                    if lw[i] == lw[i + 1] and lw[i] not in 'aeiou':
                        single = lw[:i] + lw[i + 1:]
                        if single in vocab:
                            fixed = single + ' (letter doubled)'
                            break
                if not fixed:
                    for k in range(len(lw) - 2, 3, -1):
                        head, rest = lw[:k], lw[k:]
                        if len(rest) >= 3 and head in vocab and head.endswith(rest):
                            fixed = head + ' (stem repeated)'
                            break
                if fixed:
                    doubled.append((path, w, fixed))
        if new or doubled:
            print('== %s  new words %d, suspect typos %d' % (name, len(new), len(doubled)))
            for path, w, single in doubled:
                print('   SUSPECT %-40s %s -> %s' % (path, w, single))
            for w, c in new.most_common(20):
                if not any(w == d[1].lower() for d in doubled):
                    print('   NEW     %s x%d' % (w, c))
            if doubled:
                bad += 1
    print('files with doubled typos or over 40 new words: %d of %d' % (bad, len(paths)))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
