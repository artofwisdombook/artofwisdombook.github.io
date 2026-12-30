#!/usr/bin/env python3
"""Per-year check that prints with everything else: dated cells, act overlap, cross-year copies.

Three things Main asked to see on every year in one command.

1. Dated cells. Main's rule (29 Dec): no invented years, dates or ages in a reading. A year is a
   false memory - the reader did not live it, and for a later birth year the same line is simply
   wrong. Keep the object, drop the date. Months and clock times stay; they are not claims about
   the reader's own life.
2. act>=0.6. For each of the 108 life cells, the token overlap between the final sentence of his
   cell and the final sentence of hers - the act. This counts how many pairs say the same move in
   different words. It is the one measure that catches a writer hiding behind synonyms: no
   distance or whole-cell overlap can see it, because the words are different and only the act is
   the same. 1991 v3 sat at 0.21 whole-cell overlap and read 10 of 20 for exactly this reason.
3. Cross-year. How many of the file's cells appear verbatim in another birth year. A copied
   column passes every pair check, because it still differs from his in this year.

Usage:  python3 tools/qa_years.py [en_m02 en_m07 ...]   (no args = every en_m*.json)
Exit 1 if any file has a dated cell, more than 20 cross-year cells, or 4 or more `same` pairs
(two cells in one column saying the same thing).

SAME_BLOCK = 4
SAME_BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "same_baseline.json")


def same_recorded(sha):
    try:
        with open(SAME_BASELINE, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return None
    e = (data.get("files") or {}).get(sha) or {}
    return e.get("same") is measured from the book, not chosen: across the 43 served en years the count of
same-column duplicate pairs per file is 0 in 18 years, 1 in 19, 2 in 5 and 3 in 4 (1981, 1988,
2007, 2008). The worst served year is 3, the median is 1. 2006 came back at 29 - ten times the
worst year in the book - and no gate stopped it; the writer caught it by reading. Block at 4,
report 1 to 3.
"""
import json, re, sys, glob, os
import common

SAME_BLOCK = 4
SAME_BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "same_baseline.json")


def same_recorded(sha):
    try:
        with open(SAME_BASELINE, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return None
    e = (data.get("files") or {}).get(sha) or {}
    return e.get("same")
YEAR = re.compile(r'\b(?:1[89]|20)\d\d\b')
AGE = re.compile(r"\b(?:at|aged|age of)\s+(?:the age of\s+)?(?:eighteen|sixteen|twenty|thirty|forty|fifty|sixty|"
                 r"twenty-one|twenty-five|thirty-five|forty-five)\b(?!\s+(?:to|past|o'clock)\b)", re.I)
STOP = set("""a an the and or but if then than that this these those to of in on at for with without from by as
is are was were be been being do does did doing have has had you your yours yourself he him his she her hers they
them their it its i we us our not no so up out down off over under again still just only also very too more most
less least when while after before until because about into onto through what which who whom whose there here one
some any all both each every many much few other another same own will would can could shall should may might must
let lets get got""".split())

def words(s):
    return set(w for w in common.words(s) if w not in STOP and len(w) > 2)

def last_sentence(s):
    parts = [p for p in re.split(r'(?<=[.!?])\s+', (s or '').strip()) if p]
    return parts[-1] if parts else ''

def walk(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items():
            walk(v, '%s/%s' % (path, k), out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk(v, '%s[%d]' % (path, i), out)
    elif isinstance(node, str):
        hit = YEAR.search(node)
        if hit:
            out.append((path, node, hit.group(0)))

def age_refs(D):
    """Relative age references ("at twenty", "since you were nineteen"), reported only.
    30 Dec: a relative age is anchored to the reader's own life, not to a calendar, and the app
    serves every birth year - a woman of forty reads "at twenty" as her own twenty. It is the
    opposite of a dated cell, so it is counted and never blocks. The English-only AGE pattern
    was also blind to the Arabic construction ("في العشرين"), which 2003 has served since it
    was built; a rule that reads one script cannot police the other."""
    out = []
    def walk2(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                walk2(v, '%s/%s' % (path, k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk2(v, '%s[%d]' % (path, i))
        elif isinstance(node, str):
            m = AGE.search(node)
            if m:
                out.append((path, node, m.group(0)))
    walk2(D, '')
    return out


def cells(D):
    out = []
    for dk in D:
        if not str(dk).isdigit():
            continue
        det = D[dk].get('detail') or {}
        for sec in ('traits', 'chals', 'boosts'):
            for i, it in enumerate(det.get(sec) or []):
                for col in ('m', 'f'):
                    t = it.get(col)
                    if isinstance(t, str) and len(t.strip()) > 12:
                        out.append((dk, sec, i, col, t.strip()))
        for k in ('work', 'love', 'pressure'):
            a = (det.get('life') or {}).get(k) or {}
            for col in ('m', 'f'):
                t = a.get(col)
                if isinstance(t, str) and len(t.strip()) > 12:
                    out.append((dk, 'life.' + k, 0, col, t.strip()))
    return out

def act_measure(D):
    n = 0
    over = 0
    for dk in D:
        if not str(dk).isdigit():
            continue
        det = D[dk].get('detail') or {}
        for k in ('work', 'love', 'pressure'):
            a = (det.get('life') or {}).get(k) or {}
            m, f = last_sentence(a.get('m')), last_sentence(a.get('f'))
            A, B = words(m), words(f)
            if not A or not B:
                continue
            n += 1
            if len(A & B) / max(1, min(len(A), len(B))) >= 0.6:
                over += 1
    return over, n

def near_index(allpaths):
    """Inverted index over every line of every live year, for the soft near-duplicate flag."""
    lines = []
    for p in allpaths:
        name = os.path.basename(p)[:-5]
        for dk, sec, i, col, t in cells(json.load(open(p))):
            lines.append((name, W(t) if False else words(t), t))
    freq = {}
    for _, w, _ in lines:
        for x in w:
            freq[x] = freq.get(x, 0) + 1
    post = {}
    for idx, (_, w, _) in enumerate(lines):
        for x in w:
            post.setdefault(x, []).append(idx)
    return lines, freq, post

NEAR_MIN = 0.70
# Why 0.70 and not 0.80 (29 Dec 2026). The 1996 rebuild came back reading his 4 / hers 3
# against 2000 on the act measure, and it still carried fourteen of 2000's life cells with
# the section frame swapped - "In love" to "At home", "Under pressure" to "When the day goes
# wrong" - and one clause added. At Dice 0.8 every one of those sat under the line and the
# near column reported nothing; at 0.70 they all appear. The clearest case is 1996 d31
# pressure m at 0.81: "On a bad day you lock the thing in and hold the door. The wrong man
# asks the right question out in the yard. Answer with nothing and let the quiet do the
# work." against 2000's "When the day goes wrong you lock the thing in and hold the door.
# The wrong man asks the right question in the yard. Say nothing and let the silence be the
# answer." A pair sharing a domain rather than a draft does not read like that: a domain
# pair sits near the corpus baseline of 1 to 5 shared slots, and the act measure sees it.
# So the line sits where a frame-swapped copy is caught, and 1998 is measured at it.


def near_count(path, name, lines, freq, post):
    """Cells whose line is a paraphrase (Dice >= NEAR_MIN) of a line in another year."""
    out = []
    for dk, sec, i, col, t in cells(json.load(open(path))):
        A = words(t)
        if not A:
            continue
        rare = sorted(A, key=lambda x: freq.get(x, 0))[:3]
        cand = {}
        for x in rare:
            for idx in post.get(x, ()):
                cand[idx] = cand.get(idx, 0) + 1
        best = (0.0, None)
        for idx, hits in cand.items():
            if hits < min(2, len(rare)):
                continue
            other_name, B, other_t = lines[idx]
            if other_name == name:
                continue
            s = 2 * len(A & B) / max(1, len(A) + len(B))
            if s > best[0]:
                best = (s, other_name)
        if best[0] >= NEAR_MIN:
            out.append((dk, sec, i, col, t, best[0], best[1]))
    return out

def same_decan(D, thresh=0.7):
    """Two cells in the same decan and the same column saying the same thing. A reader sees both."""
    out = []
    for dk in D:
        if not str(dk).isdigit():
            continue
        det = D[dk].get('detail') or {}
        for col in ('m', 'f'):
            items = []
            for sec in ('traits', 'chals', 'boosts'):
                for i, it in enumerate(det.get(sec) or []):
                    t = it.get(col)
                    if isinstance(t, str):
                        items.append((sec, i, t.strip(), words(t)))
            for a in range(len(items)):
                for b in range(a + 1, len(items)):
                    if items[a][0] != items[b][0]:
                        continue  # a boost is meant to restate a trait as an instruction
                    A, B = items[a][3], items[b][3]
                    if len(A) < 3 or len(B) < 3:
                        continue
                    sc = 2 * len(A & B) / max(1, len(A) + len(B))
                    if sc >= thresh:
                        out.append((dk, col, items[a][0], items[a][1], items[b][0], items[b][1], sc,
                                    items[a][2], items[b][2]))
    return out

def last_words(D):
    out = {}
    for dk in D:
        if not str(dk).isdigit():
            continue
        det = D[dk].get('detail') or {}
        for sec in ('traits', 'chals', 'boosts'):
            for i, it in enumerate(det.get(sec) or []):
                for col in ('m', 'f'):
                    t = it.get(col)
                    if isinstance(t, str):
                        out[(dk, sec, i, col)] = words(last_sentence(t))
        for k in ('work', 'love', 'pressure'):
            a = (det.get('life') or {}).get(k) or {}
            for col in ('m', 'f'):
                t = a.get(col)
                if isinstance(t, str):
                    out[(dk, 'life.' + k, 0, col)] = words(last_sentence(t))
    return out

def pair_matrix(allpaths):
    """Same decan, section and index; last sentence; content words at 0.6. Split by column.

    A pair whose his-column count is many times its hers-column count is a reworded male column.
    A pair with both counts high and close is a shared world. Median pair in the corpus is 1 and 1;
    the 90th percentile is 5.
    """
    S = {os.path.basename(p)[:-5]: last_words(json.load(open(p))) for p in allpaths}
    res = {}
    names = sorted(S)
    for a in names:
        for b in names:
            if a >= b:
                continue
            A, B = S[a], S[b]
            cm = cf = 0
            for k, x in A.items():
                y = B.get(k)
                if not y or not x:
                    continue
                if len(x & y) / max(1, min(len(x), len(y))) >= 0.6:
                    if k[3] == 'm':
                        cm += 1
                    else:
                        cf += 1
            res[(a, b)] = (cm, cf)
    return res

def chal_open(D):
    """Her and his challenge lines: how many open on the reader, and how many address her at all."""
    out = {}
    for col in ('m', 'f'):
        op = ad = tot = 0
        for dk in D:
            if not str(dk).isdigit():
                continue
            for it in (D[dk].get('detail') or {}).get('chals') or []:
                t = it.get(col)
                if isinstance(t, str) and t.strip():
                    tot += 1
                    if re.match(r'^(you|your|yours)\b', t.strip(), re.I):
                        op += 1
                    if re.search(r'\b(you|your|yours|yourself)\b', t, re.I):
                        ad += 1
        out[col] = (op, ad, tot)
    return out

def main(argv):
    allpaths = sorted(glob.glob('app/content/en_m*.json'))
    named = [a for a in argv[1:] if not a.startswith('--')]
    paths = [p for p in allpaths if not named or os.path.basename(p)[:-5] in named]
    pool = {}
    for p in allpaths:
        for dk, sec, i, col, t in cells(json.load(open(p))):
            pool.setdefault(t, set()).add(os.path.basename(p)[:-5])
    lines, freq, post = near_index(allpaths)
    pairs = pair_matrix(allpaths)
    bad = 0
    print('%-8s %6s %10s %11s %6s %-14s %5s  %-14s %-13s' % ('file', 'dated', 'act>=0.6', 'crossyear', 'near',
          'near top', 'same', 'worst pair h/f', 'chal open/all'))
    details = []
    same_over = []
    for p in paths:
        name = os.path.basename(p)[:-5]
        D = json.load(open(p))
        flags = []
        walk(D, '', flags)
        act_over, act_n = act_measure(D)
        shared = sum(1 for dk, sec, i, col, t in cells(D) if len(pool.get(t, ())) > 1)
        near = near_count(p, name, lines, freq, post)
        top = max(((sum(1 for h in near if h[6] == y), y) for y in {h[6] for h in near}), default=(0, '-'))
        same = same_decan(D)
        co = chal_open(D)
        worst = (0, '-', 0, 0)
        for (a, b), (cm, cf) in pairs.items():
            if name not in (a, b):
                continue
            other = b if a == name else a
            if cm + cf > worst[0]:
                worst = (cm + cf, other, cm, cf)
        print('%-8s %6d %10s %11d %6d %-14s %5d  %-14s %-13s' % (
            name, len(flags), '%d/%d' % (act_over, act_n), shared, len(near),
            '%s x%d' % (top[1], top[0]) if top[1] != '-' else '-', len(same),
            '%s %d/%d' % (worst[1], worst[2], worst[3]) if worst[1] != '-' else '-',
            'chal %d/%d %d' % (co['f'][0], co['f'][2], co['f'][1])))
        for r in same[:6]:
            print('   SAME d%s %s: %s[%d] vs %s[%d] (%.2f)\n      %s\n      %s' % (
                r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7][:100], r[8][:100]))
        if flags:
            details.append((name, flags))
        was = same_recorded(__import__('hashlib').sha256(open(p, 'rb').read()).hexdigest())
        if len(same) >= SAME_BLOCK and (was is None or len(same) > int(was)):
            same_over.append((name, same))
        if flags or shared > 20 or (len(same) >= SAME_BLOCK and (was is None or len(same) > int(was))):
            bad += 1
    for name, flags in details:
        print('== %s  %d dated cell(s)' % (name, len(flags)))
    age_hits = [(os.path.basename(pp)[:-5], age_refs(json.load(open(pp)))) for pp in paths]
    age_hits = [(n, a) for n, a in age_hits if a]
    if age_hits:
        print('age references (relative, reported and not blocking - Main, 30 Dec 09:46): %d cell(s) in %d file(s)'
              % (sum(len(a) for _, a in age_hits), len(age_hits)))
        for n, a in age_hits:
            for path, node, hit in a:
                print('   %s %s  [%s] %s' % (n, path, hit, node.strip()[:100]))
        for path, text, hit in flags:
            col = 'HER' if path.endswith('/f') else ('HIS' if path.endswith('/m') else '?')
            print('   %-3s %-42s [%s] %s' % (col, path, hit, text[:120]))
    for name, same in same_over:
        print('== %s  %d same-column pair(s) - cap %d' % (name, len(same), SAME_BLOCK))
        for r in same:
            print('   d%s %s: %s[%d] vs %s[%d] (%.2f)\n      %s\n      %s' % (
                r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7][:100], r[8][:100]))
    print('files with a dated cell, over 20 cross-year cells, or %d+ same-column pairs: %d of %d'
          % (SAME_BLOCK, bad, len(paths)))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
