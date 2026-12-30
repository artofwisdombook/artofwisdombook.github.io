#!/usr/bin/env python3
"""Dialect: does an MSA file carry Egyptian forms inside its MSA sentences?

Built 30 Dec after ar_m09 was found live with مبسوط x4, كملت x1, الفاضي x2 - Egyptian words inside
MSA sentences. The register check (qa_register.py, and the gate's register line) could not have
caught them and is not this check: "register" in this tree means said-to-the-reader vs
said-about-somebody, English second person, and it holds no Arabic word list at all.

THE LIST IS MEASURED, NOT REMEMBERED. Every marker is a token the Egyptian files use and the MSA
files use zero times, counted over all 40 arz files and all 47 ar files on this run. That contrast
is what keeps the check honest: ب+masdar forms (بتصليح، بترتيب، بتفسير) are correct MSA and appear
in both corpora, so they never become markers; and verbs ending in ـكي (اتركي، تحكي، تشتكي) are
correct MSA and are used by both. The first list I wrote by hand (عندك، منك، هو، تحكي، اتركي)
flagged 47 of 47 MSA files and was wrong in every one.

EVERY SECTION IS READ, name and bridge included. Six of ar_m09's seven hits were in the bridge
narrative, which no content check in this tree reads.

Token-exact, never substring: "دي" matches اقتصادي and "ده" matches عنده in a substring scan.

usage: python3 tools/qa_dialect.py [app/content/ar_m09.json ...]   (default: every MSA file)
       python3 tools/qa_dialect.py --json > /tmp/dialect.json
       python3 tools/qa_dialect.py --list        (print the measured marker list and stop)
Exit 0 always: this is a debt report until the swept years are given a baseline.
"""
import json, glob, os, re, sys

MARKS = re.compile(r'[\u064B-\u0652\u0670\u0640]')
LETTERS = re.compile(r'[\u0621-\u064A]+')
MAP = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي', 'ة': 'ه', 'ؤ': 'و', 'ئ': 'ي'})
# Class 1: a closed set of Egyptian function words, taken from the Egyptian corpus and read once.
# A hit is certain: MSA does not write these words.
FIXED = {
    'مش', 'ده', 'دي', 'دول', 'ايه', 'عشان', 'كده', 'لسه', 'خلاص', 'اوي', 'كمان', 'كام',
    'ازاي', 'فين', 'ليه', 'دلوقتي', 'برضو', 'مبسوط', 'مبسوطه', 'اهو', 'طب', 'خالص',
    'بتاع', 'بتاعه', 'بتاعت', 'بتاعك', 'بتاعتك', 'بتاعهم', 'بتاعتها', 'بتوعه', 'بتوعك', 'كملت',
}
# Class 2: the Egyptian ب/هـ imperfect and future. A hit is likely, not certain: ب + a Form II/III
# masdar (بتصليح، بترتيب، بتفسير) is correct MSA and looks identical, so these are listed for a read
# rather than counted as debt. Tokens starting بت+ت are dropped: that is where the masdars live.
PREFIX = ('بت', 'هت')
PREFIX_SKIP_THIRD = 'ت'
# Class 3: idioms. The single word is fine MSA; the phrase is not.
PHRASES = ('على الفاضي', 'علي الفاضي', 'على الآخر', 'علي الآخر', 'في الآخر', 'على طول', 'علي طول')
STOP = {'ذكي', 'تركي', 'بتلات', 'بتارخ', 'بتارخي', 'بتل', 'بتول', 'بترول', 'بتاء', 'بتات',
        'هتاف', 'هتلر', 'ترك', 'بت', 'هت'}


def toks(s):
    return LETTERS.findall(MARKS.sub('', (s or '').lower()).translate(MAP))


def strings(o, path=''):
    """Every string in the file, with its path - name and bridge included."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from strings(v, path + '/' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from strings(v, path + '/%d' % i)
    elif isinstance(o, str) and o.strip():
        yield path, o


def corpus_counts(pattern):
    c = {}
    for p in glob.glob(pattern):
        D = json.load(open(p, encoding='utf-8'))
        for _, text in strings(D):
            for t in toks(text):
                c[t] = c.get(t, 0) + 1
    return c


def scan(D):
    """Returns (certain hits, likely hits, phrase hits) over every string in the file."""
    certain, likely, phrases = {}, {}, {}
    for path, text in strings(D):
        for t in set(toks(text)):
            if t in FIXED:
                certain[t] = certain.get(t, 0) + 1
            elif t not in STOP and len(t) >= 4 and t[:2] in PREFIX and t[2:3] != PREFIX_SKIP_THIRD:
                likely[t] = likely.get(t, 0) + 1
        flat = MARKS.sub('', text.lower()).translate(MAP)
        for ph in PHRASES:
            if ph in flat:
                phrases[ph] = phrases.get(ph, 0) + 1
    return certain, likely, phrases


def main(argv):
    named = [a for a in argv[1:] if not a.startswith('--')]
    if '--list' in argv:
        print('certain:', ' '.join(sorted(FIXED)))
        print('phrases:', ' | '.join(PHRASES))
        return 0
    paths = named or sorted(glob.glob('app/content/ar_m*.json'))
    out = {}
    for p in paths:
        D = json.load(open(p, encoding='utf-8'))
        c, l, ph = scan(D)
        out[os.path.basename(p)[:-5]] = {'certain': c, 'likely': l, 'phrases': ph}
    if '--json' in argv:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    print('%-12s %8s %7s %8s  %s' % ('file', 'certain', 'likely', 'phrases', 'top'))
    for k, v in sorted(out.items(), key=lambda kv: -(sum(kv[1]['certain'].values()) + sum(kv[1]['phrases'].values()))):
        nc = sum(v['certain'].values()); nl = sum(v['likely'].values()); np_ = sum(v['phrases'].values())
        if not (nc or nl or np_):
            continue
        top = sorted(list(v['certain'].items()) + list(v['phrases'].items()), key=lambda x: -x[1])[:6]
        print('%-12s %8d %7d %8d  %s' % (k, nc, nl, np_, ' '.join('%s:%d' % x for x in top)))
    tot_c = sum(sum(v['certain'].values()) for v in out.values())
    tot_p = sum(sum(v['phrases'].values()) for v in out.values())
    tot_l = sum(sum(v['likely'].values()) for v in out.values())
    dirty = [k for k, v in out.items() if v['certain'] or v['phrases']]
    print('')
    print('%d of %d MSA files carry a certain Egyptian marker or idiom (%d occurrences); %d likely ب/هـ forms for a read.'
          % (len(dirty), len(out), tot_c + tot_p, tot_l))
    print('report only - no baseline, no gate check. Sweep one file at a time and correct in place.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
