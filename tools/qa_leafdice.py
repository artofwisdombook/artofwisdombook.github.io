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
import re
from collections import Counter

import common, qa_copydice

_AR = re.compile(r"[\u0600-\u06ff]+", re.U)
_MARKS = re.compile(r"[\u064b-\u0652\u0670\u0640]")


def words_strict(line, lang):
    """THE STRICT CUT (Main, 1 Jan 14:52): every token of two letters or more, no prefix or suffix stripping,
    no length filter. The lenient cut in qa_copydice drops one- and two-letter tokens, and in Arabic those are
    the whole construction - إن، ما، من، ده، زي - so a man's sentence with a feminine ending on it scores clean.
    Measured on arz_m49 chals: 22 of 252 over 0.60 strict, 0 of 252 lenient. The strict number is the honest one
    and it is printed beside the lenient one so the difference is never invisible again."""
    if lang in ("ar", "arz"):
        toks = _AR.findall(_MARKS.sub("", (line or "").lower()))
    else:
        toks = re.findall(r"[\w']+", (line or "").lower())
    return Counter(t for t in toks if len(t) > 1)

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app", "content")
CUT = 0.60
TYPES = ("traits", "chals", "boosts", "life", "step", "bridge", "essence")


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
        # ESSENCE (Main, 1 Jan 14:54): one line per decan, 36 leaves, the summary the reader meets at the top
        # of the core card directly under her name. It was in nobody's count - not mine, not the lanes', not
        # Main's - and the row is seven leaf types and 972 leaves per register, not six and 936.
        ess = det.get("essence") or {}
        if isinstance(ess, dict):
            yield ("essence", key, ess.get("f") or "", ess.get("m") or "")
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
        ds = qa_copydice.dice(words_strict(hers, lang), words_strict(his, lang))
        row = out.setdefault(sec, {"n": 0, "over": 0, "over_strict": 0, "same": 0, "worst": 0.0,
                                   "worst_strict": 0.0, "at": "", "vals": {}})
        row["vals"][round(d, 2)] = row["vals"].get(round(d, 2), 0) + 1
        row["n"] += 1
        if d >= cut:
            row["over"] += 1
        if ds >= cut:
            row["over_strict"] = row.get("over_strict", 0) + 1
        if ds > row.get("worst_strict", 0.0):
            row["worst_strict"] = ds
        if common.norm(hers) == common.norm(his):
            row["same"] += 1
        if d > row["worst"]:
            row["worst"], row["at"] = d, loc
    return out


def identical_bridge(D):
    """THE IDENTICAL BRIDGE IS A FAULT WITH NO EXEMPTION (Main, 1 Jan 14:53). The bridge is not a shared
    closing line: in served en_m49 it is 36 distinct strings across the 36 decans, so it is a per-decan
    closing statement, and hers equals his character for character in every one. English does not mark gender
    in the second person, which is why the line reads perfectly well as hers and was never hers. The queue
    carries 20 registers and 720 leaves on this."""
    same = n = 0
    at = []
    for key in sorted([k for k in D if str(k).isdigit()], key=int):
        b = D[key].get("bridge") or {}
        if not (b.get("f") or "").strip() or not (b.get("m") or "").strip():
            continue
        n += 1
        if b.get("f") == b.get("m"):
            same += 1
            at.append(key)
    return same, n, at


def survey():
    out = {}
    for p in sorted(glob.glob(os.path.join(CONTENT, "*_m[0-9][0-9].json"))):
        name = os.path.basename(p)[:-5]
        lang = name.split("_")[0]
        D = json.load(open(p, encoding="utf-8"))
        got = measure(D, lang)
        out[name] = {"got": got, "over": sum(v.get("over_strict", 0) for v in got.values()),
                     "over_lenient": sum(v["over"] for v in got.values()),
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
          "every language). Format: type STRICT|lenient/total - strict is every token of two letters or more "
          "with no stripping, and it is the honest number" % cut)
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
        parts = "  ".join("%s %d|%d/%d" % (t, got.get(t, {}).get("over_strict", 0), got.get(t, {}).get("over", 0),
                                            got.get(t, {}).get("n", 0)) for t in TYPES)
        print("  %-9s total %3d/%3d  worst %.2f at %s  | %s" % (name, over, n, worst["worst"], worst["at"], parts))
    return 0


if __name__ == "__main__":
    sys.exit(main())


# THE DIRECTIONAL MEASURE (ruled 1 Jan 16:00, after Main's 15:57 finding). The fault is HIS SENTENCE SURVIVING IN
# HER COLUMN, so the measure is the fraction of his cell that reappears inside hers - not a symmetric dice, which
# rewards her for adding a clause: his five tokens shared out of a union of ten reads 0.40 while his sentence is
# still whole inside her cell. Tokens are the Arabic letters with every diacritic stripped INCLUDING THE KASRA
# (the feminine -i marker was surviving as its own token in common.words, so "انتظرتِ" and "انتظرت" compared as
# different words and the ending - the entire fault - disappeared from the comparison). A token counts from two
# letters, because in Arabic the construction words (من، إن، ما، ده، زي) are two letters and carry the sentence.
# His side needs at least three such tokens or the cell is not measured. Flag at 0.60.
COVER_MINLEN = 2
COVER_MINCOUNT = 3


_EN = re.compile(r"[a-z']+")


def cover_tokens(s, lang):
    """The one cut, in one place (Main, 16:00): Arabic letters with every diacritic stripped INCLUDING THE KASRA
    (common.words kept the feminine -i marker as its own token, so انتظرتِ and انتظرت compared as different words
    and the ending - the entire fault - vanished); English words lowercased. Tokens of two letters or more."""
    s = (s or "").lower()
    if lang in ("ar", "arz"):
        return _AR.findall(_MARKS.sub("", s))
    return _EN.findall(s)


FRAME_MIN = 5          # the same three-token opening in five or more cells of one section is that section's frame


def frame_openings(D, lang):
    """The section's own frame, by Main's ruling of 29 Dec 12:40: a life.work / life.love / life.pressure frame
    repeated across all 36 decans is the section's locative label by design and is not a fault. A register whose
    pressure cells all open "لما البيت يطلب كتير" is using the frame, not copying a sentence, and an opening test
    that fires on it would refuse every honest Egyptian register. Built from the file, never typed by hand."""
    seen = {}
    for sec, loc, hers, his in pairs(D, lang):
        for side in (hers, his):
            t = [x for x in cover_tokens(side, lang) if len(x) >= COVER_MINLEN][:COVER_MINCOUNT]
            if len(t) == COVER_MINCOUNT:
                key = (sec, tuple(t))
                seen[key] = seen.get(key, 0) + 1
    return {k for k, n in seen.items() if n >= FRAME_MIN}


OPEN_BLOCK = 4         # Main, 1 Jan 16:04: a three-token opening is a scene, a four-token opening is a sentence
OPEN_REPORT = 3        # ...and the three-token number is still reported, because the number that gets dropped is
                       # the one that was hiding something.


def opening_copy(hers, his, lang, frames=None, sec=None, n=OPEN_BLOCK):
    """His first three tokens, in order, at the start of hers - containment is blunt on short cells and this
    catches the shape directly. The section frame is excluded (see frame_openings)."""
    h = [t for t in cover_tokens(his, lang) if len(t) >= COVER_MINLEN]
    if len(h) < n:
        return False
    m = cover_tokens(hers, lang)
    if m[:n] != h[:n]:
        return False
    # the frame is excluded on its three-token opening whatever n is: a four-token run that opens on the section's
    # own frame is the frame plus one word, not a copied sentence (Main, 16:04: a three-token opening is a scene).
    if frames and sec is not None and (sec, tuple(h[:OPEN_REPORT])) in frames:
        return False
    return True


def his_coverage(hers, his, lang="ar"):
    h = [t for t in cover_tokens(his, lang) if len(t) >= COVER_MINLEN]
    if len(h) < COVER_MINCOUNT:
        return None
    m = cover_tokens(hers, lang)
    return sum((Counter(h) & Counter(m)).values()) / float(len(h))


def coverage(D, lang):
    """{loc: coverage} over the prose leaves of one file, names excluded."""
    out = {}
    for sec, loc, hers, his in pairs(D, lang):
        v = his_coverage(hers, his, lang)
        if v is not None:
            out["%s %s" % (sec, loc)] = v
    return out


def coverage_detail(D, lang):
    """{loc: (containment, opening)} for every measured cell of one file."""
    out = {}
    frames = frame_openings(D, lang)
    for sec, loc, hers, his in pairs(D, lang):
        v = his_coverage(hers, his, lang)
        if v is None:
            continue
        out["%s %s" % (sec, loc)] = (v, opening_copy(hers, his, lang, frames, sec, OPEN_BLOCK),
                                     opening_copy(hers, his, lang, frames, sec, OPEN_REPORT))
    return out
