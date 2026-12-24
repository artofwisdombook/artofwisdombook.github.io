# Defects found but deliberately not fixed (outside the work order)

Main's instruction 2026-12-23: fix these in one pass after 1998 English is done.

## 1. Date readings share sentences (breaks "two dates must never share a sentence")
87 shared sentences across pairs. Main confirmed the real ones to fix:
- "You fix the work instead of saying what is on your mind." - 1-5-2001 and 6-5-1997
- "You hear the tone before the word." - 1-2-1997 and 23-2-2003
- "النهاردة، احكي حاجة عن نفسك قبل ما حد يحكي." - 20-2-1991 and 23-2-2002
Largest pairs by count: 1-5-2001 & 6-5-1997 (28), 1-2-1997 & 18-3-2009 (23),
18-1-1999 & 18-1-2001 (10), 20-12-1973 & 21-12-1975 (6), 3-3-2004 & 4-3-2002 (4).

## 2. Repeated lines inside the finished 1998 Egyptian corpus
16 lines repeat across decans, and two lines are identical between the genders:
- decan 10: "الخطر إنك تجري في سباق مش سباقك"
- decan 31: "الناس بتحكيلك اللي مخبياه، ومش عارفين ليه"
Cross-decan repeats: 0&21, 3&4, 3&8, 4&8, 5&18, 10&15, 10&13, 13&20, 16&18, 18&23.

## 3. Language switch while a reading is on screen
Switching the app language (English / Arabic MSA / Arabic Egyptian) while a reading is displayed leaves the reading itself in the language it was generated in. Only the page around it (buttons, footer, "next") changes.
- Seen 24 Dec 2026 on 20 March 1996: switched English -> Egyptian on the reading page and the reading stayed English.
- Reloading the app after the switch, then entering the date again, serves the correct language. So the corpus and complete.json are fine; this is a UI/state question.
- May be by design (a saved reading keeps its language), but a reader will try it and report it as a bug. Main's fix order after 2000 MSA: (1) date-pair repeats above, (2) this, (3) cosmetic items.
