# -*- coding: utf-8 -*-
"""What the frame cap would find if every served year were measured by it.

`build.py:898` applies the cross-decan 4-word cap of 8 to cycles not yet in
`complete.json` only, so no served year can fail it. This prints what the served
years carry on that exact measure, using the gate's own functions, so the sweep
can be scheduled from a number instead of a hunch.

Read-only. Wired into nothing.

Usage: python3 tools/qa_framedebt.py [--json] [--register en|ar|arz]
"""
import argparse, collections, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, qa_skel

CARD = ("traits", "chals", "boosts")


def years_of(cycle):
    return [y for y in range(1961, 2027) if ((y - 4) % 60 + 60) % 60 == cycle]


def measure_file(lang, cycle):
    """Every section-column of one served file that the blocking cap would fail."""
    path = common.content_path(lang, cycle)
    try:
        data = json.load(open(path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    hits = []
    for g in qa_skel.COLUMNS:
        counts = qa_skel.measure(data, 4, g)
        for section in CARD:
            info = counts[section]
            if info["count"] > qa_skel.MAX_SHARED:
                hits.append({"section": section, "col": g, "count": info["count"],
                             "run": info["run"],
                             "excess": info["count"] - qa_skel.MAX_SHARED})
    if not hits:
        return None
    hits.sort(key=lambda h: -h["count"])
    return {"lang": lang, "cycle": cycle, "years": years_of(cycle), "hits": hits,
            "debt": sum(h["excess"] for h in hits), "worst": hits[0]["count"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--register", choices=("en", "ar", "arz"))
    args = ap.parse_args()

    comp = common.load(os.path.join(common.CONTENT, "complete.json"))
    rows = []
    for lang in ("en", "ar", "arz"):
        if args.register and lang != args.register:
            continue
        for cycle in sorted(comp.get(lang, [])):
            got = measure_file(lang, cycle)
            if got:
                rows.append(got)

    if args.json:
        print(json.dumps({"cap": qa_skel.MAX_SHARED, "unit": "4-word run, distinct decans",
                          "files": rows,
                          "total": {"files": len(rows),
                                    "sections": sum(len(r["hits"]) for r in rows),
                                    "debt": sum(r["debt"] for r in rows)}},
                         ensure_ascii=False, indent=1))
        return

    print("frame cap if the served-year exemption were lifted "
          "(4-word runs, more than %d decans, traits/chals/boosts)" % qa_skel.MAX_SHARED)
    for lang in ("en", "ar", "arz"):
        sub = [r for r in rows if r["lang"] == lang]
        if not sub:
            continue
        print("")
        print("%s: %d of %d served file(s) over the cap, %d section-column(s), debt %d card(s)"
              % (lang, len(sub), len(comp.get(lang, [])), sum(len(r["hits"]) for r in sub),
                 sum(r["debt"] for r in sub)))
        for r in sorted(sub, key=lambda r: -r["debt"]):
            print("  %s_m%02d %-9s debt %3d | %s"
                  % (r["lang"], r["cycle"], "/".join(str(y) for y in r["years"]), r["debt"],
                     ", ".join("%s.%s %dx %r" % (h["section"], h["col"], h["count"], h["run"])
                               for h in r["hits"])))
    print("")
    print("total: %d of %d served file(s), %d section-column(s), debt %d card(s)"
          % (len(rows), sum(len(comp.get(l, [])) for l in ("en", "ar", "arz")),
             sum(len(r["hits"]) for r in rows), sum(r["debt"] for r in rows)))


if __name__ == "__main__":
    main()
