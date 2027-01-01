# The specification shape - her column, all years

Written 31 Dec 2026, after John read the live 2004 page (female, 24 Sep 2004, cycle 20,
decan 27) and said: "كده أحسن كتير". The specification shape replaces the scene shape for
every her column in the app. This file is the definition. A lane writes from this file, not
from a memory of one decan.

The sample it was derived from: app/content/ar_m20.json, arz_m20.json, en_m20.json, decan 27,
her column only. That decan is the calibration cell for every rule below.

## The copy measure is DIRECTIONAL (ruled 1 Jan 16:00, from Main's 15:57 finding)

The fault is HIS SENTENCE SURVIVING IN HER COLUMN. So the measure asks one question: how much of his cell
reappears inside hers? A symmetric dice asks a different question and gets the wrong answer, because she is
usually the longer cell: his five tokens shared out of a union of ten reads 0.40 while his sentence sits whole
inside her line. Every "0 of 972" produced by a symmetric measure is therefore a report about similarity, not
about the fault.

Definition, and it is the one the gate enforces:
- his cell, every token of two letters or more (in Arabic the construction words - من، إن، ما، ده، زي - are two
  letters and carry the sentence; the three-letter floor was the lenient cut in a different costume);
- every diacritic stripped INCLUDING THE KASRA: common.words kept the feminine -i marker as its own token, so
  "انتظرتِ" and "انتظرت" compared as different words and the ending, which is the entire fault, vanished;
- his side needs at least three such tokens, otherwise the cell is not measured;
- the score is the share of his tokens that reappear in hers, flag at 0.60.

Her column must be written from her own description, so a cell at or above the flag is a fault whether or not
her sentence is longer, more specific, or better than his.

## The one rule

A reading is a specification of a person, not a story about one.

The old shape built a scene (a door, a kitchen, a road) and every cell stayed inside it, so the
reader learned about the object and nothing about herself. The new shape states what the person
is made of, what each part is for, and what to do with it. If a sentence would still make sense
with the reader replaced by a stranger, it is not specific enough.

## The two inputs, and the fusion

Every cell is written from the intersection of two archetypes, both already in the tree:

- the decan: app/content/{lang}_decans.json, 36 entries, each with a title, an essence, three
  traits, a use, a cost and a step. It is a stance - where the person's attention lands.
- the year: app/content/{lang}_animals.json, 60 entries, each with a title, an essence, two
  traits and a tension. It is a working style - how the person gets things done.

Read both in the language you are writing, then write the person that both describe. The decan
alone produces a generic type; the year alone produces a generic method. Neither is the reading.
Example: decan 27 (The Balancer: feels what is off before it is named) with cycle 20 (The
Inventor: repairs with what is already in the room) is not "a balancer" and not "an inventor".
She is the one who fixes the small fault before anyone sees it, using what is there.

## The slots

The page renders these fields from the year file. Every cell is her column (`f`) unless stated.
Male cells are not touched in this pass.

| field | what it holds | length |
| --- | --- | --- |
| name.f | a picture with movement (see below) | 6-10 words |
| detail.essence.f | the one-line summary of what she does with what she has | 1 sentence, 12-18 words |
| detail.traits.f | 11 raw traits, three groups of 4/4/3 | 1 sentence each, target 12, never over 20 words |
| detail.chals.f | 7 challenges, three groups of 2/2/3, each carrying the move that lowers it | 1 sentence each, same ceiling |
| detail.boosts.f | 3 concrete acts for this week | 1 sentence each |
| detail.life.work/love/pressure.f | what it looks like in that part of life, then the act or the named omission | 2 sentences, the last one an act or the named omission (Main, 1 Jan: "the life cell may end on the act OR the named omission") |
| detail.step.f | one thing to do this week | 1 sentence |
| bridge.f | the closing statement: what this is worth, what it costs, what to do | 3 sentences, never over 20 words each |
| detail.use.f | what the trait is for and where to point it | 1 paragraph, 50-90 words |
| detail.cost.f | what it takes from her | 1 paragraph, 40-70 words |

Themes: keep the app's three group labels per section (`detail.themes`, `detail.chalThemes`).
They are section labels, not sentences, and they are excluded from every duplicate check.

## The name

A picture with movement: the reader sees someone doing something. It is not a description of a
quality ("The Balancer", "The Calm One"), not an object, and never his line with the gender
moved. It must say what she does, in a way only this fusion does it.

Calibration: `The One Who Fixes the Fault Before Anyone Sees It` / `التي تصلح العيب قبل أن يراه
أحد` / `اللي بتصلّح العيب قبل ما حد يشوفه`. That picture is hers alone because the decan supplies
the noticing and the year supplies the repair with what is at hand; another decan would notice
and say it, or build something new.

## Prohibitions, for every cell

- No scene, no object, no kitchen, no workshop, no road, no door. One picture exists only in the
  name, and it is a picture of her doing something, not of a thing.
- No story about how she behaves at work. Say what the trait is and what it is for.
- Nothing named from the system: no sign, no element, no animal, no decan, no cycle, no
  astrology, no "this combination".
- No assumed situation: no partner, no children, no boss, no money trouble that she may not have.
- No line that would fit anybody. If it survives a swap to another decan, rewrite it.
- Her column is written from her own description, never from his line with the ending moved.
- Plain and easy: one idea per line, one comma at most, no question marks, no doubled words,
  no literary phrasing, no metaphor carried across cells.

## Language rules

- ar: MSA, feminine second person throughout (تفعلين). No Egyptian markers (the dialect gate's
  list is the reference). Same content as the Egyptian column, not a word-for-word rendering.
- arz: Egyptian, feminine second person (بتعملي). Written as Egyptian, not translated.
- en: second person, plain English, no feminine wording needed beyond the reader.
- Gender is correct everywhere, including verbs, pronouns and the acts in the life cells.
- All three registers say the same thing. They are three writings of one specification, not one
  text and two translations.

## detail.use and detail.cost

These two fields did not exist before this pass, which is why the two cards were empty. Shape:

    "detail": {
      "use":  { "m": "...", "f": "..." },
      "cost": { "m": "...", "f": "..." }
    }

`use` is the centre of the new shape: it says what the whole set of traits is for, where to point
it, and what happens if she points it at the wrong thing. `cost` says what carrying it takes from
her, stated to her, in her register - not a note about the reading. Both are paragraphs, not
lines, and both are written after the eleven traits, because they summarise them.

His side of these two fields has to be non-empty for build.py to pass. Until Main settles whether
his column gets the same shape, write his two cells from his existing lines only, and say so in
the hand-off.

## What the page does with these fields today

- core card: name, the hello line, essence. The eleven traits are shown on their own card.
- traits and chals cards: the three groups, in order.
- step card: detail.step.
- use and cost cards: rendered. `detail.use` and `detail.cost` come from the year file when it carries
  them, and fall back to `{lang}_decans.json` when it does not.
- boosts, life, merge (bridge) and ask cards: rendered on a year reading.

**THIS SECTION WAS STALE UNTIL 1 JAN 2027, and it was believed, which is why it is written out here.**
It used to say that use, cost, boosts, life, merge and ask were "skipped entirely on a year reading by
the skip rule at app/index.html line 800", and that a year file could be complete and show six cards
fewer. That was true of an older page. The skip rule is gone, line 800 is now the ask panel code, and
the step list at app/index.html line 610 carries all eighteen steps. Verified on 1 Jan by walking a live
year reading at aow-app-v684 (Arabic, born 15/7/1966, cycle 42) and reading the words off every card.

The order a reader actually meets, walked on that reading:
1. the opening card, name and title
2. the second pattern
3. use - "كيف تستخدمها"
4. cost - "وماذا تكلفك"
5. traits - "ما تجيده", the eleven lines
6. chals - "أين تتعثر"
7. boosts - "ما يجعلها تعمل"
8. life - "في الحياة", work, love and pressure
9. step - "شيء واحد هذا الأسبوع"
10. the one-tap poll
11. the optional next-phase offer
then ask, share, partner, daily, dbridge and bridge.

## Gates, before a year is handed over

1. `python3 tools/build.py` - whole tree, must pass. It checks structure, the 11/7/3 counts, the
   three groups, the act at the end of every English life cell, truncated cells and the person
   and dialect reports.
2. Her-vs-his copy dice on every cell of the year, all three registers: 0 at 0.80, 0 identical.
   Highest cell should sit near 0.50, which is the ordinary shared vocabulary of the book.
3. `python3 tools/qa_nouns.py <file> --decan <n> --column f` - no object word may repeat in three
   or more traits. Prepositions and pronouns may; a noun may not.
4. `python3 tools/qa_dialect.py <ar file>` - 0 certain Egyptian markers in an MSA file.
5. `python3 tools/qa_title.py <file>` - 0 titles that are his with the gender moved, and the new
   name appears nowhere else in the corpus.
6. His column: 0 male cells changed, checked path by path against the previous commit.
7. Every line inside the line rules: 20 words hard, one comma, no question mark, no doubled word.

## Hand-off

One year at a time, three registers together, the way m20 decan 27 was handed over: the three
files as attachments with their sha256, the names chosen, the dice and noun numbers, and anything
that could not be finished. The deploy lane ships; a content lane never pushes.

## His column (added 31 Dec, John's correction: both columns together, year by year)

The man gets the same specification shape, and it is written from his own counter, never from
hers with the ending moved. Same two archetypes, same slots, same prohibitions, same length
rules; different person.

- His cells describe a man: masculine second person throughout (تفعل / بتعمل), no feminine
  endings, no feminine imperatives. The gate checks this.
- The fusion is the same pair of archetypes, but the man's expression of it is not hers. If a
  line works for both by swapping one ending, it is the old fault and it is rewritten.
- The measure runs both directions: his cells against hers, and hers against his, 0 at 0.80,
  0 identical. Neither column is the other's source.
- The three life cells are the man's life, not hers with a pronoun moved.
- detail.use and detail.cost are his: what the trait is for in his hands, and what it takes
  from him.

A year is not shippable until both columns are in the new shape. A half-new year is the exact
fault this pass exists to remove, and the 1964 case - a male column that has to be written from
his own counter rather than converted - is now the normal case, not the exception.

## Batch size and pace

Cells per decan, per column, per register: name 1, essence 1, traits 11, chals 7, boosts 3,
life 3, step 1, bridge 1, use 1, cost 1 = 30.

- one decan, both columns, one register: 60 cells
- one decan, both columns, three registers: 180 cells
- one year (36 decans), both columns, three registers: 6,480 cells

The measured rate for a column written properly, including its measure and fix pass, is 250 to
300 cells an hour. So one year is about 22 to 26 hours of writing at that rate, and 36 decans
of his per year is half of it.

Batch of six decans, both columns, three registers = 1,080 cells, handed to Main as a progress
report; the year ships as one unit when all 36 are done and the gates pass.

## The order

2004 (cycle 20) first, because its decan 27 is the calibration cell and half the year is already
written. Then descending toward 1961, then 2012 through 2026, one year at a time, both columns,
all three registers.

## Five named faults a writer checks by reading (not by the dice)

The dice measures one thing: how much of his cell survives in hers. Four of the five faults below are invisible to it, and the fifth is only caught when the count is printed. Every writer checks these by reading the block before reporting it.

**1. The mirror arriving through grammar.** Hers is his sentence with the feminine ending: same subject, same verb, same order. The dice sees only the last few cells of a block, and the writer who has just written his line writes hers by adding a ت. Test: cover his line, read hers alone, and ask whether it could have been written without his on the page. If not, rewrite hers from her own stance.

**2. The same-slot duplicate.** His cell in slot n says the same thing as her cell in slot n, in different words. The dice cannot see it because the wording differs; the checker's DUP rule catches only verbatim repeats. Test: for each slot, ask whose failure this is. A slot where both columns describe one weakness is one column's cell written twice.

**3. The repeated opening.** Costs, challenges, and steps that begin with the same three words across adjacent decans ("you pay in the picture drawn of you", "this week say"). Each cell is clean alone; the year reads as a template. Test: read the first three words of every cost in the block in one column, top to bottom.

**4. The bridge that repeats a life line.** The bridge closes on a sentence already used verbatim in work, love, or pressure for the same decan. It passes the dice and passes the count. Test: read the bridge's last sentence next to the three life lines of the same decan.

**5. The wrong cell count.** Eleven traits, seven challenges, three boosts. A block written by appending rather than replacing drifts to eight or twelve, and every count-based gate downstream is then measuring the wrong thing. Test: print the counts per section for every decan in the file, not only the ones just written.

A sixth, softer than the five: **his failure close to hers in subject.** Not the same sentence, not the same slot, but if both cells would be true of one person, one of them is in the wrong column. The dice cannot see it and neither can the DUP rule. Test: read the two columns side by side and ask whose traits you would be pleased to have; if the answer is always hers, his column is the shadow.

## Rule artefacts (found in the 1969 / cycle 45 rewrite, 31 Dec)

These are not writer moods. They are properties of the shape that will bite any lane, and the checks below catch them only if you run the check that owns the cell.

1. The mirror through an imperative, in a boost. A boost is one short instruction, so the only thing separating his from hers is usually the imperative ending: "قول حدك في أول مجلس" against "قولي حدك في أول مجلس". The cross screen reads eleven traits against eleven traits; it does not read boosts. The dice reads boosts and catches a copy, but a one-letter move scores around 0.83 and reads as clean in a quick look. Rule: a boost in her column must name an act of hers, not his act with the imperative moved. Fixed d14 arz by giving her a different act (she writes what is hers and what is not on one sheet).
2. The write that reports success on nothing. An old-shape decan has no detail.use and no detail.cost key. A write that sets detail["use"]["m"] on a decan without those keys either raises and saves nothing, or (with a silent path) saves the rest and drops the card. Tonight it raised after the in-memory edits, before the dump, so nothing was written, and the only visible sign was that the file's sha did not change. Rule: create the missing keys before the write (setdefault), and read the file back in the same call, checking the cells you added, not just the name. A check that reports success on nothing is worse than no check.

Both were caught in the same block. Neither was caught by the dice or by the build gate.
