"""Assemble and validate the app content, then set the service-worker version.

usage: build.py [--version aow-app-vNNN]

Reads app/content/*.json, validates structure, writes out/content/*.json and,
when --version is given, writes that version into app/sw.js. Prints "build ok"
or "build stopped: <reason>" and exits non-zero on a stop.
"""
import argparse
import collections
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

import common
import qa_join
import qa_decanframe
import qa_pressure
import glob
import qa_leafdice
import qa_lifeact
import qa_wholedup
import qa_skel
import qa_text
import sentdup
import qa_essdup
import qa_femform
import qa_armirror
import qa_usecopy
import qa_acts
import qa_actfam
import qa_lifeprint
import qa_lifetrait
import qa_partner

OUT = os.path.join(common.ROOT, "out", "content")
# the work target: no single 3-word frame should open more than nine decans
# of a section in a finished year. Reported, not enforced - a year in the queue
# is above it and still ships.
FRAME_TARGET = 9

# OPENERS - the check a reader can see, and why the old one is gone.
#
# Retired 29 Dec 2026: the 3-word cross-decan regression check. It measured how
# many decans of one section opened on the same three words and blocked any file
# that raised its own count against tools/skel_baseline.json. A reader never sees
# 36 decans of one section; they see one card. Measured over 43 years of the
# corpus, the size of that cross-decan family does not track how the year reads:
#   2005 opens his traits on one three-word frame in 31 of 36 decans;
#   1998 reads 18 of 20 and carries a 24-decan family;
#   1971 reads 20 of 20 and carries 10.
# The largest family in the corpus belongs to one of the best reads in it. Main's
# ruling of 29 Dec 12:08: a cross-decan opener family is the house voice. The
# fault is the same opener repeated inside one card, which is what a reader does
# see, so the gate measures that instead:
#   * within a card, no more than 3 of 11 trait lines and 2 of 7 challenge lines
#     may open on the same three words (OPEN_CARD_CAP);
#   * absolute floor, traits, chals and boosts, both columns: a column in which
#     every decan opens on the same three words is a template, not a year.
#     NOT the three life sections (Main, 29 Dec 12:40): the frame that opens a
#     life cell - "with those close to you", "when the pressure rises" - is the
#     section's own locative label, and the sentence after it is different in
#     every decan. That is the same thing the English does with "In love you" in
#     30 of 36, and the Arabic applies the frame in all 36, so a floor written as
#     "every decan" was catching consistency rather than a template. The real
#     test for a life section is whether what follows the frame varies, which the
#     near-crossyear check and the within-card ceiling already measure.
# Cards already above the cap in shipped years are listed in
# tools/opener_grandfather.json at their recorded count: they may stay, they may
# not grow, and no new card may join them. The copy detectors are untouched by
# any of this and still block: pairs, act repeats, crossyear exact and near,
# identical pairs and the column-split ratio.
# REGISTER - is a trait line said TO the reader, or said about somebody?
#
# Two counters disagreed on 1969 (verifier 12.9, builder 8.1) and on 1971 her traits (50.0 against
# 15.7), and the difference is the slot set, not the lines: traits only is 7.6 on 1969 where the
# builder read 8.1, and all detail is 21.7 because 108 of the 756 lines are boosts and most boosts
# are imperatives - "By Sunday, take the key off the ring" carries no "you" and is still addressed.
# So the gate counts the stricter thing: the share of TRAIT lines, per column, that carry no second
# person and do not open on a verb. A line like "The slate at the corner shop is settled in full
# every Friday" is a scene said about somebody; a reader hears it as the year talking past them.
# Cap 20%. Corpus: 1971 her column 48.7 and 1995 her column 41.9, both ordered fixed on 29 Dec and
# recorded in tools/register_baseline.json until they land; everything else is 19.4 or under.
REGISTER_CAP = 20.0

# Sections that put one line on a card, so the cross-decan opener cap does not apply to them (30 Dec).
ONE_LINE_SECTIONS = ("life", "essence", "step")

# a decan title at or above this is her title copying his (Main, 30 Dec 20:56)
TITLE_DICE = 0.80


def qa_cell_words(text, lang):
    toks = common.words_ar(text) if lang in ("ar", "arz") else common.words(text)
    return collections.Counter(t for t in toks if len(t) > 2)

# DIST - his and her column saying the same thing with one word swapped.
#
# Two standards, and they are not the same thing: the GATE blocks a life cell whose two columns are
# one word apart (distance 1) and reports distance 2; a REBUILT year is held to 0 at distance 3 or
# less as its delivery standard. The gate protects what is already live and does not stop a deploy
# over a two-word variance; the standard governs what is written next. A year that passes the gate
# at 2 is shippable but not finished.
# Scale, measured on the 44 served years: distance-1 pairs exist in 7 files (21 pairs, worst en_m22
# and en_m59 at 5); distance-2 pairs are 37 across 15 files. Distance 1 is a synonym swap on one
# word - "Know what you owe" against "Name what you owe" - and is a certain fault.
DIST_BLOCK = 1
DIST_REPORT = 2
REGISTER_BASELINE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                      "register_baseline.json")
_VERB_OPEN = re.compile(r"^(?:[A-Z][a-z']+\s+)?(?:take|give|ask|say|tell|put|keep|walk|ring|write|call|book|"
                        r"pay|check|count|hold|leave|let|make|show|stand|sit|stop|start|watch|name|pick|set|"
                        r"send|bring|carry|open|close|shut|sign|read|listen|wait|work|go|do|use|move|hand|"
                        r"label|sort|fix|note|answer|decide|choose|find|look|turn|lock|weigh|load|mix)\b", re.I)
_YOU_ANY = re.compile(r"\b(you|your|yours|yourself)\b", re.I)


def _lev(a, b):
    A = [w for w in re.findall(r"[a-z']+", (a or "").lower())]
    B = [w for w in re.findall(r"[a-z']+", (b or "").lower())]
    prev = list(range(len(B) + 1))
    for i, wa in enumerate(A, 1):
        cur = [i]
        for j, wb in enumerate(B, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (wa != wb)))
        prev = cur
    return prev[-1]


def life_pair_distance(dec, sec):
    """Word-level edit distance between his and her life cell, or None when one is missing."""
    det = dec.get("detail") or {}
    v = (det.get("life") or {}).get(sec.split(".")[1])
    a = v.get("m") if isinstance(v, dict) else None
    b = v.get("f") if isinstance(v, dict) else None
    if not isinstance(a, str) or not isinstance(b, str):
        return None
    return _lev(a, b)


def load_dist_baseline():
    try:
        with open(REGISTER_BASELINE_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}
    cards = data.get("dist") if isinstance(data, dict) else None
    return cards if isinstance(cards, dict) else {}


def register_share(dec, g):
    """Share of a decan's trait lines with no second person and no verb opening, as a percentage."""
    lines = []
    det = dec.get("detail") or {}
    for i, it in enumerate(det.get("traits") or []):
        if isinstance(it, dict):
            t = it.get(g)
            if isinstance(t, str) and t.strip():
                lines.append((i, t))
    return lines


SENTDUP_BASELINE_PATH = os.path.join(common.ROOT, "tools", "sentdup_baseline.json")
ESDDUP_BASELINE_PATH = os.path.join(common.ROOT, "tools", "essdup_baseline.json")
ARMIRROR_BASELINE_PATH = os.path.join(common.ROOT, "tools", "armirror_baseline.json")


def _walk_pairs(obj, path=""):
    """Every m/f pair anywhere under a decan's detail, with the path that names it. Written as a walk
    rather than a list of section names because the fault lives in the sections nobody lists."""
    if isinstance(obj, dict):
        if isinstance(obj.get("m"), str) and isinstance(obj.get("f"), str):
            yield path, obj["m"], obj["f"]
        else:
            for k, v in obj.items():
                yield from _walk_pairs(v, "%s.%s" % (path, k) if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_pairs(v, "%s[%d]" % (path, i))


def load_identical_baseline():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "identical_baseline.json")
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


_AR_LETTER = re.compile(r"[\u0621-\u064A]")
_STOP_END = (".", "!", "?", "\u061F", "\u06D4", "\u2026")


def truncation(lang, text):
    """A cell that was clipped in transit. Every other check we own reads words and so cannot see it: a
    sentence cut in half still tokenises, still counts, and still passes every measure. This reads the
    SHAPE of the string - a complete cell ends on sentence punctuation and begins on a capital in
    English or on a letter in Arabic. Found by this test on 30 Dec: two of 1965's d0 bridges arrived as
    'rom nowhere' and 'The weeks are not in'. Runs over every cell and the bridge, not only the lists."""
    s = (text or "").strip().rstrip("\u201d\u2019\u00bb)]'\"")
    if not s:
        return "empty cell"
    if not s.endswith(_STOP_END):
        return "cell does not end on sentence punctuation %r" % s[-40:]
    if lang == "en":
        if not s[0].isupper():
            return "cell begins mid-word or mid-sentence %r" % s[:40]
    elif not _AR_LETTER.match(s[0]):
        return "cell does not begin on an Arabic letter %r" % s[:40]
    return None


def load_sentdup_baseline():
    try:
        with open(SENTDUP_BASELINE_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def load_essdup_baseline():
    try:
        with open(ESDDUP_BASELINE_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def load_armirror_baseline():
    try:
        with open(ARMIRROR_BASELINE_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def load_register_baseline():
    try:
        with open(REGISTER_BASELINE_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}
    cards = data.get("files") if isinstance(data, dict) else None
    return cards if isinstance(cards, dict) else {}


OPEN_CARD_CAP = {"traits": 3, "chals": 2}
FLOOR_SECTIONS = ("traits", "chals", "boosts")
GRANDFATHER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "opener_grandfather.json")


def file_sha(lang, cycle):
    """The sha256 of the file on disk, so an exemption dies with the file that earned it."""
    try:
        with open(common.content_path(lang, cycle), "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return ""


# A REMEDY NEEDS A FIXED FRAME AND THE FRAME IS NOT A TIC (Main, 1 Jan 19:56, and 17:48 before it). Every one of
# en_m42's 36 male boosts opens "Before the month ends," and 34 of hers "By the end of the month" - that is the
# signpost that tells a reader this is an instruction for this week rather than another description of themselves,
# and stripping it would make every boost read as a statement. So for BOOSTS the opener is measured from the first
# word AFTER the frame: "Before the month ends," + 36 different acts is correct, "Before the month ends," + the same
# construction 36 times is the fault. The CHALS floor is the opposite case and stays absolute: "You will be" opening
# a challenge carries nothing - it is the book clearing its throat, not a signpost. Two floors that look identical
# in the report and are opposites in meaning.
REMEDY_FRAME = re.compile(r"^(?:this week|before the month(?: ends| turns| is)?|by the end of(?: the)? month|"
                          r"by the end of|by sunday|before the next)\b[\s,:;]*", re.I)


def opener(line, n=3):
    """The first n words of a line, punctuation and diacritics stripped, or ''."""
    words = [w for w in qa_skel.STRIP.sub(" ", qa_skel.AR_DIAC.sub("", line)).split() if w]
    return " ".join(words[:n]) if len(words) >= n else ""


def card_lines(dec, section, g):
    """One card's lines for one column. A slot the file does not carry is skipped."""
    try:
        return [x for x in qa_skel.SECTIONS[section](dec, g) if x]
    except (KeyError, TypeError):
        return []


def worst_opener(lines, n=3, frame=False):
    counts = collections.Counter()
    for line in lines:
        op = opener(REMEDY_FRAME.sub("", line.strip()) if frame else line, n)
        if op:
            counts[op] += 1
    if not counts:
        return "", 0
    run = max(counts, key=lambda k: (counts[k], k))
    return run, counts[run]


def load_grandfather():
    """Two maps from tools/opener_grandfather.json: cards over the within-card cap and
    columns that open every decan on one frame, both in years shipped before 29 Dec
    2026. A listed entry may stay at its recorded count and may not grow."""
    try:
        with open(GRANDFATHER_PATH, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}, {}
    cards = data.get("cards") if isinstance(data, dict) else None
    return (cards if isinstance(cards, dict) else {}, {})


# A passive whose agent is the reader ("gets doubted by you", "will be missed by you")
# is the shape that makes English read as a translation. Hard failure in the English files.
_BY_PART = (r"(?:[a-z]{3,}ed|[a-z]{3,}en|[a-z]{3,}wn|built|sent|kept|held|told|made|done|said|"
            r"seen|shown|taken|given|written|known|left|brought|found|put|cut|set|read|heard|"
            r"felt|meant|paid|laid|led|met|won|lost|sold|stood|understood|broken|spoken|chosen|"
            r"frozen|driven|eaten|fallen|forgotten|gotten|hidden|risen|shaken|stolen|sworn|torn|"
            r"worn|beaten|bitten|blown|drawn|flown|grown|thrown|gone)")
BY_YOU = re.compile(
    r"\b(?:is|are|was|were|be|been|being|am|get|gets|getting|got|gotten)\s+"
    r"(?:not\s+)?(?:[\w']+ly\s+)?" + _BY_PART + r"(?:\s+(?:out|up|off|down|away|back|in|over|through|on|round|about))?\s+by\s+you\b", re.I)


def write_base(files, base):
    """Record every file's 3-word maxima per section per column as the new reference."""
    for (lang, cycle), data in sorted(files.items()):
        if len(data) < 2:
            continue
        entry = {}
        for g in qa_skel.COLUMNS:
            for k, v in qa_skel.measure(data, 3, g).items():
                entry["%s.%s" % (k, g)] = v["count"]
        base["%s_m%02d" % (lang, cycle)] = entry
    qa_skel.save_base(base)
    return len(base)


def stop(reason):
    print("build stopped: " + reason)
    sys.exit(1)


# A line is read as a sentence, not as a number. No doubled period, no space
# before a period, no double space, no stray leading or trailing space. This is
# cheap, it is absolute, and it catches the class of error that no frame count,
# no pair ratio and no regression check can see.
_PUNCT_BAD = ("..", " .")

# A stop can go missing without leaving a mark: a word, a space, then a word
# that can only be the start of a sentence. A run count cannot see it and a
# doubled-period check cannot see it, so it is checked directly. The starter
# list keeps it tight, and the proper nouns keep a name from tripping it.
_SENT_STARTERS = set("""
After Then When While Before Once Until Since Now Later Still Even But And So If Because Though Although
You Your He She They It We I The A An This That These Those There Here No Not Some Most Many Few All Every Each
At In On For From With Without To Of By As What Who Why How Where Which Whose People Nobody Someone Anyone Everyone
Do Does Did Is Are Was Were Have Has Had Can Could Would Will Should Must May Might Let Keep Say Ask Take Give Hold
Put Set Make Look Listen Notice Watch Remember Write Call Tell Show Bring Leave Stay Sit Stand Walk Talk Speak Read
Think Feel Know See Hear Find Try Go Come Back Out Up Down Over Under Again Also Only Just Very Too More Less
One Two Three Four Five Six Seven Eight Nine Ten First Second Last Next Another Other Same Both Either Neither
Yes Oh Well Good Bad Better Best Hard Soft Slow Fast Long Short Old New Small Big Right Wrong True False
Nothing Everything Something Anything""".split())

_PROPER_NOUNS = set("""
God Jesus Mary Joseph Moses Abraham Noah David Solomon Jonah Job Adam Eve Quran Bible Gospel Ramadan Eid
Egypt Egyptian Egyptians Cairo Nile Alexandria Giza Luxor Aswan Sudan Arab Arabic English America Europe Israel
Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February March April May June July August
September October November December""".split())

_MISSING_STOP = re.compile(r"([A-Za-z0-9']+)\s+([A-Z][a-z']+)")

# A life slot is read as an instruction, not only as a sentence. Its last
# sentence has to ask something: an act opens on a verb, not on a subject, an
# article or a pronoun. A leading adverbial ("Each month, ...", "Before you
# speak, ...") is skipped, so the clause after the comma is what gets judged.
# A line that only describes passes every count in this file and tells the
# reader nothing to do, so it is checked directly.
_ACT_NON = set("""
you the a an it they he she people some there this that those these everyone nobody no not one his her their your
my we i anyone someone nothing everything everybody anybody somebody neither either both all most many few
""".split())

_ACT_LEAD = set("""
each every before after when if once while until since then now later still even and but so because though although
at in on for with without by from to of as only just first last next again also too
""".split())


def _has_act(text):
    parts = [p for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]
    sentence = parts[-1] if parts else ""
    words = sentence.split()
    if not words:
        return True
    first = words[0].lower().strip(".,")
    if first in _ACT_LEAD and "," in sentence:
        rest = sentence.split(",", 1)[1].strip().split()
        if rest:
            first = rest[0].lower().strip(".,")
    return first not in _ACT_NON


def check_imperative(block, where):
    """English only: every life slot must end on an act."""
    problems = []
    life = (block.get("detail") or {}).get("life") or {}
    for field in ("work", "love", "pressure"):
        v = life.get(field) or {}
        for g in ("m", "f"):
            text = v.get(g)
            if not isinstance(text, str) or not text.strip():
                continue
            if not _has_act(text):
                last = [p for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p][-1]
                problems.append("%s detail.life.%s.%s: last sentence is not an act %r"
                                % (where, field, g, last[:90]))
    return problems


def check_punctuation(node, where):
    problems = []

    def walk(obj, path):
        if isinstance(obj, str):
            for bad in _PUNCT_BAD:
                if bad in obj:
                    problems.append("%s %s: %r" % (where, path, obj[:90]))
                    return
            if "  " in obj or obj != obj.strip():
                problems.append("%s %s: stray whitespace %r" % (where, path, obj[:90]))
            if path.endswith((".name.m", ".name.f")):
                return  # a decan title is not a sentence
            for m in _MISSING_STOP.finditer(obj):
                a, b = m.group(1), m.group(2)
                if a[-1] in ".,;:!?\"')-" or (len(a) == 1 and a.isupper()):
                    continue
                if b in _PROPER_NOUNS or b not in _SENT_STARTERS:
                    continue
                problems.append("%s %s: missing stop before %r in %r"
                                % (where, path, b, obj[max(0, m.start() - 30):m.end() + 30]))
                return
        elif isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, "%s.%s" % (path, k))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, "%s[%d]" % (path, i))

    walk(node, "")
    return problems


def check_block(block, where, lang=None):
    problems = check_punctuation(block, where)
    # The per-cell act rule that stood here until 1 Jan 00:36 is replaced by the ratio rule below
    # (tools/qa_acts.py): one cell ending on an observation is now design, a slot that is nothing but
    # observations or nothing but advice is the fault.
    for field in ("name", "bridge"):
        v = block.get(field)
        if not isinstance(v, dict) or not isinstance(v.get("m"), (str, list)) or not isinstance(v.get("f"), (str, list)):
            problems.append("%s: %s needs m and f" % (where, field))
    d = block.get("detail")
    if not isinstance(d, dict):
        problems.append("%s: detail missing" % where)
        return problems
    for field in common.DETAIL_FIELDS:
        if field not in d:
            problems.append("%s: detail.%s missing" % (where, field))
    # detail.image is NOT a rendered field (Main, 1 Jan 14:28): the spec's slots table has no image row,
    # index.html carries no detail.image reference (its only "image" is a CSS background-image), and nothing
    # emits class="image". Checking it was gating dead data, so it is dropped here. essence and step stay -
    # both render and both are read by other checks.
    for field in ("essence", "step"):
        v = d.get(field) or {}
        if not isinstance(v, dict) or not v.get("m") or not v.get("f"):
            problems.append("%s: detail.%s needs m and f" % (where, field))
    for field, want in (("traits", 11), ("chals", 7), ("boosts", 3)):
        items = d.get(field)
        if not isinstance(items, list) or len(items) != want:
            problems.append("%s: detail.%s has %s items, want %d" % (
                where, field, len(items) if isinstance(items, list) else "no", want))
            continue
        for i, item in enumerate(items):
            if isinstance(item, str):
                continue  # legacy shape, rendered as-is
            if not item.get("m") or not item.get("f"):
                problems.append("%s: detail.%s[%d] needs m and f" % (where, field, i))
    life = d.get("life") or {}
    for field in ("work", "love", "pressure"):
        v = life.get(field) or {}
        if not v.get("m") or not v.get("f"):
            problems.append("%s: detail.life.%s needs m and f" % (where, field))
    for field in ("themes", "chalThemes"):
        groups = d.get(field) or []
        if len(groups) != 3:
            problems.append("%s: detail.%s has %d groups, want 3" % (where, field, len(groups)))
        for i, grp in enumerate(groups):
            nm = grp.get("name") or {}
            if not nm.get("m") or not nm.get("f"):
                problems.append("%s: detail.%s[%d].name needs m and f" % (where, field, i))
            if not grp.get("items"):
                problems.append("%s: detail.%s[%d].items empty" % (where, field, i))
    return problems


DELIVERED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "delivered_shas.json")


def guard_delivered():
    """A lane hands over a file and states its sha; the deploy pushes that byte-exact file or stops.

    Added 30 Dec after 1970's MSA shipped from a copy that predated the lane's last send: the tree
    file was never updated after the delivery, and nothing compared the tree to what arrived. The
    sha recorded here is the literal one from the delivery message, never a re-derivation - a
    re-derived sha would agree with whatever is in the tree and the guard would pass on the fault.
    """
    if not os.path.exists(DELIVERED):
        return
    want = common.load(DELIVERED)
    bad = []
    for name, sha in want.items():
        path = os.path.join(common.CONTENT, name)
        if not os.path.exists(path):
            bad.append("%s: recorded as delivered, not in the tree" % name)
            continue
        with open(path, "rb") as fh:
            have = hashlib.sha256(fh.read()).hexdigest()
        if have != sha:
            bad.append("%s: tree %s != delivered %s" % (name, have[:12], sha[:12]))
    if bad:
        for b in bad:
            print("  delivered: " + b)
        # A WARNING, NOT A STOP (Main, 30 Dec 23:58). This comparison was in the wrong place: it asks whether
        # the tree matches what a lane delivered, which forbids the only work the fix queue does - repairing a
        # file that is already live - and it made a lane gate a tree it was not going to ship and then restore
        # its edit, which is a pass on the wrong tree. What must hold is that the bytes pushed are the bytes
        # gated, and that check lives at the ship step (tools/ship.py). Here it only names the drift.
        print("  delivered sha differs: the tree has been edited since delivery - the ship step records what "
              "actually ships")


# THE ARABIC TITLE, FOLDED. The fold and the comparison live in tools/titlefold.py, one instrument
# shared with the lanes: build.py imports it and does not keep a copy. See that file for the fault, the
# ruling and the measurement that chose this fold over mine (499 cells against 966).
import titlefold

ar_title_fold = titlefold.fold
ar_title_words = titlefold.words
ar_title_copy = titlefold.copy


TITLE_BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "title_baseline.json")


_ESS_KEEP_OUT = {"ذلك", "كذلك", "كذا", "ك", "اليك", "إليك", "لكن", "كل", "الك", "بك", "بذلك"}


def load_hold_baseline():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hold_baseline.json")
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def held_on_bytes(lang, cycle):
    """A hold suppresses a check only while the file still hashes to the sha it was recorded against.

    Main's ruling, 2 Jan 06:12: every hold is keyed to bytes. Two rows read the hold map BY NAME, so a
    hold kept suppressing long after the bytes it described were gone - en_m42's entry hid a real fault
    (her d33 life.work cell at 0.63 against her own trait) that surfaced the moment the entry came out.
    The same rule as the certification and the rest of the hold machinery: an exemption is earned on
    bytes and dies with them.
    """
    ent = (load_hold_baseline() or {}).get("%s_m%02d" % (lang, cycle))
    if not isinstance(ent, dict):
        return False
    sha = ent.get("sha")
    return bool(sha) and sha == file_sha(lang, cycle)


def load_title_baseline():
    try:
        return common.load(TITLE_BASE)
    except (OSError, json.JSONDecodeError):
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version")
    ap.add_argument("--save-base", action="store_true",
                    help="rewrite tools/skel_baseline.json from the current tree; "
                         "run only when the reference is deliberately re-derived")
    args = ap.parse_args()
    # FIRST LINE OF THE GATE: the commit every number below was measured at (Main, 1 Jan 16:41).
    try:
        _head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=common.ROOT,
                               capture_output=True, text=True, timeout=15).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        _head = "unknown"
    print("EVERY NUMBER BELOW WAS MEASURED AT HEAD %s - quote the commit with the count, or the next reader "
          "compares two numbers from two trees" % _head)
    guard_delivered()

    problems = []
    files = {}
    # WHAT THIS TREE CHANGES, measured against the LAST SHIP and not against HEAD: patches arrive as commits,
    # so "diff HEAD" reads zero on a tree full of new cards, and the touched-card rule and the rewritten-card
    # ratchet both went quiet that way once. The last commit that touched app/sw.js is the last ship, because
    # every ship bumps the version constant there.
    try:
        _since = subprocess.run(["git", "log", "-1", "--format=%H", "--", "app/sw.js"], cwd=common.ROOT,
                                capture_output=True, text=True, timeout=15).stdout.strip() or "HEAD"
    except (OSError, subprocess.SubprocessError):
        _since = "HEAD"
    # A cycle may exist in one register before the others (1967 is English only): a missing file is a
    # problem only when complete.json claims that register is served. Everything else is a year the app
    # does not offer yet, and the reconciliation guard below reports the disagreement either way.
    try:
        _served = common.load(os.path.join(common.CONTENT, "complete.json"))
        _served_pairs = set((l, int(c)) for l, cs in _served.items() for c in cs)
    except (OSError, json.JSONDecodeError):
        _served_pairs = set()
    for lang in common.LANGS:
        for cycle in common.CYCLES:
            path = common.content_path(lang, cycle)
            if not os.path.exists(path):
                if (lang, cycle) in _served_pairs:
                    problems.append("missing %s" % os.path.basename(path))
                continue
            try:
                data = common.load(path)
            except json.JSONDecodeError as exc:
                stop("%s is not valid JSON (%s)" % (os.path.basename(path), exc))
            files[(lang, cycle)] = data
            if len(data) != 36:
                print("note: %s_m%d covers %d of 36 decans" % (lang, cycle, len(data)))
            for decan in data:
                if not decan.isdigit() or not (0 <= int(decan) <= 35):
                    problems.append("%s_m%d: bad decan key %r" % (lang, cycle, decan))
                    continue
                problems.extend(check_block(data[decan], "%s_m%d d%s" % (lang, cycle, decan), lang))

    # TRUNCATED CELLS, by shape. Runs before the identical check because a clipped cell can also be an
    # identical one and the reader-facing fault is the clip. No baseline: the corpus reads 0 today, so
    # any hit is new and fails.
    trunc = 0
    for (lang, cycle), data in sorted(files.items()):
        for decan in sorted([k for k in data if k.isdigit()], key=int):
            for top in ("detail", "bridge"):
                for path, m, f in _walk_pairs(data[decan].get(top) or {}):
                    if path.endswith(".name"):
                        continue
                    for side, text in (("m", m), ("f", f)):
                        msg = truncation(lang, text)
                        if msg:
                            trunc += 1
                            problems.append("%s_m%d d%s %s.%s: %s"
                                            % (lang, cycle, decan, path, side, msg))
    print("truncated cells: %d" % trunc)

    # REPLACEMENT CHARACTERS, read as text (Main, 2 Jan 09:34). A U+FFFD is what a decoder leaves where it
    # could not read a character, and it ships as a black diamond in the middle of a word. It passes every
    # other instrument we own: the cell still ends on punctuation, the dice still match, the opener still
    # matches, truncation is zero. Two of them shipped live in ar_m26 d17 bridge.f on 2 Jan 2027 and were
    # found by a reading lane, not by this file. Exact, costs nothing, no baseline: the corpus must read 0.
    # DIRECTION: lower is better; the only good number is zero.
    fffd = 0
    for (_l, _c) in sorted(files):
        _raw = open(common.content_path(_l, _c), encoding="utf-8").read()
        if "\ufffd" not in _raw:
            continue
        _data = files[(_l, _c)]
        _found = 0
        for _dk in sorted([k for k in _data if k.isdigit()], key=int):
            for _top in ("name", "detail", "bridge"):
                _node = _data[_dk].get(_top)
                if not isinstance(_node, dict):
                    continue
                for _path, _m, _f in _walk_pairs(_node):
                    for _side, _text in (("m", _m), ("f", _f)):
                        if _text and "\ufffd" in _text:
                            _found += _text.count("\ufffd")
                            fffd += 1
                            problems.append("%s_m%d d%s %s.%s: %d U+FFFD replacement character(s) - the cell "
                                            "is broken where it was decoded and no other check can see it"
                                            % (_l, _c, _dk, _path, _side, _text.count("\ufffd")))
        if _raw.count("\ufffd") > _found:
            fffd += 1
            problems.append("%s_m%d: %d U+FFFD in the file, outside any m/f cell - a broken character "
                            "anywhere in a served file is a fault"
                            % (_l, _c, _raw.count("\ufffd") - _found))
    print("replacement characters (U+FFFD): %d cell(s) broken - lower is better, the only good number is zero"
          % fffd)

    # A YEAR THAT CANNOT BE SEEN IS WORSE THAN A YEAR THAT FAILS (Main, 30 Dec 20:56). Twice tonight a
    # live year was invisible to a list rather than to a check: cycle 41 was missing from common.CYCLES,
    # and then from app/content/complete.json, and both times the gate reported a clean tree while a
    # served year went unread. So the gate now reconciles three things at startup - the files on disk,
    # the CYCLES tuple, and complete.json - and fails loudly on any disagreement in either direction.
    on_disk = set()
    for _p in os.listdir(common.CONTENT):
        _m = re.match(r"^(en|ar|arz)_m(\d+)\.json$", _p)
        if _m:
            on_disk.add((_m.group(1), int(_m.group(2))))
    # CYCLES is a list of cycles, not of (language, cycle) pairs: a year may exist in one register before
    # the others (1967 is English only tonight). So a cycle must be in CYCLES if any file carries it, and
    # must have at least one file if it is listed; per-language completeness is complete.json's job.
    cycles_disk = set(c for (l, c) in on_disk)
    in_complete = set()
    try:
        _comp = common.load(os.path.join(common.CONTENT, "complete.json"))
        for _l, _cs in _comp.items():
            for _c in _cs:
                in_complete.add((_l, int(_c)))
    except (OSError, json.JSONDecodeError):
        problems.append("complete.json cannot be read - the served list is unknown")
    for c in sorted(cycles_disk - set(common.CYCLES)):
        problems.append("cycle %d has files on disk but is not in common.CYCLES - the gate would not read it" % c)
    for c in sorted(set(common.CYCLES) - cycles_disk):
        problems.append("cycle %d is in common.CYCLES but has no file on disk at all" % c)
    # A file on disk that is NOT in complete.json is a legitimate state - a year the gate reads and the
    # app does not serve yet (1966 English is held back tonight because its column is a template). It is
    # reported, not failed. What must fail is the other direction: complete.json claiming a register with
    # no file behind it.
    # A FINISHED YEAR THAT NOBODY CAN REACH IS THE FAULT THIS GUARD EXISTS FOR (Main, 31 Dec 00:50).
    # 1965 sat invisible for weeks because its file was complete and simply absent from complete.json, and
    # the guard reported it as a legitimate state. It is legitimate for a year that is still being written
    # or is deliberately held; it is not legitimate for a year with all 36 decans and nothing held against
    # it. So: 36 decans and not in complete.json FAILS unless the file is named in tools/hold_baseline.json
    # with a recorded count - held on purpose, with a reason.
    held_files = {"%s_m%02d" % (l, c) for (l, c) in on_disk if held_on_bytes(l, c)}
    unserved = sorted(on_disk - in_complete)
    invisible = []
    for (l, c) in unserved:
        data = files.get((l, c)) or {}
        decans = [k for k in data if k.isdigit()]
        if len(decans) == 36 and ("%s_m%02d" % (l, c)) not in held_files:
            invisible.append("%s_m%02d" % (l, c))
    if invisible:
        problems.append("%s: complete year(s) on disk and absent from complete.json - a reader born in that "
                        "year is told the reading is pending; add the cycle to complete.json or hold the "
                        "file in tools/hold_baseline.json with a reason" % ", ".join(invisible))
    # A HELD FILE THAT HAS PAID ITS DEBT MUST NOT STAY INVISIBLE (Main, 1 Jan 13:19). en_m42 sat live and clean
    # from v665 with 42 absent from complete.json's English list, because it was in hold_baseline and the guard
    # above exempts held files. An English reader born 1966 or 2026 was told the year was still being written
    # while the Arabic reader got their reading - the app contradicting itself. So: a held file with 36 decans,
    # absent from complete.json, and no problem still naming it, is a finished register nobody can reach.
    promote = []
    for (l, c) in unserved:
        name_ = "%s_m%02d" % (l, c)
        data = files.get((l, c)) or {}
        if len([k for k in data if k.isdigit()]) != 36 or name_ not in held_files:
            continue
        promote.append(name_)
    if promote:
        # REPORTED, not blocked: whether a held register is ready to serve is a judgement about its debt, not a
        # count. What must never happen silently again is that it is invisible - so every build names it.
        print("HELD BUT COMPLETE and absent from complete.json (a reader born that year is told it is being "
              "written): %s - add the cycle to complete.json and drop the hold entry when it is ready"
              % ", ".join(promote))
    if unserved:
        print("read but not served: %s" % ", ".join("%s_m%02d" % (l, c) for l, c in unserved))
    for l, c in sorted(in_complete - on_disk):
        problems.append("%s_m%02d is in complete.json but has no file on disk" % (l, c))
    print("files on disk %d, cycles %d, entries in complete.json %d"
          % (len(on_disk), len(set(common.CYCLES)), len(in_complete)))

    # IDENTICAL CELLS, across EVERY section - and the DECAN TITLE included (Main, 30 Dec 20:50).
    # I had walked detail only, so the title - the most visible cell on the card - was never compared.
    # The served files show the fault: ar_m06 (1990, never rebuilt) "الذي يمشي على خط واحد" / "التي تمشي على
    # خط واحد" is his title with the pronoun changed, while ar_m20 (2004, rebuilt) reads "الذي يرى ما يمكن أن
    # يفعله الشيء" / "التي تستعمل ما على الطاولة". A lane must give her her own name.
    # NOT included: themes[i].name and chalThemes[i].name. Those are the card's group labels ("في تفكيرك",
    # "بين ما تريده وما تفعله") and they are the same in both columns in EVERY served year, rebuilt ones
    # included - ar_m20 and ar_m41 both carry them identical. They group cells; they are not her name.
    # The cut, so the tree does not block on forty years at once: an identical name BLOCKS a year that is
    # not yet served (it is being written now and can be written right), and is REPORTED as name debt for
    # years already served, the way copy debt works. Counts live in tools/identical_baseline.json.
    shipped_ident = set()
    try:
        _comp = common.load(os.path.join(common.CONTENT, "complete.json"))
        for _lang, _cycles in _comp.items():
            for _c in _cycles:
                shipped_ident.add((_lang, int(_c)))
    except (OSError, json.JSONDecodeError):
        pass
    ident_base = load_identical_baseline()
    ident_total = name_total = 0
    name_debt = []
    for (lang, cycle), data in sorted(files.items()):
        name = "%s_m%02d" % (lang, cycle)
        hits = []
        names = []
        for d in sorted([k for k in data if k.isdigit()], key=int):
            pairs = list(_walk_pairs({"name": data[d].get("name") or {},
                                      "bridge": data[d].get("bridge") or {},
                                      "detail": data[d].get("detail") or {}}))
            for path, m, f in pairs:
                if path.startswith(("detail.themes", "detail.chalThemes")) and path.endswith(".name"):
                    continue
                if common.norm(m) == common.norm(f):
                    hits.append((d, path, m))
                    if path == "name":
                        names.append((d, path, m))
        ident_total += len(hits)
        name_total += len(names)
        served = (lang, cycle) in shipped_ident
        if names and served:
            name_debt.append((name, len(names)))
        # THE ALLOWANCE IS PER FIELD, NOT PER FILE (Main, 30 Dec 23:31). It was one number per file, so a
        # file could fix an identical trait and spend the room on a new identical essence - and arz_m49 did
        # exactly that: its her essence d0 is his cell byte for byte, sitting inside a 296-cell traits
        # allowance, and nothing said a word. A per-field ceiling cannot be traded against another field.
        # An identical his/her cell is never legitimate, so this is the cheapest check in the gate; the
        # ceiling exists only because the served years carry recorded debt.
        base = ident_base.get(name)
        if isinstance(base, dict):
            allow_map = base
        elif isinstance(base, int):
            allow_map = {"__total__": base}
        else:
            allow_map = {}
        if not served:
            allow_map = {}     # a year being written now gets her own name, not his
        per_field = {}
        for d, path, m in hits:
            field = path.split(".")[1].split("[")[0] if path.startswith("detail.") else path.split(".")[0]
            per_field.setdefault(field, []).append((d, path, m))
        over = []
        for field, items in sorted(per_field.items()):
            allow = allow_map.get(field, allow_map.get("__total__", 0))
            if len(items) > allow:
                over.append((field, items, allow))
        for field, items, allow in over:
            for d, path, m in items[:4]:
                problems.append("%s d%s detail.%s: his and her cell are identical %r"
                                % (name, d, path, m[:70]))
            if len(items) > 4:
                problems.append("%s: %d identical cells in %s (baseline allows %d)"
                                % (name, len(items), field, allow))
    print("identical cells across every section: %d in %d files (of them %d are decan names) - LOWER IS "
          "BETTER, baseline tools/identical_baseline.json; a cell that matches her own is the fault"
          % (ident_total, len(files), name_total))
    # THE TITLE DICE (Main, 30 Dec 20:56). Identity cannot see the fault that matters here: "الذي يمشي على
    # خط واحد" and "التي تمشي على خط واحد" differ by one word, so ar_m06 - his title with the pronoun
    # changed - reads as clean on identity and as a copy on the dice. The title is the most visible cell on
    # the card, so a title at 0.80 blocks a year that is not yet served and is reported as debt for years
    # already served. 36 cells a year, so it rides with each her-column rebuild rather than becoming a sweep.
    title_debt = []
    for (lang, cycle), data in sorted(files.items()):
        name = "%s_m%02d" % (lang, cycle)
        copied = []
        for d in sorted([k for k in data if k.isdigit()], key=int):
            nm = data[d].get("name") or {}
            m, f = nm.get("m") or "", nm.get("f") or ""
            if not m or not f:
                continue
            wa = qa_cell_words(m, lang)
            wb = qa_cell_words(f, lang)
            na, nb = sum(wa.values()), sum(wb.values())
            sc = 0.0 if not na or not nb else 2 * sum((wa & wb).values()) / (na + nb)
            if sc >= TITLE_DICE:
                copied.append((d, sc))
        served = (lang, cycle) in shipped_ident
        if copied and served:
            title_debt.append((name, len(copied)))
        elif copied:
            for d, sc in copied[:6]:
                problems.append("%s d%s: her title is his title with one word changed (dice %.2f)"
                                % (name, d, sc))
            if len(copied) > 6:
                problems.append("%s: %d titles at %.2f or above" % (name, len(copied), TITLE_DICE))
    print("title dice at %.2f: %d year(s) with her title copying his"
          % (TITLE_DICE, len(title_debt)))
    for name, n in title_debt:
        print("  %s: %d of 36" % (name, n))
    if name_debt:
        print("name debt (served years, her title is his with the pronoun changed): %d year(s)"
              % len(name_debt))
        for name, n in name_debt:
            print("  %s: %d of 36 decans" % (name, n))

    # The Arabic line of the title check (see ar_title_fold). Reported at its count for years already
    # served, blocking for a year being written now, and held per file so nothing regresses.
    ar_base = load_title_baseline()
    ar_title_total = 0
    ar_title_debt = []
    for (lang, cycle), data in sorted(files.items()):
        if lang not in ("ar", "arz"):
            continue
        name = "%s_m%02d" % (lang, cycle)
        hits = []
        for d in sorted([k for k in data if k.isdigit()], key=int):
            nm = data[d].get("name") or {}
            m, f = nm.get("m") or "", nm.get("f") or ""
            if m and f and ar_title_copy(m, f):
                hits.append(d)
        ar_title_total += len(hits)
        served = (lang, cycle) in shipped_ident
        allow = ar_base.get(name, 0) if served else 0
        if len(hits) > allow:
            problems.append("%s: %d decan titles are his title with the gender markers folded out "
                            "(baseline allows %d)" % (name, len(hits), allow))
        elif hits:
            ar_title_debt.append((name, len(hits)))
    print("Arabic title, folded: %d decan(s) where her title is his with the pronoun moved, in %d file(s)"
          % (ar_title_total, len(ar_title_debt)))
    for name, n in ar_title_debt:
        print("  %s: %d of 36" % (name, n))

    # ESSENCE VOICE (Main, 30 Dec 23:29). Reported, never blocking. The book's essence addresses the
    # reader as you in both columns - 2,292 of 3,312 her cells and 1,650 of 3,312 his carry a second-person
    # token - so a year that switches its essence to third person is a variation worth seeing, not a fault
    # the gate should fail. Counted here so the number exists before anyone rewrites a cell to match a form
    # the book does not use. A second-person token is a ت/ي...ين verb, an attached ـك, or أنت.
    def _ess_second(t):
        for w in re.findall(r"[\u0621-\u064A]+", t or ""):
            if w in ("أنت", "انتي", "انت", "انتى"):
                return True
            if len(w) > 3 and w.endswith("ين") and (w[0] in "تي" or w[:2] == "ست"):
                return True
            if len(w) > 2 and w.endswith("ك") and w not in _ESS_KEEP_OUT:
                return True
        return False

    ess = {"m": [0, 0], "f": [0, 0]}
    ess_zero = []
    for (lang, cycle), data in sorted(files.items()):
        if lang not in ("ar", "arz"):
            continue
        n = hits = 0
        for d in [k for k in data if k.isdigit()]:
            e = ((data[d] or {}).get("detail") or {}).get("essence") or {}
            f = e.get("f") or ""
            if not f:
                continue
            n += 1
            for col in ("m", "f"):
                if _ess_second(e.get(col)):
                    ess[col][0] += 1
            if not _ess_second(f):
                hits += 1
            ess["f"][1] += 1
            ess["m"][1] += 1
        if n and hits == n:
            ess_zero.append("%s_m%02d" % (lang, cycle))
    print("essence voice: her column second person in %d of %d cells, his in %d; files with none in hers: %s"
          % (ess["f"][0], ess["f"][1], ess["m"][0], ", ".join(ess_zero) or "none"))

    # ESSENCE COPY (Main, 30 Dec 23:31). Reported, never blocking. The same fold and the same comparison as
    # the decan titles, applied to the closing line of the card: her essence against his, per cell, both
    # registers. Found by reading twelve cells rather than by counting - two of the twelve were his cell with
    # the ending moved, in a field no check had ever compared. It is a floor, not a total: the fold demands
    # the whole cell match, so a copy with one word changed inside it is not counted here.
    ess_copy = []
    for (lang, cycle), data in sorted(files.items()):
        if lang not in ("ar", "arz"):
            continue
        n = 0
        for d in [k for k in data if k.isdigit()]:
            e = ((data[d] or {}).get("detail") or {}).get("essence") or {}
            m, f = e.get("m") or "", e.get("f") or ""
            if m and f and ar_title_copy(m, f):
                n += 1
        if n:
            ess_copy.append(("%s_m%02d" % (lang, cycle), n))
    print("essence copy: %d cell(s) where her essence is his with the gender moved, in %d file(s); worst %s"
          % (sum(n for _, n in ess_copy), len(ess_copy),
             ", ".join("%s %d" % x for x in sorted(ess_copy, key=lambda x: -x[1])[:6]) or "none"))

    # section skeletons: no section may let more than 8 decans share any 4-word run.
    # Cycles already listed in complete.json are reported but not gated: they are
    # live content and cannot be rewritten by a build. New cycles are gated.
    #
    # THE RULE IS ABOUT WHAT A READER SEES AT ONCE (Main, 30 Dec 18:52). A card shows eleven traits,
    # seven chals and three boosts together, so a repeated opening inside those is the same sentence
    # several times on one screen - that is the fault this cap exists for. The life sections and the
    # essence and step contribute ONE line each to a card, so a cross-decan repeat there is invisible
    # to every reader who will ever use the app: life.work is one sentence, life.love one, life.pressure
    # one. So the cross-decan cap applies only to sections that put more than one line on a card, and
    # not to the one-line sections. Within a decan every section is still checked - two lines on one
    # card is two lines on one card, whatever section they come from.
    # This is a rule with a reason, not an exemption: 1965's life.love opened 'In the house the' in 23
    # of 36 decans, which is a lot of rewriting for something no reader can experience.
    shipped = set()
    try:
        comp = common.load(os.path.join(common.CONTENT, "complete.json"))
        for lang, cycles in comp.items():
            for c in cycles:
                shipped.add((lang, int(c)))
    except (OSError, json.JSONDecodeError):
        pass
    base = qa_skel.load_base()
    for (lang, cycle), data in files.items():
        if len(data) < 2:
            continue
        for g in qa_skel.COLUMNS:
            sk = qa_skel.measure(data, 4, g)
            for section, info in sk.items():
                if section.split(".")[0] in ONE_LINE_SECTIONS:
                    continue
                if info["count"] > qa_skel.MAX_SHARED and (lang, cycle) not in shipped:
                    problems.append("%s_m%d %s.%s: %d decans share %r (cap %d)" % (
                        lang, cycle, section, g, info["count"], info["run"], qa_skel.MAX_SHARED))

    # ACTS (1 Jan 00:36, replacing the per-cell imperative rule). A slot is one life field in one column:
    # 36 cells. Above 40% ending without an act is a column that has stopped doing anything; below 25% is
    # a column of nothing but advice, the fault the reader found in 2003. Both are reported with the
    # number, in every register. The verdict blocks a year not yet in complete.json and is reported for a
    # year already served, like the identical-cell, title-dice, sentdup and register rules - the book as
    # served sits at 0-3% without an act in most slots, so a blocking rule would fail every year at once.
    acts_over, acts_under, acts_ok = [], [], []
    print("")
    print("acts: life cells whose last sentence is not an act, per slot (reported, neither end blocks: the "
          "ceiling %.0f%% and floor %.0f%% are descriptions, not faults)" % (qa_acts.CEILING * 100, qa_acts.FLOOR * 100))
    for (lang, cycle), data in sorted(files.items()):
        got = qa_acts.measure(data, lang)
        if not got:
            continue
        parts = []
        worst = None
        for g in qa_acts.COLUMNS:
            for slot in qa_acts.SLOTS:
                v = got.get(g, {}).get(slot)
                if not v:
                    continue
                share = v["ratio"] * 100
                mark = {"ok": "", "over": "!", "under": "?"}[qa_acts.verdict(v["ratio"])]
                parts.append("%s.%s %.0f%%%s" % (g, slot, share, mark))
                vd = qa_acts.verdict(v["ratio"])
                if vd == "over":
                    acts_over.append(("%s_m%02d %s.%s" % (lang, cycle, g, slot), share, (lang, cycle)))
                elif vd == "under":
                    acts_under.append(("%s_m%02d %s.%s" % (lang, cycle, g, slot), share, (lang, cycle)))
                else:
                    acts_ok.append(("%s_m%02d %s.%s" % (lang, cycle, g, slot), share, (lang, cycle)))
        print("  %-7s %s" % ("%s_m%02d" % (lang, cycle), "  ".join(parts)))
    # NEITHER END OF THE BAND IS A FAULT (Main, 1 Jan 01:34, on the reader's defence of 1970's eight silent
    # cells - the cup nobody has moved, the coat on the hook, the plate still full, the chair empty since
    # Thursday). A cycle at 7% that a reader defends is a better cycle than one at 25% that pads, so the floor
    # is withdrawn as a threshold and the ceiling goes with it: the count prints, the read decides. This is
    # the third threshold tonight that turned out to be a description, and a threshold a good cycle trips is
    # worse than none.
    print("acts: %d slot(s) inside the band; neither end blocks - the count prints and the read decides"
          % len(acts_ok))

    # LIFEPRINT (1 Jan 00:46, the reader's method). A file sha cannot travel between agents - JSON is
    # re-serialised in transit - so a lane's sha claim cannot be checked by anyone else. The fingerprint
    # of the content can: her 108 life cells in decan order, work then love then pressure, joined with
    # newlines. Printed for every file the gate reads, so a substitution test settles whether two copies
    # differ in content or only in serialisation.
    print("")
    print("lifeprint: sha256 of her 108 life cells (decan order, work/love/pressure)")
    for (lang, cycle), data in sorted(files.items()):
        print("  %-7s %s" % ("%s_m%02d" % (lang, cycle), qa_lifeprint.fingerprint(data)))

    # LOVE PARTNER (1 Jan 00:46). Cycle 48 names a partner in none of its 36 love cells in any register -
    # family in most of them - and a reader who opens her love card and meets her mother eight times
    # should hear it from the gate. Reported, never blocking: the fault is not "no partner", it is a love
    # column whose subject is somewhere else, and the number is what makes that visible.
    # LIFETRAIT (1 Jan 00:49, gate rule 01:21). Two numbers, because the mean of maxima hides the fault: a
    # cell that restates one of her eleven traits scores about 0.09 across the mean, so 0.16 reads clean
    # while fourteen cells sit at 0.40 or above. Main's rule, from the reader's ruling on nine cells:
    #   * a hard ceiling at 0.50 on a CHANGED file - a file whose life digest differs from the one recorded
    #     at its last ship. Without the changed-file test a live year above the ceiling would block every
    #     ship in the tree;
    #   * no growth: the count at 0.40 may not rise above the count recorded at that file's last ship.
    # The cells are printed beside the trait they echo, because the instrument's job is to put the pair in
    # front of a reader, not to decide: "Let" against "You let" is the worst cell in the book and no
    # stoplist catches it. Function words only - the cut drops words of three letters or fewer, the reader
    # keeps the nouns, and no noun stoplist is applied (it would have suppressed real echoes).
    lt_base = {}
    try:
        lt_base = common.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                          "lifetrait_baseline.json")).get("files") or {}
    except (OSError, json.JSONDecodeError, AttributeError):
        lt_base = {}
    lt_rows = []
    print("")
    print("lifetrait: her life cells against the nearest of her eleven traits (mean of maxima, count >= %.2f, "
          "ceiling %.2f on a changed file, no growth against the recorded count)"
          % (qa_lifetrait.THRESHOLD, qa_lifetrait.CEILING))
    for (lang, cycle), data in sorted(files.items()):
        name = "%s_m%02d" % (lang, cycle)
        got = qa_lifetrait.measure(data, lang)
        if not got:
            continue
        fp = qa_lifeprint.fingerprint(data)
        rec = lt_base.get(name) or {}
        # A year read and held is not blockable by a build either - its debt is already recorded and a
        # build cannot rewrite it. Same reason the act ratio skips held years.
        held_here = held_on_bytes(lang, cycle)
        changed = (rec.get("digest") != fp) and not held_here
        top = got["worst"][0][0]
        marks = []
        # THE CEILING IS PER CELL AND APPLIES TO WHAT THE CHANGE DID (Main, 1 Jan 02:12). A file-level
        # ceiling could only be satisfied by doing a year's full pass, which blocks every correction; and a
        # correction that removes 23 cells of his text from her column is exactly what has to be shippable.
        # So: a cell that is NEW or WORSE than the maximum recorded for that cell at the last ship blocks,
        # whether it is 0.50 or 0.51. A cell that was already above the line is carried debt: it prints,
        # every time, with the count and the worst cell, and it never passes silently.
        rec_cells = rec.get("cells") or {}
        new_or_worse = []
        for key, val in (got.get("cellmap") or {}).items():
            if val < qa_lifetrait.CEILING:
                continue
            was = rec_cells.get(key)
            if was is None or val > float(was) + 1e-9:
                new_or_worse.append((val, key, was))
        if changed and new_or_worse:
            for val, key, was in sorted(new_or_worse, reverse=True):
                decan, slot = key.split("|")
                problems.append("%s d%s %s.f: a life cell at %.2f against her own trait (ceiling %.2f) - %s"
                                % (name, decan, slot, val, qa_lifetrait.CEILING,
                                   "new since its last ship" if was is None
                                   else "worse than the %.2f recorded there" % float(was)))
            marks.append("CEILING")
        # THE 0.40 COUNT NO LONGER BLOCKS (Main, 1 Jan 11:47). It grew 19 to 83 on the en_m06 merge without a
        # single lifted sentence below 0.60; between 0.40 and 0.60 is shared subject matter on a card about one
        # person, and gating that would keep a register off the site for being coherent. It prints, with the
        # delta, and the per-cell ceiling at 0.60 does the blocking.
        if rec and not held_here and got["over"] > int(rec.get("over40", 0)):
            marks.append("GREW %+d" % (got["over"] - int(rec.get("over40", 0))))
        carried = [k for k, v in (got.get("cellmap") or {}).items() if v >= qa_lifetrait.CEILING]
        if changed and rec and carried:
            worst_carried = max(got["cellmap"][k] for k in carried)
            print("  %-7s CARRIED OVER: %d cell(s) at %.2f or above and a max of %.2f, both from before this "
                  "change (recorded %d and %.2f) - carried debt, not a pass"
                  % (name, got["over"], qa_lifetrait.THRESHOLD, top,
                     int(rec.get("over40", 0)), float(rec.get("max") or 0)))
        print("  %-7s mean %.2f, %d of %d at %.2f or above, max %.2f%s%s"
              % (name, got["mean"], got["over"], got["cells"], qa_lifetrait.THRESHOLD, top,
                 "" if not rec else (" (recorded %d)" % int(rec.get("over40", 0))),
                 ("  " + " ".join(marks)) if marks else ""))
        lt_rows.append((name, data, lang, got))

    # the cells, printed beside the trait, for every file with a cell over the line
    print("lifetrait cells at %.2f or above, with the trait each echoes:" % qa_lifetrait.THRESHOLD)
    for name, data, lang, got in lt_rows:
        if not got["over"]:
            continue
        for dice, decan, slot, at in [w for w in got["worst"] if w[0] >= qa_lifetrait.THRESHOLD]:
            life = (((data.get(str(decan)) or {}).get("detail") or {}).get("life") or {}).get(slot) or {}
            traits = ((data.get(str(decan)) or {}).get("detail") or {}).get("traits") or []
            cell = life.get("f") if isinstance(life, dict) else ""
            trait = (traits[at].get("f") if 0 <= at < len(traits) and isinstance(traits[at], dict) else "") or ""
            print("  %.2f %s d%d %s.f" % (dice, name, decan, slot))
            print("       cell:  %s" % cell)
            print("       trait: %s" % trait)

    # ACT FAMILIES (1 Jan 01:24). 1971 measured clean on every dice and the reader still found nine decans
    # wrong, because 37 of its 108 cells ran on two acts. This counts the leading verb of each cell's final
    # sentence and prints the distinct verbs, the top five, the share sitting on the top two - the number
    # that matters - and the cells it classifies as having no act, with their text, so a wrong
    # classification can be argued with. Print only, never blocking.
    print("")
    print("act families: distinct leading verbs, top five, share on the top two, cells that END without an act")
    for (lang, cycle), data in sorted(files.items()):
        got = qa_actfam.measure(data, lang)
        if not got["cells"]:
            continue
        name = "%s_m%02d" % (lang, cycle)
        print("  %-7s %2d distinct over %d cells; top two %d (%.0f%%); %d end without an act"
              % (name, got["distinct"], got["cells"], got["top_two"], got["top_two_share"] * 100,
                 len(got["noact"])))
        print("          " + ", ".join("%s %d" % (v, n) for v, n in got["verbs"][:5]))
        for i, slot, text in got["noact"][:12]:
            print("          ends without an act d%d %s: %s" % (i, slot, text[:140]))
        if len(got["noact"]) > 12:
            print("          (and %d more cells that end without an act; the whole verb list and every one are in "
                  "tools/qa_actfam.py --file %s --full)" % (len(got["noact"]) - 12, name))

    # OPENERS: the within-card ceiling, then the absolute floor (see the top of the file).
    grand, floor_grand = load_grandfather()
    grandfathered = []
    floor_held = []
    for (lang, cycle), data in files.items():
        if len(data) < 2:
            continue
        for g in qa_skel.COLUMNS:
            for section, cap in OPEN_CARD_CAP.items():
                for decan in data:
                    lines = card_lines(data[decan], section, g)
                    run, count = worst_opener(lines, frame=(section == "boosts"))
                    if not count or count <= cap:
                        continue
                    key = "%s_m%02d|%s|%s|%s" % (lang, cycle, g, section, decan)
                    # NEW-ONLY (Main, 1 Jan 12:21). This baseline was keyed to file bytes, so a nine-name edit
                    # dropped five pre-existing his-column faults and stopped the file - a name-only change is
                    # 37 bytes and five baselines. The lookup now falls back to the file NAME, so a card carries
                    # its recorded count across a sha change and only a NEW over-cap card blocks.
                    _nm = "%s_m%02d" % (lang, cycle)
                    entry = grand.get(file_sha(lang, cycle)) or (grand.get("__by_name__") or {}).get(_nm) or {}
                    was = None
                    if entry.get("name") == _nm:
                        was = (entry.get("cards") or {}).get("%s|%s|%s" % (g, section, decan))
                    if isinstance(was, int) and count <= was:
                        grandfathered.append("%s %d/%d %r" % (key, count, len(lines), run))
                        continue
                    problems.append(
                        "%s_m%02d %s %s d%s: %d of %d lines open %r (cap %d) - the fault a "
                        "reader sees is on the card" % (lang, cycle, section, g, decan, count,
                                                        len(lines), run, cap))
    for (lang, cycle), data in files.items():
        if len(data) < 2:
            continue
        for g in qa_skel.COLUMNS:
            for section in FLOOR_SECTIONS:
                owners = collections.defaultdict(set)
                for decan in data:
                    for line in card_lines(data[decan], section, g):
                        op = opener(REMEDY_FRAME.sub("", line.strip()) if section == "boosts" else line)
                        if op:
                            owners[op].add(decan)
                if not owners:
                    continue
                run, decs = max(owners.items(), key=lambda kv: len(kv[1]))
                if len(decs) == len(data):
                    key = "floor|%s_m%02d|%s|%s" % (lang, cycle, g, section)
                    _nm = "%s_m%02d" % (lang, cycle)
                    entry = (floor_grand.get(file_sha(lang, cycle))
                             or (floor_grand.get("__by_name__") or {}).get(_nm) or {})
                    was = None
                    if entry.get("name") == _nm:
                        was = (entry.get("floor") or {}).get("%s|%s" % (g, section))
                    if isinstance(was, int) and len(decs) <= was:
                        floor_held.append("%s %d/%d %r" % (key, len(decs), len(data), run))
                        continue
                    problems.append(
                        "%s_m%02d %s.%s: all %d decans open %r - a template, not a year "
                        "(absolute floor)" % (lang, cycle, section, g, len(decs), run))

    # REGISTER: the trait slots only, the stricter count (see the note above OPEN_CARD_CAP).
    register_items = {}
    reg_base = load_register_baseline()
    reg_over = []
    for (lang, cycle), data in files.items():
        if lang != "en" or len(data) < 2:
            continue
        for g in qa_skel.COLUMNS:
            lines = []
            for decan in data:
                for i, t in register_share(data[decan], g):
                    lines.append(("d%s[%d]" % (decan, i), t))
            if not lines:
                continue
            prose_items = [t for t in lines if not _YOU_ANY.search(t[1]) and not _VERB_OPEN.match(t[1].strip())]
            prose = len(prose_items)
            if 100.0 * prose / len(lines) > REGISTER_CAP:
                was_share = None
                entry = reg_base.get(file_sha(lang, cycle)) or {}
                if entry.get("name") == "%s_m%02d" % (lang, cycle):
                    was_share = (entry.get("columns") or {}).get(g)
                if was_share is None or 100.0 * prose / len(lines) > float(was_share) + 0.05:
                    register_items["%s_m%02d|%s" % (lang, cycle, g)] = prose_items
            share = 100.0 * prose / len(lines)
            key = "%s_m%02d|%s" % (lang, cycle, g)
            sha = file_sha(lang, cycle)
            was = None
            entry = reg_base.get(sha) or {}
            if entry.get("name") == "%s_m%02d" % (lang, cycle):
                was = (entry.get("columns") or {}).get(g)
            if share > REGISTER_CAP:
                reg_over.append((key, round(share, 1), was))
                if was is None or share > float(was) + 0.05:
                    problems.append(
                        "%s: %.1f%% of the trait lines carry no second person and do not open on a "
                        "verb (cap %.0f%%) - the column is describing somebody instead of "
                        "speaking to the reader" % (key, share, REGISTER_CAP))

    # THE PERSON ROW COUNTED TRAITS ONLY, AND NINE LIVE BRIDGES WALKED THROUGH IT (Main, 2 Jan 11:56). Every
    # card in the app speaks to the reader in the second person; nine male bridges in en_m23 and en_m24 said
    # "he" and "his" and passed, because a row built to catch exactly that was looking at traits. So every cell
    # that addresses the reader is now looked at: name, essence, step, bridge and the three life cells, in the
    # English registers. The test is the OPENING - the first sentence, which is the voice of the cell - and a
    # cell whose first sentence carries he/his/him with no "you" is the fault. The closing risk clause is
    # exempt by construction, because it is never the first sentence, and the book's own convention puts a man
    # there on purpose ("a man whose patience is a bill he pays yearly").
    _person_faults = []
    _person_new = []
    # A CELL IN THE THIRD PERSON IS REPORTED, AND ONLY A NEW ONE ON A CARD THIS TREE TOUCHES BLOCKS. A
    # corpus-wide count found 1,544 English cells and the lane read ten and withdrew the number - a card about
    # giving men work says "he" on purpose. The nine that were wrong were NEW cells. So the row reports the
    # corpus and blocks the change, which is the same rule as every other baseline here.
    _ptouched = {}
    try:
        for _rel in (subprocess.run(["git", "diff", "--name-only", _since, "--", "app/content"],
                                    cwd=common.ROOT, capture_output=True, text=True, timeout=20).stdout.split()):
            _m2 = re.match(r"^app/content/(en|ar|arz)_m(\d+)\.json$", _rel)
            if not _m2:
                continue
            _n2 = "%s_m%02d" % (_m2.group(1), int(_m2.group(2)))
            _h2 = subprocess.run(["git", "show", "%s:%s" % (_since, _rel)], cwd=common.ROOT,
                                 capture_output=True, text=True, timeout=20)
            if _h2.returncode != 0:
                continue
            try:
                _o2 = json.loads(_h2.stdout)
            except ValueError:
                continue
            _c2 = files.get((_m2.group(1), int(_m2.group(2)))) or {}
            _ptouched[_n2] = {str(k) for k in set(list(_o2) + list(_c2))
                              if (_o2.get(str(k)) or None) != (_c2.get(str(k)) or None)}
    except (OSError, subprocess.SubprocessError):
        _ptouched = {}
    for (lang, cycle), data in sorted(files.items()):
        if lang != "en":
            continue
        _nm = "%s_m%02d" % (lang, cycle)
        for _dk in sorted([k for k in data if str(k).isdigit()], key=int):
            _card = data[_dk] or {}
            _det = _card.get("detail") or {}
            # THE NAME SLOT IS EXCLUDED ON PURPOSE. A card title NAMES the reader - "The One Who Says It",
            # "Hands On the Job He Has Just Done" - and the her column is third person too, so a title that
            # says "he" is the house style, not the fault. The row reads the cells that SPEAK to the reader:
            # essence, step, bridge and the three life cells. (Found by this row flagging eleven m24 titles
            # the moment it was widened, all of them correct.)
            _cells = [("essence", (_det.get("essence") or {}).get("m")),
                      ("step", (_det.get("step") or {}).get("m")),
                      ("bridge", (_card.get("bridge") or {}).get("m"))]
            for _slot in ("work", "love", "pressure"):
                _cells.append(("life." + _slot, ((_det.get("life") or {}).get(_slot) or {}).get("m")))
            for _where, _text in _cells:
                if not isinstance(_text, str) or not _text.strip():
                    continue
                _first = re.split(r"(?<=[.!?])\s+", _text.strip())[0]
                if re.search(r"\b(he|his|him)\b", _first, re.I) and not re.search(r"\byou\b", _first, re.I):
                    _person_faults.append((_nm, _dk, _where, _first[:90]))
    print("person, reader-addressed cells (name, essence, step, bridge, life - the first sentence is the voice): "
          "%d cell(s) open in the third person with no 'you'" % len(_person_faults))
    for _f in _person_faults[:10]:
        print("   %s d%s %s: %s" % _f)
    for _f in _person_faults:
        if _f[1] in _ptouched.get(_f[0], set()):
            _person_new.append(_f)
            problems.append("%s d%s %s.m opens in the third person with no 'you': %r - every card speaks to "
                            "the reader, and this cell is NEW in this tree; the row that counted traits only "
                            "let nine of these ship" % (_f[0], _f[1], _f[2], _f[3]))
    print("person, blocking: %d of those are on cards this tree touches - the rest are reported, not blocked "
          "(a card about giving men work says 'he' on purpose)" % len(_person_new))

    # THE PERSON MEASURE, printed on every build (Main, 31 Dec 00:54). This is the register share above,
    # reported rather than only gated: a column that describes somebody instead of speaking to the reader
    # is the fault that hid 1964's English male column from decan 12 to the end of the year, and it was
    # found by reading, not by a number anyone printed. It prints every build so a year cannot come back
    # through the gate looking clean while two thirds of it is in the third person.
    if register_items:
        worst = sorted(reg_over, key=lambda x: -x[1])[:4]
        print("person: %d column(s) over the %.0f%% cap; worst %s"
              % (len(reg_over), REGISTER_CAP,
                 ", ".join("%s %.1f%%" % (k, v) for k, v, _ in worst)))
    else:
        print("person: no column over the %.0f%% cap" % REGISTER_CAP)

    # THE DIALECT LINE (Main, 31 Dec 01:39). Reported per build, never blocking yet: for every fusha file,
    # the share of HER cells carrying a certain Egyptian marker or idiom. The copy dice and the noun measure
    # are register-blind - his clause re-registered into dialect scores low and reads as clean - so a her
    # column written in Egyptian inside an MSA file passed every check the gate had. Measured on the tree:
    # 349 occurrences across 47 fusha files, 291 of them in her column, and ar_m05 alone carries 189 of them
    # in 182 of its 1,260 her cells with none in his. The markers are qa_dialect's closed measured set, so a
    # column re-registered into dialect with ordinary vocabulary can still score low; the block waits for a
    # grammar-level signal (بـ on present verbs, ـش negation) and a per-file baseline.
    import qa_dialect as _qd
    dial = []
    for (lang, cycle), data in sorted(files.items()):
        if lang != "ar":
            continue
        n = cells = 0
        for d in [k for k in data if k.isdigit()]:
            det = (data[d] or {}).get("detail") or {}
            for path, text in _qd.strings(det):
                if not path.endswith("/f"):
                    continue
                cells += 1
                toks = set(_qd.toks(text))
                flat = _qd.MARKS.sub("", (text or "").lower()).translate(_qd.MAP)
                if toks & _qd.FIXED or any(ph in flat for ph in _qd.PHRASES):
                    n += 1
        if n:
            dial.append(("%s_m%02d" % (lang, cycle), n, cells, 100.0 * n / max(cells, 1)))
    dial.sort(key=lambda x: -x[3])
    print("dialect: %d fusha file(s) carry an Egyptian marker in her column; worst %s"
          % (len(dial), ", ".join("%s %.1f%%" % (k, s) for k, _, _, s in dial[:4]) or "none"))

    # DIST: his and her column one word apart (see the note above DIST_BLOCK).
    dist_base = load_dist_baseline()
    dist_one = []
    dist_two = 0
    for (lang, cycle), data in files.items():
        if lang != "en" or len(data) < 2:
            continue
        n1 = 0
        for decan in data:
            for sec in ("life.work", "life.love", "life.pressure"):
                d = life_pair_distance(data[decan], sec)
                if d == DIST_BLOCK:
                    n1 += 1
                elif d == DIST_REPORT:
                    dist_two += 1
        if not n1:
            continue
        sha = file_sha(lang, cycle)
        entry = dist_base.get(sha) or {}
        was = entry.get("pairs") if entry.get("name") == "%s_m%02d" % (lang, cycle) else None
        dist_one.append(("%s_m%02d" % (lang, cycle), n1, was))
        if was is None or n1 > int(was):
            problems.append(
                "%s_m%02d: %d life cell(s) where his and her column are one word apart - the same "
                "sentence with a synonym swapped (gate blocks at distance %d)"
                % (lang, cycle, n1, DIST_BLOCK))

    # SENTDUP: one sentence served to both readers (see tools/sentdup.py).
    #
    # Blocking at 1.00 - the same sentence in his column and in hers - and reported
    # at 0.85 to 0.99. Scope is the sections that must differ: traits, chals, boosts
    # and the three life sections. step, essence and image are shared by design:
    # 1977 carries 36 identical step sentences and 36 identical essence sentences
    # and nothing else, which is the section working as intended.
    #
    # The baseline is keyed by file sha, like dist and register. Across the 44
    # shipped years the diff-scope count runs from 0 to 977 with a median of 182:
    # the old book served the same sentences to both columns as a matter of habit,
    # and only the rebuilt years sit in single figures (1996 at 6, 1998 at 1,
    # 2000 at 40, 2009 at 0). So a shipped file is held at its recorded count and a
    # file that is not in the baseline is held at 0. Exemptions die with the file.
    # NEW-ONLY, same rule as essdup: the baseline holds the identical SENTENCES of the last ship, so a
    # rewrite that fixes ten and adds one blocks on the one and reports the ten.
    sentdup_base = load_sentdup_baseline()
    sentdup_keys_base = sentdup_base.get("keys") or {}
    sentdup_over = []
    sentdup_items = []
    sentdup_nears = []
    print("")
    print("sentdup: one sentence served to both columns (blocking on NEW at 1.00, carrying the rest) - "
          "LOWER IS BETTER, baseline tools/sentdup_baseline.json")
    for (lang, cycle), data in files.items():
        if len(data) < 2:
            continue
        name = "%s_m%02d" % (lang, cycle)
        identical, nears, _, _ = sentdup.measure(data, "diff", near=None)
        keys_now = set()
        for h, g in identical:
            keys_now.add("%s|%s|%s|%s" % (g[0], g[1], g[2], g[4]))
        recorded = set(sentdup_keys_base.get(name) or [])
        new_hits = keys_now - recorded
        fixed = recorded - keys_now
        carried = keys_now & recorded
        sentdup_over.append((name, len(recorded), len(keys_now), len(carried), len(new_hits), len(fixed), len(nears)))
        if keys_now or recorded:
            print("  %-7s old %d, new %d, carried %d, new %d, fixed %d"
                  % (name, len(recorded), len(keys_now), len(carried), len(new_hits), len(fixed)))
        if new_hits:
            sentdup_items.append((name, [pair for pair in identical
                                         if "%s|%s|%s|%s" % (pair[1][0], pair[1][1], pair[1][2], pair[1][4])
                                         in new_hits]))
            problems.append(
                "%s: %d NEW sentence(s) served to both columns (blocking at 1.00; the items are printed "
                "below). %d carried, %d fixed." % (name, len(new_hits), len(carried), len(fixed)))

    # FEMFORM: her Arabic verb must be feminine (Main, 1 Jan 12:21). Rules 2 and 3 block - the jussive لا +
    # ت...ن and the bare masculine imperative - because those are the two that found real lines. Rule 1 (a first
    # word starting with ت and ending in ن but not ين) and rule 4 (a prohibition written with the indicative ين)
    # PRINT only: twelve of thirteen rule-1 flags were third-person feminine verbs and rule 4 fires on her trait
    # column describing her, where the indicative is correct and the sentence is not a command. Both are rule 1's
    # wall one form over - with no marker in the text the count is a reading. New-only, like essdup and sentdup.
    fem_base = {}
    try:
        fem_base = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                               "femform_baseline.json"), encoding="utf-8")).get("keys") or {}
    except (OSError, json.JSONDecodeError, AttributeError):
        fem_base = {}
    print("")
    print("femform: her Arabic verb must be feminine (rules 2 and 3 block on NEW; rules 1 and 4 print)")
    for (lang, cycle), data in files.items():
        if lang not in ("ar", "arz") or len(data) < 2:
            continue
        name = "%s_m%02d" % (lang, cycle)
        hits = qa_femform.scan_data(data, lang)
        keys_now = {"%s|%s|%s|%s" % (d, where, rule.split()[0], word) for d, where, rule, word, _s in hits}
        recorded = set(fem_base.get(name) or [])
        new_hits = keys_now - recorded
        fixed = recorded - keys_now
        carried = keys_now & recorded
        blocking_new = {k for k in new_hits if k.split("|")[2] in ("2", "3")}
        if hits or recorded:
            print("  %-7s old %d, new %d, carried %d, new %d (blocking %d), fixed %d"
                  % (name, len(recorded), len(keys_now), len(carried), len(new_hits),
                     len(blocking_new), len(fixed)))
        for d, where, rule, word, sentence in hits:
            key = "%s|%s|%s|%s" % (d, where, rule.split()[0], word)
            if key in blocking_new:
                print("    NEW %s d%s %s %s %s | %s" % (name, d, where, rule, word, sentence[:90]))
        if blocking_new:
            problems.append("%s: %d NEW line(s) where her Arabic verb is not feminine (blocking on rules 2 and "
                            "3; %d carried, %d fixed). The fix is one letter and the reader sees it first."
                            % (name, len(blocking_new), len(carried), len(fixed)))

    # ARMIRROR: an Arabic her cell that is his cell with the ending moved. The dice reads words the
    # same way in every language, so a cell that is his with the ending moved scores about 0.67 and
    # passes; this strips Arabic clitics and inflection before comparing, so moving the ending stops
    # counting as writing. The baseline is a CEILING, not a fault count: the stemmer is coarse, two
    # words from one Arabic root collide, and a cell can be flagged when it is genuinely different.
    # It over-counts, it never under-counts. The rule: a file's count may only go down, a rebuilt year
    # must reach 0, and a file not in the baseline must read 0.
    # TWO RULES FOR --save-base, because the next person to run it can otherwise ratchet the ceiling
    # up and quietly retire this gate: (1) the baseline records what the TREE carries, never what a
    # lane hopes to reach - a lane's target lives in its own report, not in this file; (2) re-deriving
    # is legitimate only when the files themselves changed. Re-deriving to clear a failure you did not
    # fix is how a gate becomes decoration.
    armirror_base = load_armirror_baseline()
    armirror_counts = {}
    for _f in qa_armirror.all_files():
        armirror_counts[_f.name] = len(qa_armirror.count_file(_f))
    armirror_total = sum(armirror_counts.values())
    armirror_over = []
    for _name, _n in sorted(armirror_counts.items()):
        _rec = int((armirror_base.get(_name) or {}).get("cells") or 0)
        if _n > _rec:
            armirror_over.append((_name, _n, _rec))
            problems.append(
                "%s: %d Arabic mirrored cell(s), baseline %d - a her cell that is his cell with the "
                "ending moved (blocking; the ceiling may only go down)" % (_name, _n, _rec))

    # ESSDUP: an essence that repeats one of the first three traits of its own column.
    # The copy dice compares his column against hers, so a repeat inside one column was
    # invisible to it. Held at the recorded count per file sha; a file not in the baseline
    # must read 0, so no new year can ship with it.
    # NEW-ONLY BLOCKING (Main, 1 Jan 11:39). A sha-keyed count cannot tell a fix from a break: it only knows
    # the file changed, so three releases in a row were held by carried debt while fixing thirteen, four and
    # three real faults. The baseline now records the hit KEYS of the last ship, not just their number, so:
    #   * a key that is new blocks, with its sentence printed - that is what a rewrite introduced;
    #   * a key that was there before is CARRIED, printed with its count, and never blocks;
    #   * a key that has gone is FIXED, printed, and the number it moves is shown.
    # Five columns every time: old / new / carried / new / fixed.
    essdup_base = load_essdup_baseline()
    essdup_keys_base = essdup_base.get("keys") or {}
    essdup_over = []
    print("")
    print("essdup: essence repeating a trait in the same column (blocking on NEW, carrying the rest) - "
          "LOWER IS BETTER, baseline tools/essdup_baseline.json")
    for (lang, cycle), data in files.items():
        if len(data) < 2:
            continue
        name = "%s_m%02d" % (lang, cycle)
        hits = qa_essdup.measure(data)
        keys_now = {"%s|%s|%s" % (h[0], h[1], h[2]) for h in hits}
        recorded = set(essdup_keys_base.get(name) or [])
        new_hits = keys_now - recorded
        fixed = recorded - keys_now
        carried = keys_now & recorded
        essdup_over.append((name, len(recorded), len(keys_now), len(carried), len(new_hits), len(fixed)))
        if new_hits or fixed or carried:
            print("  %-7s old %d, new %d, carried %d, new %d, fixed %d"
                  % (name, len(recorded), len(keys_now), len(carried), len(new_hits), len(fixed)))
        for dec, col, idx, score, ess, trait in hits:
            if "%s|%s|%s" % (dec, col, idx) in new_hits:
                print("    NEW d%s %s[%s] %.2f\n      essence: %s\n      trait  : %s"
                      % (dec, col, idx, score, ess, trait))
        if new_hits:
            problems.append(
                "%s: %d NEW essence repeat(s) of a trait in the same column (blocking; the reader meets the "
                "sentence twice). %d carried, %d fixed."
                % (name, len(new_hits), len(carried), len(fixed)))

    try:
        dates = common.load_dates()
    except json.JSONDecodeError as exc:
        stop("dates.json is not valid JSON (%s)" % exc)
    if not isinstance(dates, dict) or not dates:
        stop("dates.json is empty")
    for key, entry in dates.items():
        if not re.match(r"^\d{1,2}-\d{1,2}-\d{4}$", key):
            problems.append("dates.json: bad key %r" % key)
            continue
        if entry.get("gender") not in ("m", "f", "both"):
            problems.append("dates.json %s: bad gender" % key)
        for lang in ("arz", "ar", "en"):
            if lang in entry:
                problems.extend(check_block(entry[lang], "dates %s/%s" % (key, lang), lang))

    # a letter from the other script inside a cell: text-to-text measures cannot see a broken
    # character. Blocking once the corpus is clean - arz_m17 still carries one Latin fragment
    # ('وبت ruh له'), so until that cell is repaired this reports and does not block.
    FOREIGN_SCRIPT_BLOCKING = True
    foreign_script = []

    # join / punctuation: no line may carry two words run together, start
    # lower-case, or end without punctuation
    for (lang, cycle), data in files.items():
        for decan, block in data.items():
            for sub, text in qa_join.cells(block, "/d%s" % decan):
                for msg, kind in qa_join.check(text, bool(qa_join.LABEL.search(sub)), None):
                    if kind != "suspect":
                        problems.append("%s_m%d %s: %s" % (lang, cycle, sub, msg))
                for msg, kind in qa_join.foreign(text, lang):
                    if FOREIGN_SCRIPT_BLOCKING:
                        problems.append("%s_m%d %s: %s" % (lang, cycle, sub, msg))
                    else:
                        foreign_script.append("%s_m%d %s: %s" % (lang, cycle, sub, msg))
                if lang == "en":
                    for m in BY_YOU.finditer(text):
                        problems.append("%s_m%d %s: passive with the reader as agent %r"
                                        % (lang, cycle, sub, m.group(0)))

    print("foreign script: letters from the other script inside a cell (%s)  %d"
          % ("blocking" if FOREIGN_SCRIPT_BLOCKING else "reported, not blocking", len(foreign_script)))
    for item in foreign_script[:10]:
        print("  " + item)

    print("section shape (top 3 shared 3-word runs per section, both columns):")
    for (lang, cycle), data in sorted(files.items()):
        if len(data) < 2:
            continue
        tpm = qa_skel.top(data, 3, 3, "m")
        tpf = qa_skel.top(data, 3, 3, "f")
        for section in qa_skel.ORDER:
            cm = "  ".join("%dx %r" % (c, r) for c, r in tpm[section] if c)
            cf = "  ".join("%dx %r" % (c, r) for c, r in tpf[section] if c)
            print("  %-7s %-14s m: %s | f: %s" % ("%s_m%02d" % (lang, cycle), section, cm, cf))
        cand = [(tpm[sec][0][0], sec, tpm[sec][0][1], "m") for sec in qa_skel.ORDER if tpm[sec]]
        cand += [(tpf[sec][0][0], sec, tpf[sec][0][1], "f") for sec in qa_skel.ORDER if tpf[sec]]
        best = max(cand)
        print("  %-7s top frame %dx %r in %s.%s - target %d: %s"
              % ("%s_m%02d" % (lang, cycle), best[0], best[2], best[1], best[3], FRAME_TARGET,
                 "ok" if best[0] <= FRAME_TARGET else "OVER"))

    print("")
    print("openers: within-card cap traits %d of 11, chals %d of 7; %d card(s) at or over "
          "the cap in shipped years, all at their recorded count in tools/opener_grandfather.json"
          % (OPEN_CARD_CAP["traits"], OPEN_CARD_CAP["chals"], len(grandfathered)))
    for line in grandfathered:
        print("  grandfathered: " + line)
    # pressure echo: her trait cells against her own decan's pressure cell (Main, 1 Jan 13:59).
    # REPORTING ONLY. A register translated with the pressure cell open can hand a trait the cell's own
    # opening; the 0.80 copy index looks past it and the frame counts read the column, not the decan.
    # Two scopes are printed: every trait slot, and her t6 alone. The wider one is the one that catches a
    # cell at traits[7], which a t6-only line would not print.
    pres_all = qa_pressure.survey()
    pres_t6 = qa_pressure.survey(slots=6)
    print("pressure echo (reporting only): her trait cells against her own decan's life.pressure cell, "
          "dice >= %.2f - all trait slots: %d register(s), %d cell(s); her t6 alone: %d register(s), %d cell(s)"
          % (qa_pressure.THRESHOLD, len(pres_all), sum(r[0] for r in pres_all),
             len(pres_t6), sum(r[0] for r in pres_t6)))
    for cells, o3, o4, worst, name, hits in pres_all[:10]:
        print("  %-9s cells %2d  open3 %2d  open4 %2d  worst %.2f"
              % (name, cells, o3, o4, worst))
    # worst single decan: the most times one three-word frame repeats inside ONE decan of her column
    # (Main, 1 Jan 14:09). REPORTING ONLY, flagged at 3 or over. The column count says how many decans
    # share a run, which is a lane's work; this is the number a reader hears. It would have surfaced
    # en_m06's chals weeks ago. Every flagged register is printed - that is the point of the line.
    dfr = qa_decanframe.survey()
    dfr_over = [r for r in dfr if r["n"] >= qa_decanframe.FLAG]
    print("worst single decan (reporting only): one three-word frame repeating inside one decan of her "
          "column - %d of %d register(s) at %d or over, worst %d"
          % (len(dfr_over), len(dfr), qa_decanframe.FLAG, dfr[0]["n"] if dfr else 0))
    for r in dfr_over:
        print("  %-9s %dx %r in d%s %s.f of %d cells | any slot pooled in one decan %dx %r in d%s"
              % (r["name"], r["n"], r["run"], r["dec"], r["sec"], r["cells"],
                 r["pooled_n"], r["pooled_run"], r["pooled_dec"]))
    # WHOLE-FILE REPEATS (Main, 1 Jan 14:40): the same sentence in two slots of the same column. A line
    # that passes alone can still be wrong beside its neighbour - three en_m22 chals were verbatim copies
    # of that decan's own life cell, and two decans had a boost identical to the step. The per-decan dice
    # cannot see it (the cell it copies is already inside the ceiling) and neither can his-versus-hers (the
    # copy is inside her own column). Blocking on NEW repeats only; carried ones are held at the baseline.
    try:
        wd_base = common.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "wholedup_baseline.json"))
    except (OSError, json.JSONDecodeError):
        wd_base = {}
    wd_got = qa_wholedup.survey()
    # A CARD BEING WORKED ON IS THE ONE CARD WE CAN MAKE RIGHT AT NO COST (Main, 2 Jan 11:10). New-only
    # blocking stays, and a CARRIED repeat no longer passes when it sits on a card this tree touches: the
    # card is open anyway, a reader is most likely looking at it because it just changed, and the lane is
    # already in the file. Over the her-column job every card gets touched and comes out clean, so this
    # converges on the whole corpus without freezing it, and it never makes a card worse.
    wd_touched = {}
    try:
        _changed = subprocess.run(["git", "diff", "--name-only", _since, "--", "app/content"],
                                  cwd=common.ROOT, capture_output=True, text=True, timeout=20).stdout.split()
        for _rel in _changed:
            _m = re.match(r"^app/content/(en|ar|arz)_m(\d+)\.json$", _rel)
            if not _m:
                continue
            _name = "%s_m%02d" % (_m.group(1), int(_m.group(2)))
            _head = subprocess.run(["git", "show", "%s:%s" % (_since, _rel)], cwd=common.ROOT,
                                   capture_output=True, text=True, timeout=20)
            if _head.returncode != 0:
                continue
            try:
                _old = json.loads(_head.stdout)
            except ValueError:
                continue
            _now = files.get((_m.group(1), int(_m.group(2)))) or {}
            wd_touched[_name] = {str(k) for k in set(list(_old) + list(_now))
                                 if (_old.get(str(k)) or None) != (_now.get(str(k)) or None)}
    except (OSError, subprocess.SubprocessError):
        wd_touched = {}
    wd_new = 0
    wd_carried = 0
    wd_cross = 0
    wd_open = 0
    for name in sorted(wd_got):
        for g, dups in sorted(wd_got[name].items()):
            carried = (wd_base.get(name, {}).get(g) or {})
            for s in sorted(dups):
                decs = qa_wholedup.decans_of(dups[s])
                if len(decs) > 1:
                    wd_cross += 1   # reported, never blocking: a reader only ever sees one decan
                    continue
                if s in carried:
                    _open = decs & wd_touched.get(name, set())
                    if not _open:
                        wd_carried += 1
                        continue
                    wd_open += 1
                    problems.append("%s %s: the same sentence in two slots on a CARD TOUCHED IN THIS TREE "
                                    "(carried, not new) - %r at %s. The card is open anyway; fix it in this "
                                    "patch" % (name, g, s[:60], ", ".join(dups[s][:3])))
                else:
                    wd_new += 1
                    problems.append("%s %s: the same sentence in two slots - %r at %s"
                                    % (name, g, s[:60], ", ".join(dups[s][:3])))
    print("whole-file repeats: the same sentence in two slots of one column - LOWER IS BETTER - %d new "
          "same-decan (blocking), %d carried on a card this tree touches (blocking), %d carried elsewhere "
          "(baseline tools/wholedup_baseline.json), %d cross-decan (reported only)" % (
              wd_new, wd_open, wd_carried, wd_cross))
    ld = qa_leafdice.survey()
    print("  BOUNDARY, written down because every '0 of N' is read against it: this row does NOT block. The gate's "
          "only dice ceiling is lifetrait at %.2f, on the STRICT cut, and a cell AT the ceiling blocks (a value "
          "below it is skipped). Here, at or above the cut counts as over (>=, not >), so exactly 0.600 reads as over."
          % qa_lifetrait.CEILING)
    # THE PRONOUN ROW (Main, 1 Jan 17:22): a pronoun in her column is the fingerprint of a column converted from
    # his rather than written. It is a string match - no threshold, no tokeniser - and it is the one instance of the
    # fault that is unambiguous. It reports rather than blocks: across the 48 English registers it fires 4,052 times
    # and almost all of them are a third person in the scene, so the reader separates the three real defects from
    # the noise. The name field is excluded (card titles are third person by design).
    try:
        import qa_pronoun
        _pr = []
        for _p in sorted(glob.glob(common.content_path("en", 0).replace("_m00.json", "_m[0-9][0-9].json"))):
            _D = common.load(_p)
            _h = qa_pronoun.measure(_D)
            if _h:
                _pr.append((len(_h), os.path.basename(_p)[:-5], _h[0]))
        _pr.sort(reverse=True)
        print("")
        print("pronoun in her column (reporting, not blocking): %d hit(s) across %d English register(s) - almost "
              "all a third person in the scene, and the reader separates the converted cells from the noise. "
              "The name field is excluded; card titles are third person by design." % (
                  sum(n for n, _, _ in _pr), len(_pr)))
        for _n, _nm, _ex in _pr[:5]:
            print("  %-9s %3d  e.g. %s: %s" % (_nm, _n, _ex[0], (_ex[2] or "")[:70]))
    except (ImportError, OSError, json.JSONDecodeError):
        print("pronoun row: not available in this tree")
    # THE SCREEN BEHIND THE CERTIFICATION ROW (Main, 1 Jan 16:12). The cycle 48 lane's method, wired as the
    # pre-filter: each CELL scored against all 36 decans in its own language, own decan nearest or not. It decides
    # WHO HAS TO BE READ, never whether a register passes - certification stays a reader's judgement with a name
    # and a date. Routing, exactly as Main ruled: anything the screen puts at 3 or below goes straight to a FULL
    # 36-cell read; anything in the clear band still gets the six anchors. Nothing is certified on the number.
    try:
        import qa_decannear
        _screen = {}
        for _lang in ("en", "ar", "arz"):
            _dec = common.load(os.path.join(common.CONTENT, "%s_decans.json" % _lang))
            for _p in sorted(glob.glob(os.path.join(common.CONTENT, "%s_m[0-9][0-9].json" % _lang))):
                _first, _rank = qa_decannear.register(_p, _dec, _lang != "en")
                _screen[os.path.basename(_p)[:-5]] = (_first, _rank)
        _susp = sorted(n for n, (f, r) in _screen.items() if f <= 3)
        print("")
        print("decan screen (the pre-filter, not a verdict): %d register(s) at 3 or below - FAILED on the anchor read "
              "already done, no further read, they are rebuilds against DECAN_SHEET.md; %d in the clear band - each "
              "gets the six anchors, and a full 36-cell read only where the anchors disagree or a reader is unsure; "
              "nothing is certified on the number" % (len(_susp), len(_screen) - len(_susp)))
        for _n, (_f, _r) in sorted(_screen.items(), key=lambda kv: -kv[1][1])[:8]:
            print("  %-9s own decan nearest in %2d of 36, mean rank %5.1f  %s"
                  % (_n, _f, _r, "FAILED (anchor read done) - rebuild" if _f <= 3 else "six anchors"))
    except (ImportError, OSError, json.JSONDecodeError, KeyError):
        print("decan screen: not available in this tree (qa_decannear.py or a decans file missing)")
    # THE NAME SLOT IS THE ONE SLOT NO MEASURE READS (Main, 2 Jan 10:04). A register's NAME is the YEAR's
    # card and its ESSENCE is the DECAN's, and they come from different sources. A rebuild that fills both
    # from the decan sheet gets the name wrong, and every row in this file reads the body of the card, so
    # nothing here can see it: ar_m42 shipped at v727 with 36 names that were not translations of the
    # English while containment, dialect, duplications and openings all passed. So when a file differs from
    # HEAD, print its 36 names beside the English ones in card order. This is a READING, not a check - it
    # decides nothing - and it exists so the one slot nobody measures is put in front of a reader when the
    # file moves.
    try:
        for (_l, _c) in sorted(files):
            if _l == "en":
                continue
            _path = common.content_path(_l, _c)
            _rel = os.path.relpath(_path, common.ROOT)
            _old = subprocess.run(["git", "show", "HEAD:%s" % _rel], cwd=common.ROOT, capture_output=True,
                                  text=True, timeout=20)
            try:
                _now = open(_path, encoding="utf-8").read()
            except OSError:
                continue
            if _old.returncode != 0 or _old.stdout == _now:
                continue
            _en_path = common.content_path("en", _c)
            if not os.path.exists(_en_path):
                continue
            _en = common.load(_en_path)
            _data = files[(_l, _c)]
            print("name slot (a READING, not a check): %s_m%02d changed in this tree - its 36 names beside "
                  "the English ones, in card order. A name is the YEAR's card; an essence is the DECAN's, "
                  "and they come from different sources" % (_l, _c))
            for _dk in sorted([k for k in _data if k.isdigit()], key=int):
                _a = ((_data[_dk].get("name") or {}).get("m") or "")[:70]
                _e = (((_en.get(_dk) or {}).get("name") or {}).get("m") or "")[:60]
                print("  d%-2s EN %-60s | %s" % (_dk, _e, _a))
    except (OSError, subprocess.SubprocessError, ValueError):
        print("name slot: not available in this tree")

    # THE COVERAGE RATCHET AND THE CERTIFICATION REFUSAL (Main, 1 Jan 16:06 and 16:09). Both are wired here, after
    # the rows, so a ship that is worse on either coverage number or that lands on an uncertified register is
    # refused rather than printed. The baseline is re-derived after every ship so it can only fall.
    try:
        _cov_base = common.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "coverage_baseline.json"))
        _cov_files = _cov_base.get("files") or {}
    except (OSError, json.JSONDecodeError, AttributeError):
        _cov_files = {}
    _cov_new = _cov_worse = _cov_ok = 0
    # Which cards this tree REWRITES rather than edits: half or more of a card's leaves changed against HEAD.
    _rewritten = {}
    try:
        for _rel in (subprocess.run(["git", "diff", "--name-only", _since, "--", "app/content"],
                                    cwd=common.ROOT, capture_output=True, text=True, timeout=20).stdout.split()):
            _m = re.match(r"^app/content/(en|ar|arz)_m(\d+)\.json$", _rel)
            if not _m:
                continue
            _nm = "%s_m%02d" % (_m.group(1), int(_m.group(2)))
            _head = subprocess.run(["git", "show", "%s:%s" % (_since, _rel)], cwd=common.ROOT,
                                   capture_output=True, text=True, timeout=20)
            if _head.returncode != 0:
                continue
            try:
                _old_d = json.loads(_head.stdout)
            except ValueError:
                continue
            _now_d = files.get((_m.group(1), int(_m.group(2)))) or {}
            _set = set()
            for _dk in [k for k in _now_d if str(k).isdigit()]:
                def _leaves(o, acc):
                    if isinstance(o, dict):
                        for _v in o.values():
                            _leaves(_v, acc)
                    elif isinstance(o, list):
                        for _v in o:
                            _leaves(_v, acc)
                    elif isinstance(o, str):
                        acc.append(o)
                _a, _b = [], []
                _leaves(_old_d.get(_dk) or {}, _a)
                _leaves(_now_d.get(_dk) or {}, _b)
                _n = max(len(_a), len(_b), 1)
                _diff = sum(1 for i in range(min(len(_a), len(_b))) if _a[i] != _b[i]) + abs(len(_a) - len(_b))
                if _diff >= 0.5 * _n:
                    _set.add(_dk)
            _rewritten[_nm] = _set
    except (OSError, subprocess.SubprocessError):
        _rewritten = {}
    _sheet_cache = {}
    for _lng in ("en", "ar", "arz"):
        try:
            _sheet_cache[_lng] = common.load(os.path.join(common.CONTENT, "%s_decans.json" % _lng))
        except (OSError, ValueError):
            _sheet_cache[_lng] = {}
    for (lang, cycle), data in sorted(files.items()):
        name = "%s_m%02d" % (lang, cycle)
        rec = _cov_files.get(name)
        if not rec:
            continue
        det = qa_leafdice.coverage_detail(data, lang)
        over = sum(1 for v, a, b in det.values() if v >= 0.60)
        # THE LABEL WAS WRONG AND THE LANE CAUGHT IT (Main, 2 Jan 11:28). det carries two opening numbers: a is
        # the four-token run (OPEN_BLOCK) and b is the three-token run (OPEN_REPORT), and this row read b while
        # calling it four. The lane's cut said four = 0 and three = 10 on the same file and both were right.
        # So the two are now separate: op4 is the true four-token count, op3 the three-token one the baseline
        # has always recorded, and the row says which is which.
        op4 = sum(1 for v, a, b in det.values() if a)
        op3 = sum(1 for v, a, b in det.values() if b)
        worse_cells = [k for k, (v, a, b) in det.items()
                       if v >= 0.60 and round(v, 4) > round(float((rec.get("containment") or {}).get(k, -1)), 4) + 1e-9]
        # A REWRITTEN CARD IS RATCHETED ON THE REGISTER TOTAL, NOT CELL BY CELL (Main, 2 Jan 11:16). When a
        # card is rewritten the old card WAS the fault, and asking the new one to beat a broken baseline cell
        # by cell on a measure earned on different text refuses good cards for the rest of the job. So a cell
        # that rises on a rewritten card does not block on its own - but it is SPLIT AND COUNTED, because a
        # rise in containment is a cell moving TOWARD his column and that is a regression whatever the total
        # says, while a rise in the opening measure alone is not.
        _rw = _rewritten.get("%s_m%02d" % (lang, cycle), set())
        _rw_toward = []
        _rw_opening = []
        _improved = sum(1 for k, (v, a, b) in det.items()
                        if round(v, 4) < round(float((rec.get("containment") or {}).get(k, 2)), 4) - 1e-9)
        # A STEP OR ESSENCE TAKEN FROM THE SHEET IS CORRECT BY DESIGN (Main, 2 Jan 11:12). The sheet is the
        # source for those two slots, so a card that takes them from it can make the cell "rise" while being
        # exactly right, and a lane then has to argue its way out of a false positive - which is how a lane
        # stops trusting the row. So a risen step/essence cell whose text appears in its decan's sheet entry
        # is counted apart and does not block; anything else that rises still does.
        _sheet_rise = []
        if worse_cells:
            _dec = _sheet_cache.get(lang) or {}
            _keep = []
            for _k in worse_cells:
                _sec, _, _loc = _k.partition(" ")
                if _sec in ("step", "essence") and _loc.isdigit():
                    _entry = _dec.get(_loc) or {}
                    _blob = json.dumps(_entry, ensure_ascii=False)
                    _card = (data.get(_loc) or {})
                    _txt = []
                    if _sec == "step":
                        _txt = [((_card.get("detail") or {}).get("step") or {}).get(g) or "" for g in ("m", "f")]
                    else:
                        _txt = [((_card.get("detail") or {}).get("essence") or {}).get(g) or "" for g in ("m", "f")]
                    # The register's step is usually a SHORTENED form of the sheet's step, not a copy -
                    # "This week say the hard thing and then stay ten minutes" against "Say the hard thing
                    # and then stay in the room for ten minutes without defending it" - so the test is
                    # whether the cell's own words come from the sheet, not whether the strings are equal.
                    _ok = False
                    for _t in _txt:
                        _words = [w for w in re.findall(r"[A-Za-z']+", (_t or "").lower()) if len(w) >= 3]
                        if _words and sum(1 for w in _words if w in _blob.lower()) >= 0.8 * len(_words):
                            _ok = True
                    if _ok:
                        _sheet_rise.append(_k)
                        continue
                _keep.append(_k)
            _keep2 = []
            for _k in _keep:
                _loc = _k.partition(" ")[2]
                _dec = _loc.split(".")[0].split("[")[0]
                if _dec in _rw:
                    _old = float((rec.get("containment") or {}).get(_k, -1))
                    if round(det[_k][0], 4) > _old + 1e-9:
                        _rw_toward.append(_k)
                    else:
                        _rw_opening.append(_k)
                    continue
                _keep2.append(_k)
            worse_cells = _keep2
        if over > int(rec.get("over", 0)) or op3 > int(rec.get("opening4", 0)) or worse_cells:
            _cov_worse += 1
            problems.append("%s: coverage rose on a measure where LOWER IS BETTER (baseline "
                            "tools/coverage_baseline.json, the v699 record) - cells over 0.60: %d now vs %d "
                            "recorded; opening at THREE tokens: %d now vs %d recorded (the baseline's "
                            "opening4 key holds the three-token count - it was mislabelled four until 2 Jan "
                            "11:28); opening at four: %d now; %d cell(s) ROSE and %d FELL "
                            "of %d: rose %s" % (
                                name, over, int(rec.get("over", 0)), op3, int(rec.get("opening4", 0)), op4,
                                len(worse_cells), _improved, len(det),
                                ", ".join(sorted(worse_cells)[:6]))
                            + ((" [%s taken from the sheet, correct by design and not counted]"
                                % ", ".join(sorted(_sheet_rise))) if _sheet_rise else ""))
        else:
            _cov_ok += 1
        if _rw_toward or _rw_opening:
            print("  %s REWRITTEN CARD(S) %s - %d cell(s) rose, of which %d IN CONTAINMENT, toward his column "
                  "(%s) and %d on the opening measure alone (%s). A rise toward his column is the regression "
                  "that matters and it is named here rather than counted"
                  % (name, ", ".join("d%s" % d for d in sorted(_rw, key=int)),
                     len(_rw_toward) + len(_rw_opening), len(_rw_toward),
                     ", ".join(sorted(_rw_toward)[:6]) or "none", len(_rw_opening),
                     ", ".join(sorted(_rw_opening)[:6]) or "none"))
    # THE ACTOR LEAVING THE SENTENCE (Main, 2 Jan 11:25). A register can cut its containment by re-voicing her
    # column from "she does X" into "X is done", because an impersonal passive cannot share his words - it is
    # no longer a sentence about a person doing something. ar_m52 bought 484 cells of containment that way in
    # fifteen of twenty-five cards, and no row in this file would have said so. So the shape is counted per
    # register, per column, beside the containment number it flatters, and THE RULE IS: if containment fell and
    # this count ROSE, the patch is refused. Measured the way the read that found it was done: a definite noun
    # opening followed by a passive verb with the agent dropped, and separately the literal passive with
    # "by you" (منك), which the standing passive rule already forbids in English.
    _pas_rows = []
    _pas_block = []
    for (_l2, _c2) in sorted(files):
        if _l2 not in ("ar", "arz"):
            continue
        _nm2 = "%s_m%02d" % (_l2, _c2)
        _now_d = files[(_l2, _c2)]
        _old_d = {}
        try:
            _h = subprocess.run(["git", "show", "%s:app/content/%s.json" % (_since, _nm2)], cwd=common.ROOT,
                                capture_output=True, text=True, timeout=20)
            if _h.returncode == 0:
                _old_d = json.loads(_h.stdout)
        except (OSError, subprocess.SubprocessError, ValueError):
            _old_d = {}

        def _pas_shape(DD, g):
            imp = 0
            byyou = 0
            for _dk in [k for k in DD if str(k).isdigit()]:
                _t = ((((DD[_dk] or {}).get("detail") or {}).get("essence") or {}).get(g) or "").strip()
                if not _t:
                    continue
                _first = _t.split()[0]
                if _first.startswith("\u0627\u0644") and re.search(r"(^|\s)[\u064a\u062a]\u064f", _t):
                    imp += 1
                    if "\u0645\u0646\u0643" in _t:
                        byyou += 1
            return imp, byyou

        for _g in ("f", "m"):
            _n_imp, _n_by = _pas_shape(_now_d, _g)
            _o_imp, _o_by = _pas_shape(_old_d, _g) if _old_d else (0, 0)
            _rec2 = _cov_files.get(_nm2) or {}
            _cov_now = sum(1 for v, a, b in qa_leafdice.coverage_detail(_now_d, _l2).values() if v >= 0.60)
            _cov_then = int(_rec2.get("over", _cov_now))
            _pas_rows.append("%s|%s her %d/%d his %d/%d" % (_nm2, _g, _n_imp, _o_imp, _n_by, _o_by))
            if _g == "f" and _old_d and _n_imp > _o_imp and _cov_now < _cov_then:
                # TWO NUMBERS, NO CAUSE. They moved together; why is not this row's to say. A row that hands
                # over a theory dressed as a finding is how a good rebuild gets thrown away (Main, 2 Jan 11:27).
                _pas_block.append("%s: HER column went from %d to %d impersonal passive essences while "
                                  "containment went from %d to %d cells over 0.60. Both numbers moved and THE "
                                  "CAUSE IS NOT ESTABLISHED HERE - a passive cannot share his words, but a "
                                  "rebuild with the actor in the sentence can also cut containment, and ar_m52 "
                                  "did exactly that after its passives were repaired. So this is refused as an "
                                  "unexplained move, not as a proven cause: the lane says what the passives are "
                                  "doing in these cards, or gives the actor back" % (
                                      _nm2, _o_imp, _n_imp, _cov_then, _cov_now))
    _pas_risen = [r for r in _pas_rows if r.split()[2] != "her"]
    print("impersonal passives (Arabic registers): %d register-column pair(s) counted, %d refused as an "
          "unexplained move - LOWER IS BETTER; a containment FALL beside a passive RISE is reported with both "
          "numbers and no cause"
          % (len(_pas_rows), len(_pas_block)))
    for _b in _pas_block:
        problems.append(_b)
    print("coverage ratchet against tools/coverage_baseline.json (the v699 record): %d register(s) at or "
          "below their record, %d worse (refused). LOWER IS BETTER on both numbers: cells over containment "
          "0.60 and opening at four tokens are cells where his sentence survives in hers, so a FALL is the "
          "improvement and a RISE is the regression"
          % (_cov_ok, _cov_worse))
    # THE REACTION FLAG (Main, 2 Jan 2027). A her cost cell that opens on the room's reaction - a saying, an
    # accusation, a being-understood - instead of what the gift takes from her. It is a WORK LIST and never a
    # block: the price sometimes carries the room inside it legitimately. It prints here so that every ship
    # report carries the count before and after, and it decides nothing.
    try:
        import qa_reaction
        _rw = qa_reaction.counts()
        _parts = []
        for _label, _w in zip(("cost", "chals"), _rw):
            _cells, _file, _lang, _hits = _w
            _parts.append("%s net %s of %d, verdict %s" % (
                _label,
                " ".join("%s %d" % (l, _lang.get(l, (0, 0, 0))[1]) for l in ("en", "ar", "arz")),
                len(_cells),
                " ".join("%s %d" % (l, _lang.get(l, (0, 0, 0))[2]) for l in ("en", "ar", "arz"))))
        _worst = ", ".join("%s %d" % (w, n) for w, (n, t, v, l) in
                           sorted(_rw[1][1].items(), key=lambda kv: (-kv[1][0], kv[0]))[:3] if n)
        print("reaction flag (report, never blocking): %s - worst chals %s"
              % ("; ".join(_parts), _worst))
    except (ImportError, OSError, json.JSONDecodeError, KeyError, ValueError):
        print("reaction flag: not available in this tree")
    # THE INDEX CHECK (the cycle-6 lane, 2 Jan 2027). A theme that points at a cell that is not there renders
    # a blank challenge; a cell no theme points at renders under no heading. Nothing we ran looked at the
    # reference at all. This one BLOCKS: an out-of-range pointer is not "where to look", it is a fault.
    try:
        import qa_index
        _ifault = []
        _icards = 0
        for (lang, cyc), data in sorted(files.items()):
            for dk, v in (data or {}).items():
                det = (v or {}).get("detail") or {}
                if not isinstance(det, dict):
                    continue
                _icards += 1
                for kind, msg in qa_index.check_card(det):
                    _ifault.append("%s_m%02d d%s %s: %s" % (lang, cyc, dk, kind, msg))
        print("index check: %d theme reference fault(s) across %d card(s) - RANGE, DUPES, COVERAGE, NAME "
              "(blocking)" % (len(_ifault), _icards))
        for _m in _ifault[:8]:
            problems.append("index: " + _m)
    except (ImportError, OSError, json.JSONDecodeError, KeyError, ValueError):
        print("index check: not available in this tree")
    try:
        _creg2 = (common.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                           "decan_certification.json")).get("registers") or {})
    except (OSError, json.JSONDecodeError, AttributeError):
        _creg2 = {}
    _cert_block = [n for n, v in _creg2.items() if v.get("status") != "certified"]
    _cert_ship = [("%s_m%02d" % (lang, cyc)) for (lang, cyc) in sorted(files)
                  if ("%s_m%02d" % (lang, cyc)) in _cert_block]
    # THE READ IS ON THE BYTES, NOT ON THE REGISTER (Main, 1 Jan 17:37). A certification earned on one set of
    # sentences does not transfer to another set: the lane closed all four refusal classes on en_m06, and the
    # chals and half the traits are then new text, so the certified 36-of-36 no longer described the file it was
    # about to be attached to. So a certification records the sha256 of the file it was earned on, and a file whose
    # bytes differ from that sha is refused - not because it is bad, but because nobody has read THIS file yet.
    # The order is therefore fix everything the gate refuses, then the file is final, then the read, then ship.
    _cert_stale = []
    for _n, _v in sorted(_creg2.items()):
        _want = _v.get("bytes_sha256")
        if _v.get("status") != "certified" or not _want or "_m" not in _n:
            continue
        try:
            _lang, _cyc = _n.split("_m")
            _now = file_sha(_lang, int(_cyc))
        except (ValueError, KeyError):
            continue
        if not _now or _now == _want:
            continue
        _cert_stale.append((_n, _want, _now))
    # A DEMOTION, NOT A REFUSAL (Main, 1 Jan 17:42). Blocking a change to an uncertified register would stop the
    # partial corrections that reduce harm - ar_m49 and arz_m49 tonight were exactly that - so the ship goes
    # through and the LABEL does not survive the edit: the moment a certified register's bytes change, it stops
    # counting as good until a read records the new sha. Same principle as copy-only: never block the fix, never
    # let the label outrun the evidence. The record in the file stays as the history of what was read on which
    # bytes; the demotion is derived here, so it cannot go stale and cannot be forgotten.
    print("certification keyed to bytes: %d register(s) certified on a recorded sha, %d demoted (bytes changed, "
          "no read on these bytes yet)" % (len([1 for _v in _creg2.values() if _v.get("bytes_sha256")]),
                                           len(_cert_stale)))
    for _n, _want, _now in _cert_stale:
        print("  DEMOTED %-9s certified on %s, this file is %s - not certified on these bytes until a read "
              "records the new sha" % (_n, _want[:12], _now[:12]))
    print("certification refusal: %d register(s) in the tree are not certified; a change to any of them is refused "
          "until a reader certifies it (Main, 16:05: no certification, no ship)" % len(_cert_ship))
    # DECAN CERTIFICATION IS THE FIRST ROW (Main, 1 Jan 16:02). Every instrument tonight asked "is this cell the
    # same as another cell"; none asked "is this the card the reader was promised above it". A register written
    # from the cycle's animal scores clean on copy and is still the wrong card at every position - m45 and arz_m45
    # were the only two registers clean on both copy tests and m45 fails this. It cannot be scripted, so it is a
    # reader certification recorded per register, printed first, and required before any prose pass is dispatched.
    try:
        _cert = common.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "decan_certification.json"))
        _creg = _cert.get("registers") or {}
    except (OSError, json.JSONDecodeError, AttributeError):
        _creg = {}
    _cok = sorted(n for n, v in _creg.items() if v.get("status") == "certified")
    # THE COUNT FLATTERED THE TREE (Main, 1 Jan 17:28). Twenty-two registers were certified before this row
    # existed, and the finding that started the rebuild was that in 30 of 48 written cycles the decan was never
    # used - both cannot be true of the same book. A register certified on the copy measures alone was certified
    # on the wrong question, so it is marked copy-only in the file and counted separately here. The number of
    # registers actually good is the number that has passed a decan read. This changes no refusal: it stops a
    # number from being read as more than it is.
    _stale_names = {n for n, _w, _x in _cert_stale}
    _cdecan = sorted(n for n in _cok if (_creg[n].get("decan_tested") is True) and n not in _stale_names)
    _ccopy = sorted(n for n in _cok if (_creg[n].get("decan_tested") is not True) and n not in _stale_names)
    _cbad = sorted(n for n, v in _creg.items() if v.get("status") == "failed")
    _cmiss = sorted("%s_m%02d" % (lang, cyc) for (lang, cyc) in files if "%s_m%02d" % (lang, cyc) not in _creg)
    print("")
    print("decan certification (FIRST ROW, reader-certified, cannot be scripted): %d certified, %d failed, "
          "%d uncertified of %d registers" % (len(_cok), len(_cbad), len(_cmiss), len(files)))
    print("  certified on a DECAN READ (the only registers actually good): %d - %s"
          % (len(_cdecan), " ".join(_cdecan) or "none"))
    print("  certified on COPY ONLY, decan not tested: %d - %s"
          % (len(_ccopy), " ".join(_ccopy) or "none"))
    print("  certified: %s" % (" ".join(_cok) or "none"))
    print("  FAILED, written from the cycle's animal: %s" % (" ".join(_cbad) or "none"))
    print("  UNCERTIFIED, no prose pass may be dispatched to these and they do not ship: %d register(s)%s"
          % (len(_cmiss), (" - " + " ".join(_cmiss[:12]) + (" ..." if len(_cmiss) > 12 else "")) if _cmiss else ""))
    print("  BOTH FACTS ON ONE LINE, because a register can be certified and dirty or uncertified and clean - m45 "
          "is clean on both copy tests and fails the anchors, and that pair is what stops the next clean-and-wrong ship:")
    for _n in sorted(_creg, key=lambda n: (0 if _creg[n].get("status") == "failed" else 1, n))[:6]:
        _c = _creg[_n]
        print("    %-9s decans %-9s %s  (reader %s, %s)" % (
            _n, _c.get("status"), ("- " + _c.get("note")) if _c.get("note") else "", _c.get("reader"), _c.get("date")))
    # THE STOCK PHRASE (Main, 1 Jan 18:08) - REPORTED, NOT BLOCKING YET. The first version of this row fired 22,745
    # times, almost all of it grammatical scaffolding ("you know what the", "write down what you", "somebody will
    # tell you"): a four-word run with two content words is mostly the sentence doing its job, and the row measured
    # the language rather than the book's tics. That is the same failure as every other one today - the instrument
    # answering a question nobody asked - and it is why the row is a report until its filter can tell an image from
    # a construction. "The room went quiet" is the case that named the class; the filter has to keep it and drop
    # "you know what the", and it does not yet.
    try:
        import qa_stock as _qs
    except ImportError:
        _qs = None
    if _qs:
        _st = _qs.scan(files)
        print("")
        print("stock phrase, REPORTED (a four-word run with two or more content words in two or more decans of the "
              "same leaf type; life slots and remedy frames exempt) - %d run(s), the worst:" % len(_st))
        for _run, _where in _st[:10]:
            print("  %2dx %-12s %r" % (len(_where), sorted({w[1] for w in _where})[0], _run))
    # THE CROSS-DECAN ROW (Main, 1 Jan 17:43). Every dice in this tree compares his column against hers inside one
    # decan, and every duplicate check compares one slot against another slot inside one card. Not one compared
    # decan 11 against decan 33, so a block of text lifted from one decan to another left every instrument silent -
    # on en_m06 the blind reader found d11 carrying six of d33's seven challenges, reworded enough that no
    # threshold we own fires. This runs on the registers that CHANGED in this tree (it is 2 to 3 seconds per
    # register, so it is not a whole-book row), and a block of three or more cells naming the same other decan at
    # a mean of 0.50 or above blocks: a decan that tells the reader another decan's risks is the fault the whole
    # rebuild exists to remove.
    try:
        _st = subprocess.run(["git", "status", "--porcelain", "--", "app/content"], cwd=common.ROOT,
                             capture_output=True, text=True, timeout=20).stdout
        _changed = sorted({os.path.basename(ln.split()[-1])[:-5] for ln in _st.splitlines() if ln.strip()
                           and ln.split()[-1].endswith(".json")})
    except (OSError, subprocess.SubprocessError):
        _changed = []
    try:
        import qa_crossdecan
    except ImportError:
        qa_crossdecan = None
    if qa_crossdecan and _changed:
        print("")
        print("cross-decan (one decan against every other, same leaf type, same column) on the %d register(s) that "
              "changed: a block of %d or more cells naming the same other decan at a mean of %.2f or above blocks"
              % (len(_changed), qa_crossdecan.MIN_CELLS, qa_crossdecan.FLAG_MEAN))
        for _nm in _changed:
            if "_m" not in _nm:
                continue
            _lg, _cy = _nm.split("_m")
            try:
                _dd = common.load_content(_lg, int(_cy))
            except (OSError, json.JSONDecodeError, ValueError):
                continue
            _bl = qa_crossdecan.blocks(_dd, _lg)
            # A LIFT OR A SHARED FRAME (1 Jan 18:02): a block that shares no content words with the decan it
            # names is a sentence SHAPE, not subject matter - the chals-template fault, caught by its own row -
            # and it prints without blocking. Only a block that carries content across blocks.
            _allflag = [b for b in _bl if b[5] >= qa_crossdecan.FLAG_MEAN and b[6] >= 2]
            _frame = [b for b in _bl if b not in _allflag]
            # CARRIED LIFTS (Main, 2 Jan 05:06). This row only ever ran on files that changed, so the tree had never
            # been censused: a full sweep on 2 Jan found 123 lift blocks in 61 of 144 registers, worst 0.77. The
            # baseline records that population (tools/crossdecan_baseline.json). A block already in it is carried and
            # printed; only a block that is not blocks. The carried ones are a queue for the content lanes, not an
            # amnesty, and the count is printed on every run so the debt stays visible.
            try:
                _xbase = (common.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                   "crossdecan_baseline.json")) or {}).get("registers") or {}
            except (OSError, json.JSONDecodeError):
                _xbase = {}
            _carried_keys = {(c[0], c[1], int(c[2]), int(c[3])) for c in (_xbase.get(_nm) or [])}
            _carried = [b for b in _allflag if (b[0], b[1], b[2], b[3]) in _carried_keys]
            _flag = [b for b in _allflag if (b[0], b[1], b[2], b[3]) not in _carried_keys]
            print("  %-9s %d block(s) of %d+ cells: %d lift(s) blocked, %d carried from the 2 Jan census, "
                  "%d shared frame(s) reported%s"
                  % (_nm, len(_bl), qa_crossdecan.MIN_CELLS, len(_flag), len(_carried), len(_frame),
                     ("  lifts: " + ", ".join("%s d%d->d%d %s mean %.2f content %d" % (b[0], b[2], b[3], b[1], b[5], b[6])
                                              for b in _flag[:4])) if _flag else ""))
            for _g, _kind, _i, _j, _items, _mean, _content in _frame:
                print("    shared frame, not a lift: %s d%d->d%d %s, %d cell(s) at a mean of %.2f with %d content "
                      "word(s) shared" % (_g, _i, _j, _kind, len(_items), _mean, _content))
            # A BRIDGE HAS NO TWIN (1 Jan 18:04). The block rule needs three cells naming the same decan, so one
            # duplicated bridge slipped through it on the final bytes: d10 and d21 both opened "The quiet had to be
            # booked, and sometimes it was cancelled" at 0.56, and the file read clean because one cell is not a
            # block. A bridge is written once per card and has no legitimate twin, so a single pair at 0.50 blocks.
            # A SHARED SHAPE DOES NOT BLOCK; A REPEATED EVENT DOES (Main, 1 Jan 18:08). The three pairs this row
            # found on the synth bytes are two different events that end the same way ("came back years later") or
            # vocabulary ("a man who was not in the room") - shapes the world actually has. So the row reports.
            # The stock phrase inside them is the fault, and it is the repetition test's business, not this row's:
            # "the room went quiet" in d2 and d34 is the book clearing its throat.
            _bp = qa_crossdecan.bridge_pairs(_dd, _lg)
            if _bp:
                print("  %-9s %d bridge pair(s) at 0.50 or above (reported, not blocking - a shared shape is not a "
                      "repeated event; read them):" % (_nm, len(_bp)))
                for _bd, _bg, _bi, _bj, _bta, _btb in _bp[:6]:
                    print("    %.2f %s d%d / d%d: %r against %r" % (_bd, _bg, _bi, _bj, _bta[:70], _btb[:70]))
            for _g, _kind, _i, _j, _items, _mean, _content in _flag:
                problems.append("%s: BLOCK LIFT - %s column, %s, d%d against d%d, %d cell(s) at a mean of %.2f "
                                "sharing %d content word(s) - a decan carrying another decan's material"
                                % (_nm, _g, _kind, _i, _j, len(_items), _mean, _content))
    print("her leaf against his, same slot, dice >= %.2f, every leaf type (reporting only): %d register(s) "
          "with any leaf over" % (qa_leafdice.CUT, sum(1 for v in ld.values() if v["over"])))
    for name in sorted(ld, key=lambda n: -ld[n]["over"])[:12]:
        v = ld[name]
        print("  %-9s total %3d/%3d  worst %.2f at %s  | %s"
              % (name, v["over"], v["n"], v["worst"], v["at"],
                 "  ".join("%s %d/%d" % (t2, v["got"].get(t2, {}).get("over", 0), v["got"].get(t2, {}).get("n", 0))
                           for t2 in qa_leafdice.TYPES)))
    _names = sorted({os.path.basename(p)[:-5] for p in glob.glob(common.content_path("*", 0).replace("_m00.json", "_m[0-9][0-9].json"))})
    _ib = {n: qa_leafdice.identical_bridge(common.load_content(n.split("_m")[0], int(n.split("_m")[1])))
           for n in _names}
    _ib_bad = {n: v for n, v in _ib.items() if v[0]}
    _ib_full = {n: v for n, v in _ib.items() if v[0] == v[1]}
    print("identical bridge: her closing statement is his, character for character (FAULT, no exemption) - "
          "%d register(s) with any identical, %d leaf(s); %d register(s) identical in every decan, %d leaf(s)"
          % (len(_ib_bad), sum(v[0] for v in _ib_bad.values()), len(_ib_full), sum(v[0] for v in _ib_full.values())))
    for n in sorted(_ib_full, key=lambda n: -_ib_full[n][0])[:8]:
        print("  %-9s %d of %d decans identical" % (n, _ib_full[n][0], _ib_full[n][1]))
    _la = qa_lifeact.run(sorted(glob.glob(common.content_path("en", 0).replace("_m00.json", "_m[0-9][0-9].json"))))
    _lat = {"act": 0, "omission": 0, "other": 0}
    for _n, _c, _o in _la[0]:
        for _k in _lat:
            _lat[_k] += _c[_k]
    print("life cells end on an act or the named omission: act %d, named omission %d, neither %d "
          "(printed, never counted as a pass)" % (_lat["act"], _lat["omission"], _lat["other"]))
    print("her leaf against her OWN traits, every leaf type (reporting only): the COPY row finds the copy fault, "
          "this one finds the shape fault - a boost that restates a trait is a boost that is not an act")
    _all = []
    for (lang, cycle), data in sorted(files.items()):
        m = qa_lifetrait.measure_all(data, lang)
        _all.append(("%s_m%02d" % (lang, cycle), m))
    _tot = {}
    for _n, m in _all:
        for k, v in m.items():
            t = _tot.setdefault(k, {"over": 0, "n": 0, "notact": 0})
            t["over"] += v["over"]; t["n"] += v["n"]; t["notact"] += v["notact"]
    print("  TOTAL  " + "  ".join("%s %d/%d%s" % (k, _tot[k]["over"], _tot[k]["n"],
          " (%d not an act)" % _tot[k]["notact"] if k == "boosts" else "") for k in qa_lifetrait.LEAF_TYPES if k in _tot))
    for _n, m in sorted(_all, key=lambda x: -x[1].get("boosts", {}).get("over", 0))[:8]:
        b = m.get("boosts") or {}
        print("  %-9s boosts %3d/%d (%d not an act)  chals %d  bridge %d  life %d  essence %d  step %d"
              % (_n, b.get("over", 0), b.get("n", 0), b.get("notact", 0),
                 m.get("chals", {}).get("over", 0), m.get("bridge", {}).get("over", 0),
                 m.get("life", {}).get("over", 0), m.get("essence", {}).get("over", 0),
                 m.get("step", {}).get("over", 0)))
    print("dist: life cells one word apart (blocking) %s; two words apart (reported) %d"
          % ("".join(" %s %d%s" % (k, n, "" if w is None else " (recorded %d)" % int(w))
                     for k, n, w in sorted(dist_one)) or " none", dist_two))
    print("register: trait-slot prose share, cap %.0f%%; over it: %d%s"
          % (REGISTER_CAP, len(reg_over),
             "".join(" %s %.1f%%%s" % (k, v, "" if w is None else " (recorded %.1f)" % float(w))
                     for k, v, w in sorted(reg_over))))
    _arm_top = sorted(armirror_counts.items(), key=lambda x: -x[1])[:6]
    print("armirror: her cells that are his with the ending moved (ceiling per file, blocking) "
          "%d cell(s) across %d file(s)%s"
          % (armirror_total, len(armirror_counts),
             "".join(" %s %d (baseline %d)" % (k, n, int((armirror_base.get(k) or {}).get("cells") or 0))
                     for k, n in _arm_top)))
    print("essdup: essence repeating a trait in the same column (blocking on new) %s"
          % ("".join(" %s old %d new %d carried %d new %d fixed %d"
                     % (k, o, n, c, nh, f) for k, o, n, c, nh, f in sorted(essdup_over) if n) or " none"))
    print("sentdup: sentences served to both columns (blocking on new at 1.00; near-miss 0.85-0.99 runs on demand) %s"
          % ("".join(" %s old %d new %d carried %d new %d fixed %d"
                     % (k, o, n, c, nh, f) for k, o, n, c, nh, f, _nr in sorted(sentdup_over)) or " none"))
    for name, items in sentdup_items:
        for h, g in items:
            print("  identical: %s his d%s %s[%s] | her d%s %s[%s] | %s"
                  % (name, h[0], h[1], h[2], g[0], g[1], g[2], h[3]))
    for name, items in sentdup_nears:
        for h, g, d in items:
            print("  near %.2f: %s his d%s %s[%s] | her d%s %s[%s] | %s"
                  % (d, name, h[0], h[1], h[2], g[0], g[1], g[2], h[3]))
    # USECOPY (31 Dec, Main): detail.use and detail.cost are the two slots with the most words on a card,
    # and no dice in the book reads them - qa_copydice, qa_dup and qa_celloverlap walk traits, chals,
    # boosts and life, and the identical-cell check compares these two only for exact equality. So his
    # paragraph with one word moved is invisible. Measured at the standard cut (0.80, multiset dice, the
    # qa_copydice words). Reported as a number, never as a verdict: the slot is three years old and the
    # sweep that would fix a hit has not been scheduled.
    # BLOCKING AT 0.60 (Main, 2 Jan 05:04). The 0.80 cut was taken from the cell measure and applied to a 65-word
    # paragraph, where it means "identical or nothing": en_m40 d29 is his paragraph reworked and scores 0.76, so the
    # row printed zero for weeks over a real fault. The row now blocks at the cut the cells use, and prints the
    # shared-sentence count beside it - sentences of seven words or more appearing VERBATIM in both his and her
    # use/cost of the same decan, a number that needs no threshold. Both are carried against a per-file baseline
    # taken on 2 Jan BEFORE the row changed (tools/usecopy_baseline.json): existing debt passes at its recorded
    # value, and a file may not exceed it. The 0.80 symmetric pairs are still printed, reported and not blocking.
    try:
        _uc_base = (common.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "usecopy_baseline.json"))
                    or {}).get("registers") or {}
    except (OSError, json.JSONDecodeError):
        _uc_base = {}
    _uc_files = _uc_over = _uc_shared = _uc_over_carried = _uc_shared_carried = _uc_sym = 0
    _uc_rows = []
    for (lang, cycle), data in sorted(files.items()):
        if not qa_usecopy.has_slot(data):
            continue
        _uc_files += 1
        _name = "%s_m%02d" % (lang, cycle)
        _over = qa_usecopy.cut60(data, lang)
        _shared = qa_usecopy.shared_sentences(data, lang)
        _b = _uc_base.get(_name) or {}
        _b_over, _b_shared = _b.get("over", 0), _b.get("shared", 0)
        _uc_over += len(_over)
        _uc_shared += len(_shared)
        _uc_over_carried += min(len(_over), _b_over)
        _uc_shared_carried += min(len(_shared), _b_shared)
        _got = qa_usecopy.measure(data, lang)
        _uc_sym += len(_got["same"]) + len(_got["cross"])
        _uc_rows.append((_name, len(_over), _b_over, len(_shared), _b_shared,
                         max([p["dice"] for p in _got["same"] + _got["cross"]], default=0.0)))
        if len(_over) > _b_over:
            _w = max(_over, key=lambda x: x[2]) if _over else ("", 0, 0.0)
            problems.append("%s: %d use/cost cell(s) over the %.2f cut, baseline %d - worst %s d%s at %.2f"
                            % (_name, len(_over), qa_leafdice.CUT, _b_over, _w[0], _w[1], _w[2]))
        if len(_shared) > _b_shared:
            problems.append("%s: %d sentence(s) of %d+ words served to both columns in use/cost, baseline %d - %r"
                            % (_name, len(_shared), qa_usecopy.SHARED_MIN_WORDS, _b_shared, _shared[0][2][:80]))
    print("usecopy: use and cost, BLOCKING at %.2f against the 2 Jan baseline - %d cell(s) over (%d carried), "
          "%d shared sentence(s) of %d+ words (%d carried), in %d file(s) carrying the slot; at %.2f reported: "
          "%d pair(s)" % (qa_leafdice.CUT, _uc_over, _uc_over_carried, _uc_shared, qa_usecopy.SHARED_MIN_WORDS,
                          _uc_shared_carried, _uc_files, qa_usecopy.THRESHOLD, _uc_sym))
    for _r in sorted(_uc_rows, key=lambda r: (-(r[1] - r[2]), -(r[3] - r[4])))[:6]:
        if _r[1] or _r[3]:
            print("    %s: %d over 0.60 (baseline %d), %d shared (baseline %d), worst symmetric %.2f"
                  % _r)

    # NAMES AND PLACES (2 Jan 05:36, Main): a named person or a town in a reading is a stranger in the room, and
    # there is no legitimate case for it, so the answer is not a threshold but ZERO. Found from the live app, not
    # from a measure - a woman's 1968 card told her to go and tell Kamal. Blocking above tools/names_baseline.json,
    # taken on the served bytes BEFORE the row existed.
    # RELATIONS AND WEEKDAYS ARE A DIFFERENT STATUS ON PURPOSE (Main, 2 Jan 05:38): a relation is sometimes the
    # card's own work and a cell that needs a second person may say "the person who was there"; a week can be named
    # without a weekday and usually should be, but not always. A number that cannot tell a legitimate relation from
    # an assumed one must not be able to fail a register, so those two classes REPORT and never block.
    try:
        import qa_names
        _nm_base = (common.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "names_baseline.json"))
                    or {}).get("registers") or {}
        _nm_new = _nm_carried = _nm_gate_total = _nm_report_total = 0
        _nm_rows = []
        for (_lang, _cy), _data in sorted(files.items()):
            if _lang != "en":
                continue
            _n = "%s_m%02d" % (_lang, _cy)
            _hits = qa_names.scan(_data, _lang)
            if not _hits:
                continue
            _kinds = collections.Counter(h[0] for h in _hits)
            _gate_hits = _kinds.get("NAME", 0) + _kinds.get("PLACE", 0)
            _report_hits = _kinds.get("RELATION", 0) + _kinds.get("WEEKDAY", 0)
            _base_kinds = ((_nm_base.get(_n) or {}).get("by_kind") or {})
            _b = _base_kinds.get("NAME", 0) + _base_kinds.get("PLACE", 0)
            _nm_gate_total += _gate_hits
            _nm_report_total += _report_hits
            _nm_carried += min(_gate_hits, _b)
            if _gate_hits or _report_hits:
                _nm_rows.append((_n, _gate_hits, _b, _report_hits))
            if _gate_hits > _b:
                _nm_new += 1
                _first = [h for h in _hits if h[0] in ("NAME", "PLACE")][0]
                problems.append("%s: %d name/place hit(s), baseline %d - first: %r"
                                % (_n, _gate_hits, _b, _first[5][:70]))
        print("names: BLOCKING at zero new - named people and places %d (blocking), %d carried against the 2 Jan "
              "baseline; relations and weekdays %d REPORTED ONLY (a relation is sometimes the card's work, so that "
              "number must not be able to fail a register)%s"
              % (_nm_gate_total, _nm_carried, _nm_report_total,
                 (" | " + " ".join("%s %d/%d +%d reported" % r for r in sorted(_nm_rows, key=lambda r: -(r[1] + r[3]))[:8])) if _nm_rows else ""))
    except ImportError:
        print("names: qa_names not importable - row skipped")

    # BRIDGES (30 Dec): reported, never blocking. A bridge shared by both columns is the signature
    # of the coverage-campaign years, not a cause of anything - the twenty years at 36 of 36 are
    # exactly 1969-1988 and every modern year differs. Counted here so it stops being rediscovered.
    bridge_same = []
    for (lang, cycle), data in files.items():
        if len(data) < 2:
            continue
        same = 0
        total = 0
        for decan in data:
            br = data[decan].get("bridge") or {}
            if not isinstance(br, dict) or "m" not in br:
                continue
            total += 1
            if common.norm(br["m"]) == common.norm(br["f"]):
                same += 1
        if total and same:
            bridge_same.append(("%s_m%02d" % (lang, cycle), same, total))
    # A SHARED BRIDGE IS NOT A FAULT AND THIS ROW NO LONGER BLOCKS (Main, 2 Jan 05:49, on the evidence).
    # Six byte-identical bridges were read against the only question that matters - would a woman reading this alone
    # think it was written for somebody else - and not one of them puts her in a man's place: in every one the male
    # word is a third party in the scene (the person who talked, who left, who made the offer) while she is the one
    # watching, leaving or weighing. And 855 of the 871 shared decans contain no gendered word at all. A shared
    # bridge is invisible to the reader, who never sees the other column, exactly as a cross-year repeat is
    # invisible to the one reader who gets one year. So the row REPORTS and never blocks: it lists the shared decans
    # for a lane to skim during a rebuild. tools/bridges_baseline.json is kept as the record of where they are.
    print("bridges: her bridge identical to his - REPORTED, never blocking (a shared bridge is invisible to the "
          "reader; the fault would be a gendered one and six read showed none)%s"
          % ((" | " + " ".join("%s %d/%d" % (k, s, t) for k, s, t in sorted(bridge_same))) if bridge_same else ""))
    for key, items in sorted(register_items.items()):
        for loc, t in items:
            print("  register: %s %s %s" % (key, loc, t))
    print("floor: a column whose every decan opens on one three-word frame is a template "
          "(traits, chals, boosts only - the life sections carry a locative frame by design); "
          "%d column(s) in shipped years held at their recorded count" % len(floor_held))
    for line in floor_held:
        print("  floor held: " + line)

    # TARGET and GATE are two different verdicts and are printed as such:
    # GATE is regressions and hard problems only; TARGET is the nine-per-frame rule,
    # which most of the book is still over and which does not block a build.
    over = []
    for (lang, cycle), data in sorted(files.items()):
        if len(data) < 2:
            continue
        for g in qa_skel.COLUMNS:
            for section, best in qa_skel.top(data, 3, 1, g).items():
                if best and best[0][0] > FRAME_TARGET:
                    over.append((best[0][0], "%s_m%02d" % (lang, cycle), section, g, best[0][1]))
    over.sort(reverse=True)
    slots = {}
    for count, f, section, g, run in over:
        slots[section] = slots.get(section, 0) + 1
    by_lang = {}
    for count, f, section, g, run in over:
        by_lang[f.split("_")[0]] = by_lang.get(f.split("_")[0], 0) + 1
    print("")
    if over:
        print("TARGET: %d sections over nine%s"
              % (len(over), "".join(", %s %d" % (k, v) for k, v in sorted(by_lang.items()))))
        for count, f, section, g, run in over[:3]:
            print("        worst %d: %dx %r in %s %s.%s" % (over.index((count, f, section, g, run)) + 1,
                                                           count, run, f, section, g))
        print("        by slot: " + ", ".join("%s %d" % (k, v) for k, v in
                                              sorted(slots.items(), key=lambda t: -t[1])))
        mid = []
        for (lang, cycle), data in sorted(files.items()):
            if len(data) < 2:
                continue
            for g in qa_skel.COLUMNS:
                for section, best in qa_skel.top_mid(data, 3, 1, g).items():
                    if best:
                        mid.append((best[0][0], "%s_m%02d" % (lang, cycle), section, g, best[0][1]))
        mid.sort(reverse=True)
        if mid:
            print("        body of the sentence (runs past the first two words): worst is %dx %r in %s %s.%s"
                  % (mid[0][0], mid[0][4], mid[0][1], mid[0][2], mid[0][3]))
        print("        this is the work target, not a failure: most of the book is still over it")
        print("        note: a life.work / life.love / life.pressure frame repeated across all 36 decans "
              "is the section's own locative label by design (Main, 29 Dec 12:40) - it is reported "
              "here and is not a fault, in any language. The fault is the same body under the frame, "
              "which the copy detectors measure. No gate check reads this line.")
    else:
        print("TARGET: every section is at nine or under - the rotation is finished")

    # READ AND HELD (Main, 30 Dec 21:02). Three years - 1966, 1967, 1968 - were live as files and in
    # neither CYCLES nor complete.json, so the gate never read them. Reading them now surfaces their real
    # faults, and the ruling is that a year read and held at today's count is worth more than a year not
    # read. So a file may carry up to the number of problems recorded for it in tools/hold_baseline.json:
    # it is read, its debt is named with a number, and it cannot grow. A file not in that map is held to 0.
    hold = {}
    try:
        hold = common.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hold_baseline.json"))
    except (OSError, json.JSONDecodeError):
        hold = {}
    # A HOLD DIES WITH THE FILE IT WAS GRANTED ON (1 Jan 19:52). The entry for en_m42 was recorded at 30 problems
    # against sha 27a3bfc7 - the template year, before the rebuild - and it went on swallowing new problems in a
    # file that had been rewritten from end to end: the gate found 18 step-into-boost duplicates in the rebuilt file
    # and showed seven, because the first thirteen were absorbed by a debt named on bytes that no longer exist.
    # Same rule as the certification: an exemption is keyed to bytes, and a file whose bytes changed has not earned
    # it. An entry whose sha does not match the file on disk is void and prints as void.
    if hold:
        _void = []
        for _k in sorted(hold):
            _v = hold[_k]
            _sha = _v.get("sha") if isinstance(_v, dict) else None
            if not _sha or "_m" not in _k:
                continue
            try:
                _lg, _cy = _k.split("_m")
                _now = file_sha(_lg, int(_cy))
            except (ValueError, KeyError):
                continue
            if _now and _now != _sha:
                _void.append((_k, _sha, _now))
        for _k, _sha, _now in _void:
            print("HOLD VOID: %s was held at %d problem(s) measured against sha %s, and this file is %s - the debt "
                  "was named on bytes that no longer exist, so nothing is held for it"
                  % (_k, int(hold[_k].get("problems", 0) if isinstance(hold[_k], dict) else hold[_k]), _sha[:12],
                     _now[:12]))
            del hold[_k]
    if hold:
        kept = []
        seen = {}
        suppressed = []
        for prob in problems:
            fname = prob.split(" ")[0].split("|")[0].split(":")[0]
            if fname in hold:
                seen[fname] = seen.get(fname, 0) + 1
                if seen[fname] <= int(hold[fname].get("problems", 0) if isinstance(hold[fname], dict) else hold[fname]):
                    suppressed.append(prob)
                    continue
            kept.append(prob)
        dropped = len(problems) - len(kept)
        if dropped:
            def _held(k, v):
                n = v["problems"] if isinstance(v, dict) else v
                h = v.get("sha") if isinstance(v, dict) else None
                return "%s %d%s" % (k, n, (" (measured against sha %s)" % h[:12]) if h else "")
            print("read and held: %d problem(s) suppressed at their recorded count - %s"
                  % (dropped, ", ".join(_held(k, v) for k, v in sorted(hold.items()))))
            # A GATE THAT SAYS SEVEN WHEN IT MEANS THIRTY-SEVEN IS WORSE THAN NO GATE, BECAUSE IT IS BELIEVED
            # (Main, 1 Jan 19:54). Every suppressed problem is printed by register and by kind, so the number on
            # the verdict is never the whole story without the rest of it in the same place.
            import re as _re
            def _sig(x):
                x = _re.sub(r"\d+(?:\.\d+)?", "N", x)
                return _re.sub(r"'[^']*'|\"[^\"]*\"", "X", x)[:100]
            per = collections.Counter((x.split(" ")[0].split("|")[0].split(":")[0], _sig(x)) for x in suppressed)
            for (reg, sig), n in per.most_common(12):
                print("    %4d suppressed in %-8s %s" % (n, reg, sig))
        problems = kept

    # ACTS (1 Jan 00:36): the per-cell "last sentence is not an act" rule and its debt baseline are gone.
    # What replaces them is measured below, per slot, with the ratio printed.

    # THE TREE THE GATE RAN AGAINST, printed in the verdict (30 Dec). Three lanes tonight reported a clean
    # number measured on an older tree or an older rule - one of them gated all evening against eb594f1
    # while en_m21 had already been repaired. A sha in the output makes a stale tree visible in the report
    # instead of being discovered afterwards.
    try:
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=common.ROOT,
                              capture_output=True, text=True, timeout=15).stdout.strip()
        # The line used to assert a clean tree without asking: on 31 Dec it printed "(clean tree)" while
        # three tools baselines sat modified, because ship.py commits only the shipped paths and a patch
        # had left them behind. Say the number instead of the assertion.
        try:
            st = subprocess.run(["git", "status", "--porcelain"], cwd=common.ROOT,
                                capture_output=True, text=True, timeout=20).stdout
            n = len([ln for ln in st.splitlines() if ln.strip()])
            dirty = (" (%d file(s) modified)" % n) if n else " (clean tree)"
        except (OSError, subprocess.SubprocessError):
            dirty = " (tree state unread)"
    except (OSError, subprocess.SubprocessError):
        head, dirty = "unknown", ""
    print("gate ran on HEAD %s%s" % (head, dirty))
    # EVERY COUNT IS A SNAPSHOT OF A COMMIT, NOT A PROPERTY OF THE BOOK (Main, 1 Jan 16:41, from the name lane's
    # own re-measure: four of its numbers had moved because the tree moved under them while other lanes worked).
    # So the commit goes above the numbers rather than at the end of them, and a number quoted without it is a
    # number the next reader will compare against a different tree.
    print("every number below was measured at HEAD %s - quote the commit with the count, or the next reader "
          "compares two numbers from two trees" % head)

    if problems:
        for p in problems[:60]:
            print("  " + p)
        # THE LIST WAS CUT AT 60 AND THE CUT WAS SILENT (1 Jan 17:41). The gate printed "FAIL - 225 problem(s)" and
        # then the first sixty, so 165 problems were counted and never shown - including any appended late, such as
        # the certification row. A count a reader cannot open is a count they have to take on trust, and the whole
        # point of this gate is that nobody has to. The tail is grouped by signature so the output stays bounded and
        # every class of problem is at least visible with its size.
        if len(problems) > 60:
            import re as _re
            def _sig(s):
                s = _re.sub(r"\d+(?:\.\d+)?", "N", s)
                return _re.sub(r"'[^']*'|\"[^\"]*\"", "X", s)[:110]
            _groups = collections.Counter(_sig(p) for p in problems[60:])
            print("  and %d more problem(s) not listed above - grouped by kind, largest first:" % (len(problems) - 60))
            for _s, _n in _groups.most_common(20):
                print("    %4d x %s" % (_n, _s))
            if len(_groups) > 20:
                print("    ... and %d further kind(s); the whole list is written to /tmp/gate-problems.txt" %
                      (len(_groups) - 20))
        try:
            with open("/tmp/gate-problems.txt", "w", encoding="utf-8") as _fh:
                _fh.write("\n".join(problems) + "\n")
        except OSError:
            pass
        print("GATE: FAIL - %d problem(s) shown%s; nothing may ship from this tree (all of them in "
              "/tmp/gate-problems.txt)"
              % (len(problems), (", %d suppressed by a hold" % dropped) if 'dropped' in dir() and dropped else ""))
        if args.save_base:
            saved = write_base(files, base)
            print("baseline saved: %d files - the reference now includes these problems" % saved)
        stop("%d content problems" % len(problems))

    os.makedirs(OUT, exist_ok=True)
    for (lang, cycle), data in files.items():
        with open(os.path.join(OUT, "%s_m%d.json" % (lang, cycle)), "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=1)
    shutil.copyfile(os.path.join(common.CONTENT, "dates.json"), os.path.join(OUT, "dates.json"))

    if args.version:
        if not re.match(r"^aow-app-v\d+$", args.version):
            stop("bad version string %r" % args.version)
        sw = os.path.join(common.ROOT, "app", "sw.js")
        with open(sw, encoding="utf-8") as fh:
            text = fh.read()
        new = re.sub(r"const V='[^']*'", "const V='%s'" % args.version, text, count=1)
        if new == text:
            stop("sw.js has no version constant to bump")
        with open(sw, "w", encoding="utf-8") as fh:
            fh.write(new)

    if args.save_base:
        print("baseline saved: %d files" % write_base(files, base))
    else:
        print("baseline unchanged (pass --save-base to re-derive it)")
    print("GATE: pass - %d content files, %d dates%s - nothing regressed. This is not a "
          "statement that the years are clean; see TARGET above."
          % (len(files), len(dates), (", " + args.version) if args.version else ""))
    print("build ok: %d content files, %d dates%s" % (
        len(files), len(dates), (", " + args.version) if args.version else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
