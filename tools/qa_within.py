#!/usr/bin/env python3
"""qa_within - repeats inside one decan.

Two cells that say the same thing in one decan tell the reader nothing the second time. This counts,
per decan and per column, every pair among traits, chals and boosts that shares three or more content
tokens, and flags any pair sharing a proper noun. It also flags an essence that appears word for word
inside the bridge, because then the bridge has added nothing.
  python3 qa_within.py FILE.json [FILE2 ...]
"""
import json,re,sys
from collections import Counter
AR=re.compile(r'[\u0621-\u064A]+'); LAT=re.compile(r"[a-z']+")
STOP=set('the and you your that this with from have will not for are was were they them their what when before after into out one two'.split())
def toks(s):
    if AR.search(s): ws=[w for w in AR.findall(s)]
    else: ws=[w for w in LAT.findall(s.lower()) if w not in STOP]
    return [w for w in ws if len(w)>2]
def shared(a,b):
    A,B=Counter(toks(a)),Counter(toks(b))
    return sum((A&B).values()), set(A)&set(B)
def proper(s):
    if AR.search(s): return set()
    return {w for w in LAT.findall(s) if w[:1].isupper()} - {'The','You','Your','Nobody','Somebody','When','Before','After','In','Today','What','They','Umm'}
def main(paths):
    for p in paths:
        d=json.load(open(p,encoding='utf-8')); bad=0
        for k in sorted(d,key=int):
            det=d[k]['detail']
            for side in ('m','f'):
                cells=[]
                for f in ('traits','chals','boosts'):
                    for i,c in enumerate(det[f]): cells.append((f,i,c[side]))
                for i in range(len(cells)):
                    for j in range(i+1,len(cells)):
                        n,sh=shared(cells[i][2],cells[j][2])
                        pn=proper(cells[i][2])&proper(cells[j][2])
                        if n>=3 or pn:
                            bad+=1
                            print(f'  d{k} {side} {cells[i][0]}[{cells[i][1]}] ~ {cells[j][0]}[{cells[j][1]}] shared={n} {sorted(sh)[:5]} proper={sorted(pn)}')
                            print('     A:',cells[i][2]); print('     B:',cells[j][2])
            for side in ('m','f'):
                e=det['essence'][side]
                for part in d[k]['bridge'][side].split('. '):
                    if part.strip()==e.strip():
                        bad+=1; print(f'  d{k} {side} essence repeated verbatim in bridge')
        print('%-28s within-decan repeats: %d'%(p.split('/')[-1],bad))
main(sys.argv[1:])
