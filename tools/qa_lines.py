#!/usr/bin/env python3
"""qa_lines - the step-zero line list, and the checker for it.

The cell measures cannot see a copied line: qa_dup needs the whole cell to match, qa_lcs
needs enough words to align, and both are satisfied when the rest of the cell is new. 2006
measured 0 on qa_lcs, 0 verbatim on qa_dup and 0 identical on sentdup while 260 of its
lines sat verbatim in 2007. This is the list that catches them before they are written.

  build   python3 tools/qa_lines.py build > aow-lines.tsv
          one normalised line per row, with the cycles it appears in:
              normalised-line <TAB> m07,m12,m24
  check   python3 tools/qa_lines.py check CANDIDATE.json [--list aow-lines.tsv] [--exclude m23]
          --exclude drops cycles you expect to match: use it when you are re-checking a year
          that is already delivered, otherwise the file matches itself.
          prints every sentence of the candidate that already exists in the list, with
          decan, section, index, gender and the cycles it came from.

Normalisation, so a writer can match by hand as well: lowercase, keep a-z 0-9 and single
spaces, drop every other character, collapse runs of spaces. Sentences are split on . ! ?
followed by a space. Lines under three words are left out of the list: they are too short
to be a copy and would flood it.

Band, 29 Dec 2026: 100,349 sentences across the 44 served years, 91,574 distinct normalised
lines, and only 92 lines appear in more than one year. A line of yours that is already in
the list is a copy from the book, not a coincidence.
"""
import glob, json, os, re, sys
import common

SECTIONS = ('traits', 'chals', 'boosts')
LIFE = ('work', 'love', 'pressure')
EXTRA = ('image', 'essence', 'step')


def sents(s):
    return [re.sub(r'\s+', ' ', x).strip() for x in re.split(r'(?<=[.!?])\s+', (s or '').strip()) if x.strip()]


def norm(s):
    return common.norm(s)


def cells(D):
    for dec in sorted([k for k in D if str(k).isdigit()], key=int):
        det = D[dec].get('detail') or {}
        for sec in SECTIONS:
            for i, it in enumerate(det.get(sec) or []):
                if isinstance(it, dict):
                    yield dec, sec, str(i), it
        for sec in LIFE:
            v = (det.get('life') or {}).get(sec) or {}
            if isinstance(v, dict):
                yield dec, 'life.' + sec, '-', v
        for sec in EXTRA:
            v = det.get(sec) or {}
            if isinstance(v, dict):
                yield dec, sec, '-', v


def build(lang='en'):
    lines = {}
    for p in sorted(glob.glob(os.path.join('app', 'content', '%s_m*.json' % lang))):
        m = re.match(r'%s_m(\d\d)\.json$' % lang, os.path.basename(p))
        if not m:
            continue
        D = json.load(open(p, encoding='utf-8'))
        if len([k for k in D if str(k).isdigit()]) != 36:
            continue
        cyc = 'm' + m.group(1)
        for dec, sec, i, c in cells(D):
            for g in ('m', 'f'):
                t = c.get(g)
                if isinstance(t, str):
                    for s in sents(t):
                        n = norm(s)
                        if len(n.split()) < 3:
                            continue
                        lines.setdefault(n, set()).add(cyc)
    print("# aow line list, every normalised line of every delivered %s year" % lang)
    print("# normalised-line<TAB>cycles-it-appears-in. Normalisation: lowercase, every script kept, "
          "harakat and tatweel stripped, single spaces.")
    for n in sorted(lines):
        print("%s\t%s" % (n, ','.join(sorted(lines[n]))))


def check(path, listpath, exclude=()):
    table = {}
    for row in open(listpath, encoding='utf-8'):
        if row.startswith('#') or '\t' not in row:
            continue
        n, cyc = row.rstrip('\n').split('\t', 1)
        table[n] = cyc
    D = json.load(open(path, encoding='utf-8'))
    hits = 0
    for dec, sec, i, c in cells(D):
        for g in ('m', 'f'):
            t = c.get(g)
            if isinstance(t, str):
                for s in sents(t):
                    n = norm(s)
                    if len(n.split()) < 3:
                        continue
                    if n in table:
                        cyc = [c for c in table[n].split(',') if c not in exclude]
                        if not cyc:
                            continue
                        hits += 1
                        print("  d%s %s[%s].%s  in %s\n     %s" % (dec, sec, i, g, ','.join(cyc), s))
    print("%s: %d line(s) already in the book" % (path, hits))
    return 1 if hits else 0


def main(argv):
    if len(argv) < 2 or argv[1] not in ('build', 'check'):
        print(__doc__)
        return 2
    if argv[1] == 'build':
        build(sys.argv[2] if len(sys.argv) > 2 else 'en')
        return 0
    path = argv[2]
    listpath = argv[argv.index('--list') + 1] if '--list' in argv else 'aow-lines.tsv'
    exclude = set(argv[argv.index('--exclude') + 1].split(',')) if '--exclude' in argv else set()
    return check(path, listpath, exclude)


if __name__ == '__main__':
    sys.exit(main(sys.argv))
