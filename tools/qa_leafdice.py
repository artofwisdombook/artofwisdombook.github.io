# -*- coding: utf-8 -*-
"""Every leaf type against his, not just the traits.

THE MISS (Main, 1 Jan 14:45): every count quoted tonight was a trait count, and traits are 396 of the 828
leaves on her side. en_m53 shipped with his BRIDGE in her column - 36 of 36 at 0.60 or over, worst 1.00 -
and his STEP in 27 of 36, while its traits read clean. The bridge is the closing statement, the last thing a
reader reads.

Per register, per leaf type, her leaf against his leaf at the same slot: the count over the line, the count
that is the identical string, and the worst pair. Types: traits, chals, boosts, life (work, love, pressure),
step, bridge. Dice is the standard one (qa_copydice.words and dice, three letters or more, multiset).

IT IS A COPY MEASURE IN EVERY LANGUAGE (Main, 1 Jan 14:49). It is tempting to call the Arabic row a register
measure, because her Arabic line is his Arabic line with the gender ending moved and that looks grammatical.
SPEC_SHAPE.md settles it the other way: "Her column is written from her own description, never from his line
with the ending moved." Delete the ending and "ستسبق الناس" and "ستسبقين الناس" are the same sentence. A woman
reading it is reading his trait with a feminine verb on it. So the row fires in Arabic and the identical-string
column is printed beside the dice column, because in Arabic the dice runs high on pairs that are not literally
identical and the two numbers together are what tell a copy from a coincidence.

Report only, printed at every build. Usage: python3 tools/qa_leafdice.py [FILE ...] [--cut 0.60]
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, qa_copydice

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "content")
CUT = 0.60
TYPES = ("traits", "chals", "boosts", "life", "step", "bridge")


def pairs(D, lang):
    for key in sorted([k for k in D if str(k).isdigit()], key=int):
        dec = D[key]
        det = dec.get("detail") or {}
        for sec in ("traits", "chals", "boosts"):
            for i, item in enumerate(det.get(sec) or []):
                if isinstance(item, dict):
                    yield (sec, "%s[%d]" % (key, i), item.get("f") or "", item.get("m") or "")
        for slot in ("work", "love", "pressure"):
            node = (det.get("life") or {}).get(slot) or {}
            if isinstance(node, dict):
                yield ("life", "%s.%s" % (key, slot), node.get("f") or "", node.get("m") or "")
        for field in ("step", "bridge"):
            node = det.get(field) if field == "step" else dec.get("bridge")
            if isinstance(node, dict):
                yield (field, key, node.get("f") or "", node.get("m") or "")


def measure(D, lang, cut=CUT):
    """Per leaf type: n, over, same, worst, and the UNIFORMITY number (Main, 1 Jan 14:49) - how many decans
    sit at the same dice value. A leaf type where all 36 decans read the same value is either a register in
    perfect order or a column copied wholesale, and a max cannot tell those apart; the modal count can."""
    out = {}
    for sec, loc, hers, his in pairs(D, lang):
        if not hers.strip() or not his.strip():
            continue
        d = qa_copydice.dice(qa_copydice.words(hers, lang), qa_copydice.words(his, lang))
        row = out.setdefault(sec, {"n": 0, "over": 0, "same": 0, "worst": 0.0, "at": "", "vals": {}})
        row["vals"][round(d, 2)] = row["vals"].get(round(d, 2), 0) + 1
        row["n"] += 1
        if d >= cut:
            row["over"] += 1
        if common.norm(hers) == common.norm(his):
            row["same"] += 1
        if d > row["worst"]:
            row["worst"], row["at"] = d, loc
    return out


def survey():
    out = {}
    for p in sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json"))):
        name = os.path.basename(p)[:-5]
        lang = name.split("_")[0]
        D = json.load(open(p, encoding="utf-8"))
        got = measure(D, lang)
        out[name] = {"got": got, "over": sum(v["over"] for v in got.values()),
                     "n": sum(v["n"] for v in got.values()),
                     "worst": max((v["worst"] for v in got.values()), default=0.0),
                     "at": max(got.values(), key=lambda v: v["worst"])["at"] if got else ""}
    return out


def main():
    argv = sys.argv[1:]
    files = [a for a in argv if a.endswith(".json")]
    cut = CUT
    if "--cut" in argv:
        cut = float(argv[argv.index("--cut") + 1])
    rows = []
    for p in (files or sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json")))):
        name = os.path.basename(p)[:-5]
        lang = name.split("_")[0]
        D = json.load(open(p, encoding="utf-8"))
        got = measure(D, lang, cut)
        total_over = sum(v["over"] for v in got.values())
        total_n = sum(v["n"] for v in got.values())
        worst = max(got.values(), key=lambda v: v["worst"]) if got else {"worst": 0, "at": ""}
        rows.append((total_over, total_n, name, got, worst))
    rows.sort(reverse=True)
    print("her leaf against his, same slot, dice >= %.2f, every leaf type (reporting only; a COPY measure in "
          "every language - her Arabic line is his with the gender ending moved, which is the fault, not the "
          "register). Format: type over/total (identical string)" % cut)
    for over, n, name, got, worst in rows:
        if files and name not in [os.path.basename(f)[:-5] for f in files]:
            continue
        def unif(t):
            v = got.get(t) or {}
            vals = v.get("vals") or {}
            if not vals:
                return ""
            val, n = max(vals.items(), key=lambda kv: kv[1])
            return ", %d at %.2f" % (n, val) if n >= 18 else ""
        parts = "  ".join("%s %d/%d (%d same%s)" % (t, got.get(t, {}).get("over", 0), got.get(t, {}).get("n", 0),
                                                    got.get(t, {}).get("same", 0), unif(t)) for t in TYPES)
        print("  %-9s total %3d/%3d  worst %.2f at %s  | %s" % (name, over, n, worst["worst"], worst["at"], parts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
