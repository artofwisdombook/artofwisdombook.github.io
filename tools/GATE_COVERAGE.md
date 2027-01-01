# What the gate actually reads

Written 30 Dec 23:27, after two blind spots in one night in the same gate. The point of this
file is that the next one is visible before it costs a night. It is a map of coverage, not a
claim that the coverage is right.

`python3 tools/build.py --version aow-app-vNNN` reads `app/content/{en,ar,arz}_mNN.json` for every
cycle in `common.CYCLES`, plus `app/content/dates.json` and `app/content/complete.json`, and writes
`out/content/`. Verdicts: **blocks** (GATE fails, nothing ships) or **reports** (printed, does not
block, held at a recorded count so it cannot grow).

| check | what it reads | registers | verdict |
| --- | --- | --- | --- |
| delivered sha | files named in `tools/delivered_shas.json`, byte for byte | ar, arz | blocks |
| truncated cells | every string in `name`, `bridge`, `detail` | en, ar, arz | blocks |
| reconciliation | files on disk vs `common.CYCLES` vs `complete.json` | all | blocks (a file not in complete.json is reported) |
| identical cells | every section **including `name`**; excludes `themes[].name` and `chalThemes[].name`, which are the card's group labels | en, ar, arz | blocks a file not yet served; served files held in `tools/identical_baseline.json` |
| title dice 0.80 | `name.m` vs `name.f`, content-word multiset dice | en, ar, arz | blocks a file not yet served; served files held |
| Arabic folded title | `name.m` vs `name.f`, folded word multiset (see `ar_title_fold`) | ar, arz (arz added 30 Dec 23:24) | blocks above the per-file count in `tools/title_baseline.json` |
| section skeletons | 4-word runs anywhere in the line, shared by more than 8 decans, `traits`/`chals`/`boosts` only | en, ar, arz | blocks cycles not in `complete.json`; **every served year is exempt** - see "The hole" below |
| openers | within-card cap and the absolute floor, `traits`/`chals`/`boosts`; life frames reported | en, ar, arz | blocks |
| register share | trait slots, prose share | **en only** | blocks |
| dist | life cells one word apart | **en only** | blocks |
| sentdup | the same sentence in both columns, `traits`/`chals`/`boosts`/`life` | **en only** | blocks at 1.00, reports 0.85-0.99 |
| dates.json | keys and genders | all | blocks |
| foreign script | a letter from the other script inside a cell | en, ar, arz | reports (arz_m17 carries one Latin fragment) |
| join / punctuation | words run together, lower-case start, missing stop | en, ar, arz | blocks |
| passive with the reader as agent | `detail` lines | **en only** | blocks |
| bridges | identical between the columns | en, ar, arz | reports only |
| read and held | files in `tools/hold_baseline.json` | en, ar, arz | blocks above the recorded count |
| acts (was: imperative debt) | `tools/qa_acts.py`, the per-slot act ratio | en, ar, arz | reports only, neither end blocks |
| ~~imperative debt~~ | `tools/imperative_baseline.json` | retired 1 Jan | **the file is gone and nothing read it**: its only consumer was the per-cell act rule, replaced by the per-slot ratio in 307b389. Do not re-baseline it - a number no instrument enforces is not debt, it is a claim |
| TARGET | 3-word runs anywhere in the line, 9 decans, all six sections | en, ar, arz | reports only, never blocks; one line per file, the single worst run |

## The three coverage facts that cost time tonight

1. **The folded title line ran on `ar` only** until 23:24 on 30 Dec. Every Egyptian title ever
   shipped went out unchecked by it. Fixed by iterating `ar` and `arz`.
2. **The fold itself was blind to the fault it existed for.** It stripped `ـها` only on words
   longer than four letters, so `عنها` never met `عنه`: 499 cells instead of 966, with the whole
   pronoun-moved class reading clean. The fold is now the MSA lane's, compared as a multiset.
3. **The four copy measures that catch a her column restating his run on English only** - `dist`
   (one word apart), `sentdup`, `register share` and the passive check. The Arabic her-column work
   is measured by lane tools the gate does not run: `qa_celloverlap`, `qa_within`, `qa_copydice`,
   `qa_dialect`. So an Arabic year can pass this gate while her column is his with the ending
   moved, and tonight's 900 Arabic title cells are the proof that it did.

The general shape, said once so it is not rediscovered: a check that only measures what it was
given will report clean on everything it was not given. When a check is added, the coverage line
above is the thing to write down with it.

## The harakat class (31 Dec 02:13)

A cell where the only difference between his line and hers is a harakat - `ساعدته` against `ساعدتِه` - is a
copy of his sentence with a kasra on it. Measured across all 141 files:

| register | cells differing only by a harakat | cells differing only by a ة | of those, missed by the standard dice |
| --- | --- | --- | --- |
| ar | 175 | 0 | 0 |
| arz | 3 | 0 | 0 |

So the book's own measure - `qa_copydice`, which goes through `common.words_ar` and strips the harakat and
the feminine marker before the dice - sees every one of them, at 1.00. Nothing in this class is invisible to
the standard. What misses it is a checker that keeps the harakat: that is how ar_m45's lane reported 2 cells
where the standard reads 9, and it is the same artefact class as the ACT and shadda faults found on 30 Dec.

The gate itself still does not run the dice, which is the wiring item: when `qa_copydice` goes in as a block
on growth, these 178 cells become visible as the debt they are. Worst files: ar_m50 30, ar_m49 19, ar_m18 18,
ar_m00 17, ar_m59 15, ar_m58 13, ar_m10 12, ar_m57 11.

## The frame measure, written down once (31 Dec 11:45)

Three lanes spent one night working to three different ideas of "a frame", and the cost was prose
rewritten to a measure the book does not use. This is the book's answer.

**The measure.** A frame is a run of words repeating across decans of the same section and the same
column. For `traits`, `chals` and `boosts` a frame is any **4-word run appearing in 8 or more decans**,
and that blocks a year not yet in `complete.json`. The **3-word run with a cap of 9** is a target: it is
printed, it never blocks, and a printed TARGET line is not a problem. The one-line sections -
`life.work`, `life.love`, `life.pressure`, and `essence` and `step` - are excluded by design, because a
reader sees one of those sentences per card: nothing in them counts as a frame, only copy, which the
copy detectors measure.

**The unit, exactly.** `qa_skel.skel(line, n)` (`tools/qa_skel.py:16`) strips punctuation and Arabic
diacritics, splits on whitespace, and returns **every** run of n consecutive words in the line - not the
first n, with no leading "you" dropped and nothing skipped. Each run is then counted by **distinct
decans** carrying it anywhere in that section's cell (`qa_skel.measure`, `qa_skel.top`). The number is
"how many of the 36 decans carry this phrase", not "how many times the phrase occurs": fourteen hits
inside one decan count 1, and a two-word phrase is below the smallest unit any of these checks reads.

| check | where | unit | cap | sections | blocks? |
| --- | --- | --- | --- | --- | --- |
| cross-decan repeat | `build.py:891-900`, `qa_skel.measure(data, 4, g)` | any 4-word run, distinct decans | 8 | traits, chals, boosts | yes, but only for cycles not in `complete.json` - every served year is exempt |
| within-card opener | `build.py:903-926`, `opener()` at `build.py:258` | first 3 words of a line | 3 of 11 trait lines, 2 of 7 chal lines, per card | traits, chals | yes, at the count recorded per file sha in `tools/opener_grandfather.json` |
| absolute floor | `build.py:929-950` | first 3 words | every decan | traits, chals, boosts | yes |
| frame target | `build.py:1284-1300`, `qa_skel.top(data, 3, 1, g)` | any 3-word run, distinct decans | 9 | all six | **no** - printed as TARGET, one line per file, the single worst run only |

The practical reading of that table: a frame is not a prefix, and the number that matters for a year
still in the queue is the 4-word one at 8. Everything else the build prints about repetition is
information. A lane that rewrites a `life` cell to break a frame is doing work the gate never asked
for; a lane that leaves 22 decans of `chals` on one 3-word run is inside the target and still inside
the blocking 4-word cap only if the 4-word run is over 8.

## The hole: the blocking cap exempts every served year

`build.py:898` gates `info["count"] > MAX_SHARED` **and** `(lang, cycle) not in shipped`. So no year
already in `complete.json` can ever fail the frame cap, which is why years carry frames of 29 of 36
decans while every build reads clean. That exemption was deliberate - a served year is live content and
a build cannot rewrite it - but it means the gate has never once reported the debt it exists to find.

Nothing here changes today. Lifting the exemption would block every ship until the sweep is done, so
the exemption stays until the sweep is scheduled. What follows is the list to schedule from.

### What lifting it would cost, measured 31 Dec 11:43

Population: the 140 files in `complete.json` (46 en, 47 ar, 47 arz), measured with the gate's own
functions on the served bytes. "Debt" is the sum over failing section-columns of (decans carrying the
run - 8): a rough count of cards that would have to be rewritten, not a precise one. Regenerate the whole
list with `python3 tools/qa_framedebt.py` (read-only, wired into nothing).

| register | files over the cap | section-columns over | debt (cards) |
| --- | --- | --- | --- |
| en | 19 of 46 | 46 | 373 |
| ar | 3 of 47 | 5 | 18 |
| arz | 3 of 47 | 5 | 17 |
| all | 25 of 140 | 56 | 408 |

A correction worth keeping: an earlier count tonight said 23 of 47 English years. It included en_m42,
which is in `common.CYCLES` but not in `complete.json` - read, not served - and it was cut differently
from the gate's own definition. The numbers here are the ones to quote: **19 of 46 served English files**
on the blocking measure, 27 of 46 on the 3-word target.

Worst five served English files, blocking measure:

| file | year | debt | worst runs |
| --- | --- | --- | --- |
| en_m13 | 1997 | 21 | `worth more to you` 29x traits.f |
| en_m25 | 2009 | 67 | `By Sunday write down` 28x boosts.m, `Somebody will tell you` 26x chals.m |
| en_m16 | 2000 | 26 | `You go cold when` 27x chals.m, `so say what you` 15x chals.f |
| en_m24 | 2008 | 73 | `There will be a` 26x chals.f, `By Sunday note what` 25x boosts.f, `You would sooner be` 24x traits.f |
| en_m15 | 1999 | 18 | `worth more to you` 26x traits.f |

### The order to do it in

1. **2007, 2008, 2009 together** (debt 49 + 73 + 67 = 189, half the English total, 17 section-columns).
   These three share four frames - `By Sunday write down`, `You will be asked`, `You would sooner be`,
   `There will be a` - so one rewrite pattern clears three years. This is the single biggest win and
   the one where the corpus shows a campaign rather than a writer's habit.
2. **2000** (debt 26). `You go cold when` 27x in his chals is the frame John already has in front of
   him, and its Arabic face is the same fault: `ar_m16` chals.m `تبرد حين يحكم من` 14x and `arz_m16`
   chals.m `فرد في جملة واحدة` 12x. One year, three registers, one job.
3. **1997 and 1999** (debt 21 + 18). The same frame in both years, her traits, `worth more to you` at
   29x and 26x. Two files, one pattern, and the highest single counts in the book.
4. **1968, 1971, 1978, 1983** (debt 15 + 12 + 3 + 15). The old cluster: `You will be asked` 18x in
   1968 chals.m, `has made you the` 18x in 1971 chals.f, `You are the one` 18x in 1983 traits.m.
5. **The rest** (1993, 1995, 1996, 1998, 2001, 2002, 2004, 2005, 2006 - debt 74 between them). Each is
   one or two section-columns. `You would rather be` in 1995 and 2001, `You will be told` in 1996 and
   1998, `so say what you` in 2004, and 2002 the smallest in the book at 2.

Arabic and Egyptian are 6 files and 35 cards between them, and 2000 is in both: do them with step 2.

**What a rewrite costs beyond the frame.** The within-card cap and the floor are keyed to the file's
sha, so editing a served file kills its recorded cards and the whole file must clear the cap at 3 of 11
and 2 of 7. Of the 19 English files above, only `en_m09` (2 cards) and `en_m17` (1 card) carry recorded
cards at all; the other 17 carry none, so their frames can be broken without meeting a second debt.

**One more gap found while measuring.** `load_grandfather()` (`build.py:284`) returns an empty map for
the floor, so the "floor held" line always prints 0 and an every-decan column would always block. No
served year has one, so nothing has been lost, but the line is not evidence of anything.

## Two narrower measures a lane can mistake for the gate's (31 Dec 14:03)

1. **The dice is all-pairs, not index-aligned.** `sentdup` splits every cell into sentences and compares
   his column against hers across the whole file - any decan, any section, any index (`tools/sentdup.py`,
   wired in `build.py`). A per-decan screen that compares his cell with her cell at the same index is
   measuring something narrower than the gate. On 2003 (m19) decan 0 that screen read clean while the
   gate found his `chals[3]` equal to her `chals[4]` and his `chals[4]` equal to her `chals[5]`, word for
   word, plus two cross-index pairs at 0.95 and 0.86 the lane had not seen. A local check should call the
   gate's own function rather than reimplement a per-decan version of it.

2. **`detail.use` and `detail.cost` are read for exact equality only.** The identical-cell check walks both
   slots; no dice in the book does, so his paragraph with one word moved is invisible to every measure the
   gate had. `tools/qa_usecopy.py` now reads them at the standard cut, same-index and cross-column, and the
   gate prints the number and blocks nothing. Only cycles 16, 20 and 40 carry either slot today, so the
   line is quiet; it will speak the first time the year pass adds the slots to an old-shape year.

## QUEUED: the trait cross screen at 0.60, blocking (1 Jan 11:29)

**Not built. Queued with its reason and its numbers so whoever builds it knows what it is for.**

**The blind spot it closes.** The trait index compares each of her trait lines with HIS line at the same index.
A sentence moved into a different slot passes it. The 1990 lane rewrote en_m06's her trait column with the
agreed method and ran an eleven-by-eleven cross over the decans at 0.60 as the screen. Its report: before, 224
of 396 same-slot pairs at 0.80 and 388 at 0.40; after, 0 at 0.80, 22 at 0.40, highest pair 0.57. The cross
caught twenty-two mirrors the index never saw, and **not one of them showed up in the index above 0.80** - so
the index at 0.80 would have certified that register clean while his phrasing was still standing in her column.

**What to build.** Keep the index at 0.80 exactly as it is, and add the cross as a second, blocking check: her
eleven trait lines against his eleven in the same decan, all 121 pairs, dice at 0.60, any pair above flagged
with both indices printed. The measure is the standard one - `qa_copydice.words` (three letters or fewer
dropped) and `qa_copydice.dice`.

**Do not ship it as a bare block.** `tools/qa_traitcross.py` measures both halves on the current tree, and the
debt is large: **98 of 144 files carry at least one off-slot mirror at 0.60, 617 pairs in total.** Worst:
ar_m03 62, en_m22 44, en_m14 28, en_m01 27, en_m47 26, en_m07 21, en_m02 15, en_m24 14, en_m06 14, en_m51 13.
A blocking check with no baseline fails 98 files on the day it lands, which is the "gate that can only be
satisfied by a year's full pass" problem again. It has to block above a recorded count, keyed by file sha, the
way hold_baseline and identical_baseline do, so a file that has not changed carries its debt and a file that
has changed must not grow it.

**The seed baseline is `tools/traitcross_baseline.json`**, generated from the current tree at 11:29: per file,
its sha, its off-slot pairs at 0.60, all cross pairs, all cross lines, and the index counts at 0.80 and 0.40.

**One number does not reproduce and must be settled before the check blocks.** On the tree's en_m06 (sha
1702e5e6, commit 997efc0) this tool reads **250 pairs at 0.80 and 390 at 0.40**, where the lane reported 224 and
388; and **14 off-slot pairs over 13 her lines** where the lane reported twenty-two mirrors. The shape of the
finding is not in doubt - en_m06's index max is 1.00 and the cross flags 373 pairs, so the file is a copied
column and the index cannot see it - but a blocking check whose baseline disagrees with the lane's measure by 26
pairs will fight the lane on its first file. Reconcile the two cuts on that file, then seed the baseline.

## NOT A GATE: dice on the bridge (1 Jan 11:32)

Main measured the bridge across all 144 registers and read the cells. **No dice check on `bridge`, at any cut.**
The reason is that the bridge is the one field where identical is right and near-identical is wrong, which is the
inverse of every other field measured today.

- A bridge is the situation and its cost, not a gendered psychology, so the two columns may legitimately carry
  the same words. "Your hand is on the door before the meeting agrees. Half of it is open. You are through." is
  identical in both columns and correct.
- The 0.90-0.999 band is the worse one. en_m05 d0 changed "The ledger sits in your head and nobody sees it" to
  "The ledger stays in your head where nobody sees it" - one clause flipped, same paragraph, and it reads as
  machine output. A dice gate would flag the correct identical pair and pass the machine one.

So a bridge check, if one is ever wanted, has to read the cells rather than score them. It stays out of the gate.

## The merge hazard: a register worked in two passes reverts itself (1 Jan 11:46)

The 1990 lane finished en_m06 in two passes on two bases - the trait column first, then challenges, essences and
bridges. The second file still carried the OLD trait column, so shipping it alone would have silently reverted
the first half of the register: 250 of 396 trait pairs back at 0.80. **No gate can see this.** Both files are
valid against the tree; the fault is only visible by diffing the two files against each other.

The rule from here: **a register leaves a lane whole**, one file. If two files do arrive, the shipper diffs them
against each other before merging, not only against the tree. The merge that worked - cells from the later file,
traits from the earlier - is what shipped as the candidate here, and its numbers (traits 250 to 0, chals 157 to 0,
essences 34 to 1, bridges unchanged) are the proof the merge was the right one.

## The passive-with-the-reader-as-agent fault is English (1 Jan 11:46)

Recorded beside the NOT-A-GATE entry so nobody goes looking for it in Arabic. The Arabic lane looked before
changing anything and found **no bridge of hers carrying a damma-passive verb where his is active**. The fault the
English lanes are fixing is an English fault, not a book-wide one - the second time today a fault turned out to be
narrower than the number that found it.

## lifetrait blocks at 0.60, reports at 0.40 (1 Jan 11:47)

Main's ruling, from the en_m06 merge. Between 0.40 and 0.60 is shared subject matter on a card about one person,
and gating it would keep a register off the site for being coherent. Above 0.60 every cell opened on that file
was a sentence lifted whole from the life cell of the same decan:

    d23 pressure cell: "You meet a tight week with a plan for next year. Do the small thing first."
    d23 trait:         "You meet a tight week with a plan for next year."

The tree has zero cells above 0.60; the merged file had 27, nine above 0.70 and two above 0.80 - a regression the
trait rewrite introduced, not a threshold problem. So the per-cell ceiling is 0.60 and the 0.40 count is still
printed every time, because the mean hides the fault.

## QUEUED, next two: the new-only block, then the Arabic feminine-form check (1 Jan 11:50)

**Not built. Queued with their rules so they do not depend on anyone's memory.**

### 1. New-only blocking (Main, 11:39) - do this first
Three releases in a row were held by carried debt while fixing thirteen, four and three real faults: the gate
was protecting the wrong thing. So for essdup, sentdup and lifetrait: **block on the new count, print the carried
count**, and print the five columns every time a sha-keyed baseline blocks - old / new / carried / new / fixed.
A sha-keyed baseline exists to stop debt riding through a rewrite unnoticed, not to stop a rewrite that fixes
thirteen things because eighteen others were already there. lifetrait's per-cell ceiling is 0.60 as of 11:47.

### 2. Her Arabic verb must be feminine (Main, 11:50) - do this second
The 1990 lane found it in ar_m50: her column carrying masculine and plural verb forms where the feminine belongs -
"تتركن العمل يمشي وتسكتين", "لا تتركن" four times, "تترك الورقة في يده" - corrected to تتركين and لا تتركي, seven
lines. **It is the same fault v658 shipped to fix in ar_m19**, found a different way in a different register,
which is the pattern: the Arabic was written once and the feminine ending applied unevenly.

The check, in her ar and arz columns: **flag any word that starts with ت and ends in ن but not ين; any لا + ت...ن;
and any imperative that is not feminine.** Print per file, block on new.

**Take the lane's rule, not a fresh one.** It caught its own classifier counting ترتيب as a verb because it
starts with ت, and corrected the rule to "starts with ت and ends in ين" before re-reporting. A rule that reads
right on the list and wrong on the language is the fourth instance today; the lane's correction is the reason to
trust its numbers over a fresh invention.

### The feminine-form check, in the lane's own words (1 Jan 11:53)

Three rules, from the lane that found the fault in ar_m50. Use these; do not invent a variant.

1. **The first word of the line starts with ت and ends with ن but not with ين**, and the line is second person.
   That catches تتركن، تترك، تقول sitting in a feminine column. The ending test is what makes it usable - ترتيب،
   تغيير and طريق all start with ت and are nouns, and a first-letter test alone flags half the register. The lane
   hit exactly that and tightened the rule after ترتيب was counted as a verb and inflated a decan's count.
2. **لا + a word starting with ت and ending in ن but not ين** - the jussive, which takes ي in the feminine: لا
   تتركي، لا تكملي، لا تنسي. This caught seven lines in a single block of ar_m50.
3. **The imperative** - a bare command where the feminine adds ي: قول، اعمل، اسأل، خذ، امش. The life cells in that
   file already use قولي and اعملي, so a bare قول in her column is the fault.

**Report the line, not just the count.** The fix is one letter and the reader sees it before any measure does; a
number tells nobody which sentence to open.

Two notes from that lane worth keeping beside the rule. Its three remaining adjacency flags (الحذرون، الغرفة،
تسمعينه) are artefacts of its own classifier and it checked them by eye rather than changing a line to satisfy a
script - the fourth time today a lane found its own instrument wrong. And it reports d28 her[1] word-for-word
identical to his[0] ("المقدمة عندك مكان هادئ لا مكان عالٍ"), a line it had written itself from the same image,
which the index scored 1.00: the cross catches what the index cannot even when the same hand writes both.

## BUILT: new-only blocking for essdup, sentdup and lifetrait (1 Jan 12:05)

Main's ruling, 11:39: three releases in a row were held by carried debt while fixing thirteen, four and three
real faults. A sha-keyed count cannot tell a fix from a break - it only knows the file changed.

**What changed.** The essdup and sentdup baselines now record the hit KEYS of the last ship (`keys`, per file
name), not only their number, so the gate can say which of three things happened:

- a key that is **new** blocks, and the sentence is printed beside it;
- a key that was there before is **carried**, printed, and never blocks;
- a key that has gone is **fixed**, printed, and the number it moves is shown.

Five columns are printed per file: **old / new / carried / new / fixed**. The 224 essence keys and 2,982
identical-sentence keys of the tree at v660 are seeded, so the first run after this change carries everything it
finds and blocks on nothing.

**lifetrait no longer blocks on the 0.40 count** - it grew 19 to 83 on the en_m06 merge with no lifted sentence
below 0.60, because between 0.40 and 0.60 is one person's subject matter on one card. The count still prints, with
its delta; the per-cell ceiling at 0.60 does the blocking, on new or worse cells only.

**The near-miss sentdup pass (0.85-0.99) now runs on demand** rather than every build: it cost about thirty
seconds and it never blocked. `sentdup.measure(data, "diff")` with `near` set reproduces it.

## BUILT PRINT-ONLY: the feminine-form check, and what it actually finds (1 Jan 12:07)

`tools/qa_femform.py`, the lane's three rules, over every her-side line in ar and arz: **13 lines flagged, and I
can read exactly one of them as the fault.**

- **The one real line:** ar_m41 d0 life.work "اكتب عدد الأسابيع على ظهر الورقة." - a bare masculine imperative
  where the feminine adds ي. That is rule 3 working.
- **The other twelve are third-person feminine or passive verbs**: تقارن، تأتمن، تحسّن، تراهن، توازن، تزن، تظن،
  تُعلن، تُسكن، تجلسان. Rule 1 - first word starts with ت and ends with ن but not ين - cannot tell 3fs from 2fp in
  unvocalised text. It is the same wall as this morning's 196: with no marker in the text, the count is a reading.

**Two traps found while building it, both the lane's trap with ترتيب.**
- Diacritics split tokens: قولِي was read as قول + ي and flagged twenty-three times in ar_m09 as a bare
  imperative. The tokeniser now keeps the harakat and strips them after.
- قول opens seven lines of ar_m16 as a verbal noun ("saying the sentence ... equals money") and تمن is ثمن, the
  price, written with ت in Egyptian - nine lines in arz. Both are excluded by name, not by rule.

**What it needs before it can block:** a second-person test rule 1 does not have. Either the line must carry
another 2fs marker (a ـين verb, a ـك pronoun) or the check blocks only on rule 3 and the jussive, which are the
two that found real lines. That is a decision, not a build step.

## BUILT: the feminine-form check blocks on rules 2 and 3 (1 Jan 12:24)

`tools/qa_femform.py` is wired into the gate. **Rules 2 and 3 block on NEW lines; rules 1 and 4 print.**

- **Rule 2** - لا + a word starting with ت and ending in ن but not ين: the jussive, which takes ي in the feminine.
- **Rule 3** - the bare masculine imperative where the feminine adds ي: قول، اعمل، اسأل، خذ، امش، اكتب، اسمع.
  This is the rule that found the one real line in the whole library, ar_m41 d0 "اكتب عدد الأسابيع", fixed at
  v663.
- **Rule 1 prints** - a first word starting with ت ending in ن but not ين flags twelve third-person feminine verbs
  for every real 2fp one (تقارن، تأتمن، تحسّن، تراهن، تزن، تظن). A check that fires on every 3fs verb gets
  switched off within a week.
- **Rule 4 prints** - لا + ت...ين as a prohibition fires 30 times in ar_m50 and 24 in ar_m41, and most are her
  trait column describing her, where the indicative is correct and the sentence is not a command at all.

New-only like essdup and sentdup: the baseline holds 889 keys across the 98 Arabic files at v666, a new key
blocks and prints its line, carried keys print, fixed keys print. **Proved before trusting it:** a bare اكتب
planted in ar_m41 d1 love produced `NEW ar_m41 d1 life.love 3 imperative اكتب | ...` and GATE FAIL; the tree was
restored and nothing shipped.

## The general rule: a name-only edit is 37 bytes and five baselines (1 Jan 12:21)

The name lane's words, and the clearest statement of it anyone has made. Any pass that touches a file pays every
sha-keyed baseline on it, and if the gate cannot distinguish carried from new then every small fix costs a full
register repair. The opener and floor baselines now fall back to the file NAME after the sha lookup misses, so a
card carries its recorded count across a sha change and only a NEW over-cap card blocks. That is what lets nine
names into en_m08 without waiting for his column's five faults to be fixed.
