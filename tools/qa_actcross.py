#!/usr/bin/env python3
"""qa_actcross - the cross-pair act screen for a year file.

THE INSIGHT THIS FILE EXISTS FOR
The eleven traits of a decan are laid out index by index in the file, but the reader
does not read them that way. The index is an artefact of how the file is stored, not
of how a person reads the card. So a same-index check misses the cross pairs, and the
cross pairs are common: one decan had his trait 4 and her trait 2 as the same act, his
6 and her 3, his 1 and her 7. Check each of her eleven against all eleven of his.

WHAT IT MEASURES
Same cut as qa_copydice: common.words_ar for ar/arz (which folds harakat and the
feminine marker), English words otherwise, words of three letters or fewer dropped,
multiset dice. It prints every her-vs-his pair at or above the cut.

WHAT THE 0.55 CUT IS FOR
0.55 is a reading list, not a gate. It is deliberately below the copy dice's 0.80
because the fault it looks for hides behind different words: two cells can describe
one act at 0.55 and two different acts can share a noun at 0.70. A pair on this list
is a question, not a verdict. Read the pair and say out loud what he does and what she
does. If the two sentences describe the same act, one of them changes what the person
does, not how it is phrased. If they describe two people, leave it and move on.

A FIX IS RARER THAN A CELL
When a trait changes, her challenges, her boosts, her step, her life cells and her cost
were written against the act that was taken away. Sweep them with the trait, or the
decan reads half-finished.

Usage: python3 qa_actcross.py <year-file.json> [ar|arz|en] [cut] [--all]
  --all prints every pair; without it the eight worst decans are shown.
"""
import json
import sys
from collections import Counter

sys.path.insert(0, '/workspace/repo/tools')
import common


def words(s, lang='en'):
    """common.words_ar returns [] for Latin text, so an English file measured with it reads 0
    everywhere and looks clean. Pick the tokeniser by register, the same way qa_copydice does."""
    toks = common.words_ar(s) if lang in ('ar', 'arz') else common.words(s)
    return Counter(w for w in toks if len(w) > 2)


def dice(a, b):
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        return 0.0
    return 2 * sum((a & b).values()) / (na + nb)


def main(argv):
    path = argv[1]
    lang = argv[2] if len(argv) > 2 else 'ar'
    cut = float(argv[3]) if len(argv) > 3 and not argv[3].startswith('-') else 0.55
    show_all = '--all' in argv
    data = json.load(open(path, encoding='utf-8'))
    total = 0
    per = {}
    for k in [x for x in data if str(x).isdigit()]:
        det = data[k].get('detail') or {}
        traits = det.get('traits') or []
        his = [t.get('m') or '' for t in traits]
        her = [t.get('f') or '' for t in traits]
        pairs = []
        for i, h in enumerate(her):
            for j, m in enumerate(his):
                d = dice(words(h, lang), words(m, lang))
                if d >= cut:
                    pairs.append((round(d, 2), i, j, h, m))
        per[k] = sorted(pairs, reverse=True)
        total += len(pairs)
    print('cross pairs at %.2f+ (reading list, not a gate): %d across %d decans'
          % (cut, total, len([k for k in per if per[k]])))
    order = sorted(per, key=lambda x: -len(per[x]))
    if not show_all:
        order = order[:8]
    for k in order:
        if not per[k]:
            continue
        print(' d%s: %d pair(s)' % (k, len(per[k])))
        for p in per[k]:
            print('   %.2f her[%d] vs his[%d] | %s || %s' % (p[0], p[1], p[2], p[3], p[4]))


if __name__ == '__main__':
    main(sys.argv)
