# -*- coding: utf-8 -*-
"""crossdecan - the row nothing in the book had: one decan against every other decan.

THE BLIND SPOT (Main, 1 Jan 17:43). Every dice in this tree compares HIS column against HERS inside one decan, and
every duplicate check compares one SLOT against another SLOT inside one card. Not one of them compares decan 11
against decan 33. So a block of text can be lifted from one decan to another and every instrument stays silent,
because the lifted text is not a copy of anything it is measured against. On en_m06 the blind reader found decan
11 carrying six of decan 33's seven challenges, reworded enough that no threshold we own fires: "Week six is where
the heart goes out of the ninety days" against "You will name the ninety days and then lose heart in week six".

SAME LEAF TYPE ONLY. A challenge against a challenge is a fault; a challenge against a trait is usually a shared
word. Within one column, because a challenge lifted from his column into hers is already caught by the column rows.

THE THRESHOLD IS DELIBERATELY LOW AND THE OUTPUT IS FOR READING. The 11/33 pairs are rewritten rather than copied,
so a strict threshold catches three of six and the silence reads as a pass. Set it low, read the pairs, and judge:
the question is not "is this the same sentence" but "does this decan know something that belongs to another one".

  python3 tools/qa_crossdecan.py en_m06                 # top pairs, 0.40 and above
  python3 tools/qa_crossdecan.py en_m06 --pair 11,33    # one decan pair, every cell against every cell
  python3 tools/qa_crossdecan.py en_m06 --cut 0.30 --top 60
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common, qa_copydice, qa_leafdice

TYPES = ("traits", "chals", "boosts", "life", "step", "essence", "bridge")


def cells_of(dec, kind, g):
    det = dec.get("detail") or {}
    if kind in ("traits", "chals", "boosts"):
        for i, t in enumerate(det.get(kind) or []):
            text = (t or {}).get(g) or ""
            if text.strip():
                yield ("%s[%d]" % (kind, i), text)
    elif kind == "life":
        for slot in ("work", "love", "pressure"):
            text = ((det.get("life") or {}).get(slot) or {}).get(g) or ""
            if text.strip():
                yield ("life.%s" % slot, text)
    elif kind in ("step", "essence"):
        text = ((det.get(kind) or {}).get(g)) or ""
        if text.strip():
            yield (kind, text)
    elif kind == "bridge":
        text = ((dec.get("bridge") or {}).get(g)) or ""
        if text.strip():
            yield ("bridge", text)


# A SHARED FRAME IS NOT A LIFT (1 Jan 18:02). The block rule alone flagged m d30 against m d32 on the final
# en_m06 bytes: three of d30's challenges named d32, at a mean of 0.58, and every one of them was the same
# construction - "The correctness will be yours and the company will not" against "The decision will be yours and
# the blame will be yours" - with not one content word in common. A lift carries SUBJECT MATTER across; a shared
# frame carries a sentence shape, which is the chals-template fault and is caught by its own row. So a block is a
# lift only when its matched pairs share content words too: the real 11/33 block shares 2 to 6 of them per pair,
# the d30/d32 frame shares none. Both are printed; only the lift blocks.
_CONTENT_STOP = set("""will would can could shall should may might must been being does did have has had
your yours yourself him his she her hers they them their its our this that these those there here which who whom
whose when where why how and but then than because into over under again more most less least very just nor only
own same also with without from about""".split())


def _content(text, lang):
    return {w for w in qa_leafdice.words_strict(text, lang) if len(w) >= 4 and w not in _CONTENT_STOP}


CUT = 0.45          # low on purpose: the 11/33 pairs are rewritten, and the sixth sits at 0.31
MIN_CELLS = 3       # one cell can echo; three of one card's cells naming the same decan is a block
FLAG_MEAN = 0.50    # the mean of a block's best matches: calibrated on en_m06, where the real block reads 0.52
                    # in her column and 0.82 in his, and the noisiest false block (traits, 4 against 3) reads 0.49


def blocks(data, lang, cut=CUT, min_cells=MIN_CELLS):
    """[(g, kind, i, j, [(dice, label, text), ...]), ...] - each cell asked which other decan it looks most like."""
    home = {}
    for g in ("m", "f"):
        for kind in TYPES:
            pool = []
            for i in range(36):
                for label, text in cells_of(data.get(str(i)) or {}, kind, g):
                    pool.append((i, label, qa_leafdice.words_strict(text, lang), text))
            for i, label, w, t in pool:
                best, at = 0.0, None
                for j, _l2, w2, _t2 in pool:
                    if j == i:
                        continue
                    d = qa_copydice.dice(w, w2)
                    if d > best:
                        best, at = d, j
                if at is not None and best >= cut:
                    home.setdefault((g, kind, i, at), []).append((round(best, 2), label, t))
    out = []
    for (g, kind, i, j), items in home.items():
        if len(items) < min_cells:
            continue
        mean = sum(x[0] for x in items) / len(items)
        # how much subject matter the block actually carries across
        shared = []
        for d, label, t in items:
            best = 0
            for other in items:
                if other[2] is t:
                    continue
                n = len(_content(t, lang) & _content(other[2], lang))
                best = max(best, n)
            shared.append(best)
        content = sorted(shared)[len(shared) // 2] if shared else 0
        out.append((g, kind, i, j, sorted(items, reverse=True), mean, content))
    out.sort(key=lambda r: -r[5])
    return out


def bridge_pairs(data, lang, cut=0.50):
    """Bridges duplicated across cards. A BLOCK rule needs three cells naming the same decan, so a single
    duplicated bridge slips through it: on the final en_m06 bytes d10's and d21's bridges were the same sentence
    ('The quiet had to be booked, and sometimes it was cancelled' against '...booked in advance for years, and
    sometimes the booking was cancelled') at 0.56, and the row read the file clean because one cell is not a
    block. A bridge is written once per card and has no legitimate twin, so for bridges a single pair is enough."""
    out = []
    for g in ("m", "f"):
        pool = []
        for i in range(36):
            t = ((data.get(str(i)) or {}).get("bridge") or {}).get(g) or ""
            if t.strip():
                pool.append((i, qa_leafdice.words_strict(t, lang), t))
        for x in range(len(pool)):
            i, wa, ta = pool[x]
            for y in range(x + 1, len(pool)):
                j, wb, tb = pool[y]
                d = qa_copydice.dice(wa, wb)
                if d >= cut:
                    out.append((round(float(d), 2), g, i, j, ta, tb))
    out.sort(reverse=True)
    return out


def load(name):
    lang, cyc = name.split("_m")
    path = os.path.join(os.path.dirname(HERE), "app", "content", "%s_m%02d.json" % (lang, int(cyc)))
    with open(path, encoding="utf-8") as fh:
        return lang, json.load(fh)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("register")
    ap.add_argument("--cut", type=float, default=CUT)
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--pair", default=None, help="two decans, e.g. 11,33 - prints every cell pair")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    lang, data = load(args.register)
    L = []

    def emit(s=""):
        L.append(s)

    emit("# %s - cross-decan: every cell against every cell of the same leaf type in another decan" % args.register)
    emit("")
    emit("Same column, same leaf type, different decan. Strict cut and the same dice as every other row.")
    emit("")

    if args.pair:
        a, b = [int(x) for x in args.pair.split(",")]
        for g in ("m", "f"):
            for kind in TYPES:
                ca = list(cells_of(data.get(str(a)) or {}, kind, g))
                cb = list(cells_of(data.get(str(b)) or {}, kind, g))
                if not ca or not cb:
                    continue
                emit("## %s: d%d against d%d, %s" % (g, a, b, kind))
                emit("")
                rows = []
                for ka, ta in ca:
                    wa = qa_leafdice.words_strict(ta, lang)
                    for kb, tb in cb:
                        d = qa_copydice.dice(wa, qa_leafdice.words_strict(tb, lang))
                        rows.append((d, ka, ta, kb, tb))
                rows.sort(reverse=True)
                for d, ka, ta, kb, tb in rows:
                    if d < 0.20:
                        continue
                    emit("- **%.2f** d%d %s / d%d %s" % (d, a, ka, b, kb))
                    emit("  - d%d %s: %s" % (a, ka, ta))
                    emit("  - d%d %s: %s" % (b, kb, tb))
                emit("")

    worst = []
    per_decan = {}
    for g in ("m", "f"):
        for kind in TYPES:
            pool = []
            for i in range(36):
                for label, text in cells_of(data.get(str(i)) or {}, kind, g):
                    pool.append((i, label, qa_leafdice.words_strict(text, lang), text))
            for x in range(len(pool)):
                i, la, wa, ta = pool[x]
                for y in range(x + 1, len(pool)):
                    j, lb, wb, tb = pool[y]
                    if i == j:
                        continue
                    d = qa_copydice.dice(wa, wb)
                    if d < args.cut:
                        continue
                    worst.append((d, g, kind, i, la, ta, j, lb, tb))
                    key = (g, min(i, j), max(i, j))
                    if d > per_decan.get(key, (0.0,))[0]:
                        per_decan[key] = (d, kind, la, lb)
    worst.sort(reverse=True)
    emit("## %d pair(s) at %.2f or above" % (len(worst), args.cut))
    emit("")
    for d, g, kind, i, la, ta, j, lb, tb in worst[:args.top]:
        emit("- **%.2f** %s %s  d%d %s / d%d %s" % (d, g, kind, i, la, j, lb))
        emit("  - d%d: %s" % (i, ta))
        emit("  - d%d: %s" % (j, tb))
    if len(worst) > args.top:
        emit("")
        emit("... and %d more pair(s); run with --top to see them." % (len(worst) - args.top))
    emit("")
    emit("## BLOCK LIFT: one decan's cells answering with the same other decan")
    emit("")
    emit("Each cell asked which other decan it looks most like, at %.2f or above, and a decan named by %d or more "
         "of another card's cells is a block. This is the shape the blind reader found on en_m06 d11 - six of "
         "seven challenges belonging to d33 - and it is a finding whether or not any single pair clears a "
         "threshold: the sixth pair reads 0.31, under every cut we own." % (args.cut, 3))
    emit("")
    flagged = 0
    for g, kind, i, j, items, mean, content in blocks(data, lang, args.cut):
        lift = mean >= 0.50 and content >= 2
        mark = "**FLAG** " if lift else ""
        if lift:
            flagged += 1
        emit("- %s%s d%d -> d%d, %s: %d cell(s), mean %.2f, %d content word(s) shared" %
             (mark, g, i, j, kind, len(items), mean, content))
        for d, label, t in items:
            emit("  - %.2f %s: %s" % (d, label, t))
    emit("")
    emit("%d block(s), %d flagged at a mean of 0.50 or above." % (len(blocks(data, lang, args.cut)), flagged))
    emit("")
    emit("## Decan pairs by worst cell, so a block lifted whole shows as one high pair")
    emit("")
    ranked = sorted(per_decan.items(), key=lambda kv: -kv[1][0])[:20]
    for (g, i, j), (d, kind, la, lb) in ranked:
        emit("- %s d%d / d%d worst %.2f at %s / %s" % (g, i, j, d, la, lb))
    emit("")
    text = "\n".join(L) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("wrote %s (%d pairs at %.2f)" % (args.out, len(worst), args.cut))
    else:
        print(text)


# GUARDED, because this module is imported by build.py and an instrument that parses ITS argv on import is the
# same class of failure as the ones that made today expensive: the row would run against the gate's arguments.
if __name__ == "__main__":
    main()
