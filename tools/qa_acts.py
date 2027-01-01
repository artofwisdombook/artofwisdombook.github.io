# -*- coding: utf-8 -*-
"""acts - do the life cells end on an act, and how often.

THE RULE THIS REPLACES (Main, 1 Jan 00:36). Until today build.py required EVERY life cell to end on
an act (`check_imperative`). That was right when a reading was a scene followed by an instruction. John's
content ruling made a reading a specification, and the reader who read three cycles on 31 Dec named the
thing that convinced her a cycle was real: 36 of the 108 life cells end on an observation that carries
her move without naming it, and a writer who had not understood the slot would have put an instruction in
all 108. So the no-instruction third is a licence, and a cell whose whole card is one move must perform
the move instead of instructing. Both directions are design, and a per-cell rule cannot tell design from
a column that has stopped doing anything.

THE RULE NOW. A slot is one life field in one column of one file: 36 cells. Its ratio is the share of
those cells whose last sentence is not an act. Two failure modes, one ceiling and one floor:
  * above CEILING (40%): a column that has stopped doing anything - the reader is told about her life
    and never told what to do with it;
  * below FLOOR (25%): a column of 36 pieces of advice, which is the fault the reader found in 2003 and
    the reason four passes did not converge.
Both are reported with the number, in every register - the Arabic has the same two failure modes, and
the old rule never looked at it at all.

THE CUT, so a served year is not frozen: the verdict BLOCKS a year that is not yet in complete.json and
is REPORTED for a year already served, exactly as the identical-cell, title-dice, sentdup and register
rules are. The book as served on 1 Jan sits at 0-3% without an act in most slots, so a blocking rule
would fail every year at once and nothing could ship. The retrofit is what moves the book into the band.

HOW A CELL IS READ. The last sentence, split on . ! ?; the first word decides. English keeps the
existing test verbatim (a leading adverbial before a comma is skipped; a sentence starting on a
determiner, pronoun or quantifier is not an act). Arabic reads the same way with a person/particle list
plus three shape rules - a definite noun (ال...), an Egyptian present (ب...), and a present-tense prefix
(ت/ي/ن with four letters or more) - with the imperatives that start on those letters excepted
(بص/بصي, تعالي). Proved by reading cells, not by agreeing with itself: see --sample.

Usage: python3 tools/qa_acts.py [--sample] [--distribution] [--json]
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

CEILING = 0.40   # more than this share without an act: a column that has stopped doing anything
FLOOR = 0.25     # fewer than this share without an act: a column of nothing but advice
SLOTS = ("work", "love", "pressure")
COLUMNS = ("m", "f")

# Built from the corpus, 1 Jan 10:33: every first token of every English life cell in the library was listed
# (260 distinct, 5184 cells), and the ones that are not imperatives were added here. They are the false acts the
# permissive test used to count - "Two hours go by", "Plates go cold", "Spring comes", "Papers stay unsigned".
EN_VERBS = set("""accept add admit agree announce answer apologise arrive ask bank be begin bend blow boil book break breathe bring buy call calm cancel carry catch change check choose claim clean clear close collect come compare concede cook copy correct count cross cut decide dial divide do draft draw dress drive drop dry eat empty enjoy enter explain face fasten feed feel fetch file fill find finish fit fix fold follow gather get give go greet hand hang have hear help hold hunt keep kneel knock label lay lead lean learn leave let level lie lift light line list listen lock look loosen lose lower make mark measure meet mend miss move name note notice offer open order pack park pass patch pay pick plan point pour praise price produce promise prop pull push put raise reach read rearrange redraw refuse remember repeat reply report request rest return rework ring rinse rub run save say scrub search see sell send serve set settle sew shake show shut sign sit sketch sleep slow sort sound speak spend split spread stack stand start state stay step stop straighten study suggest swallow swap sweep take talk tap teach tear tell test text thank tip trace trust try tuck turn unlock unpack unpick update use wait walk warm wash watch wear weigh whisper widen wipe work wrap write zip""".split())

EN_NON = set("""you the a an it they he she people some there this that those these everyone nobody no not one his her their your
my we i anyone someone nothing everything everybody anybody somebody neither either both all most many few
two three four six then by yours tonight when what from standing back rooms under none coffee plates whatever
next spring silence twice papers own""".split())
EN_LEAD = set("""each every before after when if once while until since then now later still even and but so because though although
at in on for with without by from to of as only just first last next again also too""".split())

AR_NON = set("""هو هي هم هما هن أنا انا أنت انت أنتي انتي إنت إحنا احنا نحن هذا هذه هذي ذلك تلك ده دي دا دول الذي التي الذين اللي
في من على عن إلى الى عند مع بعد قبل بين خلال ضد نحو حتى لو لولا كي لكي عشان علشان لأن لان كل بعض أحد احد حد محدش ولا لا ما مش موش
ليس ليست فيه فيها عندك معاك""".split())
AR_LEAD = set("""و ف ثم بعد قبل لما عشان علشان لو إذا اذا لكن بس""".split())
AR_IMP_EXCEPT = set("""بص بصي بصوا تعالي تعالى تعالوا""".split())


def last_sentence(text):
    parts = [p for p in re.split(r"(?<=[.!?\u061f])\s+", (text or "").strip()) if p.strip()]
    return parts[-1] if parts else ""


def has_act(text, lang):
    """True when the cell ends on something the reader can do."""
    s = last_sentence(text)
    words = s.split()
    if not words:
        return True
    first = words[0].lower().strip(".,")
    if lang == "en":
        # THE VERB LIST, BUILT FROM THE CORPUS (1 Jan 10:40). Every first token of every English life cell in the
        # library was listed - 260 distinct over 5,184 cells - and the 220 that are imperatives are here. An act is
        # now a cell whose last sentence OPENS ON A VERB, not one that merely avoids a stop-list word: the old test
        # read 108 of 108 for most of the library and could not see silence at all.
        if first in EN_LEAD and "," in s:
            rest = s.split(",", 1)[1].strip().split()
            if rest:
                first = rest[0].lower().strip(".,")
        return first in EN_VERBS
    if False:
        if first in EN_LEAD and "," in s:
            rest = s.split(",", 1)[1].strip().split()
            if rest:
                first = rest[0].lower().strip(".,")
        return first not in EN_NON
    return has_act_ar(text)


def measure(data, lang):
    """{column: {slot: {"nonact": n, "cells": n, "ratio": r}}}"""
    out = {}
    for g in COLUMNS:
        out[g] = {}
        for slot in SLOTS:
            cells = []
            for k in data:
                if not str(k).isdigit():
                    continue
                got = ((data[k] or {}).get("detail") or {}).get("life") or {}
                text = (got.get(slot) or {}).get(g) if isinstance(got.get(slot), dict) else None
                if isinstance(text, str) and text.strip():
                    cells.append(text)
            if not cells:
                continue
            nonact = sum(0 if has_act(t, lang) else 1 for t in cells)
            out[g][slot] = {"nonact": nonact, "cells": len(cells), "ratio": nonact / len(cells)}
    return out


def verdict(ratio):
    if ratio > CEILING:
        return "over"     # a column that has stopped doing anything
    if ratio < FLOOR:
        return "under"    # a column of nothing but advice
    return "ok"


def slots_outside(data, lang):
    """Every slot whose ratio is outside the band, as (column, slot, ratio, verdict)."""
    got = measure(data, lang)
    return [(g, slot, v["ratio"], verdict(v["ratio"]))
            for g, slots in got.items() for slot, v in slots.items() if verdict(v["ratio"]) != "ok"]


def sample(n=8):
    """Read cells out loud, both verdicts, so the cut can be checked by eye."""
    comp = common.load(os.path.join(common.CONTENT, "complete.json"))
    shown = {"act": 0, "nonact": 0}
    for lang in ("en", "ar", "arz"):
        for cycle in sorted(comp.get(lang, [])):
            data = json.load(open(common.content_path(lang, cycle), encoding="utf-8"))
            for k in sorted([x for x in data if str(x).isdigit()], key=int):
                life = ((data[k] or {}).get("detail") or {}).get("life") or {}
                for slot in SLOTS:
                    for g in COLUMNS:
                        text = (life.get(slot) or {}).get(g) if isinstance(life.get(slot), dict) else None
                        if not isinstance(text, str) or not text.strip():
                            continue
                        kind = "act" if has_act(text, lang) else "nonact"
                        if shown[kind] < n:
                            shown[kind] += 1
                            print("  %-6s %s_m%02d %s.%s  %s" % (kind, lang, cycle, g, slot,
                                                                 last_sentence(text)[:88]))
                if all(v >= n for v in shown.values()):
                    return
            if all(v >= n for v in shown.values()):
                return


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--distribution", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.sample:
        sample()
        return 0
    comp = common.load(os.path.join(common.CONTENT, "complete.json"))
    rows = []
    for lang in ("en", "ar", "arz"):
        for cycle in sorted(comp.get(lang, [])):
            data = json.load(open(common.content_path(lang, cycle), encoding="utf-8"))
            got = measure(data, lang)
            for g, slots in got.items():
                for slot, v in slots.items():
                    rows.append({"file": "%s_m%02d" % (lang, cycle), "lang": lang, "col": g,
                                 "slot": slot, "ratio": round(v["ratio"], 3), "nonact": v["nonact"],
                                 "cells": v["cells"], "verdict": verdict(v["ratio"])})
    if a.json:
        print(json.dumps({"ceiling": CEILING, "floor": FLOOR, "slots": rows}, indent=1))
        return 0
    for lang in ("en", "ar", "arz"):
        sub = [r for r in rows if r["lang"] == lang]
        vals = sorted(r["ratio"] for r in sub)
        print("%s: %d slots | without-act share min %.0f%% median %.0f%% max %.0f%% | over %d, under %d, ok %d"
              % (lang, len(sub), vals[0] * 100, vals[len(vals) // 2] * 100, vals[-1] * 100,
                 sum(r["verdict"] == "over" for r in sub), sum(r["verdict"] == "under" for r in sub),
                 sum(r["verdict"] == "ok" for r in sub)))
    worst = sorted(rows, key=lambda r: -r["ratio"])[:5]
    print("highest: " + ", ".join("%s %s.%s %.0f%%" % (r["file"], r["col"], r["slot"], r["ratio"] * 100) for r in worst))
    return 0


if __name__ == "__main__":
    sys.exit(main())


# THE ARABIC ACT IS AN IMPERATIVE, TESTED BY SHAPE (1 Jan 02:20, after the register-parity read). The old
# rule was a particle list with "act" as the default, and Arabic statements open on nouns and on negative
# particles that no list will ever hold - so quiet cells read as acts (eight false divergences in 1993) and
# statements opening on لم read as acts too (the d27 work miss). The default is now QUIET: a cell has an act
# only when its last sentence opens on an imperative.
AR_PARTICLE = set("و ف ثم".split())
AR_STATEMENT_OPEN = set("""لم لن لا ما مش موش قد لقد كان كانت سوف س إن أن كي لكي حتى لو لولا عشان علشان
لأن لان هذا هذه ذلك تلك هو هي هم هما هن أنا انا أنت انت أنتي انتي إحنا احنا نحن الذي التي الذين اللي
في من على عن إلى الى عند مع بعد قبل بين خلال ضد نحو كل بعض أحد احد حد محدش فيه فيها""".split())
# Form I and derived imperatives: اِفعل / أَفعِل and the derived stems (است..., ان..., ات...)
# NOT APPLIED, deliberately (1 Jan 11:07). This pattern excludes an initial ال, which would be the article rule
# Main ruled out: it costs البسيه، البسي، التقفي، التفتي، القي - five real acts - to buy sixteen false ones. The
# noun side is handled by the named stems in AR_ALEF_NOUN instead. Kept so the next reader does not wire it in
# believing it was an oversight.
AR_IMP_ALEF = re.compile(r"^[اأإ](?!ل|ن|و|ي|ا)[\u0621-\u064A]{2,}$")
# An alef-initial word is only an imperative when it is not carrying a possessive suffix (أختك, ابنه) and is
# not one of the common nouns that open a sentence. Without both tests the pattern reads "اختك" as a verb.
# Named noun stems, never the article (Main, 1 Jan 11:04). The corpus pass found fourteen definite nouns opening
# a cell that the alef shape reads as an imperative - الكرسي، الصينيه، الكراسي، الليل. A blanket "starts with ال
# is a noun" rule would also take البسيه، البسي، التقفي، التفتي، القي, which are real imperatives that only look
# definite because _ar_first folds أ to ا (ألبسي becomes البسي). So the nouns are named here, one by one, and the
# article decides nothing. A new cycle's noun will read as an act until its stem is named - that is the same
# failure the lexicon has, and the reason the corpus listing runs per cycle rather than once.
AR_ALEF_NOUN = set("""اخت اخ ابن اب ام ابو ابنتي اسم احد ابدا اخر اول انا انت انتم انا اه ايه ايوه اكتر اقل
الدنيا الناس الوقت الكلام الشغل البيت الحكايه الحكاية
الكرسي الصينيه الكراسي الليل الليله الدليل الصواني الاسيله العايله الطواري الميه العربيه الحكايه العيله""".split())
AR_POSSESSIVE = ("ك", "ه", "ها", "هم", "نا")
# nouns that end in ي and are not verbs
AR_FEM_STOP = set("""التي اللي في علي الي حتي نادي التاني الثاني الباقي معي عندي لي بي شي كي كفي
ماضي باقي يعني عيني ايدي رجلي تاني كمان بس لما هنا هناك""".split())
# hollow, defective and doubled imperatives, and the common Egyptian ones: قل قولي خد خدي سيبي بص حطي ورّي
AR_IMP_LEX = set("""قل قولي قولوا قول خد خدي خذوا خذي خذ سيبي سيب سيبوا بص بصي بصوا شوف شوفي شوفوا حطي حط
حطوا ورّي وري سمي سمّي ضعي ضع ضعوا اقرئي اقرايه اقرأ اقرأي روحي روح روحوا خلي خليك خليكي تعالي تعالى تعالوا
اعملي اعمل اكتبي اكتب اسمعي اسمع راجعي راجع حددي حدد سجلي سجل كلمي كلم اهدي اهدأ ركزي ركز جربي جرب
استني استنى اطمني اطمن كملي كمل سامحي سامح فكري فكر قرري قرر حافظي حافظ ابدئي ابدأ نظمي نظم رتبي رتب
واصلي واصل غيري غير زوري زور كرري كرر ساعدي ساعد اسألي اسأل اسأليه اسأليها ضيفي ضيف اذكري اذكر افتحي افتح
اقفلي اقفل انزلي انزل اطلعي اطلع اجلسي اجلس قومي قوم نمي نام اربطي اربط فكي فك ارسمي ارسم عدّي عد
حسبي احسبي احسب لف لفي لفوا شربي اشربي اشرب كلي اكل اكلي نامي خديها سيبيها صححي صحح عدلي عدل صححيه عدليه
اغلق اعطه اذهب ار ابق ابلعيهن اديهوله اسالهم املاها اتبص اقرا""".split())
# The last eleven are from the corpus listing of 1 Jan 11:00: masculine and Egyptian imperatives that fell through
# every shape test and read silent - أغلق، أعطه، اذهب، أرِ، أبقِ، ابلعيهن، اديهوله، اسألهم، املاها، اتبص، اقرا.
# Three more from that listing stay out on purpose because they are not imperatives: اتباعت، اتدلت، اتقرا are
# passive and narrative openings, and quiet is the right answer for them.


def _ar_first(sentence):
    words = [w for w in re.split(r"\s+", sentence.strip()) if w]
    out = []
    for w in words:
        out.append(re.sub(r"[\u064b-\u0652\u0670\u0640]", "", w).translate(
            str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"}))
            .strip("،.,؟!:؛\"'«»()"))
    return out


# The writing lane's list, merged 1 Jan 03:18 as a STOPGAP (see tools/ARABIC_IMPERATIVES.md). It grows by
# about ten words a cycle and still understates a new cycle by up to ten cells per slot, because there is no rule
# for a form nobody has seen. Merging stops the two lanes growing two lists; the fallback is the work.
AR_IMP_LEX_LANE = set("""ابديي ابطيي ابعتي ابقي اتركي اتركيه اتركيها اتصلي اتفرجي اجبي اجعلي احتضني احضني احفظي احك احكي احكيه احكيها احملي احمليها اختاري اختصري اخرجي اخرجيها اخفضي ادخلي ادفعي ادفعيها ادي اديه اديها اديهم اذهبي ارجعي ارسلي ارفعي ارفعيه اريه اريها اريهم اسالي اساليه اساليها استعمليه اسمعيها اسهري اشكري اشكريهم اضبطي اضحكي اطرحي اطرقي اطفيي اطلبي اعرضي اعطي اعطيه اعطيها اعطيهم اغسلي اغلقي افتحيه افرغي اقريه اقريها اقريي اقرييه اقرييها اقعدي اقفي اقلبيه اكتبيه اكشفي اكملي البسي التقطي امسكي امشي املاي امليي املييها انتظري انظري انقلي اوصليها اوقفي ايتي تفقدي توقفي جففي حطيه حطيها حطيهم خبي خديه خذيه خذيها دعيه دعيها سلمي سميها سيبه شاهديه شيلي شيليها صافحي ضعيه ضعيها طفيه طلعيها ظلي عدي عديهم عديهما علقي فضي قصري قفي قللي قوليلها قوليه قوليها متقوليش مرري نادي نشفي هاتي هنيي ودعي وريه وريهالها وطي وقفي""".split())

AR_NARRATIVE = ("ي", "ت", "ن")
AR_SKIP_FIRST = set("""التي اللي الذي الذين هو هي هم هما هن انا انت انتم احنا نحن هذا هذه ذلك تلك فيه فيها
عليه عليها منه منها له لها""".split())

# A conjunction fused to a word that is not a verb: وفي، واللي، وهي، والليل، والباقي (1 Jan 11:07). Used by
# has_act_ar to strip the و/ف before the shape tests, and never applied to a token whose remainder is a known
# imperative - وقفي، وضحي، واصلي keep their و.
AR_FUSED_NONVERB = (AR_STATEMENT_OPEN | AR_SKIP_FIRST | AR_FEM_STOP | AR_ALEF_NOUN
                    | set("""هو هي هم هما هن انا انت انتم احنا نحن اللي الذي التي""".split()))


def has_act_ar(text):
    """True only when the cell ends on an imperative. Quiet by default.

    Order is the whole rule (Main, 02:53, from the lane's detector): strip the particles, then the first-word
    test, then the alef and taa shapes, and only then the narrative skip. Run the skip first and أعطيه،
    أعيديها، تدفعي go quiet - the lane lost thirteen cells to exactly that.
    """
    words = _ar_first(last_sentence(text))
    if not words:
        return True
    i = 0
    while i < len(words) - 1 and words[i] in AR_PARTICLE:
        i += 1
    first = words[i]
    # THE FUSED PARTICLE, before anything else looks at the shape: وفي آخر اليوم، واللي معاك، وهي محزومة. The
    # loop above strips only a bare و/ف/ثم, so a preposition or pronoun fused to the conjunction survives as one
    # token, ends in ي, and the feminine shape reads a statement as an act - twenty-six cells in ar_m08 alone.
    # Guarded on both sides: the remainder must be a word known not to be a verb, so وقفي وضحي واصلي keep their و.
    if (first[:1] in ("و", "ف") and first[1:] in AR_FUSED_NONVERB
            and first[1:] not in AR_IMP_LEX and first[1:] not in AR_IMP_LEX_LANE
            and first not in AR_IMP_LEX and first not in AR_IMP_LEX_LANE):
        # The last guard is not decoration: فكّي is an imperative that starts with ف, and stripping it leaves كي,
        # which is in AR_FEM_STOP - the first run of this rule turned فكّي المفصلة quiet in three cells.
        first = first[1:]
    if not first or first in AR_STATEMENT_OPEN or first in AR_SKIP_FIRST:
        return False
    if first in AR_IMP_LEX or first in AR_IMP_LEX_LANE:
        return True
    # THE NAMED NOUN STEMS, before the alef and feminine shapes: الكرسي، الصينيه، الكراسي، الليل. The article is
    # not the test - see the note on AR_ALEF_NOUN - so a noun that opens a cell is quiet only once it is named.
    if first in AR_ALEF_NOUN:
        return False
    # THE ALEF AND TAA SHAPES, before the narrative skip: أعطيه، أعيديها، اذهبي، تدفعي
    if first.startswith("ا") and first.endswith(("ي", "يها", "يه", "يك", "وا")):
        return True
    if first.startswith("ت") and first.endswith("ي"):
        return True
    # THE DISCRIMINATOR: an initial ي, ت or ن that is not ات is narrative present, not an act - تقول، تفصل،
    # تتكلم، تهدئ. This is what was flagging his column.
    if first[0] in AR_NARRATIVE and not first.startswith("ات"):
        return False
    # THE FEMININE IMPERATIVE IS A SHAPE: قفي، امسكي، اتركي، انقلي، اطلبي، اسألي، خذي، اسكبي - the object
    # pronoun handled, and ت before the ي excluded (بيتي، حكايتي are possessives).
    if (re.search(r"ي(ل)?(ها|ه|هم|هما|ك|نا)?$", first) and len(first) >= 3
            and not first.endswith("تي") and first not in AR_FEM_STOP):
        return True
    return False

