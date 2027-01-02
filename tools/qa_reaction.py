# -*- coding: utf-8 -*-
"""qa_reaction - her cost cell that describes how other people treat her instead of what the gift
takes from her.

THE FAULT (Main, 2 Jan 2027, from the Arabic lane's proof). A cost cell in the her column should say
what the gift costs her. It goes wrong when it opens on a saying, an accusation or a being-understood:
the room's reaction instead of her bill. That has a syntactic signature, and the signature is a
different one in each language, so there are THREE pattern sets and they are never merged:

  en   people think, they say, the room, nobody asks, it reads as, you are counted
  ar   the MSA passive-of-saying set (سيُقال، ستُقال، سيُتَّهم ... )
  arz  the Egyptian set (هيتقال، هتتقال، هيتفهم ... )

THE EGYPTIAN SET IS SEPARATE ON PURPOSE: the MSA forms do not match Egyptian ones, so a lane scanning
arz with the MSA list reports it clean when it is not. The tool prints that cross-check every run.

IT IS A WORK LIST, NOT A GATE. The price sometimes carries the room inside it legitimately, so nothing
here blocks a ship. It reports; a reader decides.

  python3 tools/qa_reaction.py            # every cost cell in the corpus, worst register first
"""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "app", "content")

EN = ["people think", "they say", "the room", "nobody asks", "it reads as", "you are counted"]

AR = ["سيُقال", "ستُقال", "سيُتَّهم", "ستُتَّهم", "سيُفهم", "ستُفهم", "سيُقرأ", "ستُقرأ", "سيُحكم",
      "ستُحكم", "ستُلام", "ستُعاتب", "سيُسمّى", "ستُسمّى", "سيُحسب", "يُحسب", "ستُحسب", "سيُطلب",
      "ستُطلب", "يُفهم", "يُقال", "يُقرأ", "يُحكم"]

ARZ = ["هيتقال", "هتتقال", "هيتفهم", "هتتفهم", "هيتحكم", "هتتحكم", "هتتلام", "هيتلام", "هتتعاتب",
       "هيتعاتب", "هيتسمى", "هتتسمى", "هيتحسب", "هتتحسب", "هيتطلب", "هتتطلب", "بيتفهم", "بيتقال"]

SETS = {"en": EN, "ar": AR, "arz": ARZ}

_MARKS = re.compile(r"[\u064B-\u0652\u0670\u0640]")


def norm(s):
    """Lowercase and strip the Arabic diacritics and tatweel, so a pattern matches the written form."""
    return _MARKS.sub("", (s or "").lower())


SUFFIX = ("\u064a\u0646", "\u0648\u0646", "\u0627\u0646")   # ين ون ان - a subject ending makes it ACTIVE


def flags(text, lang):
    """Every pattern the cell matches. Kept as the wider net: the room reacting, passive or active."""
    t = norm(text)
    return [p for p in SETS[lang] if norm(p) in t]


def verdict(text, lang):
    """The narrower class: a match that is NOT followed by a subject ending, i.e. genuinely passive -
    "it will be said about her" rather than "they will say it" or "you will count it". Stripping the
    harakat collapses the passive onto the active imperfect (ستُحسب onto ستحسبين), which is why the
    suffix test exists (Main, 2 Jan 2027)."""
    t = norm(text)
    out = []
    for p in SETS[lang]:
        pn = norm(p)
        start = 0
        while True:
            i = t.find(pn, start)
            if i < 0:
                break
            after = t[i + len(pn):i + len(pn) + 3]
            if not after.startswith(SUFFIX):
                out.append(p)
                break
            start = i + 1
    return out


def cost_cells():
    """(where, lang, label, text) for every her cost cell in the corpus: the decans files and the
    registers that carry their own cost overrides."""
    out = []
    for lang in ("en", "ar", "arz"):
        p = os.path.join(CONTENT, "%s_decans.json" % lang)
        if not os.path.exists(p):
            continue
        for dk, v in json.load(open(p, encoding="utf-8")).items():
            c = (v or {}).get("cost") or {}
            if isinstance(c, dict) and c.get("f"):
                out.append(("%s_decans" % lang, lang, "d%s" % dk, c["f"]))
    for p in sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json"))):
        name = os.path.basename(p)[:-5]
        lang = name.split("_")[0]
        if lang not in SETS:
            continue
        D = json.load(open(p, encoding="utf-8"))
        for dk, v in D.items():
            c = ((v or {}).get("detail") or {}).get("cost") or {}
            if isinstance(c, dict) and c.get("f"):
                out.append((name, lang, "d%s" % dk, c["f"]))
    return out


def chal_cells():
    """(where, lang, label, text) for every her CHALLENGE cell in the corpus.

    The Arabic lane calls its challenge cells "cost cells" and it is right about where the cost material
    lives: most registers carry no cost field at all, and the chals are where the price is written. A scan
    that covers only the fifteen registers with a cost key is a sample, not a work list (Main, 2 Jan 2027).
    The two walks are reported separately and are never added together."""
    out = []
    for p in sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json"))):
        name = os.path.basename(p)[:-5]
        lang = name.split("_")[0]
        if lang not in SETS:
            continue
        D = json.load(open(p, encoding="utf-8"))
        for dk, v in D.items():
            for i, it in enumerate(((v or {}).get("detail") or {}).get("chals") or []):
                if isinstance(it, dict) and it.get("f"):
                    out.append((name, lang, "d%s C%d" % (dk, i), it["f"]))
    return out


def walk(cells):
    per_file, per_lang, hits = {}, {}, []
    for where, lang, label, text in cells:
        f = flags(text, lang)
        v = verdict(text, lang) if f else []
        per_lang.setdefault(lang, [0, 0, 0])
        per_lang[lang][0] += 1
        per_file.setdefault(where, [0, 0, 0, lang])
        per_file[where][1] += 1
        if f:
            per_file[where][0] += 1
            per_lang[lang][1] += 1
            if v:
                per_file[where][2] += 1
                per_lang[lang][2] += 1
            hits.append((where, label, lang, v or f, text))
    return per_file, per_lang, hits


def counts():
    """(cost walk, chals walk) - each (cells, per_file, per_lang, hits). Two walks, never added together."""
    out = []
    for cells in (cost_cells(), chal_cells()):
        per_file, per_lang, hits = walk(cells)
        out.append((cells, per_file, per_lang, hits))
    return out


def section(title, cells, per_file, per_lang, hits, show_cells=True):
    print(title)
    print("  %d cell(s) in %d file(s); pattern sets en %d, ar (MSA) %d, arz (Egyptian) %d - never merged"
          % (len(cells), len(per_file), len(EN), len(AR), len(ARZ)))
    print("  %-12s %-5s %6s %6s %7s" % ("file", "lang", "flag", "of", "verdict"))
    for where, (n, total, v, lang) in sorted(per_file.items(), key=lambda kv: (-kv[1][0], kv[0])):
        if n:
            print("  %-12s %-5s %6d %6d %7d" % (where, lang, n, total, v))
    print("  " + " | ".join("%s net %d, verdict %d, of %d"
                            % (l, per_lang.get(l, (0, 0, 0))[1], per_lang.get(l, (0, 0, 0))[2],
                               per_lang.get(l, (0, 0, 0))[0]) for l in ("en", "ar", "arz")))
    if show_cells:
        for where, label, lang, f, text in hits:
            print("    %-12s %-6s %-5s %s" % (where, label, ",".join(f), text[:100]))
    print("")


def main():
    cost, chals = counts()
    print("reaction flag, her cost cells and her challenge cells - a WORK LIST, never a gate")
    print("two walks, reported separately, never added together")
    print("")
    section("COST FIELD (detail.cost.f, where a register carries one, plus the three decans files)", *cost)
    section("CHALLENGE CELLS (detail.chals[].f, every register)", *chals, show_cells=True)
    arz_cells = [t for w, l, lb, t in cost[0] if l == "arz"] + [t for w, l, lb, t in chals[0] if l == "arz"]
    ar_cells = [t for w, l, lb, t in cost[0] if l == "ar"] + [t for w, l, lb, t in chals[0] if l == "ar"]
    msa_over_arz = sum(1 for t in arz_cells if any(norm(p) in norm(t) for p in AR))
    eg_over_ar = sum(1 for t in ar_cells if any(norm(p) in norm(t) for p in ARZ))
    print("cross-check, both walks together: the MSA set over arz finds %d of %d; the Egyptian set over ar "
          "finds %d of %d" % (msa_over_arz, len(arz_cells), eg_over_ar, len(ar_cells)))
    _cv = sum(v[2] for v in cost[2].values()); _hv = sum(v[2] for v in chals[2].values())
    print("TOTAL wider net: cost %d of %d, chals %d of %d | verdict subclass: cost %d, chals %d"
          % (len(cost[3]), len(cost[0]), len(chals[3]), len(chals[0]), _cv, _hv))
    return 0


if __name__ == "__main__":
    sys.exit(main())
