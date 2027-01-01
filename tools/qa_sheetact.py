# -*- coding: utf-8 -*-
"""sheetact - does each cell sit closer to its OWN decan's act than to any other decan's?

THE FAULT THIS EXISTS FOR (Main, 1 Jan 18:01). On the final en_m06 bytes the blind reader found decan 28, the
Referee, carrying decan 09's act in three cells - starting while the room is still asking. Not one of the three
sentences is copied from decan 09: the words are 28's throughout and the ACT is 09's. So the cross-decan row,
which asks which other decan a cell's WORDS look like, read the file clean, and every copy measure in the tree
did too. Borrowed acts are the entire subject of this rebuild, and no instrument we own could see one.

THE QUESTION: every cell against all thirty-six act lines in the sheet. A cell whose nearest act belongs to
another decan is either a borrowed act or a badly written cell, and both are worth putting in front of a reader.

EXPECT IT TO BE LOUD. The sheet's act lines are one sentence each and a card is 27 cells; a life cell about a
Tuesday will not resemble any act. So the row reports the DISTRIBUTION rather than a verdict: per decan, how many
cells name a foreign act, the margin, and the cells themselves. Read it; do not trust its silence or its noise.

  python3 tools/qa_sheetact.py en_m06                 # summary per decan
  python3 tools/qa_sheetact.py en_m06 --decan 28      # every cell of one decan with its nearest act
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common, qa_copydice, qa_leafdice

SHEET = os.path.join(HERE, "DECAN_SHEET.md")
ACT_RE = re.compile(r"^\*\*The one act\.\*\*\s*(.+)$", re.M)
# AN OBJECT BELONGS TO ONE DECAN THE SAME WAY AN ACT DOES (Main, 1 Jan 19:53): a card carrying a neighbour's
# object is the same fault as a card performing a neighbour's act, and it is the cheaper check - the sheet writes
# one object line per decan, so it is a comparison against one field rather than thirty-six acts.
OBJ_RE = re.compile(r"^\*\*The object\.\*\*\s*(.+)$", re.M)
FIELD_RE = {"act": ACT_RE, "object": OBJ_RE}
HEAD_RE = re.compile(r"^## (\d\d) · ", re.M)


def load_acts(field="act"):
    """{decan index: the act (or object) line} from the sheet on main."""
    pat = FIELD_RE.get(field, ACT_RE)
    with open(SHEET, encoding="utf-8") as fh:
        text = fh.read()
    heads = [(m.start(), int(m.group(1))) for m in HEAD_RE.finditer(text)]
    acts = {}
    for n, (pos, num) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(text)
        block = text[pos:end]
        m = pat.search(block)
        if m:
            acts[num] = m.group(1).strip()
    return acts


def cells(data):
    """(decan, label, text) for every cell in both columns."""
    for i in range(36):
        dec = data.get(str(i)) or {}
        det = dec.get("detail") or {}
        for g in ("m", "f"):
            for k, t in enumerate(det.get("traits") or []):
                if (t or {}).get(g):
                    yield i, "traits[%d].%s" % (k, g), t[g]
            for k, t in enumerate(det.get("chals") or []):
                if (t or {}).get(g):
                    yield i, "chals[%d].%s" % (k, g), t[g]
            for k, t in enumerate(det.get("boosts") or []):
                if (t or {}).get(g):
                    yield i, "boosts[%d].%s" % (k, g), t[g]
            for slot in ("work", "love", "pressure"):
                t = ((det.get("life") or {}).get(slot) or {}).get(g)
                if t:
                    yield i, "life.%s.%s" % (slot, g), t
            for kind in ("step", "essence"):
                t = (det.get(kind) or {}).get(g)
                if t:
                    yield i, "%s.%s" % (kind, g), t
            t = (dec.get("bridge") or {}).get(g)
            if t:
                yield i, "bridge.%s" % g, t


def measure(data, lang, cut=0.0, field="act"):
    acts = load_acts(field)
    W = {d: qa_leafdice.words_strict(a, "en") for d, a in acts.items()}
    rows = []
    for i, label, text in cells(data):
        w = qa_leafdice.words_strict(text, lang)
        best, at = 0.0, None
        for d, wa in W.items():
            v = qa_copydice.dice(w, wa)
            if v > best:
                best, at = v, d
        if at is None or at == i or best < cut:
            continue
        rows.append((i, at, round(float(best), 2), label, text))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("register")
    ap.add_argument("--decan", type=int, default=None)
    ap.add_argument("--cut", type=float, default=0.20)
    ap.add_argument("--field", default="act", choices=("act", "object"))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    lang, cyc = args.register.split("_m")
    with open(os.path.join(os.path.dirname(HERE), "app", "content", "%s_m%02d.json" % (lang, int(cyc))),
              encoding="utf-8") as fh:
        data = json.load(fh)
    acts = load_acts(args.field)
    rows = measure(data, lang, args.cut, args.field)
    L = []
    L.append("# %s - each cell against all thirty-six act lines in the sheet" % args.register)
    L.append("")
    L.append("The sheet carries 36 %s lines; this asks, for every cell, which decan's %s it sits nearest to. A cell "
             "nearest to ANOTHER decan's %s is a borrowed %s or a badly written cell. Reported, not blocked: the row is "
             "loud by construction and a reader separates the two. An OBJECT belongs to one decan the same way an act "
             "does, and the object field is the cheaper comparison of the two." % (args.field, args.field, args.field, args.field))
    L.append("")
    per = {}
    # (own decan, nearest foreign decan, score, label, text) - the order matters and a swapped pair here printed
    # decan numbers in a column headed with a dice, which read as 32.00 and 35.00 and looked plausible for a
    # moment. A dice cannot be 35; that was the only thing wrong with it.
    for i, foreign, score, label, text in rows:
        per.setdefault(i, []).append((foreign, score, label, text))
    L.append("| decan | its own %s is nearest for | cells naming a foreign %s | worst foreign |" % (args.field, args.field))
    L.append("|---|---|---|---|")
    total = {}
    for i, label, text in cells(data):
        total[i] = total.get(i, 0) + 1
    for i in sorted(total):
        foreign = per.get(i, [])
        worst = max((r[1] for r in foreign), default=0.0)
        L.append("| d%d | %d of %d | %d | %.2f |" % (i, total[i] - len(foreign), total[i], len(foreign), worst))
    L.append("")
    for i in sorted(per):
        if args.decan is not None and i != args.decan:
            continue
        L.append("## d%d - %d cell(s) nearer another decan's %s" % (i, len(per[i]), args.field))
        L.append("")
        for foreign, score, label, text in sorted(per[i], key=lambda r: -r[1]):
            L.append("- **%.2f -> d%d** (%s) %s" % (score, foreign, label, text))
            L.append("  - d%d's %s: %s" % (foreign, args.field, acts.get(foreign, "")))
        L.append("")
    text = "\n".join(L) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("wrote %s (%d rows)" % (args.out, len(rows)))
    else:
        print(text)


if __name__ == "__main__":
    main()
