# Arabic imperative detection for the life-pass act count

For the deploy lane. The count is "instruction = the cell's second sentence opens with an
imperative". English uses a verb list. Arabic needs a list plus three rules, and the list is not
stable: every cycle I wrote brought forms that were not in it, and each time the file read as
more silent than it is.

## Rules, in order

1. Strip Arabic diacritics before matching. Without this, `قولِي` does not match `قولي` and the
   file reads about 3 cells per slot more silent than it is.
2. A first word of `لا`, `ما` or `مت` is an instruction (prohibition): `لا تقولي`, `ما تسأليش`,
   `متقوليش`. Note that `لا شيء` is not a prohibition - it is a noun phrase - so check the second
   word for a verb before counting it.
3. a-initial form-IV imperatives (`أغلقي`, `أخرجي`, `أعطي`, `أكملي`) and 2fs present forms used
   as commands (`توقفي`, `ابقي`, `كملي`, `استني`) are instructions. The list below covers the ones
   that appear in the cycles I wrote; a rule-based fallback for unseen forms is the missing piece.

## What the list cost, cycle by cycle

- cycle 02 and 03: the first list. On m03 it read 47 per cent silent in the work slot against a
  true 36, and on the revision it read 56 against 33, until diacritics were stripped and the
  a-initial forms were added.
- cycle 08: added `انقلي وريهم سيبيه قللي اقري اقفي افتحي اديه وصليها كملي استني احفظي احضني
  افتحيه` after the arz work slot read 47 per cent against a true 31.
- cycle 18: added `سمي املئي ادفعيها اقرئيها ظلّي` and the `ما`/`مت` prohibition rule after the
  Arabic slots read 50 / 47 / 42 against a true 33 / 36 / 39.

- cycle 21: added for ar `اسهري اضبطي اسأليه اسمعيها اقرئيه تفقدي دعيها رتبي عديهما أريها أوقفي
  اختصري`, and for arz `اسهري اضبطي اسأليه اسمعيها اقريه رتبي عديهم قصري قوليلها وريهالها`. No
  misread this cycle: the three registers were written from the same cell in one batch, so the
  ratio came off the aligned English act map and the detector was not used to set a number.

## The lists as they stand

### ar (MSA register)
قولي اجلسي خذي قفي اسألي اذهبي اتصلي ضعي اخرجي أغلقي اختاري سلمي اتركيه اسأليها قوليها احك
اطلبي ضعيها خذيه احكي اضحكي ضعيه ابدئي التقطي ودعي ائتي احكيه خذيها جففي اغسلي البسي اطرقي
نامي اعرضي اطرحي قومي حددي أخرجيها أفرغي استعمليه اتركي اشكري عدي ابقي املئي اكتبي ادفعي
احسبي اكشفي كلي اقلبيه احملي علقي انظري امشي اكملي أريه اطفئي ادخلي اجعلي اتركيها اعملي
أعطي قوليه ارفعي أبطئي ارجعي اقرئي احمليها توقفي دعيه سمي اخفضي هنئي صافحي افتحيه اقرئيها
مرري أجبِي نادي امسكي أعطيها انقلي أريهم أعطيه قلّلي اقفي افتحي أوصليها انتظري احفظي احتضني
ادفعيها سمّي ظلّي أرسلي شاهديه أعطيهم اشكريهم ارفعيه اسهري اضبطي اسأليه اسمعيها اقرئيه
تفقدي دعيها رتبي عديهما أريها أوقفي اختصري

### arz (Egyptian register)
قولي اقعدي خدي قفي اسألي روحي اتصلي سلمي احكي حطي اطلعي اقفلي اختاري حطيها خديه سيبه
اسأليها قوليها اطلبي اضحكي ابدئي هاتي احكيها خديها نشفي اغسلي البسي اطرقي نامي اطرحي قومي
حددي طلعيها فضي استعمليه سيبي اشكري عدي متقوليش املأي اكتبي ادفعي احسبي اكشفي كلي اقلبيه
شيلي علقي بصي امشي كملي حطيهم وريه خلي طفيه ادخلي سيبيها اعملي ادي قوليه ارفعي اهدي ارجعي
حطيه اقرئي شيليها وقفي سيب اكتبيه اقفلي سميها وطي خبي اديها نادي امسكي انقلي اريهم اديه
أوصليها استني احفظي احضني اقريها املئيها ابعتي اتفرجي طلعيها سيبيها اديهم اشكريهم ارفعيه
اسهري اضبطي اسأليه اسمعيها اقريه رتبي عديهم قصري قوليلها وريهالها

## What is still missing

A rule for unseen forms, so the list stops growing: an Arabic first word that is not in the list and
not a noun phrase is probably a 2fs imperative if it ends in ي or is a-initial without ال. That
heuristic was not built. Until it is, treat the Arabic act count as understated by up to ten cells
per slot on a new cycle, and prefer the aligned English act map when the three registers were
written in the same batch.

## The article is not a rule, and the alef test was reading nouns as imperatives (1 Jan 11:09)

The corpus listing over every her cell in ar and arz (5,184 each) found the Arabic instrument wrong in both
directions, and the two dead constants were the cause of one half.

**AR_IMP_ALEF (the pattern with the ال exclusion) and AR_ALEF_NOUN were defined at lines 206 and 209 and never
referenced.** The alef test in has_act_ar was a bare startswith("ا"), so every definite noun that opens a cell
read as an imperative: الكرسي، الصينيه، الكراسي، الليل، الليلة، الصواني، العائلة، الحكاية، المية، العربية,
الطوارئ. Thirty-six cells across the two registers.

**The fix is NOT the article rule, and this is the part to keep.** A blanket "starts with ال is a noun" would
also take البسيه، البسي، التقفي، التفتي، القي - five real imperatives that only look definite because _ar_first
folds أ to ا, so ألبسي becomes البسي. Naming the article would cost five real acts to buy sixteen false ones. The
noun stems are named in AR_ALEF_NOUN instead, one by one, and AR_IMP_ALEF is left in the file with a note saying
it is deliberately not applied so the next reader does not wire it in believing it was an oversight.

The second half was a conjunction fused to the next word: وفي، واللي، وهي، والليل، والباقي. The particle strip
removed only a bare و/ف/ثم, so a preposition or pronoun fused to the conjunction survived as one token, ended in
ي, and the feminine shape read a statement as an act - twenty-six cells in ar_m08 alone. AR_FUSED_NONVERB strips
the و/ف, guarded on both sides so a token whose remainder is a known imperative keeps its و.

**The guard earned itself immediately.** The first run of the fused rule turned فكّي المفصلة quiet in three cells:
فكّي is an imperative that starts with ف, and stripping it leaves كي, which is in AR_FEM_STOP. Caught by diffing
every changed cell before and after, not by the total moving. That diff is now part of the pass.

**Measured, per register, her column, all 48 files:**

| | acts before | acts after | cells that were false acts | cells that were false silents |
|---|---|---|---|---|
| ar | 4507 | 4469 | 47 | 9 |
| arz | 4507 | 4439 | 72 | 4 |
| en | 4807 | 4807 | 0 | 0 |

The eleven imperatives the listing recovered are named in AR_IMP_LEX with their source: أغلق، أعطه، اذهب، أرِ،
أبقِ، ابلعيهن، اديهوله، اسألهم، املاها، اتبص، اقرا. Three stay quiet on purpose because they are not
imperatives: اتباعت، اتدلت، اتقرا open passively or narratively.

The gate's Arabic act line is a report, not a check - build.py's blocking imperative check is English-only - so
nothing blocks on this and no content moved. What moved is every Arabic act count ever printed.
