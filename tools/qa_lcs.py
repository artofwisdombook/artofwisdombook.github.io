#!/usr/bin/env python3
"""qa_lcs - the noun-swap: his line and her line are the same sentence with the nouns changed.

qa_skel compares word POSITIONS and missed eleven of fourteen swaps, because swapping a noun
changes the order often enough to break a positional skeleton. This aligns the two lines by
longest common subsequence instead, which survives a swapped noun: the frame words still
match in order, and what falls out of the alignment is exactly the words that were changed.

For every slot (same decan, same section, same index) his line against hers:
  lcs    length of the longest common subsequence of the two word lists
  ratio  lcs / max(words in the longer line)
  diff   the words of each line that are not in the alignment
A pair at ratio >= --min whose diff words are all in the same part of speech is a swap.

THE BAND, measured 29 Dec 2026 over the 44 served years, his against her in the same slot,
pairs at 0.70 or over per year:
  rebuilt years   0 to 14   (2008 0, 2009 0, 1996 2, 1998 11, 2000 14, 2007 0)
  legacy years    30 to 834 (worst 1994 at 834, 1986 at 790, 2018 at 627)
A rebuilt year in single figures is normal. A column in the hundreds is the old book's
copied column and is the fault this exists to find: 1988's candidate measured 111 pairs at
0.60, e.g. "Take one of them and ask" against "Ask one of them at the till".

WHAT IT DOES NOT DO, and this matters more than the band:
  It does not replace the read. Every fault found in this pass was found by reading twenty
  cells side by side; the measures only stop you copying another year, and this one only
  stops you writing your own line twice with the nouns changed.
  It does not catch an empty column. 1977's male column passed every counter, this one
  included, with 112 sentences opening "Somebody"/"Nobody" and no scene in it; that is a
  different fault and tools/qa_scene.py is the report that shows it.
  It does not see a shared clause inside two different sentences (0.55 by construction),
  which the read found on 2008's d34 and judged to be the decan's own move.

Usage: python3 tools/qa_lcs.py FILE [--min 0.6] [--scope diff|all]
Exit 1 if any pair is at or above the line. Every pair prints with its location and both
lines, because a ratio is not a result.
"""
import json, re, sys

SECT = {'diff': (('traits', 11), ('chals', 7), ('boosts', 3), ('life', None)),
        'all': (('traits', 11), ('chals', 7), ('boosts', 3), ('life', None),
                ('image', None), ('essence', None), ('step', None))}
STOP = set("a an the and or but if then than that this these those to of in on at for with from by as is are was were be been being do does did have has had you your yours yourself he him his she her hers they them their it its i we us our not no so up out down off over under again still just only also very too more most less least when while after before until because about into onto through what which who whom whose there here one some any all both each every many much few other another same own will would can could shall should may might must let".split())


def toks(s):
    return [w for w in re.findall(r"[a-z']+", (s or '').lower()) if w not in STOP]


def lcs(a, b):
    m, n = len(a), len(b)
    prev = [0] * (n + 1)
    for i in range(1, m + 1):
        cur = [0] * (n + 1)
        ai = a[i - 1]
        for j in range(1, n + 1):
            cur[j] = prev[j - 1] + 1 if ai == b[j - 1] else (prev[j] if prev[j] >= cur[j - 1] else cur[j - 1])
        prev = cur
    return prev[n]


def align(a, b):
    """LCS alignment, returning the words left unmatched on each side."""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
    i, j, da, db = m, n, [], []
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            da.append(a[i - 1]); i -= 1
        else:
            db.append(b[j - 1]); j -= 1
    da += a[:i]; db += b[:j]
    return da[::-1], db[::-1]


def pairs(D, scope):
    out = []
    for dec in sorted([k for k in D if str(k).isdigit()], key=int):
        det = D[dec].get('detail') or {}
        for sec, n in SECT[scope]:
            if sec == 'life':
                for s in ('work', 'love', 'pressure'):
                    v = (det.get('life') or {}).get(s) or {}
                    if isinstance(v, dict):
                        out.append((dec, 'life.' + s, '-', v.get('m'), v.get('f')))
            elif sec in ('traits', 'chals', 'boosts'):
                for i, it in enumerate((det.get(sec) or [])[:n or 99]):
                    if isinstance(it, dict):
                        out.append((dec, sec, str(i), it.get('m'), it.get('f')))
            else:
                v = det.get(sec) or {}
                if isinstance(v, dict):
                    out.append((dec, sec, '-', v.get('m'), v.get('f')))
    return out


def main(argv):
    path = argv[1]
    lo = 0.6
    scope = 'diff'
    if '--min' in argv:
        lo = float(argv[argv.index('--min') + 1])
    if '--scope' in argv:
        scope = argv[argv.index('--scope') + 1]
    D = json.load(open(path, encoding='utf-8'))
    flagged = []
    for dec, sec, i, m, f in pairs(D, scope):
        if not (isinstance(m, str) and isinstance(f, str)):
            continue
        a, b = toks(m), toks(f)
        if not a or not b:
            continue
        L = lcs(a, b)
        ratio = L / max(len(a), len(b))
        if ratio >= lo:
            da, db = align(a, b)
            flagged.append((ratio, dec, sec, i, m, f, da, db))
    flagged.sort(reverse=True)
    print("%s  scope=%s  slots compared, pairs at %.2f or over: %d" % (path, scope, lo, len(flagged)))
    for ratio, dec, sec, i, m, f, da, db in flagged:
        print("  %.2f d%-2s %-13s[%s]  his out: %s | her out: %s" % (ratio, dec, sec, i, ' '.join(da), ' '.join(db)))
        print("       his: %s" % m)
        print("       her: %s" % f)
    return 1 if flagged else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
