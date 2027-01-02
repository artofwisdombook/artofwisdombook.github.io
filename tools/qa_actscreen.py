# -*- coding: utf-8 -*-
"""qa_actscreen - the same act in two vocabularies, which no run measure can see.

THE FAULT (the reader, 2 Jan 2027). en_m59 31 traits[0]: her "You cancel a wrong invitation and tell
them why it is off" against his "You take back a thing you have already given." One shared word. Every
run measure in the corpus says clean, and a person reads it as one act twice.

  A RUN MEASURE ANSWERS "ARE THESE THE SAME WORDS". IT DOES NOT ANSWER "ARE THESE THE SAME ACT".
  A pair with one act in two vocabularies passes every instrument we own and reads as a mirror to a person.

WHAT THIS DOES, AND WHAT IT CANNOT DO. It does not decide. It ranks a reading list: for every pair of
cells in the same slot it asks whether the two leading verbs fall in one ACT FAMILY and whether the two
cells name the same OBJECT CLASS, and it prints the pairs whose words overlap least - because those are
where a semantic mirror hides (a long cell has to differ; a short one can say the same thing in eight
words).

IT IS PARTIAL AND IT SAYS SO. The two tables below are a hand-built start, not a lexicon: a pair whose
verbs are outside the table is invisible here, and the coverage line prints how much of the corpus the
tables actually reach. A screen that hid its coverage would be reporting confidence it has not earned.
Arabic and Egyptian need their own tables and have none yet, so this reads English only.

Usage:
  python3 tools/qa_actscreen.py                # ranked reading list, worst first
  python3 tools/qa_actscreen.py --min 3        # only pairs with a family and an object match
"""
import argparse, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qa_mirror

CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")
W = re.compile(r"[a-z']+")

# The act families: verb -> family. One act, several vocabularies, is exactly the fault.
VERB_FAMILY = {}
for fam, verbs in {
    "retract": "cancel cancels call withdraw withdraws retract retracts undo undoes pull pulls take takes untake",
    "refuse": "refuse refuses decline declines turn turns say says",
    "repair": "fix fixes repair repairs finish finishes restore restores rebuild rebuilds",
    "absorb": "absorb absorbs carry carries hold holds take takes keep keeps",
    "speak": "tell tells say says name names ask asks mention mentions",
    "track": "count counts check checks track tracks measure measures audit audits",
    "give": "give gives hand hands offer offers send sends",
    "wait": "wait waits sit sits stay stays",
    "guard": "guard guards lock locks close closes keep keeps",
    "carry_the_cost": "pay pays spend spends cost costs lose loses",
}.items():
    for v in verbs.split():
        VERB_FAMILY.setdefault(v, set()).add(fam)

# The object classes: a keyword in the cell -> the class of thing it is about.
OBJECT_CLASS = {}
for cls, words in {
    "GIVING": "invitation invitations invite gift present thing given gave",
    "MONEY": "money price bill cost fee fees pay paid",
    "TIME": "year years month months week weeks day days hour hours",
    "DOCUMENT": "document paper line signature sign signed page contract",
    "ROOM": "room rooms audience crowd people guests",
    "WORK": "work job shift desk office plan project",
    "TRUTH": "mistake truth lie apology wrong error",
    "SILENCE": "silence quiet pause",
    "HOME": "house home door key lock",
    "BODY": "sleep rest tiredness exhaustion health",
}.items():
    for w in words.split():
        OBJECT_CLASS.setdefault(w, set()).add(cls)

# THE SECTION FRAME IS NOT AN ACT. A boosts cell opens "This week," / "By Sunday," / "Today," and those
# words are the template, not what the person does: they made "take somebody with you" and "carry one piece
# of news out" look like one act because both said "week". The frame is stripped before anything is compared
# (the same ruling qa_mirror makes for a section's opening frame, Main 29 Dec 12:40).
FRAME = re.compile(r"^\s*(?:once\s+)?(?:this\s+(?:week|month|year)|by\s+(?:sunday|monday|tuesday|wednesday|"
                   r"thursday|friday|saturday)|today|tonight|this\s+week)\s*,?\s*", re.I)


def unframe(text):
    out = (text or "").strip()
    while True:
        nxt = FRAME.sub("", out, count=1)
        if nxt == out:
            return out
        out = nxt


SLOTS_LIFE = ("work", "love", "pressure")
LIST_SECTIONS = ("traits", "chals", "boosts")


def lead_verb(text):
    """The first verb-ish word of the cell, after the pronoun and the auxiliaries."""
    ws = [w for w in W.findall((text or "").lower())]
    for i, w in enumerate(ws):
        if w in ("you", "she", "he", "they", "it", "a", "an", "the", "will", "would", "can", "could",
                 "do", "does", "did", "have", "has", "had", "not", "never", "be", "is", "are", "was"):
            continue
        return w
    return ""


def families(text):
    out = set()
    for w in W.findall(unframe(text).lower()):
        out |= VERB_FAMILY.get(w, set())
    return out


def classes(text):
    out = set()
    for w in W.findall(unframe(text).lower()):
        out |= OBJECT_CLASS.get(w, set())
    return out


def pairs(D):
    for dk, v in D.items():
        det = (v or {}).get("detail") or {}
        for sec in LIST_SECTIONS:
            for i, it in enumerate(det.get(sec) or []):
                if isinstance(it, dict) and it.get("f") and it.get("m"):
                    yield dk, "%s[%d]" % (sec, i), it["f"], it["m"]
        life = det.get("life") or {}
        for sec in SLOTS_LIFE:
            got = life.get(sec)
            if isinstance(got, dict) and got.get("f") and got.get("m"):
                yield dk, "life." + sec, got["f"], got["m"]


# KNOWN CELLS, so the screen is tested before it is believed (Main, 2 Jan 2027: an instrument that reports a
# fault where the text is right costs more than one that reports nothing). Each case is a pair and whether it
# is one act twice. A screen that fails either direction is not ready to run on the corpus.
SELF_TEST = [
    ("You cancel a wrong invitation and tell them why it is off.",
     "You take back a thing you have already given.", True, "one act, two vocabularies, one shared word"),
    ("A shortcut will cost you the evening.",
     "A short cut will cost you a day.", True, "one act, spelling apart"),
    ("The radio stays off in your quiet.",
     "The silence stays unfilled.", True, "one act"),
    ("You cancel a wrong invitation and tell them why it is off.",
     "You would rather carry the cost than the delay.", False, "two acts, nothing shared"),
    ("This week, take somebody with you through it.",
     "This week, carry one piece of news out.", False, "two acts under one template"),
    ("You count the days since you were seen.",
     "The room enjoys you and does not count you.", False, "two acts that share a verb"),
]


def self_test():
    bad = 0
    print("control: known cells, both directions - a screen that fails either is not ready for the corpus")
    for hers, his, want, why in SELF_TEST:
        fh, fs = families(hers), families(his)
        same_fam = fh & fs
        same_cls = classes(hers) & classes(his)
        got = bool(same_fam and same_cls)
        ok = (got == want)
        bad += 0 if ok else 1
        print("  %-4s %-58s got %-5s want %-5s  %s" % ("PASS" if ok else "FAIL", why, got, want,
                                                       ",".join(sorted(same_fam)) + " | " + ",".join(sorted(same_cls))))
    print("  %d of %d control case(s) behaved" % (len(SELF_TEST) - bad, len(SELF_TEST)))
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min", type=int, default=2, help="only pairs scoring at least this")
    ap.add_argument("--maxwords", type=int, default=22, help="short cells only; a long cell has to differ")
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--file", help="only this register, e.g. en_m00")
    ap.add_argument("--boosts", action="store_true",
                    help="include the boosts section; off by default because its weekly template ('By Sunday ...') "
                         "reads as a shared act when only the template is shared (Main, 2 Jan 2027)")
    ap.add_argument("--self-test", action="store_true", help="run the known-good and known-bad control pairs")
    ap.add_argument("--clean-decans", action="store_true",
                    help="only decans whose every pair already passes the run measure (run <= 2) - "
                         "that is where a semantic mirror hides unnoticed")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    rows, seen_verbs, seen_cells = [], 0, 0
    paths = sorted(glob.glob(os.path.join(CONTENT, "en_m[0-9][0-9].json")))
    if a.file:
        paths = [p for p in paths if os.path.basename(p)[:-5] == a.file]
    for p in paths:
        name = os.path.basename(p)[:-5]
        D = json.load(open(p, encoding="utf-8"))
        clean = set()
        if a.clean_decans:
            worst = {}
            for dk, slot, hers, his in pairs(D):
                worst[dk] = max(worst.get(dk, 0), qa_mirror.shared(hers, his, 1)[0])
            clean = {dk for dk, w in worst.items() if w <= 2}
        for dk, slot, hers, his in pairs(D):
            if a.clean_decans and dk not in clean:
                continue
            if slot.startswith("boosts") and not a.boosts:
                continue
            seen_cells += 1
            lv_h, lv_s = lead_verb(hers), lead_verb(his)
            if lv_h in VERB_FAMILY or lv_s in VERB_FAMILY:
                seen_verbs += 1
            run = qa_mirror.shared(hers, his, 1)[0]
            if run > 2:
                continue
            if len(W.findall(hers)) > a.maxwords or len(W.findall(his)) > a.maxwords:
                continue
            fh, fs = families(hers), families(his)
            same_fam = fh & fs
            same_cls = classes(hers) & classes(his)
            score = (2 if same_fam else 0) + (1 if same_cls else 0)
            if score < a.min:
                continue
            rows.append((score, run, name, dk, slot, sorted(same_fam), sorted(same_cls), hers, his))
    rows.sort(key=lambda r: (-r[0], r[1], r[2]))
    print("act screen - a READING LIST, never a gate, and it does not decide")
    print("coverage: %d pair(s) of cells; %d of them have a leading verb the family table knows (%.0f%%); "
          "the object table reaches a smaller share" % (seen_cells, seen_verbs, 100.0 * seen_verbs / max(1, seen_cells)))
    print("filter: shared content-word run <= 2 (the run measure says clean) and both cells <= %d words" % a.maxwords)
    print("a pair here is a question: read the two and say out loud what he does and what she does")
    print("")
    print("%-5s %-4s %-9s %-4s %-12s %-22s %-14s" % ("score", "run", "file", "dec", "slot", "shared act family", "shared object"))
    for score, run, name, dk, slot, fam, cls, hers, his in rows[:a.limit]:
        mark = " (template)" if slot.startswith("boosts") else ""
        print("%-5d %-4d %-9s %-4s %-12s %-22s %-14s%s" % (score, run, name, dk, slot, ",".join(fam)[:22], ",".join(cls)[:14], mark))
        print("      HER: %s" % hers[:110])
        print("      HIS: %s" % his[:110])
    print("")
    print("TOTAL %d pair(s) at score %d or above" % (len(rows), a.min))
    return 0


if __name__ == "__main__":
    sys.exit(main())
