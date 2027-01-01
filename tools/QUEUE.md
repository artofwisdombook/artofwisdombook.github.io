# The queue, 1 January - what a reader has now

**Nothing is skipped. The reading is whole.** Every decan renders every leaf: traits, chals, boosts,
life, step, bridge. A cell that is carried debt is still a cell a reader reads - the queue is about
what is on the served site, not about what a lane holds in its tree.

## The headline: the strict cut, on served, every leaf type

Measured on `app/content/<lang>_<register>.json` as served at v693, strict cut (every token of two
letters or more, no stripping, flag 0.60). `s` counts cells that are the identical string.

| register | en | ar | arz | identical bridge |
| --- | --- | --- | --- | --- |
| m06 | en 127/936 s1 w1.00 | ar 194/936 s0 w0.88 | arz 152/936 s0 w0.88 | 1/36 |
| m12 | en 86/936 s0 w0.92 | ar 365/936 s0 w0.93 | arz 376/936 s0 w0.94 | 0/36 |
| m14 | en 68/936 s0 w0.93 | ar 606/936 s2 w1.00 | arz 567/936 s0 w0.93 | 0/36 |
| m20 | en 24/936 s0 w0.83 | ar 7/936 s0 w0.72 | arz 8/936 s0 w0.72 | 0/36 |
| m22 | en 0/936 s0 w0.48 | ar 667/936 s0 w0.95 | arz 620/936 s1 w0.94 | 0/36 |
| m40 | en 28/936 s0 w0.73 | ar 5/936 s0 w0.64 | arz 3/936 s0 w0.70 | 0/36 |
| m49 | en 600/936 s36 w1.00 | ar 891/936 s223 w1.00 | arz 867/936 s269 w1.00 | 36/36 |
| m50 | en 457/936 s36 w1.00 | ar 532/936 s41 w1.00 | arz 520/936 s78 w1.00 | 36/36 |
| m53 | en 67/936 s37 w1.00 | ar 333/936 s0 w1.00 | arz 443/936 s0 w0.88 | 36/36 |
| m57 | en 316/936 s36 w1.00 | ar 510/936 s7 w1.00 | arz 504/936 s22 w1.00 | 36/36 |

Shipped tonight: 10 registers (m06, m12, m14, m20, m22, m40, m49, m50, m53, m57). Still at the old shape: 20 of 48 registers with a file.

## The finding under the headline: the bridge is verbatim his in 20 registers

In English the closing statement, hers and his, is the SAME STRING in all 36 decans of these registers:

    en_m49 bridge f: There is something in you nobody has seen. You do not talk about it. You give from it when somebody needs.
    en_m49 bridge m: There is something in you nobody has seen. You do not talk about it. You give from it when somebody needs.

Identical-string counts, English bridge: m00 36/36, m01 36/36, m02 36/36, m03 36/36, m04 36/36, m18 17/36, m46 36/36, m47 36/36, m48 36/36, m49 36/36, m50 36/36, m51 36/36, m52 36/36, m53 36/36, m54 31/36, m55 36/36, m56 36/36, m57 36/36, m58 36/36, m59 36/36.
Not a copy measure reading high - the same text. The bridge is the last thing a reader reads.
Registers with a distinct bridge in both columns (m05-m45) are the ones through the shape pass.

## Held

- **m19** - act rule not settled (life cell may end on the act or the named omission)
- **m27** - six gate problems, with the lane

## Carried debt

Baselines are sha-keyed: carried debt passes at its recorded value and is printed, never re-recorded as a
new maximum. `tools/qa_wholedup.py` carries 345; the other baselines print old/new/carried/fixed per run.

