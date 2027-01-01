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
