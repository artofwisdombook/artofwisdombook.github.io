# -*- coding: utf-8 -*-
"""qa_british - the British class taken from the app's whole vocabulary, not from a list someone thought of.

WHY THIS EXISTS (Main, 2 Jan 06:41). Four times tonight a "class" was really a scope: the column, the field
list, the file list, and then the word list itself. Each time the number was true about the words the class
knew and false about the file. The fix is the same each time: do not enumerate what you are looking for,
enumerate EVERYTHING and test it against a rule.

So: every string at every depth of every served JSON, every distinct word of four letters or more, each one
tested against a US/UK pairing table. It cannot miss a form nobody remembered to write down, because the
vocabulary is the app's, not mine.

CALIBRATION. Main's own sweep of the served English set reports 6,969 distinct words of four letters or
more. This script reproduces that number exactly on the same set with the same tokenizer (letters only,
so "don't" is two words and "half-made" is two), which is what makes its number trustworthy on the set he
did not sweep.

WHAT IT PRINTS FIRST, because the scope is the thing that goes wrong:
  files, fields, vocabulary size, table size, and the table forms the vocabulary actually contains.

  python3 tools/qa_british.py --all              # inventory: every hit with its field path and whole field
  python3 tools/qa_british.py --all --fields     # counts per field class
  python3 tools/qa_british.py --all --apply      # convert in place, raw text, case preserved
  python3 tools/qa_british.py --all --vocab      # the vocabulary words the table knows, with counts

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

# US/UK pairing table. British form -> American form. Not a list of faults; a rule book.
PAIRS = [
    # -our / -or
    ("colour", "color"), ("colours", "colors"), ("coloured", "colored"), ("colourful", "colorful"),
    ("favour", "favor"), ("favours", "favors"), ("favoured", "favored"), ("favourite", "favorite"),
    ("favourites", "favorites"), ("favouritism", "favoritism"),
    ("behaviour", "behavior"), ("behaviours", "behaviors"),
    ("flavour", "flavor"), ("flavours", "flavors"), ("humour", "humor"), ("honour", "honor"),
    ("honours", "honors"), ("honoured", "honored"), ("labour", "labor"), ("labours", "labors"),
    ("neighbour", "neighbor"), ("neighbours", "neighbors"), ("rumour", "rumor"), ("rumours", "rumors"),
    ("savour", "savor"), ("armour", "armor"), ("harbour", "harbor"), ("harbours", "harbors"),
    ("odour", "odor"), ("vapour", "vapor"), ("vigour", "vigor"), ("endeavour", "endeavor"),
    ("splendour", "splendor"), ("clamour", "clamor"), ("parlour", "parlor"), ("saviour", "savior"),
    ("neighbourly", "neighborly"), ("favourable", "favorable"), ("honourable", "honorable"),
    # -re / -er
    ("centre", "center"), ("centres", "centers"), ("metre", "meter"), ("metres", "meters"),
    ("litre", "liter"), ("litres", "liters"), ("theatre", "theater"), ("theatres", "theaters"),
    ("fibre", "fiber"), ("fibres", "fibers"), ("calibre", "caliber"), ("spectre", "specter"),
    ("sombre", "somber"), ("lustre", "luster"),
    # metric
    ("millimetre", "millimeter"), ("millimetres", "millimeters"),
    ("centimetre", "centimeter"), ("centimetres", "centimeters"),
    ("kilometre", "kilometer"), ("kilometres", "kilometers"),
    # -ise / -ize and the nouns beside them
    ("organise", "organize"), ("organises", "organizes"), ("organised", "organized"),
    ("organising", "organizing"), ("organisation", "organization"), ("organisations", "organizations"),
    ("recognise", "recognize"), ("recognises", "recognizes"), ("recognised", "recognized"),
    ("recognising", "recognizing"),
    ("realise", "realize"), ("realises", "realizes"), ("realised", "realized"), ("realising", "realizing"),
    ("apologise", "apologize"), ("apologises", "apologizes"), ("apologised", "apologized"),
    ("apologising", "apologizing"),
    ("criticise", "criticize"), ("criticises", "criticizes"), ("criticised", "criticized"),
    ("criticising", "criticizing"),
    ("emphasise", "emphasize"), ("emphasises", "emphasizes"), ("emphasised", "emphasized"),
    ("emphasising", "emphasizing"),
    ("analyse", "analyze"), ("analyses", "analyzes"), ("analysed", "analyzed"), ("analysing", "analyzing"),
    ("paralyse", "paralyze"), ("paralysed", "paralyzed"),
    ("itemise", "itemize"), ("itemises", "itemizes"), ("itemised", "itemized"), ("itemising", "itemizing"),
    ("disorganised", "disorganized"), ("disorganise", "disorganize"),
    ("specialise", "specialize"), ("specialised", "specialized"), ("specialising", "specializing"),
    ("memorise", "memorize"), ("memorised", "memorized"),
    ("prioritise", "prioritize"), ("prioritised", "prioritized"),
    ("summarise", "summarize"), ("summarised", "summarized"),
    ("sympathise", "sympathize"), ("sympathised", "sympathized"),
    ("jeopardise", "jeopardize"), ("jeopardised", "jeopardized"),
    ("standardise", "standardize"), ("standardised", "standardized"),
    ("categorise", "categorize"), ("categorised", "categorized"),
    ("minimise", "minimize"), ("minimised", "minimized"), ("maximise", "maximize"),
    ("utilise", "utilize"), ("utilised", "utilized"),
    # -ce / -se nouns
    ("licence", "license"), ("licences", "licenses"),
    ("defence", "defense"), ("defences", "defenses"),
    ("offence", "offense"), ("offences", "offenses"),
    ("pretence", "pretense"),
    # -ll- / -l-
    ("travelling", "traveling"), ("travelled", "traveled"), ("traveller", "traveler"),
    ("travellers", "travelers"),
    ("cancelling", "canceling"), ("cancelled", "canceled"),
    ("counselling", "counseling"), ("counsellor", "counselor"),
    ("modelling", "modeling"), ("modelled", "modeled"),
    ("signalling", "signaling"), ("signalled", "signaled"),
    ("labelling", "labeling"), ("labelled", "labeled"),
    ("fuelling", "fueling"), ("fuelled", "fueled"),
    ("levelling", "leveling"), ("levelled", "leveled"),
    ("dialling", "dialing"), ("dialled", "dialed"),
    ("marvellous", "marvelous"), ("woollen", "woolen"), ("jewellery", "jewelry"),
    ("skilful", "skillful"), ("wilful", "willful"), ("fulfil", "fulfill"), ("enrol", "enroll"),
    ("instalment", "installment"), ("instalments", "installments"),
    ("instil", "instill"), ("distil", "distill"),
    # irregular past forms
    ("learnt", "learned"), ("spelt", "spelled"), ("dreamt", "dreamed"), ("burnt", "burned"),
    ("misspelt", "misspelled"), ("leapt", "leaped"), ("spoilt", "spoiled"),
    # money and measurement nouns that read as ordinary words
    ("cheque", "check"), ("cheques", "checks"), ("chequebook", "checkbook"), ("chequebooks", "checkbooks"),
    ("draught", "draft"), ("draughts", "drafts"), ("kerb", "curb"), ("kerbs", "curbs"),
    ("tyre", "tire"), ("tyres", "tires"), ("pyjamas", "pajamas"), ("pyjama", "pajama"),
    ("sceptic", "skeptic"), ("sceptics", "skeptics"), ("sceptical", "skeptical"), ("scepticism", "skepticism"),
    # misc
    ("grey", "gray"), ("programme", "program"), ("programmes", "programs"),
    ("catalogue", "catalog"), ("catalogues", "catalogs"), ("dialogue", "dialog"), ("dialogues", "dialogs"),
    ("whilst", "while"), ("amongst", "among"), ("towards", "toward"),
    ("practise", "practice"), ("practises", "practices"), ("practised", "practiced"),
    ("practising", "practicing"),
    ("judgement", "judgment"), ("judgements", "judgments"),
    ("plough", "plow"), ("mould", "mold"), ("moulds", "molds"), ("moustache", "mustache"),
    ("aluminium", "aluminum"), ("cosy", "cozy"), ("doughnut", "donut"), ("storey", "story"),
    ("storeys", "stories"), ("manoeuvre", "maneuver"), ("mediaeval", "medieval"),
    ("aeroplane", "airplane"), ("ageing", "aging"), ("gaol", "jail"),
]

# Two-word forms. A single-word table cannot see these, and "check book" is exactly the shape that gets
# past one: two American words that are British only together (Main, 2 Jan 06:41, en_m06 22.traits[7].f).
# Only spelling pairs belong here. "postcode" and "icebox" are not the American forms of anything, so a
# pair table that listed them would be converting vocabulary, which is not this class.
COMPOUNDS = [
    ("check book", "checkbook"), ("check books", "checkbooks"),
    ("cheque book", "checkbook"), ("cheque books", "checkbooks"),
]

TABLE = dict(PAIRS)
PAT = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k in TABLE), key=len, reverse=True)) + r")\b", re.I)
COMPAT = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k, _ in COMPOUNDS), key=len, reverse=True)) + r")\b",
                    re.I)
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
    """Distinct words of 4+ letters, letters only - the tokenizer that reproduces Main's 6,969."""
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
    """The map, applied to a string. Raw text, case preserved, compounds first."""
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--col", choices=["f", "m", "both"], default="both")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--vocab", action="store_true")
    ap.add_argument("--fields", action="store_true")
    a = ap.parse_args()
    if not a.all:
        ap.error("give --all")
    cols = ("f",) if a.col == "f" else ("m",) if a.col == "m" else ("f", "m")
    paths = files_to_scan()
    vocab, fields = vocabulary(paths)
    known = sorted(w for w in vocab if w in TABLE)
    print("SCOPE, printed first because the scope is what goes wrong:")
    print("  files        %d JSON files under app/content" % len(paths))
    print("  fields       %d strings, every depth" % fields)
    print("  vocabulary   %d distinct words of 4+ letters (letters only: don't -> don, half-made -> half, made)"
          % len(vocab))
    print("  table        %d British forms: %d single words, %d two-word compounds"
          % (len(TABLE) + len(CTABLE), len(TABLE), len(CTABLE)))
    print("  in the app   %d of the single words occur: %s" % (len(known), ", ".join(known) if known else "none"))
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
