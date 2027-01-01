#!/usr/bin/env python3
"""qa_decannear - is each cell nearest to its own decan, out of all 36?

The check nobody was making. Every other instrument compares one cell with another cell: hers
against his (the copy measures), her cell against her own traits (the shape measure), one
register against another (parity). None of them asks whether the cell is the card the page
promised above it, and the page prints the decan's name over the card, so a register can pass
every one of them while carrying a different person's card.

The test: build an IDF-weighted cosine between each cell's her-column text and each of the 36
decans in the same language, and ask whether the cell's own decan is the nearest of the 36.
A register written from its decans puts its own decan first often. A register written from one
idea - the cycle's animal, or a single theme - does not.

Scores per register:
  first   cells of 36 whose own decan is the nearest of the 36
  rank    mean rank of the own decan (1 = nearest)

Calibration, 1 Jan 2027, against a hand read of the six anchors (decans 10, 22, 24, 28, 32,
33 - the race that is watched, making people bigger, the error before the whole thing, the
fight stopped in front of everyone, deciding who gets in, five years ahead):
  - all 30 cycles scoring 3 or below failed the anchors (0 or 1 of 6) - no false all-clear
  - 8 of the 11 clear-band cycles read passed 6 of 6; m17 (2), m26 (2) and m45 (1) did not
  - a register that paraphrases under-scores: m22 reads 2 in English and passes all six
So this is a SCREEN, not a verdict. It ranks the reading; the anchors certify. A register that
misses more than one anchor goes to a full 36-cell read before a lane touches it.

This is a REPORT. It exits 0 always and blocks nothing until Main has ruled on the boundary.

usage: python3 tools/qa_decannear.py [LANG ...]        (default: en ar arz)
       python3 tools/qa_decannear.py --worst 20
"""
import glob, json, math, os, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(HERE, "app", "content")

AR_STOP = set("""في من على إلى عن أن إن كان كانت الذي التي اللي ما لا هو هي هم مع هذا هذه ذلك تلك قد لقد
ثم أو و لكن حتى بين عند بعد قبل كل بعض غير سوى كيف لماذا متى أين انت انتي لك لها له به بها منه منها شيء شي
دون ولا وما وهو وهي كانوا الناس تكون تكونين يصير تصير أحد احدا يقول تقول تفعل يفعل حين لما""".split())
EN_STOP = set("""a an the and or but if so of to in on at for from with by as is are was were be been being you
your yours she her hers it its this that these those there here not no do does did doing have has had having will
would can could shall should may might must than then when while before after what who whom which how why all any
some one ones two three nobody somebody anyone everyone something anything nothing get gets got put puts go goes
went say says said tell tells told make makes made take takes took give gives gave keep keeps kept thing things
person people""".split())


def norm_ar(w):
    w = re.sub(r"[\u064b-\u0652\u0670\u0640]", "", w)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ؤ", "و"), ("ئ", "ي")):
        w = w.replace(a, b)
    for p in ("وال", "بال", "كال", "فال", "ال"):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ("ات", "ون", "ين", "ها", "هم", "هن", "كم", "نا", "ية", "ة", "ي", "ه"):
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    return w


def toks(s, arabic):
    s = re.sub(r"[^\u0621-\u064a a-z ]", " ", s if arabic else s.lower())
    out = []
    for w in s.split():
        if arabic:
            if w in AR_STOP:
                continue
            w = norm_ar(w)
            if len(w) < 3:
                continue
        else:
            if w in EN_STOP or len(w) < 3:
                continue
        out.append(w)
    return out


def cos(a, b, idf):
    if not a or not b:
        return 0.0
    num = sum(a[k] * b[k] * idf.get(k, 1) ** 2 for k in a if k in b)
    na = math.sqrt(sum((v * idf.get(k, 1)) ** 2 for k, v in a.items()))
    nb = math.sqrt(sum((v * idf.get(k, 1)) ** 2 for k, v in b.items()))
    return num / (na * nb) if na and nb else 0.0


def register(path, dec, arabic):
    D = json.load(open(path))
    dv = {}
    for i in range(36):
        d = dec[str(i)]
        dv[i] = Counter(toks(" ".join([d["title"]["f"], d["essence"]["f"]] + [t["f"] for t in d["traits"]]), arabic))
    df = Counter()
    for d in dv.values():
        for k in d:
            df[k] += 1
    idf = {k: math.log(36 / (1 + v)) for k, v in df.items()}
    first, ranks = 0, []
    for i in range(36):
        if str(i) not in D:
            continue
        det = D[str(i)].get("detail") or {}
        t = " ".join([D[str(i)]["name"]["f"], det.get("essence", {}).get("f", "")]
                     + [x["f"] for x in det.get("traits", [])])
        cv = Counter(toks(t, arabic))
        order = [j for s, j in sorted(((cos(cv, dv[j], idf), j) for j in range(36)), reverse=True)]
        r = order.index(i) + 1
        ranks.append(r)
        if r == 1:
            first += 1
    return first, (sum(ranks) / len(ranks) if ranks else 0)


def main():
    args = list(sys.argv[1:])
    worst = 0
    if "--worst" in args:
        i = args.index("--worst")
        worst = int(args[i + 1])
        del args[i:i + 2]
    langs = [a for a in args if not a.startswith("-")] or ["en", "ar", "arz"]
    for lang in langs:
        dec = json.load(open(os.path.join(CONTENT, f"{lang}_decans.json")))
        arabic = lang != "en"
        rows = []
        for p in sorted(glob.glob(os.path.join(CONTENT, f"{lang}_m[0-9][0-9].json"))):
            first, rank = register(p, dec, arabic)
            rows.append((first, rank, os.path.basename(p)))
        rows.sort()
        print(f"\n== {lang}: cells whose own decan is the nearest of 36, and the mean rank of the own decan")
        print(f"   {'register':12s} {'first':>6s}  {'mean rank':>9s}")
        for first, rank, name in (rows[:worst] if worst else rows):
            flag = "  <- suspect" if first <= 3 else ""
            print(f"   {name:12s} {first:3d}/36  {rank:9.1f}{flag}")


if __name__ == "__main__":
    main()
