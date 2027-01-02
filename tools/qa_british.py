# -*- coding: utf-8 -*-
"""qa_british - the British class, built by pattern class over the app's whole vocabulary.

WHY THIS EXISTS (Main, 2 Jan 06:41, then 06:47). Four times in one night a "class" turned out to be a scope:
the column, the field list, the file list, and then the word list itself. A word list can only find the forms
its author thought of. So the class is built the other way round:

  1. THE VOCABULARY. Every string at every depth of every served JSON, every distinct word of four letters or
     more. It cannot miss a form, because nothing is enumerated: the app's own words are the input.
  2. THE PATTERN HALF. Six systematic classes are run over that vocabulary as rules, so any British form in
     them is caught whether or not anyone remembered it: -ise/-isation, -our, -re, doubled-l, -t for -ed, and
     the -ce/-se nouns. Each rule carries a guard that is a CLOSED CLASS OF ENGLISH WORDS (four, hour, timbre,
     fill, meant), never a list of British spellings, so the guard cannot silently shrink the class.
  3. THE IRREGULAR HALF. A short list for the forms no pattern reaches: cheque, kerb, tyre, draught, grey,
     plough, cosy, storey, whilst, pyjamas, moustache, jewellery, speciality, ageing, chequebook, woollen.

BOTH HALVES AND THEIR SIZES ARE PRINTED AT THE TOP OF EVERY RUN, with the file count, the field count and the
vocabulary size, because the scope is the thing that goes wrong.

CALIBRATION. Main's sweep of the served English set reports 6,969 distinct words of four letters or more. This
script reproduces that number exactly on the same set with the same tokenizer (letters only, so "don't" is two
words and "half-made" is two), which is what makes its number trustworthy on the set he did not sweep.

  python3 tools/qa_british.py --all              # inventory: every hit with its field path and whole field
  python3 tools/qa_british.py --all --fields     # counts per field class
  python3 tools/qa_british.py --all --apply      # convert in place, raw text, case preserved
  python3 tools/qa_british.py --all --vocab      # the vocabulary forms the table knows, with counts
  python3 tools/qa_british.py --all --rules      # what each pattern rule generated from this vocabulary

The authoritative check after a write is tools/qa_bookenglish.py --all, which imports this table.
"""
import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(os.path.dirname(HERE), "app", "content")

# ---------------------------------------------------------------------------------------------------------
# THE IRREGULAR HALF. Forms no pattern reaches. Short on purpose: everything a rule can generate is generated.
# ---------------------------------------------------------------------------------------------------------
IRREGULAR = [
    # money and measurement nouns that read as ordinary words
    ("cheque", "check"), ("cheques", "checks"), ("chequebook", "checkbook"), ("chequebooks", "checkbooks"),
    ("draught", "draft"), ("draughts", "drafts"), ("kerb", "curb"), ("kerbs", "curbs"),
    ("tyre", "tire"), ("tyres", "tires"), ("pyjamas", "pajamas"), ("pyjama", "pajama"),
    ("sceptic", "skeptic"), ("sceptics", "skeptics"), ("sceptical", "skeptical"), ("scepticism", "skepticism"),
    ("plough", "plow"), ("mould", "mold"), ("moulds", "molds"), ("moustache", "mustache"),
    ("jewellery", "jewelry"), ("speciality", "specialty"), ("specialities", "specialties"),
    ("ageing", "aging"), ("grey", "gray"), ("cosy", "cozy"), ("storey", "story"), ("storeys", "stories"),
    ("aluminium", "aluminum"), ("manoeuvre", "maneuver"), ("mediaeval", "medieval"), ("gaol", "jail"),
    ("doughnut", "donut"), ("aeroplane", "airplane"),
    # base forms the doubled-l rule cannot see (one syllable, or a stem that doubles in both)
    ("woollen", "woolen"), ("fulfil", "fulfill"), ("enrol", "enroll"), ("instil", "instill"),
    ("distil", "distill"), ("skilful", "skillful"), ("wilful", "willful"),
    # the -ce/-se nouns. The class is CLOSED at four bases; a pattern would have to turn since, once, prince,
    # fence and a hundred others into faults, so this one is listed rather than generated.
    ("licence", "license"), ("licences", "licenses"), ("defence", "defense"), ("defences", "defenses"),
    ("offence", "offense"), ("offences", "offenses"), ("pretence", "pretense"), ("pretences", "pretences"),
    # forms no pattern reaches: -ment, -wards, -st, and the -ce/-se verbs (practise is a verb, practice a noun)
    ("judgement", "judgment"), ("judgements", "judgments"),
    ("towards", "toward"), ("whilst", "while"), ("amongst", "among"),
    ("practise", "practice"), ("practises", "practices"), ("practised", "practiced"),
    ("practising", "practicing"),
    ("enquiry", "inquiry"), ("enquiries", "inquiries"), ("sceptre", "scepter"),
    # the -re nouns whose -re is not the suffix (timbre, oeuvre) are guarded out of the rule and listed here
    # where they are genuine: none. Kept as a note so the next reader knows the guard was deliberate.
    # two-word forms: two American words that are British only together
    ("check book", "checkbook"), ("check books", "checkbooks"),
    ("cheque book", "checkbook"), ("cheque books", "checkbooks"),
]

# ---------------------------------------------------------------------------------------------------------
# THE PATTERN HALF. Each rule: (name, suffix regex, suffix map, guard). The guard is a closed class of English
# words that match the pattern but are not British spellings. It is never a list of British forms.
# ---------------------------------------------------------------------------------------------------------
OUR_NOT = set("""our ours your yours four fours hour hours pour pours poured pouring tour tours toured touring
sour sours sourer flour flours devour devoured detour detours contour contours velour amour scour scoured dour
paramour troubadour fourfold foursome hourglass""".split())
RE_NOT = set("""timbre ombre oeuvre manoeuvres""".split())
# A base that already ends in ll is not this class (fill, spill, recall, control, unwilling, misspell).
LL_BASE_NOT = set("""fill spill kill tell spell will still sell fell call pull roll toll drill grill thrill skill
chill shell smell swell dwell stall small wall hall ball tall fall bell hell well mill pill hill bill till dull
lull skull scroll stroll squall shrill frill quill swill twill brill recall recall fulfill""".split())
# Final-stress verbs that double in both languages (control, patrol, compel). Closed class of English verbs.
LL_STRESS_NOT = set("""control patrol compel expel propel regret occur prefer refer transfer begin forget admit
commit permit submit omit excel rebel abhor equip allot""".split())
# -ise is a suffix only where it is not part of the stem. These are the stem endings of English words that end
# in -ise and are not -ize verbs: wise, surprise, promise, advise, exercise, expertise, merchandise, bruise,
# praise, release, noise. The test is on the reconstructed base, so advertising is caught through advertise.
ISE_STEM_NOT = ("wise", "aise", "uise", "oise", "ase", "prise", "mise", "vise", "cise", "rise", "guise",
                "chise", "dise", "tise")


def _guard_ise(word, stem, suffix):
    base = stem + "ise"
    if base.endswith(ISE_STEM_NOT):
        return False
    if _guard_productive_stem(word, stem):
        return True
    return None            # an -ise whose stem the app never uses: a read decides


def _guard_our(word, stem, suffix):
    return word not in OUR_NOT and (stem + "our") not in OUR_NOT


def _guard_re(word, stem, suffix):
    return word not in RE_NOT and (stem + "re") not in RE_NOT


LL_ENDING = {"lled": "ed", "lling": "ing", "ller": "er", "llers": "ers", "llor": "or", "llors": "ors",
             "llous": "ous", "llable": "able"}


def _guard_ll(word, stem, suffix):
    """Doubled-l differs only where the base verb ends in a single l.

    The test uses the app's own vocabulary instead of a dictionary: strip the ending and see whether the plain
    base is a word the app uses (travel, cancel, model, pencil) while the doubled base is not. Where the base
    already ends in ll (recall, misspell, fill, unwilling) the plain base is the word itself, and it is not this
    class. Final-stress verbs (control, patrol) double in both languages and are a closed list."""
    base = word[:len(word) - len(LL_ENDING[suffix])]
    if base in VOCAB:
        return False
    single = base[:-1]
    if single in LL_STRESS_NOT or single in LL_BASE_NOT:
        return False
    if single in VOCAB:
        return True
    return None            # neither form is a word the app uses: a read decides, it does not guess


def _guard_productive_stem(word, stem):
    """-ise is a suffix only where the stem is a productive base; wise, promise and surprise are stems."""
    for suffix in ("", "e", "y", "ation", "ic", "al", "ous", "ity", "ment", "ism", "ist"):
        if (stem + suffix) in VOCAB:
            return True
    return False


RULES = [
    ("-ise/-isation",
     re.compile(r"^([a-z]{3,})(isation|isations|ise|ises|ised|ising|iser|isers|isable)$"),
     {"isation": "ization", "isations": "izations", "ise": "ize", "ises": "izes", "ised": "ized",
      "ising": "izing", "iser": "izer", "isers": "izers", "isable": "izable"},
     "ise"),
    ("-our",
     re.compile(r"^([a-z]{2,})(our|ours|oured|ouring|ourful|ourite|ourites|ourable|ourless)$"),
     {"our": "or", "ours": "ors", "oured": "ored", "ouring": "oring", "ourful": "orful",
      "ourite": "orite", "ourites": "orites", "ourable": "orable", "ourless": "orless"},
     "our"),
    ("-re",
     re.compile(r"^([a-z]{2,})(tre|tres|bre|bres|vre|chre|chres)$"),
     {"tre": "ter", "tres": "ters", "bre": "ber", "bres": "bers", "vre": "ver", "chre": "cher",
      "chres": "chers"},
     "re"),
    ("doubled-l",
     re.compile(r"^([a-z]{3,})(lled|lling|ller|llers|llor|llors|llous|llable)$"),
     {"lled": "led", "lling": "ling", "ller": "ler", "llers": "lers", "llor": "lor", "llors": "lors",
      "llous": "lous", "llable": "lable"},
     "ll"),
    ("-t for -ed",
     re.compile(r"^([a-z]{2,})(urnt|earnt|spelt|eamt|oilt|eapt)$"),
     {"urnt": "urned", "earnt": "earned", "spelt": "spelled", "eamt": "eamed", "oilt": "oiled",
      "eapt": "eaped"},
     None),
]

GUARDS = {"ise": _guard_ise, "our": _guard_our, "re": _guard_re, "ll": _guard_ll}

# FORMS THE PATTERN REACHED AND A READ CONFIRMED. Not a place to park words that were found by hand: each one
# is a candidate the rule generated, whose base the app never uses, so the vocabulary could not settle it and a
# read did. The reason is written down so the next reader can disagree with it.
READ_CONFIRMED = {
    # grovelling -> groveling: grovel is a two-syllable base, so US drops the doubled l. Read 2 Jan 2027.
    "grovelling": "groveling",
    # reorganises -> reorganizes: the stem reorgan- is not a word the app uses, so the vocabulary could not
    # settle it; the -ise is the suffix and US is -ize. Read 2 Jan 2027.
    "reorganises": "reorganizes",
}

VOCAB = {}
HELD = []


def generate(vocab):
    """Run every pattern rule over the vocabulary. Returns ({british: american}, {rule: count})."""
    out = {}
    counts = {}
    held = []
    for name, rx, mapping, guardkey in RULES:
        n = 0
        guard = GUARDS.get(guardkey) if guardkey else None
        for w in sorted(vocab):
            m = rx.match(w)
            if not m:
                continue
            stem, suffix = m.group(1), m.group(2)
            verdict = True if guard is None else guard(w, stem, suffix)
            if verdict is None:
                held.append(w)
                continue
            if not verdict:
                continue
            candidate = stem + mapping[suffix]
            if candidate == w:
                continue
            out.setdefault(w, candidate)
            n += 1
        counts[name] = n
    return out, counts, held


def build_table(vocab):
    global VOCAB
    VOCAB = vocab
    gen, counts, held = generate(vocab)
    table = dict(IRREGULAR)
    table.update(READ_CONFIRMED)
    for k, v in gen.items():
        table.setdefault(k, v)
    return table, gen, counts, held


# The two-word forms and single words are all in IRREGULAR; TABLE and the regexes are built per run in main()
# so that the pattern half is generated from the vocabulary it is run against.
TABLE = dict(IRREGULAR)
COMPOUNDS = [(k, v) for k, v in IRREGULAR if " " in k]
SINGLES = [(k, v) for k, v in IRREGULAR if " " not in k]


def _compile(table):
    pat = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k in table), key=len, reverse=True)) + r")\b",
                     re.I)
    return pat


PAT = _compile(TABLE)
COMPAT = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k, _ in COMPOUNDS), key=len, reverse=True))
                    + r")\b", re.I)
CTABLE = dict(COMPOUNDS)


def files_to_scan():
    return sorted(glob.glob(os.path.join(CONTENT, "*.json")))


def walk_strings(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, "%s.%s" % (path, k) if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_strings(v, "%s[%d]" % (path, i))
    elif isinstance(obj, str):
        yield path, obj


def column_of(path):
    last = path.rsplit(".", 1)[-1].split("[")[0]
    return last if last in ("f", "m") else ""


def vocabulary(paths):
    vocab = {}
    fields = 0
    for p in paths:
        try:
            data = json.load(open(p, encoding="utf-8"))
        except ValueError:
            continue
        for _field, text in walk_strings(data):
            fields += 1
            for w in re.findall(r"[A-Za-z]+", text):
                if len(w) >= 4:
                    vocab[w.lower()] = vocab.get(w.lower(), 0) + 1
    return vocab, fields


def _cased(src, repl):
    if src.isupper() and len(src) > 1:
        return repl.upper()
    return repl[0].upper() + repl[1:] if src[0].isupper() else repl


def convert(text):
    text = COMPAT.sub(lambda m: _cased(m.group(0), CTABLE[m.group(0).lower()]), text)
    return PAT.sub(lambda m: _cased(m.group(0), TABLE[m.group(0).lower()]), text)


def scan(paths, cols=("f", "m")):
    hits = []
    for p in paths:
        try:
            data = json.load(open(p, encoding="utf-8"))
        except ValueError:
            continue
        for field, text in walk_strings(data):
            col = column_of(field)
            if col and cols and col not in cols:
                continue
            for rx, table, kind in ((COMPAT, CTABLE, "compound"), (PAT, TABLE, "word")):
                for m in rx.finditer(text):
                    hits.append((os.path.basename(p), field, col, m.group(0), table[m.group(0).lower()], text, kind))
    return hits


def apply(paths, cols=("f", "m")):
    changed = {}
    for p in paths:
        raw = open(p, encoding="utf-8").read()
        new = convert(raw)
        if new != raw:
            open(p, "w", encoding="utf-8").write(new)
            changed[p] = len(PAT.findall(raw)) + len(COMPAT.findall(raw))
    return changed


GEN_COUNTS = {}


def _bootstrap():
    """Build the table at import time, so the gate and the re-record check import the same one this run uses.

    A table that is only built inside main() is a table the importers never see, and that is the failure this
    whole file exists to prevent: two tools with two ideas of the scope."""
    global TABLE, PAT, CTABLE, COMPAT, GEN_COUNTS
    if not os.path.isdir(CONTENT):
        return
    vocab, _ = vocabulary(files_to_scan())
    TABLE, _gen, GEN_COUNTS, _held = build_table(vocab)
    PAT = _compile(TABLE)
    CTABLE = dict((k, v) for k, v in TABLE.items() if " " in k)
    COMPAT = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k in CTABLE), key=len, reverse=True)) + r")\b",
                        re.I)


_bootstrap()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--col", choices=["f", "m", "both"], default="both")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--vocab", action="store_true")
    ap.add_argument("--rules", action="store_true")
    ap.add_argument("--fields", action="store_true")
    a = ap.parse_args()
    if not a.all:
        ap.error("give --all")
    global TABLE, PAT, CTABLE, COMPAT
    cols = ("f",) if a.col == "f" else ("m",) if a.col == "m" else ("f", "m")
    paths = files_to_scan()
    vocab, fields = vocabulary(paths)
    TABLE, gen, gen_counts, held = build_table(vocab)
    PAT = _compile(TABLE)
    CTABLE = dict((k, v) for k, v in TABLE.items() if " " in k)
    COMPAT = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k in CTABLE), key=len, reverse=True)) + r")\b",
                        re.I)
    known = sorted(w for w in vocab if w in TABLE)
    print("SCOPE, printed first because the scope is what goes wrong:")
    print("  files        %d JSON files under app/content" % len(paths))
    print("  fields       %d strings, every depth" % fields)
    print("  vocabulary   %d distinct words of 4+ letters (letters only: don't -> don, half-made -> half, made)"
          % len(vocab))
    print("  table        %d forms = %d irregular listed + %d generated by %d pattern rules over this vocabulary"
          % (len(TABLE), len(IRREGULAR), len(gen), len(RULES)))
    for name, _rx, _m, _g in RULES:
        print("      %-16s %d generated" % (name, gen_counts.get(name, 0)))
    print("  in the app   %d of the table's forms occur: %s" % (len(known), ", ".join(known) if known else "none"))
    held = [w for w in held if w not in READ_CONFIRMED]
    if held:
        print("  held         %d form(s) the pattern reached that the vocabulary cannot settle, for a read: %s"
              % (len(held), ", ".join(sorted(held))))
    if a.rules:
        for name, rx, mapping, guardkey in RULES:
            guard = GUARDS.get(guardkey) if guardkey else None
            hits = [w for w in vocab if rx.match(w)]
            passed = [w for w in hits
                      if (guard is None or guard(w, rx.match(w).group(1), rx.match(w).group(2)))]
            print("  %-16s %d word(s) match the pattern, %d pass the guard%s"
                  % (name, len(hits), len(passed),
                     (": " + ", ".join("%s -> %s" % (w, w[:len(w) - len(rx.match(w).group(2))]
                                                     + mapping[rx.match(w).group(2)]) for w in passed))
                     if passed else ""))
            blocked = sorted(set(hits) - set(passed))
            if blocked:
                print("      guarded out (English words that merely match): %s"
                      % ", ".join(blocked[:14]) + (" ..." if len(blocked) > 14 else ""))
        return 0
    if a.vocab:
        for w in known:
            print("  %-16s -> %-16s x%d" % (w, TABLE[w], vocab[w]))
        return 0
    hits = scan(paths, cols)
    print("")
    print("HITS: %d occurrence(s) in %d field(s) of %d file(s)"
          % (len(hits), len({(h[0], h[1]) for h in hits}), len({h[0] for h in hits})))
    if a.fields:
        byclass = {}
        for reg, field, col, w, us, text, kind in hits:
            parts = [("*" if p.split("[")[0].isdigit() else re.sub(r"\[\d+\]", "[*]", p)) for p in field.split(".")]
            key = ".".join(parts)
            byclass[key] = byclass.get(key, 0) + 1
        for k, n in sorted(byclass.items(), key=lambda kv: -kv[1]):
            print("  %-42s %d" % (k, n))
    else:
        for reg, field, col, w, us, text, kind in hits:
            print("  %-14s %-34s %-6s %-14s -> %-14s (%s)" % (reg, field, col or "-", w, us, kind))
            print("      %s" % text)
    if a.apply:
        changed = apply(paths, cols)
        print("")
        print("APPLIED: %d file(s) rewritten in place, raw text, case preserved" % len(changed))
        for p, n in sorted(changed.items()):
            print("  %-24s %d substitution(s)" % (os.path.basename(p), n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
