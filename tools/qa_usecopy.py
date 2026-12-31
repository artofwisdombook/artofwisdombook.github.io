# -*- coding: utf-8 -*-
"""usecopy - detail.use and detail.cost served to both columns.

These are the two slots with the most words on a card, and no dice in the book reads them. qa_copydice,
qa_dup and qa_celloverlap walk traits, chals, boosts and life; the identical-cell check does walk use and
cost, but only for exact equality. So a paragraph that is his sentence with one word moved is invisible:
it is not identical, and no near-copy measure has ever looked at it.

The cut is the standard one (Main, 30 Dec 16:13, the single standard for every lane and language):
common.words(), words of three letters or fewer dropped, multiset dice, flagged at 0.80 and above, with
Arabic through common.words_ar so the harakat and the feminine marker are stripped first. Taken from
qa_copydice rather than re-written, so the two measures cannot drift apart.

  same   his use[i] against her use[i], his cost[i] against her cost[i] - the pair a reader meets
  cross  his use[i] against her use[j], i != j - the pair that hides behind a reshuffled card

Read-only. The gate prints it as a number and never as a verdict, like the frame target.

Usage: python3 tools/qa_usecopy.py [--top N] [--json] [--prove]
"""
import argparse, itertools, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common, qa_copydice

SLOTS = ("use", "cost")
THRESHOLD = qa_copydice.THRESHOLD


def cells(data, slot):
    """{decan int: {"m": str, "f": str}} for one slot, skipping decans the file does not carry."""
    out = {}
    for k in data:
        if not str(k).isdigit():
            continue
        got = ((data[k] or {}).get("detail") or {}).get(slot)
        if isinstance(got, dict) and (got.get("m") or got.get("f")):
            out[int(k)] = got
    return out


def measure(data, lang):
    """Every pair at or over the cut, same-index first, then cross-column."""
    same, cross = [], []
    for slot in SLOTS:
        got = cells(data, slot)
        for i, cell in got.items():
            d = qa_copydice.dice(qa_copydice.words(cell.get("m") or "", lang),
                                 qa_copydice.words(cell.get("f") or "", lang))
            if d >= THRESHOLD:
                same.append({"slot": slot, "decan": i, "other": i, "dice": round(d, 4)})
        for (i, a), (j, b) in itertools.permutations(got.items(), 2):
            d = qa_copydice.dice(qa_copydice.words(a.get("m") or "", lang),
                                 qa_copydice.words(b.get("f") or "", lang))
            if d >= THRESHOLD:
                cross.append({"slot": slot, "decan": i, "other": j, "dice": round(d, 4)})
    return {"same": same, "cross": cross}


def has_slot(data):
    return any(cells(data, s) for s in SLOTS)


def prove():
    """The instrument has to fire on a real cell before a zero from it means anything."""
    bad = 0
    for path, lang in (("en_m16", "en"), ("ar_m16", "ar"), ("arz_m20", "arz")):
        full = os.path.join(common.CONTENT, path + ".json")
        try:
            data = json.load(open(full, encoding="utf-8"))
        except OSError:
            print("  %s: not on disk, skipped" % path)
            continue
        slot = "use" if cells(data, "use") else "cost"
        got = cells(data, slot)
        if not got:
            print("  %s: carries neither slot, skipped" % path)
            continue
        i = sorted(got)[0]
        j = sorted(got)[-1]

        # 1. her cell is his, word for word
        copy = json.loads(json.dumps(data))
        copy[str(i)]["detail"][slot]["f"] = got[i]["m"]
        hit = [p for p in measure(copy, lang)["same"] if p["slot"] == slot and p["decan"] == i]
        ok1 = bool(hit) and hit[0]["dice"] >= 0.999

        # 2. her cell is his with one word changed
        words = (got[i]["m"] or "").split()
        near = json.loads(json.dumps(data))
        if len(words) > 4:
            words[len(words) // 2] = "تماما" if lang != "en" else "plainly"
            near[str(i)]["detail"][slot]["f"] = " ".join(words)
            hit2 = [p for p in measure(near, lang)["same"] if p["slot"] == slot and p["decan"] == i]
            ok2 = bool(hit2) and THRESHOLD <= hit2[0]["dice"] < 0.999
        else:
            ok2 = True  # too short to move one word and stay over the cut

        # 3. her cell on another decan is his here
        far = json.loads(json.dumps(data))
        far[str(j)]["detail"][slot]["f"] = got[i]["m"]
        hit3 = [p for p in measure(far, lang)["cross"] if p["slot"] == slot and p["decan"] == i and p["other"] == j]
        ok3 = bool(hit3)

        print("  %-8s %s d%d/%d: exact %s, one-word %s, cross %s" % (
            path, slot, i, j, "caught" if ok1 else "MISSED", "caught" if ok2 else "MISSED",
            "caught" if ok3 else "MISSED"))
        bad += (not ok1) + (not ok2) + (not ok3)
    print("instrument %s" % ("fires on every injection" if not bad else "FAILED %d injection(s)" % bad))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--prove", action="store_true")
    a = ap.parse_args()
    if a.prove:
        return prove()

    comp = common.load(os.path.join(common.CONTENT, "complete.json"))
    rows = []
    for lang in ("en", "ar", "arz"):
        for cycle in sorted(comp.get(lang, [])):
            path = common.content_path(lang, cycle)
            try:
                data = json.load(open(path, encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if not has_slot(data):
                continue
            got = measure(data, lang)
            if got["same"] or got["cross"]:
                rows.append({"file": "%s_m%02d" % (lang, cycle), "lang": lang,
                             "same": got["same"], "cross": got["cross"]})
    if a.json:
        print(json.dumps({"cut": THRESHOLD, "files": rows,
                          "total": sum(len(r["same"]) + len(r["cross"]) for r in rows)}, indent=1))
        return 0
    pairs = sorted(((p["dice"], r["file"], p["slot"], p["decan"], p["other"])
                    for r in rows for p in r["same"] + r["cross"]), reverse=True)
    print("use/cost pairs at %.2f or above, same-index and cross-column: %d in %d file(s)"
          % (THRESHOLD, len(pairs), len(rows)))
    for d, f, slot, i, j in pairs[:a.top]:
        print("  %.2f %s %s d%d/%d%s" % (d, f, slot, i, j, "" if i == j else " (cross)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
