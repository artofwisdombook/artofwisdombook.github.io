# The specification shape - her column, all years

Written 31 Dec 2026, after John read the live 2004 page (female, 24 Sep 2004, cycle 20,
decan 27) and said: "كده أحسن كتير". The specification shape replaces the scene shape for
every her column in the app. This file is the definition. A lane writes from this file, not
from a memory of one decan.

The sample it was derived from: app/content/ar_m20.json, arz_m20.json, en_m20.json, decan 27,
her column only. That decan is the calibration cell for every rule below.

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
| detail.life.work/love/pressure.f | what it looks like in that part of life, then the act | 2 sentences, last one an act |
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
- use and cost cards: read from `{lang}_decans.json`, not from the year file, and skipped
  entirely on a year reading by the skip rule at app/index.html line 800.
- boosts, life, merge (bridge) and ask cards: also skipped on a year reading by the same line.
So a year file can be complete and still not show six of its cards. The page fixes are the deploy
lane's; a content lane reports them and does not patch index.html.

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

## The facet split (added 31 Dec, after decan 8)

Writing his column as a translation of hers lands at 0.85-1.00 and needs a dozen rewrites. Writing
both from one list of the fusion's facets, and giving each column a different half of the list,
lands at 0.75-0.81 with two or three fixes. So: list eleven facets of the fusion before writing,
give hers the ones that sit in her world and his the ones that sit in his, and never let a cell in
one column answer the same facet as a cell in the other. Both columns still describe the same
fusion; they just do not describe the same eleven facts twice.

## The two gate faults that go with the facet split

1. His boosts must be written separately. A boost drafted for both columns in one breath comes out
   identical, and build.py blocks a sentence served to both columns. This blocked 2004 decan 11.
2. The bridge is the cell most likely to be a translation of hers in ar and arz, because both
   columns end on the same closing move. Write his bridge last, and check it first.

## Two rules that removed most of the fix passes (31 Dec)

1. A half-fixed cell reads clean to the eye and fails the measure. Rewrite the whole cell, then
   measure the cell, never the sentence. A cell whose first sentence is new and whose second is
   still hers scored 0.86 while looking rewritten.
2. Write his column first, from his own situation, and do not open hers while his is on screen.
   The 1969 lane went from six to eleven flagged cells a decan to none when they switched the order.
   His first, hers second, then the dice.

## The fault count: a screen to run per decan, not a judge

Before a decan is called done, count how many of his eleven traits read as a fault and how many of
hers do. Use the marker list. If the two counts are far apart, the decan is not done.

Markers (English): fears, thinks, gets angry, leaves, loses, forgets, cannot, counts that as,
stops, delays, doubts, carries the worry, does instead of, stays silent, hides, compares,
cuts down.

Markers (MSA): يخاف، يظن، يغضب، يترك، يخسر، ينسى، لا يستطيع، يحسب ذلك، يتوقف، يؤجل، يشك،
يحمل القلق، يفعل بدل، يصمت، يخفي، يقارن، يقلل من.

Markers (Egyptian): بيخاف، بيفتكر، بيزعل، بيسيب، بيخسر، بينسى، مش قادر، بيحسب ده، بيقف، بيأجل،
بيشك، بيشيل القلق، بيعمل بدل، بيسكت، بيخبي، بيقارن، بيقلل من.

The screen is not the judge. It is there so a writer cannot miss by an order of magnitude.

WHY, in one line, because this is the part that gets misread: owning the failure is not the test.
The test is whether his eleven traits are competences the way hers are, with his failures in his
challenges and the price in his cost cell. A man reading his own card must not be handed a list of
accusations.

## Two more rules for the pair (31 Dec, after the shipped year failed the act test)

1. Check each of hers against all eleven of his, not only the same index. A pair can be clean at the
   same number and still be one act across the column: her trait 4 against his trait 2. Cross-pair at
   0.80 or above is the same fault.
2. Do not let the polarity become a rule. "He acts on the thing, she acts on the person the thing
   lands on" is a good generator and a bad law: held across 36 decans it tells every reader the same
   sentence about men and women. Invert it where the decan allows, and alternate across the year.
   The test is a reader's test: take any three decans and ask whether one sentence about men and
   women would explain all three. If it would, the split has become a rule and not a reading.
