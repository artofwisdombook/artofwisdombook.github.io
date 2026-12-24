"""Gate: the pair table (content/rel.json).

Checks, per language:
  * no line repeated anywhere in that language
  * nothing identical across the four sets of one decan
  * no line reused from a year file
  * formula share per decan (lines whose closing clause is the template)
  * image collisions per decan: the two sides of a section landing on one image

Usage: python3 qa_pair.py [decan ...]     (default: every decan)
Exit 1 if any hard check fails (repeats, cross-set copies, year reuse).
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

FORMULA = {
    "arz": re.compile(r"(واللي معاك|والطرف التاني|واللي بره)"),
    "ar": re.compile(r"(ويجد الآخر|ويشعر الآخر|ويسأل الآخر|والآخر)"),
    "en": re.compile(r"the other person"),
}

IMAGES = {
    "arz": ["باب", "حكاية", "ورق", "سكوت", "كلام", "أوضة", "دايرة", "دفتر", "صوت", "بيت", "شغل", "فلوس", "وقت"],
    "ar": ["باب", "حكاية", "ورق", "سكوت", "كلام", "غرفة", "دائرة", "دفتر", "صوت", "بيت", "عمل", "وقت"],
    "en": ["door", "story", "paper", "silence", "words", "room", "circle", "book", "voice", "home", "work", "time"],
}

SECTIONS = [("support", "m", "f"), ("clash", "m", "cf"), ("need", "cm", "cf")]



def _img_re(w):
    """Word-ish match that also works for Arabic: the word must not be glued to
    another letter, so \u0628\u064a\u062a does not match inside \u0628\u064a\u062a\u0643\u062a\u0645."""
    # Arabic combining marks (shadda, damma...) are not \w, so they go in the
    # character class too: otherwise "تُعمل" reads as the image word "عمل".
    return re.compile(r"(?<![\w\u0621-\u064A\u064B-\u065F\u0670])(?:و|ف|ب|ل|ال|وال|بال|فال|لل)?%s(?![\w\u0621-\u064A\u064B-\u065F\u0670])" % re.escape(w), re.IGNORECASE)


IMG_RE = {}


def images_in(lang, lines):
    got = set()
    for w in IMAGES[lang]:
        rx = IMG_RE.get((lang, w))
        if rx is None:
            rx = IMG_RE[(lang, w)] = _img_re(w)
        for l in lines:
            if rx.search(l):
                got.add(w)
                break
    return got


MARK = re.compile(r"[\u064B-\u065F\u0670]")


def norm(s):
    return re.sub(r"[^\w\u0600-\u06FF]+", " ", s.lower()).strip()


def bare(s):
    """Same as norm but with the Arabic marks stripped, so two lines that differ
    only in harakat are still the same line."""
    return norm(MARK.sub("", s))


def load_rel():
    with open(os.path.join(ROOT, "app", "content", "rel.json"), encoding="utf-8") as f:
        return json.load(f)


def year_sentences():
    out = set()
    for path in glob.glob(os.path.join(ROOT, "app", "content", "*_m*.json")):
        if os.path.basename(path).startswith("rel"):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            continue
        stack = [data]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                stack.extend(cur.values())
            elif isinstance(cur, list):
                stack.extend(cur)
            elif isinstance(cur, str):
                for s in re.split(r"[.!؟?\n]", cur):
                    s = norm(s)
                    if len(s.split()) > 3:
                        out.add(s)
    return out


def main():
    want = sys.argv[1:]
    rel = load_rel()
    years = year_sentences()
    hard = 0
    for lang in ("arz", "ar", "en"):
        table = rel[lang]
        seen = {}
        print("== %s" % lang)
        for dec in sorted(table, key=lambda d: int(d)):
            sets = table[dec]
            local = {}
            for kind in ("m", "f", "cm", "cf"):
                for i, line in enumerate(sets.get(kind, [])):
                    n = bare(line)
                    if n in seen:
                        print("  REPEAT decan %s %s[%d] also at %s" % (dec, kind, i, seen[n]))
                        hard += 1
                    else:
                        seen[n] = "%s %s[%d]" % (dec, kind, i)
                    if n in local:
                        print("  CROSS-SET decan %s %s[%d] = %s" % (dec, kind, i, local[n]))
                        hard += 1
                    else:
                        local[n] = "%s[%d]" % (kind, i)
                    if n in years:
                        print("  YEAR-REUSE decan %s %s[%d]: %s" % (dec, kind, i, line))
                        hard += 1
            if want and dec not in want:
                continue
            lines = [l for k in ("m", "f", "cm", "cf") for l in sets.get(k, [])]
            f = sum(1 for l in lines if FORMULA[lang].search(l))
            imgs = {}
            for k in ("m", "f", "cm", "cf"):
                imgs[k] = images_in(lang, sets.get(k, []))
            distinct = set().union(*imgs.values()) if imgs else set()
            coll = []
            for name, a, b in SECTIONS:
                shared = imgs.get(a, set()) & imgs.get(b, set())
                if shared:
                    coll.append("%s:%s" % (name, ",".join(sorted(shared))))
            print("  decan %-3s formula %d/%d  images %d (%s)  collisions %s" % (
                dec, f, len(lines), len(distinct), ",".join(sorted(distinct)) or "-",
                "; ".join(coll) or "none"))
    print("qa_pair: %d hard problems" % hard)
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main())


# ---- card simulation: what a real pair card shows for two decans ----

STOP = set("the and you your a an to of it is in on that they them their feels feel other person with for what when somebody someone who not no as at be by or so than then there this from into one does do has have hear hears read reads takes take gives give stays stay keeps keep".split())


def words(t):
    t = re.sub(r"[^\w\s]", " ", str(t).lower())
    return [w for w in t.split() if len(w) > 2 and w not in STOP]


def score(a, b):
    wb = words(b)
    return sum(1 for w in words(a) if w in wb)


def best_pair(A, B, avoid, used):
    if not A or not B:
        return [A[0] if A else "", B[0] if B else ""]
    def scan(allow):
        best = None
        bi = bj = 0
        for i, a in enumerate(A):
            for j, b in enumerate(B):
                if avoid and i == j:
                    continue
                ui = used.index(a) if a in used else -1
                uj = used.index(b) if b in used else -1
                if not allow and (ui != -1 or uj != -1):
                    continue
                sc = score(a, b)
                if allow:
                    sc -= (max(ui, uj) + 1) * 1000
                if best is None or sc > best:
                    best = sc
                    bi, bj = i, j
        return None if best is None else [A[bi] or "", B[bj] or ""]
    return scan(False) or scan(True) or ["", ""]


def card_lines(table, a, b):
    A = table[str(a)]
    B = table[str(b)]
    me = {"traits": A["m"], "chals": A.get("cm", [])}
    you = {"traits": B["f"], "chals": B.get("cf", [])}
    out = [("you", me["traits"][0]), ("them", you["traits"][0])]
    used = [me["traits"][0], you["traits"][0]]
    s = best_pair(me["traits"], you["traits"], True, used)
    used += s
    out += [("support.you", s[0]), ("support.them", s[1])]
    c = best_pair(me["traits"], you["chals"], False, used)
    used += c
    out += [("clash.you", c[0]), ("clash.them", c[1])]
    n = best_pair(me["chals"], you["chals"], True, used)
    out += [("need.you", n[0]), ("need.them", n[1])]
    return out


def card_report(lang, a, b, quiet=False):
    table = load_rel()[lang]
    lines = card_lines(table, a, b)
    f = sum(1 for _, l in lines if FORMULA[lang].search(l))
    coll = []
    for sec in ("support", "clash", "need"):
        shared = images_in(lang, [dict(lines)[sec + ".you"]]) & images_in(lang, [dict(lines)[sec + ".them"]])
        if shared:
            coll.append("%s:%s" % (sec, ",".join(sorted(shared))))
    if not quiet:
        print("  card %s %s+%s formula %d/8 collisions %s" % (lang, a, b, f, "; ".join(coll) or "none"))
        for k, l in lines:
            print("    %-12s %s" % (k, l))
    return f, coll


def card_all(lang, a):
    worst = []
    for b in range(36):
        if b == a:
            continue
        f, coll = card_report(lang, a, b, quiet=True)
        if f > 2 or coll:
            worst.append((b, f, coll))
    return worst
