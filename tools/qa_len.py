import json, re, sys
SENT = re.compile(r'[.!?؟]+')
def flat(v,acc):
    if isinstance(v,str): acc.append(v)
    elif isinstance(v,list):
        for x in v: flat(x,acc)
    elif isinstance(v,dict):
        for x in v.values(): flat(x,acc)
    return acc
def lines_of(det):
    out=[]
    for grp in ('traits','chals'):
        for it in det.get(grp,[]) or []:
            flat(it,out)
    for fld in ('work','love','pressure'):
        v=(det.get('life') or {}).get(fld)
        if v: flat(v,out)
    return out
def sentences(f, decans=None):
    d=json.load(open('/workspace/aow/app/content/%s.json'%f,encoding='utf-8'))
    out=[]
    for k in sorted(d, key=lambda x:int(x) if x.isdigit() else 999):
        if decans and int(k) not in decans: continue
        for l in lines_of(d[k]['detail']):
            for s in SENT.split(l):
                s=s.strip()
                if s: out.append(s)
    return out
def stats(f, decans=None):
    ss=sentences(f,decans)
    if not ss: return None
    ws=[len(s.split()) for s in ss]
    over=sum(1 for x in ws if x>20)
    return dict(file=f, decans=('all' if not decans else len(decans)), sentences=len(ws),
                mean=round(sum(ws)/len(ws),1), over20=over, pct=round(100*over/len(ws),1), max=max(ws))
if __name__=='__main__':
    for f in sys.argv[1:]:
        print(stats(f))
