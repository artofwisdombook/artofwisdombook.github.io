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
| section skeletons | 4-word runs shared by more than 8 decans, `traits`/`chals`/`boosts` only | en, ar, arz | blocks cycles not in `complete.json`; live years reported |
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
| imperative debt | `tools/imperative_baseline.json` | en, ar, arz | reports; blocks above the count |
| TARGET | nine-per-frame rule, first three words | en, ar, arz | reports only, never blocks |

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
