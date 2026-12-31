"""Shared helpers for the AOW content build and gates.

Content model
-------------
app/content/<lang>_m<cycle>.json   lang in {arz, ar, en}, cycle 14 (born 1998) or 16 (born 2000)
    { "<decan 0..35>": { name:{m,f}, bridge:{m,f}, detail:{ image:{m,f},
        traits:[11 x {name,m,f}], chals:[7 x {name,m,f}], boosts:[3 x {m,f}],
        life:{work:{m,f}, love:{m,f}, pressure:{m,f}},
        themes:[3 x {name:{m,f}, items:[ints]}],
        chalThemes:[3 x {name:{m,f}, items:[ints]}],
        essence:{m,f}, step:{m,f} } } }

app/content/dates.json   { "<d>-<m>-<yyyy>": { gender:"m"|"f"|"both",
                             arz?: block, ar?: block, en?: block } }

A block is name/bridge/detail, each leaf either a string (current plain style)
or a list of strings (legacy style, still rendered by the app).
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "app", "content")
LANGS = ("arz", "ar", "en")
CYCLES = tuple(range(0, 28)) + (40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59)
DECANS = [str(i) for i in range(36)]

FIELDS = ("name", "bridge", "detail")
DETAIL_FIELDS = ("image", "traits", "chals", "boosts", "life", "themes",
                 "chalThemes", "essence", "step")

SENT = re.compile(r"(?<=[.!?\u061f])\s+")


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def content_path(lang, cycle):
    return os.path.join(CONTENT, "%s_m%02d.json" % (lang, cycle))


def load_content(lang, cycle):
    return load(content_path(lang, cycle))


def load_dates():
    return load(os.path.join(CONTENT, "dates.json"))


def leaves(block, path=""):
    """Yield (path, gender, value) for every m/f leaf under a decan block."""
    if isinstance(block, dict):
        for k in ("m", "f"):
            if k in block and not isinstance(block[k], dict) and k not in ("name",):
                pass
        for k, v in block.items():
            p = path + "/" + k
            if isinstance(v, dict):
                yield from leaves(v, p)
            elif isinstance(v, list):
                for i, item in enumerate(v):
                    yield from leaves(item, "%s[%d]" % (p, i))
            else:
                # a leaf keyed by m/f is the last dict key on the path
                gender = None
                parts = p.rsplit("/", 1)
                if parts[-1] in ("m", "f"):
                    gender = parts[-1]
                yield (p, gender, v)


def text_lines(text):
    """Split a leaf value (string or legacy list) into sentences (lines)."""
    if isinstance(text, list):
        chunks = []
        for t in text:
            chunks.extend(text_lines(t))
        return chunks
    if not isinstance(text, str):
        return []
    return [s.strip() for s in SENT.split(text.strip()) if s.strip()]


def words(line):
    return [w for w in re.split(r"\s+", line.strip()) if w]


def decan_lines(block, gender):
    """All lines of one gender of a decan block, with a path label."""
    out = []

    def walk(node, path):
        if isinstance(node, dict):
            if set(node.keys()) & {"m", "f"} and not isinstance(node.get("m"), (dict, list)) and not isinstance(node.get("f"), (dict, list)):
                val = node.get(gender)
                if val is None:
                    return
                for i, ln in enumerate(text_lines(val)):
                    out.append((path + "/" + gender, ln))
                return
            for k, v in node.items():
                walk(v, path + "/" + k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, "%s[%d]" % (path, i))

    walk(block, "")
    return out


def gender_lines(block):
    return {"m": decan_lines(block, "m"), "f": decan_lines(block, "f")}

# --- text normalisation (30 Dec) -------------------------------------------------------------
# The a-z-only normaliser that every tool used to carry turned every Arabic sentence into the
# empty string, so Arabic compared equal to everything and every check reported a clean zero.
# Harakat and tatweel are stripped; letters of every script and digits are kept.
_HARAKAT = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
_LETTERS = re.compile(r"[^\W\d_]+")


# The feminine kasra (30 Dec): "تركتِ" and "تركت" are different words. Stripping every harakat
# made a correctly feminised line compare equal to the masculine one, so an Arabic identity
# count read a copy where there was a correct feminine form - the mirror of the a-z-only
# normaliser that erased the script. Keep the kasra on a word-final letter as a marker.
_FEMININE = re.compile(r'([\u0621-\u064A])[\u0651]*\u0650(?![\u0621-\u064A])')


def norm(s):
    s = _FEMININE.sub(r'\1F', (s or '').lower())
    s = _HARAKAT.sub('', s)
    s = re.sub(r'[^\w ]', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def words(s):
    """Words of any script, harakat stripped. Use this instead of re.findall(r"[a-z']+", ...)."""
    return _LETTERS.findall(_HARAKAT.sub('', _FEMININE.sub(r'\1F', (s or '').lower())))


def guard_script(texts, tool):
    """Refuse rather than print a plausible zero: if non-empty input normalises to nothing, stop."""
    seen = [t for t in texts if (t or '').strip()]
    if seen and not any(norm(t) for t in seen):
        raise SystemExit("%s: normalisation produced nothing from %d non-empty strings - the "
                         "normaliser cannot read this script, so no number from this run is real"
                         % (tool, len(seen)))


# --- the copy measure's Arabic tokeniser (30 Dec, Main) -----------------------------------------
# The identity normaliser above KEEPS the feminine kasra, because for identity "تركتِ" and "تركت" are
# different words. The copy measure needs the opposite: ستشك against ستشكين is one letter apart and is
# the same sentence, so the marker is stripped and the pair converges. Measured on 1977 this hid 299
# cells in ar and 91 in arz - a whole decan of his column with her marker bolted on.
_AR_MARKS = re.compile(r'[\u064B-\u0652\u0670\u0640]')
_AR_LETTERS = re.compile(r'[\u0621-\u064A]+')
_AR_MAP = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي', 'ة': 'ه', 'ؤ': 'و', 'ئ': 'ي'})
_AR_PREFIX = ('بت', 'هت')
_AR_SUFFIX = ('ين', 'ون')   # ين and ون only. No ات strip: measured on 1977 both ways it buys no cells and
                            # only merges حاجات into حاج. One pass, never a loop, and only on a token of
                            # four letters or more, because ستسكتين to ستسك merges words that differ.


def ar_token(t):
    t = t.translate(_AR_MAP)
    for p in _AR_PREFIX:
        if t.startswith(p) and len(t) > 4:
            t = t[len(p):]
            break
    if len(t) >= 4:
        for s in _AR_SUFFIX:
            if t.endswith(s) and len(t) - len(s) >= 2:
                t = t[:-len(s)]
                break
    return t


def words_ar(s):
    """Tokens of an Arabic line for the copy measure: tashkeel and tatweel out, alef/ya/ta-marbuta
    normalised, the بت and هت prefixes and the ين/ون/ات endings off, punctuation never inside a token."""
    return [ar_token(t) for t in _AR_LETTERS.findall(_AR_MARKS.sub('', (s or '').lower()))]
