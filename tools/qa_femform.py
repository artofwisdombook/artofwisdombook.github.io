#!/usr/bin/env python3
"""femform - her Arabic verb must be feminine. The fault a reader sees before any count does.

THE FAULT (the 1990 lane, ar_m50, 1 Jan 11:50): her column carried masculine and plural verb forms where the
feminine belongs - "تتركن العمل يمشي وتسكتين", "لا تتركن" four times, "تترك الورقة في يده" - seven lines in one
file, corrected to تتركين and لا تتركي. The same fault shipped in ar_m19 and was repaired at v658. The Arabic was
written once and the feminine ending applied unevenly.

THE THREE RULES, in the lane's own words - do not invent a variant:
  1. the FIRST WORD of the line starts with ت and ends with ن but not with ين, on a second-person line. The
     ending test is what makes it usable: ترتيب، تغيير and طريق start with ت and are nouns, and a first-letter
     test alone flags half the register. The lane learned that by counting ترتيب as a verb.
  2. لا + a word starting with ت and ending in ن but not ين - the jussive, which takes ي in the feminine:
     لا تتركي، لا تكملي، لا تنسي.
  3. the imperative - a bare command where the feminine adds ي: قول، اعمل، اسأل، خذ، امش. Her life cells already
     use قولي and اعملي, so a bare قول in her column is the fault.

**Report the line, not just the count.** The fix is one letter and the reader sees it before any measure does; a
number tells nobody which sentence to open. Print-only: nothing here blocks yet.

Usage: python3 tools/qa_femform.py [--file ar_m50] [--json]
"""
import glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

DIA = re.compile(r"[\u064b-\u0652\u0670\u0640]")
TRANS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})
TOK = re.compile(r"[\u0621-\u064A\u064B-\u0652]+")

# A bare command where the feminine adds ي. Deliberately short: only forms the lane named plus the ones its own
# report showed, because a longer list of guesses is a second instrument with its own errors.
BARE_IMPERATIVE = set("""اعمل اسأل خذ امش اكتب اسمع""".split())
# AN ATTACHED OBJECT PRONOUN MAKES A NEGATIVE INDICATIVE, NOT A JUSSIFF (Main, 2 Jan 09:43). "لا تحبّهن" is
# "women she does not like": the ن the rule sees is the pronoun هن, not the jussive marker, and the sentence is
# correct. The rule changes, the sentence does not - a writer who bends the Arabic to satisfy an instrument
# leaves a fault nobody can see. كن is deliberately NOT in the list: "لا تتركن" ends in كن and IS the fault.
OBJ_SUFFIX = ("هما", "هن", "هم", "ها", "ني", "نا", "ه")


def carries_object_pronoun(w):
    """True when the ending the rule reads is an attached object pronoun, not a jussive marker."""
    for suf in OBJ_SUFFIX:
        if w.endswith(suf) and len(w) - len(suf) >= 3 and w.startswith("ت"):
            return True
    return False
# قول is NOT in that list, and تمن is not a verb at all. Both are the trap the lane hit with ترتيب: قول opens
# seven lines of ar_m16 as a verbal noun ("saying the sentence ... equals money") and تمن is ثمن, the price,
# written with ت in Egyptian. A first-letter or bare-form test flags them; a reader does not.
NOT_A_VERB = set("""تمن قول""".split())


def norm(w):
    return DIA.sub("", w).translate(TRANS)


def lines(D):
    """Every her-side line with a path, so a finding can be opened."""
    out = []
    for dec in sorted([k for k in D if str(k).isdigit()], key=int):
        det = (D[dec] or {}).get("detail") or {}
        ess = (det.get("essence") or {}).get("f")
        if isinstance(ess, str):
            out.append((dec, "essence", ess))
        for sec in ("traits", "chals", "boosts"):
            for i, cell in enumerate(det.get(sec) or []):
                v = (cell or {}).get("f")
                if isinstance(v, str) and v.strip():
                    out.append((dec, "%s[%d]" % (sec, i), v))
        life = det.get("life") or {}
        for slot in ("work", "love", "pressure"):
            v = (life.get(slot) or {}).get("f")
            if isinstance(v, str) and v.strip():
                out.append((dec, "life." + slot, v))
        for key in ("bridge",):
            v = (D[dec].get(key) or {}).get("f")
            if isinstance(v, str) and v.strip():
                out.append((dec, key, v))
    return out


def scan(text, lang="ar"):
    """[(rule, word, sentence)] for one line."""
    hits = []
    for sentence in re.split(r"(?<=[.!?؟])\s+", text.strip()):
        toks = TOK.findall(sentence)
        if not toks:
            continue
        first = norm(toks[0])
        if first in NOT_A_VERB:
            first = ""
        if first and first.startswith("ت") and first.endswith("ن") and not first.endswith(("ين", "ون")):
            # the dual ends in ان and is third person in most of these lines, so it is its own bucket and a
            # reader decides: تجلسان is "the two of them sit", not "you women sit".
            hits.append(("1b dual" if first.endswith("ان") else "1 first-word", first, sentence))
        for i, t in enumerate(toks[:-1]):
            n = norm(t)
            if n == "لا":
                nxt = norm(toks[i + 1])
                # RULE 4 (Main, 1 Jan 12:11): a prohibition built as لا + ت...ين instead of the feminine jussive
                # لا + ...ي. "لا تخجلين أن تسألي" and "لا تنتظرين أحدًا" read as indicative where a prohibition
                # is meant. Rule 2 catches لا + ت...ن and the ي ending hides this one, so it needs its own rule.
                # Only a DIRECT prohibition. "الناس سيقولون إنك لا تصدقين أحدًا" is reported speech about her,
                # not a command to her, and a rule that cannot tell the two apart flags half the register.
                reported = any(w in sentence for w in ("سيقال", "سيقولون", "يقولون", "تقولين إنك"))
                if (nxt.startswith("ت") and nxt.endswith("ين") and not reported
                        and (i == 0 or norm(toks[i - 1]) not in ("ان", "انك", "لان", "كان"))):
                    hits.append(("4 prohibition", nxt, sentence))
                if (nxt.startswith("ت") and nxt.endswith("ن") and not nxt.endswith(("ين", "ون", "ان"))
                        and nxt not in NOT_A_VERB and not carries_object_pronoun(nxt)):
                    hits.append(("2 jussive", nxt, sentence))
                if lang == "ar" and nxt in BARE_IMPERATIVE:
                    hits.append(("3 imperative", nxt, sentence))
        if lang == "ar" and first in BARE_IMPERATIVE:
            # MSA only. In Egyptian the bare form is often the imperative for both genders - خلي، سيب، بص are
            # neutral there - so the rule that catches قول in MSA flags half the Egyptian register by mistake.
            hits.append(("3 imperative", first, sentence))
    return hits


def scan_data(D, lang):
    """[(decan, where, rule, word, sentence)] for one file's her column - what the gate calls."""
    out = []
    for dec, where, text in lines(D):
        for rule, word, sentence in scan(text, lang):
            out.append((dec, where, rule, word, sentence))
    return out


def main(argv):
    only = argv[argv.index("--file") + 1] if "--file" in argv else None
    rows = []
    for path in sorted(glob.glob(os.path.join(common.CONTENT, "*_m*.json"))):
        base = os.path.basename(path)
        lang = base.split("_")[0]
        if lang not in ("ar", "arz"):
            continue
        if only and not base.startswith(only):
            continue
        D = json.load(open(path, encoding="utf-8"))
        found = []
        for dec, where, text in lines(D):
            for rule, word, sentence in scan(text, lang):
                found.append({"file": base, "decan": dec, "where": where, "rule": rule,
                              "word": word, "sentence": sentence})
        rows.extend(found)
    if "--json" in argv:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    by_file = {}
    for r in rows:
        by_file.setdefault(r["file"], []).append(r)
    print("%-14s %6s  %s" % ("file", "lines", "rules"))
    for f, rs in sorted(by_file.items(), key=lambda kv: -len(kv[1])):
        rules = {}
        for r in rs:
            rules[r["rule"]] = rules.get(r["rule"], 0) + 1
        print("%-14s %6d  %s" % (f, len(rs), ", ".join("%s %d" % kv for kv in sorted(rules.items()))))
    print("\ntotal %d line(s) across %d file(s) - print-only, nothing blocks" % (len(rows), len(by_file)))
    print("the lines themselves:")
    for r in rows[:80]:
        print("  %-12s d%-2s %-12s %-13s %s | %s" % (r["file"], r["decan"], r["where"], r["rule"], r["word"],
                                                     r["sentence"][:80]))


if __name__ == "__main__":
    main(sys.argv[1:])
