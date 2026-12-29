#!/usr/bin/env python3
"""Rank live years by how likely they are to be word-swaps, without reading them.

For every live English year: the mean token overlap between his cell and her cell across all
864 pairs, the same over the last sentence of the 108 life cells (the act), and the counts at
0.6 and 0.85. Higher means more shared vocabulary, which is a prior for a word-swap, not proof:
a synonym swap scores low (1979 scored 0.14 while saying the same act in other words), and a
copied column scores low too. Read the top of the list first, but the read decides.

Usage: python3 tools/qa_rank.py [--reads]
"""
import json, glob, os, re, sys
from collections import Counter

STOP = set("""a an the and or but if then than that this these those to of in on at for with without from by as
is are was were be been being do does did doing have has had you your yours yourself he him his she her hers they
them their it its i we us our not no so up out down off over under again still just only also very too more most
less least when while after before until because about into onto through what which who whom whose there here one
some any all both each every many much few other another same own will would can could shall should may might must
let lets get got""".split())

def words(s):
    return set(w for w in re.findall(r"[a-z']+", (s or '').lower()) if w not in STOP and len(w) > 2)

def last_sentence(s):
    parts = [p for p in re.split(r'(?<=[.!?])\s+', (s or '').strip()) if p]
    return parts[-1] if parts else ''

def year_of(name):
    c = int(name[4:])
    return 1984 + c if c <= 27 else 1969 + (c - 45)

def measure(path):
    D = json.load(open(path))
    pairs = []
    life = []
    for dk in D:
        if not str(dk).isdigit():
            continue
        det = D[dk].get('detail') or {}
        for sec in ('traits', 'chals', 'boosts'):
            for it in det.get(sec) or []:
                m, f = it.get('m'), it.get('f')
                if isinstance(m, str) and isinstance(f, str):
                    pairs.append((m, f))
        for k in ('work', 'love', 'pressure'):
            a = (det.get('life') or {}).get(k) or {}
            m, f = a.get('m'), a.get('f')
            if isinstance(m, str) and isinstance(f, str):
                pairs.append((m, f))
                life.append((last_sentence(m), last_sentence(f)))
    def ov(m, f):
        A, B = words(m), words(f)
        return len(A & B) / max(1, min(len(A), len(B)))
    po = [ov(m, f) for m, f in pairs]
    lo = [ov(m, f) for m, f in life]
    ident = sum(1 for m, f in pairs if m.strip() == f.strip())
    return dict(n=len(po), mean=sum(po) / len(po), c60=sum(1 for x in po if x >= .6),
                c85=sum(1 for x in po if x >= .85), ident=ident,
                lmean=sum(lo) / max(1, len(lo)), lc60=sum(1 for x in lo if x >= .6))

def main():
    rows = []
    for p in sorted(glob.glob('app/content/en_m*.json')):
        name = os.path.basename(p)[:-5]
        if name == 'en_merge':
            continue
        r = measure(p)
        r['name'] = name
        r['year'] = year_of(name)
        rows.append(r)
    rows.sort(key=lambda r: -r['mean'])
    print('%-6s %-5s %6s %6s %6s %6s %6s %6s' % ('file', 'year', 'mean', '>=0.6', '>=0.85', 'ident', 'life', 'life.6'))
    for r in rows:
        print('%-6s %-5d %6.2f %6d %6d %6d %6.2f %6d' % (r['name'], r['year'], r['mean'], r['c60'], r['c85'],
                                                         r['ident'], r['lmean'], r['lc60']))
    print('\nmean of all years: %.2f' % (sum(r['mean'] for r in rows) / len(rows)))

if __name__ == '__main__':
    main()
