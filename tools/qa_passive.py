#!/usr/bin/env python3
"""Measure passive load and reader-addressing in the English f column.

Usage: python3 tools/qa_passive.py en_m09 en_m18 ...
Slot set: 36 decans x 28 slots = 1,008 f lines (decan name, image, 11 traits,
7 chals, 3 boosts, life work/love/pressure, essence, step).
"addressed" = line contains you/your/yours/yourself.
"passive"   = first sentence has a be/get auxiliary + past participle
              (one adverb allowed between).
"""
import json, re, sys

IRR = set("""asked accepted seen told given taken made held kept known shown chosen left found
brought written heard understood wanted needed loved liked pushed pulled drawn driven paid sent
caught taught thought built lost won met set done said read let put cut hurt hit begun broken
spoken stolen worn torn born raised carried handled judged trusted blamed praised ignored invited
expected required allowed forced used tested watched noticed remembered forgotten overlooked
misunderstood rewarded punished protected abandoned betrayed challenged changed closed opened
corrected criticized decided defended delayed denied described designed dismissed doubted earned
edited elected encouraged enjoyed examined excused explained expressed fed felt filled fixed
followed forgiven formed framed freed governed granted greeted grown guided handed hated hidden
honored hoped hugged impressed included informed inspired introduced joined justified labeled led
lent limited listened loaded locked managed marked measured mentioned moved named obeyed observed
offered ordered organized passed perceived permitted picked placed planned played pleased
preferred prepared presented pressed prevented printed produced promised prompted proposed proven
provided questioned quoted reached realized received recognized recorded reduced refused rejected
related relaxed released relied reminded removed repaired replaced reported represented requested
rescued respected restored restrained returned revealed ridden rung saved selected served settled
shaken shared shifted shocked signed slowed smiled sold solved sorted sought spared spent spotted
spread stopped stored stretched struck studied submitted suffered suggested supplied supported
supposed surprised surrounded suspected sustained talked thanked threatened tolerated touched
tracked traded trained transferred transformed treated turned undertaken united unlocked upset
urged valued viewed visited voiced waited walked warned washed weighed welcomed wished withdrawn
withheld witnessed wondered worked worried wounded wrapped wronged yielded""".split())
PART = IRR | set(re.findall(r"[a-z]{4,}ed", " ".join(IRR)))
AUX = set("is are was were be been being gets get got".split())
ADV = set("not never always often sometimes rarely already still also usually hardly".split())
YOU = re.compile(r"\byou\b|\byour\b|\byours\b|\byourself\b", re.I)


def slots(o):
    out = []
    for k in sorted(o.keys(), key=int):
        d = o[k]
        out.append(d["name"]["f"])
        out.append(d["detail"]["image"]["f"])
        for key in ("traits", "chals", "boosts"):
            out += [e["f"] for e in d["detail"][key]]
        for key in ("work", "love", "pressure"):
            out.append(d["detail"]["life"][key]["f"])
        out.append(d["detail"]["essence"]["f"])
        out.append(d["detail"]["step"]["f"])
    return out


def passive(sent):
    w = [re.sub(r"[^a-z']", "", x.lower()) for x in sent.split()]
    for i, t in enumerate(w):
        if t in AUX:
            j = i + 1
            if j < len(w) and w[j] in ADV:
                j += 1
            if j < len(w) and w[j] in PART:
                return True
    return False


def first(s):
    return re.split(r"(?<=[.!?])\s+", s.strip())[0]


for name in sys.argv[1:]:
    o = json.load(open("app/content/%s.json" % name, encoding="utf-8"))
    L = [x for x in slots(o) if x.strip()]
    addr = [x for x in L if YOU.search(x)]
    P = [x for x in L if passive(first(x))]
    PA = [x for x in addr if passive(first(x))]
    print("%s: total=%d addressed=%d no_you=%d (%0.1f%%) | passive=%d (%0.1f%%) | passive&addressed=%d (%0.1f%% of addressed)"
          % (name, len(L), len(addr), len(L) - len(addr), 100.0 * (len(L) - len(addr)) / len(L),
             len(P), 100.0 * len(P) / len(L), len(PA), 100.0 * len(PA) / max(1, len(addr))))
