# -*- coding: utf-8 -*-
"""stock - four-word runs the book repeats across decans, which is the book clearing its throat.

THE RULING (Main, 1 Jan 18:08): a shared SHAPE does not block - two bridges ending "came back years later" are two
events the world actually has - but a repeated PHRASE does, because it is the same words doing the same nothing
twice. "The room went quiet" in d2 and d34 is the example that named the class.

WHAT IS EXEMPT, and why: the life slots carry the section's own locative label ("At work you are", "Under pressure
you") by design - Main ruled that a life.work frame repeated across all thirty-six decans is not a fault, and
removing it would stop the cells reading as life cells. The remedy frames ("This week,", "Before the month ends")
are signposts and are supposed to look the same every time. Neither is a stock phrase in this sense.
"""
import collections
import qa_crossdecan
import qa_sheetact

EXEMPT_SLOTS = ("life.work", "life.love", "life.pressure")
# THE GENERIC WORDS (1 Jan 18:11). The first version of this row fired 22,745 times because a four-word run with two
# content words is mostly the sentence doing its job: "you know what the", "write down what you", "somebody will
# tell you". A stock phrase is an IMAGE - "the room went quiet", "in front of everybody" - so a run whose only
# content words are people and generic verbs is not one. This list is the filter that separates them, and it is
# tuned on one known case in each direction, which is why the row reports instead of blocking.
GENERIC = set("""somebody anybody nobody everybody person people man men woman women someone anyone everyone thing
things tell told say said know knew write wrote take took give gave put keep kept make made get got go went come came
do does did done think thought want wanted need needed look looked see saw seen hear heard find found leave left
start started stop stopped hold held bring brought let set turn turned move moved carry carried stay stayed
week month year years day days time times""".split())
FRAMES = ("this week", "before the month", "by the time the", "in the next")


def scan(files, min_decan=2, words=4, content=2):
    """[(run, [(decan, slot), ...]), ...] worst first."""
    seen = collections.defaultdict(set)
    for (lang, cyc), data in files.items():
        if lang != "en":
            continue
        for i, label, text in qa_sheetact.cells(data):
            slot = label.rsplit(".", 1)[0]
            if slot in EXEMPT_SLOTS:
                continue
            w = "".join(ch if (ch.isalnum() or ch == "'") else " " for ch in text.lower()).split()
            for n in range(len(w) - words + 1):
                run = w[n:n + words]
                if run[0] in ("this",) and run[1] in ("week",):
                    continue
                if " ".join(run).startswith(FRAMES):
                    continue
                core = [x for x in run if len(x) >= 4 and x not in qa_crossdecan._CONTENT_STOP]
                if len(core) < content:
                    continue
                if not [x for x in core if x not in GENERIC]:
                    continue
                seen[" ".join(run)].add((i, slot))
    out = [(run, sorted(where)) for run, where in seen.items() if len({w[0] for w in where}) >= min_decan]
    out.sort(key=lambda r: (-len({w[0] for w in r[1]}), r[0]))
    return out
