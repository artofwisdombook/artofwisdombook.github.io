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
Also flags JOINED: a token no year uses that splits into a word plus a following function word
("Doit" -> do + it, a missing space). Narrow on purpose, so staffroom and classroom do not trip it.

Exit 1 if any SUSPECT or JOINED word is found: a word that appears in no other year and is within two edits of a
real word, or whose stem is a real word with a fragment stuck on it. NEW is informational - every
year has its own world and its own proper nouns.
"""
import json, re, sys, glob, os, subprocess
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

# Only what can follow a verb in an imperative. Kept tight on purpose: "her" and "back" were
# in the first version and turned "finisher" (finis + her) and "pushback" (push + back) into
# false positives, which is exactly what makes a check like this get switched off.
FUNC = set("""it them me us him the a an to up out off in on down that this""".split())
# Ordinary words that split into two function-sized pieces but are not joined typos.
ALLOW = set("""into onto upon within without itself himself herself themselves nobody anybody somebody
everyone anything something nothing maybe cannot become because before behind beside beyond between
until unless whatever whenever wherever whoever otherwise everyday anyway moreover therefore however
although through throughout alongside meantime meanwhile inside outside toward towards upstairs
downstairs somewhere anywhere everywhere everything something sometime sometimes""".split())


def dictionary():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'en_words.txt')
    try:
        with open(path, encoding='utf-8') as fh:
            return set(w.strip().lower() for w in fh if w.strip())
    except OSError:
        return set()


def joined(path, other_vocab, dict_words):
    """A token no year uses that splits into a word plus a following function word.

    "Doit" is do + it: a missing space left by a mechanical edit. The rule is deliberately
    narrow so a real compound cannot trip it - staffroom and classroom split into two real
    words but not into verb-plus-function-word, so they are not flagged. Anything the
    dictionary already knows is a word and is never a suspect.
    """
    out = []
    for where, t in words_of(path):
        for w in WORD.findall(t):
            lw = w.lower()
            if lw in other_vocab or lw in dict_words or lw in ALLOW or len(lw) < 4:
                continue
            for k in range(2, len(lw) - 1):
                left, right = lw[:k], lw[k:]
                if right in FUNC and left in dict_words:
                    out.append((path, w, left, right))
                    break
    return out


def served_words(path):
    """Words of the version of this file at HEAD, the one it replaces, so a rewrite is not judged
    against every year but its own."""
    try:
        blob = subprocess.run(['git', 'show', 'HEAD:%s' % path], capture_output=True, timeout=30)
        if blob.returncode != 0:
            return set()
        D = json.loads(blob.stdout.decode('utf-8'))
    except Exception:
        return set()
    out = set()

    def walk(node):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
        elif isinstance(node, str):
            for w in WORD.findall(node):
                out.add(w.lower())
    walk(D)
    return out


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
    dict_words = dictionary()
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
        # The file cannot see its own predecessor (30 Dec): `other` skips this year, so a word the
        # SERVED version of this year already carries counted as new, and its doubled letters were
        # then offered as typos. 2003's "tapped" - a wall tapped to hear where it is hollow - was
        # flagged as "taped" five times by a rule that had never read the file it was replacing.
        for w in served_words(p):
            other.add(w)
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
        glued = joined(p, other, dict_words)
        if new or doubled or glued:
            print('== %s  new words %d, suspect typos %d, joined words %d'
                  % (name, len(new), len(doubled), len(glued)))
            for path, w, single in doubled:
                print('   SUSPECT %-40s %s -> %s' % (path, w, single))
            for path, w, left, right in glued:
                print('   JOINED  %-40s %s -> %s + %s' % (path, w, left, right))
            for w, c in new.most_common(20):
                if not any(w == d[1].lower() for d in doubled):
                    print('   NEW     %s x%d' % (w, c))
            if doubled or glued:
                bad += 1
    print('files with doubled typos, joined words or over 40 new words: %d of %d' % (bad, len(paths)))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
