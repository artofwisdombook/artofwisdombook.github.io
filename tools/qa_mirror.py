"""qa_mirror - the longest shared word run between her cell and his, per slot.

Main, 2 Jan 2027: after any rewrite of ONE column, diff that cell against the OTHER column of the
same slot, not against its own previous version. The coverage ratchet measures a fix against itself;
a mirror lives between her cell and his, and a fix never touches his. The test is the longest shared
run, not the meaning - a pair sharing a decan will always share meaning.

This is a REPORT, never a block. It prints the run length per cell, worst first.
"""
import json, os, re, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = re.compile(r"[a-z']+")

def toks(s):
    return [t for t in W.findall((s or "").lower()) if len(t) >= 2]

def longest_run(a, b):
    """Longest contiguous run of words appearing in both, in order and unbroken."""
    A, B = toks(a), toks(b)
    best, best_words = 0, []
    for i in range(len(A)):
        for j in range(len(B)):
            k = 0
            while i + k < len(A) and j + k < len(B) and A[i + k] == B[j + k]:
                k += 1
            if k > best:
                best, best_words = k, A[i:i + k]
    return best, best_words

def pairs(D):
    for dk in D:
        det = (D[dk] or {}).get("detail") or {}
        for sec, val in det.items():
            if isinstance(val, dict) and ("f" in val or "m" in val):
                yield dk, sec, val.get("f"), val.get("m")
            elif isinstance(val, list):
                for i, it in enumerate(val):
                    if isinstance(it, dict) and ("f" in it or "m" in it):
                        yield dk, "%s[%d]" % (sec, i), it.get("f"), it.get("m")

def measure(path):
    D = json.load(open(path, encoding="utf-8"))
    out = []
    for dk, loc, hers, his in pairs(D):
        if not hers or not his:
            continue
        n, w = longest_run(hers, his)
        out.append((n, dk, loc, " ".join(w)))
    return out

def main():
    argv = sys.argv[1:]
    if not argv:
        print("usage: qa_mirror.py app/content/en_m06.json [more files] | --corpus")
        return 2
    paths = sorted(glob.glob(os.path.join(ROOT, "app/content/en_m*.json"))) if argv[0] == "--corpus" else argv
    rows = []
    for p in paths:
        for n, dk, loc, w in measure(p):
            rows.append((n, os.path.basename(p)[:-5], dk, loc, w))
    rows.sort(reverse=True)
    print("%d cell(s) measured across %d file(s); longest shared word run, worst first" % (len(rows), len(paths)))
    print("%-4s %-9s %-4s %-16s %s" % ("run", "file", "decan", "cell", "shared run"))
    for n, f, dk, loc, w in rows[:40]:
        print("%-4d %-9s %-4s %-16s %s" % (n, f, dk, loc, w[:90]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
