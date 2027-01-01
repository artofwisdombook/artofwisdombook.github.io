#!/usr/bin/env python3
"""traitcross - the same-slot index, and the eleven-by-eleven cross that catches what it cannot see.

WHY THIS EXISTS (Main, 1 Jan 11:28, from the 1990 lane's finished register):
The trait index compares each of her trait lines with HIS line at the same index. A sentence moved into a
different slot passes it. The 1990 lane ran an eleven-by-eleven cross over the decans at 0.60 and caught
twenty-two mirrors that the index never saw - not one of them above 0.80 in the index - so the index at
0.80 would have certified a register whose her-column was still carrying his phrasing.

en_m06 before that lane touched it: 224 of 396 same-slot pairs at 0.80, 388 at 0.40. After: 0 at 0.80,
22 at 0.40, highest pair 0.57. This tool reproduces both numbers and then prints the cross, so the gate
change can be built against a measured debt instead of a wall.

The measure is the standard one (qa_copydice.words and dice): words of three letters or fewer dropped,
multiset dice. Reported, never blocking - the gate change that would block on the cross is queued, not made.

Usage: python3 tools/qa_traitcross.py [--file en_m06] [--cut 0.60] [--json]
"""
import glob, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, qa_copydice

INDEX_HIGH = 0.80
INDEX_LOW = 0.40
CROSS = 0.60


def measure(data, lang):
    """same-slot index, plus the cross: her line against all eleven of his, per decan."""
    idx = []                      # (dice, decan, trait index)
    cross_hits = []               # (dice, decan, her index, his index)
    for i in range(36):
        dec = data.get(str(i)) or data.get(i) or {}
        traits = (dec.get("detail") or {}).get("traits") or []
        hers = [(j, (t.get("f") if isinstance(t, dict) else "") or "") for j, t in enumerate(traits)]
        his = [(j, (t.get("m") if isinstance(t, dict) else "") or "") for j, t in enumerate(traits)]
        hw = {j: qa_copydice.words(t, lang) for j, t in his}
        for j, text in hers:
            if not text.strip():
                continue
            mine = qa_copydice.words(text, lang)
            if j in hw:
                idx.append((round(qa_copydice.dice(mine, hw[j]), 4), i, j))
            for k, other in hw.items():
                d = qa_copydice.dice(mine, other)
                if d >= CROSS:
                    cross_hits.append((round(d, 4), i, j, k))
    if not idx:
        return None
    vals = [v[0] for v in idx]
    mirrored = {(h[1], h[2]) for h in cross_hits}
    return {
        "pairs": len(vals),
        "at_high": sum(1 for v in vals if v >= INDEX_HIGH),
        "at_low": sum(1 for v in vals if v >= INDEX_LOW),
        "index_max": max(vals),
        "cross_pairs": len(cross_hits),
        "cross_lines": len(mirrored),
        "cross_worst": sorted(cross_hits, reverse=True)[:5],
        # the mirrors the index cannot see: her line against a DIFFERENT slot, at or above the cross cut
        "cross_offslot": sum(1 for h in cross_hits if h[2] != h[3]),
        "index_clean_mirrors": len({(h[1], h[2]) for h in cross_hits
                                    if (h[1], h[2]) not in {(v[1], v[2]) for v in idx if v[0] >= INDEX_HIGH}}),
    }


def main(argv):
    only = None
    if "--file" in argv:
        only = argv[argv.index("--file") + 1]
    rows = []
    for path in sorted(glob.glob(os.path.join(common.CONTENT, "*_m*.json"))):
        base = os.path.basename(path)
        if only and not base.startswith(only):
            continue
        lang = base.split("_")[0]
        data = json.load(open(path, encoding="utf-8"))
        got = measure(data, lang)
        if got:
            got["file"] = base
            got["lang"] = lang
            rows.append(got)
    if "--json" in argv:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    print("%-14s %5s %6s %6s %6s %8s %8s  %s" % ("file", "pairs", ">=.80", ">=.40", "indexmx",
                                                 "cross", "off-slot", "lines the index called clean"))
    for r in rows:
        print("%-14s %5d %6d %6d %6.2f %8d %8d  %d" % (r["file"], r["pairs"], r["at_high"], r["at_low"],
                                                       r["index_max"], r["cross_pairs"], r["cross_offslot"],
                                                       r["index_clean_mirrors"]))
    print("\ncross cut %.2f, index cuts %.2f / %.2f; reported, never blocking" % (CROSS, INDEX_HIGH, INDEX_LOW))


if __name__ == "__main__":
    main(sys.argv[1:])
