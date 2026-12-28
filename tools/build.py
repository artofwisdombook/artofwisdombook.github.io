"""Assemble and validate the app content, then set the service-worker version.

usage: build.py [--version aow-app-vNNN]

Reads app/content/*.json, validates structure, writes out/content/*.json and,
when --version is given, writes that version into app/sw.js. Prints "build ok"
or "build stopped: <reason>" and exits non-zero on a stop.
"""
import argparse
import json
import os
import re
import shutil
import sys

import common
import qa_join
import qa_skel
import qa_text

OUT = os.path.join(common.ROOT, "out", "content")
# the work target: no single 3-word frame should open more than nine decans
# of a section in a finished year. Reported, not enforced - a year in the queue
# is above it and still ships.
FRAME_TARGET = 9


# A passive whose agent is the reader ("gets doubted by you", "will be missed by you")
# is the shape that makes English read as a translation. Hard failure in the English files.
_BY_PART = (r"(?:[a-z]{3,}ed|[a-z]{3,}en|[a-z]{3,}wn|built|sent|kept|held|told|made|done|said|"
            r"seen|shown|taken|given|written|known|left|brought|found|put|cut|set|read|heard|"
            r"felt|meant|paid|laid|led|met|won|lost|sold|stood|understood|broken|spoken|chosen|"
            r"frozen|driven|eaten|fallen|forgotten|gotten|hidden|risen|shaken|stolen|sworn|torn|"
            r"worn|beaten|bitten|blown|drawn|flown|grown|thrown|gone)")
BY_YOU = re.compile(
    r"\b(?:is|are|was|were|be|been|being|am|get|gets|getting|got|gotten)\s+"
    r"(?:not\s+)?(?:[\w']+ly\s+)?" + _BY_PART + r"\s+by\s+you\b", re.I)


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
    if lang == "en":
        problems.extend(check_imperative(block, where))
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
    for field in ("image", "essence", "step"):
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version")
    ap.add_argument("--save-base", action="store_true",
                    help="rewrite tools/skel_baseline.json from the current tree; "
                         "run only when the reference is deliberately re-derived")
    args = ap.parse_args()

    problems = []
    files = {}
    for lang in common.LANGS:
        for cycle in common.CYCLES:
            path = common.content_path(lang, cycle)
            if not os.path.exists(path):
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

    # section skeletons: no section may let more than 8 decans share any 4-word run.
    # Cycles already listed in complete.json are reported but not gated: they are
    # live content and cannot be rewritten by a build. New cycles are gated.
    shipped = set()
    try:
        comp = common.load(os.path.join(common.CONTENT, "complete.json"))
        for lang, cycles in comp.items():
            for c in cycles:
                shipped.add((lang, int(c)))
    except (OSError, json.JSONDecodeError):
        pass
    base = qa_skel.load_base()
    regressions = []
    for (lang, cycle), data in files.items():
        if len(data) < 2:
            continue
        prev = base.get("%s_m%02d" % (lang, cycle), {})
        for g in qa_skel.COLUMNS:
            sk = qa_skel.measure(data, 4, g)
            sk3 = qa_skel.measure(data, 3, g)
            for section, info in sk3.items():
                key = "%s.%s" % (section, g)
                was = prev.get(key)
                if was is not None and info["count"] > was:
                    regressions.append("%s_m%d %s: 3-word runs %d -> %d (%r)" % (
                        lang, cycle, key, was, info["count"], info["run"]))
            for section, info in sk.items():
                if info["count"] > qa_skel.MAX_SHARED and (lang, cycle) not in shipped:
                    problems.append("%s_m%d %s.%s: %d decans share %r (cap %d)" % (
                        lang, cycle, section, g, info["count"], info["run"], qa_skel.MAX_SHARED))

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

    if regressions:
        for r in regressions:
            print("  regression: " + r)
        problems.append("%d three-word regressions" % len(regressions))
    # join / punctuation: no line may carry two words run together, start
    # lower-case, or end without punctuation
    for (lang, cycle), data in files.items():
        for decan, block in data.items():
            for sub, text in qa_join.cells(block, "/d%s" % decan):
                for msg, kind in qa_join.check(text, bool(qa_join.LABEL.search(sub)), None):
                    if kind != "suspect":
                        problems.append("%s_m%d %s: %s" % (lang, cycle, sub, msg))
                if lang == "en":
                    for m in BY_YOU.finditer(text):
                        problems.append("%s_m%d %s: passive with the reader as agent %r"
                                        % (lang, cycle, sub, m.group(0)))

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
    else:
        print("TARGET: every section is at nine or under - the rotation is finished")

    if problems:
        for p in problems[:60]:
            print("  " + p)
        print("GATE: FAIL - %d problem(s); nothing may ship from this tree" % len(problems))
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
