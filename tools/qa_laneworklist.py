# -*- coding: utf-8 -*-
"""laneworklist - the cells behind a refused register, in the form a writer can act on.

The gate prints counts and a handful of cells; a lane cannot rewrite a count. This prints, per fault class,
every cell the gate refused on: the sentence, the line it restates, the score, and what was recorded for that
cell at the last ship, so the lane knows which are new and which are carried.

It reuses build.py's own helpers and the same measures, so the worklist and the gate cannot drift: the number
beside a cell here is the number that will block it there.

  python3 tools/qa_laneworklist.py en_m06 [--out /downloads/x.md]
"""
import importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common, qa_copydice, qa_leafdice, qa_lifetrait

spec = importlib.util.spec_from_file_location("buildmod", os.path.join(HERE, "build.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def load(name):
    lang, cyc = name.split("_m")
    path = os.path.join(os.path.dirname(HERE), "app", "content", "%s_m%02d.json" % (lang, int(cyc)))
    with open(path, encoding="utf-8") as fh:
        return lang, int(cyc), json.load(fh)


def nearest(text, traits, lang):
    mine = qa_leafdice.words_strict(text, lang)
    best, at = 0.0, -1
    for j, t in enumerate(traits):
        d = qa_copydice.dice(mine, qa_leafdice.words_strict((t or {}).get("f") or "", lang))
        if d > best:
            best, at = d, j
    return round(best, 2), at


def main():
    name = sys.argv[1]
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    lang, cyc, data = load(name)
    lt = {}
    try:
        lt = common.load(os.path.join(HERE, "lifetrait_baseline.json")).get("files") or {}
    except Exception:
        pass
    rec = (lt.get(name) or {}).get("cells") or {}
    L = []
    L.append("# %s - the cells behind the refusal" % name)
    L.append("")
    L.append("Measured on the bytes in app/content/%s.json with the gate's own measures (qa_lifetrait, "
             "qa_leafdice strict cut, qa_copydice). The number beside a cell is the number that blocks it." % name)
    L.append("")

    # A. essence and life cells restating one of her own traits
    L.append("## Her cells that restate one of her own eleven traits (ceiling 0.60)")
    L.append("")
    L.append("| decan | slot | dice | recorded | her cell | the trait it restates |")
    L.append("|---|---|---|---|---|---|")
    rows = []
    for i in range(36):
        dec = data.get(str(i)) or {}
        det = dec.get("detail") or {}
        traits = det.get("traits") or []
        cells = []
        if (det.get("essence") or {}).get("f"):
            cells.append(("essence", det["essence"]["f"]))
        life = det.get("life") or {}
        for slot in qa_lifetrait.SLOTS:
            node = life.get(slot) or {}
            if node.get("f"):
                cells.append((slot, node["f"]))
        for slot, text in cells:
            d, at = nearest(text, traits, lang)
            if d < 0.60:
                continue
            was = rec.get("%d|%s" % (i, slot))
            rows.append((d, i, slot, text, at, traits[at].get("f") if at >= 0 else "", was))
    rows.sort(reverse=True)
    for d, i, slot, text, at, trait, was in rows:
        L.append("| d%d | %s | **%.2f** | %s | %s | t[%d] %s |"
                 % (i, slot, d, ("%.2f" % float(was)) if was is not None else "none", text.replace("|", "/"),
                    at, trait.replace("|", "/")))
    L.append("")
    L.append("%d cell(s) at 0.60 or above: %d at exactly 1.00." %
             (len(rows), sum(1 for r in rows if r[0] >= 0.995)))
    L.append("")

    # B. chals openers: within-card cap
    L.append("## Challenge cards where 3 or more of the 7 lines open the same way (cap 2)")
    L.append("")
    for g in ("m", "f"):
        for decan in data:
            lines = B.card_lines(data[decan], "chals", g)
            run, count = B.worst_opener(lines)
            if count > 2:
                L.append("### %s d%s - %d of %d open %r" % (g, decan, count, len(lines), run))
                for ln in lines:
                    mark = "**" if B.opener(ln) == run else ""
                    L.append("- %s%s%s" % (mark, ln, mark))
                L.append("")

    # C. the absolute floor: which opener owns every decan
    L.append("## The absolute floor: one opener in all 36 decans")
    L.append("")
    for g in ("m", "f"):
        for section in B.FLOOR_SECTIONS:
            owners = {}
            for decan in data:
                for line in B.card_lines(data[decan], section, g):
                    op = B.opener(line)
                    if op:
                        owners.setdefault(op, set()).add(decan)
            if not owners:
                continue
            run, decs = max(owners.items(), key=lambda kv: len(kv[1]))
            if len(decs) == len(data):
                L.append("- %s.%s: all %d decans open %r" % (g, section, len(decs), run))
    L.append("")

    # C2. passive with the reader as agent
    L.append("## Passive with the reader as the agent (blocking, no baseline)")
    L.append("")
    L.append("The reader is made the object of the sentence: \"get introduced by you\", \"is settled by you\". "
             "Every cell the row fires on, with the phrase it matched.")
    L.append("")
    for decan, block in data.items():
        for sub, text in B.qa_join.cells(block, "/d%s" % decan):
            for m in B.BY_YOU.finditer(text):
                L.append("- d%s %s: %r in \"%s\"" % (decan, sub, m.group(0), text))
    L.append("")

    # D. the male trait column: lines with no second person and no verb opening
    L.append("## Male trait column: lines that describe him instead of speaking to him")
    L.append("")
    prose = []
    for decan in data:
        for i, t in B.register_share(data[decan], "m"):
            if not B._YOU_ANY.search(t) and not B._VERB_OPEN.match(t.strip()):
                prose.append((decan, i, t))
    total = sum(len(B.register_share(data[d], "m")) for d in data)
    L.append("%d of %d male trait lines (%.1f%%, cap 20%%)." % (len(prose), total, 100.0 * len(prose) / total))
    L.append("")
    for decan, i, t in prose:
        L.append("- d%s[%d] %s" % (decan, i, t))
    L.append("")
    text = "\n".join(L) + "\n"
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("wrote %s (%d bytes, %d lines)" % (out, len(text), len(L)))
    else:
        print(text)


main()
