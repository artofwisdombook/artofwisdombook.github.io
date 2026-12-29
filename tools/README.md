# tools/

The gates and helpers behind `app/content`. Run them from the repo root.

    python3 tools/build.py              # the gate that matters: everything below, plus shape
    python3 tools/build.py --version aow-app-vNNN   # same, and set app/sw.js
    python3 tools/build.py --save-base  # re-derive tools/skel_baseline.json (only on purpose)

`build.py` exits non-zero on any problem and prints "build stopped: <reason>".
Nothing ships unless it prints "build ok".

**What "build ok" means, exactly: nothing regressed.** It does not mean the year is
clean, or that its frames are within the nine target, or that anyone has read it. The
build prints two separate verdicts and they must not be read as one:

    GATE: pass   - no regressions against skel_baseline.json, no structural problems
    TARGET: 286 sections over nine (worst 36x '...' in en_m15 life.pressure.f), by slot ...

A year can pass the gate while every one of its slots is stamped. Report a year as
clean only from the TARGET line and a reading, never from "build ok".

## What the site is right now

    version           aow-app-v423
    content manifest  sha256 a7f8af8c83f300f23ddaa3e62c5c346ed64d0b312c3b15dcc67a1efaecdbd1c5
                      (app/content/complete.json; the served copy has the same hash)
    gate baseline     taken at v422, 2026-12-27 05:16, from the tree after four
                      recoveries/rewrites and two de-stamps: 756 sections measured,
                      349 at nine or above, 120 at twenty or above, 33 at the full 36.
                      English per-file maximum ranges 19-36; arz median top 26 with five
                      files at 36; ar median top 18 with six at 36.

Every file in `app/content` is byte-identical to what
https://artofwisdombook.github.io/app/content/ serves. If a clone's
`complete.json` hash differs from the line above, that clone is not the site.

## The scripts

| file | what it checks |
| --- | --- |
| `build.py` | the whole gate: structure, shape, section skeletons, join/punctuation, plus the per-build shape print. Writes `out/content`, sets the sw version on request. |
| `common.py` | shared paths, language and cycle lists, block/label helpers, `decan_lines`. |
| `qa_skel.py` | section skeletons: for each section, the longest run of N words shared by the most decans, per column. Cap is 8 decans on a 4-word run (shipped years are reported, not gated). `skel_baseline.json` holds each file's 3-word maximum per section per column; a build refuses when a count rises above its baseline. |
| `qa_join.py` | words run together, lines starting lower-case, lines with no closing punctuation. |
| `qa_partial.py` | gate a year file while it is still being written: line rules plus DUP checks across decans and genders. |
| `qa_dups.py` | duplicate lines inside a year. |
| `qa_dupword.py` | doubled words in any language. |
| `qa_rep.py` | repetition between date combinations. |
| `qa_len.py` | sentence and word counts per line. |
| `qa_en.py` | English reading rules for one cycle file. |
| `qa_read.py` | line rules on a corpus file. |
| `qa_dates.py` | `dates.json` integrity and coverage. |
| `qa_dates_read.py` | readability and gender rules on the exact-date readings. |
| `qa_merge.py` | the cycle pair file. |
| `qa_pair.py` | the pair table (`content/rel.json`). |
| `rules.py` | the line-level style rules the gates share. |
| `review.py` | prints one reading the way a person reads it, with word counts. |
| `qa_passive.py` | measurement, not a gate: passive load and reader-addressing in the English f column (1,008 slots per year). |
| `qa_shape.py` | measurement, not a gate: per year, per column, how many lines never address the reader and how many carry a section label anywhere but the start. |

`skel_baseline.json` is a ratchet, not a snapshot: it is only rewritten when
someone runs `--save-base`, so a repair cannot quietly become the new reference.
When the reference is deliberately re-derived, say so in the commit. `--save-base`
saves even when the build has problems, prints them, and says so - a reference you
cannot record at the moment it matters is not a reference.

Two numbers are separate from the baseline and are not raised by it:
`qa_skel.MAX_SHARED` (8 decans sharing a 4-word run, enforced on new years) and
`build.py`'s `FRAME_TARGET` (9 decans on any one 3-word frame, the work target,
printed per file on every build).

## Known gaps

- `qa_shape`'s no-address measure is English only. Arabic carries the person on the
  verb and the suffix, so a regex cannot count it honestly.
- The 4-word skeleton cap is reported for shipped years but does not block them.

## The cycle seam: cycles 37 to 42 are read by two different generations

`cycleIndex(y) = ((y - 4) mod 60 + 60) mod 60` (app/index.html). Inside the served range
1961-2026 every year has its own cycle file except the six in the middle of the wrap-around:

    1961 -> 37    and 2021 -> 37      same file: app/content/*_m37.json
    1962 -> 38        2022 -> 38
    1963 -> 39        2023 -> 39
    1964 -> 40        2024 -> 40
    1965 -> 41        2025 -> 41
    1966 -> 42        2026 -> 42

A fault in any of those six arrives twice, and the second arrival is at the people most
likely to test this book: someone born in the sixties and someone born in the twenties read
the same page. Read those six years with that in mind, and do not treat a year as done on the
strength of one of its two audiences.

Cycle 0 is safe in this respect: 1984 is cycle 0, 1983 is 59 and 1985 is 1, so no neighbour
inherits a fault from 1984, and 1924, the other year that maps to 0, is outside the range.

Leap years do not move the decans: `windowDays` is measured on 2024 on purpose, so a
29 February birth lands in window 2 and computes like any other day. `content/dates.json` has
no 29-2 entry, so a 29 February birthday falls back to the year reading, which is correct.

## 1982, cycle 58: the four faults and the pass that caught each

Kept because the same four will be in the years behind it. 1982 was rebuilt in four passes.

1. **First pass, 14 of 20 on the read, and not shippable.** Decans 0 to 7 were a word-swap
   block: three or four genuinely different cells of twenty-four, and those almost all in the
   life cells. "You answer at any hour" against "You take the phone at any hour." The overlap
   mean looked good because the words did change. **Read whole decans, not samples, when a
   file is in doubt.**
2. **Second pass, the block rebuilt as her own scenes.** The acts differ now and every counter
   passes. The read cannot see what came next.
3. **Third pass, the reason.** Her column had gone concrete and domestic while his stayed
   abstract and vocational: she was awake at three because of the washing, he because the work
   is quieter. Same split with better manners. **The standard is purpose, not location**: a line
   is hers when what she is doing is for something she wants, and somebody else's when it is for
   a need somebody else has. Both happen in a kitchen. Decan 4 is the model.
4. **Fourth pass, purpose in decans 0, 1, 3 and 7.** Twelve cells. Live as v535.

Two measures came out of it and both are in tools/: `qa_youopen.py` (addressed lines, all 756
detail lines, both columns, flag any gap of 20 points) and `qa_domestic.py` (where the scenes
happen, a location proxy only, not the standard).

## act>=0.6 (29 Dec)

For each of the 108 life cells, the token overlap between the last sentence of his cell and the last
sentence of hers. That last sentence is the act. This column counts how many pairs say the same move
in different words, which no distance measure can see, because the words are different and only the
act is the same. 1991 v3 sat at 0.21 whole-cell overlap and still read 10 of 20 for exactly this
reason. It prints with the dated-cell count and the cross-year count in tools/qa_years.py.
