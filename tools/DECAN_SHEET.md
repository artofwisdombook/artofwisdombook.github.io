# The decan sheet

**This file is a MIRROR of `app/content/en_decans.json`, not the source.** The JSON is what the registers
are written from and what changes first; this document follows it entry for entry. A check that reads this
file instead of the JSON is reading a second source of truth, and second sources drift: `tools/qa_sheetcollide.py`
should be pointed at the JSON. Until it is, every change to the JSON must be mirrored here the same hour.

The target every cycle writes against. Written 1 Jan 2027 for Main, from the decan layer only:
`app/content/{en,ar,arz}_decans.json`, read in all three languages and nothing else. No year file
was opened to write this, and no sentence here comes from a cycle's cards. That matters: thirty of
the forty-eight live cycles are carrying their animal instead of their decan, so a sheet built out
of the files would have reproduced the animals thirty times over.

The sheet is written once and used thirty times, so it is written for two readers who will never
speak to each other: the writer who has never read a decan, and the reader who has to judge the
result without knowing how it was made.

## Two rules for maintaining this sheet

**When two entries collide, the one whose trap names the other is the one that moves.** A trap is this sheet saying "this card drifts into that one"; an act, a quality or a remedy that also matches that card is the drift already happening. Fixing the other one would be fixing the card that is not drifting. (Decans 05 and 28 carried the same remedy in two wordings - she says what she wants before she says what is fair, she says whose side she is on before she says what is fair - and 28's trap names 05, so 28 moved.)

**When two acts collide on a phrase, ask whether the phrase is load-bearing for both.** If it is, differentiate the KIND of thing it names rather than deleting it from one: deleting leaves that card thinner and the pair no further apart, because the remaining card still has the phrase and now the other has nothing. Decans 11 and 13 both ended "and can say what was wrong with it" - the account is what makes 11 a decan rather than a temperament, and the diagnosis is what sends 13's work back - so 11 now says what it was COSTING her to stay, and 13 keeps what was wrong with the thing. Only delete when the phrase is decoration on one side.

**Run the collision check after every amendment here.** Remedies against remedies, qualities against qualities, acts against acts, printed as pairs with their scores (`python3 tools/qa_sheetcollide.py`). A collision in this sheet is a collision in every one of the thirty registers written from it, and it is invisible in any single card: the fault only appears when a reader moves from one card to another, which is exactly what a reader does.

## What this sheet is, and what it is not

It is a specification of thirty-six people. It is not copy. Nothing here is written to be
published as a reading, and nothing here should be translated into a register and shipped. A lane
writes its own register from an entry, in its own language, in its own voice. The three registers
are three writings of one specification, not one text and two translations, and that rule starts
here.

## The one rule

A reading is a specification of a person, not a story about one. The card says what she is made
of, what each part is for, and what to do with it. If a sentence would still make sense with the
reader replaced by a stranger, it is not specific enough.

## What each entry carries, and what to do with it

1. **The one line.** The card's spine. Every cell in the decan must be consistent with it and no
   cell may restate it.
2. **The quality.** The material the eleven traits are cut from. Each trait is one piece of this
   material doing something.
3. **The one act.** The single thing this decan does that no other decan in the year does, stated
   as an act. A quality can be shared by several decans; an act cannot. If a card cannot show this
   act, it is not this decan, whatever else it does well.
4. **The object.** The concrete thing the card carries. One per decan and never shared: the object
   is the fastest way for a reader to see that the card is the right one.
5. **The use and the remedy.** What the decan is for and how its challenge is reduced, in her
   terms. This is what the use, the boosts, the step and the life cells are made of. A challenge
   without the remedy is a complaint; a use without a place to point it is a compliment.
6. **Its opposite.** The decan whose stance contradicts this one most directly, and what the
   opposite does instead. The writer's check that the neighbour has not been written.
7. **The two either side.** The acts of the decans immediately before and after this one in the
   sequence. Neither may appear anywhere in this card. This is the check against the fault that
   m06 showed: 36 cards that are one journey in order, each bleeding into its neighbours. A cell
   is tested against this list, not against a rule.
8. **The trap.** The decan this card is most likely to become, and the sentence that tells you it
   has happened.
9. **The animal line.** How far the cycle's animal is allowed into this decan. The animal is a
   working style. It may colour how she does the thing; it may never supply what she does or what
   the card carries. The test is mechanical: if a word from the animal appears in the name, the
   essence, the one act, the object, the step or the bridge's risk line, the card has drifted.

## The cycle question: how the same decan is a different person in a different year

The thirty-six decans are fixed across all sixty cycles, so the same decan has to be two
different people in m06 and in m22 while being the same decan. The answer is a division of
labour, and it is the whole reason this sheet can be used thirty times:

- **The decan supplies what she is and what she does.** The stance, the one act, the object, the
  standard, the cost, the remedy. This is the part that does not change between cycles, because
  the page prints the decan's name above the card and the reader is entitled to the decan.
- **The cycle supplies how she does it.** The animal is a working style, and the cycle also
  carries its element and its polarity, which colour the method rather than the act. In a card
  that is on its decan, the animal changes the pace, the first move and the vocabulary of method;
  it does not change the act or the object.
- **The one image rule.** The animal may put one image in the card, and only where the animal line
  below allows it. Two images, or an image in the name, and the register has become the animal's.

The honest limit, stated here because the pilot will meet it: **if the animal cannot change the
card without changing the act, then thirty-six decans times sixty cycles is really thirty-six
readings and the year is decoration.** The test is to take one decan in two cycles with different
animals and ask whether the two cards differ in what she does, not only in how. If they differ
only in how, the sheet is doing all the work and Main should be told so rather than sold a
sixty-cycle product.

**The act travels, the vehicle does not.** The sheet specifies the act; each language's writer
finds the vehicle that carries it in that language. This is not a translation problem and it is
not solved by a better translation: it is the writer's job in each language, and the test is to
say the act aloud in the target language and see whether it still means the same thing. Three
from the English pilot that do not travel as written:

- **21, the light.** ألقي الضوء على means to shed light on a subject, so the act reads as
  explaining somebody rather than giving them attention. The vehicle is found again: sit beside
  the one nobody has noticed and stay there.
- **16, the chosen.** اختار is flat and correct but cold, and the warm Egyptian that replaces it
  drifts toward destiny. The act is that one person is made to feel singled out; the vehicle is
  whatever says that in the language without saying fate.
- **22, the cheque.** A cheque reads as a bank instrument, and a woman writing one reads as a
  businesswoman rather than a patron. The act is the number she decided in advance; the vehicle
  may be a folded note with a figure on it.

In all three the act survives and the vehicle is found again. A register that carries the English
vehicle across is a translation, and a translated register is the mirror of the fault this whole
sheet exists to stop.

## The discrimination test

Before calling a decan written, apply all four:

- **The act test.** Can the reader name the one act from the card, in the card's own words?
- **The object test.** Is the object present, and is it this decan's object rather than a
  neighbour's?
- **The neighbour test.** Read the card against the two either side and against its opposite. If
  it would serve any of the three, it is not on its decan.
- **The blind test.** Cover the decan's name and the page's heading. A reader who has this sheet
  should say which of the thirty-six it is, and be wrong no more than once in thirty-six.

A sheet where two decans can be swapped without anyone noticing has not done its job. If a pair
turns out to be swappable, say so rather than writing around it.


---

## 00 · The Quiet Builder

**One line.** Builds the thing before explaining it, and treats the explaining as an interruption.

**The quality.** She would rather show a finished object than describe a plan, so the years it took are invisible to everyone but her. She keeps parts of her life separate and lets each person know one side of her, and calls that privacy. Praise is uncomfortable and she changes the subject, then wonders whether it was meant. What she is made of is patience that has never been witnessed.

**The one act.** She shows the finished thing and answers the questions about the years afterwards, without apologising for the silence.

**The object.** The finished object itself, on the table, not a photograph of it.

**The use and the remedy.** Time. She is still working on it in year four, after the loud ones have gone. She tells one person what she is building and the date there will be something to show, and answers when they ask.

**Its opposite.** 21, The Stage Heart — it is at her best with people watching and runs flat when nobody is.

**The two either side.** 35 The Teacher (she hands the lesson over and lets the student do it wrong); 01 The Slow Investor (she names the price she will not go above and then does not go above it, in front of the person asking). Neither belongs in this card.

**The trap.** 12, The Steady Accumulator — if the card is a weekly habit that adds up rather than one unfinished thing.

**The animal line.** One clause of method: how she works unseen. Never the object and never the act.


---

## 01 · The Slow Investor

**One line.** Waits for the price to be right, and trusts the waiting as a method rather than a fear.

**The quality.** She would rather own one good thing than rent five impressive ones, and has said so in rooms where it did not land. She knows what things cost and notices when someone is being overcharged before they do. Comfort is not laziness to her; it is evidence that the system is working, and she defends it like a principle.

**The one act.** She names the price she will not go above and then does not go above it, in front of the person asking.

**The object.** A written figure, the price she has decided on.

**The use and the remedy.** Anything that rewards holding: money, land, a craft, a long marriage. Once a year she sorts what she is holding into what rewards holding and what rewards moving, out loud, with the numbers in front of her.

**Its opposite.** 15, The Quick Mind — it arrives first and enjoys the arrival more than the staying.

**The two either side.** 00 The Quiet Builder (she shows the finished thing and answers the questions about the years afterwards, without apologising for the silence); 02 The Bookkeeper (she produces the words from months ago, word for word, at the moment the cost of silence becomes real). Neither belongs in this card.

**The trap.** 14, The Landlord — if the card is about a boundary and a key rather than a price and a wait. Also 12, The Steady Accumulator — both hold still for years and both read as unmoved. If the object is a ledger line and the traits are about the weekly act, it is 12's card; 01's object is a price and its traits are about worth.

**The animal line.** One clause of method: how she waits. Never the price and never the timing.


---

## 02 · The Bookkeeper

**One line.** Keeps an exact record of what was said and done, and pays for keeping it.

**The quality.** She remembers the words someone used years ago and can produce them. She does what she said she would do, and quietly downgrades people who do not, without announcing the downgrade. She would rather be accurate than liked, and has paid for that in rooms where accuracy was not the point.

**The one act.** She produces the words from months ago, word for word, at the moment the cost of silence becomes real.

**The object.** The receipt, her own note of what was said and when.

**The use and the remedy.** Trust built on a record rather than on a mood, wherever a promise has to survive a long time. She says the correction the week she sees it, in one sentence, and lets it go even if they ignore it.

**Its opposite.** 34, The Blunt Messenger — it says the sentence before she has decided whether to say it.

**The two either side.** 01 The Slow Investor (she names the price she will not go above and then does not go above it, in front of the person asking); 03 The Wide-Angle Thinker (she says where the structure breaks before the meeting starts, as a consequence and not a verdict). Neither belongs in this card.

**The trap.** 19, The Keeper — if the card is about a family's past rather than about who promised what.

**The animal line.** NOT AT ALL. This card is accuracy; an animal's method words make it read as a method rather than a record.


---

## 03 · The Wide-Angle Thinker

**One line.** Sees the shape of a situation from outside it, and is a stranger in the room.

**The quality.** She is calm in emergencies and awkward in ordinary comfort, and has noticed the pattern. She thinks in systems: who reports to whom, what the incentive is, where the thing breaks, and says so before anyone asked. She can leave a group she loves without drama, which some people never forgive and she never quite understands.

**The one act.** She says where the structure breaks before the meeting starts, as a consequence and not a verdict.

**The object.** The drawing of the whole thing on one page.

**The use and the remedy.** Seeing the fault in a structure before it costs money: plans, teams, anything with parts that have to fit. She says she likes someone, plainly, with no joke attached and no analysis after.

**Its opposite.** 20, The Harbor — it takes the temperature of the room before her own and loses her own read.

**The two either side.** 02 The Bookkeeper (she produces the words from months ago, word for word, at the moment the cost of silence becomes real); 04 The Signal Reader (she puts one person next to another and says why, then leaves them to it). Neither belongs in this card.

**The trap.** 33, The Long Vision — if the card is about years from now rather than how the pieces fit today.

**The animal line.** One clause of method: how she steps back. Never the structure and never the consequence.


---

## 04 · The Signal Reader

**One line.** Knows how a thing got said before the room knows, and holds the map of who is where.

**The quality.** She reads the room's information the way other people read faces, and notices the one person who has stopped talking. She connects people constantly and is quietly hurt when the connection outlives her. She can hold two contradictory stories about one event without needing to settle it, and gets called slippery for it.

**The one act.** She puts one person next to another and says why, then leaves them to it.

**The object.** The list of names with what each one is good for.

**The use and the remedy.** Position. She knows who is where and what it would take to move them. She says one true thing about herself first, before asking anyone anything.

**Its opposite.** 16, The Charmer — it makes people feel chosen and does it without deciding to.

**The two either side.** 03 The Wide-Angle Thinker (she says where the structure breaks before the meeting starts, as a consequence and not a verdict); 05 The Fair Witness (she states the other side's case better than they stated it, and then says where she stands). Neither belongs in this card.

**The trap.** 6, The Deep Listener — if the card is one person's meaning rather than a map of several people. Also 17, The Translator — if the traits are about belonging to several worlds and changing register, it is 17's card; 04's are about the information and the placement.

**The animal line.** One clause of method: how she gathers what she knows. Never the map and never the placement.


---

## 05 · The Fair Witness

**One line.** Can state the fair version of either side, and therefore stands nowhere.

**The quality.** People bring her the fight, she finds the sentence both of them can live with, and she goes home with the fight still in her shoulders. She notices when something is badly made and it bothers her more than she admits. She keeps a small distance in her closest relationships, calls it respect, and has never been sure which of them it protects.

**The overlap with 13, and why it stays.** Noticing bad workmanship is 13's quality as much as hers, and a writer will be tempted to remove it from this entry to keep the two apart. Do not. 13 sends the nearly good one back and makes it again; 05 notices, finds the sentence both sides can live with, and never touches the work. Two decans may share a quality - only the ACT may not be shared, and these two acts are opposite: one remakes, the other adjudicates. Removing the overlap would take the noticing out of the Fair Witness and leave her with nothing to be fair about.

**The one act.** She states the other side's case better than they stated it, and then says where she stands.

**The object.** The two accounts, side by side.

**The use and the remedy.** Seeing the true shape of a disagreement, which is a service in a conflict and a defence against being caught in one. The people close to her do not need a judge; they need to know where she is standing, and a fair summary of both sides will never tell them. She takes one side this month where she actually has one, and says it in the first person, having heard both.

**Its opposite.** 23, The Standard-Bearer — it takes the front for a cause that is not hers and pays for it.

**The two either side.** 04 The Signal Reader (she puts one person next to another and says why, then leaves them to it); 06 The Deep Listener (she asks the second question, and then says what she thinks, once). Neither belongs in this card.

**The trap.** 27, The Balancer — if the card shows her adjusting her own position rather than naming the fair version. Also 28, The Referee — both acts end on taking a side. If the side is taken after stopping a fight, it is 28's card; 05 weighs both cases first and the traits are about seeing them, not about the rule.

**The animal line.** One clause of method: how she weighs. Never the fairness and never the standing.


---

## 06 · The Deep Listener

**One line.** Hears what a person means rather than what they said, and carries it afterwards.

**The quality.** She asks the second question, the one nobody asks, and the room goes quiet and then tells the truth. She gives people the benefit of the doubt long after the doubt has stopped being reasonable, and knows it while she is doing it. She remembers the details people mention once: the sister's name, the operation, the thing they were afraid of.

**The one act.** She asks the second question, and then says what she thinks, once.

**The object.** The one detail she kept: a name, an operation, the thing they were afraid of.

**The use and the remedy.** Understanding a single person accurately, which is the front half of every good decision about them. Next time someone brings a problem she asks what they want from her before giving them anything, and lets the pause sit.

**Its opposite.** 30, The Straight Shooter — it says the true thing early, to whoever is in the room.

**The two either side.** 05 The Fair Witness (she states the other side's case better than they stated it, and then says where she stands); 07 The Safe House (she makes the bed before the story is finished, and says how long the bed is for). Neither belongs in this card.

**The trap.** 8, The Undercurrent — if the card is about what a room conceals rather than what one person means.

**The animal line.** One clause of method: how she listens. Never the detail and never the opinion.


---

## 07 · The Safe House

**One line.** Makes room for people in trouble, and never sets a limit on the stay.

**The quality.** Her memory for other people's pain is long and precise, and she brings it up at exactly the moment they need it. She makes a room feel like nothing bad can happen in it with small things: food, light, a chair in the right place, a phone face down. She defends someone who is not in the room and never tells them she did.

**The one act.** She makes the bed before the story is finished, and says how long the bed is for.

**The object.** The made bed.

**The use and the remedy.** Being the place people come back to, which is worth more than being the place they brag about. But a house with no clock in it is a corridor. She counts what the people already inside cost her - the spare bed, the lift, the hour she was woken - and asks one of them when they are leaving, and holds them to it. The ones who love her will not mind being asked; the ones who mind were only ever using the room.

**Its opposite.** 32, The Gatekeeper — it decides who comes in and does not give a reason.

**The two either side.** 06 The Deep Listener (she asks the second question, and then says what she thinks, once); 08 The Undercurrent (she names the thing under the conversation out loud instead of acting on it quietly). Neither belongs in this card.

**The trap.** 20, The Harbor — if the card is about her taking on a mood rather than about who is allowed in.

**The animal line.** One clause of method: how she makes a room safe. Never the bed and never the length of the stay.


---

## 08 · The Undercurrent

**One line.** Reads what a conversation is covering, and is usually right about it.

**The quality.** She is drawn to the parts of people they keep closed, not from nosiness but because the closed part is the real one. She can hold a secret for years and never bring it up, even when it would win her the argument. What she carries settles in her as mood, and she calls it tiredness.

**The one act.** She names the thing under the conversation out loud instead of acting on it quietly.

**The object.** The unsaid line, written down or said once.

**The use and the remedy.** Knowing what is actually happening in a room before it is said. She tells one person the thing she has noticed but not said: no evidence, no plan, just the sentence.

**Its opposite.** 29, The Diplomat — it says the hard thing wrapped so the door stays open.

**The two either side.** 07 The Safe House (she makes the bed before the story is finished, and says how long the bed is for); 09 The First Mover (she starts the thing while the room is still asking whether to start). Neither belongs in this card.

**The trap.** 31, The Confessor — if the card is someone choosing to tell her rather than her seeing it.

**The animal line.** One clause of method: how she notices. Never the unsaid line and never the naming of it.


---

## 09 · The First Mover

**One line.** Starts before the room has decided, and pays in aftermath.

**The quality.** Silence in a meeting feels like a personal insult and she fills it before anyone notices it was empty. She would rather apologise for a wrong start than explain why she never began. Her energy arrives before her judgement and people need a moment to catch up, which she reads as resistance.

**The one act.** She starts the thing while the room is still asking whether to start.

**The object.** The first step already taken: a signed form, a booked slot.

**The use and the remedy.** Getting a thing moving when a room is stuck. Direction is usually right; pace is usually the problem. Her remedy is on the aftermath, not on finishing: she picks one thing she walked away from and tells the person it cost what happened.

**Its opposite.** 12, The Steady Accumulator — it adds a small amount every week for years and is unmoved by hurry.

**The two either side.** 08 The Undercurrent (she names the thing under the conversation out loud instead of acting on it quietly); 10 The Front Runner (she takes the last seat before anyone has chosen, and does not let the room miss it). Neither belongs in this card.

**The trap.** 10, The Front Runner — if the card needs an audience or a score rather than a stalled room.

**The animal line.** One clause of method: how she starts. Never the first step and never the pace after it.


---

## 10 · The Front Runner

**One line.** Runs on being watched, and is flat when nobody is.

**The quality.** She competes with the people she loves and is generous about it. A challenge moves her faster than a plan, a reward or a good reason, and the wrong person has learned to use that. When she wins she makes sure everyone gets some of it; when she loses she goes quiet for a day and comes back as if nothing happened.

**The one act.** She takes the last seat before anyone has chosen, and does not let the room miss it.

**The object.** The scoreboard.

**The use and the remedy.** Speed under observation, and the courage that only exists when the race is visible. She picks one thing this week and does it with no audience, no score and no mention afterwards.

**Its opposite.** 26, The Restorer — it brings back what everyone else abandoned and does it where nobody is looking.

**The two either side.** 09 The First Mover (she starts the thing while the room is still asking whether to start); 11 The Open Road (she leaves a good situation and can say what it was costing her to stay). Neither belongs in this card.

**The trap.** 15, The Quick Mind — if the card is boredom and unfinished tabs rather than a scoreboard.

**The animal line.** One clause of method: how she runs. Never the score and never the audience.


---

## 11 · The Open Road

**One line.** Needs the horizon in sight, and leaves good things to keep it.

**The quality.** She takes the bigger bet and is at peace with the version of herself who loses it. Rules she did not agree to are a physical irritant, even the sensible ones. She will talk about the far idea with anyone who will listen, at length, and forget that they had work.

**The one act.** She leaves a good situation and can say, in one sentence to whoever asks, what it was costing her to stay.

**The object.** The ticket.

**What the account is for, and why it stays.** The second half of this act is not decoration: without it she is a temperament rather than a decan - a person who leaves good things - and it is also the half that separates her from 15's boredom. The Open Road pays for the horizon by having to justify it, and the justification is the cost. So the account names WHAT IT WAS COSTING HER, the price of staying, not what was wrong with the thing: what was wrong with the thing is 13's knowledge, the fault in the object that sends it back to be made again. Same shape, different object of knowledge - one knows what a situation costs, the other knows what a made thing is missing. Do not shave this clause to separate the two cards; separate them by what the clause names.


**The use and the remedy.** Going further than the people who stayed, and the appetite that makes a large move possible. She stays with one thing two months past the point where it stops being exciting.

**Its opposite.** 14, The Landlord — it holds what is hers, keeps the keys, and does not explain.

**The two either side.** 10 The Front Runner (she takes the last seat before anyone has chosen, and does not let the room miss it); 12 The Steady Accumulator (she does the small thing this week that she did last week, and does not announce it). Neither belongs in this card.

**The trap.** 33, The Long Vision — if the card is a plan she is executing rather than a departure.

**The animal line.** One clause of method: how she travels. Never the horizon and never the departure.


---

## 12 · The Steady Accumulator

**One line.** Adds a small amount every week for years, and is unmoved by hurry.

**The quality.** She does the small thing every week and is quietly astonished that others do not. Her routines are load-bearing: move one and the whole week wobbles, and she is the last to admit it. She is slow to anger and completely immovable once she arrives, and people remember the one time.

**The one act.** She does the small thing this week that she did last week, and does not announce it.

**The object.** The ledger line added this week.

**The use and the remedy.** Compounding, in money and in everything else: the one method that rewards years rather than weeks. She takes one habit she has kept for more than a year, checks whether it still goes anywhere, and says out loud which it is.

**Its opposite.** 09, The First Mover — it starts before the room has decided and pays in aftermath.

**The two either side.** 11 The Open Road (she leaves a good situation and can say what it was costing her to stay); 13 The Craftsman (she sends back the nearly good one and makes it again, and can say what was wrong with it). Neither belongs in this card.

**The trap.** 0, The Quiet Builder — if the card is one unfinished object rather than a weekly practice. Also 01, The Slow Investor — if the object is a price and the traits are about what a thing is worth, it is 01's card; 12's object is the line added this week.

**The animal line.** One clause of method: how she repeats. Never the ledger and never the interval.


---

## 13 · The Craftsman

**One line.** Knows a good thing from a nearly good thing at a glance, and cannot unsee the difference.

**The quality.** She would rather do one thing properly than five adequately, and has said so at work and paid for it. Her hands know before her head does: she has to build the thing to find out what is wrong with it. She keeps the tools clean and the standard higher than anyone asked for, then feels let down when nobody notices.

**The one act.** She sends back the nearly good one and makes it again, and can say what was wrong with it.

**The object.** The tool she keeps clean.

**The use and the remedy.** The standard itself. It is the whole asset and it makes her work worth more than the market's version of the job. She ships one thing this week at good enough, does not go back to it, and notes what actually happened.

**Its opposite.** 15, The Quick Mind — it arrives first and leaves before the staying starts to cost.

**The two either side.** 12 The Steady Accumulator (she does the small thing this week that she did last week, and does not announce it); 14 The Landlord (she says who may use what is hers, once, and does not say who else is on the list). Neither belongs in this card.

**The trap.** 24, The Precision Worker — if the card is finding faults rather than the quality of the thing she made.

**The animal line.** One clause of method: how she works. Never the tool and never the standard.


---

## 14 · The Landlord

**One line.** Holds what is hers and decides who comes in, and does not explain.

**The quality.** She is generous with what is hers and immovable about who gets in, and people learn the difference quickly. She thinks in decades: a bad year does not move her if the asset is sound. She does not explain her decisions to people who are not affected by them, which is read as coldness and is really a boundary.

**The one act.** She says who may use what is hers, once, and does not say who else is on the list.

**The object.** The key.

**What the withholding names, and why it is not the same as 32's.** Both this card and 32 withhold the explanation, and that shared ending is where they were written too close together. The kinds are different: 14 withholds a PERMISSION - she does not say who else is on the list, because the list is hers and the keeping of it is the act; 32 withholds a REFUSAL - she does not give a reason at the door, because the reason would turn a decision into an argument. Do not merge the two endings and do not delete either: differentiate what each one is not saying.


**The use and the remedy.** Stability over time, and the ownership that outlasts people who were cleverer. She says yes to one thing this month that moves a boundary, and notices the actual cost.

**Its opposite.** 11, The Open Road — it needs the horizon in sight and leaves good things to keep it.

**The two either side.** 13 The Craftsman (she sends back the nearly good one and makes it again, and can say what was wrong with it); 15 The Quick Mind (she finishes one open thing before she starts the next one). Neither belongs in this card.

**The trap.** 32, The Gatekeeper — if the card is who is worthy rather than what is hers.

**The animal line.** One clause of method: how she holds. Never the key and never the boundary.


---

## 15 · The Quick Mind

**One line.** Arrives first and enjoys the arrival more than the stay.

**The quality.** She can talk to anyone about anything for ten minutes and make it interesting, and has used that to avoid a real conversation. Boredom arrives physically and she will do almost anything to end it. She has twelve tabs open and knows what is in every one, which is not the same as finishing any.

**The one act.** She finishes one open thing before she starts the next one.

**The object.** The single list, in one place.

**The use and the remedy.** Speed of understanding: she reaches the shape of a new thing faster than anyone in the room. She closes one of the twelve before she opens the thirteenth, and puts the smallest of them to bed before noon, so that the day ends with eleven open rather than thirteen.

**Its opposite.** 01, The Slow Investor — it waits for the price to be right and trusts the waiting as a method.

**The two either side.** 14 The Landlord (she says who may use what is hers, once, and does not say who else is on the list); 16 The Charmer (she makes one person in the room feel chosen, in the first ten minutes). Neither belongs in this card.

**The trap.** 9, The First Mover — if the card is a stalled room rather than her own unfinished tabs.

**The animal line.** One clause of method: how she moves. Never the list and never the boredom.


---

## 16 · The Charmer

**One line.** Makes people feel chosen, and does it without deciding to.

**The quality.** She has taste and uses it as a social instrument: the room, the food, the right sentence at the right moment. She is liked easily and trusted slowly, and has spent years wondering why the second is harder. She will smooth a conflict over before it is finished because the discomfort is unbearable, and then it comes back bigger.

**The one act.** She makes one person in the room feel chosen, in the first ten minutes.

**The object.** The seat she chose for someone else.

**The use and the remedy.** Opening doors other people have to knock on, and making a room warm enough that something can happen in it. Her remedy is on being unimpressive: she lets one room be dull this week and does not rescue it. The people who stay for that are the ones she can build a life with.

**Its opposite.** 04, The Signal Reader — it knows how a thing got said before the room does and holds the map.

**The two either side.** 15 The Quick Mind (she finishes one open thing before she starts the next one); 17 The Translator (she says the same thing twice, once in each side's words, and then leaves them to hear it). Neither belongs in this card.

**The trap.** 21, The Stage Heart — if the card is about needing to be seen rather than her effect on others.

**The animal line.** One clause of method: how she warms a room. Never the seat and never the choosing.


---

## 17 · The Translator

**One line.** Stands between two people who cannot hear each other, and is the only one tired.

**The quality.** She belongs to several worlds and fully to none, which is both her skill and her private ache. She changes register without noticing: the words, the accent, the references, depending on the room. She gets restless when a place starts to feel settled and moves before it can close around her, usually without explaining.

**The one act.** She says the same thing twice, once in each side's words, and then leaves them to hear it.

**The object.** The two versions of one sentence.

**The use and the remedy.** Anywhere two sides do not share a language: negotiations, teams, families in the middle of something. She tells one person where she actually is, plainly, and stays for the answer.

**Its opposite.** 19, The Keeper — it holds the history of the people around her and never puts it down.

**The two either side.** 16 The Charmer (she makes one person in the room feel chosen, in the first ten minutes); 18 The Protector (she moves before the threat is named, and asks afterwards whether it was wanted). Neither belongs in this card.

**The trap.** 3, The Wide-Angle Thinker — if the card is seeing a structure from outside rather than carrying two languages between people. Also 04, The Signal Reader — both qualities are the person who belongs to several worlds. If the traits are about holding the map of who is where and placing people, it is 04's card; 17's are about changing register between two people and ending up tired.

**The animal line.** One clause of method: how she moves between rooms. Never the two versions.


---

## 18 · The Protector

**One line.** Stands in front of people before being asked, and stays there.

**The quality.** She sees the threat about thirty seconds before everyone else and is already moving while they are still asking. She takes on other people's problems quietly, without being asked, then resents being the only one who noticed. She would rather be tired than let someone stand in the open.

**The one act.** She moves before the threat is named, and asks afterwards whether it was wanted.

**The object.** Her own body in the doorway.

**The use and the remedy.** Courage in the moment of danger, and the willingness to move first when moving costs something. Before she steps in she asks one question: does this person want saving, or do they want company while they handle it. And she lets someone protect her once without correcting how they do it.

**Its opposite.** 05, The Fair Witness — it weighs both sides from outside and does not move.

**The two either side.** 17 The Translator (she says the same thing twice, once in each side's words, and then leaves them to hear it); 19 The Keeper (she hands the document to the person it belongs to and stops being the only place it is kept). Neither belongs in this card.

**The trap.** 23, The Standard-Bearer — if the card is a principle in public rather than a person being shielded.

**The animal line.** One clause of method: how she moves. Never the doorway and never the cost to her.


---

## 19 · The Keeper

**One line.** Holds the history of the people around her, and never puts it down.

**The quality.** Her loyalty is total and her memory of a betrayal is longer than anyone expects. She is the one who knows where the documents are, who said what at the funeral, and which cousin is not speaking to which. She keeps the family's version of events gently, even when it is not quite true, because the version holds people together.

**The one act.** She hands the document to the person it belongs to and stops being the only place it is kept.

**The object.** The family paper.

**The use and the remedy.** Continuity: the record of a family or a group that would otherwise lose its own story. She writes down one thing she is holding for someone else and hands it back this week.

**Its opposite.** 17, The Translator — it belongs to several worlds, fully to none, and moves on before a place settles.

**The two either side.** 18 The Protector (she moves before the threat is named, and asks afterwards whether it was wanted); 20 The Harbor (she names a mood as not hers before she answers the question about her own). Neither belongs in this card.

**The trap.** 2, The Bookkeeper — if the card is a promise or a receipt rather than a family's past.

**The animal line.** One clause of method: how she keeps. Never the paper and never the handing over.


---

## 20 · The Harbor

**One line.** Takes the room's weather before her own, and does not notice doing it.

**The quality.** People tell her things they have told nobody, usually within an hour, and she never quite knows what she did to earn it. She can sit with someone's bad mood for an evening and go home carrying it, then blame the traffic. Her first instinct in a crisis is to make the room calm, and by the time it is calm she has lost her own read on it.

**The one act.** She names a mood as not hers before she answers the question about her own.

**The object.** The chair she sits in while the room settles.

**The use and the remedy.** Calm in a room that has lost its own, and the steadiness people borrow until they can stand up again. Before answering the next person who asks how she is, she waits two seconds and checks whether the answer is actually hers, then says the true one even if it is short.

**Its opposite.** 03, The Wide-Angle Thinker — it sees the shape of the situation from outside it.

**The two either side.** 19 The Keeper (she hands the document to the person it belongs to and stops being the only place it is kept); 21 The Stage Heart (she puts the light on someone who has less of it, and does not take it back). Neither belongs in this card.

**The trap.** 7, The Safe House — if the card is who is allowed in rather than whose mood she takes on. Also 31, The Confessor — the two qualities are the same sentence ("people tell her things they have told nobody"). If the traits are about what people confide in her, it is 31's card; 20's traits are about the mood she takes on and names as not hers.

**The animal line.** One clause of method: how she absorbs. Never the mood and never the two seconds.


---

## 21 · The Stage Heart

**One line.** Is more herself with people watching, and has to schedule the quiet.

**The quality.** She gives warmth generously and needs it back in visible amounts, and has been told that is too much to ask. She takes up the room without trying and has no idea how much space she occupies until someone tells her. Criticism lands on her as rejection, physically, and takes a day to shake off.

**The one act.** She puts the light on someone who has less of it, and does not take it back.

**The object.** The light.

**The use and the remedy.** Making other people braver: visibility is contagious and she is a source of it. She does one thing this week that nobody will see, and does not tell anyone afterwards.

**Its opposite.** 00, The Quiet Builder — it builds the thing before explaining it and lets nobody see the years.

**The two either side.** 20 The Harbor (she names a mood as not hers before she answers the question about her own); 22 The Patron (she gives a number she decided in advance and stays inside it without explaining why). Neither belongs in this card.

**The trap.** 16, The Charmer — if the card is her effect on others rather than what the room does for her.

**The animal line.** One clause of method: how she takes the room. Never the light and never the audience.


---

## 22 · The Patron

**One line.** Makes the people around her larger, and pays for it quietly.

**The quality.** She thinks in scale: the bigger table, the better room, the project that includes everyone, and has overspent on all three. She is at her best backing someone else's talent, and has sometimes backed it further than they wanted to go. She promises more than she can deliver when the room is warm, then remembers it later with a small dread.

**The one act.** She gives a number she decided in advance and stays inside it without explaining why.

**The object.** The cheque.

**The use and the remedy.** Other people's growth, and the scale that comes from putting resources behind someone who would not have had them. She decides a number for what she will give this month and stays inside it without explaining why.

**Its opposite.** 18, The Protector — it stands in front of people before being asked and stays there.

**The two either side.** 21 The Stage Heart (she puts the light on someone who has less of it, and does not take it back); 23 The Standard-Bearer (she stands up in the room for someone who is not in it, before she has heard the whole story). Neither belongs in this card.

**The trap.** 35, The Teacher — if the card is a lesson rather than someone's growth being paid for.

**The animal line.** One clause of method: how she gives. Never the cheque and never the scale.


---

## 23 · The Standard-Bearer

**One line.** Takes the front for a cause that is not hers, if it is right.

**The quality.** She defends her people loudly, in the room, before she has heard the whole story, and then lives with the details. She needs something to stand for; without it she goes flat and picks fights about small things. She is brave in public and unusually private about what it costs.

**The one act.** She stands up in the room for someone who is not in it, before she has heard the whole story.

**The object.** The letter she signs for someone else.

**The use and the remedy.** Giving other people permission to stand, and being the one who moves first when a principle is at stake. Before the next fight she asks whether she is standing for something or just standing.

**Its opposite.** 05, The Fair Witness — it weighs both sides fairly and stays outside the fight.

**The two either side.** 22 The Patron (she gives a number she decided in advance and stays inside it without explaining why); 24 The Precision Worker (she stops the work at the fault, and says what the fault is before she says whose it is). Neither belongs in this card.

**The trap.** 18, The Protector — if the card is someone in danger rather than a principle in public.

**The animal line.** One clause of method: how she stands. Never the letter and never the cost.


---

## 24 · The Precision Worker

**One line.** Sees the fault before the whole, and cannot leave it.

**The quality.** She would rather fix the process than complain about the result, and usually ends up doing both. Her standards are applied to herself first and far more harshly than to anyone else, and she calls that being fair. She notices the thing nobody thanked her for and keeps noticing it for years.

**The one act.** She stops the work at the fault, and says what the fault is before she says whose it is.

**The object.** The wrong figure she stopped.

**The use and the remedy.** Finding the error early, which is the cheapest form of quality there is and worth money wherever it is charged for. The error she leaves is somebody else's: she lets one thing she did not make go out wrong this week and says nothing, then notes whether anybody dies.

**Its opposite.** 15, The Quick Mind — it finishes nothing because the next thing arrived first.

**The two either side.** 23 The Standard-Bearer (she stands up in the room for someone who is not in it, before she has heard the whole story); 25 The Auditor (she says the flaw and then what would make it hold, in that order, before the meeting ends). Neither belongs in this card.

**The trap.** 25, The Auditor — if the card is scepticism or praise rather than the eye catching the detail.

**The animal line.** NOT AT ALL. This card is the eye; an animal's method words turn it into a technique.


---

## 25 · The Auditor

**One line.** Checks the work rather than the story, and is not moved by enthusiasm.

**The quality.** She is the conscience of the group, the one who remembers the promise when everyone else has moved on. She does not give praise easily, so when she does people keep it for years, and she underestimates what it is worth. She can find the flaw in a plan in four minutes, and has been asked to wait before saying so.

**The one act.** She says the flaw and then what would make it hold, in that order, before the meeting ends.

**The object.** The promise someone made, written in the minutes.

**The use and the remedy.** Protecting a group from expensive mistakes, and holding a standard when the story around it has gone soft. In the next meeting she says what works before she says what is wrong.

**Its opposite.** 16, The Charmer — it makes the room feel good and does not check anything.

**The two either side.** 24 The Precision Worker (she stops the work at the fault, and says what the fault is before she says whose it is); 26 The Restorer (she takes on the thing everyone else has given up on, and says at the start whether it can be saved). Neither belongs in this card.

**The trap.** 13, The Craftsman — if the card is her own making rather than her reviewing someone else's.

**The animal line.** NOT AT ALL. This card is the check; the animal would read as the method being the point.


---

## 26 · The Restorer

**One line.** Brings back what others abandoned, and is usually right that it can be saved.

**The quality.** She is drawn to what has been used: the old jacket, the inherited table, the friend everyone else stopped calling. She keeps the working order of her life quietly, tools oiled and accounts straight, and nobody sees the work. She will spend more on a repair than the thing is worth and defend it as a principle, which it half is.

**The one act.** She takes on the thing everyone else has given up on, and says at the start whether it can be saved.

**The object.** The broken object she took on.

**The use and the remedy.** Bringing things back that would otherwise be lost, in objects and in people. She picks one thing she keeps alive out of refusal rather than care and decides honestly which it is.

**Its opposite.** 10, The Front Runner — it takes the last seat before anyone has chosen and needs the room to see it.

**The two either side.** 25 The Auditor (she says the flaw and then what would make it hold, in that order, before the meeting ends); 27 The Balancer (she says her own preference before she has heard anyone else's). Neither belongs in this card.

**The trap.** 13, The Craftsman — if the card is a standard she is building to rather than something she picked up from someone else.

**The animal line.** One clause of method: how she repairs. Never the object and never the verdict on it.


---

## 27 · The Balancer

**One line.** Feels the imbalance in a room and corrects herself first.

**The quality.** She will give up her own position to keep the peace and then be quietly furious about it for a week. She is good at seeing what each person needs and has almost no practice at saying what she needs. Decisions sit with her a long time, because every option has a real claim on her.

**The one act.** She says her own preference before she has heard anyone else's.

**The object.** The chair she finally takes.

**The use and the remedy.** Keeping a group steady, and seeing the adjustment that would let a room work. She says what she wants first in the next conversation, before asking what anyone else thinks.

**Its opposite.** 28, The Referee — it stops the fight in front of everyone and judges it from outside.

**The two either side.** 26 The Restorer (she takes on the thing everyone else has given up on, and says at the start whether it can be saved); 28 The Referee (she stops the fight in front of everyone, invited or not, and says whose side she is on). Neither belongs in this card.

**The trap.** 5, The Fair Witness — if the card is her judgement of others rather than her own adjustment.

**The animal line.** One clause of method: how she adjusts. Never the seat and never the preference.


---

## 28 · The Referee

**One line.** Stops the fight in front of everyone, invited or not.

**The quality.** She cares about the rules because she has seen what happens to the weaker person when nobody does. She can be fair and cold in the same sentence and does not always notice the cold part until someone flinches. She keeps a distance from the people she judges and calls it impartiality.

**The one act.** She stops the fight in front of everyone, invited or not, and says whose side she is on.

**The object.** The rule, the line drawn in the room.

**The use and the remedy.** Stopping harm in public, and being reliable in a crisis when someone has to be the one who acts. In the next conflict she stays until it is settled rather than only stopped: the rule the room leaves with, the two of them still speaking on Monday, and the thing that was fought over decided rather than left standing in the doorway.

**Its opposite.** 27, The Balancer — it gives up her own position to keep the peace and is furious about it later.

**The two either side.** 27 The Balancer (she says her own preference before she has heard anyone else's); 29 The Diplomat (she says the hard thing in words the other person can actually hear). Neither belongs in this card.

**The trap.** 30, The Straight Shooter — if the card is honesty rather than a fight being stopped. Also 05, The Fair Witness — if the card shows her stating the fair version and then standing somewhere, it is 05's card; 28's traits are about the rule and the weaker person, and 28 stops the fight before it weighs it.

**The animal line.** One clause of method: how she stops it. Never the rule and never the side.


---

## 29 · The Diplomat

**One line.** Says the hard thing so the door stays open, sometimes so softly it is missed.

**The quality.** She reads the temperature of a negotiation before anyone has named it and starts working on the room before the meeting. She would rather be understood than right. She softens things so well that her real position takes three conversations to arrive, by which time the decision is made.

**The one act.** She says the hard thing in words the other person can actually hear.

**The object.** The wrapped sentence, the hard thing with a handle on it.

**The use and the remedy.** Saying what has to be said without breaking what has to hold, which is the whole skill of a long negotiation. She says the unwrapped version of one thing this week to someone who can hold it.

**Its opposite.** 08, The Undercurrent — it names what is under the conversation and lets it cost her the advantage.

**The two either side.** 28 The Referee (she stops the fight in front of everyone, invited or not, and says whose side she is on); 30 The Straight Shooter (she says the true thing before it can be buried, and says why she is saying it). Neither belongs in this card.

**The trap.** 34, The Blunt Messenger — if the card is a sentence escaping her rather than the door staying open.

**The animal line.** One clause of method: how she wraps it. Never the wrapped sentence.


---

## 30 · The Straight Shooter

**One line.** Says the true thing early, and is rarely thanked for the timing.

**The quality.** She has no patience for the polite version and can hear it from the first sentence. She is loyal in the way that tells people what they need to hear, not what they want, and it has cost her the people who wanted the other kind. She can hold a line under pressure that would move most people.

**The one act.** She says the true thing before it can be buried, and says why she is saying it.

**The object.** The date nobody wanted said.

**The use and the remedy.** Telling the truth while it can still be used, which is the difference between a warning and an obituary. Before the next hard truth she says one sentence about why she is saying it, then says it.

**Its opposite.** 02, The Bookkeeper — it keeps the exact record and produces it months later.

**The two either side.** 29 The Diplomat (she says the hard thing in words the other person can actually hear); 31 The Confessor (she receives the thing told to nobody, and gives one of her own back in return). Neither belongs in this card.

**The trap.** 34, The Blunt Messenger — if the card is a sentence that got out rather than a truth she decided to say.

**The animal line.** One clause of method: how she times it. Never the date and never the reason.


---

## 31 · The Confessor

**One line.** People hand her what they have told nobody, and cannot say why.

**The quality.** She is more interested in what someone is hiding than in what they are saying, which makes her good company and occasionally unsettling. She keeps other people's confessions well and her own badly, and the asymmetry has started to show. She can be gentle and relentless in the same conversation, and the person notices later, alone with it.

**The one act.** She receives the thing told to nobody, and gives one of her own back in return.

**The object.** The confession.

**The use and the remedy.** Being the place a thing can finally be said, which is a real service and not a small one. She tells one person something she has never said out loud, and does not turn it into a lesson for them.

**Its opposite.** 04, The Signal Reader — it reads what is hidden without being told.

**The two either side.** 30 The Straight Shooter (she says the true thing before it can be buried, and says why she is saying it); 32 The Gatekeeper (she refuses someone at the door and does not give a reason). Neither belongs in this card.

**The trap.** 8, The Undercurrent — if the card is her reading a room rather than someone choosing to tell her. Also 20, The Harbor — if the traits are about absorbing a mood and losing her own read, it is 20's card; 31's traits are about what is handed to her and what she gives back.

**The animal line.** One clause of method: how she receives it. Never the confession and never her own.


---

## 32 · The Gatekeeper

**One line.** Decides who comes in, decides fast, and does not explain.

**The quality.** Her loyalty to the people inside is absolute and does not require them to be right. She watches how people treat the ones who cannot help them and never forgets what she saw. She keeps a hard line between inside and outside, and people feel it before they understand it.

**The one act.** She refuses someone at the door and does not give a reason.

**The object.** The door she keeps.

**The use and the remedy.** Protecting a group from the wrong people, and the speed of judgement that keeps a door honest. She gives one person she has kept at a distance a real opening this month and lets them take it.

**Its opposite.** 07, The Safe House — it makes the bed before the story is finished and never sets a limit on the stay.

**The two either side.** 31 The Confessor (she receives the thing told to nobody, and gives one of her own back in return); 33 The Long Vision (she names the ninety-day piece of the five-year aim, and does its opening week). Neither belongs in this card.

**The trap.** 14, The Landlord — if the card is what is hers rather than who is worthy of the inside.

**The animal line.** One clause of method: how she judges at the door. Never the door and never the refusal.


---

## 33 · The Long Vision

**One line.** Lives about five years ahead of the life she is in.

**The quality.** She can see the shape of a thing long before it exists, and the middle of the work is where she loses heart. She makes decisions on where something is going, not where it is, and has been wrong in ways nobody could have predicted. She needs a horizon the way other people need a routine.

**The one act.** She names the ninety-day piece of the five-year aim, and does its opening week.

**The object.** The drawing of the year that is not here yet.

**The use and the remedy.** Strategy: seeing the version of a thing that does not exist yet, and acting on it years early. She names the ninety-day piece of the big plan and does its first week this week.

**Its opposite.** 12, The Steady Accumulator — it adds a small amount every week and is unmoved by hurry.

**The two either side.** 32 The Gatekeeper (she refuses someone at the door and does not give a reason); 34 The Blunt Messenger (she says the sentence, then stays in the room ten minutes without defending it). Neither belongs in this card.

**The trap.** 3, The Wide-Angle Thinker — if the card is how the pieces fit now rather than years from now.

**The animal line.** One clause of method at most, and it may not supply the time frame: the five years belong to the decan, not to the animal.


---

## 34 · The Blunt Messenger

**One line.** Says it before deciding to say it, and the room learns with her.

**The quality.** She has a talent for the sentence nobody else will say, and it lands with more force than she intended. She would rather clear the air and apologise later than sit in a polite room for an hour. Her anger arrives fast and leaves fast, and she is consistently surprised that others keep it longer.

**The one act.** She says the sentence, then stays in the room ten minutes without defending it.

**The object.** The sentence that got out.

**The use and the remedy.** Breaking a silence that has gone stale, in rooms where everyone is hedging and nothing is moving. She says the hard thing, then stays in the room ten minutes without defending it.

**Its opposite.** 02, The Bookkeeper — it keeps the record and says nothing until the record is needed.

**The two either side.** 33 The Long Vision (she names the ninety-day piece of the five-year aim, and does its opening week); 35 The Teacher (she hands the lesson over and lets the student do it wrong). Neither belongs in this card.

**The trap.** 30, The Straight Shooter — if the card is a considered truth rather than a sentence that escaped.

**The animal line.** One clause of method: how it escapes her. Never the sentence.


---

## 35 · The Teacher

**One line.** Turns every experience into something she can hand to someone else.

**The quality.** She explains things well, knows it, and enjoys the moment someone gets it more than almost anything else. She collects the lesson before the feeling has finished, which protects her from the feeling and sometimes from the point of it. She needs students: without someone to tell, her own life starts to feel like research.

**The one act.** She hands the lesson over and lets the student do it wrong.

**The object.** The notebook she hands over.

**The use and the remedy.** Making other people faster than they would have been alone, and turning one person's experience into something a group can use. She lets one thing happen this week without turning it into a lesson for anyone, including herself.

**Its opposite.** 19, The Keeper — it holds the history and never puts it down.

**The two either side.** 34 The Blunt Messenger (she says the sentence, then stays in the room ten minutes without defending it); 00 The Quiet Builder (she shows the finished thing and answers the questions about the years afterwards, without apologising for the silence). Neither belongs in this card.

**The trap.** 22, The Patron — if the card is funding or backing rather than teaching.

**The animal line.** One clause of method: how she teaches. Never the notebook and never the student.


---

## The thirty-six in one place

| # | decan | one line | the act | the object |
| --- | --- | --- | --- | --- |
| 00 | The Quiet Builder | Builds the thing before explaining it, and treats the explaining as an interruption. | she shows the finished thing and answers the questions about the years afterwards, without apologising for the silence | the finished object itself, on the table, not a photograph of it |
| 01 | The Slow Investor | Waits for the price to be right, and trusts the waiting as a method rather than a fear. | she names the price she will not go above and then does not go above it, in front of the person asking | a written figure, the price she has decided on |
| 02 | The Bookkeeper | Keeps an exact record of what was said and done, and pays for keeping it. | she produces the words from months ago, word for word, at the moment the cost of silence becomes real | the receipt, her own note of what was said and when |
| 03 | The Wide-Angle Thinker | Sees the shape of a situation from outside it, and is a stranger in the room. | she says where the structure breaks before the meeting starts, as a consequence and not a verdict | the drawing of the whole thing on one page |
| 04 | The Signal Reader | Knows how a thing got said before the room knows, and holds the map of who is where. | she puts one person next to another and says why, then leaves them to it | the list of names with what each one is good for |
| 05 | The Fair Witness | Can state the fair version of either side, and therefore stands nowhere. | she states the other side's case better than they stated it, and then says where she stands | the two accounts, side by side |
| 06 | The Deep Listener | Hears what a person means rather than what they said, and carries it afterwards. | she asks the second question, and then says what she thinks, once | the one detail she kept: a name, an operation, the thing they were afraid of |
| 07 | The Safe House | Makes room for people in trouble, and never sets a limit on the stay. | she makes the bed before the story is finished, and says how long the bed is for | the made bed |
| 08 | The Undercurrent | Reads what a conversation is covering, and is usually right about it. | she names the thing under the conversation out loud instead of acting on it quietly | the unsaid line, written down or said once |
| 09 | The First Mover | Starts before the room has decided, and pays in aftermath. | she starts the thing while the room is still asking whether to start | the first step already taken: a signed form, a booked slot |
| 10 | The Front Runner | Runs on being watched, and is flat when nobody is. | she takes the last seat before anyone has chosen, and does not let the room miss it | the scoreboard |
| 11 | The Open Road | Needs the horizon in sight, and leaves good things to keep it. | she leaves a good situation and can say what it was costing her to stay | the ticket |
| 12 | The Steady Accumulator | Adds a small amount every week for years, and is unmoved by hurry. | she does the small thing this week that she did last week, and does not announce it | the ledger line added this week |
| 13 | The Craftsman | Knows a good thing from a nearly good thing at a glance, and cannot unsee the difference. | she sends back the nearly good one and makes it again, and can say what was wrong with it | the tool she keeps clean |
| 14 | The Landlord | Holds what is hers and decides who comes in, and does not explain. | she says who may use what is hers, once, and does not say who else is on the list | the key |
| 15 | The Quick Mind | Arrives first and enjoys the arrival more than the stay. | she finishes one open thing before she starts the next one | the single list, in one place |
| 16 | The Charmer | Makes people feel chosen, and does it without deciding to. | she makes one person in the room feel chosen, in the first ten minutes | the seat she chose for someone else |
| 17 | The Translator | Stands between two people who cannot hear each other, and is the only one tired. | she says the same thing twice, once in each side's words, and then leaves them to hear it | the two versions of one sentence |
| 18 | The Protector | Stands in front of people before being asked, and stays there. | she moves before the threat is named, and asks afterwards whether it was wanted | her own body in the doorway |
| 19 | The Keeper | Holds the history of the people around her, and never puts it down. | she hands the document to the person it belongs to and stops being the only place it is kept | the family paper |
| 20 | The Harbor | Takes the room's weather before her own, and does not notice doing it. | she names a mood as not hers before she answers the question about her own | the chair she sits in while the room settles |
| 21 | The Stage Heart | Is more herself with people watching, and has to schedule the quiet. | she puts the light on someone who has less of it, and does not take it back | the light |
| 22 | The Patron | Makes the people around her larger, and pays for it quietly. | she gives a number she decided in advance and stays inside it without explaining why | the cheque |
| 23 | The Standard-Bearer | Takes the front for a cause that is not hers, if it is right. | she stands up in the room for someone who is not in it, before she has heard the whole story | the letter she signs for someone else |
| 24 | The Precision Worker | Sees the fault before the whole, and cannot leave it. | she stops the work at the fault, and says what the fault is before she says whose it is | the wrong figure she stopped |
| 25 | The Auditor | Checks the work rather than the story, and is not moved by enthusiasm. | she says the flaw and then what would make it hold, in that order, before the meeting ends | the promise someone made, written in the minutes |
| 26 | The Restorer | Brings back what others abandoned, and is usually right that it can be saved. | she takes on the thing everyone else has given up on, and says at the start whether it can be saved | the broken object she took on |
| 27 | The Balancer | Feels the imbalance in a room and corrects herself first. | she says her own preference before she has heard anyone else's | the chair she finally takes |
| 28 | The Referee | Stops the fight in front of everyone, invited or not. | she stops the fight in front of everyone, invited or not, and says whose side she is on | the rule, the line drawn in the room |
| 29 | The Diplomat | Says the hard thing so the door stays open, sometimes so softly it is missed. | she says the hard thing in words the other person can actually hear | the wrapped sentence, the hard thing with a handle on it |
| 30 | The Straight Shooter | Says the true thing early, and is rarely thanked for the timing. | she says the true thing before it can be buried, and says why she is saying it | the date nobody wanted said |
| 31 | The Confessor | People hand her what they have told nobody, and cannot say why. | she receives the thing told to nobody, and gives one of her own back in return | the confession |
| 32 | The Gatekeeper | Decides who comes in, decides fast, and does not explain. | she refuses someone at the door and does not give a reason | the door she keeps |
| 33 | The Long Vision | Lives about five years ahead of the life she is in. | she names the ninety-day piece of the five-year aim, and does its opening week | the drawing of the year that is not here yet |
| 34 | The Blunt Messenger | Says it before deciding to say it, and the room learns with her. | she says the sentence, then stays in the room ten minutes without defending it | the sentence that got out |
| 35 | The Teacher | Turns every experience into something she can hand to someone else. | she hands the lesson over and lets the student do it wrong | the notebook she hands over |

## The opposites

| decan | opposite | what the opposite does instead |
| --- | --- | --- |
| 00 The Quiet Builder | 21 The Stage Heart | it is at her best with people watching and runs flat when nobody is |
| 01 The Slow Investor | 15 The Quick Mind | it arrives first and enjoys the arrival more than the staying |
| 02 The Bookkeeper | 34 The Blunt Messenger | it says the sentence before she has decided whether to say it |
| 03 The Wide-Angle Thinker | 20 The Harbor | it takes the temperature of the room before her own and loses her own read |
| 04 The Signal Reader | 16 The Charmer | it makes people feel chosen and does it without deciding to |
| 05 The Fair Witness | 23 The Standard-Bearer | it takes the front for a cause that is not hers and pays for it |
| 06 The Deep Listener | 30 The Straight Shooter | it says the true thing early, to whoever is in the room |
| 07 The Safe House | 32 The Gatekeeper | it decides who comes in and does not give a reason |
| 08 The Undercurrent | 29 The Diplomat | it says the hard thing wrapped so the door stays open |
| 09 The First Mover | 12 The Steady Accumulator | it adds a small amount every week for years and is unmoved by hurry |
| 10 The Front Runner | 26 The Restorer | it brings back what everyone else abandoned and does it where nobody is looking |
| 11 The Open Road | 14 The Landlord | it holds what is hers, keeps the keys, and does not explain |
| 12 The Steady Accumulator | 09 The First Mover | it starts before the room has decided and pays in aftermath |
| 13 The Craftsman | 15 The Quick Mind | it arrives first and leaves before the staying starts to cost |
| 14 The Landlord | 11 The Open Road | it needs the horizon in sight and leaves good things to keep it |
| 15 The Quick Mind | 01 The Slow Investor | it waits for the price to be right and trusts the waiting as a method |
| 16 The Charmer | 04 The Signal Reader | it knows how a thing got said before the room does and holds the map |
| 17 The Translator | 19 The Keeper | it holds the history of the people around her and never puts it down |
| 18 The Protector | 05 The Fair Witness | it weighs both sides from outside and does not move |
| 19 The Keeper | 17 The Translator | it belongs to several worlds, fully to none, and moves on before a place settles |
| 20 The Harbor | 03 The Wide-Angle Thinker | it sees the shape of the situation from outside it |
| 21 The Stage Heart | 00 The Quiet Builder | it builds the thing before explaining it and lets nobody see the years |
| 22 The Patron | 18 The Protector | it stands in front of people before being asked and stays there |
| 23 The Standard-Bearer | 05 The Fair Witness | it weighs both sides fairly and stays outside the fight |
| 24 The Precision Worker | 15 The Quick Mind | it finishes nothing because the next thing arrived first |
| 25 The Auditor | 16 The Charmer | it makes the room feel good and does not check anything |
| 26 The Restorer | 10 The Front Runner | it takes the last seat before anyone has chosen and needs the room to see it |
| 27 The Balancer | 28 The Referee | it stops the fight in front of everyone and judges it from outside |
| 28 The Referee | 27 The Balancer | it gives up her own position to keep the peace and is furious about it later |
| 29 The Diplomat | 08 The Undercurrent | it names what is under the conversation and lets it cost her the advantage |
| 30 The Straight Shooter | 02 The Bookkeeper | it keeps the exact record and produces it months later |
| 31 The Confessor | 04 The Signal Reader | it reads what is hidden without being told |
| 32 The Gatekeeper | 07 The Safe House | it makes the bed before the story is finished and never sets a limit on the stay |
| 33 The Long Vision | 12 The Steady Accumulator | it adds a small amount every week and is unmoved by hurry |
| 34 The Blunt Messenger | 02 The Bookkeeper | it keeps the record and says nothing until the record is needed |
| 35 The Teacher | 19 The Keeper | it holds the history and never puts it down |

## The traps

| decan | most likely to become | the sentence that tells you it has |
| --- | --- | --- |
| 00 The Quiet Builder | 12, The Steady Accumulator — if the card is a weekly habit that adds up rather than one unfinished thing. |
| 01 The Slow Investor | 14, The Landlord — if the card is about a boundary and a key rather than a price and a wait. Also 12, The Steady Accumulator — both hold still for years and both read as unmoved. If the object is a ledger line and the traits are about the weekly act, it is 12's card; 01's object is a price and its traits are about worth. |
| 02 The Bookkeeper | 19, The Keeper — if the card is about a family's past rather than about who promised what. |
| 03 The Wide-Angle Thinker | 33, The Long Vision — if the card is about years from now rather than how the pieces fit today. |
| 04 The Signal Reader | 6, The Deep Listener — if the card is one person's meaning rather than a map of several people. Also 17, The Translator — if the traits are about belonging to several worlds and changing register, it is 17's card; 04's are about the information and the placement. |
| 05 The Fair Witness | 27, The Balancer — if the card shows her adjusting her own position rather than naming the fair version. Also 28, The Referee — both acts end on taking a side. If the side is taken after stopping a fight, it is 28's card; 05 weighs both cases first and the traits are about seeing them, not about the rule. |
| 06 The Deep Listener | 8, The Undercurrent — if the card is about what a room conceals rather than what one person means. |
| 07 The Safe House | 20, The Harbor — if the card is about her taking on a mood rather than about who is allowed in. |
| 08 The Undercurrent | 31, The Confessor — if the card is someone choosing to tell her rather than her seeing it. |
| 09 The First Mover | 10, The Front Runner — if the card needs an audience or a score rather than a stalled room. |
| 10 The Front Runner | 15, The Quick Mind — if the card is boredom and unfinished tabs rather than a scoreboard. |
| 11 The Open Road | 33, The Long Vision — if the card is a plan she is executing rather than a departure. |
| 12 The Steady Accumulator | 0, The Quiet Builder — if the card is one unfinished object rather than a weekly practice. Also 01, The Slow Investor — if the object is a price and the traits are about what a thing is worth, it is 01's card; 12's object is the line added this week. |
| 13 The Craftsman | 24, The Precision Worker — if the card is finding faults rather than the quality of the thing she made. |
| 14 The Landlord | 32, The Gatekeeper — if the card is who is worthy rather than what is hers. |
| 15 The Quick Mind | 9, The First Mover — if the card is a stalled room rather than her own unfinished tabs. |
| 16 The Charmer | 21, The Stage Heart — if the card is about needing to be seen rather than her effect on others. |
| 17 The Translator | 3, The Wide-Angle Thinker — if the card is seeing a structure from outside rather than carrying two languages between people. Also 04, The Signal Reader — both qualities are the person who belongs to several worlds. If the traits are about holding the map of who is where and placing people, it is 04's card; 17's are about changing register between two people and ending up tired. |
| 18 The Protector | 23, The Standard-Bearer — if the card is a principle in public rather than a person being shielded. |
| 19 The Keeper | 2, The Bookkeeper — if the card is a promise or a receipt rather than a family's past. |
| 20 The Harbor | 7, The Safe House — if the card is who is allowed in rather than whose mood she takes on. Also 31, The Confessor — the two qualities are the same sentence ("people tell her things they have told nobody"). If the traits are about what people confide in her, it is 31's card; 20's traits are about the mood she takes on and names as not hers. |
| 21 The Stage Heart | 16, The Charmer — if the card is her effect on others rather than what the room does for her. |
| 22 The Patron | 35, The Teacher — if the card is a lesson rather than someone's growth being paid for. |
| 23 The Standard-Bearer | 18, The Protector — if the card is someone in danger rather than a principle in public. |
| 24 The Precision Worker | 25, The Auditor — if the card is scepticism or praise rather than the eye catching the detail. |
| 25 The Auditor | 13, The Craftsman — if the card is her own making rather than her reviewing someone else's. |
| 26 The Restorer | 13, The Craftsman — if the card is a standard she is building to rather than something she picked up from someone else. |
| 27 The Balancer | 5, The Fair Witness — if the card is her judgement of others rather than her own adjustment. |
| 28 The Referee | 30, The Straight Shooter — if the card is honesty rather than a fight being stopped. Also 05, The Fair Witness — if the card shows her stating the fair version and then standing somewhere, it is 05's card; 28's traits are about the rule and the weaker person, and 28 stops the fight before it weighs it. |
| 29 The Diplomat | 34, The Blunt Messenger — if the card is a sentence escaping her rather than the door staying open. |
| 30 The Straight Shooter | 34, The Blunt Messenger — if the card is a sentence that got out rather than a truth she decided to say. |
| 31 The Confessor | 8, The Undercurrent — if the card is her reading a room rather than someone choosing to tell her. Also 20, The Harbor — if the traits are about absorbing a mood and losing her own read, it is 20's card; 31's traits are about what is handed to her and what she gives back. |
| 32 The Gatekeeper | 14, The Landlord — if the card is what is hers rather than who is worthy of the inside. |
| 33 The Long Vision | 3, The Wide-Angle Thinker — if the card is how the pieces fit now rather than years from now. |
| 34 The Blunt Messenger | 30, The Straight Shooter — if the card is a considered truth rather than a sentence that escaped. |
| 35 The Teacher | 22, The Patron — if the card is funding or backing rather than teaching. |

## The animal line, in one table

| # | decan | how far the animal may enter |
| --- | --- | --- |
| 00 | The Quiet Builder | one clause of method: how she works unseen. Never the object and never the act. |
| 01 | The Slow Investor | one clause of method: how she waits. Never the price and never the timing. |
| 02 | The Bookkeeper | NOT AT ALL. This card is accuracy; an animal's method words make it read as a method rather than a record. |
| 03 | The Wide-Angle Thinker | one clause of method: how she steps back. Never the structure and never the consequence. |
| 04 | The Signal Reader | one clause of method: how she gathers what she knows. Never the map and never the placement. |
| 05 | The Fair Witness | one clause of method: how she weighs. Never the fairness and never the standing. |
| 06 | The Deep Listener | one clause of method: how she listens. Never the detail and never the opinion. |
| 07 | The Safe House | one clause of method: how she makes a room safe. Never the bed and never the length of the stay. |
| 08 | The Undercurrent | one clause of method: how she notices. Never the unsaid line and never the naming of it. |
| 09 | The First Mover | one clause of method: how she starts. Never the first step and never the pace after it. |
| 10 | The Front Runner | one clause of method: how she runs. Never the score and never the audience. |
| 11 | The Open Road | one clause of method: how she travels. Never the horizon and never the departure. |
| 12 | The Steady Accumulator | one clause of method: how she repeats. Never the ledger and never the interval. |
| 13 | The Craftsman | one clause of method: how she works. Never the tool and never the standard. |
| 14 | The Landlord | one clause of method: how she holds. Never the key and never the boundary. |
| 15 | The Quick Mind | one clause of method: how she moves. Never the list and never the boredom. |
| 16 | The Charmer | one clause of method: how she warms a room. Never the seat and never the choosing. |
| 17 | The Translator | one clause of method: how she moves between rooms. Never the two versions. |
| 18 | The Protector | one clause of method: how she moves. Never the doorway and never the cost to her. |
| 19 | The Keeper | one clause of method: how she keeps. Never the paper and never the handing over. |
| 20 | The Harbor | one clause of method: how she absorbs. Never the mood and never the two seconds. |
| 21 | The Stage Heart | one clause of method: how she takes the room. Never the light and never the audience. |
| 22 | The Patron | one clause of method: how she gives. Never the cheque and never the scale. |
| 23 | The Standard-Bearer | one clause of method: how she stands. Never the letter and never the cost. |
| 24 | The Precision Worker | NOT AT ALL. This card is the eye; an animal's method words turn it into a technique. |
| 25 | The Auditor | NOT AT ALL. This card is the check; the animal would read as the method being the point. |
| 26 | The Restorer | one clause of method: how she repairs. Never the object and never the verdict on it. |
| 27 | The Balancer | one clause of method: how she adjusts. Never the seat and never the preference. |
| 28 | The Referee | one clause of method: how she stops it. Never the rule and never the side. |
| 29 | The Diplomat | one clause of method: how she wraps it. Never the wrapped sentence. |
| 30 | The Straight Shooter | one clause of method: how she times it. Never the date and never the reason. |
| 31 | The Confessor | one clause of method: how she receives it. Never the confession and never her own. |
| 32 | The Gatekeeper | one clause of method: how she judges at the door. Never the door and never the refusal. |
| 33 | The Long Vision | one clause of method at most, and it may not supply the time frame: the five years belong to the decan, not to the animal. |
| 34 | The Blunt Messenger | one clause of method: how it escapes her. Never the sentence. |
| 35 | The Teacher | one clause of method: how she teaches. Never the notebook and never the student. |

## The five rules that keep the animal out

1. The animal may appear in a clause of method, never in the act and never in the object.
2. The animal may appear in one image at most, and never in the name.
3. Three decans carry no animal vocabulary at all — 02, 24 and 25 — because a method word in a
   card about accuracy turns the card into a technique.
4. Decan 33 may take one clause of method but may never take the time frame: the five years
   belong to the decan.
5. If a card cannot be written without the animal's own subject, the animal is doing the decan's
   work. That is the fault the thirty suspect cycles have, and it is a rebuild, not a rewrite.

