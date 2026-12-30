#!/usr/bin/env python3
"""qa_nouns - the object count. One column of one decan at a time.

Counts every content token across the eleven traits and flags any token that appears in three or
more cells. A token in three cells means the decan is about the object rather than about her, unless
the repeat is a deliberate chain - and then the decision is written down, not assumed.

THIS IS A WORKLIST AND NOT A VERDICT, and the reason is the one thing about this script that took a
person to learn: a flag that is a run of cells closing on the same word is a FORMULA, not a copy, and
where the word sits decides which it is. A token appearing in the middle of eleven traits is the
subject of the decan and is how a year stays about one thing; the same token appearing at the end of
three or more cells is a stamp - the writer ran out of an ending and reached for the same one. So read
where the flag sits before changing anything: subject keeps, stamp goes.
  python3 qa_nouns.py FILE.json [--decan 3] [--column f]
"""
import json,re,sys
from collections import defaultdict
AR=re.compile(r'[\u0621-\u064A]+'); LAT=re.compile(r"[a-z']+")
STOP=set("the and you your that this with from have will not for are was were they them their what when before after into out one two she her him his it its".split())
STOP |= set("اللي الذي التي إن ان على في من ما هو هي قبل بعد عند حتى مع هذا هذه ذلك تلك ولا".split())
def toks(s):
    if AR.search(s): return [w for w in AR.findall(s) if len(w)>2]
    return [w for w in LAT.findall(s.lower()) if len(w)>2 and w not in STOP]
args=sys.argv[1:]
paths=[a for a in args if a.endswith('.json')]
dec=None; col=None
if '--decan' in args: dec=args[args.index('--decan')+1]
if '--column' in args: col=args[args.index('--column')+1]
for p in paths:
    d=json.load(open(p,encoding='utf-8'))
    for k in sorted(d,key=int):
        if dec and k!=dec: continue
        for side in ('m','f'):
            if col and side!=col: continue
            cells=[c[side] for c in d[k]['detail']['traits']]
            idx=defaultdict(list)
            for i,c in enumerate(cells):
                for t in set(toks(c)): idx[t].append(i)
            flags={t:v for t,v in idx.items() if len(v)>=3}
            if flags:
                print(f'{p.split("/")[-1]} d{k} {side}:')
                for t,v in sorted(flags.items(),key=lambda x:-len(x[1])):
                    print(f'   {t}: cells {v}')
                    for i in v: print('      t%d'%i, cells[i])
