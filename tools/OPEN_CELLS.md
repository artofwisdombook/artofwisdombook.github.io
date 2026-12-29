# Open cells

Single cells and small debts a reader found and did not bounce the year for. Each line is
one cell (or one narrow fix) waiting for the next pass that touches its year. Strike it out
when it lands. Nothing here blocks a deploy on its own.

| year (cycle) | file | cell | what is wrong | source |
|---|---|---|---|---|
| 1986 (c2) | en_m02 | d31 chals[4] HIS | was "The holding keeps things whole.", now "It will be said again next Sunday." - the "it" has no referent and the essence claim is gone | reader, v538, 29 Dec 10:00. Main: leave it, it goes in the next pass that touches 1986 |
| 1985 (c1) | en_m01 | d24 life.pressure | her two observations are in the wrong order - the only one of the 108 out of order | reader, v537, 29 Dec 09:36 |
| 1991 (c7) | en_m07 | d19 chals[4] HER | "A letter was left with you in 1983 and nobody has come for it." - an invented year, live now. Fix inside the traits pass, or on the challenge sweep that follows it | reader, qa_years.py, 29 Dec 10:03 |
| 2003 (c19) | en_m19 | d35 chals[1] both columns | "You lift the way you lifted at twenty." / "You lift the way you did at twenty." - an invented age, live | reader, qa_years.py, 29 Dec 10:03 |

## The year/age rule

Main, 29 Dec 10:02: no invented years, dates or ages in a reading. A year is a false memory -
the reader did not live it, and for a later birth year the same line is simply wrong. Keep the
object, drop the date. `python3 tools/qa_years.py [en_mXX ...]` flags every cell that names a
four-digit year or an age; it exits 1 on a hit, so a reader bounces on it. Clock times
("at nine", "at twenty to", "at three in the morning") are not dates and are not flagged.
