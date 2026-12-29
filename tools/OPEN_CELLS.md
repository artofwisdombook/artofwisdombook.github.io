# Open cells

Single cells and small debts a reader found and did not bounce the year for. Each line is
one cell (or one narrow fix) waiting for the next pass that touches its year. Strike it out
when it lands. Nothing here blocks a deploy on its own.

| year (cycle) | file | cell | what is wrong | source |
|---|---|---|---|---|
| 1986 (c2) | en_m02 | d31 chals[4] HIS | was "The holding keeps things whole.", now "It will be said again next Sunday." - the "it" has no referent and the essence claim is gone | reader, v538, 29 Dec 10:00. Main: leave it, it goes in the next pass that touches 1986 |
| 1977 (c53) | en_m53 | d11 chals[4] HIS | "It will be said once by you and taken wrong." - reader as agent of a passive; 13 of the 15 were converted to the ownership shape and this one was not | reader, v549, 29 Dec 11:54 |
| 1977 (c53) | en_m53 | d30 chals[4] HIS | "A wrong reading will be handed over by you with confidence." - same shape as above | reader, v549, 29 Dec 11:54 |
| 1977 (c53) | en_m53 | d5 traits[1] HER | "What is told to you stays told to you." - the same preposition twice in one line | reader, v550, 29 Dec 12:03 |
| 1977 (c53) | en_m53 | d13 traits[0] HER | "The three of them have settled it before Renate opens the book on you." is d13 chals[0] with the preposition added - the same sentence in two cards of one decan | reader, v550, 29 Dec 12:03 |
| 1985 (c1) | en_m01 | d24 life.pressure | her two observations are in the wrong order - the only one of the 108 out of order | reader, v537, 29 Dec 09:36 |

## The year/age rule

Main, 29 Dec 10:02: no invented years, dates or ages in a reading. A year is a false memory -
the reader did not live it, and for a later birth year the same line is simply wrong. Keep the
object, drop the date. `python3 tools/qa_years.py [en_mXX ...]` flags every cell that names a
four-digit year or an age; it exits 1 on a hit, so a reader bounces on it. Clock times
("at nine", "at twenty to", "at three in the morning") are not dates and are not flagged.
