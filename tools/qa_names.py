# -*- coding: utf-8 -*-
"""qa_names - a name in a reading is a stranger in the room.

FOUND 2 JAN 2027 from the live app, not from a measure: a woman's 1968 reading told her "At the end, tell Kamal what
the hum told you". She has never met a Kamal. Every other fault in this book is invisible unless somebody reads two
cards side by side; this one is in the first two cards she meets, and it outranks the census.

FOUR CLASSES, all of them the same fault at different sizes:
  NAME      a capitalised word, not sentence-initial, not a month, day, language, country, currency, festival or the
            book's own noun, whose lowercase form is not in tools/en_words.txt (76,715 common words).
  PLACE     a name that is a place rather than a person (Zamalek, Boulaq, Tebay).
  WEEKDAY   "Thursdays", "on Fridays": tells a reader which days she works.
  RELATION  sister, brother, mother, father, husband, wife, aunt, uncle, cousin, niece, nephew, in-law, and any
            possessive relation - an assumed life in one word.

THERE IS NO LEGITIMATE CASE FOR A READING TO NAME A PERSON THE READER HAS NEVER MET, so unlike the orphan check this
row belongs in the gate: zero new, carried against a baseline taken before the row changed.

  python3 tools/qa_names.py en_m41                # one register, both columns
  python3 tools/qa_names.py --survey --save-base  # every English register, baseline written
"""
import argparse, collections, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qa_orphan

CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")
BASE = os.path.join(HERE, "names_baseline.json")

MONTHS = set("""january february march april may june july august september october november december""".split())
DAYS = set("""monday tuesday wednesday thursday friday saturday sunday""".split())
ALLOW = set("""i english arabic egyptian msa egypt cairo god allah christmas ramadan eid
the art wisdom book instinct""".split())
PLACES = {"zamalek", "boulaq", "tebay", "giza", "alexandria", "luxor", "aswan"}
RELATIONS = set("""sister brother mother father husband wife aunt uncle cousin niece nephew
son daughter grandmother grandfather grandma grandpa parents family in-laws mother-in-law father-in-law
sister-in-law brother-in-law""".split())
WORD = re.compile(r"[A-Za-z']+")
TOKEN = re.compile(r"[\w'\u0600-\u06FF]+", re.UNICODE)


def dictionary():
    words = set()
    try:
        for line in open(os.path.join(HERE, "en_words.txt"), encoding="utf-8"):
            w = line.strip().lower()
            if w:
                words.add(w)
    except OSError:
        pass
    return words


def scan(data, lang, words=None):
    """[(kind, token, decan, column, field, cell)] for one register."""
    words = words if words is not None else dictionary()
    hits = []
    for decan, g, field, text in qa_orphan.cells(data):
        if field == "name":
            continue          # a name field is a title by design, in Title Case, and swamps any scan
        if lang != "en":
            continue          # the classes here are English orthography; the Arabic registers are measured separately
        for sent in re.split(r"(?<=[.!?])\s+", text.strip()):
            toks = WORD.findall(sent)
            for i, t in enumerate(toks):
                base = re.sub(r"'s$", "", t).lower()
                if i == 0:
                    continue
                if base in RELATIONS:
                    hits.append(("RELATION", t, decan, g, field, text.strip()))
                    continue
                if base in DAYS or (base.endswith("s") and base[:-1] in DAYS):
                    hits.append(("WEEKDAY", t, decan, g, field, text.strip()))
                    continue
                if not t[0].isupper() or len(t) < 3:
                    continue
                if base in ALLOW or base in words or base in MONTHS or base in DAYS:
                    continue
                if base.endswith("s") and (base[:-1] in MONTHS or base[:-3] + "y" in MONTHS):
                    continue      # "eleven Januaries" is a month, not a person
                kind = "PLACE" if base in PLACES else "NAME"
                hits.append((kind, t, decan, g, field, text.strip()))
    return hits


def survey(paths=None, words=None):
    out = {}
    for p in (paths or sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json")))):
        name = os.path.basename(p)[:-5]
        lang = name.split("_")[0]
        data = json.load(open(p, encoding="utf-8"))
        got = scan(data, lang, words)
        if got:
            out[name] = {"total": len(got),
                         "by_kind": dict(collections.Counter(h[0] for h in got)),
                         "by_column": dict(collections.Counter(h[3] for h in got))}
    return out


def main():
    ap = argparse.ArgumentParser(description="named people, places, weekdays and relations in a reading")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--survey", action="store_true")
    ap.add_argument("--save-base", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    words = dictionary()
    if a.survey or a.save_base:
        got = survey(words=words)
        if a.save_base:
            json.dump({"note": "names baseline, taken 2 Jan 2027 on the served bytes BEFORE the row was made "
                              "blocking (Main, 2 Jan 05:36). Four classes - NAME, PLACE, WEEKDAY, RELATION - per "
                              "register. There is no legitimate case for a reading to name a person the reader has "
                              "never met, so the row blocks anything above these counts and the target is zero.",
                       "registers": got}, open(BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("names baseline saved: %d register(s), %d hit(s)" % (len(got), sum(v["total"] for v in got.values())))
            return 0
        for name in sorted(got, key=lambda n: -got[n]["total"]):
            print("%-9s %4d  %s" % (name, got[name]["total"], got[name]["by_kind"]))
        print("total %d in %d register(s)" % (sum(v["total"] for v in got.values()), len(got)))
        return 0
    if not a.file:
        ap.error("give a file, or --survey")
    name = os.path.basename(a.file)[:-5]
    data = json.load(open(a.file, encoding="utf-8"))
    hits = scan(data, name.split("_")[0], words)
    if a.json:
        print(json.dumps({"register": name, "hits": len(hits), "cells": hits}, ensure_ascii=False))
        return 0
    print("%s: %d hit(s) %s" % (name, len(hits), dict(collections.Counter(h[0] for h in hits))))
    for h in hits:
        print("  %-9s %-10s d%-2d %s %-11s | %s" % (h[0], h[1], h[2], h[3], h[4], h[5][:90]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
