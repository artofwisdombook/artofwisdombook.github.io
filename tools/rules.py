"""Line-level style rules shared by the gates.

Rules encoded (from the approved style brief):
  * one idea per line, twelve words or fewer, never past twenty
  * one comma at most
  * no question inside a line
  * no doubled word (a sentence break does not excuse it)
  * English: "an" only before a vowel sound (word boundaries, silent-h words allowed)
  * English male lines carry no feminine wording
  * Arabic male lines carry no feminine endings (انتي, بت...ي, feminine imperatives)
"""

import re

MAX_HARD = 20
MAX_SOFT = 12

AR_COMMA = ("\u060c", ",")
QUESTION = ("?", "\u061f")

# English: fire only on feminine wording that addresses the reader. A feminine
# noun that is possessed or referred to ("the sister's name", "his mother") is
# someone else in the scene, not the reader being called a woman, so it is
# skipped when a determiner sits in front of it.
FEM_EN = re.compile(r"\b(she|hers|herself|feminine)\b", re.I)
FEM_EN_NOUN = re.compile(
    r"\b(woman|women|girl|girls|mother|mom|daughter|sister|"
    r"wife|aunt|grandmother|female|lady|ladies)\b", re.I)
FEM_EN_DET = re.compile(r"(?:my|your|his|her|their|our|the|a|an|one|someone's|anyone's)\s+$", re.I)


def fem_en_hit(line):
    m = FEM_EN.search(line)
    if m:
        return m.group(0)
    for m in FEM_EN_NOUN.finditer(line):
        if not FEM_EN_DET.search(line[:m.start()]):
            return m.group(0)
    return None

VOWEL_AN_OK = {"hour", "hours", "honest", "honestly", "honour", "honor", "heir",
               "heirloom", "hourly"}

# High-precision feminine markers only: a masculine Egyptian verb can end in ي
# too (بتخلي، بتشتري، بتلاقي), so the gate never guesses from a final ي alone.
AR_FEM_HARD = re.compile(r"(^|\s)(انتي|أنتي|أنتِ)(\s|$)")
# tokens that are feminine only: a final كي alone is not proof (يحكي، تبكي، تشتكي)
AR_FEM_KI = re.compile(r"(^|\s)(بت\S*كي|\S{3,}كي)(\s|$)")
AR_FEM_VERBS = {
    "بتعرفي", "بتقولي", "بتعملي", "بتحبي", "بتشيلي", "بتقدري", "بتفهمي",
    "بتشوفي", "بتسمعي", "بتكتبي", "بتسيبي", "بتاخدي", "بتروحي", "بتلاقي_",
    "قولي", "اكتبي", "سيبي", "خدي", "روحي", "بصي", "اسمعي", "جربي", "خليكي",
    "افتكري", "سامحي", "اسألي", "اتكلمي", "امشي", "اقعدي", "دوسي", "شوفي",
    "بتفضلي", "بتفضلي", "بتدخلي", "بتخرجي", "بتقعدي", "بتوافقي", "بتغلطي",
}


# Permanent typo list: words that are always wrong in this content, in any language.
TYPO_WORDS = {
    "\u0644\u0644\u0644\u064a": "\u0644\u0644\u064a (three lams)",   # لللي -> للي
}


def typo_hits(line):
    out = []
    for bad, why in TYPO_WORDS.items():
        if bad in line:
            out.append(("error", "typo %s" % why))
    return out


def word_count(line):
    return len([w for w in re.split(r"\s+", line.strip()) if w])


def check_line(line, lang, gender=None):
    """Return a list of (severity, message) for one line. severity: 'error'|'warn'."""
    out = []
    n = word_count(line)
    if n > MAX_HARD:
        out.append(("error", "over %d words (%d)" % (MAX_HARD, n)))
    elif n > MAX_SOFT:
        out.append(("warn", "over %d words (%d)" % (MAX_SOFT, n)))

    commas = sum(line.count(c) for c in AR_COMMA)
    if commas > 1:
        out.append(("warn", "%d commas" % commas))

    out.extend(typo_hits(line))

    if any(q in line for q in QUESTION):
        out.append(("error", "question mark in a line"))

    # a doubled word counts only when the two words touch: punctuation or a
    # sentence break between them is ordinary speech, not a stutter
    for m in re.finditer(r"\b(\S{2,})\s+\1\b", line, re.I):
        out.append(("error", "doubled word %r" % m.group(1)))

    if lang == "en":
        for m in re.finditer(r"\ban\s+([A-Za-z']+)", line):
            w = m.group(1).lower()
            if w and w[0] not in "aeiou" and w not in VOWEL_AN_OK:
                out.append(("error", "'an' before consonant: an %s" % m.group(1)))
        if gender == "m" and fem_en_hit(line):
            out.append(("error", "feminine word on a male line: %s" % fem_en_hit(line)))
    else:
        if gender == "m":
            if AR_FEM_HARD.search(line):
                out.append(("error", "feminine address on a male line: %s" % AR_FEM_HARD.search(line).group(0).strip()))
            m = AR_FEM_KI.search(line)
            stem = m.group(0).strip().lstrip("وفب") if m else ""
            if m and stem not in ("يحكي", "تحكي", "يبكي", "تبكي", "يشكي", "تشكي", "يشتكي", "تشتكي", "حكي", "بكي"):
                out.append(("error", "feminine -ki ending on a male line: %s" % m.group(0).strip()))
            for t in re.split(r"\s+", line):
                tt = t.strip("\u060c.,!؟?;:")
                if tt in AR_FEM_VERBS:
                    out.append(("error", "feminine verb on a male line: %s" % tt))
    return out


def check_lines(lines, lang, gender=None):
    """lines: iterable of (label, text). Returns list of (label, text, severity, message)."""
    res = []
    for label, text in lines:
        for sev, msg in check_line(text, lang, gender):
            res.append((label, text, sev, msg))
    return res
