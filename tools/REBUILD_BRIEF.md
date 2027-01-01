# The rebuild brief

Written 1 January 2027, after the decan test. This is the brief for any lane that rebuilds a cycle
of the reading app. Read it in full before you open the sheet. It replaces every earlier brief on
this work, and where it disagrees with anything you were told before, this wins.

## What the job is

The app is built from 36 decans times 60 year cycles. In 30 of the 48 written cycles the decan was
never used: every card in the year is the year's animal repeated at all 36 positions. So two people
born eleven months apart in the same year read the identical card, while the page prints each
decan's name above it. That is the fault.

A rebuild writes the 36 decan cards of a cycle from `tools/DECAN_SHEET.md`, in all three languages:
`en`, `ar` and `arz`. Three registers per cycle. Thirty cycles. 90 registers.

**The sheet is a specification, not copy.** Nothing in it is written to be published. You write your
own register from an entry, in your own language, in your own voice. The three registers are three
writings of one specification, not one text and two translations.

## The order

`tools/REBUILD_ORDER.md`, earliest birth year first unless Main says otherwise. Do not pick your own
cycle and do not start a second one until the first is shipped.

## The method, per decan

1. **Read the sheet entry and hold six things:** the one act, the object, its opposite, the two
   decans either side (forbidden in this card), the trap, and the animal line.
2. **Write HIS column from the sheet entry first. Then hers.** Never hers first with his written
   from hers. Measured: writing his from her card lands the first pass at 8 to 14 cells over; writing
   his from the sheet lands it at 1 to 8. This is the single biggest time-saver in the brief.
3. **Second person, active voice, both columns.** His column is not a description of a man and hers
   an address to a woman. Every essence starts "You" and does something.
4. **The animal gets one clause of method and nothing else.** Never the act, the object, the
   standard or the remedy. Check it **word by word against the animal's vocabulary, whatever the
   sense** - "line" in "read one line", "straight" in "straight answer" are the animal creeping back
   as ordinary English and a check for subject matter will never see it. Decans 02, 24 and 25 take no
   animal vocabulary at all.
5. **The act travels, the vehicle does not.** The sheet specifies the act; you find the vehicle that
   carries it in your language. Say the act aloud in the target language and see whether it still
   means the same thing. Three known cases: 21's light (ألقي الضوء على means to shed light on a
   subject, so it reads as explaining somebody rather than giving them attention), 16's chosen
   (اختار is flat and the warm Egyptian drifts toward destiny), 22's cheque (reads as a bank
   instrument, not patronage).
6. **The reader sees one card.** Check that the eleven traits inside your card do not all share one
   construction - that reads as a tic in a single reading. This is about CONSTRUCTION, not about
   idea: a repeated sentence shape across cards is not the reader's complaint and is not worth
   fixing, but a repeated IDEA across cards is the entire fault you were hired to repair. Every card
   must carry its own decan's act and its own object, and that is what the sheet is for.
7. **Write the essence LAST** (Main, 1 Jan 17:41, from the lane's third card on en_m42). Write the traits,
   the challenges, the boosts and the life cells first, then the essence, so the act has somewhere to land. On
   all three of en_m42's first cards the first pass had the act and dropped its SECOND HALF - the part that
   says what it costs or what it settles. d0 lost "without apologising for the silence", d1 lost "in front of
   the person asking", d2 lost "at the moment the cost of silence becomes real". Those are the same three
   things the blind reader found missing in en_m06, where the second half had migrated into a boost. So the
   fault is not random and it is not a reading artefact: it is what a first pass does, every time. The
   mechanism: if you write the act first you write it out of nothing and you write the front half; if you
   write it after the eleven traits, the traits have already established what the act costs, and the second
   half arrives because it has somewhere to arrive from. This is a mechanism, not a reminder to be careful.
   Cause and symptom belong together: the second half goes missing on the first pass, and when it is missing
   the boost is where it hides.
   AND AN EVENT IS NOT A CONSEQUENCE (Main, 1 Jan 18:04, from the lane's own closing line): "I wrote an event
   into every one, but 'adds information' is a reader's judgment and my instruments only see words. If the read
   finds bridges still costing a paragraph, the likely reason will be that I gave a card an event it does not
   need rather than a consequence it earns." An event that does not follow from the card is as bad as a
   restatement, and only a reader can tell them apart. The test is not "is there a new fact" but "does this card
   produce this fact".
8. **The bridge is a synthesis, not a concatenation** (Main, 1 Jan 17:42). The bridge is the one place in the
   card that speaks about the reader's PAST rather than their present, and it must be a sentence nobody else in
   the card has said - what the years have been like, in the past tense, in a voice the traits do not use. If a
   bridge can be assembled by joining the card's opening traits, it is not a bridge, it is a second list. This is
   not a style note: on en_m06 the bridge-against-traits row is the LARGEST single class in the file, 123 of 131
   problems, 75 in her column and 48 in his, almost all at dN/bridge against dN/traits[N]. The blind reader
   reached the same place from the other side without knowing the row existed: the bridge decided nothing in any
   of the 36 cards, because it is assembled from the card's own opening traits and can only restate.
9. **A different scene, not different words** (Main, 1 Jan 17:44, from four cards of en_m42). The first pass at
   every one of those cards wrote hers as a near-parallel of his and the cut caught it at 0.6 to 0.9 every time.
   What fixed it was not swapping synonyms but giving her a different place to stand: his page is folded in his
   hand at the back of the room, hers goes on the back of an envelope and stays on the desk; his leaving the
   group is a scene somebody never forgave, hers is being at the door while they talk about how it felt. So read
   the copy row as what it is - THE CUT MEASURES WHETHER THE TWO COLUMNS ARE THE SAME SCENE, and it is right to.
   Two columns in the same scene with different words is the fault; two columns in different scenes carrying the
   same act is the target. It is not a wording measure we keep because we have nothing better.
10. **The "she says X" decans are where the time goes.** When the act is a sentence rather than a
   move, the verb is fixed by the act and only what is said and to whom can move. Write those from
   the sheet entry twice before measuring once.

## The checks, before you measure

- **`tools/qa_cut.py` is the only tool.** Do not write your own copy of the cut. Run
  `python3 tools/qa_cut.py app/content/<file>.json`. If it prints
  `(NONE - the cut cannot tokenise this file)`, your cut is broken, not the file.
- **Containment at 0.60, blocking.** Opening test at four tokens, blocking; three tokens reported.
- **Her cells against her own eleven traits at 0.60, blocking.**
- **Within-decan duplicates, zero.**
- **Every cell against the sheet entry, not against the neighbouring column.** Copy-paste between
  columns has put the wrong text in the wrong cell three times in one night.
- **The gate's bar is the ratchet, not zero.** A changed register is refused if it is WORSE than the
  record it inherited on containment or on the opening test, or if any cell is new or worse. Zero is
  the target; the ratchet is what refuses you. A register can ship with cells still over and should,
  as long as it came down. Do not hold a rebuilt register back because the number is not zero, and do
  not read the ratchet as permission to stop early.
- **After any voice pass, re-run the cut.** A voice fix and a vocabulary fix are the same cells:
  making him active pulls him toward her wording.
- **The pronoun question, which is not a check.** When you see hers, herself or her own in her column, ask **who
  else in this sentence it could be**. If there is somebody - a sister, a mother, a bride, a colleague - it is
  prose about a real second person and it is fine. If there is nobody else in the sentence, the only woman is the
  reader, and the pronoun is the sheet's third person left behind when the act line became the card's first line:
  the sentence is still his. Three worked cases, all en_m06, none of which had a second woman anywhere in the
  sentence: "You say who may use what is hers, once, and you do not explain the decision"; "You name a mood as not
  hers before you answer the question about her own"; "You hold the history of the people around her and you never
  put it down."
  A possessive pronoun in a register full of sisters, mothers and brides is not evidence of anything on its own -
  three cells surfaced by the pattern in en_m14, en_m23 and en_m25 dissolved on reading, because each had a second
  woman in it. The question resolves both sets in one reading; the pattern cannot.
- **Pronouns in her column, the row.** `python3 tools/qa_pronoun.py <file>` scans the FEMALE column for she, her, hers,
  herself, he, him, his, himself. A pronoun there is the fingerprint of a column converted from his rather than
  written, and it is the one instance of the fault that needs no threshold. It REPORTS and does not block: across
  the 48 English registers it fires 4,052 times and almost all of them are a third person in the scene ("her
  brother", "the new assistant ... her second morning"), so read the hits and judge them. The name field is
  excluded, and so is the IMAGE field: the image is written about a woman in the third person by design, and in
  en_m06 the image accounts for 27 of 29 hits in the whole female column. With name and image exempt, en_m06 reads 0
  and so does the shipped file.
- **The pronoun check does not transfer to Arabic or Egyptian.** The pronoun is inside the verb and the ending is
  already feminine, so the string match finds nothing whether the column was written or converted. A zero there is
  not a pass. The Arabic equivalent is the reader's test: the two columns side by side, asking whether the
  difference is grammatical or real.
- **The back-translation test, for a pair the dice has already passed.** Translate HIS cell back into English and
  HER cell back into English, and ask whether you get two different sentences or one sentence twice. In Arabic this
  is the only copy test that works, because the pronoun lives inside the verb and the ending is already feminine so
  the dice sees tokens move when nothing moved. In English, paraphrase each into a neutral sentence and compare.
  About one cell per decan comes back as one sentence twice, and those are the cells to rewrite. Same family as the
  mirror: the dice measures tokens, and the reader asks whether the two sentences do the same thing.
- **The repetition test is not "is this phrase repeated" but "is the repetition carrying meaning"**
  (Main, 1 Jan 17:50). "This week," and "Before the month ends" opening a boost STAY, because a remedy needs a
  fixed frame so the reader recognises it as an instruction rather than another description of themselves; the
  frame is doing work and stripping it would make thirty-three boosts read as statements. "You will be" opening
  thirty-six challenges GOES, and so does "You would rather be" opening a trait in twenty-three decans, because
  those carry nothing. A lane that cannot tell the two apart will either leave a tic in or strip a signpost out.
  The same test decides a lift: a shared opening shape is the chals-template fault even when the acts differ,
  because the reader hears the shape before they hear the act.
- **The cut cannot see a mirror.** "Being called slow does not trouble you; being called easy would"
  against "you would rather be thought slow than be thought easy" scores under 0.60 and passes. Read
  the two columns side by side and decide for yourself; no detector is built and none should be.
- **His column has two shape faults, and they are opposite symptoms of one disease.** The first is the
  share of his trait lines that carry no second person and do not open on a verb (cap 20%): "The bench has
  been busy for years and nobody has been invited to look." That column is describing a man, not addressing
  him. The second, found on en_m06 at 18 cells and all in his column, is PASSIVE WITH THE READER AS THE
  AGENT: "People get introduced by you", "The bill is settled by you in silence", "Cheer has been performed
  by you", "A larger stake is taken by you". Nothing is addressed to him in the first; nothing is done by him
  in the second, and the most active decans end up sounding like things that happen to him through somebody
  else's doing. Both are the same disease, his column becoming a description of a man rather than an address
  to one, and both are template faults in the sense the chals template is: one construction carried across
  many cards. Check both after any voice pass, because a voice fix is where the passive gets in - the writer
  reaches for "is settled by you" to keep him from sounding like he is boasting.

## The certifying read

A register is not done because the cut says zero. A person reads it against the decan anchors and
signs it with a name and a date. The screen is `tools/qa_decannear.py` - not a flag on qa_cut.py,
which prints the copy cut and nothing else. The screen decides who gets read; it never decides
whether a register passes.

You do not need to perform an anchor read to start: 93 registers are already marked FAILED on the
anchor read that condemned them, and a rebuild is certified by its own read at the end, not by the
read that killed the old file. A register can be certified and dirty, or
uncertified and clean - m45 is clean on both copy tests and fails the decan anchors, which is the
case that proves the pair of facts must always be shown together.

**Certified on copy only is not good, and may not be described as good** (Main, 1 Jan 17:32). Twenty-one
registers carry the word certified from before the decan row existed, on the copy measures alone; they are
marked `copy only - decan not tested` in `tools/decan_certification.json` and the gate prints them apart from
the registers certified on a decan read. Copy-only does not block a prose change, because blocking would freeze
a live register at prose that still contains the faults we already know about, and a gate that prevents a fix
because the register has not yet had a different test applied is a gate that protects the fault. What copy-only
means is that nobody has looked. The number of registers actually good is the number that has passed a decan
read, and the target at the end of the thirty cycles is not "certified" but "certified on a decan read".
A register that has been through a full rebuild is never re-marked copy-only: if it fails the decan read it
fails, and it goes back to the lane rather than back to its old status.

## Two floors that look identical and mean opposite things

Every one of a register's boosts opening "Before the month ends," is CORRECT - it is the remedy frame, the signpost
that tells a reader this is an instruction for this week rather than another description of themselves, and stripping
it would make every boost read as a statement. The boosts row therefore measures from the first word AFTER the frame:
frame plus thirty-six different acts is right, frame plus the same construction thirty-six times is the fault.

Every one of a register's challenges opening "You will be" is a FAULT - that phrase carries nothing, it is the book
clearing its throat. The chals floor is absolute and does not look past the opener.

The test that separates them is the one in the checks: is the repetition carrying meaning? A signpost does; a tic does
not. A lane that cannot tell them apart will either leave a tic in or strip a signpost out.

## The essence: the act in her voice, and the second half is a consequence

The essence arrives from the traits and must not quote them - but the rule that fixed the quoting produced a second
fault one level down: the essence took its SECOND HALF from a trait, paraphrased as a cost. Four of six male essences
in en_m42 read that way on 1 Jan (d6, d24, d30, d34), each ending on the trait that describes her doing the thing
rather than on anything that happens because she did it.

THE STANDARD IS d19: "The paper leaves your keeping and goes to the person it was always theirs. After that you are no
longer the only place it exists, and the quiet that follows is the point." The second half is a consequence in the
world - the quiet afterwards - and no trait states it.

So: the essence carries the act, and its second half is what HAPPENS because of the act. A trait paraphrased as a cost
is the same fault as the trait quoted, one level quieter, and a reader meets it before anything else on the card.

**A REMEDY MAY TAKE ITS SCENE FROM THE COLUMN; IT MAY NOT TAKE ONLY HALF OF THE CARD'S ACT.** Decan 06's female
boost first said only "say one opinion out loud in the room where you formed it" - the saying, never the asking -
while his cell performed both halves. The scene may differ between the columns; which half of the act the remedy
performs may not.

**THE OBJECT TEST IS SCORE OR PRICE.** When a cell carries a number, ask whether it is a score or a price. Decan
10's object is the scoreboard; decan 01's is a written figure, the price she has decided on. A board with the week's
numbers on it, on the wall behind her, is 10's. The moment the number reads as a price it is 01's again in a new
envelope.

## Where a borrowed act and a borrowed object hide

Neither has a measure and neither will get one. Both have a PLACE, and the place is what to read first.

**A BORROWED ACT HIDES IN A REMEDY.** Decan 06's third boost in 1990 hands back a small fact it has been keeping -
decan 19's act, in 06's own words. It happens because a remedy is written last and written fast: the writer holds the
card as a list of things she does, and the neighbour's act looks like a good way to lower one of them. So read the
REMEDY CELLS first - the boosts and the step - ahead of the traits and the challenges.

**A BORROWED OBJECT HIDES AT THE END OF A BRIDGE.** Decan 10's bridge in 1990 ends "The envelope with the number on
it is still in your bag" - the event and the consequence are 10's and the last noun is 01's. A bridge is allowed to
introduce new things, and the final clause is where a writer reaches for a concrete noun to close on. So read the
LAST SENTENCE of every bridge for whose object it is, separately from whether the bridge added an event.

## The sheet collision check

The sheet is what thirty registers are written from, so a collision in it is a collision in all thirty - and it is
invisible in any single card, because it only appears when a reader moves from one card to the next, which is what
a reader does. Two were found on 1 Jan: decans 09 and 15 both carried a "finish one open thing" remedy, and decans
05 and 28 carried the same remedy in two wordings ("she says what she wants before she says what is fair" against
"she says whose side she is on before she says what is fair").

`python3 tools/qa_sheetcollide.py` prints acts against acts, qualities against qualities, remedies against remedies,
objects and traps, as pairs with scores. RUN IT AFTER EVERY AMENDMENT.

WHEN TWO ENTRIES COLLIDE, THE ONE WHOSE TRAP NAMES THE OTHER IS THE ONE THAT MOVES. A trap is the sheet saying "this
card drifts into that one"; a remedy that also matches that card is the drift already happening. Fixing the other
one would be fixing the card that is not drifting.

WHEN TWO ACTS COLLIDE ON A PHRASE, ASK WHETHER THE PHRASE IS LOAD-BEARING FOR BOTH. If it is, differentiate the
KIND of thing it names rather than deleting it from one: deleting leaves that card thinner and the pair no further
apart, because the remaining card still has the phrase and now the other has nothing. Decans 11 and 13 both ended
"and can say what was wrong with it" - the account is what makes 11 a decan rather than a temperament, and the
diagnosis is what sends 13's work back - so 11 now says what it was COSTING her to stay, and 13 keeps what was wrong
with the thing. Only delete when the phrase is decoration on one side.

A shared QUALITY is allowed - only the act may not be shared. A shared quality is reported and left alone; a shared
act, or a remedy that performs another decan's act, is a fault.

## The tenth lesson: the instrument does not fail here, the brief does

A gate pass and a clean read together still do not mean the file is right, because THE READER ANSWERS WHAT YOU ASK
AND ONLY WHAT YOU ASK. Four reads were asked "can you name the decan" and all four said yes. The fifth was asked
that plus "does any card perform another decan's act" and found two - decan 25's third boost producing the minutes
at the moment a promise is denied, which is decan 02's act in the Auditor's vocabulary, and decan 20's bridge
receiving and keeping a stranger's thing, which is 06's and 31's. So the questions ARE the instrument: a brief that
does not ask for a fault will not find it, however careful the reader. Every read asks, by name, about the decan
map, the borrowed act, and whether each closing paragraph adds or restates.

**THE READ BRIEF HAS A BUDGET.** A reader that dies on its output limit produces no read at all, which costs a
whole cycle: one line per card capped at ten words, then four short answers, is a brief that comes back.

## Two more instrument lessons, and the one that has no measure at all

NINTH: A PATTERN'S COVERAGE IS A CLAIM ABOUT THE LANGUAGE, AND IT IS ALWAYS NARROWER THAN THE CLAIM THE LANE
THINKS IT IS MAKING. The lane's passive row matched "given up by you" only when the participle ended in -ed or
-en, so it caught "explained by you" and missed every irregular - given, taken, kept, made, allowed, said - and
eight cells sat in his traits through two reports of zero. The pattern now covers any auxiliary plus up to two
words plus "by you", and it runs on the whole file rather than on the cells just touched. THE TEST IS TO RUN THE
ROW ON A FILE YOU KNOW IS BAD. The stock-phrase row written the same evening fired 22,745 times on "you know what
the" and "write down what you" and had to be demoted to a report - a rule is not learned until it catches you.

EIGHTH, AND THE ONLY ONE THAT ENDS IN "THERE IS NO MEASURE FOR THIS": THE BORROWED ACT IS A READER'S QUESTION AND
IT STAYS IN EVERY READ. On en_m06 decan 28 carried decan 09's act in three cells and not one word was copied from
09 - "You moved first at a table where everybody was waiting to see who would" scores 0.08 against 09's act,
because the card's own vocabulary is the vehicle and the act is what the card DOES. No lexical instrument can see
it, and the sheet does not help either: 28's entry names 27, 29, 30 and 05 and never 09. So every blind read asks,
by name, whether any card performs an act that belongs to another decan. `qa_sheetact.py` reports which other
decan a card's cells drift toward - useful as a map of a card losing its own subject matter, and its silence
proves nothing.

## The direction of a containment measure hides inside a helper function

Seventh instrument failure of 1 Jan, and the same species as the other six. The lane's essence-against-traits
measure computed the share of the ESSENCE's words that reappear in the trait; the gate computes the share of the
TRAIT's words that reappear in the essence. The trait is the copy - that is the ruling - so its zero was an
inversion, and run the right way round it found the gate's three cells and two more. The symmetric dice before it
divided by the union and rewarded the fault. Both were correct arithmetic on the wrong question. When a
containment measure disagrees with the gate, check which way round it is asking before checking the data.

## The cross-decan row, and why it asks the question it asks

Every other dice in this tree compares his column against hers inside one decan, and every duplicate check
compares one slot against another slot inside one card. NONE OF THEM CROSSES CARDS, so a block of text lifted from
one decan to another leaves every instrument silent: the lifted text is not a copy of anything it is measured
against. That is how en_m06 shipped a decan 11 carrying six of decan 33's seven challenges while the register read
zero over containment.

`tools/qa_crossdecan.py` asks each cell WHICH OTHER DECAN IT LOOKS MOST LIKE, and flags a decan named by three or
more of another card's cells at a mean of 0.50 or above. Do not replace that question with a higher threshold. A
copied block's cells do not merely resemble each other - each of them names the same third decan better than it
names anything else, and that property is what a threshold cannot see. The 11/33 block reads 0.82 in his column
(one pair at 1.00) and 0.52 in hers, and its sixth pair reads 0.31, under every cut we own: a threshold would have
found five of six and the silence would have read as a pass. The noisiest false block in the same file reads 0.49,
which is why the line is 0.50.

**A lane's own instrument is a rehearsal; the gate is the exam.** On the repaired en_m06 the lane reported
essence-against-traits at zero and the gate found three, all real (d28 0.73, d26 0.65, d23 0.63). When a lane
reports zero on a row, the gate's number is the number, and the lane reconciles its measure against the gate's on
those cells before it runs its own rows again. Same lesson as the lane that measured with qa_copydice and told
itself it was clean: the instrument that flatters you is the one to distrust.

## The blind test, and the sixth thing to strip

The discrimination test is the one a writer cannot run on their own work: cover the name, read the card, name
which of the 36 decans it is, wrong no more than once in 36. A second reader does it, never the writer, and the
key stays on the coordinator's side.

**THE BLIND TEST RUNS AGAINST A STRIPPED SHEET, NOT THE SHEET.** Before sending anything to the reader, delete the
summary table and the opposites table in full and run `python3 tools/qa_blindcheck.py <stripped file>`: it exits 0
only when no decan name or number sits beside an act outside that decan's own entry. It is a script and not a
procedure on purpose - the file it has to catch is the one where the entries were stripped and a table at the back
was forgotten, and a grep for decan names passes that file. Keep the entries and keep every cross-reference inside
them - the opposite, the two either side, the trap - because those are the apparatus the test is supposed to run
on: they tell a reader what a card is NOT, which is the discrimination. It is the one-page lookup that has to go.

This is not a hypothetical. On 1 January a coordinator stripped the objects from the entries, sent the sheet, and
got 36 of 36 back - a perfect score on a void test, because the summary table at the back still carried one row per
decan with the number, the name, the quality, the act and the object. A reader holding that does not have to know
what a card is about; they find the row whose act looks most like the card. The reader spotted the leak and said so
before the coordinator did.

The general shape, and it has cost this project more than any single measure: **a file that has to be blind is blind
only when you have looked at the whole of it, not at the part you edited.** Strip one channel and the others stay
open. Check the stripped artifact, not your edit of it.

## What the blind read found, and the two things to watch

The first blind read (en_m06, 36 of 36 against an independent reader) found the failure the next thirty cycles are
most likely to repeat: **the act's second half goes missing.** Three cards carried it only in a boost - decan 05's
"she says where she stands" and decan 07's "she says how long the stay is for" sat in the boost rather than in the
act, and decan 10 gave the need to be watched but never the taking of the last seat. The act is one act with two
halves - what she does and what it costs or settles - and the second half is the one that gets dropped.

And: **the bridge is not where the act lives.** In all thirty-six cards the bridge decided nothing, because it is
assembled from the card's own opening traits and can only restate them.

## Shipping

**THE SHIP CONDITION (Main, 1 Jan 18:13), and nothing else blocks:**

- a gate pass on sha X, AND
- a read on the SAME sha X that returns 36 of 36 with NO BORROWED ACT.

REPORTED, NOT BLOCKING - quality notes for the next register, not reasons to hold this one: bridge ADDS/RESTATES
counts, stock-phrase repeats, shared frames with no content words, cross-card bridge shape pairs.

BLOCKING: a card that names the wrong decan, a borrowed act, a copied sentence across decans, a template, a
pronoun defect, a passive, or a count a lane reports at zero and the gate finds.

A register that is ninety-nine per cent right and honestly documented beats a register that is never finished.

**THE DRIFT RULE.** The sheet will keep improving, and every live register will drift from it. If drift had to be
repaired by reopening certified files, the sheet could never improve without invalidating everything, and the book
would be either frozen or permanently unfinished. So a live register is held to the sheet it was CERTIFIED AGAINST;
drift is logged with the cell and the reason; and it is corrected on that year's next pass. CERTIFIED FILES ARE
OPENED FOR FAULTS, NOT FOR SPEC IMPROVEMENTS.

One handover per cycle: all three registers, one message, three served digests in the report. The
gate refuses an uncertified register and refuses any register worse than its baseline on containment
or on the opening test. Every report line says **improved, not clean**, unless the register is
certified - that is a reporting rule and not a field in the gate, so write it yourself.

## Reporting

- Give the **cell delta and the register delta separately** and say which one means something. On a
  36-decan file, moving the register by five cells while one card goes from 5 over to 0 is the card
  that matters, and a report that says only "205 to 200" looks like a win it did not earn.
- **Quote every count with the commit it was measured at.** Every number here is a snapshot of a
  tree, and the tree moves under other lanes.
- **Report your own errors before someone else finds them.** Every lane that did this tonight is the
  reason the numbers can be trusted.

## What not to do

- Do not push. You produce, you hand over, Main routes it through the deploy lane. If you have no
  credentials, that is the design and not a fault to work around.
- Do not write your own copy of a measure.
- Do not paraphrase the other column and call it a second writing.
- Do not invent a vehicle by translating the English one.
- Do not fix a register you were not given.
