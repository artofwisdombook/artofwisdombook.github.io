# -*- coding: utf-8 -*-
"""orphan - the reference with no antecedent inside its own cell.

ORDERED BY MAIN, 2 Jan 05:16, for the en_m44 rebuild and for every rewrite that strips a scene: "strip the scene and
you leave the nouns and pronouns that belonged to it standing ... run an orphan check on every cell after the
rewrite - list every pronoun and definite reference and ask what its antecedent is inside the cell."

This is the fault that survives every other row. The gate's copy measures compare a cell to another cell; none of
them asks whether a cell makes sense on its own. A scene removed from a traits line leaves "it", "that", "the iron"
pointing at a room the reader never enters, and every dice in the book passes it.

TWO CATEGORIES, both REPORTED and neither blocking - the reading decides:
  PRONOUN   a pronoun, demonstrative or relative with no noun before it in the same cell to attach to.
  DEFINITE  a definite noun phrase ("the X", "الX") that is the FIRST and ONLY mention of X in the cell: nothing
            earlier in the cell introduced it, so the reader is being pointed at something she has not been shown.

  python3 tools/qa_orphan.py en_m44                 # every flagged cell in one register, both columns
  python3 tools/qa_orphan.py en_m44 --column f --json

Deliberately simple: word lists and one rule, no model, no thresholds. Every hit is for a person to read, and the
number is a drift map, not a verdict.
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

EN_PRON = set("""he him his she her hers it its they them their theirs this that these those
both either neither another such which who whom whose""".split())
EN_DET = {"the", "this", "that", "these", "those", "his", "her", "their", "its"}

AR_PRON = set("""هو هي هم هن هما هذا هذه هؤلاء ذلك تلك أولئك اللي الذي التي الذين اللذان اللتان
له لها لهم لها به بها بهم منه منها منهم عليه عليها عليهم إليه إليها إليهم فيه فيها فيهم""".split())
AR_REL = set("""اللي الذي التي الذين اللذان اللتان اللواتي""".split())
AR_ATTACHED = ("ها", "هم", "هما", "هن", "ه", "ك", "كم")   # suffix pronouns, matched at the end of a word

WORD = re.compile(r"[\w'\u0600-\u06FF]+", re.UNICODE)
STOP_EN = set("a an the and or but if then than that this these those of to in on at for with from by as is are "
              "was were be been being you your yours it its not no so do does did have has had will would can "
              "could may might must there here what when where who whom which how why all any some more most".split())


def words(line):
    return [w.lower() for w in WORD.findall(line or "")]


def strip_ar(w):
    return re.sub(r"[\u064B-\u0652\u0670\u0640]", "", w)


def check_en(cell):
    ws = words(cell)
    out = []
    seen_nouns = set()
    for i, w in enumerate(ws):
        if w in EN_PRON:
            # "this week", "that day": a demonstrative with a noun after it is a determiner, not a bare pronoun,
            # and "this week" is the book's own step frame.
            if w in ("this", "that", "these", "those") and i + 1 < len(ws) and ws[i + 1] not in STOP_EN \
                    and ws[i + 1] not in EN_PRON and len(ws[i + 1]) > 2:
                continue
            # is there a noun (a non-stopword, non-pronoun word) anywhere in the cell before it?
            prior = [x for x in ws[:i] if x not in STOP_EN and x not in EN_PRON and len(x) > 2]
            if not prior:
                out.append(("PRONOUN", w, "no noun before it in the cell"))
            continue
        if w in EN_DET and i + 1 < len(ws):
            head = ws[i + 1]
            if head in STOP_EN or head in EN_PRON or len(head) <= 2:
                continue
            if head not in seen_nouns:
                later = ws[i + 2:]
                if head not in later and ws[:i].count(head) == 0:
                    out.append(("DEFINITE", "%s %s" % (w, head), "first and only mention, nothing introduced it"))
        if w not in STOP_EN and w not in EN_PRON:
            seen_nouns.add(w)
    return out


def check_ar(cell):
    ws = [strip_ar(w) for w in words(cell)]
    out = []
    stems = set()
    for i, w in enumerate(ws):
        if w in AR_PRON or w in AR_REL:
            prior = [x for x in ws[:i] if x not in AR_PRON and x not in AR_REL and len(x) > 2 and not x.startswith("و")]
            if not prior:
                out.append(("PRONOUN", w, "no noun before it in the cell"))
            continue
        if w.startswith("ال") and len(w) > 3:
            stem = w[2:]
            if stem not in stems and stem not in ws[i + 1:] and w not in ws[:i]:
                out.append(("DEFINITE", w, "first and only mention, nothing introduced it"))
            stems.add(stem)
        else:
            stems.add(w)
            for suf in AR_ATTACHED:
                if w.endswith(suf) and len(w) - len(suf) >= 3:
                    stems.add(w[: -len(suf)])
                    break
    return out


def cells(data):
    for key in sorted([k for k in data if str(k).isdigit()], key=int):
        dec = data[key]
        det = dec.get("detail") or {}
        for field in ("name", "essence", "step"):
            node = det.get(field) if field != "name" else dec.get("name")
            if isinstance(node, dict):
                for g in ("m", "f"):
                    if (node.get(g) or "").strip():
                        yield (int(key), g, field, node[g])
        br = dec.get("bridge")
        if isinstance(br, dict):
            for g in ("m", "f"):
                if (br.get(g) or "").strip():
                    yield (int(key), g, "bridge", br[g])
        for sec in ("traits", "chals", "boosts"):
            for i, item in enumerate(det.get(sec) or []):
                if isinstance(item, dict):
                    for g in ("m", "f"):
                        if (item.get(g) or "").strip():
                            yield (int(key), g, "%s[%d]" % (sec, i), item[g])
        for slot in ("work", "love", "pressure"):
            node = (det.get("life") or {}).get(slot) or {}
            for g in ("m", "f"):
                if (node.get(g) or "").strip():
                    yield (int(key), g, "life.%s" % slot, node[g])


def _stem(lang, w):
    w = w.lower()
    if lang in ("ar", "arz"):
        w = strip_ar(w)
        return w[2:] if w.startswith("ال") else w
    return w


def register_frequency(data, lang):
    """How many times each noun stem appears across the WHOLE register, both columns, every cell. A definite
    reference to something the register mentions exactly once is the orphan signature: the reader is pointed at an
    object she is shown nowhere else, which is what a stripped scene leaves behind. This needs no word list."""
    freq = {}
    for _decan, _g, _field, text in cells(data):
        for w in words(text):
            k = _stem(lang, w)
            if len(k) > 2:
                freq[k] = freq.get(k, 0) + 1
    return freq


def measure(data, lang, column=None, rare_only=True):
    freq = register_frequency(data, lang)
    hits = []
    for decan, g, field, text in cells(data):
        if column and g != column:
            continue
        got = check_ar(text) if lang in ("ar", "arz") else check_en(text)
        if field == "name":
            # A NAME IS A PICTURE BY DESIGN (SPEC_SHAPE line 88: one picture exists only in the name), so a
            # definite reference there is doing the job it was given. Pronouns in a name still count.
            got = [x for x in got if x[0] != "DEFINITE"]
        for kind, token, why in got:
            if kind == "DEFINITE" and rare_only:
                head = _stem(lang, token.split()[-1])
                if freq.get(head, 0) > 1:
                    continue   # the register mentions it elsewhere, so the reader has met it
                why = "the register mentions it once, and this is that once"
            hits.append({"decan": decan, "column": g, "field": field, "kind": kind,
                         "token": token, "why": why, "cell": text.strip()})
    return hits


def main():
    ap = argparse.ArgumentParser(description="pronouns and definite references with no antecedent inside the cell")
    ap.add_argument("file")
    ap.add_argument("--lang", choices=["en", "ar", "arz"])
    ap.add_argument("--column", choices=["m", "f"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    name = os.path.basename(a.file)[:-5]
    lang = a.lang or name.split("_")[0]
    data = json.load(open(a.file, encoding="utf-8"))
    hits = measure(data, lang, a.column)
    if a.json:
        print(json.dumps({"register": name, "hits": len(hits), "cells": hits}, ensure_ascii=False))
        return
    by_kind = {}
    by_field = {}
    by_col = {}
    for h in hits:
        by_kind[h["kind"]] = by_kind.get(h["kind"], 0) + 1
        by_field[h["field"].split("[")[0].split(".")[0]] = by_field.get(h["field"].split("[")[0].split(".")[0], 0) + 1
        by_col[h["column"]] = by_col.get(h["column"], 0) + 1
    print("%s (%s): %d orphan reference(s) in %d cell(s)%s"
          % (name, lang, len(hits), len({(h['decan'], h['column'], h['field']) for h in hits}),
             (" - " + ", ".join("%s %d" % (k, v) for k, v in sorted(by_kind.items()))) if hits else ""))
    if hits:
        print("  by field: " + ", ".join("%s %d" % (k, v) for k, v in sorted(by_field.items(), key=lambda kv: -kv[1])))
        print("  by column: " + ", ".join("%s %d" % (k, v) for k, v in sorted(by_col.items())))
    for h in hits[:40]:
        print("  d%-2d %s %-12s %-9s %-14s %r" % (h["decan"], h["column"], h["field"], h["kind"], h["token"], h["cell"][:90]))


if __name__ == "__main__":
    main()
