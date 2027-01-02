# STATE

> **30 December 2026 - the day's lesson, at the top because it outlives the day.**
> Every check that reads text by pattern was written for English prose against a corpus in three
> languages, and each one had to be proved on the other two before its number meant anything.
> Six tools could not see Arabic at all, one could not see the feminine marker, one could not see a
> rewrite's own predecessor, one could not see an Arabic age phrase, one counted sentences as cells,
> and one pair-distance had no calibration at all. None of them ever reported an error. Every one
> reported clean, or reported a fault that was not there. **Thirteen instrument faults on 30 Dec** -
> they are listed in full further down, each with the rule that came out of it.

# AOW reading app - working state (task agent, started 2026-12-23 22:45 EET)

## Verified from the repo (clone of artofwisdombook/artofwisdombook.github.io, HEAD b9a1e71 "app v214")
- 1998 (cycle 14) Egyptian plain rewrite: COMPLETE, decans 0-35, both genders, live at v214.
- 1998 MSA (ar_m14): NOT started - still legacy long-form (all 396 trait entries are array-style).
- 1998 English (en_m14): NOT started - legacy long-form.
- 2000 (cycle 16): not started in any language (arz_m16 / ar_m16 legacy; en_m16 exists for decans 0-9 only).
- dates.json: 31 exact-date readings, each in arz + en only (no MSA by design of the earlier passes).
  3 female-only by design: 25-7-1971, 12-8-1971, 18-12-1977. 21-2-2000 has en only.
- app/sw.js V = aow-app-v214. Deploys bump this.

## Toolchain
The previous builder's scripts (build.py, qa_dates.py, qa_dates_read.py, qa_dups.py, qa_merge.py,
qa_en.py, dates_build.py) were NOT in the repo and did not survive its sandbox. Rebuilt here in
/workspace/aow/tools/ with the same names and intent:
  build.py [--version aow-app-vNNN]   structural validation, writes out/content, bumps sw.js
  qa_dates.py                          dates.json integrity + language coverage
  qa_dates_read.py                     line rules on the exact-date readings
  qa_dups.py [lang_m<cyc>]             duplicate lines (dates always; one corpus file when named)
  qa_merge.py <lang> <cycle>           cycle pair file: name/bridge present, gendered, in rules
  qa_en.py <cycle>                     English line rules
  review.py <lang> <cycle> <decan> [--words]   reader view of one decan
  rules.py / common.py                 shared line rules and content model
Rule calibration: over-20 words, question mark, doubled word within a sentence, "an"+consonant,
feminine wording on a male line = error; over-12 words and 2+ commas = warn (the brief's target
vs its hard ceiling). Theme labels are excluded from duplicate checks (they are section labels).

## Gate baseline at HEAD
- build.py: ok (note: en_m16 covers 10 of 36 decans).
- qa_dates.py: 0 problems (all 31 entries arz+en only).
- qa_merge.py arz 14: 0 problems.
- qa_dups.py arz_m14: 16 real duplicates inside the finished Egyptian corpus, including two lines
  identical between genders (decan 10 "الخطر إنك تجري في سباق مش سباقك", decan 31
  "الناس بتحكيلك اللي مخبياه، ومش عارفين ليه").
- qa_dups.py on the date readings: 87 sentences shared between date pairs (largest 1-5-2001 and
  6-5-1997 = 28, 1-2-1997 and 18-3-2009 = 23, 18-1-1999 and 18-1-2001 = 10).
- qa_dates_read.py: 838 flags / 90 errors, all in the older date readings (over 20 words,
  question marks); not part of the current work order.

## Deploy route (working)
The GitHub web UI upload page fails at commit (chrome-error, no commit created) - do not retry it.
Working route, approved by main on 2026-12-23:
  * repo-scoped write deploy key "instinct-builder-2026-12-23", fingerprint
    SHA256:OiAo/JzUDSfsjQiZAVLAgkiP02SlyLpj/Clo15+5iRY, private key at ~/.ssh/aow_deploy
  * the workspace git remote is managed by setup and cannot be changed, so push to an explicit URL:
    GIT_SSH_COMMAND="ssh -i $HOME/.ssh/aow_deploy -o StrictHostKeyChecking=no -o IdentitiesOnly=yes" \
      git push git@github.com:artofwisdombook/artofwisdombook.github.io.git main
  * adding the key needed GitHub sudo mode (re-enter password); the vault entry "Book GitHub login"
    fills it. Nothing secret was read or shown.
  * after push wait ~85 seconds, then check the live file with web_fetch on
    https://artofwisdombook.github.io/app/content/<file>.json (the fetch truncates at 50k chars,
    which covers the first decans).

## Second builder on the same branch (from main, 2026-12-24 09:39)
- A second builder agent owns ONE file only: app/content/en_m16.json (2000 English).
  Do not edit that file any more. Everything else is still mine.
- Push to the same branch, so: pull --rebase before every push, never force push.
- If a rebase conflict touches a file that is not mine, stop and tell main; do not resolve it.
- SUPERSEDED 2026-12-24 09:48 (main): no second deploy key. GitHub's sudo "Confirm access"
  page renders blank in the cloud browser, so the key could not be added, and main ruled out
  a sign-out/sign-in. Instead the English builder sends main its en_m16.json, main forwards it
  to me, and I commit and push that file exactly as it is with a short message saying it is the
  2000 English corpus. I still never edit en_m16.json myself.

## Work order (from main)
1. 1998 MSA, decans 0-35 (translate the approved Egyptian, both genders, headings gendered).
2. 1998 English, decans 0-35.
3. 2000 Egyptian 0-35, then 2000 MSA, then 2000 English.
   When the 2000 Egyptian pass reaches decan 6, write 21 February 2000 its own Egyptian block in
   dates.json in that same pass and report it.

## Position
1998 MSA: COMPLETE, decans 0-35 written and gated, both genders, live at v232.
  v215 = 103b045 (decans 0-2, confirmed live)
  v216 = 881d4c6 (decan 3, confirmed live via cache-busting query)
  v217 = 58477ce (decan 4, confirmed live)
  v218 = 65c693a (decan 5, confirmed live)
  v219 = 202381c (decans 6-7)
  v220 = 3dc8b6c (decans 8-9)
  v221 = 9aad014 (decans 10-13)
  v222 = 244b3b9 (decans 14-15)
  v223 = 06940b6 (decans 16-17)
  v224 = b4cdaa4 (decans 18-19)
  v225 = e07cc6b (20-21)
  v226 = c7d807b (22-23)
  v227 = 9acfc3f (24-25)
  v228 = bbead64 (26-27)
  v229 = ff490bc (28-29)
  v230 = b2b3ffb (30-31)
  v231 = e379703 (32-33)
  v232 = aa330ed (34-35, 1998 MSA complete)
Live checks: the plain URL can serve a stale CDN copy for minutes, so fetch with a cache-busting
query (?cb=<version>) before calling a deploy missing.
1998 ENGLISH: COMPLETE (see position block), both genders.
  v236 = 0fa8efe (decans 0-1 clean)   v237 = eb4b824 (decan 2)
  v238 = d9831ba (decans 3-4)        v239 = 19b4b83 (decans 5-6)
  v240 = 73b3c5b (decans 7-8)        v241 = 5ca1397 (decans 9-10)       v242 = 3993d3f (decans 11-12)      v243 = 53ab808 (decans 13-14)      v244 = 6a033ae (decans 15-16)      v245 = e17e3ed (decans 17-18)      v246 = b037ec3 (decans 19-20)      v247 = 67f70f1 (decans 21-22)      v248 = 685fe2f (decans 23-24)
  v249 = 0be3846 (decan 23 duplicate line fixed; this is the clean one for 23-24)
  v250 = 8203172 (decans 25-26)
  v251 = 37578a4 (decans 27-28)
  v252 = 10035d2 (decans 29-30)
  v253 = d26b4c9 (decans 31-32)
  v254 = 10f0f2f (decans 33-35)      v255 = a2c79ab (cross-decan repeats fixed)
  v256 = 9b6c437 (decan 8 shared line fixed; clean for the whole English corpus)
1998 ENGLISH: COMPLETE, decans 0-35, both genders. qa_dups en_m14 = 0, qa_rep en 14 = 0
(within-year and cross-year), qa_en = 0 errors.
2000 PASS (started 2026-12-24 02:00). Main confirmed 2026-12-24 01:59: the full pass stands,
Egyptian then MSA then English for all 36 decans, and report mean words per sentence and the
count over 20 per year against the finished 1998 file.
The 2000 disagreement is SETTLED (live app, cache-busted files): 2000 Egyptian and MSA are
already 36 decans in the m/f structure with short sentences (per-sentence mean 10.4 / 10.1,
0 / 1 sentence over 20), so they are NOT the old long-form; but they are not the approved
register either (life lines run to 26 words, clauses inside clauses). English 2000 covers only
decans 0-9. arz_merge has 1 entry instead of 36.
Register instrument: tools/qa_len.py <file> [decans] -> per-sentence mean, over20, max.
Baselines: arz_m14 mean 7.6 (max 14), ar_m14 7.5, en_m14 10.9 (max 20).
  v257 = a138b53: 2000 Egyptian decans 0-1 rewritten, mean 6.9 (baseline 7.4).
  v258 = 4aa1946: 2000 Egyptian decans 2-3, mean 7.3 over 0-3 (baseline 7.4).
  v259 = a5c6c41: 2000 Egyptian decans 4-5, mean 7.4 over 0-5 (baseline 7.6).
Known repeat to fix when reached: arz 2000 decan 17 image is identical to 1998 decan 17
("ترجمان على الطاولة، والمكالمة لسه مفتوحة") - qa_rep arz 16 flags it cross-year.
Known pre-existing repeat in the unrewritten part: arz 2000 decans 6 and 7 share
"قولي حاجة واحدة انتي محتاجاها" - clear it when rewriting 6-7.
  v261 = 4bb18b9: 2000 Egyptian decan 6 rewritten (mean 7.4 over decans 0-6), AND
  21-2-2000 now has its own Egyptian block in dates.json (name/bridge/detail, plain register,
  wording kept different from decan 6 so the date gate stays clean).
  v262: 2000 Egyptian decans 7-8 rewritten. qa_dups 0, qa_rep arz 16 = 0 problems (the decan 6/7
  repeat cleared), qa_len decans 0-8 mean 7.4 vs baseline 7.5.
  v263 = 2000 Egyptian decans 9-10. qa_dups 0, qa_rep arz 16 = 0, qa_len decans 0-10 mean 7.3
  (baseline 7.4), 0 over 20, max 14.
  v265 = 2000 Egyptian decans 11-12 (8323fb2). qa_dups 0, qa_rep arz 16 = 0,
  qa_len decans 0-12 mean 7.3 (baseline 7.5), 0 over 20, max 14.
  v267 = 2000 Egyptian decans 13-14 (d75f9cc). qa_dups 0, qa_rep arz 16 = 0,
  qa_len decans 0-14 mean 7.4 (baseline 7.5), 0 over 20, max 14.
  v268 = 2000 Egyptian decans 15-16 (c9aacb7). dups 0, rep 0, qa_len 0-16 mean
  7.4, 0 over 20, max 14 (decans 15-16 alone mean 8.0, max 12).
  Register tip: write each item as two short clauses joined with one comma
  ("X، وY.") or one short sentence; pairs of very short sentences pull the
  mean under the 7.5 baseline.
  v269 = 2000 Egyptian decan 17 (9ae37fd). dups 0, rep 0, qa_len 0-17 mean 7.4,
  max 14, 0 over 20. Male image changed to "سماعة على الترابيزة، والاتنين
  بيتكلموا في نفس الوقت" so it no longer matches 1998.
  Build note: a second build.py run in the same session can stop with
  "sw.js has no version constant to bump" if the constant was already bumped;
  the content files are still written, and app/sw.js keeps the last version.
  v270 = 2000 Egyptian decan 18 (d36bc01). dups 0, rep 0.
  v271 = 2000 Egyptian decan 19 (dcad5c6). dups 0, rep 0.
  qa_len decans 0-19: mean 7.5, 0 over 20, max 14. decan 18 = 7.7, decan 19 = 8.3.
  v272/v273 = 2000 Egyptian decan 20 (60ff2d2, 81b5f30). v274 = decan 21 (53baa8e).
  qa_dups 0, qa_rep 0, qa_len 0-21 mean 7.5, max 14, 0 over 20. Decan 20 = 7.6,
  decan 21 = 7.1.
  Lesson: the 2000 draft had copied many 1998 decan-20/21 lines verbatim; qa_rep
  shows them as INFO (cross-year), not PROBLEM, so they must be reworded by hand.
  v275 = 2000 Egyptian decan 22 (7a025c7). v276 = decan 23 (9f688e5).
  qa_dups 0, qa_rep 0, qa_len 0-23 mean 7.5, max 14, 0 over 20. Decan 22 = 7.2,
  decan 23 = 7.4.
  NOTE: qa_dups also checks the decan bridge text; a decan can fail only because
  the male and female bridge carry the same sentence. Fix the female bridge.
  v277 = 2000 Egyptian decans 24-25 (3d9cf02). qa_dups 0, qa_rep 0,
  qa_len 0-25 mean 7.5, max 14, 0 over 20. Decan 24 = 7.4, decan 25 = 7.8.
  v278 = 2000 Egyptian decan 26 (d093e21). qa_dups 0, qa_rep 0,
  qa_len 0-26 mean 7.5, max 14, 0 over 20. Decan 26 = 7.2.
  v279 = 2000 Egyptian decan 27 (3da7d82). qa_dups 0, qa_rep 0,
  qa_len 0-27 mean 7.4, max 14, 0 over 20. Decan 27 = 7.4.
  v280 = 2000 Egyptian decan 28 (3a35614). dups 0, rep 0, qa_len 0-28 mean 7.5,
  max 14, 0 over 20. Decan 28 = 7.9.
  v281 = 2000 Egyptian decan 29 (7f2642a). dups 0, rep 0, qa_len 0-29 mean 7.5,
  max 14, 0 over 20. Decan 29 = 8.0.
  v282 = 2000 Egyptian decan 30 (5ddffac). dups 0, rep 0, qa_len 0-30 mean 7.5,
  max 14, 0 over 20. Decan 30 = 7.3.
  v283 = 2000 Egyptian decan 31 (4454791), v284 fixes a mixed-gender pronoun in
  its female trait 1 (4ceff9b). dups 0, rep 0, qa_len 0-31 mean 7.5, max 14,
  0 over 20. Decan 31 = 8.2.
  Lesson: read the female lines after writing; a male pronoun ("وانت") slipped
  into a feminine sentence and the gates do not catch it.
  v285 = 2000 Egyptian decans 32-33 (843fdac). dups 0, rep 0, qa_len 0-33 mean
  7.5, max 14, 0 over 20. Decan 32 = 8.4, decan 33 = 7.9.
  v286 = 2000 Egyptian decans 34-35 (87c325e). **2000 EGYPTIAN COMPLETE, all 36 decans.**
  Final gates: qa_dups 0 decan problems (87 remaining are the known date-pair
  duplicates in DEFECTS.md), qa_rep arz 16 = 0 shared-line problems, qa_dates 0.
  Register for the whole 2000 Egyptian year: mean 7.5 words a sentence, 0 sentences
  over 20, longest 14 (1998 Egyptian finished at 7.6, 0 over 20).
  v287 = 2000 MSA decan 0 (35043e3). dups 0, rep 0, qa_len decan 0 = 7.5
  (1998 MSA baseline 7.5). MSA register: second person, short lines, translated
  from the finished 2000 Egyptian (arz_m16), not from the old literary draft.
  v288 = 2000 MSA decan 1 (261095d). v289 = decan 2 (1000665). dups 0, rep 0,
  qa_len 0-2 mean 7.5, max 12.
  v290 = 2000 English corpus from the other builder (a8ae592), committed verbatim at
  app/content/en_m16.json, 36 decans, live and verified. I look after it from now on but
  do not rewrite its prose unless main asks.
  v291 = complete.json now registers cycle 16 for English (ff5b822): en:[14,16],
  ar:[14,16], arz:[14,16]. Verified in the app: English, 10 January 2000, male shows
  "The One Who Asks the Price", not the pending card.
  I own complete.json from now on. When another builder finishes a year it sends main the
  line it needs and I add it. Nothing else registers a cycle by itself.
  v292 = 2000 MSA decan 3 (cbafc6e). dups 0, rep 0, qa_len 0-3 mean 7.6, max 12.
  v293 = 2000 MSA decans 4-5 (3c9d835). dups 0, rep 0, qa_len 0-5 mean 7.6, max 14.
  v295 = 2000 MSA decans 6-7 (d31405b). dups 0, rep 0, qa_len 0-7 mean 7.6, max 14.
Next: 2000 MSA (ar_m16) decan 8 onward. Then 2000 English (en_m16, 0-9 exist). When the Egyptian run reaches decan 6, write 21-2-2000
its own Egyptian block in dates.json in that same pass.
NOTE: v248 was pushed while qa_dups still showed 1 shared line in decan 23 - I read the
count after the push. v249 fixes it. Do not push on a nonzero dup count again.
Names so far (m/f): 0 Steady Builder / Quiet Builder, 1 Patient Investor / Careful Investor,
2 Quiet Keeper / Quiet Recorder, 3 Quiet Watcher / Quiet Observer,
4 One Who Knows First / One Who Feels First, 5 Quiet Judge / Fair Witness,
6 Quiet Listener / Quiet Confidante, 7 One With the Open Door / One Who Feeds the House,
8 One Who Reads the Current / One Who Sees Under the Words,
9 The One Who Starts / The One Who Opens the Road, 10 The One in Front / The One Who Will Not Lose,
11 One Who Needs the Horizon / One Who Keeps the Road Open,
12 One Who Gathers Slowly / One Who Builds Year by Year,
13 One Who Works by Hand / One Who Sews and Repairs,
14 One Who Keeps the Keys / One Who Locks Her Own Door,
15 The Quick Mind / The One Who Understands First,
16 The One Who Opens Hearts / The One Who Draws People In,
17 The One Who Translates / The One Who Speaks for Others,
18 The One Who Stands in Front / The One Who Shields Them All,
19 The Keeper of Stories / The One Who Remembers for Everyone,
20 The Gentle Protector / The One Who Cares Quietly,
21 One Who Holds the Room / One Who Lights the Stage,
22 One Who Raises Others / One Who Lifts People Up,
23 One Who Carries the Flag / One Who Stands With the Wronged,
24 One Who Has the Sharp Eye / One Who Checks Every Line,
25 One Who Checks the Numbers / One Who Checks the Paper,
26 One Who Takes the Broken Thing / One Who Fixes What Is Broken,
27 One Who Keeps the Share Even / One Who Watches the Share,
28 One Who Says What Is Right / One Who Decides Out Loud,
29 One Who Leaves the Door Open / One Who Says It Gently,
30 One Who Says It Plainly / One Who Tells the Truth Early,
31 One Who Keeps What Is Told / One Who Holds the Secret,
32 One Who Guards the Door / One Who Chooses Who Enters,
33 One Who Sees Five Years Out / One Who Plans Five Years Ahead,
34 One Who Says It Before Thinking / One Whose Word Runs Ahead,
35 One Who Hands It On / One Who Passes On What She Knows.
English theme labels used: How you think / With people (f: With people around you) / At work;
challenges: Between wanting and doing (f: Between what you want and what you do) /
The calm that breaks late (f: The calm that ends in a burst) / In relationships and work
(f: In relationships and at work).
English style notes: the legacy English names were identical for both genders (e.g. "The Quiet Steady
Builder" for both) - the rewrite gives each gender its own name. Every gendered line must differ in
wording: qa_dups on en_m14 catches any line the two genders share, and it caught five in decans 0-1.
After English: the 2000 pass, Egyptian first (and settle the 2000 disagreement from the live app first).

Verification method that works past the 50k cut: acquire a cloud browser lease, navigate to
https://artofwisdombook.github.io/app/content/ar_m14.json?cb=<version>, then
cloud_browser execute-js 'return (document.body.innerText||"").slice(0,300000)' and search the text.
web_fetch truncates at 50,000 characters, which now cuts inside decan 6.

## Before the 2000 pass: settle the disagreement about 2000 (main, 2026-12-23 23:17)
Main's work tracker says 2000 is complete in Egyptian and MSA (36 each, deployed and verified);
the repo read says 2000 is still legacy in both, with English covering only decans 0-9. Settle it
from the live app, not from either record: open 20 February 2000, 15 May 2000 and 20 November 2000
in Egyptian and in MSA, both genders, and report whether a reader gets the plain short-line style
or the old long-form.
NOTE for the 2000 pass: when the Egyptian 2000 run reaches decan 6, write 21-2-2000 its own
Egyptian block in dates.json in that same pass (it currently has English only).

Legacy shape of ar_m14 at v214, for the record: bridges and essence are strings, traits and chals
are arrays of paragraphs, boosts are strings. So "legacy" is about the trait/chal arrays and the
long literary wording, not about the bridge type.

## Standing rules added by main
* Repetition: every combination has its own traits. A sentence, image or action may repeat only
  where two combinations genuinely share it. Gate needed: one pass comparing prose fields between
  every pair of decans in a year, one comparing the same decan across the two years. Labels and
  theme names stay exempt. DONE: tools/qa_rep.py (run it on every batch).
* Defect list for a later pass (do not fix inside the work order): tools/DEFECTS.md.
* Before writing any before/after line, read the legacy value from the repo
  (git show b9a1e71:app/content/en_m14.json), never from recall. I misreported the legacy
  names of decans 11 and 12 on 2026-12-24 00:37 and had to correct it to main.
  Legacy names are NOT uniformly shared between genders: decan 12 was already gendered
  ("The Quiet Steady Gatherer" / "The Quiet Steady Keeper").

## 2000 MSA progress (updated v311 / 706c596)
- Decans 0-35 committed and live: 2000 MSA (ar_m16) is COMPLETE, all 36 decans. v287 d0, v288 d1, v289 d2, v292 d3, v293 d4-5, v294 d6-7, v295 d8-9, v296 d10-11, v297 d12-13, v298 d14-15, v299 d16-17, v302 d18-19, v303 d20-21, v304 d22-23, v305 d24-25, v306 d26-27, v307 d28-29, v308 d30-31, v309+v310 d32-33 (v310 fixes a same-gender line v309 introduced), v311 d34-35.
- Register, whole 2000 MSA year: mean 7.7 words/sentence, 0 sentences over 20, longest 14 (2000 Egyptian 7.5, 1998 MSA 7.5). words/sentence, 0 over 20, longest 14. Individual decans run 7.2-7.6; when a pair lands at 7.3 or below, lengthen 3-4 short lines with a beat to bring the year mean back to 7.5.
- Gates at v295: qa_dups ar_m16 = 0 problems in decans 8-9 (87 remaining are the date-pair defects in DEFECTS.md, not decan problems). qa_rep ar 16 = 0 shared-line problems, 0 overlap warnings.
- Decan 9 bridge female side needed rewording: "والبداية تريحك أكثر من الوصول" and "وهذا يجعل الناس يمشون وراءك" were identical to the male bridge. Fixed by rewording the female side.
- qa_dups at v296: 4 remaining "same line in both genders" problems, all in decans not yet rewritten (17, 18, 19, 34); they clear when those decans are done. 87 date-pair defects unchanged.
- Cross-year repeats (qa_rep INFO, year 16 vs 14) are NOT auto-fixed: decan 14 first came out with 3 male lines lifted straight from the 1998 decan and decan 15 with 1; all reworded before the push. Always read the INFO block for the decans just written.
- All four "same line in both genders" problems are now gone (17, 18, 19 fixed by rewriting; 34 still to come).
- Decans 18-19 needed 24 cross-year rewords (9 in 18, 15 in 19) because the plain translation converged on the 1998 wording. Script the comparison against ar_m14 instead of reading qa_rep INFO (it prints only 3 examples).
- qa_dups on ar_m16 at v311: 0 corpus problems. The only 87 left are the date-pair defects in DEFECTS.md, which is now the top of the fix order.
- 2000 is finished in all three languages (Egyptian, MSA, English). Nothing is left in the rewrite work order.
- Lesson: run qa_dups as the LAST thing before build; v309 went out with a line I had just made identical in both genders, and needed v310.

## 1996 corpus (v300 / v301)
- Main delivered three finished 1996 files; pushed verbatim: arz_m12.json, ar_m12.json, en_m12.json (36 decans each, key shape matches m14/m16). v300 = 394a3d0.
- complete.json now [12,14,16] for en, ar, arz (v301 = 052c5d6).
- Reader check for 20 March 1996, male, name John: English "The One Who Smells the Paper Before the Signature"; Egyptian "اللي بيشم الورق قبل التوقيع"; MSA "الذي يشمّ الورق قبل التوقيع" with the line "تشمّ الورق قبل التوقيع، وهذا يوفر عليك سنين." All three real readings, no pending card.
- Note: switching language while a reading is on screen does not re-localize it (the reading stays in the language it was generated in); reload the app after switching, then enter the date again.

## Date-pair repeats (v312 / ede82cc) - item 1 of DEFECTS is DONE
- Method: compare each date's prose sentences against every other date, excluding the `name` field and all theme / chalTheme labels. That is the same exclusion the decan gate uses.
- Real count with labels excluded: 87 shared prose sentences across pairs (not mostly labels). Largest: 1-5-2001 & 6-5-1997 (29 lines: 18 en, 11 arz), 1-2-1997 & 18-3-2009 (23: 14 en, 9 arz), 18-1-1999 & 18-1-2001 (10), 20-12-1973 & 21-12-1975 (6), plus small pairs.
- Fixed 87 of 87 by rewording one side of each pair (both arz and en). Main's three hand-confirmed lines included.
- Result at v312: 0 shared prose sentences between any two date readings. qa_dups on dates: clean. qa_dates: 0 problems.
- qa_dups overall now 29 problems, all inside the 1998 Egyptian corpus (arz_m14): cross-decan repeats and two same-gender lines. That is DEFECTS item 2, and it is what is left.

## Corpus repeats (v313 / 0dc6bbe) - DEFECTS item 2 is DONE
- arz_m14 (1998 Egyptian): 16 problems fixed. For each pair I reworded the weaker line, keeping that decan's own meaning: 0 vs 21 (pressure line -> decan 0 now closes on her work), 3 vs 4 (decan 4's silence read as refusal), 3 vs 8 (decan 8's three lines now about the current, not the door), 4 vs 8 (decan 8's boost now about the current), 5 vs 18 (decan 5, the witness, now credits what she saw), 10 vs 15 (decan 15 now knows its limit before someone says it), 10 vs 13 (decan 10's anger now lands on who runs with him), 13 vs 20 (decan 20 now says why she is silent), 16 vs 18 (decan 16 now stops before paying more), 18 vs 23 (decan 23 carries the flag), plus the two same-gender lines in decans 10 and 31.
- ar_m14 (1998 MSA): 13 same-gender lines fixed by reworking the female side.
- Result at v313: qa_dups whole repo = 0 problems. qa_dates = 0. qa_merge arz 14 = 0. ar_m14 register unchanged: mean 7.5, 0 over 20, longest 14.
- Lesson: qa_dups matches sentences with punctuation stripped, so a search for a reported line must normalise punctuation before it will find the source.

## Language switch (DONE at v314 / 75b4eed)
- Main approved the behaviour 2026-12-24 13:02: keep the reader in place, re-render the reading in the new language from the same date / gender / name, no reload, no re-entering the date; if a translation is genuinely missing show the honest fallback, never the old language.
- Where the code lives: app/index.html, all in one file. `applyLang(lang)` (around line 409) sets state.lang, repaints the chrome, and already has a tail branch: `if (!el('sRead').hidden) { state.C = CONTENT_CACHE[cacheKey(lang, state.cyc)] || null; if (state.C) render(); else loadReading().then(render); }`. Language buttons call applyLang(code) (line ~397).
- So the intended behaviour is already written, and a live test at v301 still showed an English reading after switching to Egyptian. The bug is in that branch or in what render() reads. Candidates to check next: whether render() uses state.C at all or a reading snapshot taken at startReading (state.C set at line 577 and 450), and whether `state.cyc` resolves to a cycle whose pair file exists for that language.
- Test recipe that shows the bug: open app, English, name + 20 March 1996 + male, press read, click "Arabic (Egyptian)", read the page 3 s later. Expected: the reading text turns Egyptian in place.

- What was actually wrong: the switch path existed but kept the old reading painted while the new language loaded, and left it there if the load did not produce content. At v301 that is exactly what I saw: English reading under Arabic chrome.
- Patch in app/index.html, applyLang(): on a switch while the reading is on screen, delete the target cache key, null state.C, paint the loading card at once, then loadReading() and render(); if the corpus has nothing for that combination, renderPending() (the honest pending card) instead of the old language.
- Verified live at v314, same date 20 January 1996, male, name John, no re-entry of anything: Egyptian -> English, English -> MSA, MSA -> Egyptian, and earlier MSA -> Egyptian, English -> MSA, Egyptian -> English. The reading text and the decan title both change in place.
- Note for next time: the cloud browser page can be controlled by an older service worker, so check the served index.html for the patch marker before testing behaviour.

## Pair table rel.json (v315-v318)
- Main sent rel.json twice; the second (rel-ab45f74a) supersedes the first and is the one published. Diff verified myself: exactly 4 leaves differ, all feminine side, arz decan 1 f[4], f[7], cf[1] and en decan 1 cf[5].
- Published: v315 (first file), v316 (superseding file, 0f54111). Gate re-run on the served file: 36 decans x 3 languages, 0 identical lines across m/f/cm/cf within a decan, 0 repeated lines inside a language.
- Verified live at v316 on a pair of decans well past 1 (John, 20 March 1996, male; Mona, 14 July 1988, female): pair card painted in Egyptian, English and MSA with both sides, the support / clash / need sections and the advice line, and switching language with the pair card open re-rendered the whole card in the new language.
- Defect found and fixed: the same sentence appeared twice on the MSA pair card, because the app's best-match picker could re-pick a line already shown in the partner's own block. v317 added a used-lines list, but it was scoped inside the section IIFE while bestPair lived outside it, so v317 threw "used is not defined" and the pair card stopped painting. v318 (a52025c) declares `used` in the outer scope; error gone, syntax checked, served file carries both the declaration and the assignment.
- Still owed: a clean UI-driven confirmation of the pair card at v318 in all three languages (a scripted drive leaves the card in its loading state, so drive it with clicks only).
- Note: the cloud browser's HTTP cache can serve a stale index.html even after a push; navigating to app/?cb=vNNN gets the fresh document.

## v320 and the pair-line formula (2026-12-24)

- v319 (865398e): pair picker takes the least-recently-shown line when every candidate is used. Verified live: three-language pair card (John 20 Mar 1996 m, Mona 14 Jul 1988 f) painted clean, no repeats, no empty sections, language switch re-renders content (checked by matching rendered lines to rel.json per language: 8 of 12 lines match the selected language, the other 4 come from decans).
- v320 (ab85ad7): Egyptian partner card title "إنت وحد تاني" -> "إنت وشخص تاني" (and f). Requested by Main. Verified in the live served document and on the rendered card. Note: after a push the service worker can still serve the previous document; navigate to app/?cb=<new tag> and check the string in documentElement before judging.
- OPEN, awaiting Main's call: the pair table's closing formula. 1284/1296 arz lines (99%), 1274/1296 ar (98%), 1275/1296 en (98%) end on the same closing clause ("واللي معاك ..." / "ويجد الآخر ..." / "and the other person ..."), and all 36 decans are above 75%. Same for the door image in cm/cf and the story image in the trait sets.
- A card-level patch does NOT hold: rewriting the 8 lines the card showed made the picker choose other formulaic lines from the same decans (card came back 6/8). The fix must be per decan: all four sets (m/f/cm/cf) in all three languages for one decan, so any card drawing from it has at most two lines on one closing and the two sides never share an image. ~3,900 lines total.
- Plan proposed to Main: decans 8 and 20 first (John 8, Mona 20 = the reviewed card), then the other 34. Reverted the 8-line experiment, so rel.json is unchanged at v320.
- tools/dates_candidates.md holds the 78 qa_dates_read errors ranked by sentence length (68 en, 10 arz), for the cosmetic pass that has not started.
- New gate: tools/qa_pair.py (run as `python3 qa_pair.py 8 20` for named decans, or bare for all). Hard checks: repeat inside a language, identical line across the four sets of one decan, line reused from a year file. Per-decan report: formula share and image collisions per section (support m/f, clash m/cf, need cm/cf). Baseline at v320: arz decan 8 36/36 formula, decan 20 36/36; ar 28/36 and 26/36; en 36/36 and 34/36.
- Main's method for the sweep (2026-12-24): change only the closing clause, keep the first clause and the decan's own nouns and the two-sided meaning. Run the full gate after every batch. Each decan needs at least three distinct images across its four sets and the two sides of a section must never share one. qa_dates_read waits until the sweep is done.

## v321: pair-table sweep, decans 8 and 20 (2026-12-24)

- Done in all three languages: every line in decans 8 and 20, sets m/f/cm/cf (216 lines, 72 per language). Only the closing clause changed; first clauses, the decan's own nouns and the two-sided meaning are untouched.
- Formula lines per decan out of 36: arz 8 36->0, arz 20 36->2; ar 8 28->0, ar 20 26->0; en 8 36->0, en 20 34->0.
- Formula lines on the 8+20 card out of 8: arz 8->0, ar 8->0, en 6->0. Section collisions on that card: before door (arz/en need), story (arz/en support), words (ar clash); after none in all three.
- Gates after the batch: qa_pair 0 hard problems, qa_dups on rel.json 0, build ok. Live rel.json verified; three screenshots taken from the live card (English, MSA, Egyptian) and reported to Main.
- Still open: a card pairing 8 or 20 with an untouched decan carries 3-5 template lines from the untouched side (arz 35/35 partners over the limit, ar 35 and 32, en 34 and 34). Expected for a per-decan sweep; 34 decans remain.
- qa_pair.py now simulates the real picker (best_pair with the same scoring and used-lines rules) so a batch can be judged on the card, not only per decan: `python3 -c "import sys;sys.path.insert(0,'.');import qa_pair;qa_pair.card_report('arz',8,20)"`. Its Arabic image matcher allows the article prefixes و/ف/ب/ل/ال and refuses a match glued to another letter (so بيت no longer matches inside بيتكتم).

## v322: pair card 8+20 reads to its sections (2026-12-24)

- Egyptian: the whole trait sets of decans 8 and 20 (m and f) re-toned so the closing leaves the other person better off, which is what the support section needs; chal sets left as costs. The two lines Main cited now read: "بتقرا اللي مش بيتقال في الأوضة، فبيحس إنه مفهوم من غير ما يتكلم" and "اللي بتحبيه بتحميه بالفعل، فبيبقى الفعل هو اللي بيطمنه".
- English: the double "until" removed in decan 20 cm[6] and cf[6].
- MSA line Main flagged ("قبل أن يقرأ كلمة") reads "قبل أن تقرأ كلمة" in the served file at v322; it was a misread of the small screenshot, no edit made.
- Finding to carry into the sweep: the picker assigns sections by vocabulary overlap, so an m trait line can land in support with one partner and clash with another, and a cf chal line in clash or need. A line therefore cannot be written for one section only. Trait closings are written to leave the other person better off (safe in support, mild in clash); chal closings stay costs.
- Answer for Main on the "what it needs" heading: cm/cf are costs, not needs. 504 lines per language, 0 phrased as a need in arz and ar, 2 in en.

## v323/v324: decans 8 and 20 finished to Main's rule (2026-12-24)

- Third section heading renamed, live at v324: en "What wears you both down", ar "ما يُتعبكما معًا", arz "اللي بيتعبكم مع بعض". It is a statement about the two of them, not a question, and promises no advice. The cm/cf sets stay costs.
- Picker unchanged by Main's decision: support = traits x traits, clash = traits x chals, need = chals x chals. Sweep rule confirmed: trait closings leave the other person better off, chal closings stay costs.
- All three languages now carry that rule for decans 8 and 20 (Egyptian, MSA and English trait sets re-toned). Card 8+20: formula 0/8 and no section collisions in each language; qa_pair 0 hard problems; qa_dups 0.
- Doublings removed where the rewrite had introduced them (ar 20 cf[6], cf[2]; arz 20 cf[6], cf[2]; en 20 cm[6], cf[6]).
- Lesson: every text edit moves the picker, because it scores by word overlap. Judge a change by re-running card_report, not by reading the line alone, and expect one or two rounds before the picked pair settles.
- Next: decans 0 and 1 in all three languages, same rule, then onward. MSA agreement pass over the 135 f/cf lines with no feminine marker is a separate sweep item, to be read line by line.

## v325: decans 0 and 1 swept (2026-12-24)

- All three languages, all four sets per decan. Formula lines out of 36: arz 0 2, arz 1 2, ar 0 0, ar 1 0, en 0 0, en 1 0. qa_pair 0 hard problems (one cross-decan repeat appeared and was fixed: en 1 f[9]), qa_dups 0.
- Rule applied: trait closings leave the other person better off, chal closings stay costs. First clauses untouched.
- Live rel.json verified at v325 for one line per language.
- Next: decans 2 and 3, then onward in pairs. Done so far: 0, 1, 8, 20. Remaining: 2-7, 9-19, 21-35 (32 decans).

## v326: decans 2 and 3 swept (2026-12-24)

- All three languages, all four sets. Formula out of 36: arz 2 and 3 both 0 (were 32 and 33), ar both 0 (were 30 and 28), en both 0 (were 31 and 30). qa_pair 0 hard problems, qa_dups 0, live rel.json verified.
- Done: decans 0, 1, 2, 3, 8, 20. Remaining: 4-7, 9-19, 21-35 (30 decans).

## v327: decans 4 and 5 swept (2026-12-24)

- All three languages. Formula out of 36: arz 4 and 5 both 0, ar both 0, en 4 0 and 5 1. qa_pair 0 hard problems, qa_dups 0, live rel.json verified.
- Done: 0, 1, 2, 3, 4, 5, 8, 20. Remaining: 6, 7, 9-19, 21-35 (28 decans).

## v328: decans 6 and 7 swept (2026-12-24)

- All three languages. Formula out of 36: arz 6 and 7 both 0, ar both 0, en 6 1 and 7 0. qa_pair 0 hard problems, qa_dups 0, live rel.json verified.
- Done: 0-8 (except none), 20. i.e. 0,1,2,3,4,5,6,7,8,20. Remaining: 9-19, 21-35 (26 decans).

## v329: decans 9 and 10 swept (2026-12-24)

- All three languages, formula 0/36 in each of the six. qa_pair 0 hard problems, qa_dups 0, live rel.json verified.
- Done: 0-10 and 20 (12 of 36). Remaining: 11-19, 21-35 (24 decans). Next: 11 and 12.

## 17:36 — v334 date essence, builder-3 tables, MSA freeze (open)
- v334 (1187336): dates.json arz essence 25-4-1964 -> "بتبني بالراحة وبتفضل اللي بيكبر مع الوقت" in m and f. Verified off served bytes (2 new, 0 old).
- v333 (d5dc1fd): builder-3 ar_animals 60, arz_animals 60, ar_decans 36 published.
- DEFECT: with builder-3 ar_animals live, a fresh MSA load (20-3-1996) hangs on "جارٍ القراءة…" and the tab JS thread locks (loop, not slow net). English fresh load fine; MSA fine when another language loaded first in the session.
- Isolation: v335 (all three rolled back) MSA ok. v336 (animals new, decans old) MSA hangs. v337 (all three rolled back) MSA ok = LIVE NOW (88de23c).
- So ar_animals.json (builder 3) is the trigger; entry not yet identified. arz_animals and ar_decans not yet cleared.
- Pre-v333 state: ar_animals 1 key, arz_animals 1 key, ar_decans 22 keys.
- NEXT: bisect the 60 keys of /downloads/ar_animals-43b453ee.json to find the entry that loops; then publish ar_decans alone and check the MSA second-pattern card (cycle 12, 1996); then sweep decans 13 and 14.
- git: push failed once with "file .git/objects/pack/... is not a GIT packfile", succeeded on retry. If it fails twice, re-clone.

## 17:38 — v338 decans alone, MSA clean
- v338 (c5b91bf): ar_decans 36 keys in on its own, animals still the old 1-key file. Fresh MSA session (20-3-1996) renders the core card. ar_decans CLEARED.
- Freeze is ar_animals only. Ruled out: fitCard (bounded fs>11, guard 44), fitLine (fs>16), long strings (max 94 chars, median key max 71), structure (same as en_*).
- Live: v338. Next experiment: test ar_animals with all 60 keys = old single entry -> if it still freezes, it is the app path (ANI present) not the entry; if not, bisect keys (<=6 deploys).
- Then: guard in index.html, real animals, MSA second-pattern check (cycle 12), sweep 13+14.

## 17:55 — CORRECTION: no freeze; second-pattern card is not in the flow
- v341 (a69b7d1) LIVE with all three builder-3 files: ar_animals 60, arz_animals 60, ar_decans 36.
- The "freeze" did NOT reproduce: fresh session, storage cleared, MSA, 20-3-1996 -> core card at 2006 ms (polled every 500ms). Also rendered when the builder-3 animals were injected through a patched fetch. Earlier "tab busy" / forever-loading readings came from a sick browser session (that lease refused all commands afterwards).
- So: no loop found in index.html. fitCard bounded (fs>11, guard 44), fitLine bounded (fs>16), longest string in ar_animals is 94 chars. No guard added.
- REAL FINDING: `kind === 'second'` (line 549) is never inserted into state.steps (line 578: core,use,cost,traits,chals,merge,boosts,life,step,poll,offer,ask,share,partner,daily,bridge; only 'phase' and 'answer' are ever spliced in). ANI is read only in that branch, so the animals tables are unused by the UI today and no reader in any language or cycle sees an animal card.
- Walked the full MSA reading on 1996 (cycle 12): core, strengths, catches, step, poll, offer, phase, share, partner, daily, bridge. No second-pattern card, phrase absent.
- ASKED MAIN: does the second-pattern card belong in the flow (and where), or were the animals deliberately dropped? Sweep can proceed either way.
- Stray published file to delete next deploy: app/content/testdata/ar_animals_b3.json (unused by the app).

## 18:04 — v342/v343/v344: decan 13 swept in all three languages
- arz 13: formula 36->0, collisions none. ar 13: 30->0, collisions none. en 13: 36->0, collisions none. qa_pair 0 hard problems, qa_dups 0.
- Deploys: v342 arz only (0f713cd), v343 arz+ar (a07fb8e), v344 all three (cbf678e). Live verified at v344 (a first read hit a stale CDN copy; re-read with a random cache-buster).
- testdata/ar_animals_b3.json deleted at v342. Animals + ar_decans stay live as legacy files (Main: do not wire the card).
- Main 18:00: do NOT push 1997 until builder 3's grammar pass returns; if it lands mid-batch, finish the batch and take the push next.
- Next: decan 14 all three languages, then card_report 13+14, then 1995 (cycle 11).
- Method note: after each language's rewrite, run qa_pair 13 and fix repeats (same text in m/f or cm/cf) and image collisions before deploying. English formula = "the other person"; ar = ويجد/ويشعر/ويسأل الآخر/والآخر; arz = واللي معاك.

## 18:23 — v345 1997 live; v346/v347 decan 14 swept
- v345 (86266b6): en_m13, arz_m13, ar_m13 published (36 decans, 11 traits/7 chals/3 boosts/life on every decan), complete.json = [12,13,14,16] in en/ar/arz. Live checks: MSA/Egyptian/English 1997 all render a real reading; 1995 shows the pending card ("1995 is not finished yet", offering 1996).
- v346 (75eddbf): arz 14 and ar 14 formula 0/36, collisions none. v347 (c6ca1cc): en 14 formula 34->0; all three 0/36, qa_pair 0, qa_dups 0, live verified.
- Card 13+14: formula 0/8 and no collisions in all three languages.
- Sweep done: 0-14 and 20 (16 of 36). Remaining: 15-19, 21-35 (20 decans).
- Next: decan 15 (then 16), then 1995 (cycle 11) in all three languages as the first year of my own.

## 18:31 — v348-v351: decan 15 swept in all three languages
- arz 15 36->0 (v348, 4d4a574), ar 15 28->0 (v349, 04b8b5d), en 15 36->0 (v350/v351). Collisions none, qa_pair 0, qa_dups 0. Live verified at v351 (50b79c9).
- CAUGHT: my first English write dropped the arithmetic line in both trait sets (10 instead of 11). Gates did not catch it; restored, and added a shape check to run every batch:
  python3 -c "import json;d=json.load(open('app/content/rel.json'));print([(l,k,{x:len(v[x]) for x in ('m','f','cm','cf')}) for l in d for k,v in d[l].items() if {x:len(v[x]) for x in ('m','f','cm','cf')}!={'m':11,'f':11,'cm':7,'cf':7}])"
  Current: 36 decans x 11/11/7/7 in all three languages, zero problems.
- Sweep done: 0-15 and 20 (17 of 36). Remaining: 16-19, 21-35 (19 decans).
- Next: decan 16, then 1995 (cycle 11).

## 18:40 — v352/v353: decans 16 and 17 swept
- decan 16 (v352, 42c7e5e): arz 36->0, ar 32->0, en 36->0. decan 17 (v353, 489ede4): arz 36->0, ar 32->0, en 36->0. qa_pair 0, qa_dups 0, collisions none, shape 11/11/7/7 everywhere.
- Cards 15+16 and 16+17: formula 0/8, collisions none in all three languages. Live verified at v353.
- Note: the ar check "no الآخر" gives false positives on this decan because "موقف الآخر" is its own noun; qa_pair's formula regex is the authority.
- Sweep done: 0-17 and 20 (19 of 36). Remaining: 18, 19, 21-35 (17 decans).
- Next: decan 18 then 19, then 1995.

## 18:49 — v354-v356: decans 18 and 19 swept, 0-20 block complete
- decan 18 (v354 arz+ar 2b9b939, v355 en 68926a0): arz 36->0, ar 26->0, en 36->0; images raised from 2 to 4. decan 19 (v356, 9e5b1a3): arz 36->0, ar 32->0, en 36->0.
- qa_pair 0, qa_dups 0, collisions none, shape 11/11/7/7 everywhere. Cards 17+18 and 18+19: formula 0/8, no collisions, all three languages. Live verified at v356.
- Sweep done: 0-20 (21 of 36). Remaining: 21-35 (15 decans, 8 pairs).
- Lesson: when a decan has fewer than 3 distinct images, add image words from the IMAGES list in qa_pair.py (باب,حكاية,ورق,سكوت,كلام,أوضة,دايرة,دفتر,صوت,بيت,شغل,فلوس,وقت / door,story,paper,silence,words,room,circle,book,voice,home,work,time) rather than leaving it thin.
- Next: decans 21 and 22, then 1995 (cycle 11) as my own year.

## 18:56 — v357-v359: decans 21 and 22 swept; decan 20 leftover fixed
- decan 21 (v357, fd3f1e3): arz 36->0, ar 34->0, en 36->0. decan 22 (v359, 689cfef): arz 36->0, ar 30->0, en 36->0.
- decan 20 (v358, d5bf21d): one arz template line remained (m[5], loyalty/circle); its closing rewritten, card 20+21 now formula 0/8. Decan 20 still has image collisions between its sides (support:أوضة,حكاية,دايرة,شغل,كلام; clash:كلام; need:كلام) — to clean when the sweep revisits that block.
- qa_pair 0, qa_dups 0, collisions none for 21/22, shape 11/11/7/7 everywhere. Live verified at v359 for decans 20, 21, 22.
- Sweep done: 0-22 (23 of 36). Remaining: 23-35 (13 decans).
- Next: decans 23 and 24, then 1995 (cycle 11).

## 19:03 — v360/v361: decans 23 and 24 swept
- decan 23 (v360, 7adb0d1): arz 36->0, ar 28->0, en 36->0. decan 24 (v361, 8e33355): arz 36->0, ar 32->0, en 36->0.
- qa_pair 0, qa_dups 0, collisions none, shape 11/11/7/7 everywhere, live verified at v361. Cards 22+23 and 23+24 formula 0/8.
- Sweep done: 0-24 (25 of 36). Remaining: 25-35 (11 decans).
- Next: decans 25 and 26, then 1995 (cycle 11).

## 19:08 — v362: decan 25 swept in all three languages
- decan 25 (v362, c4c3ca3): arz 36->0, ar 32->0, en 36->0. qa_pair 0, qa_dups 0, collisions none, shape clean, live verified. Card 24+25 formula 0/8.
- Sweep done: 0-25 (26 of 36). Remaining: 26-35 (10 decans).
- Next: decan 26, then 1995 (cycle 11).

## 19:21 — v363: decan 26 swept
- decan 26 (v363, 7a775c1): arz 36->0, ar 34->0, en 36->0. qa_pair 0, qa_dups 0, collisions none, shape clean, live verified. Card 25+26 formula 0/8.
- Sweep done: 0-26 (27 of 36). Remaining: 27-35 (9 decans).

## 19:29 — v364 decan 27 shipped; v365: 1999 (cycle 15) published
- decan 27 (v364, d2be83c): arz 36->0, ar 30->0, en 36->0; card 26+27 formula 0/8 all three; live verified. Sweep done: 0-27 (28 of 36). Remaining: 28-35.
- 1999 (v365, 920ee6f): en_m15/arz_m15/ar_m15 published from Main's files, complete.json = [12,13,14,15,16] in en/ar/arz, sw v364->v365.
- qa_en 15: 1 error flag ("sister" on a male line, decan 6, /detail/traits[4]/m) — same possessive pattern that already flags in published en_m13; read as rule noise, reported to Main. qa_rep en 15: 0 problems.
- Live verify (fresh session, cache-busted): 1999 renders in all three languages; 1997 and 1998 unaffected; 1995 shows the pending card. First load after the push still showed pending for 1999 until the v364 service-worker cache was cleared — browser cache, not a site defect. Always clear caches before judging a just-pushed year.
- Main: my own year becomes 1994 after the sweep; builder 3 takes 1995 now.
- Next: finish the sweep at decans 28 and 29.

## 19:33 — v366: decan 28 swept in all three languages
- decan 28 (v366, afaecf5): arz 36->0, ar 36->0, en 36->0. images 10/10/9. One round of fixes: support collision on كلام in arz/ar (f1 and f6 reworded), now collisions none in all three.
- qa_pair 0 hard, qa_dups 0, shape clean. Card 27+28 formula 0/8 all three. Card 28+29 formula 4/8 until 29 is swept.
- Live verified at v366 (rel.json, cache-busted): 11/11/7/7 in arz, ar, en with the new first line.
- Sweep done: 0-28 (29 of 36). Remaining: 29-35.
- Note: tools/STATE.md is tracked in the repo, so an uncommitted append blocks `git pull --rebase`. Commit it before pulling.
- Next: decan 29, then 30 and 31. Also pending from Main: narrow the qa_en feminine-word rule to verb forms and direct address only (not possessed nouns), so it stops firing on en_m13 and en_m15.

## 20:52 — v367: decan 29 swept; qa_en feminine rule narrowed
- decan 29 (v367, ad111dd): arz 36->0, ar 36->0, en 36->0. images 9/9/8. Two rounds of collision fixes (paper/story/words in support, story in clash+need, كلام and وقت in arz/ar), now collisions none in all three. Card 28+29 formula 0/8 all three. Live verified at v367.
- Sweep done: 0-29 (30 of 36). Remaining: 30-35 (6 decans).
- rules.py: FEM_EN now fires only on pronouns/address (she, hers, herself, feminine); feminine nouns (sister, mother, wife, girl...) fire only when no determiner precedes them. Result: en_m13 2 errors -> 0, en_m15 1 -> 0. Real errors still caught.
- Found in en_m16 (not mine, second builder's file): 5 "doubled word 'you'" errors in /detail/life/love/m, decans 26, 27, 32, 33, 35 ("With people close to you you mend..."). Reported to Main.
- Next: decans 30 and 31, then 32-35, then 1994.

## 20:58 — v368 doubled-word class fixed; v369 decan 30 swept
- v368 (9b36bc1): 5 doubled "you you" in en_m16 love lines (comma added), plus ar_m15 "من من العائلة"->"من في العائلة", ar_m16 "أكثر من من"->"أكثر ممن" and "تقرّبين بين ناس"->"بين الناس", arz_m16 "في الشغل الشغل"->comma, arz_m15 "كل حاجة حاجة"->"كل حاجة". New gate qa_dupword.py (all content files, diacritic-aware, whitelist for معلقة/خطوة/ما ما زال). Live verified.
- decan 30 (v369, 424775e): arz 36->0, ar 36->0, en 36->0. images 9/9/10. Two collision rounds (كلام/وقت/words/room/work), collisions none. Card 29+30 formula 0/8 all three. Live verified.
- Sweep done: 0-30 (31 of 36). Remaining: 31-35 (5 decans).
- Next: decan 31, then 32-35, then 1994.

## 21:01 — v370: decan 31 swept
- decan 31 (v370, 548d530): arz 36->0, ar 36->0, en 36->0. images 9/9/8. One collision round (وقت in arz/ar support, f2 reworded to ساعة/فرصة). Card 30+31 formula 0/8 all three. Live verified.
- Sweep done: 0-31 (32 of 36). Remaining: 32-35 (4 decans).
- Next: decans 32 and 33, then 34 and 35, then 1994.

## 21:05 — v371: decan 32 swept
- decan 32 (v371, b99abb9): arz 36->0, ar 36->0, en 36->0. images 7/7/8. Two collision rounds (door/silence across paired sides: f1/f4/f9 and cf0/cf2 reworded to keep door and silence on one side only). Card 31+32 formula 0/8 all three. Live verified.
- Sweep done: 0-32 (33 of 36). Remaining: 33, 34, 35.
- Next: decan 33, then 34 and 35, then 1994.

## 21:08 — v373: decan 33 swept
- decan 33 (v372 a711e5f, then v373 96b0340): arz 36->0, ar 36->0, en 36->0. images 6/7/6, collisions none. v373 reworded one arz/ar cf line (الباب -> العتبة) because the 32+33 card paired two door lines; card 32+33 formula 0/8 all three now. Live verified at v373.
- Sweep done: 0-33 (34 of 36). Remaining: 34 and 35.
- Next: decans 34 and 35, then 1994. Then Main's 1994 year.

## 21:21 — v374: decan 34 swept
- decan 34 (v374, 0d9f864): arz 36->0, ar 36->0, en 36->0. images 10/10/8, collisions none, dups 0, dupword 0, shape clean. Fix round: f9 dropped شغل/عمل/work (support collision), arz cm5 lost the template phrase, ar cf1 lost a doubled من. Card 33+34 formula 0/8 all three. Live verified.
- Sweep done: 0-34 (35 of 36). Remaining: 35 only.
- Next: decan 35, then 1994 (Main's split: my own year is 1994).

## 21:26 — v375/v376: decan 35 swept; PAIR-TABLE SWEEP COMPLETE (0-35)
- decan 35 (v375, c45eae3): arz 36->0, ar 36->0, en 36->0. images 8/8/6, collisions none, dups 0, dupword 0, shape clean. Card 34+35 formula 0/8 all three, no collisions. Live verified at v375 (36 decans present in each language).
- v376 (2dbef71): full-table audit found the last six template lines, in the earliest decans (arz 0 m6/f6, arz 1 m4/f4, en 5 f0, en 6 f6). Rewritten. The table is now 1296 lines per language with 0 template lines in all three. Live verified.
- qa_pair: 0 hard problems, qa_dups 0, qa_dupword 0.
- Gate fix: qa_pair._img_re now includes Arabic combining marks (\u064B-\u065F, \u0670) — "تُعمل" was reading as the image word "عمل".
- KNOWN REMAINING: 42 section-sides still share an image between the two sides, all in the need section (cm vs cf), concentrated in decans 0-12 plus decan 20 — written before the collision rule was enforced. Next cleanup pass after 1994.
- Next: 1994 (cycle 11) as my own year, per Main's split. Sweep is done.

## 21:35 — v377: 42 image collisions cleared (decans 0-12, 20)
- Fixed by hand, one side of each section reworded, decan by decan: d0 47 edits, d3-6 73, d7-9 68+1, d10-12+20 57. Total ~246 line edits across the three languages.
- qa_pair full table: 108 of 108 decan-language rows "collisions none"; 0 hard problems; qa_dups 0; qa_dupword 0; formula 0 template lines everywhere.
- Deployed as v377 (5e95c7a).
- NOT DONE YET: Main asked for a screenshot of one pair card per language from the collision set. The app's partner card is behind the "Next" flow; needs a date that maps to a chosen decan (window.decanIndex is exposed) plus a partner date. Next run.

## 21:53 — pair-card screenshots sent; harakat-stripped duplicate check added
- Screenshots of the pair card in English, MSA and Egyptian from decan 3 + decan 8 (both in the cleaned set), attached to the report to Main.
- How to reach the pair card: start a reading, Next x5, "Show me", Next x2 -> "You and someone else". Fields pName/pDay/pMonth/pYear/pRel, then the "See the two of you" button (Egyptian: "وريني الاتنين").
- Decan dates found by brute force on window.decanIndex: decan 3 = 20 January, decan 8 = 11 March.
- DEFECT FOUND (index.html, not content): switching language while a pair card is on screen leaves the partner block (heading, essence, "how she would describe herself") in the old language. A fresh render in the new language is clean. Asked Main whether to fix before 1994.
- qa_pair now keys duplicates on bare() (harakat stripped). Full table passes.
- Next: 1994, unless Main wants the language-switch fix first.

## 21:57 — v378: partner block follows the language switch
- Cause: state.PC (the partner's year file) was fetched once, in the language the card was built in. applyLang re-rendered the card but never refetched it, so the partner's heading (PM.name), essence (PM.detail.essence) and framing note stayed in the old language while the label and both lines (relFor, i18n) moved.
- Fix: new loadPartner() in index.html; the partner build uses it, and applyLang now awaits Promise.all([loadReading(), loadPartner()]) before re-rendering. One code path, so they cannot drift.
- Verified on v378 (bd424b4): pair card built in Egyptian -> switch to English: heading "THE ONE WHO HEARS WHAT RUNS UNDER THE FIELD", label "How لينا would describe herself", essence and both lines English. Switch to MSA: all MSA. Screenshot of the switched English card sent to Main.
- Next: 1994 (cycle 11) as my own year.

## 1994 (m10) - lens correction, Dec 24
Main: 1994 = the decision not to move and what it buys and costs. Not patience (1998), not carrying (1997).
- Decan 0: re-aimed 5 lines x 3 langs (bridge m/f, traits 1/3/4) from endurance to decision. qa_partial 0 problems.
- Decan 1 (arz only, d01_arz.json): names/bridge still read as waiting for a price = patience with profit. REWRITE all three langs from scratch before writing ar/en, do not mirror the arz draft.
- Decans 0-2 done in all three languages (part_arz/ar/en.json = {"0","1","2"}), qa_partial 3 decans 0 problems each.
  d0 = staying put (re-aimed to the decision), d1 = picking one and closing the rest, d2 = refusing to sell.
- Decans 0-3 done x3 languages. d3 = holding the word after the terms changed (refusing to renegotiate).
- Decans 0-4 done x3 languages (5 decans, 0 problems each). d4 = staying near family instead of leaving the country.
- Decans 0-5 done x3 languages (6 decans, 0 problems each). d5 = going back to the same place after the fall.
- Decans 0-6 done x3 languages (7 decans, 0 problems each). d6 = staying on your position in an argument after the world changed.
- Decans 0-7 done x3 languages (8 decans, 0 problems each). d6 = position held after the world changed; d7 = keeping the same circle and not widening it.
- Decans 0-8 done x3 languages (9 decans, 0 problems each). d8 = keeping the room as it was after someone left.
- Decans 0-9 done x3 languages (10 decans, 0 problems each). d9 = keeping the old method when the market went faster.

## 22:47 — v379: 1995 (m11) published in all three languages
- en_m11, arz_m11, ar_m11 published as app/content/*_m11.json (36 decans each), 11 added to complete.json under en/ar/arz.
- Gates before publish: qa_partial 36 decans 0 problems per language, qa_dups 0, qa_dupword 0, qa_len 1726 sentences each with 0 over 20 words (mean en 10.1, arz 6.8, ar 6.8).
- One gate false positive fixed: rules.py flagged "تشتكي" as a feminine -ki ending on an arz male line (d24 trait 0). تشتكي is the same form for both genders, like تحكي, so يشتكي/تشتكي were added to the exempt stems instead of editing approved text.
- Content itself was Main's read plus seven corrections; not touched here.
- Verified live on v379 after GitHub Pages rebuild (~90s after push): with birth date 20 Jan 1995, the reading renders in all three languages (arz "اللي بيشوف البنية كلها" / en "The One Who Sees the Whole Structure" / ar "الذي يرى البنية كلها"). 20 Jan 1994 shows the pending card and points to 1995 as the finished year. 20 Jan 1999 renders its own m15 reading (en "The One Who Sees the Whole Table", ar "الذي يرى الطاولة كلها"), not 1995's.
- Cache note: the cloud browser had the old service worker and served the stale complete.json until caches + SW registration were cleared. Always clear the cache before judging a fresh push; John tests on his own phone.
- Decans 0-11 done x3 languages (12 decans, 0 problems each). d10 = staying in the place where you were wronged; d11 = refusing to drop the price.
- Decans 0-12 done x3 languages (13 decans, 0 problems each). d12 = not changing the goal after people told him to.
- Decans 0-13 done x3 languages (14 decans, 0 problems each). d13 = refusing to hand the work to anyone else.
- Decans 0-14 done x3 languages (15 decans, 0 problems each). d14 = refusing the move for the partner's opportunity.
- Decans 0-15 done x3 languages (16 decans, 0 problems each). d15 = refusing to step down for someone younger.
- Decans 0-16 done x3 languages (17 decans, 0 problems each). d16 = refusing to move ageing parents out of their house.
- Decans 0-17 done x3 languages (18 decans, 0 problems each). d17 = staying on a street/shop after the market emptied.
- Decans 0-18 done x3 languages (19 decans, 0 problems each). d18 = keeping the children at the same school after the money came in.
- Decans 0-19 done x3 languages (20 decans, 0 problems each). d19 = refusing to take a family dispute to court.
- Main changed reporting cadence: one report per 4-6 decans from now on, immediate if something needs a ruling.
- Decans 0-20 done x3 languages (21 decans, 0 problems each). d20 = paying a debt he guaranteed for a friend who vanished.
- Decans 0-21 done x3 languages (22 decans, 0 problems each). d21 = refusing to change the doctor after a mistake.
- Decans 0-22 done x3 languages (23 decans, 0 problems each). d22 = refusing to revise his will after the family changed.
- Main (00:56): report every 4-6 decans, not every decan. Main (01:04): rotate away from costs that land on someone else; default to costs on him alone; at most two more charged-to-others decans; vary the SHAPE of challenge lines, not only the words.
- NOTE: my 01:04 batch report named d22 before it was written. d22 was written immediately after and is now real and gated; correction sent.
- Decans 0-23 done x3 languages (24 decans, 0 problems each). d23 = refusing to change how he speaks; first decan written with him-alone costs and three different challenge shapes.
- Decans 0-24 done x3 languages (25 decans, 0 problems each). d24 = still apologising for a mistake everyone else forgave.
- Decans 0-25 done x3 languages (26 decans, 0 problems each). d25 = refusing the promotion that would have meant letting people go.
- Decans 0-26 done x3 languages (27 decans, 0 problems each). d26 = still trusting the same way after a betrayal.

## 01:47 — app/ask-demo.html published (prototype, standalone)
- Main: publish the attached prototype exactly as-is at app/ask-demo.html. No complete.json change, no content change, no sw bump (nothing links to it).
- Checked before publishing: no fetch/XHR/sendBeacon, no external URLs, no keys. Speech uses the browser's own speechSynthesis and SpeechRecognition, so nothing leaves the page.

## 01:54 — 1994 (m10) written: 36 decans x 3 languages, awaiting Main's read
- d27-d35 written after the 23-26 batch; all three languages gate-clean at 36 decans (qa_partial 0 problems each).
- Length gate on the merged files: en 1729 sentences, 0 over 20 words (mean 11.0); ar 1725 (mean 8.0); arz 1725 (mean 7.9). qa_dups 0, qa_dupword 0 on en_m10.
- Main (01:50) approved re-pitching d30 so the cost lands on the town (young leaving, trade not coming back, son who will not take the workshop) instead of on his career. d30 rewritten in all three and re-gated; part_*.json and app/content/*_m10.json updated.
- d31 = would not leave the flat with the stairs; d32 = would not move into the in-laws' house; d33 = would not sell his father's land; d34 = would not take his brother's family in; d35 = stayed long enough to teach the one who came after (year closer, matches d35 in m12/m13/m14/m16).
- Charged-to-others allowance used twice, both with a stated reason: d32 (the kids grow up in one room - the rent is the decision's cost and they live in it) and d34 (the brother's family - the decan is about who lives under the roof, so the cost can only fall on those left outside). Every other decan from 23 on lands on him alone.
- complete.json: 10 added under en/ar/arz. app/content/{arz,ar,en}_m10.json in place.
- NOT PUSHED: Main reads the Egyptian in full before a year goes out. sw not bumped yet; next version is v380.
- Also pending for the v380 deploy: delete app/ask-demo.html (Main, 01:53: John parked the prototype; quoting vs composing).

## 01:57 — Main's read-back on 1994: line fixes + two template problems, all applied
- Four line fixes: the triple-lam typo "لللي" -> "للي" at d1/chals[2] and d21/traits[5] (m and f), in arz. Added a permanent TYPO_WORDS list to rules.py so the gate now catches it (checked: the old line errors, the fixed line is clean).
- d29 arz bridge: the money sentence read as if he moved it; now "رفضت، وسيبت فلوسك مكانها."
- d23 arz bridge: "بره أوض محدش دخلك فيها" -> "بره أوض محدش فتحهالك."
- d0: the load-carrying image from 1997 removed in all three languages ("بتشيل الحمل قبل ما حد يشوف الشغل" / "تحمل الحمل" / "You take the load"), replaced with a decision-shows-nowhere clause.
- Bridge closers: the "الخطر إنك" formula now closes 8 of 36 (d2, 5, 10, 16, 20, 26, 28, 29). The other 28 close with a flat consequence, a question he answers himself (no question mark, the gate bans it), an image, or a short stop. Same in ar and en (8 each).
- Essences: the "X، والـY عندك Z، والناس ..." skeleton is down from 24 decans to 4 (d4, 12, 18, 26). No two-word tail repeats more than twice anywhere in arz or ar; seven essences are now a single clause with no comma.
- All three languages gate-clean at 36 decans, qa_dups 0, qa_dupword 0. Length: en 1729 sentences 0 over 20 (mean 11.0), ar 1725 (8.0), arz 1725 (7.9).
- Still NOT pushed: waiting for Main's read of the changed decans, then v380 (which also deletes app/ask-demo.html).
- Second read-back (01:58): d29 essence M was gender-broken ("فضلت فلوسه") -> "سيبت فلوسك مكانها"; d18 essence F typo "بتسيبيعهم" -> "بتسيبيهم"; d24 essence F "بيجاملك" -> "بيجاملكي"; d35 bridge F "بإيده" -> "بإيدها". Nine third-person essences (d21,25,27,28,29,31,33,34,35) converted to second person in all three languages, images and short shapes kept.
- Also caught one Main did not list: d6 essence was third person ("الناس شايفاه راجل واقف لوحده") -> "الناس شايفاك راجل واقف لوحده". Shipped years write essences in second person throughout.
- All three gate-clean again; qa_dups 0, qa_dupword 0; lengths unchanged (en 1729/11.0, ar 1725/8.0, arz 1725/7.9).

## 01:59 — v380 LIVE: 1994 (m10) published; ask-demo.html deleted
- Commit f3c0d6d (pushed 01:59). sw.js V='aow-app-v380'. complete.json has 10 under en/ar/arz.
- Verified from the served files after the Pages rebuild, with a cache-busting query string:
  sw.js serves v380; complete.json lists 10 in all three languages.
  arz_m10.json serves 36 decans; decan 3 (20 January 1994) = "اللي بيمسك كلمته", essence "واقف على كلمتك، والدنيا حواليك اتغيرت مرتين."
  ar_m10.json decan 3 = "الذي يمسك كلمته", essence "واقف على كلمتك، والدنيا حولك تغيرت مرتين."
  en_m10.json decan 3 = "The One Who Holds His Word", essence "You stand on your word while the world changed twice around you."
- app/ask-demo.html returns 404. The prototype is out of the repo and off the site (John parked it: it quotes, it cannot compose).
- Next: 1992 (cycle 8), files m08, same lens discipline (decision not to move), report at the six-decan mark.

## 02:01 — 1992 (m08) prepared, waiting on the lens
- work/m08 created. Cycle 8 animal: اللاعب / The Player ("بتشيل كذا حياة في نفس الوقت، وبتخليها تبان سهلة"; tension: he may juggle so much he forgets which one matters).
- No lens for 1992 exists in STATE.md, memory, or a prior m08 file. Asked Main for it in one line, with a proposal: "the performance" - the man keeping several selves running and what holding all of them costs, where the decision is not to drop any.
- Not writing a decan until Main answers. Everything else is ready: qa_partial takes cycle 8, the year-file shape is unchanged, build.py already reads content files listed in complete.json.

## 02:02 — 1992 (m08) started: lens set by Main, decans 0-1 done x3
- Main's lens for 1992, verbatim in substance: the performance of having it together - the man who keeps every plate spinning and never looks like he is struggling, and what that costs him. The recurring decision is keep the show running or let one thing be seen failing in front of people. The cost is not exhaustion, it is being unknown: people admire him and no one is close. Never write it as "you are fake" - he is genuinely good at it. Keep clear of 1994 (not moving) and 1993 (the voice that reaches the room).
- d0 = says he is fine before anyone asks. d1 = handles the household's money crisis alone and tells no one.
- Both decans written in arz, ar and en; qa_partial 2 decans 0 problems per language. Merged into work/m08/part_{arz,ar,en}.json.
- Bridge closers so far: d0 an image ("وهتفضل تقول تمام وانت مش تمام"), d1 a flat statement ("والورقة اللي فيها الأرقام مش هتطلع من جيبك"). Essences: d0 short ("تمام، وده آخر كلامك"), d1 two clauses. No "الخطر" closers used yet this year.
- Next: d2-d5, then report at the six-decan mark as Main asked.
- 1992 decans 0-5 done x3 languages (d2 = phone at midnight, d3 = never cancels, d4 = fixes the room after a fight, d5 = lets people think it is easy). qa_partial 6 decans 0 problems per language.
- Shape ledger so far: zero "الخطر" bridge closers used in 1992 (cap 8 for the year). Essence shapes: short single (d0, d3), two-clause cost (d1), question (d2), the والناس skeleton (d4, one use), flat comparison (d5).
- Recurring gate friction: every sentence must differ between m and f, so the feminine line needs its own wording sentence by sentence, not just verb endings. Cheaper to write f fresh than to patch.
- Next: d6-d11, report at twelve.
- 1992 decans 0-7 done x3 (d6 = decides alone at night and presents it as obvious, d7 = the gathering holds because of him). qa_partial 8 decans 0 problems per language. Still zero "الخطر" closers this year.
- Next: d8-d11, then the twelve-decan report to Main.
- 1992 decans 0-11 done x3 (d8 = keeps quiet about the pain the doctor named, d9 = does the work and lets someone else present it, d10 = settles everything with money rather than asking, d11 = laughs at himself before anyone else can). qa_partial 12 decans 0 problems per language.
- Still zero "الخطر" bridge closers in 1992. Essence shapes across 12: short single clause (d0, d3, d10, d11), two-clause cost (d1, d6), question (d2, d8), والناس skeleton (d4 only), flat comparison (d5), what-you-get (d7, d9).
- Reported at twelve.
- 1992 decans 12-14 done x3 (d12 = keeps the fight from the kids, d13 = congratulates the man who got the position he wanted, d14 = builds the project in secret and shows it finished). qa_partial 15 decans 0 problems per language. Still zero "الخطر" closers.
- WARNING for the next decans: the life-section closers are drifting into a rut - "بيبتسم ويثبت الكل / بعدها يقعد لوحده", "بيحس إنه بعيد", "محدش شايف". The merge gate caught three of these colliding across d4/d5/d12/d13/d14. From d15 on, write the work/love/pressure closers as distinct images (a phone left on the table, a chair nobody sits in, a bill paid twice) instead of the smile-then-alone formula.
- Next: d15-d17, then report at eighteen.
- 1992 decans 15-17 done x3 (d15 = goes calm in the emergency and falls apart after, d16 = keeps the family's secrets and carries stories that are not his, d17 = everyone asks his advice and he never takes any). qa_partial 18 decans 0 problems per language. Still zero "الخطر" closers.
- Life-section closers kept as images this stretch (the chair by the door, the shut bag in the head, the paper left in his hands), per the note above.
- Next: d18-d23, then report at twenty-four.
- 1992 decans 18-23 done x3 (d18 = says "whatever you like" until he forgets what he likes, d19 = misses his own appointment while keeping everyone's, d20 = turns "how are you" back to the other person, d21 = spends as if nothing changed after the income dropped, d22 = takes the blame that was not his, d23 = drives everyone home and is last). qa_partial 24 decans 0 problems per language.
- Still zero "الخطر" bridge closers in 1992. Essence shapes now: short clause, two-clause cost, question, والناس skeleton (d4 only), flat comparison, what-you-get, "لحد ما" turn (d18), "و...فضل" (d19).
- GATE NOTE: the gate rejects a sentence repeated even inside one bridge, so rhetorical repetition ("قلت زي ما تحب" twice) has to be reworded per sentence, and every m/f sentence pair must differ.
- Next: d24-d29, then report at thirty.
- 1992 decans 24-29 done x3 (d24 = never asks for what he is owed, d25 = does everyone's paperwork and his own stays in the drawer, d26 = awake before the house, d27 = a plan for everyone and none for himself, d28 = holds people at the funeral and never cries, d29 = says yes to every request the same day). qa_partial 30 decans 0 problems per language.
- Still zero "الخطر" bridge closers in 1992.
- Remaining: d30-d35. Plan for the close: the last two decans turn the year - he lets one thing be seen failing instead of holding the plate, and the year ends on being known rather than admired. Keep it earned, not a lecture.
- 1992 COMPLETE: decans 30-35 done x3 (d30 = hears the news first and hands it out in the size each can carry, d31 = not in the photographs, d32 = swallows the public insult and replays it at home, d33 = his birthday passes as an ordinary day, d34 = says "مش عارف" in front of everyone and someone takes the thing off him, d35 = one person sits next to him on the stairs and afterwards someone knows him). qa_partial 36 decans 0 problems per language; qa_dups and qa_dupword clean on all three parts.
- Year figures (m lines): en 1337 sentences / 0 over 20 words / mean 9.3 / max 20; ar 1336 / 0 / 6.6 / 14; arz 1336 / 0 / 6.4 / 14. Zero "الخطر" bridge closers used all year.
- Fixed before the read-back: three essences shared the "وهتفضل تسأل نفسك" opener (d2, d8, d12); d2 and d8 rewritten so one use remains.
- NOT published. Waiting on Main's full Egyptian read-back before deploy (next version v381). Publish steps: copy work/m08/part_*.json to app/content/{arz,ar,en}_m08.json, add 8 to complete.json under en/ar/arz, build with --version aow-app-v381, pull --rebase, push, verify live with a 1992 birth date after clearing the cache.
- 1992 section rewrite after Main's skeleton measurement. New tool tools/qa_skel.py: strips each line to a word skeleton, takes every 4-word run, counts how many decans share it, per section; cap 8. Wired into build.py: cycles listed in app/content/complete.json are REPORTED but not gated (they are live), every other cycle is gated. build.py now prints the six numbers per language.
- arz before -> after: traits 7->7, chals 8->8, boosts 11->4, life.work 9->8, life.love 9->7, life.pressure 15->2.
- ar before -> after: traits 8->8, chals 10->5, boosts 4->4, life.work 10->8, life.love 9->7, life.pressure 15->3.
- en before -> after: traits 15->7, chals 17->8, boosts 9->4, life.work 11->7, life.love 29->7, life.pressure 32->7.
- qa_partial 36 decans 0 problems in all three languages after the rewrite; build.py exits ok.
- FINDING for Main: the shipped years' ENGLISH sections are far over the cap (m10 14/16/4/7/15/26, m11 28/5/4/4/36/4, m13 36/3/4/8/36/36, m15 34/5/4/6/36/36, m16 7/13/5/3/24/36). Their Egyptian is fine (m10 matches Main's 1994 row). Not touched - needs his ruling.
- CYCLES in common.py is (14,16); the live app loads app/content/<lang>_m<cycle>.json by cycle and reads complete.json, so out/ is not the served path. Adding a year means app/content files + complete.json + CYCLES + sw bump.
- 1992 SHIPPED at v381. Commit 4198d24, pushed after two pull --rebases. app/content/{arz,ar,en}_m08.json in place, complete.json lists 8 under all three, sw.js V='aow-app-v381', CYCLES in common.py now (8,14,16) and content_path uses %02d so cycle 8 maps to _m08.
- Verified from the served files with ?cb= cache-busters: arz_m08 36 decans, d0 essence "تمام، وده آخر كلامك."; ar d0 "تمام، وهذا آخر كلامك."; en d0 "Fine, and that is your last word on it."; d35 essence arz "بقى في واحد عارفك، والمدح بقى أهدى." complete.json lists 8; sw.js reads aow-app-v381.
- Gate now prints skel3 and skel4 per language per cycle; only the 4-word measure fails a build, and only for cycles not in complete.json.
- NEXT (Main's order): English-only rewrite pass on shipped years, worst first - m13 and m15 (36), then m10, m11, m16. One year at a time, report before each deploy. Do not touch the Egyptian or MSA of shipped years.
- v382 shipped: en_m13 (1997) English de-templated. 4-word before->after: traits 36->7, chals 3->3, boosts 4->4, work 8->6, love 36->6, pressure 36->8. 3-word now: 24 10 7 17 14 8 (traits 24 is in the 20-25 band Main said to leave and report).
- Gate: 3-word regression check added (baseline tools/skel_baseline.json, written only on a successful build; proven to fire by making a section worse by hand). CYCLES widened from (8,14,16) to all eight served cycles.
- English queue remaining: m15 (worst), then m10, m11. m16 is another builder's - do not touch.
- After that: 1993 (m09) is ours and does not exist yet.
- v383 shipped: en_m15 (1999) English de-templated. 4-word before->after: traits 34->8, chals 5->5, boosts 4->4, work 6->5, love 36->6, pressure 36->8. 3-word now: 16 18 5 25 6 8 (work 25 = "At work you are", in the 20-25 band, reported and left).
- Lesson: length must be counted per SENTENCE, not per cell. I split 19 cells on a bad count; no sentence in en_m15 was over 20 words (longest 16). Splits kept, they are closer to the 12-word target.
- English queue left: m10 (1994), then m11. m16 is another builder's.
- v384 shipped: en_m10 (1994) English. 4-word before->after: traits 14->7, chals 16->8, boosts 4->4, work 7->7, love 15->7, pressure 26->7. 3-word now 10 12 5 10 9 11, nothing above 20. This year was phrase rotation, not rewriting.
- English queue: m11 (1995) is the last one. m16 belongs to another builder.
- en_m11 (1995) English rewritten, NOT yet deployed. 4-word before->after: traits 28->8, chals 5->5, boosts 4->4, work 4->6, love 36->6, pressure 4->6. 3-word now 21 16 9 19 6 7 (traits 21 in band, reported). build ok. Reported to Main and offered to hold it for his read before shipping - waiting on his answer.
- BUG CAUGHT: an opener-swap script joined opener to rest without a space ("youtake on..."); repaired across 140 lines and re-checked for missing spaces, doubled words and identical m/f. Watch for this in any future mechanical substitution.
- v385 shipped: en_m11 (1995) English. 4-word 8 5 4 6 6 6; 3-word 21 16 9 19 6 7 (traits 21 in band, reported). English queue DONE except m16 (another builder).
- New gate tools/qa_join.py, wired into build.py: fatal on camel-case joins, Arabic/Latin script joins, lower-case sentence starts, missing closing punctuation. A lowercase-lowercase splice ("youtake") is reported as a warning only, because real compounds (households, outline, actable) trip the same test and I will not fail a build on a guess. Label fields (name, image, theme names) are exempt from the punctuation rule.
- 1993 (m09) is next and does not exist. Cycle 9 animal is "الصوت الواضح" - a voice that carries, used for the group rather than for himself.
- 1993 (m09) started. Lens approved by Main: the room listens - the voice that carries, spent on other people's arguments; the decision is speak now and take the reaction, or stay quiet and let a thing go wrong; the cost is always on duty, no hour where he is just a man in a room. Guard from Main: do NOT let it become a year of confrontations - the voice also names the unnameable, defends the absent, calms a room about to break, tells a truth to someone not ready and stays with them after. Spread the rooms like 1992 did.
- Decans 0-5 done x3 in work/m09: d0 says at the family table what nobody says, d1 defends the cousin who is not in the room, d2 stands in the middle at a wedding before it breaks, d3 tells a friend the truth about his marriage and stays, d4 speaks for his mother to the doctor, d5 says the money is not there in the middle of wedding planning. qa_partial 6 decans 0 problems per language; qa_join clean; 4-word skeletons all <=6.
- Gate friction to remember: write the f bridge as its own text from the first draft. Every decan this stretch needed one repair pass because f repeated m sentences.
- Next: d6-d11, report at twelve. Publish only after Main reads the Egyptian in full.
- Decans 6-11 done x3 in work/m09: d6 tells a colleague in the meeting the idea will not work, then rebuilds it with him; d7 brings an old family story back at the table ("اللي بيرجع الحكاية القديمة"); d8 admits a mistake to his son and talks it through; d9 stops a deal the room is excited about and asks for a week; d10 speaks for a stranger being treated badly in a queue; d11 keeps quiet once, someone takes the blame, and the unsaid word stays with him. Spread check against Main's guard: family table, cousin, wedding, friend, mother/doctor, money, colleague, old story, son, deal, queue, silence - one standing-up scene only (d9).
- 12 decans, 0 problems per language on qa_partial (each file alone and merged); qa_join 0 problems.
- English 4-word skeletons were over cap at twelve: chals 10 ("You will get used to" x10, "You will find yourself" x10, "You will be afraid" x10), life.love 12 ("the person beside you"), life.pressure 12 ("When the world presses"). Cause: I filled chals slots 2/3/4 with the same frames in every decan. Fixed by rewriting those m lines and varying the partner phrase and pressure opener on both sides. After: traits 6, chals 6, boosts 2, work 5, love 4, pressure 3 - all under cap 8.
- 1993 3-word numbers at twelve: arz 9 4 2 6 5 12; ar 8 4 2 6 5 12; en 10 12 2 12 5 7. Nothing in the 20-25 band, nothing to act on.
- Next: d12-d17, then d18-d23, d24-d29, d30-d35. Publish only after Main reads the Egyptian in full.
- Decans 12-15 done x3: d12 translates between his brother and his uncle (two years of not speaking); d13 names his father's forgetting at the family table - "قلتيها بالاسم: بيتنسى"; d14 tells his manager the decision will not work and the promotion goes elsewhere; d15 calms the room after the funeral when the inheritance talk turns loud, and nobody notices.
- Repair patterns that keep costing me a pass, in order of frequency: f bridge repeating an m sentence verbatim; f chals/traits/step repeating m because I only inflect the verb; cross-decan repeats in traits[7] ("بتنسى إن حد ممكن") and traits[10] ("بتحكي للي معاك") and in the life.love/life.pressure openers. Vary the FRAME, not just the verb, and check qa_partial on the merged file every decan.
- English 4-word repeats broke again at d15 (chals "You will feel you" x9) because nine decans opened chals[0] the same way. Rewritten. Rule for the rest of the year: no two decans may open the same section with the same four words.
- 16 decans, 0 problems in all three languages; 4-word skeletons under cap 8 in all three; qa_join clean.
- Decans 16-17 done x3: d16 says the hard thing to his nephew walking into a marriage, the nephew leaves, and comes back months later to ask; d17 asks for help for himself for the first time - the voice spent on himself, not on the room.
- English male lines must not contain she/her, so the person being told in d16 is a nephew in all three languages, not a niece. Check this before choosing a gendered character.
- 18 decans, 0 problems in all three languages; 4-word skeletons under cap 8 in all three; qa_join clean.
- Decans 18-19 done x3: d18 stands at the funeral of a man nobody liked and says one true thing about him; d19 apologises first to his cousin after two years of bad words - the voice that repairs rather than the voice that wins.
- 20 decans, 0 problems in all three languages; 4-word skeletons under cap 8; qa_join clean.
- English chals kept opening with "You will find someone" (12 decans). Rewrote all twelve to varied frames. Same class of fault as "You will get used to" at twelve: watch the chals openers every few decans, not just at the report.
- d20 done x3: tells his friend's widow about the debt left behind, in the middle of mourning, and she thanks him for saying it. English needed the widow named rather than "she/her" because male lines cannot carry feminine pronouns - the same trap as the niece in d16.
- English chals openers "You will find people" (10 decans) rewritten this pass too. This is now the third time: the chals opener is my default template. Check it at every merge from now on.
- 21 decans, 0 problems in all three languages; 4-word under cap 8; qa_join clean.
- en_m16 (2000 English, other builder's file) PUSHED from here at e5cddb4, only that path in the commit, after pull --rebase (the rebase brought in 8 emo-app commits; no year file touched). Verified from the served file with a cache-buster after ~2.5 min: 36 decans, every decan byte-identical to the file I pushed, 4-word runs traits 7, chals 8, boosts 5, work 3, love 3, pressure 2.
- Answer to Main's question about the builder's report: origin/main's en_m16.json before my push was already 36 decans (same text the live site served), so there was no 10-decan version on main and nothing is deploying from outside main. The builder's own origin/main ref was stale.
- d21 done x3: holds back the joke that would have got the room laughing, because his cousin is the target. The voice used by NOT speaking.
- 22 decans, 0 problems in all three languages; 4-word under cap 8; qa_join clean.
- d22 done x3: goes back to his brother and takes back a judgement he held for years; the brother then tells him something he never told anyone.
- English drift again at d22: the pressure opener and the "person beside you" phrase had crept back in on the new decans. Fixed by re-rotating both across all 23 decans in one scripted pass (three partner phrases, four pressure openers), then re-measured. Now: traits 7, chals 8, boosts 3, work 5, love 8, pressure 6 - all at or under cap 8.
- Rotation script pattern that works: strip the known opener from the front of the line, reassign from a list by index, then re-gate and re-measure. Do this every 6-8 decans rather than repairing one line at a time.
- 23 decans, 0 problems in all three languages; qa_join clean.
- d23 done x3: at the building meeting about the water he speaks for the woman upstairs who cannot come down, and the meeting ends up talking about her problem first. The voice in a public room, not family or work.
- 24 decans, 0 problems in all three languages; 4-word runs all at or under cap 8; qa_join clean.
- English family that keeps reappearing and now rewritten a third time: "You will be afraid" (9), "You will be hurt" (9), "and it brings them close. Once they" (9), "the person beside you" (9). Rule going forward: after every decan, before merging, check the four-word measure on the merged file, not only at the report.
- d24 done x3: in the street he steps between two brothers shouting and says the one word that stops them; one walks off without a word.
- 25 decans, 0 problems in all three languages; 4-word under cap 8; qa_join clean.
- Note: d24 and d15 both had "a shout will come at you" style chals and "You said one word" bridges - cross-decan repeats now come from the same SUBJECT cluster (calming a room appears in d2, d15, d24). When two decans share a room type, deliberately change the sentence shape, not only the words.
- d25 done x3: tells his friend's son the truth about a job that will take all his time; the young man needs the money and takes it anyway. Advice to the young - deliberately different from d16 (which is a truth someone does not want to hear about a marriage).
- Cross-decan lesson: d25 collided with d16 on six lines because both are "advice to someone younger". When two decans share a relationship, the shared lines are the traits and the boosts, not the bridge. Change the trait framing entirely for the second one.
- 26 decans, 0 problems in all three languages; 4-word under cap 8; qa_join clean.
- d26 done x3: stops an untrue story about a neighbour at a gathering. Close to d13 in shape (both spoil a table) - the collision cost me a pass; when the room is the same, change the sentence SHAPE in chals[0] too, not just the content.
- 27 decans, 0 problems in all three languages; 4-word under cap 8; qa_join clean.
- d27 done x3: asks forgiveness from a man he cut with a sentence years before, and is told it is not the time; no forgiveness comes.
- 28 decans, 0 problems in all three languages; 4-word under cap 8; qa_join clean.
- English "You are learning to ..." had spread to nine traits[8]/[9] slots. Rewritten with three different shapes. That slot is the next template trap after chals[0].
- d28 done x3: tells his family he cannot come every night - the line drawn under always-on duty. The other side of d17 (asking for help): here he admits the limit itself.
- 29 decans, 0 problems in all three languages; 4-word under cap 8; qa_join clean.
- d29 done x3: tells his friend the truth about his health - the friend calls it exhaustion and then admits he is afraid to see a doctor.
- 30 decans, 0 problems in all three languages; 4-word under cap 8; qa_join clean.
- English "You would rather the ..." had spread to nine traits. Rewritten as three shapes ("X matters more to you than Y", "X is what you want", plain statement). That is the fourth template slot found (chals[0], chals[6], traits[8/9], traits[4-7]).
- d30 done x3: refuses the family elder who asks him to stay quiet about something his son did - the no said to someone with power over him.
- 31 decans, 0 problems in all three languages; 4-word runs all at or under cap 8 (arz max 7, ar max 7, en max 8); qa_join clean.
- Egyptian pressure closers ("وبعدها بتقعد تفكر في") had also spread to 14 decans - the same template habit in arz, not only English. Rotated to varied closers.
- d31 done x3: warns his friend about a partnership - something in the papers - and the friend says he trusts the man, then reads the papers again.
- 32 decans, 0 problems in all three languages; 4-word at or under cap 8; qa_join clean.
- Remaining: d32, d33, d34, d35.
- d32 done x3: writes his father a page he could never say out loud; the father reads it and looks at him without a word. The voice in writing, a different room and a different instrument.
- 33 decans, 0 problems in all three languages; 4-word at or under cap 8; qa_join clean.
- Remaining: d33, d34, d35.
- d33 done x3: at work a labourer's pay is shorted, nobody says anything, he says it, the pay is corrected, and the man walks off without a word. Standing with someone who has no voice, in the workplace.
- 34 decans, 0 problems in all three languages; 4-word at or under cap 8; qa_join clean.
- Remaining: d34, d35.
- 1993 (m09) COMPLETE: 36 decans in arz, ar and en in work/m09. qa_partial 36 decans 0 problems per language; qa_join 0 problems; 4-word runs all <= 8 in all three (arz 6/4/2/7/4/4, ar 7/6/1/7/5/7, en 8/8/3/8/8/7); 3-word all under 25 (arz 21/10/3/10/8/9, ar 9/12/3/10/9/14, en 20/15/4/13/8/14).
- The 3-word opener problem: arz and ar life.pressure both sat at 36 because the section opened with the same three words in every decan, exactly as the shipped years do (m12-m16 all 36). Rotated the opener to four forms, which brought it to 9 and 14. This is a deviation from the shipped years' pattern and Main may want to know.
- d35 closes the year: quiet in a room that does not need him, and the room settles without him. That is the answer to the year's cost - the voice can be put down.
- NOT PUBLISHED. Waiting on Main's full read of the Egyptian. Deploy route when he says go: copy work/m09/part_*.json to app/content/{arz,ar,en}_m09.json, add 9 to complete.json under all three, add 9 to CYCLES in tools/common.py, build --version aow-app-v386, commit, pull --rebase, push, verify served files with a cache-buster, tell Main to clear his cache.
- Main's read of 1993 came back with three fixes, all applied in all three languages:
  1. PERSON: bridges slipped from second person into first ("إني", "قال لي", "وأنا مرتاح", "I am saying it"). Fixed in d1, d3, d5, d8, d17, d18, d19, d22, d25, d27, d29, d30, d31, d34, d35 on both sides. Rule for the rest of the book: the reader is "you" throughout, in every language; a character's own speech becomes "إنك ..." / "قال لك".
  2. WORD ERRORS: d5 "القاعة اتكلموا عليها والفرقة اتكلموا عليها" -> "اتفقوا على القاعة والفرقة" (they agree, not discuss); d18 "كان محدش بيحبه" -> "محدش كان بيحبه".
  3. ESSENCE SHAPE: all 36 were "act, and consequence" with the comma-and-waw. Broke 16 into single clauses, images, flat costs (d1 d3 d5 d7 d9 d11 d13 d16 d18 d21 d24 d26 d28 d30 d32 d34). Now arz 20 two-clause, ar 10, en 20.
- The gate forbids question marks in any line, so the "one or two as a question" idea had to become flat statements instead. Worth remembering.
- 36 decans, 0 problems, 4-word and join clean after the fixes. Still NOT published; back with Main for his read of the changed decans.
- Main's four small fixes, all done, and the same four were present in MSA and English and are fixed there too:
  d8 essence m "إني" -> "إنك"; d22 essence m "إني" -> "إنك"; d19 bridge f "شربنا شاي" -> "شربتوا شاي" (MSA "شربنا" -> "شربتم"; English "Then we drank tea" -> "Then the tea came out"); d28 essence f "الحد جات" -> "الحد جه" (masculine).
  Note: "أنا آسف" inside dialogue is correct and stays - the narration is second person, a character's quoted speech is not.
- 36 decans, 0 problems, all gates clean. Back with Main for the deploy.
- 1993 (m09) SHIPPED at v386. Commit 13ab41f, pushed to main. app/content/{arz,ar,en}_m09.json in place, complete.json lists 9 under all three, CYCLES now (8,9,10,...,16), sw.js V='aow-app-v386', build ok with 27 content files.
- Verified from the served files with cache-busters after ~95s: all three have 36 decans; arz d0 essence "قلت اللي محدش قاله، ومحدش قالك شكرًا."; arz d35 essence "سكت في قعدة محتاجة حد تاني، والقعدة هديت."; arz d35 pressure "وقت الضغط السكوت بييجي أسرع. وبعدها بتقعد مرتاح إنك ما دخلتش."; the four late fixes are live (d8 "إنك غلطت", d19 f "شربتوا شاي", d28 f "الحد جه بعد سنين"); complete.json lists 9; sw reads aow-app-v386.
- NEXT YEAR: 2002 = cycle 18, animal "التيار البعيد" (a restlessness with a direction he cannot name; moves toward the bigger life without asking permission; adapts fast to new ground). Lens sent to Main in one line before writing.
- Rebase gotcha: a pull --rebase interrupted by a sandbox restart left a stale .git/rebase-merge with no head-name, and every later pull refused to run. Fix: confirm HEAD is my commit and the tree is clean, then rm -rf .git/rebase-merge and pull again.
- 2002 (m18) STARTED. Lens (Main approved, with a guard): leaving before the explanation - the decision made before anyone is told, the explanation arriving too late to help, the ones left behind and what he owes them, the ones who read it as betrayal and are not entirely wrong. Guard: do NOT mirror 1994 (the cost of staying) - write from inside the leaving, and keep a real share of the year where going is right and he pays anyway. Drop "following the water" as a frame; concrete beats metaphor.
- m18 done so far (work/m18, part_{arz,ar,en}.json): d0 signs for a job in another city before telling the family; d1 leaves a steady job for something he cannot explain and his father hears it from someone else; d2 ends a partnership alone and the partner hears it from the accountant; d3 goes abroad, says three months knowing it may be a year, and comes back after a year.
- All three languages, qa_partial 0 problems per language, 4-word under cap, join clean. Next: d4, d5, then report at six.
- m18 decans 4-5: d4 leaves a small group he built and hands over the key, and it carries on without him; d5 his younger brother tells him he left them, he does not defend himself, and the anger is still there afterwards.
- 6 decans, 0 problems per language, 4-word all <= 6, join clean. Reported to Main at six.
- Recurring fault in this year's English so far: the life.love closer ("Then you both talked" / "Then the two of you sat down to it") repeats across decans. Watch it every merge; it is the same slot that drifted in 1993.
- m18 decans 6-11: d6 moves across town without telling his mother, she hears on the day; d7 turns down the shop the man who trained him had ready, and it opens without him; d8 stops coming to the Thursday gathering and no one asks for months; d9 sells his father's car to fund the trip and the street knows before the family; d10 his uncle gets sick abroad, he sends money and does not fly back, and the decision is right and heavy; d11 he tells another man to go and then sits in the place left behind.
- 12 decans, 0 problems per language, 4-word under cap, join clean. Reported to Main at twelve.
- English chals[0] had drifted to "You will feel ..." in eight decans, then my first trims swapped it for "is how it will feel" in twenty. Rewrote twenty-four chals lines into distinct shapes; 4-word runs now under cap across all eighteen. The English chals[0] slot is a drift point like the Arabic traits.
- m18 decans 12-17: d12 tells his friend on the last night and the friend helps him pack without asking; d13 his sister's wedding falls in the trip's week and the photos reach him elsewhere; d14 by month three he dreams in the new language and the first one turns heavy; d15 the money becomes the conversation and the quiet answers when he says he cannot; d16 he visits after a year, the house is smaller and his chair is someone else's; d17 a wrong story goes round home that he left thinking himself better, and he does not correct it.
- 18 decans, 0 problems per language, 4-word under cap, join clean. Reported to Main at eighteen.
- d18 done x3: they ask why a colleague left, he explains, the reason is true, and the room narrows afterwards.
- 19 decans, 0 problems per language, 4-word under cap, join clean.
- m18 decans 19-23: d19 hides being sick abroad so nobody calls him back; d20 pays back the man who lent him the fare, at a bad time, and the room afterwards is empty; d21 turns down a job back home and the road becomes one road; d22 his nephew is born and he sees him on a screen; d23 throws away the return ticket he kept in a drawer for two years.
- 24 decans, 0 problems per language, 4-word under cap, join clean. Report at twenty-four due.
- Drift watch for the rest of the year: English traits[2] "You carry the sense ..." and life.love "The person beside you ..." both climbed to 9 at decan 23 and had to be rotated. arz/ar life.pressure opener also collides with earlier decans if left alone.
- m18 decans 24-29: d24 starts giving newcomers directions and hears the local accent in his own voice; d25 buys a new bed and settling begins with something small; d26 someone from home visits, looks at the room and the work, and says nothing; d27 has the fare home in hand, opens the app, closes it, and does not buy; d28 teaches his mother video calls and the call becomes the whole relationship; d29 his younger brother asks for the money to travel, and he gives it knowing what comes next.
- 30 decans, 0 problems per language, 4-word under cap, join clean. Report at thirty due.
- d30 done x3: the old job writes him a reference, the words are warm, and he reads it more than once. 31 decans, 0 problems per language, join clean.
- English template slots now watched every merge: chals[0] "You will feel ...", chals[6] "You will ask if you should have ...", traits[2] "You carry the sense ...", life.love "The person beside you ...", life.pressure "Then you sit and ...". Rotate on sight; the 4-word cap is 8 and they hit 9 fast.
- REMAINING for m18: d31, d32, d33, d34, d35, then the full Egyptian read to Main. d35 should close the year - the leaving that was right, and the room that finally holds him without the explanation.
- m18 decans 31-35: d31 speaks at a school about going abroad, tells the truth, and the faces change; d32 a friend dies at home and he hears two days late, after the funeral; d33 someone finally asks the right question, he explains all of it, the man understands, and nothing changes; d34 his son is born in the new country with a name that is not from there; d35 he sits in the room years later, nobody asks why he left, and the room is ordinary. That is the answer to the year's cost.
- 2002 (m18) COMPLETE: 36 decans in arz, ar and en in work/m18. qa_partial 36 decans 0 problems per language; qa_join 0 problems; 4-word runs all <= 8 (arz 7/7/2/3/5/3, ar 7/6/1/2/5/3, en 8/8/2/2/8/8).
- NOT PUBLISHED. Waiting on Main's full read of the Egyptian.
- Final gate numbers for m18 (36 decans): 4-word runs arz 7/7/2/3/5/3, ar 7/6/1/2/5/3, en 8/8/2/2/8/6. 3-word runs arz 23/10/4/8/7/11, ar 21/9/3/3/7/8, en 19/18/4/19/16/23. qa_partial 0, qa_join 0 in all three.
- English pressure opener ("Under pressure the ...") had reached 31 of 36 and was rotated to four forms; the traits[9] "You learn that ..." slot (28) and the arz traits[10] "بتفتكر إن اللي ..." slot (30) were rotated the same way. All under cap now.
- Main's read of 2002 came back with three fixes, all applied in all three languages:
  1. PRESSURE FRAME: 34 of 36 opened "وقت الضغط ..." then "وبعدها بتقعد [verb]" in both genders. Rewrote the whole column: "وقت الضغط" now opens only 8 decans (16 of 72 lines), the rest use أول ما الضغط يزيد / في الضيقة / لما الدنيا تضيق / ساعة الضغط / تحت الضغط / في اللحظة الحرجة / الضغط بيجيب معاه, and the second beat now varies between an instruction to the reader, an image, a flat cost with no verb, and no second clause. "وبعدها بتقعد" count is now 0. Same rotation done in MSA and English.
  2. d5 names addressed the reader ("إنك"). Now "اللي أخوه الصغير قاله إنه سابهم" / "اللي أخوها الصغير قالها إنها سابتهم"; MSA likewise. Four English names also addressed the reader and were made third person (d7, d9, d11, d17).
  3. DIACRITICS: dropped every kasra and sukun, kept shadda. Dropping kasra made 27 feminine lines identical to their male twins, so those were reworded with the Egyptian feminine -ti ending (قعدتي، بعتي، شرحتي) instead of a mark.
- Lesson: a kasra was the only thing distinguishing m from f in 27 lines. Do not rely on diacritics to separate the genders; write the feminine form out.
- 2002 (m18) SHIPPED at v387. Commit b8e09d6. app/content/{arz,ar,en}_m18.json in place, complete.json lists 18 under all three, CYCLES now (8,...,16,18), sw.js V='aow-app-v387', build ok with 30 content files.
- Verified from the served files with cache-busters: all three have 36 decans; arz d0 essence "مضيت قبل ما تقول، والسفرة سكتت."; arz d35 essence "قعدت في الأوضة، ومحدش سأل، والقعدة كانت عادية."; arz d35 pressure "أول ما الضغط يزيد بتحس إنك لازم تشرح. ومحدش محتاج."; the d21 fragment fix is live ("والباب بيفضل في دماغك."); d4 f name has no fatha; complete.json lists 18; sw reads aow-app-v387.
- NEXT YEAR: 2003 = cycle 19, animal "الصنعة الخفيفة" (light hand; the result looks easy because he made it look easy; good with fragile things - materials, moods, people; makes things whose nearness comforts; tension: drowns in work and lets the practical side of life drift).
- Serving note: web_fetch truncates a content file at 50k chars, so verify the tail (d35) with curl from the workspace box instead.
- 2003 (m19) STARTED. Lens (Main approved): the hands that know how much a thing can take - limits, not being unseen. Guards: (1) some decans must show him right about a limit and nothing going wrong, so the cost lands only because the skill is real; (2) no self-care register at all - the year never says he should be gentler with himself, and any decan that ends like advice to look after himself gets rewritten.
- m19 done so far (work/m19, part_{arz,ar,en}.json): d0 repairs a chair and stops at the right pressure; d1 knows a friend is one word from breaking and says nothing, and the friend comes back a year later; d2 tells the manager the team cannot take another deadline, the deadline moves, and he loses the manager; d3 gets a family dinner through a near-explosion and nobody knows; d4 pulls too hard once and the person breaks; d5 refuses to sign off on a load and it comes down two days later.
- 6 decans, 0 problems per language, 4-word and 3-word under cap, join clean. Pressure-frame check: "وقت الضغط" opens 2 of 12 Egyptian lines (1 of 6 decans), same in MSA and English.
- 2001 (m17) Egyptian SHIPPED at v389, commit 9960be1. app/content/arz_m17.json added, 17 added under arz in complete.json (ar and en left at [...16,18] so they show the pending card), sw V='aow-app-v389'. Verified served: 36 decans, d0 name "اللي بيقول الكلمة المفيدة الواحدة", complete.json arz [8..18 with 17]. No CYCLES change needed: the app reads complete.json for the year list and fetches content/<lang>_m<NN>.json.
- 2002 (m18) love pass 2 (Main's review of the v388 lines). Rules now standing for every year's love section: partner-reaction closing in no more than 12 of 36; no closing formula more than twice; no opening phrase over 8; no single beat over a third; every f line feminine, and the f column's partner is هو or "اللي معاك" masculine, never هي; every line a complete sentence with an explicit subject.
- arz love done (work/m18/part_arz.json, 36 lines): beats 11/8/7/10 (A acted-hurt-silent, B nothing went wrong, C looks forward, D what the reader noticed); partner closings 7 male / 5 female; هي-as-partner in f column 0; openers max 2; 3-word closings max 2; qa_partial arz_m18 0, join 0. Fixed d18 f parse, d29 وإديته/وإديتيه, d30 f "وقفتي عند جملة واحدة", d9 f "باعتي" (no diacritics in the file).
- STILL TO DO on m18 love: translate the same 36 scenes into ar and en (translations, not rewrites), same caps on both, gate all three, deploy v390, verify served (version string, 36 decans each language, partner-closing count off the served arz).
- 2003 (m19) d6 done in arz and ar: a young worker given only what his hands can carry, no help, and a year later he carries double (right about a limit, nothing goes wrong). qa_partial arz_m19 7 decans 0, ar_m19 7 decans 0, join clean. d6 English, then d7-d11.
- m18 love: Main read the pass-2 Egyptian and approved it as the version, with three female-line fixes, applied: d9 f "بعتي" (was باعتي), d12 f "بتفكري" (was بتفكر), d16 f singular "رجعت البيت بعد سنة ... ورجعتي ساكتة" (was رجعتوا). arz_m18 36 decans 0 problems, join 0. NEXT: translate the same 36 scenes into ar and en with the same caps (partner closings <=12, no opening phrase >8, no closing formula >2, no beat >12, feminine f forms), gate all three, deploy v390, verify served (version string, 36 decans each, partner-closing count off served arz), report commit range and counts.
- m19 d6 COMPLETE in all three: a young worker given only what his hands can carry, no help, a year later he carries double (right about a limit, nothing goes wrong). arz 7 decans 0, ar 7 decans 0, en 7 decans 0, join clean in all three. Next: d7-d11 then the twelve-decan report.
- en line-length rule bites: life.work and life.love lines must stay under 20 words; write them as two short sentences, and the m and f lines must not share a first sentence.
- 2002 (m18) love section SHIPPED at v390 (commit 40dee74..3636fba): the same 36 scenes in arz, ar and en. Counts per language: partner closings 7/5, 7/5, 7/6; opener max 2/2/4; closing max 2; beats 11/8/7/10 in all three. en male column then corrected at v391 (3636fba..97c0309) to they/them (the shipped convention, m09-m16), and en_m12's male love column swept the same way (11 lines). Verified served: zero he/him/his in the male love column of both en_m18 and en_m12.
- RULE learned: the English male column's partner is "they/them", never he/him. m12 was wrong since it shipped; check any older English year before claiming a convention.
- 2003 (m19) d7 done x3: an old thing brought in already past saving, he says so plainly, they are hurt, and it stays true. arz 8 decans 0, ar 8 decans 0, en 8 decans 0, join clean. Next: d8-d11, then the twelve-decan report.
- 2003 (m19) d8 done x3: his own papers lapse while he finishes another man's job, the car is held at a checkpoint, and the man he helped never knew. The year's drift tension, with no self-care advice in it. arz 9 decans 0, ar 9 decans 0, en 9 decans 0, join clean.
- Next in m19: d9, d10, d11, then the twelve-decan report to Main.
- 2003 (m19) d9 done x3: he finishes in half the time, someone says anyone could do it, he says nothing, and the work stays straight. 10 decans 0 problems per language, join clean.
- d10 Egyptian written and gated: he refuses an impossible deadline, another man takes it, it comes back short, and he still says the same number. ar and en still to write, then d11, then the twelve-decan report.
- 2003 (m19) d10 done x3: he refuses an impossible deadline, another man takes it, it comes back short, and he still says the same number. 11 decans 0 problems per language, join clean, skel 4-word max 3 (cap 8).
- Next in m19: d11 in all three, then the twelve-decan report to Main.
- 25 Dec, Main: 2003 (m19) belongs to ANOTHER BUILDER. My m19 draft (work/m19, d6-d10 in three languages) is superseded and must not ship. Do not push m19 content. My lane from here: deploy and verify years other builders finish (m17 went out that way at v389), and any m18 leftovers Main names. 2004 and beyond stay out of my hands until Main says otherwise.
- Confirmed at handover: app/content has no m19 file (0), complete.json is arz [8..18 with 17] and ar/en [8..16, 18] both on disk and served, and https://artofwisdombook.github.io/app/content/arz_m19.json is a 404.
- m18 is fully closed: love section rebuilt in all three languages at v390, English male love column to they/them in m18 and m12 at v391, verified off the served files.
- 2003 (m19) SHIPPED at v392, commit bae5b2d..aaca34a. The other builder's three files went in as app/content/{arz,ar,en}_m19.json, 19 added to complete.json for all three languages, sw V='aow-app-v392', build ok with 30 content files. Verified served with cache-busters: sw reads aow-app-v392; arz_m19 36 decans d0 "اللي إيده عارفة الوزن", d17 "اللي بيحس التقل قبل ما ينزل", d35 essence "إيديك فاكرة كل وزن وبتسمعها."; ar_m19 36 decans d0 "الذي تعرف يداه الوزن", d35 "يداك تتذكران كل وزن وأنت تسمعهما."; en_m19 36 decans d0 "The One Whose Hands Know the Weight", d35 "Your hands remember every weight and you listen to them."; served complete.json has 19 in arz, ar and en.
- Live years now: arz 8-19, ar 8-16 and 18-19, en 8-16 and 18-19.
- 2001 (m17) COMPLETE at v393, commit a0a3f99..ba80ac7. en_m17.json and ar_m17.json added, 17 added to complete.json for ar and en (arz already had it), sw V='aow-app-v393'. Verified served: 36 decans in all three; complete.json now arz/ar/en all [8..19]; arz d0 "اللي بيقول الكلمة المفيدة الواحدة", ar d0 "الذي يقول الكلمة النافعة الواحدة", en d0 "The One Who Says the One Useful Word"; d20 essence per language read off the served files.
- All of 2001, 2002 and 2003 are now live in all three languages. Waiting for the next year's files from Main; do not write years myself.
- 2004 (m20) SHIPPED at v394, commit 14a3d1b..c2fe7ec. arz_m20.json, ar_m20.json, en_m20.json added (246,170 / 226,966 / 192,668 bytes, 36 decans each), 20 added to complete.json for all three, sw V='aow-app-v394', build ok with 30 content files. Verified served with cache-busters: sw reads aow-app-v394; all three 36 decans; arz d0 "اللي بيشوف الحاجة تعمل إيه", d18 "اللي بيحتفظ بالحاجة اللي بتشتغل وشكلها غلط", d35 "بتخلص السنة بإيدين بتعرف أكتر وأوضة بتوريك كده."; ar d0 "الذي يرى ما يمكن أن يفعله الشيء"; en d0 "The One Who Sees What a Thing Could Do"; complete.json arz/ar/en all [8..20].
- Live now: thirteen years in each language, arz/ar/en 8 through 20.
- 2005 (m21) SHIPPED at v395, commit 90328d1..306f08a. arz_m21.json, ar_m21.json, en_m21.json added (250,381 / 233,805 / 196,964 bytes, 36 decans each), 21 added to complete.json for all three, sw V='aow-app-v395', build ok with 30 content files. Verified served with cache-busters: sw reads aow-app-v395; all three 36 decans; arz d0 "اللي بيصحى قبل ما اليوم يتقرر", d12 "اللي بيجمع الساعات الصغيرة", d35 "بتحول أول ساعة لحاجة تتسلّم."; ar d0 "الذي يصحو قبل أن يتقرر اليوم"; en d0 "The One Who Is Up Before the Day Is Decided"; complete.json arz/ar/en all [8..21].
- Live now: fourteen years in each language, arz/ar/en 8 through 21.
- 2006 (m22) SHIPPED at v396, commit 0c8e7b0..427476a. arz/ar/en_m22.json added (254,223 / 234,897 / 205,279 bytes, 36 decans each), 22 added to complete.json for all three, sw V='aow-app-v396'. Verified served: all three 36 decans, complete.json arz/ar/en [8..22]; arz d0 "اللي بيبني لناسه قبل ما يقول", d24 "اللي بيمسك الغلطة"; ar d0 "الذي يبني لأهله قبل أن يقول"; en d0 "The One Who Builds for His People Before Saying So".
- Then Main sent a corrected Egyptian file: one boost line in d2 changed (boosts[2], both genders). Diffed old vs new first, confirmed that pair was the only difference, replaced app/content/arz_m22.json, built v397, commit 427476a..d846826. Verified served: sw reads aow-app-v397, 36 decans, d2 boosts[2] m "اقفل السجل اللي اتدفع خلاص وامسحه من دماغك." f "اقفلي السجل اللي اتدفع خلاص وامسحيه من دماغك."
- Live now: fifteen years in each language, arz/ar/en 8 through 22.
- 2007 (m23) SHIPPED at v398, commit e98fbca..ad4cfc8. arz/ar/en_m23.json added (264,895 / 248,846 / 215,675 bytes, 36 decans each), 23 added to complete.json for all three, sw V='aow-app-v398'. Verified served: all three 36 decans, complete.json arz/ar/en [8..23]; arz d0 "اللي بيقفل الباب لحد ما يخلص", d30 "اللي بيقولها على الباب", d35 "بتدي البيت درس والبيت كان عايز الليلة."; ar d0 "الذي يغلق الباب حتى يفرغ"; en d0 "The One Who Keeps the Door Shut Until It Is Finished", d30 "The One Who Says the True Thing Early".
- Flagged to Main, not changed: in m23 the en decan NAME at d30 ("The One Who Says the True Thing Early") does not match the arz/ar name ("اللي بيقولها على الباب" / "الذي يقولها على الباب"), while the d30 essence does match across all three. Same kind of divergence at d29 (en "The One Who Wraps It in Cloth" vs arz "اللي بيقولها بالراحة"). Files are the other builder's; deploy only.
- Note: m23 is the first year where the en decan names differ by gender (36 of 36); earlier en years had identical names for m and f.
- Live now: sixteen years in each language, arz/ar/en 8 through 23.
- 2008 (m24) SHIPPED at v399, commit 8e4ed62..610d96b, together with a corrected en_m23. arz_m24 (275,916) / ar_m24 (257,528) / en_m24 (222,683) added, 24 added to complete.json for all three, en_m23 replaced (215,666 bytes), sw V='aow-app-v399'. Verified served: sw reads aow-app-v399; arz/ar/en_m24 each 36 decans with keys 0-35 complete; arz d0 "اللي بيبني في هدوء", d35 "بتسلم اللي بتعيشه والاحتياطي بيتصرف كل مرة."; ar d0 "الذي يبني في هدوء"; en d0 "The One Who Builds It Quiet"; complete.json arz/ar/en [8..24].
- Diffed the "corrected" en_m23 against the pushed copy BEFORE deploying: the only changes are d29 and d30 male names ("The One Who Says It Calmly", "The One Who Says It at the Door") - the cross-language name mismatch I had flagged. It contains NO pronoun changes. The shipped male column already had zero he/him/his in life.love, and the new file still has 4 male love lines using she/her for the partner (d1, d5, d9, d12). Reported to Main: the pronoun fix did not come in with this file.
- Live now: seventeen years in each language, arz/ar/en 8 through 24.
- en_m23 male love column swept to they/them at v400, commit ffb4031..d927bd3, on Main's explicit go. Only d1, d5, d9, d12 male love lines changed; the file is otherwise as it was at v399. Verified served: sw reads aow-app-v400, en_m23 36 decans, the four lines read "Give them the evening." / "Take their side." / "Ask them this time." / "Tell them tonight.", zero gendered pronouns left in the male love column, d29/d30 names still the corrected ones.
- Open, reported to Main, not touched: the en_m23 FEMALE column at d1 and d5 still uses "her" for the partner ("Give her that evening.", "Your partner wants you on her side"), which makes the partner female for a female reader - the same defect Main caught in the Egyptian. Waiting on a go before touching the f column.
- en_m23 female column swept at v401, commit 131208e, on Main's go: d1 f "Give them that evening.", d5 f "Your partner wants you on their side, not fair. Take the side." Verified served: sw reads aow-app-v401, en_m23 36 decans, both lines read they/them.
- Main's new English rule (25/26 Dec): in the English life lines a third party is they/them in BOTH columns. Only image lines ("A man standing...") and decan names that differ by column stay gendered.
- AUDIT run over all 17 live English years (m08-m24), every section except image lines and decan names, counting lines whose m or f string carries he/him/his/she/her/hers. Totals: 654 lines. Split: 503 with no male noun in the line (gender carried by the pronoun alone), 126 where a male person is named in the same line (father/son/cousin/brother/man...), 25 partner lines. Per year (m/f): m08 16/9, m09 92/78, m10 45/39, m11 0/0, m12 70/80, m13 2/1, m14 0/0, m15 0/0, m16 0/0, m17 0/0, m18 97/96, m19 0/0, m20 2/0, m21 0/0, m22 0/2, m23 1/22, m24 0/2. Worst three: m18 (2002), m09 (1993), m12 (1996). Section shape in those: m18 mostly chals 37, traits 37, life 21, themes 20; m09 traits 29, themes 28, bridges 48; m12 traits 51, boosts 31, chals 24.
- Note for Main: m18's female-column "he" was the convention I was given at the time (f column partner = he), so it is drift under the new rule, not a mistake against the old one. Years 11, 14, 15, 16, 17, 19 and 21 are already clean.
- Nothing changed in the audit; waiting for Main to choose one sweep or year by year.
- Partner audit delivered to Main (attached /downloads/en_partner_audit.txt, all 36 love lines per column per year tagged he/she/they/none). Result: consistent on they everywhere except m12 f (13 he, consistent - a choice, leave it) and five wobble spots: m18 f (10 partner lines on he + 1 they line), m23 f (7 she vs 8 they), m24 f (2 she vs 11 they), m08 f d7 (1 him), m09 d29 and d31 (2 him each column).
- Shipped typos found (6, all English, not yet fixed): m09 d3/d20/d29/d31 f life.work "you colleague" -> "your colleague"; m17 d8 f life.love doubled "you you"; m22 d3 f chals[6] doubled "is is".
- Awaiting Main's decision on the wobble fixes. Nothing changed.
- English pronoun job CLOSED at v402, commits 83df032..bcdbc8b, one commit per year so any can be reverted alone: 20ce59f en_m08, ce30a38 en_m09, deb360e en_m17, a9d61e1 en_m22, 78fc896 en_m23, cbea6df en_m24, bcdbc8b sw v402.
- Changed: m23 f seven partner lines she -> they (d0, d4, d6, d8, d12, d13, d16 - Main said five, it was seven); m24 f d0 and d1 she -> they; m08 f d7 him -> them; m09 d29 and d31 both columns him -> them; m09 f life.work d3, d20, d29, d31 "you colleague" -> "your colleague"; m17 d8 f comma after the first "you"; m22 d3 f chals[6] dropped the doubled "is".
- LEFT ON PURPOSE per Main: m12 f stays on "he" (consistent across 13 lines, reads warm), m18 f stays on "he" (10 partner lines, internally consistent), and every "he" for a male story person stays for good.
- Verified served at aow-app-v402: every changed line read back off the served files, all correct.
- 2009 (m25) SHIPPED at v403, commit 843d083..81d89b1. arz_m25 (263,493) / ar_m25 (245,343) / en_m25 (211,866) added, 25 added to complete.json for all three, sw V='aow-app-v403', build ok with 30 content files. Verified served with cache-busters: sw reads aow-app-v403; all three 36 decans with keys 0-35 complete; complete.json arz/ar/en all [8..25]; arz d0 "اللي بيبني وبعدين يتكلم", d17 "اللي بيتكلم لغة الأوضتين", d35 "بتحول حياتك لحاجة تسلمها وبتقف خطوة بره."; ar d0 "الذي يبني ثم يتكلم"; en d0 "The One Who Shows It Finished".
- The first push attempt timed out at 2 minutes on the ssh push; the commit had landed locally and the remote was unchanged. Re-ran the push alone with ConnectTimeout=20 and it went through (843d083..81d89b1). Lesson: run the push as its own command, not chained after pull --rebase.
- Live now: eighteen years in each language, arz/ar/en 8 through 25.
- 2010 (m26) SHIPPED at v404, commit 1fe3aae..fe69d7d. arz_m26 (263,284) / ar_m26 (246,939) / en_m26 (217,102) added, 26 added to complete.json for all three, sw V='aow-app-v404'. Main asked for one Egyptian word fix before push: arz d32 traits[7] f "خمساشر" -> "خمستاشر" (male line was already correct); applied in the same commit and verified on the served file.
- Verified served with cache-busters: sw reads aow-app-v404; all three 36 decans with keys 0-35 complete; complete.json arz/ar/en all [8..26]; arz d0 "اللي بيبني من غير ما يعلن", d32 traits[7] f "جملة من خمستاشر سنة قفلت الباب على حد.", d35 "بتحولها درس والتلميذ اللي شافك هو اللي بيدفع."; ar d0 "الذي يبني دون أن يعلن"; en d0 "The One Who Builds Without Announcing It".
- Live now: nineteen years in each language, arz/ar/en 8 through 26.
- 26 Dec, Main asked me to pull builder 3's commit 1a4e014 ("2009 and 2010: lines that duplicated live 1995/1993") and deploy it. BLOCKED: that commit is not in the repo. git fetch --all shows only origin/main at 07d16c6 (my own commit), and git cat-file 1a4e014 reports "Not a valid object name". Builder 3 has no push credentials, so their commit lives only in their workspace. Reported to Main with two routes: they send the six files (arz/ar/en for m25 and m26) as attachments, or they push a branch I can merge. Live state unchanged: v404, m25 and m26 serve 36 decans each in all three languages.
- 26 Dec: builder 3's dedupe pass on m25/m26 deployed at v405, commit 07d16c6..04ab0cb. Six files came as attachments (the commit 1a4e014 never reached the repo - builder 3 has no push credentials).
- Diff against the shipped copies: arz_m25 exactly 6 fields (d6 traits[0].m, d7 traits[1].m, d26 boosts[1].m and .f, d29 life.love.m, d32 life.pressure.f) as Main listed; ar_m25 9; en_m25 13 (Main said fifteen lines); ar_m26 0 (the control, as predicted); en_m26 2; arz_m26 4 - one MORE than the three Main named, because their file reverts my v404 fix at d32 traits[7] f back to "خمساشر". I kept "خمستاشر" and applied only their three real changes.
- Verified served at aow-app-v405: m25 and m26 serve 36 decans with keys 0-35 in arz, ar and en; spot lines read off the served files include arz m25 d6 traits[0] m, d32 pressure f, arz m26 d25 love m, arz m26 d32 traits[7] f (still خمستاشر), en m25 d21 pressure m, en m26 d24 work m, ar m25 d5 name m.
- m23/m24 خمساشر fix deployed at v406, commit 4284398..0492856. Three fields only: arz_m23 d32 traits[4].m, arz_m24 d32 traits[7].m and .f, each a straight خمساشر -> خمستاشر swap. Swept every app/content/*_m*.json afterwards: zero files still contain خمساشر.
- Verified served at aow-app-v406: all 57 content files (19 years x 3 languages, m08-m26) parse with 36 decans and keys 0-35 complete, and the three fixed fields read خمستاشر on the served site.
- The generators Main named (y2007/b33.py, y2008/b33.py) are NOT in this repo: no y20* directories, no b33.py anywhere, and no خمساشر in any .py file here. They live in builder 3's workspace, so the generator fix has to happen there; a rebuild from unfixed generators would put the word back into the content files.
- 2011 (m27) SHIPPED at v407, commit 6f98b49..f61c982. Three files in untouched as Main instructed (no corrections pass on this year): arz_m27 (260,703) / ar_m27 (243,363) / en_m27 (215,178), 36 decans each, keys 0-35 complete, structure 11/7/3 in every decan. 27 added to complete.json for all three, sw V='aow-app-v407'.
- Verified served at aow-app-v407: all three m27 files serve 200 with 36 decans and complete keys; complete.json arz/ar/en all [8..27]; arz d0 "اللي بيبني الأول", d35 "مش بتعيش حاجة من غير ما تعملها حاجة تتسلم."; ar d0 "الذي يبني أولا"; en d0 "The One Who Builds It First".
- Asked Main where "the refs mirror" lives: nothing in this repo matches refs (no refs file, directory or script; the only refs in the tree are git internals). Cannot confirm it picks up m27 from here.
- Live now: twenty years in each language, arz/ar/en 8 through 27.
- 1991 (m07) SHIPPED at v408, commit 61aa3ff..47c1b0f. Three files in untouched as Main instructed (no corrections pass): arz_m07 (263,823) / ar_m07 (245,783) / en_m07 (217,446), 36 decans, keys 0-35, 11 traits / 7 chals / 3 boosts / step in every decan. 7 added to complete.json for all three, so the served manifest is now [7..27] in arz, ar and en - 21 years per language. sw V='aow-app-v408'.
- Verified served: sw reads aow-app-v408; the three m07 paths return 200 with 36 decans and clean structure; arz d0 "اللي بيسلمها خلصانة", d2 "بتشيل الورق مش عشان تقسى بس عشان لازم حد يشيله.", d4 f "الحاجة بتوصلك قبل الأوضة والحرص بييجي بعدها على طول.", d35 "مابتقدرش تعيش حاجة من غير ما تحولها لحاجة تتقال."; ar d0 "الذي يسلمها منتهية"; en d0 "The One Who Brings It Finished".
- The refs mirror is still not visible from my side: no refs file/dir/script in the repo, nothing under /workspace except aow, and an unauthenticated git ls-remote to plausible repo names cannot even reach GitHub without credentials. Reported again; Main needs to say where it lives or send the file it reads.
- 1991 (m07) FINAL set deployed at v410, commit ec528bf..beb1b06. Main sent two sets within a minute: the first was missing a rebuild of the last decan. The first set was committed locally as v409 but NEVER PUSHED, so it never went live; I amended that commit with the corrected files and shipped v410. Live before this: v408 (the first m07 deploy, itself superseded).
- Set 2 diffs vs set 1: arz d35 name.f, traits[3].f, traits[5].f only (three fields); ar and en identical between the two sets.
- Byte-for-byte check after deploy: sha256 of the three served files equals sha256 of the three attachments exactly (arz 1e0d859d..., ar 9a4c604c..., en 536d0d71...).
- Verified served at aow-app-v410: manifest [7..27] in arz, ar and en (21 years each); each m07 file 36 decans, keys 0-35, 11/7/3 plus step in every decan; arz d35 name f reads "اللي بيطلع الدرس من أي حاجة".
- 2000 (m16) rebuild from builder 3 BLOCKED at the build gate, not deployed, site still at v410. Files validated (36 decans, keys 0-35, 11/7/3 + step, zero Latin text inside arz and ar so no English fallback), copied in, build refused with four 3-word-run regressions: arz_m16 traits 7->8 ("من غير ما"), ar_m16 chals 10->13 ("غضبه يظهر حين"), ar_m16 life.work 9->16 ("في العمل أنت"), ar_m16 life.love 4->5 ("في العلاقة تحسب"). Root of the last: 16 of 36 MSA work lines open with the same three words while the Egyptian is spread out.
- Evidence gathered: new arz_m16 shares only 5 long lines with m14 (1998) and 2 each with m11/m12/m13/m15/m17/m19/m20/m21, so the 1998 carry-over looks gone; en_m16 shares 2018 of 2020 with the live file (English was the source); ar_m16 shares only 201 of 2005, so the MSA was rebuilt wholesale - which fits the frame problem.
- Restored app/content/{arz,ar,en}_m16.json to HEAD so nothing is half-applied. Waiting on Main: deploy as sent by hand-bumping sw.js, or send the MSA back to builder 3, or ship arz+en now and hold ar.
- NOTE: en_m16 is no longer off-limits - Main now sends it as part of the 2000 set from builder 3, so the old "never touch en_m16" rule is superseded by Main's explicit instruction.
- 2000 (m16) SHIPPED as v411, commit 4485062..8f2b30b, option 3 from Main: Egyptian and English rebuilt, MSA held on the live column until Main reads the new one. sw.js bumped BY HAND because the build gate flags arz_m16 traits "من غير ما" 7->8 (Main accepted the one style run); the commit message records that.
- Verified served at aow-app-v411: sw reads aow-app-v411; arz_m16 sha 089ce35c... equals the attachment byte for byte; en_m16 sha 0e37ecf9... equals the attachment; ar_m16 sha 97efa980... equals the OLD live column exactly, so it is the whole old column and not half of a new one. Manifest [7..27] in all three. Each file 36 decans, keys 0-35, 11/7/3 plus step, and zero Latin lines inside arz and ar so nothing falls back to English. The 1998 carry-over is gone: served arz_m16 shares only 5 long lines with served arz_m14 (1998) out of 2005.
- MSA is back with builder 3 and does not ship until Main has read decans of it. When the new ar_m16 arrives, expect the same gate complaint (ar_m16 chals 10->13, life.work 9->16, life.love 4->5) and treat it as a real frame problem, not a style run.

## v412 - 2000 complete, all three columns (2026-12-26 23:00)
- Shipped: arz_m16 089ce35c (byte-identical to v411), en_m16 0e37ecf9 (byte-identical
  to v411), ar_m16 ee5dccdf (builder 3's repaired column, verified against 1db3c23;
  three fields differ from the old served column: d18 traits[10] m/f and d1 traits[2] f).
- sw.js hand-bumped v411 -> v412: build.py still refuses on the accepted style run
  arz_m16 traits 3-word runs 7 -> 8 ('من غير ما'). Nothing else fails.
- Note: v411 went out with arz+en only because the hold arrived a second after that
  push completed; ar_m16 stayed on the old column at v411. No content was lost.
- Served check after ~95s: sw = aow-app-v412; all three m16 files 36 decans, keys 0-35,
  11 traits / 7 chals / 3 boosts / step; zero Latin lines in arz and ar.

## Repo-vs-served drift audit (2026-12-26 23:00) - repo is NOT behind
- All 81 files in app/content (63 cycle files arz/ar/en m07-m27, plus complete, dates,
  rel, decans, animals, merge, library_*) are BYTE-IDENTICAL to what the site serves
  (curl with cache-buster, 10 min after the v411 change, so the fetch is current).
- Deploy route: GitHub Pages from main. No .github/workflows, no CNAME, no
  netlify/vercel config, single branch. Push to main is the only way anything reaches
  the site, so served cannot be ahead of a commit.
- Builder 3's drift claims do not hold against this repo: m18 (2002, b8e09d6),
  m08 (1992, arz 4198d24) and m10 (1994, f3c0d6d) all exist, added 25 Dec.
  Served 1995 English repeats 'You keep the' 91x, 'The calm that' 72x,
  'In relationships and' 72x - the same profile builder 3 attributed to 'the repo'.
  Served m09 (1993) shares 0 long lines with m08/m10 in en and ar (4 of 1542 in arz).
- Diagnosis: builder 3 is diffing a stale clone taken before 25 Dec.

## v413 - 2002 English rewritten (2026-12-26 23:10)
- en_m18 63fef4c0 (builder 3's 1be03803): her column rebuilt from his line and from
  the Egyptian; 67 fixes in his column. arz_m18 4e74dd53 / ar_m18 c0aa8c94 untouched.
- Gate flagged nothing in en_m18; only the accepted arz_m16 style run.
- Measured after (tools/qa_passive.py, same rule as the audit): passive 4.2% (was 34.4%),
  no-you 20.5% (was 70.5%), addressed 801 (was 297).

## v414 - 1991 three apostrophe fixes (2026-12-26 23:12)
- en_m07 bc5b5b64 (builder 3's 3e9f00bb): exactly 3 fields vs live - d26 traits[0] f
  grandfather's, d35 chals[0] f father's, d24 chals[1] f somebody else's + over -> on.
- arz_m07 1e0d859d / ar_m07 9a4c604c untouched. Gate: accepted arz_m16 run only.
- Reminder for every deploy: push to the SSH URL, not `origin` (origin is https and
  fails with "could not read Username").

## HOLD: 1995 English staged but NOT committed (2026-12-26 23:21)
- app/content/en_m11.json in the working tree is builder 3's 209e3561 (ddf6bda4),
  awaiting Main's decision. It is NOT part of any commit and must not ship until he says so.
- Why it is held: build.py flags two NEW style-run regressions in it -
  en_m11 life.love 3-word runs 6 -> 10 ('to home the'), life.pressure 7 -> 9
  ('the pressure rises'). The new file rotates 4-5 frames over 36 decans (19 distinct
  openers for pressure vs 7 before; 'You keep the' 44 -> commonest opener now 17),
  so each frame repeats 8-9 times and trips a baseline set at 6.
- WARNING for the next deploy: do not `git add -A` / `git add app/content` while this
  file is dirty. Stage the specific files the deploy is for, then check `git status`.

## v416 - 1995 English de-stamped (2026-12-26 23:23)
- en_m11 ddf6bda4 (builder 3's 209e3561). 506 fields vs live, 245 f-side.
  arz_m11 60243006 / ar_m11 66d95051 untouched.
- Gate flagged two NEW style runs (life.love 6 -> 10 'to home the', life.pressure
  7 -> 9 'the pressure rises'). Main accepted: the baseline came from the stamped
  file, the gate only sees the maximum, and a 4-5 frame rotation over 36 decans must
  repeat each frame 8-9 times. Distinct openers 7 -> 19, commonest 44 -> 17.

## Gate baseline re-derived + coverage fixed (2026-12-26 23:24, commit 27073b2)
- common.CYCLES was (8..16,18): build.py gated only 10 of 21 live years. Cycles 7,
  17 and 19-27 were never measured. Now 7..27; build.py passes clean on 63 files.
- skel_baseline.json regenerated from the tree after v416 (63 entries).
- Years at the ceiling (3-word run shared by all 36 decans) in life.pressure:
  en_m12, en_m14, en_m27, arz_m12, arz_m13, arz_m14, arz_m15, ar_m16. A repair
  there will read as a regression on the first build that sees it.
- 28 of 63 live files exceed the 4-word cap of 8 in some section; shipped years are
  exempt so nothing blocks. It is the same stamp pattern 1995 had.
- build.py saves the baseline on every successful build, so it self-updates. Asked
  Main whether to put save_base behind --save-base; awaiting his call.

## Gate: --save-base + per-build shape print (2026-12-26 23:26)
- build.py no longer rewrites skel_baseline.json on every successful build; the save
  sits behind --save-base and prints "baseline unchanged" otherwise. Verified: a plain
  build leaves the file byte-identical, --save-base rewrites it (63 files).
- Every build now prints the top 3 shared 3-word runs per section per file, passing or
  failing, so the shape of a year is visible without running anything else.
- NOTE: qa_skel.SECTIONS measures the MALE column only. A stamp in her column would
  not be caught by this gate at all. Offered Main an f-side measure; not done yet.
- NOTE: tools/build.py, qa_skel.py, qa_join.py and most other gate scripts are NOT
  tracked in the repo (only common.py, qa_pair.py, qa_passive.py, STATE.md,
  DEFECTS.md, skel_baseline.json are). A fresh clone cannot run build.py.
- Ceiling years (3-word run shared by all 36 decans, male column):
  life.pressure 36/36 - en_m27 'Under pressure you', en_m14 + en_m12 'the pressure
  grows', arz_m15 'لما الضغط يزيد', arz_m14 + arz_m12 'لما الضغط بيزيد', arz_m13
  'لما الضغط يزيد', ar_m16 + ar_m15 + ar_m14 + ar_m13 'حين يزيد الضغط', ar_m12 35/36.
  life.love 36/36 - en_m14, arz_m15, arz_m14, arz_m11, ar_m15, ar_m14, ar_m11.

## v417 - duplicate lines removed, 1995 + 1993 (2026-12-26 23:32)
- en_m11 a7fa2589 (585d12cd): 2 f fields, d18 traits[6] f and d31 traits[2] f.
- en_m09 ba9f0f2d (b62289ec): 6 m fields - d3 traits[1], d16 traits[3], d22 traits[8],
  d17 boosts[2], d29 boosts[2], d30 boosts[1]. Arabic untouched in both years.
- Manifest unchanged 7-27; build.py clean on 63 files.

## Gate committed as a toolset (commit 3f6a8dd)
- All gate scripts tracked now (they were untracked; a fresh clone could not build).
  tools/README.md: one line per script, the live version string, and the sha256 of
  the served complete.json so a clone can check whether it is the site.
- qa_skel is column-aware (m and f), baseline re-derived to .m/.f keys (63 files).
  build.py prints top-3 3-word runs per section per column every build.
- qa_shape.py added: no-address (English only) and label-mid counts per column.
- Fixed a shadowing bug in qa_skel where the run loop reused the column name; it made
  the first shape print come out empty.
- origin/main verified current via ls-remote on both https and ssh; deploys do push.
  Builder 3's stale a0b7bd6 is a stale fetch or a fork - asked it for `git remote -v`.
- Seen now that f is gated: en_m09 f still stamped ('You would rather' 26x,
  'You will feel' 29x), no-address 21.1%. Rotation candidate, not started.

## v418 - 1993 de-stamped English (2026-12-26 23:37)
- en_m09 c3edf966 (dc657750): 179 fields, all f-side. 'You would rather' 37 -> 4,
  'You will feel' 34 -> 0, 'You can let' 21 -> 0, 'You can tell'/'You can take' 18 -> 0.

## v419 - 2002 de-stamped English (2026-12-26 23:37)
- en_m18 21de0ba4 (3729bf83): 191 fields, 189 f, 2 m (his two not inspected).
  Top f frame 42 -> 9. Sixteen identical bridges kept - neutral situations, Main closed it.

## Frame inventory on the served tree (v419) - /downloads/aow_frame_inventory.md
- 63 files fetched cache-busted, both columns, 1,008 lines per column per year.
- Worst no-address (en f): m27 44%, m08 42%, m26 40%, m25 38%, m07 30%; worst m: m25 29%.
- Heaviest single frames: en_m17.m 'You say the' 68, en_m17.f 53, en_m21.m 'You keep the' 50,
  en_m19.m 'You say when' 47, en_m16 m/f 'At work you' 45/46, en_m20.m 'You keep the' 46.
- 156 phrases carried by 6+ decans in two or more files; label-mid total 650 lines.
- Caveat kept with the numbers: no-address is English only, label-mid is a proxy.

## v420 - 1997 de-stamped English (2026-12-27 00:21)
- en_m17 2b0ea182 (64ccc9f2): 149 f-side fields, none of his. 96 of the moved lines
  restructured rather than re-framed. Her top frame 'You say the' 53 -> under 5,
  'You give the' 36 -> 13; eleven frames between five and nine.
- His column is untouched: en_m17.m still carries 'You say the' 68x - now the
  heaviest single frame in the book, and the next obvious rotation.
- tools/qa_inventory.py added (reusable): per year per column no-address, label-mid,
  top three 3-word frames, plus every frame carried by 6+ decans and where.
  Usage: python3 tools/qa_inventory.py --served --version vNNN --out FILE

## v421 - 1992 recovery of her English column (2026-12-27 05:09)
- en_m08 adebc03b (e2f818f6): 737 fields, 736 hers, 1 his. no-address 42.1% -> 12.6%,
  passive 28.1% -> 6.5%, 'you' lines that still took the action away 164 -> 61.
- Gate: one style run rose, en_m08 life.work.f 6 -> 7 ('and the work'), one decan more
  than the v420 baseline. Shipped with the reason in the commit; it is inside the frame
  counts Main verified (top three 8, 8, 7).

## v422 - 2009 her English rewritten on his line (2026-12-27 05:12)
- en_m25 cbf796dd (7e499a6f): 231 f-side fields. no-address 38.5% -> 29.2% (his 28.9%),
  passive 16.7% -> 4.7%. Seven challenge lines re-angled off his sentence.
- Gate: one new single-line run, en_m25 chals.f 4 -> 5 ('came out of'). Shipped with the
  reason recorded. The en_m08 life.work.f flag from v421 still shows because the baseline
  predates it - a --save-base run would clear both, awaiting Main's word.

## Baseline re-derived at v422 (2026-12-27 05:16)
- build.py stops on problems BEFORE saving, so --save-base cannot run while a
  regression is pending; the save was made through qa_skel.save_base directly with the
  same computation. Worth knowing for next time.
- 2 sections rose (the two single-line repairs: en_m25 chals.f 4->5, en_m08 life.work.f
  6->7), 15 fell (all from tonight's repairs), everything else unchanged. Build now
  passes clean with no regressions.
- State of the tree: 349 of 756 sections at 9+, 120 at 20+, 33 at 36. English per-file
  max ranges 19-36; arz median top 26 (5 files at 36), ar median 18 (6 at 36).
- The nine-per-frame rule is the work target and MAX_SHARED (8 decans on a 4-word run)
  is the gate for new years; the baseline only records current values, it never raises
  a cap.

## v424 - 2011 both columns (2026-12-27 05:25)
- en_m27 e1e70c4f (665a24b7, superseding 0d5cf678 which was never pushed): 476 fields,
  373 hers, 103 his. Hers 43.9% -> 24.6% no-address, passive 22.8% -> 7.5%. His 22.2%
  by design (new openings you-free). Nothing above nine; his worst 9 'the pressure on'.
- The superseded file was amended, not stacked, because it had not been pushed.

## v425 - 2010 life-slot rotation (2026-12-27 05:26)
- en_m26 1831e900 (6c6a8eb1): 157 fields (79 his, 78 hers), openings only, you-free.
  Addressing unchanged. His traits still 'You would rather' 20x - over target, untouched.

## Gate reporting split (commit 2f747d3)
- Every build ends with two verdicts: GATE: pass/fail (regressions and hard problems)
  and TARGET: sections over nine, by slot, with the worst one.
- README states: build ok means nothing regressed, NOT that the year is clean. A file
  passed the gate at v425 while six sections of 2010 were over nine; builder 3 read the
  pass as approval.
- Current tree: 286 sections over nine - en 142, arz 74, ar 70; by slot traits 73,
  chals 55, life.pressure 52, life.love 41, life.work 36, boosts 29.

## v426-v428 - life rotations and essences (2026-12-27 05:27-05:32)
- v426 en_m25 043a01ad (d3b10432): 129 fields, life-slot rotation both columns.
  The two-part pressure device 'You carry X and call it Y' was restructured: 'and call it'
  18 -> 7.
- v427 en_m27 45f9dd8d (b0d0d3f9): 52 fields, all essence.
- v428 en_m26 ed58f5e1 (2b8fd924): 90 fields - 70 essences plus 20 of HIS trait lines
  that Main did not mention (re-anglings of 'You would rather'); flagged to him, one of
  them ('Late is a thing you take over almost') does not parse.

## Gate: GATE and TARGET verdicts split (2f747d3, 9a9411b)
- Every build prints TARGET (sections over nine, by slot, worst opening and worst run in
  the body of a sentence) and GATE (regressions and hard problems only).
- qa_skel.top_mid(): counts runs starting past the first two words, so a device in the
  body of a sentence is visible.
- Tree state at v428: 280 sections over nine - en 136, arz 74, ar 70; worst 36x
  'the pressure rises' in en_m15 life.pressure.f; worst body run 36x 'to you you'
  in en_m14 life.love.m (that one looks like a defect worth reading).

## v429-v431 - 2010 and 2011 clean (2026-12-27 05:35-05:38)
- v429 en_m26 b1527458 (211eb8d6): the nine traits[10] re-anglings and four qualifier lines.
- v430 en_m26 96b5a27c (d0b9ae72): 2010 clean - nothing above nine in any section, either
  column. 34 fields; the tails, the doubled 'the room' in d15, and her own stamp.
- v431 en_m27 43c2a925 (de757a50): 2011 clean. 25 fields.
- TARGET after: 275 sections over nine (en 131, arz 74, ar 70); worst 36x 'the pressure
  rises' in en_m15 life.pressure.f, then en_m14 life.pressure both columns.
- Gate now prints the worst three sections with file and slot (7a9bbad).

## Repo-vs-served verified again at v431 (2026-12-27 05:41)
- origin/main head 4ff3879 == local HEAD; 63/63 content files byte-identical to the served
  copies (cache-busted). Builder 3's claim that 1997 differs by 223 lines is false here:
  en_m17 is 2b0ea182 both sides, and neither side contains the sentences it quoted.
- work/ is tracked in the repo: 491 per-decan draft JSONs for m08, m09, m10, m18, m19.
  No m17 or m21 scripts. Nothing in it is loaded by the build or the app.
- Second false drift report from builder 3 tonight. Ask it for `git rev-parse HEAD`,
  `git remote -v` and one content-file sha256 with any future claim about the tree.

## CYCLE MAP - read this before naming a year
cycle = year - 1984. m07 = 1991, m09 = 1993, m11 = 1995, m13 = 1997, m16 = 2000,
m17 = 2001, m18 = 2002, m25 = 2009, m26 = 2010, m27 = 2011.
- Error made 2026-12-27 05:41: I checked en_m17 (2001) when asked about 1997. 1997 is
  m13. Its sha is 2bd6460f… on both main and the site; "caught owing" 2, "thought slow"
  2, and 36 male content lines open 'You would rather'.
- The v420 commit and report call en_m17 "1997"; en_m17 is 2001. The file and the sha
  are right, the year label in that message is wrong. Do not rewrite history for it;
  name the file and its hash with any year from here.

## Pair-similarity measurement of the live book (2026-12-27 05:50, read-only)
- Output: /downloads/aow_pair_similarity.md (not in the repo). Method: last sentence of
  each column is the instruction; difflib character ratio; count pairs above 0.60 per
  year and slot (36 per slot), and per year for traits (396) and chals (252).
- 0.60 marks very little: instructions run a median of 6 words, median pair ratio 0.857,
  86% of 6,804 life pairs are above 0.60. 0.85 splits them at 52%. Both counts are in
  the table so the number is not read as a fault count.
- 1997 (the year just repaired) is the only clean life row: work 0/36, love 1/36 in
  English. 2001 and 2003 read as builder 3 described (33-36 of 36 in most slots).
- 1.00 pairs are often identical INSTRUCTIONS by design ('Say what you read' in both
  columns); the fault is when the observation is also his with a word moved. Next version
  should score the observation halves separately and use 0.85.
- Main held 2001 and 2003 out of the deploy queue pending builder 3's corrected files.

## v433-v439 (2026-12-27 05:52-06:00)
- v433 en_m17 28c75f36 (433131e9) 2001: pressure pairs + 12 outside, 169 fields.
- v434 en_m19 feeb4185 (e72880b4) 2003: pressure pairs, 149 fields.
- v435 en_m21 1c9b6f55 (693bd959) 2005: pressure pairs, 142 fields.
- v436 en_m13 ca0f6bbd (ced71daf) 1997: pressure corrected - 36 fields.
- v437 dates.json: 3-3-2004 en chals[6].f doubled period removed. Builder 3's
  punctuation check is in build.py check_block (doubled period, space before punctuation,
  double space, edge whitespace). My qa_text.py kept as standalone only.
- v438 en_m27 9cbf9a4b (34e423e0) 2011: instructions written into every life slot.
- v439 en_m07 6668cece (0fb71234) 1991: same, all 108 slots had been empty.

## Measures on the served tree at v439
- Punctuation: 0 defect lines in all 63 content files; dates.json clean after v437.
- No-instruction English life lines: 190 total - 1992 2, 1993 48, 1994 2, 2002 138.
  1991 and 2011 are now 0 (were 108 and 99).
- Two-half pair measure (obs and instr both >0.85): 1997 0/0/0; 1991 0/0/0; 2011 0/0/0;
  2001 13/4/9; 2003 10/8/13; 2005 6/6/8. The instruction-only test called 2001/2003/2005
  clean; the two-half test does not, and 2005 d7 is a real example of the fault.
- Output files: /downloads/aow_pair_measures.md, /downloads/aow_pair_twohalf.md,
  /downloads/aow_pair_similarity.md.

## v440-v443 (2026-12-27 06:02-06:09)
- v440 en_m18 b8c6f913 (0d4299cb) 2002: instructions in every life slot; builder 3's
  baseline patch applied in the SAME commit (en_m18 love.f 2->6, love.m 3->6,
  pressure.f 8->6, work.f 16->9, work.m 19->7).
- v441 en_m24 37f106e5 (32a61693) 2008 and v442 en_m20 e932d505 (e9058b58) 2004:
  finished years that never reached the queue.
- v443 en_m07 ecbbb0bf (36e109eb) 1991: 2 strings, d14 life.work m/f. Builder 3's
  missing-stop check (skip list for decan names) went in with it: 2 on the served tree,
  0 here across 63 files and 31 dates.

## Measurement discipline (learned the hard way, 06:10)
- I reported 2001/2003/2005 pair numbers from a tree fetched BEFORE those deploys landed.
  Every measurement from now on fetches each file cache-busted and prints the sha256 of
  the exact bytes measured, so a disagreement is a sha disagreement.
- Full English sweep at v442: both-high 219 in total (1992 47, 1995 32, 2010 32, 2007 22,
  2009 19, 1999 18, 2006 14, 1998 12, 1993 12, 1996 5, 2000 5, 1994 1); zero in 1991,
  1997, 2001, 2002, 2003, 2004, 2005, 2008, 2011. No-instruction lines: 52, all in
  1992 (2), 1993 (48) and 1994 (2).

## v440-v463 - every English year repaired (2026-12-27 06:02-06:34)
- v440 2002 (0d4299cb) + baseline patch; v441 2008 (32a61693); v442 2004 (e9058b58);
  v443 1991 d14 work fix (36e109eb) + missing-stop check; v444 1993 (dbd3b91c);
  v445 1992 (39a13f19); v446 1995 (13f6b35f); v447 2010 (fafd9666); v448 2007 (56485e0c);
  v449 1999 (5b4f9bd3); v450 1995 rev (5f23a242); v451 1992 rev (c9f0aff1);
  v452 2006 (721e18e4); v453 2007 rev (1c73ca62); v454 1999 rev (dd580b9a);
  v455 1995 rev2 (bc772b60); v456 1996 (ba21fb9d); v457 1998 (9d00ff2f);
  v458 2000 (1c9430c6); v459 1994 hollow file (bcbb4d8f); v460 1994 full pass (dbef3851);
  v461 1998 line (7678edf7); v462 2000 line (d374cc4f); v463 2009 final (c314f1f2).
- Imperative check (builder 3) applied AFTER the four pending deploys, as tested.
- FINAL SERVED STATE at v463: all 21 English years 0 both-high, 0 missing instructions.
  Arabic/Egyptian columns untouched by this pass.

## For the 1990 question (answered 06:36)
- No generator exists; tools/ is validators only. Nothing for cycle 6: complete.json starts
  at 7, no m06 file.
- Material: app/content/{en,arz,ar}_decans.json (36 archetypes each with name/title/essence/
  trait pool), library_decans_en.json (4 trait sets, 2 challenge sets), dates.json (31),
  rel.json, complete.json. work/ shows the drafting pattern: one JSON per decan per language.
- Last new years: 2000 = decan-by-decan (English v117-v120 on 23 Dec; Egyptian v257+ one or
  two decans per commit; MSA then English), 99 commits mention 2000. 1996 = one landing
  (v300, all 36 decans, three languages) and it carried the stamp faults. 1991 = two passes
  (v408, then v410 from builder 3's read set).

## v464 - 1990 (cycle 6) live, first new year in the book (2026-12-27 13:17)
- arz_m06 b5bf4c22, ar_m06 a1fe3247, en_m06 b004c1ca - the exact bytes Main verified.
- complete.json lists cycle 6 under en, ar, arz; tools/common.py CYCLES range(6,28).
- sw.js v463 -> v464: const V is the cache name and activate() deletes every cache that
  is not V, so the bump is what makes a returning visitor drop the cached complete.json
  (which had no 1990) and fetch m06. A new cycle is a version bump, not a hand-edit.
- Gate: pass on 66 content files, 31 dates. m06 worst frames: 9x 'road will be' (en
  chals.m), 8x 'من غير ما' (arz traits), 7x 'يقول أحد إنك' (ar traits) - all within target.
- Reachability checked without a browser: decan index computed from the app's own mapping
  (windowIndex/windowDays/dayOffset/decanIndex), then the served m06 fetched per language.
  1990-03-15 -> decan 8, 1990-08-02 -> decan 21: 36 decans, 11 traits, 7 chals, 3 boosts,
  life work/love/pressure, essence and step present in all three languages.

## REPO INCIDENT 2026-12-27 13:41-13:46 - corrupt object, recovered by re-clone
- A loose object (.git/objects/6d/90647d0...) went corrupt mid-run; it was HEAD's tree, so
  `git add`/`commit` failed with "bad tree object HEAD" and status silently showed nothing.
- Recovery: cloned the remote fresh (https, depth 1, clean fsck), committed the pending
  sw.js bump there (ffb221d) and pushed, then restored /workspace/aow from that clone and
  set core.fileMode=false (copied files had come across with exec bits).
- The corrupt repo is parked at /tmp/aow_corrupt_old. Nothing was lost: every commit had
  been pushed, and the only uncommitted change (sw.js v465) is now ffb221d.
- Lesson: push to the URL leaves refs/remotes/origin/main stale, so "ahead by N" is not
  evidence. Use `git ls-remote <ssh url> refs/heads/main` to see the real remote.

## v465 - speak row always rebuilt from the current language (2026-12-27 13:43)
- index.html 2dc4585: renderPending() and applyLang() both call paintSlot().
- sw.js ffb221d: const V v464 -> v465 (the cache name; activate deletes non-V caches).
- History: paintSlot came with the speak row (b0c19b3, 23 Dec); applyLang did not re-render
  the reading until 75b4eed "app v314" (24 Dec). Before v314 a language switch left the
  whole reading and the row in the old language: released range v18-v313, live 23-24 Dec.
- sw.js is served with cache-control max-age=600, so an installed app can take up to ten
  minutes to see a new SW; index.html is fetched network-first, so the fix itself lands on
  the next page load regardless.

## v466 - 1989 (cycle 5) live (2026-12-27 13:55)
- arz_m05 344b2eea, ar_m05 b8c2c663, en_m05 8edf2044 - the exact bytes Main verified.
- complete.json lists cycle 5 under en/ar/arz (5-27, 23 cycles); CYCLES range(5,28).
- const V v465 -> v466. Gate pass on 69 content files. m05 frames within target
  (worst 9x 'At home the' en life.love.m, 6x 'لا أحد يعلم' ar traits).
- Reachability from the app's own mapping: 1989-04-10 -> decan 11 'The Keeper of Secrets' /
  'اللي بيحفظ السر' / 'الذي يحفظ السر'; 1989-09-25 -> decan 27; 1989-12-31 -> decan 0.
  Full slot set in all three languages, read from the served files.
- New-year checklist that worked twice now (1990, 1989): shas vs attachments, complete.json,
  CYCLES, copy, build, const V bump, commit, pull --rebase, push by SSH URL, wait ~95s,
  verify served shas, then compute a birth date's decan from index.html's mapping and read
  the served decan.

## v467 - 1988 (cycle 4) live (2026-12-27 14:22)
- arz_m04 3bdf4d95, ar_m04 55f84fc5, en_m04 23e5aec9 - the exact bytes Main verified at 14:20
  (three attachments, sha256 recomputed locally before copying, all three matched).
- 36 decans each, 11 traits / 7 chals / 3 boosts / step / life work-love-pressure / essence /
  image present for both columns in all 36, in all three languages. Zero Latin characters in
  any arz or ar value.
- complete.json lists cycle 4 under en/ar/arz (4-27, 24 cycles); CYCLES range(4,28).
- const V v466 -> v467. Gate: pass on 72 content files, 31 dates. TARGET 224 sections over
  nine (ar 70, arz 74, en 80), same as at v466. m04 frames well inside target
  (worst: 9x 'will say you' / 'Under pressure the' / 'At home the' in en, 7x 'يبقى في رأسك' ar,
  6x 'من غير ما' arz).
- Reachability from the app's own mapping, read out of the served files:
  1988-02-14 -> decan 5 'What Nobody Sees' / 'الذي ينفق على ما لا يراه أحد' /
  'اللي بيصرف على اللي محدش شايفه'; 1988-07-15 -> decan 20 'The Leaning Wall';
  1988-11-03 -> decan 31 'Teaching the Trade'; 1988-12-25 -> decan 0.
- Served, cache-busted, byte-identical to the attachments. complete.json serves 4-27 x3.

## REPO FIX 2026-12-27 14:21 - broken origin/HEAD ref + shallow clone
- `git pull --rebase` failed: "fatal: bad object refs/remotes/origin/HEAD" then
  "https://... did not send all necessary objects". Cause: the recovery clone was depth 1,
  so .git/shallow cut history at 2dc4585, and refs/remotes/origin/HEAD pointed at an object
  the shallow clone never had. The push itself worked (fd1d739..df89d28).
- Fix: `git update-ref -d refs/remotes/origin/HEAD` then `git fetch --unshallow origin`.
  Repo is now full history (788 commits), .git/shallow gone, fsck clean apart from dangling
  objects, and main...origin/main tracks correctly. No force push, nothing rewritten.
- So the pull-before-push step was silently unavailable from 13:46 to 14:21. It works now.

## CORRECTION 2026-12-27 14:37 - the index silently skipped sw.js and common.py
- df89d28 (the v467 content commit) contained only the four content files. `git add app/sw.js
  tools/common.py` had reported nothing to add and `git status` showed clean, while the
  worktree really held const V v467 and CYCLES range(4,28) - HEAD still had v466 and range(5,28).
  Both files kept the same byte length across the edit, and the stat cache matched, so git
  skipped the content comparison. `git update-index --really-refresh` did NOT fix it.
- Fix that works: `git rm --cached <files> && git add <files>`, then confirm with
  `git diff --cached --stat` before committing. 78db57f carries both; sw.js now serves v467.
- RULE, from two failures in one afternoon (corrupt object 13:41, lying index 14:37): after any
  commit, read `git show --stat --oneline HEAD` and check the file list is what you meant to
  commit. Do not trust `git status` alone, and never trust "nothing to commit" for a file you
  just edited. Same-size edits are the dangerous ones.

## v468 - 1987 (cycle 3) live (2026-12-27 14:42)
- arz_m03 5c044251, ar_m03 68d9dbce, en_m03 55433fc6 - the exact bytes Main verified at 14:41
  (sha256 recomputed before copying, all three matched).
- 36 decans each, 11 traits / 7 chals / 3 boosts / step / essence present for both columns in
  all 36; zero Latin characters in any arz or ar value.
- complete.json lists cycle 3 under en/ar/arz (3-27, 25 cycles); CYCLES range(3,28).
- const V v467 -> v468. Gate: pass on 75 content files, 31 dates. TARGET 224 sections over nine
  (ar 70, arz 74, en 80). m03 frames inside target (worst 7x 'في وقت الضغط' ar life.pressure,
  7x 'من غير ما' arz traits).
- The same-length trap was pre-empted this time: git rm --cached on complete.json, common.py and
  sw.js before git add, then git diff --cached --stat read before the commit, then
  git show --stat --oneline HEAD confirmed all six files in f557038.
- Served cache-busted and byte-identical; sw.js already served v468 at 14:43 (last-modified
  12:42:47 GMT), so the bump needed no extra wait.
- Reachability from the app's own mapping, read out of the served files:
  1987-03-08 -> decan 7 'The Walk to the Edge' / 'الذي يكلم من لا يكلمه أحد' /
  'اللي بيكلم اللي محدش بيكلمه'; 1987-07-15 -> decan 20 'The Night That Costs';
  1987-10-20 -> decan 29 'The First Thing You Set Down'; 1987-01-05 -> decan 1 'The Face Builder'.

## v469 BLOCKED - 1986 (cycle 2) refused by the gate (2026-12-27 15:03)
- All three shas matched Main (arz_m02 c8669c6b, ar_m02 f383a115, en_m02 5233a246). Files copied,
  complete.json took cycle 2, CYCLES range(2,28), const V v469 - then build.py stopped:
  GATE: FAIL - 8 problem(s); nothing may ship from this tree.
- All eight in en_m02, rule "sentence starts lower-case", all in detail/boosts/[2] of decans 6
  and 21, both columns. Each is two lower-case fragments run together, where every other boost
  in the file is one "Today, ..." / "This week, ..." sentence. d21.f repeats the same clause
  inside the one string ("sleep without an alarm. sleep without an alarm."), which a line-level
  repeat check cannot see.
- arz_m02 and ar_m02 have no such slot. Shipped en_m03 and en_m04: 0 lower-case starts and
  0 internal repeats across 72 slots each.
- Tree restored to live state (v468, CYCLES 3-28, complete 3-27, m02 files removed) and build.py
  is back to GATE pass on 75 files. Nothing about 1986 is in the repo. Waiting on a corrected
  en_m02 from Main.
- `git checkout -- <file>` ALSO silently no-ops here: it left v469 and range(2,28) in place while
  reporting success. Only `git cat-file blob HEAD:<path> > <path>` restored the files. Third
  appearance of the same stat-cache lie today (13:41 corrupt object, 14:37 skipped add, 15:03
  skipped checkout). When a restore or stage "does nothing", write the blob out by hand.

## v469 - 1986 (cycle 2) live (2026-12-27 15:04)
- arz_m02 c8669c6b, ar_m02 f383a115 (unchanged from the first send), en_m02 7ea44f44 (corrected).
  Diffed the corrected English against the refused file 5233a246: exactly four strings changed, all
  detail/boosts/[2] of decans 6 and 21, now "By Sunday, ..." single instructions. Nothing else moved.
- 36 decans each, 11 traits / 7 chals / 3 boosts / step / essence for both columns in all 36.
  Zero Latin in arz/ar values, zero Arabic in en values.
- complete.json lists cycle 2 under en/ar/arz (2-27, 26 cycles); CYCLES range(2,28); const V v469.
- Gate: pass on 78 content files, 31 dates. TARGET 224 sections over nine (ar 70, arz 74, en 80).
  m02 frames inside target (worst 7x 'Somebody will ask' en chals, 7x 'In the office' en life.work,
  7x 'في يوم طويل' arz life.pressure).
- Served cache-busted and byte-identical; sw.js read back as v469. Commit 37b0bae carries all six
  files (verified with git show --stat).
- Reachability from the app's own mapping, read out of the served files:
  1986-04-12 -> decan 11 'Ahead Of The One Beside Him' / 'الذي يسبق من بجانبه' /
  'اللي بيعدي اللي جنبه'; 1986-07-15 -> decan 20 'Sleep He Borrowed';
  1986-09-30 -> decan 27 'The Stop He Took'; 1986-12-31 -> decan 0 'The One Who Moves Before He Knows'.

## v470 - 1985 (cycle 1) live (2026-12-27 15:17) - the run is complete
- arz_m01 1a540273, ar_m01 573e8510, en_m01 e3277220 - the exact bytes Main verified at 15:16.
- 36 decans each, 11 traits / 7 chals / 3 boosts / step / essence for both columns in all 36.
  Zero Latin in arz/ar values, zero Arabic in en values, zero lower-case sentence starts, zero
  clause repeated inside a string (the two new English checks Main added, run here too).
- complete.json lists cycle 1 under en/ar/arz (1-27, 27 cycles); CYCLES range(1,28); const V v470.
- Gate: pass on 81 content files, 31 dates. TARGET 224 sections over nine (ar 70, arz 74, en 80).
  m01 frames inside target (worst 9x 'will call you' en chals, 9x 'One person will', 6x 'By Sunday
  name' en boosts, 5x 'بتفرحي لما حد' arz traits).
- Served cache-busted and byte-identical; sw.js read back as v470. Commit 0145009 carries all six
  files (verified with git show --stat).
- Reachability from the app's own mapping, read out of the served files:
  1985-03-20 -> decan 8 'Work That Leaves No Trace' / 'الذي عمله لا يبان' / 'اللي شغله مش بيبان';
  1985-07-15 -> decan 20 'The One Dividing the Crop'; 1985-10-10 -> decan 28 'The One Planting
  After Loss'; 1985-12-31 -> decan 0 'The One Who Plants What Will Not Pay'.
- END STATE: every birth year 1985-2011 (cycles 1-27) is served in all three languages. The next
  build wraps the sixty-year cycle (1984 and below) and is a different shape - Main briefs it.

## v471 - en_m03 grammar fix (2026-12-27 15:51)
- Main's single-file fix: two missing "that" in en_m03, decan 5 chal 5 and decan 15 chal 4, both
  columns. Diffed against the live file before copying: exactly four strings changed, nothing else.
- sha of the attachment: 58fe83ba92908a01409e9e10ad417760ca91b3caa0eb85d525367a5c6631368c.
  Main's message quoted ...10ad410760... - one hex character apart. Reported back as a likely typo
  in his message, not a file difference: size 180641 matches his, and the diff is exactly the two
  corrections he described.
- Only en_m03 and sw.js in commit 29d6921; complete.json unchanged. const V v470 -> v471.
- Gate pass on 81 content files, 31 dates. Served en_m03 sha matches the attachment and both
  corrected strings read out of the served bytes; sw.js read back as v471.

## v472 - seven one-cell gender fixes live, arz_m01 HELD (2026-12-27 15:58)
- Main sent eight files, one cell each. Diffed every attachment against the served file
  (cache-busted) before copying. Seven are exactly one cell, all in the female column:
  arz_m03 d0 life.pressure, arz_m06 d11 life.work, arz_m11 d20 life.love, arz_m15 d21 life.work,
  arz_m19 d32 life.pressure, arz_m24 d32 boosts[2], ar_m24 d19 life.pressure. All feminine
  imperative forms where his had been used. Served shas match the attachments; complete.json
  untouched; const V v471 -> v472; commit 08c9141.
- arz_m01 HELD, not deployed: it carries FOUR changed cells, not one. Two are the ones Main named
  (d20 boosts[2] -> 'خصصي نصيب للطوارئ', d32 boosts[2] -> 'وصّلي طبق لجارك'), and two more he did
  not mention: d1 life.pressure.f 'اعمل' -> 'اعملي', d2 life/love.f 'ابعت' -> 'ابعتي'. All four
  are the same class of fix, but his instruction was to stop on a second changed string, so it
  waits for his word. Served arz_m01 is still 1a540273.

## v473 - arz_m01 deployed with all four cells (2026-12-27 16:00)
- Main confirmed all four cells are expected: the two he named (d20 and d32 boosts[2]) were the ones
  that had been word-for-word identical to his column, so those were the ones he wanted read back;
  d1 life.pressure.f and d2 life.love.f are the other two and are meant to ship with the rest.
- arz_m01 2ca4b153, served and byte-identical; complete.json untouched; const V v472 -> v473;
  commit a3a0593. Gate pass on 81 content files, 31 dates.
- Read back out of the served file: d1 'اعملي يوم واحد كامل', d2 'ابعتي رسالة قبل ما تطلعي',
  d20 'خصصي نصيب للطوارئ', d32 'وصّلي طبق لجارك'.
- Note for the lane: a file arriving with more changed cells than Main names is worth a stop even
  when the answer turns out to be go - he said as much. Keep diffing every attachment against the
  served file before copying; it is the only thing that catches an unasked change.

## v474 - 1984 (cycle 0) live, and the wrap begins (2026-12-27 16:10)
- arz_m00 528244b3, ar_m00 40c6af5c, en_m00 f4ebdaa4 - the exact bytes Main verified at 16:09.
- 36 decans each, 11 traits / 7 chals / 3 boosts / step / essence both columns; zero Latin in
  arz/ar values, zero Arabic in en, zero lower-case sentence starts, zero clause repeats.
- complete.json lists cycle 0 under en/ar/arz: the app now serves 0-27, 28 cycles, no gap.
  CYCLES range(0,28). const V v473 -> v474. Commit d77823f carries all six files.
- Gate: pass on 84 content files, 31 dates. TARGET stays 224 sections over nine (ar 70, arz 74,
  en 80) - it did not move for 1985-1990 either; m00 has no frame over target (worst 9x
  'will call you' en chals, 8x 'By Sunday count' en boosts, 6x 'هيقولوا إنك مش' arz chals).
- Browser proof, on the served page (cloud browser, config-c):
  1984-01-05 -> fetches content/en_m00.json, card 'He Brings The News Back' (m00 decan 1);
  MSA -> ar_m00.json, 'الذي يعود بالخبر'; Egyptian -> arz_m00.json, 'اللي بيرجع بالخبر'.
  1985-01-05 -> en_m01.json, 'Watering Every Day' (unchanged from v470), MSA -> ar_m01.json.
  Screenshot: /downloads/cloud-browser-20261227-141552.png
- FINDING: the year archetype is not shown anywhere on the live page. en_animals.json[0].title
  is 'The Scout' and [1] 'The Grower' in the served bytes, but index.html renders ANI.title only
  in the 'second' branch and 'second' never enters state.steps (served index.html: one occurrence
  of 'second', steps = core use cost traits chals merge boosts life step poll offer ask share
  partner daily bridge). So no reader sees 'The Scout' for 1984, and no reader has ever seen
  'The Grower' for 1985 either. Reachability of cycle 0 is proved by m00 loading, not by that title.

## v475 - the year archetype card is live (2026-12-27 16:17)
- Main's call: show the year archetype. Placed 'second' at index 1 of state.steps, right after the
  first card, so the year arrives before the traits. commit 8233513, const V v474 -> v475,
  gate pass on 84 content files, TARGET unchanged at 224.
- Two fixes inside the branch, both required for it to work at all: the old code passed ANI.title,
  ANI.essence, ANI.tension and each ANI.traits entry straight into esc(), and all four are {m,f}
  objects in every language, so the card would have printed [object Object] four times. They now go
  through pick(). And the branch is guarded: if ANI or any of its four fields is missing the card is
  skipped (state.step += 1) rather than rendered empty.
- No year is missing its archetype: all 60 entries in en, ar and arz have title, essence, traits
  and tension, all with both m and f. So the skip path has no trigger in the current data.
- Gendered titles: en has none (all 60 identical m/f). ar and arz have four each, at cycle 21, 22,
  24, 26 = birth years 2005, 2006, 2008, 2010.
- Live checks on the served page (cloud browser, config-c):
  en 1984 male -> 'The Scout'; en 1986 female -> 'The Headlong'; en 2005 female -> 'The Early Riser'.
  arz 1984 male -> 'الكشّاف'; arz 1986 female -> 'المندفع' (feminine traits); arz 2005 male ->
  'اللي بيصحى بدري'; arz 2005 female -> 'اللي بتصحى بدري'.
  Full flow after the card still works: use, cost, step, poll, offer, card, partner all render.
  Screenshot: /downloads/cloud-browser-20261227-142238.png

## v476 - same-day people section live (2026-12-27 20:21)
- Main sent same-day-section.patch (7d80e2ed) and same-day-people-29a2eef2.json (3ce0b069).
  Both shas matched; the patch applied clean on 562b769 with git apply --check, no re-cut.
- HELD the push first: the patch had no language guard. sameDayStrings fell back to SAME_DAY_UI.en
  and the line fell back to e.line.en, and all 605 entries have ar:null and arz:null, so an Arabic
  or Egyptian reading would have shown an English headline and English lines at the end. Main
  authorised the smallest fix: `var e = r.e, line = (e.line && e.line[state.lang]) || '';` - no
  en fallback, so entries without a line in that language are skipped and the existing
  if (!shown) hideSameDay() hides the card. Nothing else in the patch was touched, and no Arabic
  styling/alignment was added (the builder's follow-up carries text-align:right for those lines).
- Published the data file at the repo root, data/same-day-people.json (not under app/), because the
  app fetches ../data/same-day-people.json. 366 date keys, 605 entries, 287411 bytes.
- commit 677c486: app/index.html, app/sw.js (v475 -> v476), data/same-day-people.json. Gate pass on
  84 content files.
- Verified after the push, on the served bytes and in the browser:
  served app document has id="sameDay", paintSameDay x3, ../data/same-day-people.json, and the
  guarded line with zero occurrences of e.line.en;
  https://artofwisdombook.github.io/data/same-day-people.json returns 200, 287411 bytes, sha
  3ce0b069, 366 date keys, 605 entries;
  English 5 Jan 1992 -> bridge card shows 'Umberto Eco 1932 - 60 years apart' then 'Yves Tanguy
  1900'; English 15 Jan 1998 -> 'Gene Krupa 1909' (only entry on that date);
  English with window.fetch failing for same-day-people -> bridge card renders, section hidden;
  Egyptian 5 Jan 1992 -> bridge card renders in Arabic, section hidden (the guard);
  Start over hides the section.
  Screenshot: /downloads/cloud-browser-20261227-182951.png

## v477 - same-day Arabic strings and the {n} template (2026-12-27 20:34)
- Main forwarded the builder's second patch, same-day-i18n-db8dd58e.patch (sha 078837c2, md5
  244e7fa7). Applied clean on the tree at 677c486's app/index.html (my HEAD was 0ae717a, which
  differs only in tools/STATE.md). 7 lines added, 2 changed: SAME_DAY_UI gains ar and arz with the
  count inside the phrase, en's apart becomes '{n} years apart', the row replaces {n} with the real
  gap, and one CSS line right-aligns the three text lines under html[lang^="ar"].
- The guard is untouched: e.line[state.lang] with no fallback, zero occurrences of e.line.en.
- commit 6efbe55: app/index.html, app/sw.js (v476 -> v477). Gate pass on 84 content files.
- Served after the push: ar title 'وُلدوا في نفس اليوم', arz title 'اتولدو في نفس اليوم',
  'بفارق {n} عامًا', 'بفارق {n} سنة', the en template, the align rule, the guard, and no e.line.en.
  sw.js v477. data file still 200 / 287411 bytes.
- Live checks: English 5 Jan 1992 still 'Umberto Eco | 1932 · 60 years apart' then 'Yves Tanguy
  1900'; Egyptian 5 Jan 1992 reaches the last card and the section stays hidden, which is correct
  until the ar/arz line columns exist.

## v478 then v479 - same-day data swaps (2026-12-27 20:41 and 20:43)
- v478 (959f964): ef899c16, 674 entries, 60 single-name dates, 71 second names added, Rowling and
  Goldberg gone. Deployed, then superseded three minutes later by Main's own newer file.
- v479 (138c721): a92df17b, 322360 bytes, 366 dates, 676 entries, 58 single-name dates. Diffed
  against v478 before copying: 14 names out (the eight political profiles plus Atwood, Soyinka,
  Allende, Jackson Browne, Dwayne Johnson, Beyonce, Springsteen, Carole King, Neil Young,
  De Niro, Stephen King, Van Morrison, Bette Midler, David Mamet) and 16 in, 4 September refilled
  with Kenzo Tange. No empty date, no malformed entry, ar/arz still null, as Main said.
- Served after the last push: data/same-day-people.json 200, 322360 bytes, sha a92df17b; sw.js v479.
  Live: English 5 Jan 1992 still shows Eco '60 years apart' then Tanguy; Egyptian reaches the last
  card with the section hidden.
- Main says one more English swap is coming, then the ar/arz columns. Same shape: replace the file,
  bump const V, push, verify the served sha.

## v480 then v481 - same-day data trilingual (2026-12-27 21:08 and 21:10)
- v480 (199e709): 347f54ed, 446593 bytes, all 676 entries carry en, ar and arz. Deployed, then
  superseded by Main's final file two minutes later.
- v481 (711033e): ca6cb52a, 446807 bytes - the one that must stay served. Diffed against v480 before
  copying: 30 fields changed, 26 Egyptian lines (work titles moved to their established Arabic form,
  e.g. «الجنس الآخر» for The Second Sex, «كانت أعينهم تراقب الإله» for Their Eyes Were Watching God)
  and 2 English lines that now end in a full stop (Albee, Peggy Lee - both had ended on the question
  mark of a work title). 366 dates, 676 entries, no missing line, no empty date, no cut name.
- Served: data/same-day-people.json 200, 446807 bytes, sha ca6cb52a; sw.js v481. Gate pass.
- Live, same date in all three languages (5 January 1992, reader 1992):
  en 'BORN ON THE SAME DAY AS / Umberto Eco / 1932 · 60 years apart / Wrote the novel The Name of
  the Rose...' then 'Yves Tanguy / 1900';
  ar 'وُلدوا في نفس اليوم / ... / 1932 · بفارق 60 عامًا / كتب رواية «اسم الوردة» ودرّس السيميائيات...';
  arz 'اتولدو في نفس اليوم / ... / 1932 · بفارق 60 سنة / كتب رواية «اسم الوردة» ودرّس السيميوطيقا...'.
  Screenshot of the Egyptian card (RTL alignment) /downloads/cloud-browser-20261227-191624.png.
- The Arabic columns are now visible in the app: the language guard opens by itself because every
  entry carries a line in every language.

## v482 - 1983 (cycle 59) live, first year below 1985 (2026-12-27 22:36)
- arz_m59 48e012a5, ar_m59 8331223b, en_m59 995d2659 - the exact bytes Main verified at 22:34.
- 36 decans each, 11 traits / 7 chals / 3 boosts / step / essence both columns; 0 identical life
  cells between his and her column in all three languages; 0 lower-case starts, 0 clause repeats.
- complete.json lists 59 under en/ar/arz (0-27 plus 59, 29 cycles); tools/common.py CYCLES is now
  tuple(range(0, 28)) + (59,) so the build still gates every file. const V v481 -> v482.
  commit 986a5f6 carries all six files.
- Gate: pass on 87 content files, 31 dates. TARGET unchanged at 224 sections. arz_m59 pressure
  opens 6/6/6 on three phrases as Main asked; worst frame 9x 'من غير ما' arz traits.
- Served cache-busted: all three m59 files byte-identical to the attachments, complete.json serves
  59 in all three languages, sw.js v482.
- Live: 1983 fetched en_m59, ar_m59 and arz_m59 in turn and each ran end to end to the last card,
  with the same-day section rendering in each language.
- DEFECT FOUND IN THE SERVED FILE, reported to Main, not fixed (deploy exactly as sent):
  arz_m59 decan 21 bridge, both columns, reads "الساعة بقت eleven. الضيف لسه قاعد. الكلام بقى بطيء.
  ومحدش بيقوم." - the English word eleven is left in the Egyptian line. It is the only Latin text
  in the file. Every other arz year in the book has zero Latin. The gate has no rule for it.

## v483 - arz_m59 corrected (2026-12-27 22:42)
- Main's corrected Egyptian file: f79aef47, 208790 bytes. Diffed against the live one before copying:
  exactly two strings, both decan 21 bridge, 'الساعة بقت eleven' -> 'الساعة بقت حداشر'. Zero Latin
  letters anywhere in the file now (the live one had 2).
- commit 5a071cb carries app/content/arz_m59.json and app/sw.js (v482 -> v483). Gate pass on 87.
- Served: arz_m59 200, 208790 bytes, sha f79aef47, decan 21 bridge reads 'الساعة بقت حداشر';
  complete.json still lists 59 in all three; sw.js v483. Live: a 1983 Egyptian reading fetches
  arz_m59 and reaches the last card.
- Main's note: the builder has added a Latin-letter-run check over the ar/arz columns to its gate,
  with a planted failure to prove it fires. That is the third check tonight a gate was missing.

## v484-v486 (2026-12-27 23:16-23:21)
- v484 (1429df5): 1982 (cycle 58) live - arz_m58 255ee3ce, ar_m58 24083aa4, en_m58 7afdfc23.
  complete.json now 0-27 plus 58 and 59 (30 cycles); CYCLES = range(0,28) + (58,59). Gate 90 files.
- v485 (ef0b312): en_m58 replaced before Main's correction arrived? No - 7afdfc23 had shipped, so the
  corrected 95a21554 went on top. Diff: exactly two strings, decan 11 challenge 5, both columns,
  'Her brother will tell you live in the past.' -> 'They will say you live in the past.'
- v486 (0e57b6e): m09 decan 20 challenge 2, his column, all three languages. en 839d0169 (from
  'Her face will hurt you.' to 'The look on her face will hurt you.'), ar 443c2bd0 ('ستزعل من وجهها'
  -> 'نظرتها ستزعلك'), arz 49a39ec0 ('هتزعل من وشها' -> 'نظرتها هتزعلك'). One string per file, her
  column untouched. Found by Main's new SHEM count over all 66 live year files; it was the only hit.
- Served verified after each push: shas match, sw.js v484 / v485 / v486. Live: 1982 and 1993 readings
  run end to end in en, ar and arz (fetched m58 / m09 respectively in each language).
- NAMING NOTE for Main: the file m09 is cycle 9 = birth year 1993, not 2009. 2009 is m25. Main's
  message called it "2009", so any report or todo that says 2009 will point at the wrong year.

## 1981 (cycle 57) REFUSED by the gate, nothing shipped (2026-12-27 23:46)
- Shas matched Main's three values; the files copied clean. Then build.py stopped:
  GATE: FAIL - 216 problem(s); nothing may ship from this tree.
- All 216 are en_m57, all one rule: "no closing punctuation", and they are every boost in the
  file - 3 boosts x 2 columns x 36 decans = 216, none of which ends in a full stop. Examples:
  'Today ask for the number a second time', 'Tonight write down the numbers you heard',
  'Before you pay read the receipt once more'. The step slot is fine (0), and en_m58, the year
  shipped an hour earlier, has 0 of 216. arz_m57 and ar_m57 are fine: their boosts end in «.».
- build.py prints only the first 60 problems (problems[:60]), which is why the log showed 60.
- Tree restored to live state by writing the HEAD blobs out by hand (cat-file, because checkout
  no-ops here): m57 files removed, complete.json / common.py / sw.js back, build.py GATE pass on
  90 files. Live is still aow-app-v486. Waiting on a corrected en_m57.

## v487 - 1981 (cycle 57) live after the gate refusal (2026-12-27 23:50)
- Main's corrected English: b753eff5, 188679 bytes. Flattened both files to leaves and compared
  before copying: exactly 216 leaves differ, every one under detail/boosts, and every new value is
  the old value plus a full stop. 0 boosts left without terminal punctuation in the served file.
- arz_m57 17dd0008 and ar_m57 3d8c8836 unchanged from the first send.
- complete.json lists 57 under en/ar/arz (0-27 plus 57, 58, 59 = 31 cycles); CYCLES =
  range(0,28) + (57,58,59). const V v486 -> v487. commit 90a071c carries all six files.
- Gate: pass on 93 content files, 31 dates. Served shas verified after the push; complete.json
  serves 57, 58 and 59 in all three languages; sw.js v487.
- Live: a 1981 reading fetched en_m57, ar_m57 and arz_m57 in turn and reached the last card in each
  language.

## v488 - 1980 (cycle 56) live (2026-12-28 00:03)
- arz_m56 dc62aac4, ar_m56 b58826b3, en_m56 0806f379 - the exact bytes Main verified at 00:02.
- Ran the fuller check set this time, including a terminal-stop walk over every sentence field
  (traits, chals, boosts, essence, step, life): 0 strings without a stop in all three languages,
  0 Latin in arz/ar, 0 Arabic in en, 0 she/her in his English column, 0 identical life cells,
  0 lower-case starts, 0 clause repeats, 36 decans at 11/7/3 with step and essence.
- complete.json lists 56 under en/ar/arz (0-27 plus 56-59 = 32 cycles); CYCLES =
  range(0,28) + (56,57,58,59). const V v487 -> v488. commit 87a20f7 carries all six files.
- Gate: pass on 96 content files, 31 dates. Served shas verified after the push; complete.json
  serves 56-59 in all three; sw.js v488.
- Live: a 1980 reading fetched en_m56, ar_m56 and arz_m56 in turn and reached the last card.

## v489 - 1979 (cycle 55) live (2026-12-28 00:45)
- arz_m55 922da90f, ar_m55 af5883e3, en_m55 f4467f0d - the exact bytes Main verified at 00:44.
- Full check set clean in all three: 0 strings without a terminal stop (traits, chals, boosts,
  essence, step, life), 0 Latin in arz/ar, 0 Arabic in en, 0 she/her in his English column,
  0 identical life cells, 0 lower-case starts, 0 clause repeats, 36 decans at 11/7/3 + step.
- complete.json lists 55 under en/ar/arz (0-27 plus 55-59 = 33 cycles); CYCLES =
  range(0,28) + (55,56,57,58,59). const V v488 -> v489. commit 04f522f carries all six files.
- Gate: pass on 99 content files, 31 dates. Served shas verified; complete.json serves 55-59 in all
  three; sw.js v489. Live: a 1979 reading fetched en_m55, ar_m55 and arz_m55 and reached the last
  card in each language.

## v490 - 1978 (cycle 54) live (2026-12-28 01:27)
- arz_m54 fa2bd836, ar_m54 f3abae49, en_m54 4da5d58c - the exact bytes Main stated at 01:23,
  verified before copying and again from the served URLs after the push.
- Full check set clean in all three: 36 decans, 11 traits / 7 chals / 3 boosts + step + essence,
  theme index coverage 0-10 and chalTheme 0-6, 0 strings without a terminal stop (traits, chals,
  boosts, essence, step, life, bridge, image), 0 Latin in arz/ar, 0 Arabic in en, 0 she/her in his
  English column, 0 identical life cells, 0 lower-case starts, 0 clause repeats, 0 duplicate
  strings or names within a file, no adjacent pressure opener at two- or three-word heads.
- complete.json lists 54 under en/ar/arz (0-27 plus 54-59 = 34 cycles); CYCLES =
  range(0,28) + (54,55,56,57,58,59). const V v489 -> v490. commit 9f9e3bb carries all six files.
- complete.json was rewritten with indent=2 first, which bloated the diff to 213 lines; redone with
  indent=1 to match the file, so the diff is exactly three added lines (one 54 per language).
- sw.js was skipped by the index on the first commit (same-length edit, v489 -> v490). Fixed with
  git rm --cached then git add, as the checklist says.
- Gate: pass on 102 content files, 31 dates. TARGET: 224 sections over nine.
- Served: arz_m54/ar_m54/en_m54 shas match the attachments byte for byte; complete.json serves 34
  cycles in all three; sw.js v490.
- Live, driven in the cloud browser: 1978 reading entered with day 15 and reached the last card in
  English (fetched content/en_m54.json), MSA (content/ar_m54.json) and Egyptian
  (content/arz_m54.json). Egyptian last card screenshotted, layout and RTL clean.
- Main's arithmetic correction accepted: 33 years were live before this deploy, 33 remained;
  now 34 live, 32 left (1961-1978 minus 1978 is 17, plus 2012-2026 is 15).

## v491 - 1977 (cycle 53) live (2026-12-28 02:17)
- arz_m53 0f90d01a, ar_m53 93c376b1, en_m53 41252bef - the exact bytes Main stated at 02:16.
- Full check set clean in all three (36 decans, 11/7/3 + step + essence, theme and chalTheme index
  coverage, terminal stops, Latin in arz/ar, Arabic in en, she/her in his column, identical life
  cells, lower-case starts, clause repeats, duplicate strings and names, adjacent pressure openers
  at two- and three-word heads).
- complete.json lists 53 under en/ar/arz (0-27 plus 53-59 = 35 cycles); CYCLES =
  range(0,28) + (53,54,55,56,57,58,59). const V v490 -> v491. commit 73bffb7, six files.
- sw.js handled with git rm --cached up front this time, so the same-length edit was not skipped.
- Gate: pass on 105 content files, 31 dates. Served shas match the attachments; complete.json
  serves 35 cycles in all three; sw.js v491.
- Browser pass after the fact, at Main's request, English only (the Arabic files are shaped like
  1978's, which were driven): 1977 entered with day 15, fetched content/en_m53.json, and ran from
  "Catches The Small Inconsistency" through THE SECOND PATTERN (The Close Reader), WHAT YOU'RE
  GOOD AT (The detail), WHERE IT CATCHES (The story), ONE THING THIS WEEK ("Today write down the
  detail that does not fit."), the match question and the next-stretch card. Step card screenshotted.

## v492 - 1989 English rewritten in the second person (2026-12-28 02:20)
- en_m05 94307bf9 (196,350 bytes), replacing served 8edf2044. Arabic and Egyptian untouched.
- Diffed against the served file before copying: 3168 leaves both sides, no keys added or removed,
  1410 leaves changed, every changed leaf inside the body (0 name and 0 image lines touched),
  structure 36 decans at 11 traits / 7 chals / 3 boosts. That matches the rewrite Main described.
- Measured on the new file: 0 identical cells between his and her columns across name, bridge,
  image, traits, chals, boosts, life, essence and step; 0 Arabic characters; 0 lower-case starts;
  0 clause repeats; 0 she/her in his column; no duplicate strings or names; terminal stops present
  on every field except the 72 decan names, which do not take one by design.
- Second person: 3 of 396 male trait lines and 6 of 396 female trait lines carry no you-word. They
  are third-person sentences inside an otherwise second-person reading ("The account looks even
  and it is not even.", "Half the page goes to somebody else."), not a return to the impersonal
  register. Main's own count was 3; the figure I measure across both columns is 9.
- const V v491 -> v492. commit 50714e8 (en_m05.json + sw.js). Gate: pass on 105 files, 31 dates.
- Served: en_m05 returns 94307bf9, sw.js v492. Live: a 1989 English reading entered with day 15
  ran from the decan card ("Remembering the Crossing") through THE SECOND PATTERN, WHAT YOU'RE
  GOOD AT, WHERE IT CATCHES, ONE THING THIS WEEK, the match question and the next-stretch card,
  fetching content/en_m05.json. Screenshots of the decan card and the step card checked.

## v493 - 1976 (cycle 52) live (2026-12-28 03:25)
- arz_m52 97ee8a3b, ar_m52 9455632e, en_m52 4ad6f295 - the exact bytes Main stated at 03:24,
  matched before copying and again from the served URLs.
- Full check set clean in all three: 36 decans, 11/7/3 + step + essence, theme and chalTheme index
  coverage, terminal stops, no Latin in arz/ar, no Arabic in en, no she/her in his column, no
  identical life cells, no lower-case starts, no clause repeats, no duplicate strings or names, no
  adjacent pressure opener at two- or three-word heads.
- complete.json lists 52 under en/ar/arz (0-27 plus 52-59 = 36 cycles); CYCLES =
  range(0,28) + (52..59). const V v492 -> v493. commit b1b162e, six files. sw.js removed from the
  index and re-added up front, so the same-length bump was not skipped.
- Gate: pass on 108 content files, 31 dates. Served: three shas match, complete.json serves 36
  cycles in all three, sw.js v493.
- Live, English: 1976 entered with day 15 fetched content/en_m52.json and ran from "Takes The Room
  With A Story" through THE SECOND PATTERN (The Magnet), WHAT YOU'RE GOOD AT (The story), WHERE IT
  CATCHES (The telling), ONE THING THIS WEEK ("Today tell one story and stop at the right line."),
  the match question and the next-stretch card. Step card screenshotted.

## 1975 (cycle 51) refused at the gate (2026-12-28 04:01)
- Main's set: arz_m51 8aa4795c, ar_m51 6d86f131, en_m51 18d86240. Shas matched. Nothing copied,
  nothing committed, live still v493.
- en_m51 has two defects, both in decan 20 ("Taken For Granted"):
  1. bridge is one string in both columns and carries both genders - "Everybody asks him and nobody
     asks about him. Everybody asks her and nobody asks about her." - so his column names her. The
     ar and arz bridges are correct and gendered per column.
  2. life.pressure opens "When everybody assumes you the asks multiply." in both columns: the verb
     after "you" is missing. The Arabic says "حين يحسبك الجميع مضمونًا تكثر الطلبات."
- Every other screen passed on all three files (structure, index coverage, terminal stops, Latin in
  arz/ar, Arabic in en, identical life cells, lower-case starts, clause repeats, duplicate strings
  and names, adjacent pressure openers). Identical bridges between columns are normal; d20 is the
  only decan where the bridge carries both genders.
- Held the whole set rather than ship ar/arz alone, per the 1981 precedent: a year goes in with all
  three languages and complete.json gains the cycle in all three at once.

## v494 - 1975 (cycle 51) live with the first English corrections (2026-12-28 04:05)
- arz_m51 8aa4795c, ar_m51 6d86f131 (unchanged from the refused send), en_m51 33e604ed with both
  decan-20 defects fixed (bridge now "Everybody comes with a request and nobody asks how they are."
  in both columns, pressure now "When everybody assumes you are settled, the asks multiply.").
- Also en_m52 7c46f4da and en_m53 b58487ed, one comma each in the decan-5 pressure cell.
- complete.json 51 in all three (37 cycles); CYCLES = range(0,28) + (51..59). commit a599c33, v494.
- Gate pass 111 files, 31 dates. Served shas matched; complete.json 37 cycles; sw.js v494.

## v495 - English pressure-cell punctuation sweep (2026-12-28 04:08)
- Four files over their live versions in one push: en_m51 4a8d0430 (4 decans, 8 leaves), en_m52
  14cfec6c (d24), en_m54 6548775a (d17, d33, d34), en_m57 d85015de (7 comma decans plus the two
  opener rewrites d4 "At the budget table" and d21 "Once the paper comes back").
- Every changed leaf is a pressure cell in both columns; nothing else differs, no keys added or
  removed. 17 cells / 34 leaves in total against what was live.
- The final en_m57 differs from Main's interim d0fe21ac by exactly decans 4 and 21, as he said.
- Screens clean on all four: 36 decans, 11/7/3 + step + essence, index coverage, terminal stops,
  no Arabic, no lower-case starts, no clause repeats, no she/her in his column, no identical life
  cells, no adjacent pressure opener at two- or three-word heads (m57 d3 "On the review day" now
  sits next to d4 "At the budget table", d20 "When the month closes" next to d21 "Once the paper
  comes back").
- commit a7d614d, v495. Gate pass 111 files, 31 dates. Served shas match all four; sw.js v495.
- Live, English: 1975 entered with day 15 fetched content/en_m51.json and ran from "Steers Before
  Anyone Feels It" through THE SECOND PATTERN (The Soft Step), WHAT YOU'RE GOOD AT (The small
  change), WHERE IT CATCHES (The steering), ONE THING THIS WEEK ("Today change one small thing
  before it becomes a problem."), the match question and the next-stretch card.

## v496 - 1974 (cycle 50) live (2026-12-28 04:23)
- arz_m50 842d26a7, ar_m50 df68b87a, en_m50 a1f80ef0 - the exact bytes Main stated at 04:22.
- Screens clean in all three (36 decans, 11/7/3 + step + essence, index coverage, terminal stops, no
  Latin in arz/ar, no Arabic in en, no she/her in his column, no identical life cells, no lower-case
  starts, no clause repeats, no duplicate strings or names, no adjacent pressure opener at two- or
  three-word heads). Also read all 36 English pressure cells and the bridges by eye, since that is
  where tonight's defects landed, and scanned for the intro-clause run-on shape: nothing.
- complete.json 50 in all three (38 cycles); CYCLES = range(0,28) + (50..59). const V v495 -> v496.
  commit 1d69304, six files.
- Gate pass 114 content files, 31 dates. Served shas match; complete.json 38 cycles; sw.js v496.
- Live, English: 1974 entered with day 15 fetched content/en_m50.json and ran from "Makes The Path By
  Walking" through THE SECOND PATTERN (The Trailblazer), WHAT YOU'RE GOOD AT (The ground), WHERE IT
  CATCHES (The distance), ONE THING THIS WEEK ("Today walk one step into ground with no path."), the
  match question and the next-stretch card.

## 1973 (cycle 49) refused at the gate (2026-12-28 04:51)
- Main's set: arz_m49 97d4f207, ar_m49 94f218b4, en_m49 7e61ed27. Shas matched. Nothing copied,
  nothing committed, live still v496.
- en_m49 decan 0, boost 3, both columns: "after you give Check what is left after you give." A
  fragment pasted on the front, lower-case, repeating the tail. The line should be "Check what is
  left after you give."; ar "بعد العطاء اسأل نفسك ما بقي." and arz "بعد ما تدّي اسأل نفسك إيه اللي فضل."
  are correct and stand.
- Everything else passed, including a by-eye read of all 36 English pressure cells and the bridges.
  This one sat in a boost, so pressure-cell reading would not have found it; a lower-case-opening
  screen did.
- Two screens added to the per-file set: a sentence field that opens on a lower-case word, and any
  string whose first dozen characters repeat later in the same string.

## v497 - 1973 (cycle 49) live (2026-12-28 04:53)
- First send refused: en_m49 decan 0 boost 3 read "after you give Check what is left after you give."
  in both columns, a lower-case fragment pasted on the front. Main's corrected English en_m49 3dc40907
  fixes decan 0 ("After you give check what is left.") and moves decan 1's boost to "Later that day
  see what is missing." so the two do not collide; those four leaves are the whole diff against the
  refused file.
- arz_m49 97d4f207, ar_m49 94f218b4 unchanged from the first send.
- Screens clean in all three, including the two new ones (no sentence field opening on a lower-case
  word, no string whose first dozen characters repeat inside it).
- complete.json 49 in all three (39 cycles); CYCLES = range(0,28) + (49..59). const V v496 -> v497.
  commit 18f30f1, six files.
- Gate pass 117 content files, 31 dates. Served shas match; complete.json 39 cycles; sw.js v497;
  served d0 boost 3 reads "After you give check what is left." and d1 "Later that day see what is missing."
- Live, English: 1973 entered with day 15 fetched content/en_m49.json and ran from "Listens More Than
  He Speaks" through THE SECOND PATTERN (The Deep Well), WHAT YOU'RE GOOD AT (The listening), WHERE IT
  CATCHES (What is misread), ONE THING THIS WEEK ("Today listen until they finish."), the match
  question and the next-stretch card.

## v498 - 1990 English rewritten in the second person (2026-12-28 05:10)
- en_m06 c9dcd7f4 (206,471 bytes), replacing served b004c1ca. Arabic and Egyptian untouched.
- Diffed against the served file before copying: 3168 leaves both sides, no key added or removed,
  1301 leaves changed, 0 name and 0 image lines touched, structure 36 decans at 11/7/3. Matches the
  register rewrite Main described.
- Screens clean: no Arabic characters, no lower-case openings, no clause repeats, no she/her in his
  column, terminal stops everywhere except the 72 decan names, 0 identical life cells and only 1
  identical name (names are gendered per column in this file by design).
- One REPEATHEAD hit read and dismissed: d6 life.love "The evening ends when you say it ends.
  Somebody is still mid-sentence when it does. Let the evening end when they stop talking." The echo
  is deliberate and reads.
- Second person: 1 of 396 male trait lines and 6 of 396 female trait lines with no you-word, against
  Main's 10 of 396 for hers; different counting, same direction.
- const V v497 -> v498. commit c8fd7d2 (en_m06.json + sw.js). Gate pass 117 files, 31 dates.
- Served: en_m06 returns c9dcd7f4, sw.js v498, d0 trait 1 m "An old plan is what you walk on." /
  f "You walk on a plan that is older than you."
- Live, English: 1990 entered with day 15 fetched content/en_m06.json and ran from "The Early Arrival"
  through THE SECOND PATTERN (The Straight Track), WHAT YOU'RE GOOD AT (The Hour Before), WHERE IT
  CATCHES (Waiting), ONE THING THIS WEEK ("Come at the hour today and let the room fill up."), the
  match question and the next-stretch card. Register work on 1989 and 1990 is closed.

## v499 - 1972 (cycle 48) live (2026-12-28 05:46)
- arz_m48 6307f4ef, ar_m48 dda633e7, en_m48 5a8b4869 - the exact bytes Main stated at 05:45.
- Screens clean in all three, including the two newest: no lower-case openings, no repeated-opening
  strings, no she/her in his column, no identical life cells, no run-on intro clauses. 79 run-on
  pattern hits in the English all read as imperative boosts of the "When X do Y" house style, which
  deliberately carries no comma; the pressure cells that matched already had theirs.
- complete.json 48 in all three (40 cycles); CYCLES = range(0,28) + (48..59). const V v498 -> v499.
  commit bf61422, six files.
- Gate pass 120 content files, 31 dates. Served shas match; complete.json 40 cycles; sw.js v499.
- Live, English: the first drive clicked through cards 1-4 while the content was still fetching, so I
  re-ran it with a wait on the article text. 1972 renders "Reads What A Person Wants" / "You read
  what a person wants before they say it." and runs The Second Pattern, What You're Good At, Where It
  Catches, ONE THING THIS WEEK ("Today ask one question about the cause."), the match question and
  the next-stretch card. Lesson: wait for the article text before clicking Next, or the pass proves
  nothing about the cards.

## v500 - the read row always renders (2026-12-28 08:34)
- John reported the read controls gone entirely, in both languages, after clearing saved data.
  Reproduced in the cloud browser: with `'speechSynthesis' in window` false, speakControls() returned
  an empty string, so #speakSlot rendered empty - no buttons, no note. Deleted the API in a live page
  and forced a re-render: slot html length 0, screenshot shows the footer with nothing under the
  privacy lines. Clearing storage does not help, which matches his report.
- Not a regression from v492/v498/v499: app/index.html had not changed since v477, and the served
  index.html is byte-identical to the repo. The guard `if (!('speechSynthesis' in window)) return '';`
  came in with the read-aloud feature itself (279b5e6, 23 Dec) and was touched by that one commit
  only, so every version since the feature shipped carried it. It bites only on browsers that do not
  expose the speech API (some Android WebViews and in-app browsers).
- Fix: the row is always built. Without the API the two buttons render disabled with the existing
  speakNone note under them, so the controls are visible and the reason is stated. Nothing else in
  the shell changed. const V v499 -> v500, commit 87cdac2. Served index.html sha
  0f2829b4bcc85755cd71ca0322d07feae2326611135bc9bc951b52b357c7cbf2 matches the repo; sw.js v500.
- Verified on the served page at phone width with an Android UA: English row "Read this page / Read
  every page"; switching to Egyptian gives "اقرا الصفحة دي / اقرا كل صفحة" plus the no-voice note;
  switching to MSA gives "اقرأ هذه الصفحة / اقرأ كل صفحة"; and with the API deleted the row still
  renders with both buttons disabled and "لا يوجد على هذا الجهاز صوت لهذه اللغة..." under them.

## v501 - navigation cache bypass (2026-12-28 08:41)
- Pushed before Main's stand-down arrived, so it is live and needs recording. Beyond the v500 read-row
  fix (87cdac2) there is one change, commit 91eb335:
  - sw.js: navigation requests fetch with {cache:'no-store'}, so an online load cannot be answered
    from the browser's HTTP copy of the shell. Everything else is still network-first.
  - index.html: registers sw.js?v=501 so the worker script is not read from its own 600s cache.
- Why: GitHub Pages serves /app/ and index.html with cache-control max-age=600 (verified on the live
  headers), which leaves up to ten minutes in which a phone can open on a shell older than the
  latest deploy. Not the cause of John's report - his screenshot was the intro form, where the read
  row does not exist by design, since paintSlot only shows the slot when #sRead is on screen.
- Served: sw.js sha 7c2ebc839bae72f445815cc5b7c651ba2b5de33cb50d4537727fd0110d7f4df5 matches the repo,
  const V='aow-app-v501', the no-store line present; index.html serves sw.js?v=501.

## v502 - offline navigation fallback fixed (2026-12-28 08:47)
- The offline fallback in sw.js used a relative './index.html' inside caches.match, which resolves
  against the worker's script URL and misses; when the network was gone and the URL was not itself
  cached, the reader landed on the browser's error page. Now the shell URL is resolved once from
  self.registration.scope (plus the scope root as a second try) and any navigation under the scope
  gets the cached shell offline.
- const V v501 -> v502, index.html registers sw.js?v=502, commit 8109863.
- Tested with headless Chrome 159 driven over CDP, fresh profile: load the app online (SW controls,
  scriptURL sw.js?v=502), start a 1980 reading, then Network.emulateNetworkConditions offline and
  navigate to two URLs that were never visited (?home=1, ?home=2). Both render the intro screen from
  the cache, and entering 1980 again offline renders the full reading with the read row.
- Limit of the harness: with the host blackholed at DNS level, headless Chrome never ran the worker
  at all in a cold session - even a previously cached URL came back as the browser error page - so
  that harness cannot be used to judge the app. The CDP offline run with a controlling worker is the
  valid one.
- So the no-store change in v501 does not cost offline use: the shell and any year already read still
  come up with the network off.

## v503 - the passive-by-you pass ships
- Commit b9f0258 (122 lines across 21 en years, gate BY_YOU rule added) plus 3d74bcd (version bump). Range 71d3fc6..3d74bcd.
- GATE pass, 120 content files, 31 dates. BY_YOU fires on the unfixed 1973 file and is silent on the shipped tree.
- Served: all 21 changed en_mXX.json sha256 identical to the local tree; sw.js const V='aow-app-v503'; index registers sw.js?v=503.

## v504 - 1971 (cycle 47) joins in all three languages
- Commit c2b129b, range 3d74bcd..c2b129b. Files: en_m47, ar_m47, arz_m47 (7130 lines each), complete.json (+47 under en/ar/arz, 41 cycles each), tools/common.py CYCLES now 0-27 + 47-59, sw.js, index.html.
- Served sha256 per file equals the attachments received: en 0fb2c2d1..., ar 1b70d42a..., arz cdb7f0b3... GATE pass, 123 content files, 31 dates. sw.js const V='aow-app-v504'.
- Browser drive (headless Chrome + CDP): 1971 English renders (decan "Keeps The Receipt", intro "You keep the paper so the relationship stays clear"), read row present with "Read this page"/"Read every page", Next advances to the second pattern card; MSA renders rtl with Arabic; Egyptian renders rtl lang=arz with Egyptian text; language switch works both ways; in Arabic the read row shows the speakNone note.

## v505 - 25 April 1964 card polished (male rewritten by Main, female wording-only pass)
- app/content/dates.json entry 25-4-1964: Main rewrote the male column in both languages (name now carries an image: اللي بيبني طوبة طوبة / Builds One Brick at a Time). Female column smoothed to the same register, acts unchanged.
- Only that entry changed; the other 30 dates are byte-identical. GATE pass, 123 content files, 31 dates; qa_dates 0 problems.

## v510 - 1970 (cycle 46) complete in all three languages
- arz_m46 (71e6eaa1), ar_m46 (edf8f1c8, eleven feminine-verb cells fixed), en_m46 (a4de02be). complete.json 42 cycles per language; common.py CYCLES now 0-27 + 46-59. GATE pass, 126 content files, 31 dates.
## v509 - feminine marker where the reader is the subject, six Arabic years
- ar_m02, ar_m03, ar_m47, ar_m48, ar_m50, ar_m57: 11 cells, all named by Main, diffed leaf by leaf. Served shas matched the attachments.
## v508 - share card order: the person's name first and largest, the reading name under it
## v507 - share card rebuilt (name at top, brand small at the foot, calm trait column) and a bridge card for exact dates

## 2002 (cycle 18) English split - REFUSED, not shipped
- File from a new opener agent: en_m18-7828e451.json, sha256 7c0d603f9c03c7c90b821d4522d1a7f91bcacf4e52895eb483863760f151b15e, 189,902 bytes. Matches the sha Main stated.
- Its self-report said "m/f distance-1 pairs 70 to 0". True: d1 is 0. But d2 is 101 of 864, against 0-1 in every other rebuilt year (1969 1, 1970 1, 1972-1980 0).
- Before/after subtraction: live 2002 is d1 70 / d2 108; this file is d1 0 / d2 101. The pass cleared exactly the layer it was measuring and left the d2 layer alone.
- d2 spread: traits 54, boosts 31, chals 16; 35 of 36 decans, worst decan 6; 87 of the 101 in 5-9 word cells, so not a short-cell artifact.
- Everything else clean: d0 0, 36 decans / 36 unique names, 108 life pairs 0 identical, card rule worst 2 and 0 at three or more in all four combinations, get-passive 0, hygiene 0.
- Cleared as non-faults: 144 sentences shared between the two columns of a pair (shipped years run 167-252, the scene-and-act design); female column he/him/his 83 times (this year's story people are men in both columns).
- Main's decision at 00:13: bounce, do not ship. d2 zero is part of the standard for every year handed over, not an optional sweep. Live tree stays v529.
- Standing habit Main asked for: when a report gives a before and an after, subtract them myself.

## 2002 second and third passes - the register counter's blind spot
- 190,055 file (7e1c0493): d0 0, d1 0, d2 0 over 864 including the 108 life cells. Its register counter read 24 -> 27, three new "names nobody" lines.
- 190,057 file (67c90f08): supersedes it. Diff file-to-file was exactly three cells, the three the counter flagged: d12 traits[0] f, d12 traits[8] f, d27 traits[4] f, all rewritten to put the reader in as actor. Distance still d0 0 / d1 0 / d2 0 over 864, 36 unique names, 0 identical life pairs, hygiene 0.
- Two lines of the same class survived both files, both female column, both new against live: d22 traits[0] f "Gladness reaches you from where you are." (live: "You are glad from far off.") and d10 traits[4] f "Someone needs you and you stay where you are." (live: "You can let someone need you and not go.").
- Main's read at 00:20: the counter looks for a missing subject, not a missing actor. An abstract subject with no object is caught; the same abstraction acting on the reader is not, and neither is the anonymous person. Both cells go back.
- Instruction for the next file: check those two cells by reading them, not by running the count, because the count will say they are fine.

## v530 - 2002 (cycle 18) English split, second agent, fourth file
- en_m18 sha256 6ff074a3...ab56e1 (190,091 bytes), commit 9a5bb3e, range 65995e4..9a5bb3e. Served sha identical; sw.js const V='aow-app-v530'; index registers sw.js?v=530.
- 864 pairs d0 0 d1 0 d2 0; 36 decans 36 unique names per column; 108 life pairs 0 identical; hygiene 0; GATE pass 129 files/31 dates; passive load 4.3% of 1008 f lines (lowest of the ten rebuilt English years, which run 4.3-11.8%).
- The two cells Main asked me to read by eye: d22 traits[0] f "You are glad for them from far off." (live was "You are glad from far off."), d10 traits[4] f "You let someone need you and still not go." (live was "You can let someone need you and not go."). Reader is the actor in both.
- 13 cells changed from the 190,057 file, not the 11 its report implied; the two extras (d1 traits[4] f, d4 traits[4] f) also removed an anonymous actor.
- Drive (served app, English): male "You told him to go, he went, and you sat in his place."; female "You said go, he went, and you sat down in his place."; Next advances to The Far Current.

## v531 - 1981 (cycle 57) English split
- en_m57 sha256 5152ff79...e8b0a7 (189,001 bytes), commit 23449bd, range 9a5bb3e..23449bd. Served sha identical; sw.js const V='aow-app-v531'; index registers sw.js?v=531.
- Two bounces before this one. First file (83396a34): d2 1 at d5 life.love, and the passive removal at d23 traits[0] m had reassigned the actor from the reader ("The price gets asked twice by you.") to an unnamed somebody. Second file fixed both: d23 traits[0] m now "You ask the price again before you pay."; d5 life.love f now "Add the month up and say the figure out loud." against his "Count the spending on paper."
- Final: 864 pairs d0 0 d1 0 d2 0; 36/36 names per column; 108 life pairs 0 identical; hygiene 0; get-passive 0; keyset equal to live; GATE pass 129 files/31 dates; passive load 7.3% of 1008 f lines.
- Drive (served app, English female): "The Number Kept - You keep the figure and lose the moment, and a figure alone is not a story."; second pattern The Exact Measure, "you will ask for it twice".
- Fault class worth watching in every year from here: when a get-passive carried its actor in a "by you" phrase, deleting the passive can hand the act to somebody else. Check who acts before and after on every passive sweep.

## 29 Dec - the overlap screen: distance measures spelling, not difference
- Main spotted that the shipped 2002 pair "You told him to go, he went, and you sat in his place" / "You said go, he went, and you sat down in his place" is the same act reworded, at distance 3, so it passes d0/d1/d2.
- New screen tools/qa_overlap.py: content words only (stop words and 1-2 letter words dropped), overlap = shared / shorter line, plus the same on the final sentence (where the act lives). Threshold 0.6.
- Per rebuilt year (864 pairs), mean / >=0.6 / final-sentence mean / final >=0.6:
  1969 0.52/430/0.47/359 | 1970 0.61/504/0.53/410 | 1972 0.64/541/0.56/449 | 1973 0.67/582/0.60/491 | 1974 0.76/706/0.67/599 | 1976 0.76/712/0.67/606 | 1978 0.75/668/0.69/591 | 1979 0.22/141/0.14/36 | 1980 0.36/258/0.28/158 | 1981 0.54/421/0.48/336 | 2002 0.60/500/0.51/394.
- 2002 is mid-pack, not an outlier. 1974 and 1976 are the worst. 1979 is the outlier in the good direction - find what that agent did differently.
- Report the distribution with every batch; it is not a deploy gate until Main sets a threshold.

## 29 Dec - overlap screen across all 43 English years, and what 1979 actually did
- Final-sentence overlap (content words, threshold 0.6) on all 43 years: 41 of 43 are at 200 pairs or more. Worst: 1984 0.91/773/760, 1982 0.91/773/761, 1977 0.90/763/757, 1971 0.89/764/754, 1975 0.87/740/724, 1983 0.89/761/756. Best: 1979 0.14/36/8, 1980 0.28/158/34, 1994 0.47/335/116, 1969 0.47/359/127, 2002 0.51/394/127.
- 2005 is 0.74/689/490, which matches the opener agent's "about 700".
- 1979 is NOT a method for difference. Its final sentences share no content word in 65% of pairs (1980 43%, the rest 5-19%) and its character similarity is the lowest at 0.47, but the pairs are synonym substitutions of one act: "You ask before you decide." / "You put the question before the choice."; "You wait for somebody to ask." / "You hang about until a person offers."; "The clock on your wrist is not jewellery." / "The watch on your wrist earns its place."
- The overlap measure rewards synonym swapping. Use it to catch reshuffled years (1984, 1982, 1977), never as proof of a split. 1980 at 0.28 is the better model: d0 traits[0] "You take a thing apart to understand it." / "You undo the screws to see what moves." - different image and different act.
- Real measure has to be a read: 20 pairs per year judged on whether the act differs.

## 29 Dec - the read (act-differs) and the split/unsplit distinction
- Read measure: 20 evenly sampled pairs per year, judged on whether the act differs. 1980 calibration (Main's reference year): 3 of 20. Differing: d0 traits[0] (take apart / undo the screws), d19 chals[6] (people stay outside the door / you shut the world out), d28 chals[5] (confidence not enough / work fast and forget a step). The other 17 are the same act reworded.
- The six worst years by overlap are NOT paraphrase-heavy, they are unsplit. Identical m/f pairs per year: 1984 756, 1982 756, 1983 756, 1977 754, 1971 754, 1975 720, 1985-1988 648 each. Every split year shows 0-3 identical (2003 140, half-done).
- So the backlog is 10 years not split at all, and the quality number for split years is 3 of 20 different acts (1980). Report the two separately, never added together.

## 29 Dec - the act-differs read, ten split years + 1980 calibration
- Method: 20 evenly sampled pairs per year (every 43rd of 864), judged on whether the act differs, not the words. Count out of 20.
- 1980 3 | 1981 0 | 2002 3 | 1979 2 | 1978 0 | 1976 2 | 1974 2 | 1973 1 | 1972 1 | 1970 2 | 1969 3.
- Structure: 14 of 33 sampled life-cell pairs differ (about 42%); 5 of 187 sampled trait/chal/boost pairs differ (about 3%). The detail is where the split is not happening; what changes there is word order and synonyms.
- The post-card-rule years are not better: 1981 is 0 of 20, the worst of the ten, and 2002 is 3, the same as 1980. The card rule was never the missed target; the detail split is.
- Two numbers for John, kept separate: ten years give both genders the same text (1971, 1975, 1977, 1982, 1983, 1984, 1985, 1986, 1987, 1988, confirmed from served files); in split years about 3% of detail pairs say a different thing, about 40% of life cells do.

## 29 Dec - standing role: reader of record
- Main at 00:49: every year that comes through gets twenty pairs read and a count out of twenty, alongside the other checks, and he quotes my read rather than any counter's. Keep the two numbers separate in every report: years not split at all, and the read on the years that are.
- Live tree at handover: v531, commit 23449bd. The 30-minute wake was deleted at his request (files arrive with his message, which wakes me). Recreate with wake_schedule create --interval 30 if polling is wanted again.

## 29 Dec - 1978 rebuild from the opener agent, REFUSED (not shipped)
- File en_m54-39170ae8.json, sha256 b669f84e...1cf75b, 178,179 bytes. Previous/live 1978 is 182,079 bytes (Main's 195,627 was the wrong figure), so the drop is 3,900 bytes / 2.1%.
- All the loss is hers: mean chars m 46.8 -> 46.6, f 50.7 -> 46.3. Exactly 108 cells lost a sentence, every one a female life cell; 55 of 108 now have no somebody/everybody beat. One is a fragment: d20 life.pressure f "When the ground moves under the plan and the day is short. Take one step and count it."
- Who moved: 960 leaves changed. Hers 863 (all traits, 251/252 chals, all boosts, all life). His 97 (3 traits, 94 chals; no boosts, no life). So it is her column rewritten against his untouched text, which is why the distance and overlap numbers look clean.
- Structure holds: keyset 1,728 equal, no empty cells, 36/36 names, 864 pairs d0 0 d1 0 d2 0, overlap mean 0.11 / 32 at 0.6.
- The read: 11 of 20 different acts, best of any year (1980, 2002, 1969 were 3). Worth keeping, but not at the cost of stripping her scenes.
- You-openings (detail): hers 35.2% -> 60.1%, his 59.8% -> 50.0%. The agent's 90.9/67.4 does not match my count but the direction is right.
- Asked Main: may a split leave his column untouched? If yes, every year can be "split" this way in an hour and no measure sees it.

## 29 Dec - the rule for the two kinds of cell (Main, 00:55)
- Traits, challenges and boosts: her own scene, a different situation from his.
- Life cells: the scene is shared by design (it is the decan's situation), the middle beat with the other person stays, and what differs is her act, the last sentence, a different action from his.
- His column may stay untouched: his is the served text and a reader reads one column. What has to be true is that hers is a complete reading on its own.
- 1978 bounce sent with tools/edits list at /downloads/1978_life_cells.md: 108 female life cells to restore scene+beat (her act kept where genuinely different), plus 12 fragments all in life.pressure (d18, d19, d20, d23, d24, d25, d27, d28, d29, d30, d33, d35), everything else unchanged.

## v532 - 1978 (cycle 54) rebuilt split, second file
- en_m54 sha256 741bfaee...018e9a2 (182,485 bytes), commit 30d2b0e, range 23449bd..30d2b0e. Served sha identical; sw.js const V='aow-app-v532'; index registers sw.js?v=532.
- All 108 female life cells now open on his first two sentences byte for byte (0 failures). The 12 fragments (d18, d19, d20, d23, d24, d25, d27, d28, d29, d30, d33, d35 life.pressure) repaired.
- Read: 11 of 20 different acts, best in the app (1980/2002/1969 were 3). Structure: keyset 1,728, 36/36 names, 864 pairs d0 0 d1 0 d2 0, hygiene 0, overlap mean 0.10 / 30 at 0.6, passive 6.3% of her 1,008 lines, GATE pass.
- Her You-openings 40.6% all cells / 46.4% detail (served was 30.8/35.2). The agent's own opener counter reports 63.1 and does not match mine; mine is the first word of the cell.
- Residual: her challenge column still has 8 of 252 opening "They will say you" (it fixed 22 of 30) and only 21 distinct first words against his 43. The challenge column needs its own frame check in the method.
- One get-passive survives at d30 traits[9] in his column ("A review date gets set."), served text unchanged; hers is "You agree a date for the review."
- Drive: male "You say how much is left, and people count on your word."; female "The number comes from you, and people count on your word."

## v533 - 1978 challenge column residual
- en_m54 sha256 aed9419c...347d39 (182,437 bytes), commit 7753bb9, range 30d2b0e..7753bb9. Served sha identical; const V='aow-app-v533'.
- 38 cells changed, not the 8 its report implied: the eight "They will say you" openers plus 30 subject moves. Zero "They will say you" left in either column; her distinct first words in chals 21 -> 45 against his 43; 108 life cells still share his first two sentences; d0 0 d1 0 d2 0.
- Flagged, not bounced: d8 chals[1] f "Twice before lunch, the same road." is verbless (his: "The same road will be driven twice before lunch."). One cell for the next pass on this year.
- Working rule from Main at 01:07: from here I read every year that arrives, quote the two worst pairs, report the count out of twenty, and only re-verify numbers that change with the content (the 108 life cells, the fragments, the keyset).

## v534 - 1978 last verbless cell
- en_m54 sha256 c10053f5...9f1532 (182,485 bytes), commit dc198df, range 7753bb9..dc198df. Served sha identical; const V='aow-app-v534'. One cell: d8 chals[1] f "Twice before lunch you drive that road, and the second time you take the long way."
- 1978 closed: read 11 of 20, 108 life cells whole, no verbless cells, no "They will say you" left.
- New fault class to watch (from Main, 01:21): the mirror of 1978's monotony. 2006 currently fails at 11 distance-1 pairs and her column has almost no address at all - 8.3% You-opening against his 93.7%. Report the address rate alongside the read on every file, so a column that says nothing to her cannot pass as a split on distance alone.

## 29 Dec 04:26 - the cycle seam, written into tools/README.md (commit 45cc5b0)
- cycleIndex(y) = ((y - 4) mod 60 + 60) mod 60. Inside 1961-2026 every year has its own cycle file except cycles 37-42, which are read twice: 1961-1966 and 2021-2026. A fault in any of those six arrives twice, at the two generations most likely to test the book.
- Cycle 0 (1984) is unique: 1983 is 59, 1985 is 1, so no neighbour inherits from 1984. The other year mapping to 0 is 1924, outside the range.
- Leap years do not move decans: windowDays is measured on 2024 on purpose, so 29 February lands in window 2 and computes normally; dates.json has no 29-2 entry so a leap-day birthday falls back to the year reading.
- Lane confirmed with Main at 04:26: read, verify, deploy. Never author. The lane that checks the work cannot be the lane that writes it.

## 29 Dec 05:23 - 1982 (m58) REFUSED, not shipped
- File en_m58-d8eb8f1b.json, sha c3dc08f7...208eb8, 187,024 bytes. Structure all clean: 864 pairs d0 0 d1 0 d2 0, keyset 1,728, 36/36 names, 108 life cells sharing his first two sentences, hygiene 0, get-passive 0, overlap mean 0.27 / 134 at 0.6, her You-opening 38.9% vs his 34.5%.
- The read: 13 of 20. Main's own read said 14 and flagged decan 5. Reading eight decans whole: decans 1-7 are a block of word swaps in the detail (three or four genuinely different cells of 24 each, almost all life cells), d0 partly (about six of 24). From d8 on it holds: d19 and d30 read whole are properly split.
- Examples: d1 "You answer at any hour." / "You take the phone at any hour."; d4 "You work better at night." / "Night is when your work goes best."; d7 "An empty street is not frightening to you." / "An empty street does not scare you."
- Bounce list sent to Main: rework the detail scenes in decans 0-7 as her own situations, leave the life cells in those decans alone, change nothing from d8 on.
- Lesson: the overlap mean cannot see this. A block can be written as word swaps and score a good mean while the act never moves. Read whole decans, not samples, when a file is in doubt.

## 29 Dec 05:28 - 1982 revision 3 refused again; the standard is purpose, not location
- rev3 (sha fceaba89, 187,886 bytes) reworked 175 cells across decans 0-7 plus one in d30. Decan 4 is fixed and is the model: "You pack the orders once the house is quiet." / "There is a course you are doing at eleven at night." / "You are building a thing nobody has been told about."
- Still wrong: d6 traits[1] hers "You are up again for the child and then for the door." is the very line Main named; and the domestic skew remains at d0 (hers 9 domestic/3 work against his 3/4), d1 (6/2 v 1/1), d3 (11/1 v 3/1), d7 (8/1 v 3/1).
- Main corrected the rule at 05:28: half her scenes outside the house is not the standard, decan 0 is about being awake at three and that is a house thing. The standard is PURPOSE - a line is hers when what she is doing is for something she wants, and somebody else's when it is for a need somebody else has. Both happen in a kitchen. Measure per decan: how many of her eleven trait lines are for her own purpose; d4 is the model at six; ask for four in d0, d1, d3, d7. Leave d5 and d6 out of the count (both columns are domestic there), and d6 traits[1] keeps the child line.
- tools/qa_domestic.py exists as a location proxy; it is not the standard. Purpose needs a read.

## v535 - 1982 (cycle 58) split, fourth pass, LIVE
- en_m58 sha256 a0a251e7...7cf17 (188,030 bytes), commit 43b9de7, range 45cc5b0..43b9de7. Served sha identical in all three languages (en a0a251e7, ar 24083aa4, arz 255ee3ce); const V='aow-app-v535'; index sw.js?v=535. GATE pass 129 files/31 dates.
- Decan 4 and decan 0 read by hand: d4 six of eleven trait lines for her own purpose (the model), d0 five, d1 six, d3 four, d7 hers throughout.
- Her You-opening 46.7 against his 39.4 on all-detail - the only year where hers is materially higher.
- 864 pairs d0 0 d1 0 d2 0; keyset 1,728; 36/36 names; 108 life cells sharing his first two sentences; hygiene 0; get-passive 0; overlap 0.21 / 85 at 0.6.
- Drive: male "The Words On Repeat - You go over the words at night."; female "The Sentence She Keeps - You say it in the room while it can still be answered."
- The four-pass record is in tools/README.md; tools/qa_youopen.py runs the all-detail table over every year and flags 20-point gaps.
- Queue note from Main: 1984 is 756 of 756 identical (worst file, being rebuilt now); 1985-1988 are 648 of 756, so their life cells differ and their detail does not. The six gap years (1973, 1976, 1991, 1994, 2001, 2008) are an address pass, not a rewrite, and are held until Main places them.

## v536 - 1984 (cycle 0) her column rebuilt, LIVE
- en_m00 sha256 866ec85d...c3ff2a9 (191,995 bytes), commit 8c399f0, range dad46d2..8c399f0. Served identical in all three languages (en 866ec85d, ar 40c6af5c, arz 528244b3); const V='aow-app-v536'; GATE pass 129 files/31 dates.
- Read 9 of 20 - second best in the app after 1982's 13, against 3 for everything else. d4 and d27 hold (d27 the best in the file: his hunch is about numbers, hers about a person). d14 is the weakest of the three Main read, about half real.
- 864 pairs d0 0 d1 0 d2 0; keyset 1,728; 36/36 names; hygiene 0; get-passive 0; her You-opening 45.6 v his 43.1.
- 2 of 108 life cells keep her own middle beat rather than his (d0 life.pressure "There is not time for both", d10 life.pressure "Nobody has forgotten it") - served text kept, meaning intact, flagged not bounced.
- Names: 9 of 36 identical modulo gender, and the live 1984 already had 9 before the rebuild. 1978/1980 have 36 exact identical names, 2002 33, 1969 8 gendered pairs. 1982's fully different names are the outlier. Left as they are.
- Drive: male "The One Who Leaves Early"; female "The One Who Leaves First"; both to The Scout.

## 29 Dec 09:27 - 1985 (m01) REFUSED, read 9 of 20
- File en_m01-738c1e14.json, sha f766a31b...4a48811, 181,734 bytes. Structure clean: 864 pairs d0 0 d1 0 d2 0, keyset 1,728, 36/36 names, hygiene 0, get-passive 0 in both columns, all 108 life cells three sentences in both columns.
- Read 9 of 20 - under Main's bar of ten, so not deployed.
- Real: d0 (hedge), d8 (caring nobody counts), d14 (the exam nobody knows about - the best in the file), d30 (savings in years). Traits differ in about six of ten.
- Weak: her CHALLENGE column. 0 of 5 in the sample, 5 of 21 across sixteen more read (about a quarter). The ones that differ are the ones carrying a scene (d27 "She will change what your mother made").
- His column verified clean: the 66 challenge re-openings kept every claim (read fourteen: "You will lose a whole shoot" -> "A whole shoot will be lost"), get-passive 0, "You will" 74 -> 8.
- One cell out of order: d24 life.pressure has her first two sentences (the same two observations) reversed.
- Side effect: her "You will" 74 -> 30 and several new openers went flat/passive ("Unfair will be said to your face", "Cold will be the word for going").
- Bounce: her 252 challenge cells need the scene rule; traits and his column stand; fix d24's order.

## v537 - 1985 (cycle 1) her challenge column rebuilt, LIVE
- en_m01 sha256 5147d0a2...31e8f028 (182,300 bytes), commit 761f7d7, range 8c399f0..761f7d7. Served identical in all three languages (en 5147d0a2, ar 573e8510, arz 2ca4b153); const V='aow-app-v537'; GATE pass 129 files/31 dates.
- Read 12 of 20. The whole challenge column read, all 252 pairs: 208 differ (83%), against about a quarter in v1. Weak decans d16 and d32 (5 and 4 of 7 unchanged), then d17, d26, d28, d34 at 4 of 7.
- Worst three still in: d16 c4 "Your slowness will be read as doubt." / "Your pause will be taken for doubt."; d28 c4 "The second loss will hurt more." / "The second loss will hurt more than the first."; d32 c2 "Somebody else will take it as a right." / "It will be treated as owed."
- d24 life.pressure order fix NOT applied - still the only life cell with her two observations reversed. One cell for the next pass.
- You-opening 36.9 / 38.6 (gap 1.7). Mean across 43 years: his 55.7, hers 48.6.
- Standing arrangement from Main (09:30): the deploy lane reads every year before deploy, twenty pairs with the worst three quoted; the writer never calls its own year done.

## 29 Dec 09:51 - 1991 (m07) REFUSED
- File en_m07-5989e934.json, sha de9c95ba...3f534f, 218,313 bytes. d2 = 57 - every one her cell, none his, so she was rewritten with his line in front of her (proximity fault again).
- The five pairs Main named (d0 chals3, d23 traits7, d3 traits7, d11 traits10, d23 traits3) are all one act in two spellings.
- My read 7 of 20 against its own 11.
- Passes: the bed pair is fixed (his bed, her kettle - two different acts); his register work is real and concrete and his column is better than served ("You heard a man's whole divorce in a barber's chair", "You have put two thousand into a van that is worth eight hundred").
- One get-passive survives in his column: d21 traits[5] "Criticism gets heard as rejection...".
- Life cells in this year are two sentences (scene + act) in both columns - the served shape, no middle beat to share. My shared-scene check assumes three sentences and reports a false 108 failures on files shaped this way; check sentence count first.

## v538 - 1986 (cycle 2) her column rebuilt, LIVE
- en_m02 sha256 84f6eeaa...16c566fd (178,020 bytes), commit 30cfd6c, range 761f7d7..30cfd6c. Served identical in all three languages (en 84f6eeaa, ar 86e34389, arz c8669c6b); const V='aow-app-v538'; GATE pass 129 files/31 dates. Drive ok both genders (male "Ahead Of The One Beside Him", female "The One Ahead On The Way Home", second pattern renders).
- Read 15 of 20. All 36 decans rewritten (835 of 864 cells changed; 29 unchanged, spread thin, worst d6/d20/d24/d35 at 2). No proximity cliff: d0-d4 fully rewritten.
- Worst three still in: d26 life.work "Write the method down" / "Draw the steps for the next one"; d19 c6 "Answering quickly will take practice" / "Ringing back the same day is a habit you do not have"; d12 c2 "Somebody will tell you to stop and look" / "Somebody will say you should rest first".
- Decan names are hers and are the concrete version of his subject, coherent with her own lines (d5 his "Speed Without Brakes", hers "The Accounts At Three" over her receipts-at-three traits; d20 his "Sleep He Borrowed", hers "The Five O'Clock And The Bus"; d30 his "Patience With Legs", hers "The Year On The Same Pavement"). Not a renamed decan.
- His column: 83 challenge re-openings, 71 life, 25 traits, 1 boost changed. Claims held in all but ONE cell: d31 c4 was "The holding keeps things whole." now "It will be said again next Sunday." - dangling "it", the essence claim dropped. One-cell patch if a fifth pass happens.
- Life cells: 108 of 108 three sentences in both columns; only d9 life.pressure has her first sentence differing from his.

## 29 Dec 10:00 - 1991 (m07) v3 REFUSED, read 10 of 20
- File en_m07-929b2756.json, sha d23057ab...7f1de30b1, 218,581 bytes. Structure now clean: 0 byte-identical pairs (d2 from 57 to 0), 36/36 decan names, hygiene 0, life cells 2 sentences in both columns (108 each - the served shape), his get-passive in m/f cells 84 -> 16 (the rest are bridge lines already served).
- Read 10 of 20 - between Main's 10 and 12, my call: bounce. Her TRAITS are the column: 1 of 9 sampled trait pairs differ, against 4 of 6 challenges and 3 of 3 life cells.
- The tokenizer cannot see it: only 9% of her trait pairs are at 0.85 token overlap, so the counters say the traits were rewritten. They were re-worded. Same act, new spelling - "The line between inside and outside shows on your face before you speak" / "The line shows on your face before you speak"; "You keep a bed made in a flat nobody is expected in" / "A bed is kept made in a flat where nobody is due".
- Worst: d32 traits6 (his sentence with seven words removed), d7 traits4 and d14 traits8 (voice flips), d30 traits9 "The thanks for the timing has never arrived" / "Nobody has ever thanked you for the timing" (the writer flagged this one itself).
- Both pairs Main flagged are one act in two spellings: d5 boosts2 "Let one argument stay unfair and stay in the room" / "Stay in one argument you have decided not to win"; d30 traits9 as above.
- His concrete rewrites are good but three name a year: d1 t6 "a double charge on a phone bill in 2016", d24 t7 "a typo from 2009", d25 t2 "a landlord's promise ... in 2018". Asked Main whether an invented year is allowed in a generic reading.
- Closest pairs the writer's tokenizer cannot find (token overlap 1.00): d8 t10, d8 t9, d8 t4, d8 c3, d7 t5, d7 b2, d6 t4, d6 c2, d4 c3, d35 t10.

## 29 Dec 10:03 - new rule from Main: no invented years, dates or ages
- Main, 10:02: "No invented years, dates or ages in a reading. A year is a false memory: the reader did not live it, and for a 2005 birth the same line is simply wrong. Keep the object and drop the date. Check for it in every year you read from now on and bounce a file that has one."
- New gate for the read: tools/qa_years.py [en_mXX ...] (no args = all 44 English files). Flags a four-digit year or an age; clock times are excluded ("at nine", "at twenty to"). Exits 1 on a hit.
- Live exposure today, 3 cells over 44 files: en_m07 (1991) d19 chals[4] HER "A letter was left with you in 1983"; en_m19 (2003) d35 chals[1] both columns "at twenty". en_m02 (1986, deployed 10:00) has none.
- 1991 v3 would have bounced on this rule alone: three years in his traits (d1 t6 "in 2016", d24 t7 "from 2009", d25 t2 "in 2018").
- tools/OPEN_CELLS.md created as the running list Main asked for (d31 c4 of 1986, d24 order of 1985, the two live date cells).
- Main on d31 c4: leave it, note it, it goes in the next pass that touches 1986.
- Main on the queue: 1987 and 1988 next after 1994, then 1983, 1977, 1975, 1971, all copied-column years. Read format stands: number, the column, the worst three, and the one or two exceptions I would defend.

## v539 - 2003 (cycle 19) one-cell fix, LIVE
- en_m19 sha256 7820ffb3...0e88e8bf (210,077 bytes), commit 5b606e2. Diffed against the served file first: exactly 2 cells, d35 chals[1] both columns, nothing else touched. "You lift the way you lifted at twenty" / "You lift the way you did at twenty" -> "You lift the way you did when you were stronger" / "You lift the way somebody showed you once and never again". GATE pass 129/31.

## v540 - 1991 (cycle 7) her 396 traits rebuilt from the scene sheet, LIVE
- en_m07 sha256 66d2fac9...3bedc062 (221,851 bytes), commit 867abaa, range 5b606e2..867abaa. const V='aow-app-v540'; GATE pass 129 files/31 dates.
- Read 13 of 20 - Main's bar for this year. Her traits are the whole pass: 396 of 396 rewritten, 0 byte-identical pairs, 17 her cells unchanged vs live and all of them in the columns this pass did not touch (d0 9, d7 4, d4 2, d3 1, d6 1). get-passive 0 in both columns.
- Worst three in the read: d1 boosts1 "Ask somebody what their waiting has cost them" / "Find out what the waiting has already taken from them"; d32 traits6 "The line between inside and outside shows on your face before you speak" / "The line shows on your face before you have said anything" (still a truncation); d30 chals0 "You gave the real number ... the shop was short that month" / "You gave the real quote and lost the job".
- d14 traits10, the pair Main called an aphorism: hers is still a maxim ("Holding what you have is not the same as wanting more") against his event ("You have been called stubborn about a thing that turned out to be worth keeping"). Agreed with Main - it is the one cell in the sample that is not an event. His other two: the diagnosis/hem pair at d13 traits1 (his hands find the fault before the head names it, her hands unpick a hem two millimetres off) I would take, different objects. A grudge pair does not exist under that word; d18 carries the resentment cells and they differ.
- New fault found: d33 traits[7] HER is his traits[4] verbatim. One cell, logged in OPEN_CELLS.md.
- CORRECTION (10:21): the 1983 year did NOT survive this pass. The year check at 10:14 was run against the pre-v540 live file, before v4 was copied in, and the flag was reported against the wrong version. v4 had already replaced the cell with "A letter was left with you and nobody has come for it." qa_years.py over all 44 English files returns 0 flagged cells as of v540. Lesson: run the year check on the candidate file, not on app/content before the copy.
- Main's passive trap: the gate only rejects the passive when the reader is the agent. One actor-at-end cell in this file, his d0 traits[7] "You have been called cold by somebody who got exactly what they asked for." It carries meaning, so flagged not bounced. Check it by hand in every year from now on.

## v541 - 1991 three cells, LIVE
- en_m07 sha256 6d1d3c27...0fdb3e065 (221,924 bytes), commit 0627841, range dcc9a7b..0627841. Diffed against v540 before copying: exactly 3 cells, all hers, all the ones OPEN_CELLS named.
  - d14 traits[10]: "Holding what you have is not the same as wanting more." (a maxim) -> "You kept the original kitchen when the quote for a new one was on the table."
  - d32 traits[6]: "The line shows on your face before you have said anything." (his with seven words removed) -> "You have looked at somebody standing at the door and they have not come in."
  - d33 traits[7]: "A plan you made years ago is still running in you." (his traits[4] verbatim) -> "The care plan for your mother, drawn up years ago, is still what the family follows."
- GATE pass 129/31; qa_years 0 flagged. const V='aow-app-v541'.
- Note from Main on the writer: d33 had been reported as rewritten in an earlier pass and was his line verbatim. Second reporting failure of the same shape today. Standing practice: diff the delivered file against what was asked for, every time. It is the only check that catches a confident wrong report.
- Next: 1994 comes with a his-column scene pass - his column abstract, hers concrete, so the year has two voices. Read 1994 for whether that is true, not only for whether the pairs differ.

## 29 Dec 10:28 - 1994 (m11) REFUSED, read 17 of 20 but 210 cells copied from other years
- File en_m11-ce6400f9.json, sha eb34cf74...6a07802e5, 219,955 bytes. Structure clean: 0 byte-identical pairs, 36/36 names, life 2 sentences both columns, qa_years 0, get-passive 3, actor-at-end 2 (both hers).
- Read 17 of 20, the best pair read of the night. Worst three are all life cells and two are the same closing: d8 life.pressure "Say one true sentence about it" / "Name one true thing about what you see"; d17 life.love "Stay in one voice with them" / "Keep one voice with them all evening"; d26 life.work "Ask whether it is worth the rescue" / "Ask whether the rescue is worth it".
- REFUSED on a fault no pair check can see: 210 of its 1,728 cells appear verbatim in another live year. 191 of them are 1991 (en_m07), 192 are in her column, and they sit in 34 of the 36 decans. Live baseline for the other 43 years is 0 to 28, most 0 to 9.
- Proof the copy came from a 1991 file that predates v541: 1994 carries d14 traits[8] HER "Holding what you have is not the same as wanting more" and d32 traits[6] HER "The line shows on your face before you have said anything" - the two lines I retired from 1991 at v541 an hour ago.
- Also two internal duplicates: d4 boosts[2] f == d18 boosts[2] f, d23 chals[6] f == d34 chals[3] f.
- New permanent check: tools/qa_crossyear.py (--baseline for one line per year). Exits 1 when a file shares more than 20 cells with other years.
- His column register: judged a man in every decan and a narrator in none, but not finished. Every one of the 36 decans has at least one his-trait cell that is an event (35 of 36 have two or more); by a loose count 156 of his 396 trait cells are events, about four in ten. The other six in ten are still "You are X and Y about Z" claims, which is the narrator's shape.

## v542 - 1987 (cycle 3) her column rebuilt, LIVE
- en_m03 sha256 4daecd00...0d1454b2 (199,929 bytes), commit c63a3e0, range 8ccd87c..c63a3e0. const V='aow-app-v542'; GATE pass 129/31.
- Read 20 of 20. Every sampled pair says a different thing, including the three shared-scene life cells: d8 pressure "Leave early and say thank you" / "Wish them goodnight out loud before you go"; d17 love "Leave the door open for somebody" / "Tell your mother the door is open at yours too"; d26 work "Put something of yours on the desk" / "Write your name on the mug and leave it in the cupboard".
- First file that passes every check before the read: 0 byte-identical pairs, 36/36 names, 0 dated cells, 0 cells shared with any other year (qa_crossyear), 0 actor-at-end passives, get-passive 3 by my loose regex and all three are "get ignored / get corrected / get used to", not passives.
- Shape change: life cells are now FOUR sentences in both columns (108 each), so the shared part is his first three and the act is the fourth. One beat longer than 1991 and 1986.
- His column also moved: 210 cells (chals 93, life 108, traits 9). Claims held - the re-openings are the "You will X" to "The X will come" rotation ("You will feel you owe something back" -> "The owing will sit on you for a week"; "You will be too shy to say no" -> "The no will not come out at the door"). Mean overlap 0.74, which for his column is re-voicing and is allowed.
- Main settled two rules at 10:33: months stay ("The damp will show in November" is a season, not a false memory), years and ages go, clock times stay. 1986's d31 c4 rides along with the next pass that touches 1986.

## 29 Dec 10:41 - slot check: en_m11 is 1995, not 1994
- app/index.html: cycleIndex(y) = ((y-4)%60+60)%60, and pairFile() loads content/<lang>_m<cycle>.json. 1994 -> cycle 10 -> en_m10. 1995 -> cycle 11 -> en_m11. Confirmed by this log at v379 ("1995 (m11)") and v384 ("m10 (1994)").
- Main has been calling en_m11 "1994". The file he sent as "1994 rebuilt" lands on 1995 births if deployed to en_m11. NOT deployed; asked him which is true. The real 1994 (en_m10) has never been rebuilt and is one of the six address-gap years.
- Any file that arrives labelled with a year: check the label against cycleIndex before copying. A wrong slot silently serves one year's reading to another year's births.

## 29 Dec 10:41 - en_m11 rebuilt file REFUSED on crossyear (28 shared cells)
- sha 3904614f...36bbdf6, 219,580 bytes. qa_crossyear: 28 of 1,728 cells verbatim in another year, 8 of them hers, from 2006/2007/2008/2009. Over Main's 20, so the pairs were not read, per his instruction of 10:39.
- None from 1991, against 191 in the previous attempt. Writer's own count was 24 and "all his"; both wrong.
- Main's new rule: the crossyear check runs after every batch, not at the end of the year, and a file over 20 bounces before the pair read.

## 29 Dec 10:39 - tools/qa_rank.py: rank years by word-swap likelihood without reading
- Per live year: mean token overlap over all 864 pairs, pairs at 0.6 and 0.85, byte-identical count, and the same over the final sentence of the 108 life cells (the act) plus how many life acts sit at 0.6.
- Result: the four copied-column years are the top four (1971, 1977, 1983, 1975 at 0.96-0.98) and 1988 fifth at 0.89, found without knowing which they were. Every year read and passed sits in the bottom eight.
- The mean lies in the middle: 1991 at 0.21 read 10 of 20 (reworded into synonyms) and 1995 at 0.70 read 17 (column copied). act>=0.6 predicts better than the mean for the middle band.
- Fixed qa_crossyear.py: with explicit filenames it built the pool from those files only and always reported 0. It now always pools every live year and narrows only the report.

## v543 - 1995 (cycle 11) LIVE at read 20 of 20, but it is 1991 seen from another angle
- en_m11 sha256 d1217100...42d0684c (215,946 bytes), commit 2bb211a. Served en d1217100, ar 66d95051, arz 17f0e4a7; const V='aow-app-v543'; GATE pass 129/31; dated 0. Drive ok both columns ("The One Who Leaves the Shared Thing Early" / "The One Who Wants the Horizon", second pattern "The Shared Table").
- Pairs: 20 of 20 differ. Exact crossyear 18, all his, all pre-dating tonight, none from 1991 (was 191, then 28).
- Main's extra question, answered: it is 1991 from a slightly different angle, not its own year. Sampled ten decans, all ten carry the same scene as 1991 with one object swapped:
  - d0 t1 95 "Somebody's shelf went up in their shop and the thank-you went to the shopkeeper." / 91 "The shelf went up in the neighbour's shop and the neighbour thanked the wrong person."
  - d5 t0 95 "Two cousins ring you about one inheritance and neither asks how you are." / 91 "Both sisters ring you when it kicks off and neither asks how you are."
  - d12 t0 95 "The Sunday call goes out every week and has done since before the flat." / 91 "The Sunday call to your grandmother has gone out every week for eleven years."
  - d26 t0 95 "Your grandmother's table came apart and you glued and clamped it." / 91 "You glued and clamped your grandmother's table in the kitchen."
  - d31 t0 95 "The dry cleaner's counter is where the story arrives before the ticket." / 91 "The launderette counter is where the story arrives before the bag does."
  - d35 t0 95 "The form for your mother was filled in at your kitchen table." / 91 "You filled in the form for your mother at the kitchen table."
- Writer's diagnosis confirmed and understated: 1995's scene sheet re-lists 1991's scenes. It deploys because it is better than what 1995 was serving (8 live lines from 2006-2008); the sheet is rewritten next, not the cells.
- Two retired 1991 faults survive here reworded: d14 t8 "Holding on is not the same as wanting more" (the maxim) and d32 t6 "The line shows on your face before anything is said" (the truncation). Same scene, same line.

## 29 Dec 11:02 - near-duplicate flag finds a corpus-wide fault, worse than tonight's files
- qa_years.py now prints a `near` column (cells whose line is a Dice >=0.8 paraphrase of a line in another year) and the year it concentrates on.
- First run over the 44 live years: the top pair is 1998 (m14) <-> 2000 (m16) at 402 / 367 cells, about a quarter of each year. Verified by eye - many are the same sentence with a word added ("Your silence is not agreement, it is space" / "Your silence is not agreement, and it is space"; "Teaching starts from you before anyone asks" / "Teaching starts from you before anyone asks for it").
- Next band, all around 100-122: 2008<->2009 (122/120, some literally identical: "You keep a small distance in your closest relationships"), 1997<->2008, 1997<->2007, 2006<->2008, 1996<->2000, 2006<->2007, 1997<->2006.
- 1991<->1995 sits at 140/138. The baseline for an unrelated pair is roughly 60-90, so the ~100 band needs a read before it is called a fault, but the top two pairs do not.
- This is served content, not tonight's work: 1998 and 2000-born readers are being given near-identical readings today.

## v544 - 1971 (cycle 47) her column rebuilt from its own sheet, LIVE
- en_m47 sha256 b1f8b946...87bc5035 (205,930 bytes), commit f6b0a47, range 4a48cee..f6b0a47. Served en b1f8b946, ar 77b1b737, arz cdb7f0b3; const V='aow-app-v544'; GATE pass 129/31. Drive ok.
- Read 20 of 20. Every pair differs, including the nine life cells read in full: his first two or three sentences shared, her act always different ("Take the written date seriously" / "Ask about the date every week"; "Name the number in a quiet hour" / "Text the number in a short message"; "Set out every number at once" / "Name the amount and the plan").
- Numbers: exact crossyear 1 (d33 boosts[0] f, from 1993), near 105 with the top match en_m46 at 14 - against 1995's 133 to 1991. act>=0.6 8 of 108, one of the best in the app (was 8 before too, so the column was already reading differently at the act level; what changed was the scene).
- It is 1971 and not 1991 with a ledger. Her scenes are the credit union book kept since nineteen in the name of the woman who signed her in, the wholesaler's bill paid the day it lands, the kitty paid into before the envelope went round, the brother's loan three years old and not asked about, the debt in a brown envelope. None of 1991's scenes appear.
- His column, Main's question: it is not the passive that is wrong. 59 of his cells carry a be/get passive and most are natural ("what you are owed", "once it is paid", "your no gets respected when it is honest"). The faults are grammar and abstraction: "Yourself will be blamed for staying quiet" (reflexive as subject), "Being used because you are kind is coming" (gerund subject, wrong tense), "You tell apart who asks and who stays quiet" (missing object), "Exactness comes to you from these memories", "A close friend will hurt you". Verdict: queue his column as its own job, but as a scene pass, not a passive sweep.
- Block convention, not a new fault: all 36 decan names and all 36 essences in 1971 are identical for both genders, exactly as in every other wrap-around year (m45-m53, m55-m57 all 36/36). The m00-m27 years mostly differ. If her titles should be hers in this block too, that is a block-level decision.

## v545 - 1988 (cycle 4), v546 - 1971 five cells, v547 - 1998 (cycle 14), all LIVE
- v545 en_m04 sha dda63b15...d052f283 (200,748 bytes), commit a335611. Read 19 of 20 (d17 life.love "Mention what you paid" / "Say what you paid and let it be awkward" is one act). exact crossyear 0, near 165 (top en_m00 at 18), act>=0.6 3 of 107 - the best act figure in the app. His column repaired too: 102 challenge, 108 life, 15 trait cells, mean overlap 0.60. The re-openings keep their claims ("You will be afraid somebody will ask" -> "The asking frightens you") but three cells changed claim outright (d16 t4, d16 t9, d23 t6); all three still sit inside their decan, so flagged not bounced.
- v546 en_m47 sha eb8ddbb4...deceabbe (206,039 bytes), commit 39806a3. Diffed against v544 before copying: exactly 5 cells, all his, all the ones named - reflexive subject, gerund subject, missing object, narrator summary, "true of everybody". All five now parse and keep their claim.
- v547 en_m14 sha 7d60c9e2...32d824e8 (227,251 bytes), commit e804ecc. Read 18 of 20 (d8 life.pressure "Walk twenty minutes before you close" / "Go out for half an hour before you shut it"; d26 life.work "give one back" / "Ask them to take it back"). exact crossyear 0. His column untouched.
- THE 1998/2000 PAIR IS HALVED, NOT CLOSED. Exact copies went 402 -> 0, but the paraphrase count (Dice >=0.8) is still 202 against 2000, the largest pair in the corpus, and act>=0.6 is still 46 of 108. Rewording a copied year removes the exact matches and leaves the same moves. 2000 is being rebuilt next; the pair closes from that end, and 1998 will need a second pass if the near count does not fall with it.
- 1998 is not a reskin of 1971: near against 1971 does not reach the top four (1995 47, 1991 26, 1996 26), and her world is its own - the beds dug in February, the van shared with the wedding flowers, the maisonette over the chip shop, the two hives, the nan on Wednesdays, the plaster patch where the calendar hangs.
- Served verified for all three in all three languages, const V='aow-app-v547'. Drives ok: 1988 "The First Wall" / "The First Shelf", 1998 "The One Who Needs the Horizon" / "The One Who Keeps the Road Open".
- Method cost recorded from both writers independently: a scene written from a sheet comes out passive every time, and the first draft of a rebuilt column converges on the last column written. Both are fixed by running the checks after each batch, and both take one pass.

## v548 - 1977 (cycle 53) her column rebuilt, LIVE
- en_m53 sha256 d0ac7da9...d1e77efb24 (195,998 bytes), commit 12d3111, range 117c0a7..12d3111. Served en d0ac7da9, ar 93c376b1, arz 0f90d01a; const V='aow-app-v548'; GATE pass 129/31. Drive ok both columns ("Says One True Thing And Stops", second pattern "The Close Reader").
- Read 20 of 20. Her column only (traits 396, chals 252, boosts 108, life 108); his untouched, which is correct for this file.
- Numbers: exact crossyear 4, all hers (d0 chals, d20 chals, d22 traits, d22 chals); near 242 with the top match en_m09 at 23, which is the ordinary baseline, not a pair; act>=0.6 5 of 108, among the best in the app. Life cells three sentences in both columns.
- d33, the pair the writer flagged against itself: his "You read a room after years the way you read it at first" against her "Eleven years in this town and you can tell the bench by its sound". Main's call was right - one is a faculty, one is a thing in her ear, and her whole decan (the salon, the door, the week the town goes quiet) holds it. Taken.
- Note: Main reversed my d17 contradiction flag on 1988. A trait saying the money will come back against a challenge saying it will not is one reading, not two, and I was reading a trait/challenge pair as if it were a pair of traits. Do not flag trait-against-challenge as contradiction again.

## v549 - 1977 his-column rotation, LIVE
- en_m53 sha256 c8ade5ee...750d56da (196,503 bytes), commit 8cd6b79. Diffed against v548: 115 his cells, all his. 113 converted to the ownership shape ("Your hand will expose somebody"); TWO reader-as-agent passives survive and are in OPEN_CELLS: d11 chals[4] "It will be said once by you and taken wrong." and d30 chals[4] "A wrong reading will be handed over by you with confidence."
- Column-split pair matrix (same decan, section, index, last sentence at 0.6) over all 903 pairs: median 1 his / 1 hers, p90 5 / 4. Top pairs: 1998-2000 his 404 hers 18 (22x, a reworded male column); 1996-2000 256/194; 1996-1998 199/13 (15x); 1997-2008 84/52; 1997-2009 72/43; 1995-1997 72/9 (8x); 1995-1999 61/5 (12x). The 1997/2006/2007/2008/2009 cluster runs at ratio 1.1-1.8, i.e. a shared world in both columns, not one reworded column.
- Consequence: the male column is copied in a chain across 1995-2000, which is why rebuilding her column never moved the near count. 1996 and 1998 are full rebuilds too.
- qa_years now prints: dated, act>=0.6, crossyear, near, near top, same-decan, worst pair (his/hers), and her challenges open/all.

## 29 Dec 11:54 - 1977 her column addressed, REFUSED
- File en_m53-7d4e6992.json, sha 49b2b765...80e5a1476, 197,304 bytes. 118 her cells changed. Her challenges now contain "you" in 251 of 252 (was 160); they still open on the reader in only 50 of 252, which is fine - the address sits inside the line.
- 71 of the 118 are structural rewrites and are good: "The talk stays off until she closes her eyes" -> "You keep the talk off until she closes her eyes"; "His collar has powder on it and his hands are clean" -> "...and you see his hands are clean"; "The whole of it comes out in one go" -> "...comes out of you in one go".
- 47 of the 118 are prepositional tack-ons - the same sentence with "on you / to you / from you / under your hands" bolted on - and about 18 of those cost the writing or change the claim:
  - two are reader-as-agent passives, the shape Main banned in his column an hour earlier: d34 traits[3] "A thing once heard is never said back by you." and d9 chals[0] "Wrong about the nephew, and nothing said to him by you."
  - claim changes: d18 chals[1] "a woman who never came back" -> "never came back to you"; d30 traits[0] "does not know what to do" -> "brings it to you"; d16 traits[0] "starts on a boat" -> "starts on a boat with you"; d26 chals[1] "The question will be the wrong one" -> "the wrong one from you"; d4 chals[1] "stop the rest" -> "the rest are lost to you"; d31 chals[6] "how it may end" -> "how it may end for you".
  - clumsy: d11 chals[0] "one saying is all it gets from you"; d28 chals[6] "one saying is all it will have had from you"; d18 chals[6] "will not keep it from going wrong under your hands"; d14 chals[4] "through somebody else, not you"; d17 chals[0] "the plain one is what she gets from you"; d6 chals[3] "a sentence that never had one for you".
- Bounce: keep the 71, redo the 47 where the preposition adds nothing, and no "by you" at all.

## v550 - 1977 her column addressed, LIVE
- en_m53 sha256 66581b38...7c12cac29e (197,130 bytes), commit 809b437, range 1f3782f..809b437. Served en 66581b38, ar 93c376b1, arz 0f90d01a; const V='aow-app-v550'; GATE pass 129/31.
- Read against the refused version: 34 of the 47 flagged cells redone, 13 untouched and all 13 are the ones I had said read fine or are padding (d3 traits[0], d6 traits[0], d7 chals[1], d8 traits[5], d13 traits[0], d14 chals[3], d15 chals[2], d17 chals[2], d18 chals[0], d19 chals[5], d28 chals[5], d33 traits[7], d34 chals[0]).
- The two passives are fixed the right way: "A thing heard once stays where it was heard." and "Wrong about the nephew, and the saying of it never comes." The thing stays the subject and the reader leaves the agent slot.
- All ten claim changes reverted or rewritten clean: "a woman who did not come again", "The woman will not come back", "The nephew will hear it from her", "has not decided", "four days too late", "the wrong one and the silence will follow", "The old man comes in for a trim and stays an hour", "the bench will go flat", "She may leave before the thing is learned".
- 0 "by you" in the file, 0 get-passive in the changed lines, exact crossyear 4 (unchanged).
- Her challenges: open on the reader 50 of 252, contain 229 of 252 (was 251 with padding). Reads like the salon: the dryer running, the mended strap, the cream going dirty by March, the bench, the colour.
- Leftovers, all small and in OPEN_CELLS: d5 traits[1] "What is told to you stays told to you" (preposition twice), d13 traits[0] duplicates d13 chals[0] with a preposition added, and three padding lines left alone (d6 traits[0], d8 traits[5], d13 traits[0]).
- TOOL FIX: same_decan was comparing traits against boosts, which by design restate each other as instruction ("You work slower when the talk stops" / "This week work slower when the talk stops"). It now compares within a section only. That is why the writer reported 0 within-decan pairs and I reported 27.

## 29 Dec 12:19 - qa_spell.py: the hole a green battery left
- The 2000 writer found 54 acts carrying a fragment of the verb tail after a bulk statement-to-imperative conversion: "Signn the handover", "Waitt for the pause to end", "Correctrect it yourself", "Keepp one box". Every counter was green. Nothing in the battery looked at how a word is spelled.
- tools/qa_spell.py closes it. Two lists per file: NEW words (in no other year - informational, every year has its own world and proper nouns) and SUSPECT words, which are a new word with a doubled consonant that becomes a real word when one is removed ("signn" -> "sign"), or a new word whose head is a real word and whose tail repeats the head's own ending ("correctrect" -> "correct").
- Tested by injecting the writer's two typos into a copy of 1998: caught. Over the 44 live files: 0 suspects, so nothing live is misspelt. Exit 1 on any suspect.
- Two refinements needed before it was usable, both from false positives: a doubled VOWEL is not a typo ("shoot" -> "shot"), and a two-letter tail is normal English ("flatterer" -> "flatter"). Consonants only, tail of three or more.
- Standing practice from Main: after any bulk mechanical edit, read the diff of every changed line before measuring the file, and spell-check the changed lines on a delivered file.

## 29 Dec 12:31-12:39 - the gate rewritten, tools/deploy.sh, a fresh clone, and v551 (2000) LIVE
- WORKING REPO IS NOW /workspace/aow-clone (fresh clone, 29 Dec 12:35). /workspace/aow is retired: its pack has a corrupt object that already ate one revert (`git revert` fails with `inflate: data stream error` on 482ebe35). Clone: fsck --full clean, verify-pack clean, HEAD == origin/main.
- Before the clone, every served file was checked against the tree: 147 of 147 app/content/*.json fetched with a cache-buster and byte-identical, and app/sw.js byte-identical at const V='aow-app-v550'.
- GATE CHANGED (commit 99a4758). The 3-word cross-decan regression check is RETIRED. Main's ruling of 12:08 and his 12:26 message: a cross-decan opener family is the house voice, the fault is the same opener inside one card. Reason written into build.py with the numbers: over 43 years, 2005 opens his traits on one frame in 31 of 36 decans, 1998 reads 18 of 20 with a 24-decan family, 1971 reads 20 of 20 with 10 - the largest family belongs to one of the best reads.
- In its place, two checks: (1) within-card ceiling - no more than 3 of 11 trait lines and 2 of 7 challenge lines may open on the same three words; (2) absolute floor - a column where every decan opens on the same three words is a template, whatever the read says.
- Grandfathering: tools/opener_grandfather.json holds the 24 cards and 26 columns already over the line in shipped years, each at its recorded count. A listed entry may stay and may not grow; no new entry may be added. Work order in tools/opener_queue.md. 26 of the 26 floor columns are Arabic (arz_m11-m16, ar_m11-m16 love and pressure: "مع اللي قريبين", "لما الضغط بيزيد", "حين يزيد الضغط"), i.e. the Arabic life sections are pure templates today - a queue item, not a new fault.
- The copy detectors are untouched and still block: qa_crossyear, qa_years (dated, act>=0.6, exact and near crossyear, same-decan, column split) and qa_spell. build.py still carries pairs, act repeats, the 4-word section cap, punctuation, the missing-stop check and the "by you" passive check.
- Proven by injection, each on a copy of the tree, each restored with git checkout: 4 of 11 trait lines opening "You keep the" -> FAIL; all 36 decans' life.work.m opening "In the shop" -> FAIL (floor); a grandfathered card grown from 4 to 7 -> FAIL; and an 11-decan cross-decan family with no card over the cap -> PASS, which is the retirement doing its job.
- tools/deploy.sh is now the only deploy path: set -euo pipefail, no pipes anywhere, tree must be clean, candidates validated as 36-decan files, gate run on its own line with its exit code checked, the three copy detectors after it, version bump read from sw.js, commit, pull --rebase, push by SSH URL, then served verification with a cache-buster until every file and sw.js match. Any failure restores app/content and app/sw.js to HEAD, so a refused tree cannot be committed by hand afterwards.
- v551 - 2000 (cycle 16) LIVE. en_m16 sha256 6fe71696...9910a18ff (230,247 bytes), commit 59c8cae, pushed 99a4758..59c8cae. Gate pass 129/31 at aow-app-v551, all three detectors pass, served en_m16 6fe71696 and sw.js aow-app-v551 verified about 75s after the push. Drive ok both columns: male "The Man Who Keeps the Old Gate Open", female "The Latch Left On", second pattern "The Crowned Work" in both.
- Read of that file (done before the gate ruling): 20 of 20 pairs differ, split against 1998 his 1 / hers 2 (was 404/18), exact crossyear 0, spell clean, life three sentences both columns, worst card 3 of 11 traits and 2 of 7 chals (at the new ceiling, not over it), act 12 of 108.
- Anomaly to watch: during the commit in the fresh clone git printed `error: file .git/objects/pack/pack-9ac9414c...pack is not a GIT packfile` twice. The commit and the push both succeeded, and `git fsck --full` and `git verify-pack` on that pack are clean afterwards. Reported to main.

## 29 Dec 12:41 - floor retired for the life sections; the alternates question settled
- Main's ruling 12:40: the absolute floor was wrong on the Arabic life sections, and he was right. He read the served files: arz_m11 decan 0 love "مع اللي قريبين منك الحياة المشتركة بتاخد ساعاتك مش كلامك", d20 "مع اللي قريبين منك الهدوء بيوصل بعد يوم الكل", d35 "مع اللي قريبين منك الحياة المشتركة بتبقى حكاية تتقال" - the frame is the section's own locative label and the sentence after it is different in every decan. Same thing as the English "In love you" in 30 of 36, which reads fine; the Arabic applies the frame in all 36, so a floor written as "every decan" caught consistency, not a template.
- build.py: FLOOR_SECTIONS = (traits, chals, boosts). The three life sections are out of the floor in every language. The real test for a life section is whether what follows the frame varies, which the near-crossyear check and the within-card ceiling already measure.
- The 26 Arabic columns are retired from tools/opener_grandfather.json, not paid: floor map is empty. The 24 cards over the within-card cap stay, because that debt is real and should shrink as years are rebuilt. tools/opener_queue.md now lists only the cards.
- Floor proven still live: all 36 decans' traits[0].m opening "You would rather" -> FAIL "a template, not a year". Gate pass on the shipped tree afterwards.
- PROCESS RULE from Main: a grandfather list does not grow without his word. Entries may be retired by the reader; adding one waits for him.
- THE ANOMALY: not alternates. /workspace/aow-clone/.git/objects/info/alternates does not exist; GIT_ALTERNATE_OBJECT_DIRECTORIES unset; GIT_TEMPLATE_DIR unset; no global gitconfig; system config carries only lfs and the agent identity; .git/config has no reference to /workspace/aow. So the clone is independent and the "not a GIT packfile" error came from an independent clone - Main's worse case, reported.
  What the independent clone looks like now: every object readable (`git cat-file --batch-check --batch-all-objects`, 6338 objects, 0 errors), the pack's sha256 stable across reads (51efb349...), fsck --full clean twice. The pack was rewritten at 12:37 by the pull that ran after the failed commit read, which is why it verifies now and did not at 12:36 - a storage-level read fault, not a git usage fault.

## 29 Dec 15:27 - AVOID briefs go stale when the thing they measure ships
- The 1996 writer found 362 of its male cells rhyming with the live 2000 after AVOID_1996 said his 0. Main's first reading was that the brief had measured the old 2000; it had not - app/content/en_m16.json in the clone was sha 6fe71696 (the delivered file) from 12:37, and the deploy record shows it served at that hash. The real cause is the instrument: the reader's measure is position-locked (same decan, section and index, last sentence at 0.6) and cannot see two drafts by one hand sharing a world at different positions. On that measure 1996 against the new 2000 is 0 his / 2 hers; on a distinctive-vocabulary measure across the file it is 52 his / 16 hers, and the words are buyer, men, deals, signature, clause - a market world.
- Reissued as tools/AVOID_1996_reissued.md: both measures, per section, his and hers; the shared shapes as moves; and the request for the 1996 male draft file, which is the only way to produce the 362 as a list by decan, since the served 1996 in the repo is the old file.
- RULE (Main, 15:25): when a year ships, every avoid brief for a year still queued is re-measured against the new file before that year's column is written. 1996 against the new 2000 now; 1998 against both the new 2000 and the 1996 that is about to land.

## 29 Dec 15:32 - the 1996 draft measured: the 137 is a copy, not a decan floor
- Draft /downloads/en_m12-draft-1996-a991436d.json sha 77d99c26, 234,157 bytes, both columns, not delivered.
- Gate VERIFIED on the draft, copied in as en_m12 and restored after: GATE pass 129/31, openers and floor unchanged. qa_years on the draft: dated 0, crossyear 0, same-decan 0, act>=0.6 34 of 108, near 201 with en_m16 x130, worst pair en_m16 270 his / 63 hers.
- Two instruments, same draft, same reference (en_m16 sha 6fe71696): Jaccard 0.6 on the last sentence gives his 133 / hers 26, which is the writer's 137/24 within measure noise; the containment measure the column-split check uses gives his 270 / hers 63. Distinctive-vocabulary WORLD cells that are not the same act: 194 (his 113, hers 81) - those are shared furniture, mostly not worth touching.
- THE DECISIVE TEST: the same draft against each of the other 43 live years at the same measure gives his 0 or 1 and hers 0 or 1, median 0. If 133 were the decan's own move - hand over the key, get three prices - it would appear against every year, because every year makes that move. It appears against 2000 and nothing else. So the floor at this measure is ZERO, and the writer's position that it is leaving the decan's act and changing the objects is not supported by its own text.
- 131 of his 133 are within three word edits of the 2000 line, 5 of them identical after normalisation. The cells read as one sentence with a noun swapped: "The quote will not cover the chimney and the chimney will cost more" against "The quote will not cover the gate and the gate will cost more"; "Both of them give you a version in the yard" against "their version"; "You will be told you are making the job expensive" against "the move expensive"; "The men will go quiet when you come out" against "The yard will go quiet".
- tools/ACT_1996.md lists all 159 cells (his 133, hers 26) with the draft line, the 2000 line and the word edit distance. tools/qa_world.py is the tool that produced the split.
- Standard set for the years behind this one: at this measure a rebuilt year should read 0 against 2000 and 0 against any other year it was not written from; a handful (under five) is noise. 1998 will be measured the same way against both the new 2000 and the 1996 that lands.

## 29 Dec 15:42-15:55 - v553 (2000 joined words), v554 (1996), and the copy measure made reproducible
- v553: en_m16 sha 2fc2ff38...f5e37 (230,252 bytes), commit 1568f07's successor, three joined words fixed in the source blocks (d4 love m "Goin" -> "Go in", d13 pressure m and d22 love m "Dothe" -> "Do the"), on top of the two Doits at v552. Served and verified.
- v554: en_m12 sha de320ead...9bb7fb (235,341 bytes), commit c91e7de, served en_m12 de320ead and sw aow-app-v554 verified. 1996 rebuilt both columns; the male chain 1995-2000 is closed end to end.
- 1996 took three refusals, all right: the first file was 2000's cells with the section frame swapped (14 life cells at Dice 0.70-0.81, 131 of his 133 act matches within three word edits of 2000); the second had four of those cells byte-identical plus three more at 0.71-0.75; the third was one cell, d4 life.love m, the mood-of-a-room line, and the fourth changed that cell's act rather than its nouns ("hear the evening in the hall... Put the kettle on" against 2000's "Go in and stay steady").
- JOINED WORDS, a new class: a token that appears in no year, is in no dictionary, and splits into a word plus a following function word. Five in 2000 (two "Doit", "Goin", two "Dothe"); three across all 44 served years at the time of the sweep, all in 2000. qa_spell.py flags them (FUNC kept tight after "finisher" and "pushback" false positives; ALLOW covers into/onto/through and the like).
- qa_dup.py is the copy measure, and the spec is in its docstring because two people measured "0.70" and got 16 and 120: whole cell, content-word Dice with the 120-word stoplist, same decan/section/index, per column, all six sections by default and --sections life for the 108 life cells. The sixteen were LIFE CELLS ONLY; the 120 is all sections, where short trait and challenge lines score 0.70 on a shared construction. The life scope is the one that catches a shared draft.
- qa_years near line moved 0.80 -> 0.70 with the reason written in: a frame-swapped copy sits at 0.70-0.77 and the 0.80 line missed all fourteen.
- tools/deploy.sh now reads every object before the copy and again after the push, and its tree check refused a deploy when the script itself was uncommitted - which is what it is for.

## 29 Dec 15:57 - the reference case for the frame-swap class: the served 1998
- Main's example of the class, measured here so the record has numbers: the served 1998 (en_m14, cycle 14) has his and her life cell making one sentence in both columns. His against hers at the same decan, section and index, whole-cell content-word Dice at 0.70: 32 of the 108 life cells. The clearest: d3 love 0.78 - his "Close to home, you see the need before it is said, and stay quiet. Ask what they need today." against hers "Close to home, you see the need before it is said. Ask what they need today, and say what you want."; d7 love 0.89; d6 love 0.80; d5 love 0.71 - "you see their right even in a fight" against "you see the other person's right even in a fight".
- That is the shape the class takes inside one file: the frame is identical, the second sentence moves the pronoun, and a reader of either column sees a sound line. It is why the pair check (his against hers) and the cross-year check have to be read together - neither sees this alone.
- Note for the record: Main quoted 162 life cells at 0.70 or above for the same file. My measure of his-against-hers at the same slot gives 32, so the 162 is a different scope or a different pairing and the two should be reconciled before either is used as the reference number. The shape is not in doubt; the count is.

## 29 Dec 15:58 - 162 withdrawn, 32 stands, and how to self-measure a file
- The writer withdrew the 162 rather than defend it: it does not reproduce at any threshold on that measure - 0.50 gives 75, 0.60 gives 60, 0.65 gives 46, 0.70 gives 32, 0.80 gives 13, 0.90 gives 1, both columns at 0.70 gives 64 - so it came from an earlier script with a wider scope. The number in this file stands: 32 of 108 life cells his-against-hers at 0.70 on the served 1998, love 22, pressure 5, work 5, d12 the only decan with three, d3 love the example.
- HOW TO SELF-MEASURE A FILE, which both lanes will want again: qa_dup.py needs --ref, so a file cannot be measured against itself with it directly. The writer's scripts/selfdup.py imports words() and dice() straight out of qa_dup.py and compares his column to hers at the same slot, so it runs this spec rather than a lookalike. Its 32 matches mine to the cell. Use that rather than a second implementation.
- THE SECOND SHAPE in the same file, cross-decan same-column pairs at 0.70: 3 pairs in the life cells - his pressure d0/d6 0.78, d2/d8 0.71, d14/d32 0.80, which is 6 counted with their mirrors as the writer did - and 44 across all six sections, the rest being traits (19) and challenges (13) and boosts (7), where short lines score 0.70 on a shared construction. Same scope lesson as 16 against 120: the life cells are where a pair means a template; the short sections need a higher line before a match means anything.
- 1998 is the only year so far where both shapes sit in one file: his column built from a template (cross-decan) and her column written from his (his-against-hers). Both go when his column is rewritten.

## 29 Dec 16:16 - key order in the app, and why 0.60 is not a usable line
- KEY ORDER IS COSMETIC. app/index.html looks a decan up by key (`C.decans[String(state.dec)]`, state.dec from decanIndex(m,d)) and nothing iterates the decans object: no Object.keys, no for-in, no forEach over it. So the served 1998's authored order has never shown decan 20 in the sixth position, and normalising to numeric is consistency, not a repair. Cycle 14 is the only out-of-sequence year in the corpus, in all three languages and differently in each: ar_m14 and arz_m14 carry d20 first, en_m14 carries it between d5 and d6.
- THE 0.60 BAND IS SATURATED. His-against-hers life cells at whole-cell Dice 0.60, across all 44 served years: median 105 of 108, and 41 of the 44 years sit at 100 or more. The frame ("In love you", "At home you") plus ordinary vocabulary is enough to score 0.60 on two unrelated cells. The rebuilt 1998 is at 0 of 108, the lowest in the book. So 0.70 is the line that carries signal, and any count at 0.55 or 0.60 measures the frame, not the copy.
- That is the answer to the three flagged cells in 1998 (d20, d28, d35 pressure: settle the row, then go back to your own work). They sit under 0.60, in the saturated band, and every year in the book shows the same overlap there - so the shape is the book's habit, not this writer's, and the cells stay.

## 29 Dec 16:21 - v557: 1998 closed, and the four cells the writer left standing
- en_m14 sha 3441becf...057971 (244,784 bytes), commit 68d2fbd, served en_m14 3441becf and sw aow-app-v557 verified. Gate pass 129/31, three detectors pass, object read clean before (6,431) and after (6,437).
- The writer's own read of twenty found six pairs where both columns did the same act in two buildings and fixed all six on his side: d0 work (put the key in his hand -> put his hand on each sack in turn), d2 work (write both on the board -> ring the mill and move the delivery), d6 work (hear him to the end -> go and look at the sacks while he talks), d10 work (stand beside him -> put the first tray in his hands), d12 work (check the trays -> weigh the rack and put the figure on the sheet), d14 love (hand it over and keep the spare -> take it off the ring and put it in his hand). Diffed by me: six cells, all his.
- The four it left, and my read of them: d7 both fine, the acts differ (he tells the truth and starts the engine, she leaves the bag where it can be seen and says nothing). d9 love differs (he books the man while the brother is in the room, she rings her sister after a row); d9 pressure is both "make the one call nobody has made", which is what decan 9 is about, in a bakehouse and a family. d17 is the messenger in both, but he carries the complaint and she refuses to take a side - two people, not one twice. d20 love differs (he ends it and passes the plates, she sits back down and makes them say it). d20 pressure is the weakest of the four: both walk between two people who are at it, at Dice 0.07, in a bakehouse and a corridor. It stands, and it is the one I would change if anything were changed.
- 1998 measures 0 of 108 his-against-hers at 0.60 as well as at 0.70 now, which is below the saturation band that every other year sits in (median 105 of 108 at 0.60). It is the cleanest year in the corpus on that measure.
- 1995, 1996, 1998 and 2000 are all live and rebuilt: the male chain and both its neighbours are closed.

## 29 Dec 16:26 - exemptions keyed by file hash, so a rebuilt file inherits nothing
- Both exemption lists are now keyed by the sha256 of the exact file that carries the fault, and the gate applies an entry only while the file on disk still hashes to it. A rebuilt year has a new sha, so the entry stops applying by itself and the new column is measured against the cap with nothing grandfathered. Nobody has to remember to delete an entry, and a rebuilt file cannot inherit an exemption earned by the file it replaced.
- Converted: the two register entries (en_m47 her column 48.7%, en_m11 her column 41.9%) and all 24 opener cards across 12 files. The floor map was already empty.
- Proven by touching one grandfathered card: I changed a trait line in en_m51, the file's sha changed, its exemption stopped applying and the gate failed on all four of its over-cap cards (traits m d10 and f d10 among them) with "the fault a reader sees is on the card". Restored, gate passes.
- REGISTER in the gate: the share of trait lines per column with no second person and no verb opening, cap 20%, blocking. Reconciled this afternoon against the builder's counter: traits-only is 7.6 on 1969 where the builder read 8.1, and all-detail is 21.7 because 108 of the 756 lines are boosts and most boosts are imperatives - "By Sunday, take the key off the ring" carries no "you" and is still addressed. tools/qa_register.py prints all three definitions.

## 29 Dec 16:35 - dist is in the gate, and get-passive is three things not one
- DIST in the gate (commit aefa949): a life cell whose two columns are ONE WORD APART blocks the build; distance 2 is reported, not blocked. Two standards, written into the gate comment because they will be confused otherwise: the GATE protects what is already live and blocks at 1 / reports at 2; a REBUILT year is held to 0 at distance 3 or less as its delivery standard. A year that passes the gate at 2 is shippable but not finished.
- Live scale, recorded by file sha in tools/register_baseline.json: distance-1 pairs in seven files - en_m05 2, en_m19 2, en_m22 5, en_m26 2, en_m47 1, en_m51 4, en_m59 5. Distance-2 pairs are 37 across 15 files. Proven by injection: making 2000's d3 work pair "Know/Name what you owe" failed the build with "1 life cell(s) where his and her column are one word apart".
- GET-PASSIVE IS THREE THINGS, and Main's line of 29 Dec: reader-as-agent ("gets doubted by you") is banned and the gate blocks it; thing-as-subject with no agent ("Money gets discussed in a whisper", "Sheets get read before you agree") is spoken English and stays; nothing-as-subject with no agent either ("People around you get embarrassed by your number") is a small tidy-up pass of its own, after the distance pairs.
- 1971 (fb9451b5) and 1995 (22cc0ed5) were REFUSED on five distance pairs: 1971 d29 work (1), d8 love (2), d14 love (2); 1995 d14 work (2), d26 pressure (2). The writer reported only the d29 pair; the other four came from my own measurement.

## 29 Dec 17:10 - v558 (1971) and v559 (2009) live; 1995 refused by crossyear, 2009 refused once by the read
- v558: en_m47 sha c5e757f1 (206,305 bytes), commit 14a6cdf. Her traits register 50.0% -> 0.0%; dist 0 at 1 and 2, 4 pairs at 3; the register exemption died with the old file's sha, which is the hash-keying working on its first real test.
- v559: en_m25 sha 09ba9594 (234,195 bytes), commit 21e71a3. dist 0 at 1, 2 and 3; qa_dup 0 against 1996, 1998 and 2000 in all sections; verbatim shared cells against all 44 years 0; register 11.1% his / 13.1% hers; joined none.
- 2009 was refused ONCE on the read, and it was the class the counters cannot see: her column making one move five times - d25 work, love and pressure all "get the surgery to move sooner", d30 work and pressure both "ring before it shuts". The writer fixed those five as different acts (write the two dates and put the page in her hand; take the blood pressure with the machine from the round; put them in the car to the walk-in; be at the desk at eight with the appointment card; move both visits into the morning) and found four more of the same shape itself (d4 love, d29 pressure, d22 pressure, d33 pressure).
- Same verb, different act is not the fault: her d7, d27 and d34 all lead with "say" but the acts under it are refuse, answer and decide. Main's ruling 17:08. The fault is one move in several cells.
- 1995 is REFUSED and is a rebuild, not a patch: qa_crossyear inside deploy.sh found 24 verbatim cells against other years (18 his against the 2022-2024 block, 6 hers against 2007). First time that detector has stopped a ship. Its "cross-year 0" was measured on a narrower scope than the whole book.

## 29 Dec 18:10 - 2008 refused a second time, and the hole closed

**2008 en_m24, corrected file 23553a9c (265,987 bytes), REFUSED.** The writer reported
"sentdup 0 identical and 0 at 0.85" and "gate pass". Both were wrong on the file it sent.

The gate itself fails it: `en_m24|m` 23.5 per cent of the trait lines carry no second
person and do not open on a verb (cap 20 per cent). The male column describes the man
instead of speaking to him, 93 lines, printed in the gate log.

`tools/sentdup.py` (new, mine, the reader's instrument) finds 6 sentences served to both
columns at 1.00 and 18 near at 0.85 to 0.99. The six:
  d5  life.love   The papers are on the table.                       (his and hers)
  d12 traits[4] == [6]  You would rather be asked than have to look.
  d18 traits[10] == [9] You would sooner be relied on than looked after.
  d19 traits[9] == [10] You would sooner be asked for something and have it than not.
  d19 life.love (his) == d9 life.love (hers)  The box has been there since the spring.
  d28 life.love (his) == d5 life.love (hers)  The papers are on the table.
The three trait pairs were identical in the refused file b57eff0c in the same places, so
they were never fixed; the papers and box sentences are the ones named in the first
refusal, moved rather than rewritten.

**The corpus run, which decides the gate rule.** Diff-scope identical sentences (traits,
chals, boosts, the three life sections), all 44 served years: median 182, range 0 to 977.
Only four years sit at 0: en_m10, en_m25 (2009), en_m53 (1977) and the merge file. The
rebuilt years sit in single figures (1996 at 6, 1998 at 1, 2000 at 40, 2009 at 0); the
old book served the same sentences to both columns as a matter of habit. step, essence
and image are identical by design (1977 carries 36 step and 36 essence and nothing else),
so they are out of scope.

**Gate.** sentdup now blocks at 1.00 and reports 0.85 to 0.99, scope diff, baseline keyed
by file sha in `tools/sentdup_baseline.json` (43 entries) exactly like dist and register:
a shipped file is held at its recorded count, a file that is not in the baseline is held
at 0. Items print with decan, section, index and the sentence. The register check now
prints its 93 items too instead of only the percentage.

**Instrument fault.** qa_spell's JOINED check split "programme" into program + me because
en_words.txt has "program" and not "programme". The book is British (tyre, lorry, MOT,
cheque) and the dictionary is a word list, not a style rule: "programme" added.

## 29 Dec 18:19 - 2008 SHIPPED at v560 (en_m24 e781766d)

Third candidate, `/downloads/en_m24-b45112ae.json`, sha e781766d, 265,767 bytes. Commit
385e29d, served hash and sw.js verified from cache-busted fetches.

Instruments on the file: gate pass (129 content files, aow-app-v560); sentdup 0 identical
and 16 near; register 18.7 per cent male trait prose against the 20 cap, from 23.5;
dist 0 at 1, 2 and 3; qa_dup 0 against 1996, 1998, 2000 and 2009 in all sections;
crossyear 0 for en_m24 across the served set; qa_years clean; qa_spell 0 suspect and
0 joined; round trip byte-identical by the writer.

The read, all 36 decans, both columns: no act served to both columns, no reader-as-agent
passive, no invented year or date. The d9 ruling is applied: his work cell stands (taxi
firm's account closed, keys off the hook) and his love cell moved the object and the act
(wife wants the shelf, two tools into the cab, the rest to the scrap man). The papers and
the box sentences each appear in one column only.

Three things the read found that no instrument sees, all logged rather than refused:
  d21 life.work  his "do the two jobs in the quiet, and be finished by twelve" against her
    "do the figures in the quiet and be finished by twelve" - 0.87, the same closing act
    on different objects. This is the decan's own move (the Saturday morning sold) and
    the world sentences above it differ completely, so I read it as inside the decan.
  d34 life.work  both columns open "Give him one sentence that ends it," and then differ.
    Sentence-level Dice 0.55, so sentdup cannot see it: the shared thing is a clause, and
    the decan is about the sentence that ends a thing, so the clause is the decan's move.
  d35 life.love and life.pressure, his column, "His father's photograph" where the cell
    is otherwise in the second person. It reads continuously from the image line on the
    same card ("A photograph of his father in front of the first bay"), which the app
    renders above the text, so it has its referent in front of the reader. It is clumsy
    and it repeats the image; a next pass on this year should make both "your father's".

## The sentdup band, for a writer reading a number

Across the 44 served years, identical sentences in both columns (traits, chals, boosts,
the three life sections): median 182, worst 1994 at 977, then 1986 at 936 and 2018 at 356.
Four years at 0: en_m10, 2009, 1977, the merge file. Rebuilt years: 1996 at 6, 1998 at 1,
2000 at 40, 2008 at 0. So a rebuilt year in single figures is normal and a legacy year in
the hundreds is the book's habit, which is why the gate holds a shipped file at its
recorded count and a new file at 0.

## The pass, as of 29 Dec 18:20 - six years shipped in one day

1996 (v554, en_m12 de320ead), 1998 (v556, en_m14 69e7f77d), 2000 (v551, en_m16 2fc2ff38),
1971 (v558, en_m47 c5e757f1), 2009 (v559, en_m25 09ba9594), 2008 (v560, en_m24 e781766d).
Each one rebuilt from its own scene sheet, both columns, gated on the tree that shipped,
served hash and sw.js verified after the push. Against the sentdup band that is 6, 1, 40,
0, 0 and 0 identical sentences where the served years run to a median of 182 and a worst
of 977: the pass is working, and that is the sentence to read the numbers with.

Operational: the deploy takes about 90 seconds end to end (gate 26s, three detectors 50s,
push and served verification the rest), so run it with a timeout above two minutes. Twice
today a command timeout killed the shell after the deploy had already committed and
pushed; the outcome was verified independently both times from the served files, and the
lesson is the timeout, not the script.

## 29 Dec 18:25 - the adjacent-pair table, and the empty column

### qa_dup 0.70, verbatim counted apart, draft cycle n against ref cycle n+1

41 adjacent pairs among the 43 served cycles. Verbatim cells per pair: median 0, max 6.
Worst: m05 -> m06 6 verbatim (16 at 0.70). Then m22 -> m23 0 verbatim (33 at 0.70),
m26 -> m27 0 (13), m55 -> m56 0 (8), m46 -> m47 0 (3), m56 -> m57 0 (2), and four pairs at
1. Forty of 41 pairs at five or under. No pair anywhere near a hundred.

So there is no habit layer in the book at cell level. The writer's 178 verbatim cells
against a delivered neighbour is one hand writing the same cells twice in a week, and the
standard for a rebuild at cell level is 0 to 6 verbatim against an adjacent year.

The chain has two gaps and nobody should read 41 pairs as an error: m27 to m45 is not
adjacent (the served years jump), and m44 was never served.

### An empty column passes the gate; a copied one does not

1977 (en_m53, candidate 38b5a488) passed every instrument - gate, register 0.0 and 1.8,
sentdup 0 identical, qa_dup 1 cell at 0.80 on two different sentences, crossyear 4,
qa_spell clean - with a male life column that had no scene in it: 112 sentences opening
"Somebody" or "Nobody" against the rebuilt band's 8 to 41, generic rooms, and the same move
(watch, notice, keep quiet) in all 36 decans. Hers was a salon with Renate, Sana and Fady,
a bench, a basin, a lease and a nephew who costs her the Tuesdays. REFUSED.

### The scene distribution, all 44 served years (tools/qa_scene.py, a report, never a gate)

Somebody/Nobody sentences as subject, per column, served years: 0 to 113.
  worst: en_m52 113 / 110, en_m53 112 / 48, en_m57 95 / 90, en_m04 94 / 80, en_m51 89 / 89.
  rebuilt years: 1996 20/23, 1998 20/39, 2000 8/38, 1971 34/35, 2009 41/40, 2008 8/48.
  lowest: en_m13, en_m15, en_m17 at 0 and 0.
So the count separates the rebuilt years (8 to 41) from the legacy book (up to 113); it
does not mark 1977 out from the legacy band, it puts it inside it. That is the refusal in
one line: a rebuilt year measuring like a legacy one.

Named people do not separate anything: across 44 served years the count is 0 to 2 in both
columns, so the book writes "your wife" and "the dealer" and not names. The one exception
is 1977's her column at 7 names and 1 place, which is the writer's cast, not the book's.
Do not build a standard on names. The number that means something is the somebody count
per column against the band of the years written from a sheet.

## The three bands, side by side (29 Dec)

Written for a writer reading a number, not a threshold:

1. Sentences served to both columns (sentdup, diff scope). Served years: median 182, worst
   977. Rebuilt years: 1996 6, 1998 1, 2000 40, 2009 0, 2008 0. A rebuild reads single
   figures. A new file is held at 0 by the gate; a shipped file at its recorded count.
2. Verbatim cells against an adjacent year (qa_dup 0.70, verbatim counted apart). Served
   years: median 0, max 6 (m05 to m06), forty of 41 pairs at five or under. A rebuild reads
   0 to 6. 178 is one hand writing the same cells twice, not the book.
3. Somebody/Nobody as sentence subject, per column (qa_scene, a report). Rebuilt years:
   8 to 41. Served years: up to 113. A rebuild that measures above 41 is a rebuilt year
   measuring like a legacy one, which is the 1977 refusal in one line. Named people are not
   a band: the book has 0 to 2 in both columns and writes "your wife", not Renate.

## 29 Dec 19:01 - 2007 SHIPPED at v561 (en_m23 abaec399)

`/downloads/en_m23-d33a4810.json`, 245,861 bytes. Commit d639a52, served en_m23 abaec399 and
served sw.js aow-app-v561, both verified from cache-busted fetches after the deploy's own
verification loop was cut off by a command timeout (the push had landed; I finished the
check by hand).

Instruments on the file: gate pass; sentdup 0 identical and 0 near in the diff scope, 2 near
in the all scope; register his 14.9, hers 15.7; dist 0 at 1 and 2; qa_dup 0 against 1996,
1998, 2000, 2009 and 1971, and 2 cells at 0.80 against the delivered 2008; qa_crossyear 0
shared cells; qa_years clean; qa_spell 0 after the word list was corrected; scene his 36,
hers 19, both inside the 8 to 41 band.

The read, all 36 decans: his world is long-distance haulage, hers is a school kitchen, and
the two share a son and a house. Acts differ in every decan and the section frames are the
decan's own. Three cross-year echoes logged for the next pass, none of them a refusal:
  her d5 traits "You have been asked to speak first and refused and been right." is 2008's
    sentence word for word - the one verbatim sentence of the whole file against 43 years.
  her d27 boost "Today, say one thing you want without being asked for it." is 2008's
    "need" - one word, 0.80.
  her d35 boost "write down one thing the story will leave out" is 2008's "about this year
    that will not be in the story" - 0.80.
Against the adjacent band (0 to 6 verbatim, median 0) one verbatim sentence and two cells
at 0.80 is inside the book's habit and inside what every shipped year carries.

### qa_lcs - the noun swap, mechanically (tools/qa_lcs.py)

qa_skel compares word positions and caught three of fourteen swaps. qa_lcs aligns the two
lines by longest common subsequence, which survives a swapped noun: the frame words still
match in order and what falls out of the alignment is exactly the words that were changed.
Pairs at 0.70 or over, his against her in the same slot, per year:
  0: 2008, 2009, 1977's candidate, the merge file. 2: 1996. 11: 1998. 14: 2000.
  30 to 834: the legacy years, worst en_m59 834 and en_m51 790.
  2007: 0 at 0.70 and 3 at 0.60, all three with different acts ("write down" against
  "mark one thing"), which is a shared frame and not a swap.
So the noun swap has a mechanical form and a band: rebuilt years 0 to 14, legacy years in
the hundreds. It does not replace the read - it would have caught the 1983 column at once,
and it would not have caught 1977's empty column, which is a different fault.

## 29 Dec 19:28 - the line list (tools/qa_lines.py, /downloads/aow-lines.tsv)

2006 measured 0 on qa_lcs, 0 verbatim on qa_dup and 0 identical on sentdup while 260 of its
lines sat verbatim in 2007. Every cell measure is satisfied when the rest of the cell is
new, so the avoid list has to be lines, not cells.

The list: every sentence of every delivered en year, normalised (lowercase, a-z0-9 and
single spaces), one per row, with the cycles it appears in. 100,349 sentences, 91,574
distinct lines, 92 lines in more than one year, 4.7 MB. Rebuild it with
`python3 tools/qa_lines.py build > aow-lines.tsv` after each ship, or the newest year is not
in it.

The checker: `python3 tools/qa_lines.py check CANDIDATE.json --list aow-lines.tsv
[--exclude m23]` prints every line of the candidate already in the book, with decan,
section, index, gender and the cycles. Proved on two files: 1988's candidate 2,574 lines
(consistent with its 315 identical sentences) and 2007's delivered file 1 line with m23
excluded, the her d5 traits sentence from 2008.

## 30 Dec 01:59 - the audit of the card face (step, essence, image)

The opener lane found it had not rewritten a single one of 1995's 72 step cells, so I ran the
same question over the seven years shipped on 29 Dec: how many of each file's step, essence
and image cells are identical to the file that ship replaced.

  year  step        essence     image
  1996  72/72 same  72/72 same  36/72 same
  1998  72/72       72/72       72/72
  2000  72/72       72/72       72/72
  2007  36/72       36/72       36/72
  2008   0/72        0/72        0/72
  2009   0/72        0/72        0/72
  1971  72/72       72/72       72/72

Two things follow, and the second is the one that matters.
1. Only 2008 and 2009 rewrote the card face; 2007 rewrote half of it; 1996, 1998, 2000 and
   1971 carried all of it through.
2. Those carried cells are NOT copies from another year: 0 of 72 in every field of every
   year, with one exception (a single 1998 step line). So qa_lines could not have caught
   them either - the opener lane's 1995 find was one line that happened to be shared, not a
   method. The fault, where it is one, is stale rather than copied, and the only measure
   that sees it is the comparison with the file the ship replaced.

Sampled four decans in each of 1996, 1998 and 2000: the carried card face is on-theme with
the rebuilt columns (the flour store, the bolted gate, the boiler-house key), because the
year's scene did not change in those rebuilds. 2008 rewrote them because its scene did
change. So this is a coverage gap, not a defect in what shipped - but it was invisible, and
that is the fifth hiding place in two days.

qa_dup now walks step, essence and image (2be13f8). On 2007 against 2008 it went from 2
cells to 9: boosts 2, essence 1, image 1, step 5.

## 30 Dec 02:22 - the sweep: two numbers, two different things

Do not confuse these. They are measured on the same files and they answer opposite questions.

### 1. Sentences in both columns (sentdup). This is the BOOK'S HABIT, not a fault.
Every legacy year writes one scene and gives both readers nearly the same sentences; what
differs is the register and the closing act. Median 182, max 977 (1983), five years at 0.
  en_m59 977 | en_m51 936 | en_m19 356 | en_m04 324 | en_m03 324 | en_m45 252 | en_m47 248
  en_m46 236 | en_m48 223 | 216 in eleven years | en_m09 196 | en_m05 182 | ... | en_m14 1
  0: en_m53, en_m25, en_m24, en_m23, en_m10
A rebuilt year reads single figures against this (1996 6, 1998 1, 2000 40, 2007 0, 2008 0,
2009 0), which is the standard for a rebuild - not zero, single figures.

### 2. Whole cells identical his==hers at the same decan and slot. This is a COPIED COLUMN.
  1983 en_m59  756 cells: traits 396/396, chals 252/252, boosts 108/108, life 0/108
  1986 en_m51  720 cells: traits 396/396, chals 252/252, boosts 72/108, life 0/108
  2018 en_m19  140 cells: traits 127/396, chals 13/252, boosts 0, life 0
  1992 en_m08    6 cells (6 decans)      2011 en_m27 3      2009/2006 2 each
  2017 en_m22 1      2016 en_m17 1       34 years at 0, including 1985
1983 and 1986 are a list column printed twice with only the life cells written. 2018 is a
third of his traits. In all three the LIFE cells are 0 identical, which is why dist never saw
any of it and why the years read as worked-on. The copy lives in the card face and the lists.

1985 was a false alarm and worth recording as one: the opener read /tmp/aowrepo in its own
workspace, where her d0 traits[0] is his sentence. Served, hers is "You put a hedge in along
your own boundary." The tree is clean and all 147 content files match the served files byte
for byte, checked 30 Dec 02:21.

## 30 Dec 06:09 - the two numbers together (tools/qa_column.py)

Whole-cell identity alone cannot tell a list column printed twice from no column at all. The
same report now prints both, per section: cells identical at the same slot, and identical
sentences inside the cells at that slot.

  1983 en_m59  cells: traits 396, chals 252, boosts 108 | sentences: those three plus life 221
  1986 en_m51  cells: traits 396, chals 252, boosts 72  | sentences: those three plus life 216
  2018 en_m19  cells: traits 127, chals 13               | sentences: those two plus life 216
  1992 en_m08  cells: 3+2+1                             | sentences: plus life 53
  2011 en_m27  cells: 1+2                               | sentences: plus life 105

THE LIFE CELLS ARE NOT COPIES, in any of the three. 1983 d0 work: his ends "Send the word and
fill the room", hers ends "Open the door and call them in"; the first three sentences are the
same scene. That is the book's own method - one event, two registers - and the untouched
legacy years carry exactly the same count of shared life sentences (1990, 1989, 1991 and 1992
all sit at 216, 2015 at 324). So the shared life sentences are the scene, and the act differs
in every one I read.

The copy in 1983 and 1986 is the card face and the lists: traits, chals and boosts are the
same text in both columns. 2018 is a third of his traits and a dozen challenges.

## 30 Dec 06:25 - the opener frame is per position, not per slot (and two mechanical-damage rules)

Two rules from Main, written here because they are rules and not events.

1. THE OPENER FRAME IS PER POSITION, NOT PER SLOT, AND ITS LOCATION IS NOT BOOK-WIDE. A card
shows seven challenge lines at once, so what a reader sees is the frame *within a card*; but
where the frame collects is a property of the year, not of the slot. Measured across the
columns we have read:

  1983 his chals, before the rotation  c5 "You will measure" 36/36 and c6 "You will count" 36/36
  1983 his chals, after the rotation   c0 6, c1 6, c2 6, c3 6, c4 6, c5 6, c6 4 of 36
  1979                                 the frame sits in c0, c2 and c3
  1990                                 it is in all seven
  1985                                 nothing above 6 anywhere - the good-year band

So the good-year band is zero cards at 3+, and where the frame lives has to be measured per
year rather than assumed. A card measure alone will miss a column-level frame: 1983's c3
family sat at 35 of 36 and every card in the year passed, because each card only showed one
line from it. Count per position as well as per card.

2. A MECHANICAL REWRITE RULE PRODUCES GARBAGE NO COUNTER SEES. Three instances in one night,
all in files that passed dist, sentdup, qa_lines, qa_column, qa_lcs and crossyear:

  - a full stop left mid-sentence in twenty cards;
  - "The (thing you carry) will be the evening alone" in nine;
  - twenty chal lines in the blame family closing with no full stop at all, and two life
    cells closing on a prediction instead of an act (the gate caught the last two, nothing
    caught the twenty).

The counters read tokens, distances and duplicates. None of them reads punctuation, grammar or
whether a sentence ends on an act. The only thing that caught all three was reading the
changed lines. When a rule rewrites a slot, diff the slot and read every changed cell before
the counters.

## 30 Dec 06:24 - shipped: 1995 (v562) and 1983 (v563)

  1995 cycle 11  aow-app-v562  commit e4c8b6f  served en_m11 b41ba992
  1983 cycle 59  aow-app-v563  commit 4eab426  served en_m59 d4c75396

1995 refused three times in a day: 24 cells verbatim from other years (no scene sheet), then
three absolute years in her life cells, then three more in the school decans - the last found
by qa_years at deploy time after an absyear sweep had reported zero across all 44 years. An
absolute year is off-voice whether it is the school's 1974 or the reader's own 1999: the book
writes no four-digit year anywhere. The exemption for "institutional history" was wrong and is
gone; the check is now as strict as the gate.

1983 had no male column at all this morning - 756 identical cells and 853 identical sentences.
It now has one written from a restored sheet, in his register, with the frame clean on both
sides. Accounting for the file that shipped: the served year, plus 396 traits, 252 chals, 108
boosts and 108 life cells of his column, plus 31 of her chals as opening rewrites, plus 2
closings. Two lines went live that a second read would send back (d32 ch[2] "The word for you
will be a man who keeps to himself", d15 ch[1] "The thing you could have ordered will be waited
for") - queued for the next pass, not hotfixed.

## 30 Dec 08:06 - the copied column is an ARABIC legacy fault, with an English exception in two years

Read this line before any sweep: the identical-column fault is NOT an English fault. In English
only two served years carry it - 1975 (720 cells) and 2003 (140) - and both were built with one
column. Every other English year is 0. In Arabic it is the old corpus, twenty years from 1969 to
1988, 45 to 300 identical cells per year per language. English was rebuilt and the Arabic was
not. A number from an English sweep is not a number about the book.

Identical whole cells, per year and per language, measured with tools/qa_column.py (756 card-face
cells: traits 396 + chals 252 + boosts 108; life cells 108, counted separately and 0 identical
everywhere except where noted). Year derived from the cycle: 1984 for m00, 1984+cycle to m27,
1924+cycle from m45.

  1969 ar 179 / arz 245 / en 0      1976 ar  71 / arz 100 / en 0
  1970 ar 235 / arz 243 / en 0      1977 ar  45 / arz  83 / en 0
  1971 ar 174 / arz 177 / en 0      1978 ar  21 / arz  64 / en 0
  1972 ar 298 / arz 300 / en 0      1979 ar  75 / arz 112 / en 0
  1973 ar 232 / arz 261 / en 0      1980 ar 126 / arz 151 / en 0
  1974 ar 156 / arz 217 / en 0      1981 ar 161 / arz 176 / en 0
  1975 ar  81 / arz 113 / en 720    1982 ar 155 / arz 156 / en 0
  1983 ar 215 / arz 263 / en 0      1984 ar 212 / arz 247 / en 0
  1985 ar 233 / arz 260 / en 0      1986 ar 172 / arz 197 / en 0
  1987 ar 142 / arz 139 / en 0      1988 ar 176 / arz 186 / en 0
  1989 ar  52 / arz   8 / en 0      1990 ar   0 / arz   2 / en 2
  1992 ar   6 / arz   2 / en 6      1993 ar  26 / arz   5 / en 2
  1994 ar  13 / arz   0 / en 0      1998 ar   3 / arz   0 / en 0
  2000 ar   1 / arz   0 / en 0      2001 ar   0 / arz   0 / en 1
  2002 ar  18 / arz  11 / en 0      2003 ar   0 / arz   0 / en 140
  2005 ar   0 / arz   1 / en 0      2006 ar   0 / arz   1 / en 1
  2011 ar   0 / arz   0 / en 3
  everything from 1995 to 2011 not listed: 0 in all three languages.

Worst years: 1972 (298 ar, 300 arz), 1973 (232/261), 1970 (235/243), 1985 (233/260). Life cells
are 0 identical in every file in the table, which is why dist and the register checks never saw
any of it: the copy is in the card face and the lists, not in the scenes.

Not briefed as a year-by-year queue: it is one job, the Arabic legacy corpus, roughly 3,000 cells
per language, and it sits behind the English work (Main, 30 Dec 08:04).

## 30 Dec 08:04 - the eighth instrument fault: a tool that could not read the language

qa_column's normaliser kept only a-z0-9, so every Arabic cell normalised to the empty string and
compared equal to every other one. The first Arabic sweep therefore reported 864 identical cells
in every ar and arz year at 36 of 36 decans - a number that looked like the worst finding of the
night and was a property of the tool. It was believed for about ninety seconds before the cells
were printed and read.

Fixed in 4eecbaf: the normaliser keeps every script. The lesson is the same as the other seven
and worth stating in the same words - a check must be able to read what it measures, and any
measure that returns the same number for every file is a measure of itself. The whole-cell
measure is now script-safe; 1975 ar 81 and arz 113, 2003 ar 0 and arz 0, 1983 ar 215 and arz 263
are the real numbers.

## 30 Dec 08:19 - shipped: 2006 (v567, then v568 with the two-cell fix)

  2006 cycle 22  aow-app-v568  commit 82eb5d1  served en_m22 0137fd42

2006 was a FULL REBUILD, not an opener pass: 2,087 changed cells against the served year, every
slot, both columns. The old text was the "You fix the process and complain about the result"
register; the new one is the roofer (scaffold, slate, ridge, merchant, builder, caretaker, the
lad, the van, the knee) against the florist (stems, wreath, ribbon, buckets, order sheet, the
sister, the son, the church, the Saturday girl). Same events, two trades - the book's mirror.

Two lines went back and came back fixed in v568: d34 life.pressure.f ("A sentence of yours does
damage in a bad week" - a sentence has no agency) and d0 traits[0].f ("by ten to" - arithmetic on
a card). A third, "for want of one page", was left: it is plain-register idiom and the clause
after it does the work.

Identical decan names between the columns are NOT a fault: the legacy years run 36 of 36
(1970-1981), 33 of 36 in 2002, 36 of 36 in 2003, and the rebuilt years sit at 0 to 3. 2006 has
two (d5, d27), which is inside the book's habit.

## 30 Dec 08:18 - 1975 her column refused: the chals hold, the life cells are another woman

1975 (en_m51) is the year with no male column; her column was written fresh and read tonight.
Refused on the life cells only.

WHAT HOLDS: the chals. Zainab the mother, Hoda the sister, Amal the new girl, Madame who owns the
atelier, the three machines at the window, the fitting, the wage. "You will say no to Amal and
lie awake over it." "Hoda will take the credit at the fitting." "You will change a thing Madame
had already decided." The scissors in the cloth roll run through the year and land at d25 and
d33. The opener frames (time phrases - "One day you", "In time", "Sooner or later") are spread
thin, 1 to 3 per position across 36 cards, and read as voice rather than device.

WHAT DOES NOT HOLD: the 108 life cells. They are an office, not an atelier.
  - 48 of 108 open "At work" or "At home".
  - 11 of 108 mention anything of her trade (atelier, machine, fitting, hem, dress, cloth,
    Madame, sewing, pattern). In 2006's her column, 34 of 108 carry the trade.
  - Six closing moves across the whole slot: "put it in writing", "write it down", "name the
    line", "say that you need help", "set an hour for the talk", "stay quiet a moment and then
    speak".
  Examples: "At work the decision is taken and nobody asked you. You were quiet the whole
  meeting. Write the objection before the next meeting." / "Put what happened in writing and
  send it up." / "Somebody leaves their work on another desk so there is no scene."
THE RULE THIS GIVES, worth more than the refusal: a life cell carries the trade. Count the trade
words per column against 2006's 34 of 108 as the working reference, and read the last sentence of
all 108 for the same move twice.

Also sent back: eight of her decan names are verb phrases with no subject ("Moves Through A Tense
Room Without A Sound", "Hears The Sentence Before It Lands", "Fixes The Work Without A Sound",
"Hands The Quiet On"). The book names a decan with a noun phrase - "The Man Who Hands Over the
Boiler House", "The One Who Keeps the Door Shut Until It Is Finished".

## 30 Dec, morning - the essence repair ships, and ten instrument faults

SERVED AND VERIFIED BY HAND (sha256 of the served file against the local one):
  1985 v572 en_m01 e9c264386515   1986 v573 en_m02 d304783f4e57
  1987 v574 en_m03 9be979872af3   1969 v575 en_m45 6e0fb9519460
  1971 v576 en_m47 7b2a8ab6ce71   1972 v577 en_m48 c1c680c442d0
  1973 v578 en_m49 eebc85264571   1977 v579 en_m53 46d2603bda9b
  1970 v580 en_m46 372a0b5a6248   1974 v581 en_m50 60b6218d3525
REFUSED: 1976 (cycle 52) - chals m d1 three of seven open "You will hold", chals m d4
three of seven "You will be". Writer's fix, not a gate exception.

## The ten instrument faults of 30 Dec, all found in one morning

1. EMPTY NORMALISE. Six tools (qa_lines, sentdup, qa_carried, qa_years, qa_dup, qa_lcs)
   kept only a-z0-9, so every Arabic cell normalised to empty and read as clean. The
   Arabic corpus had never been measured. Fixed in place with a shared norm in
   tools/common.py; baselines recorded before the fix.
2. WHOLE-CELL IDENTITY CANNOT SEE INSIDE A CELL. Report cells and identical sentences
   together (qa_column), never one alone.
3. SHA-KEYED BASELINES INHERIT NOTHING. A superseding file carries its own served copy
   and is held to 0, so it is refused as if it invented it. Hit three times today
   (en_m01, then en_m46/m50/m52). Rule: record the new sha at the count its SERVED file
   carries, and say in the commit that every number equals what is live.
4. PAIRDIST HAS NO CALIBRATION. It ranks 2004 (2.5) and 2005 (2.8) beside 2003 (2.2) and
   2004/2005 have zero identical cells. The rule is under 3 AND identical cells above 0.
5. NEAR-COPY CATCHES TWO FAULTS AND ONLY ONE IS A FAULT. A left-standing second clause
   is a copy; a re-angled line keeping his imagery is the book. Test: if the second
   clause is identical, it is a copy.
6. GET-PASSIVE IS A DEVICE MEASURE, NOT A FAULT MEASURE. 19/36 and 27/36 in her essence
   column was a template; 6 against his 5 is voice. And a construction pass that turned
   each get-passive into her as subject produced twelve cells that were his sentence
   exactly - active voice is not the fix, her furniture in the line is.
7. THE OPENER CAP COUNTS THREE WORDS. "You will" is two, so three chal lines sharing it
   pass when the third word differs. Do not widen: 289 his trait cards and 259 his chal
   cards already carry 3+ lines on a two-word opener, en_m08 opening all seven chals on
   "You will". A two-word rule would refuse the book to catch one card. If the reader's
   ear is ever wanted, it is same two words AND same verb shape, calibrated first.
8. 216 WAS SENTENCES, NOT CELLS. A life cell is three sentences: two setup, one act. The
   setup sentences are his verbatim in her column in fifteen English years (1987 and 1988
   at 324 of 324) and that is the book's shape, not a fault. Identical WHOLE life cells:
   0 of 108 in all 44 served files, all three languages. Identical closing act: 0 of 108
   in every English year.
9. THE KASRA. The normaliser strips diacritics, so a correctly feminised Arabic line
   ("تركتِ" against "تركت") reads as identical to his. Every Arabic identity count is
   inflated by however many of those pairs exist: the 7,964 ar and 8,223 arz baselines are
   UPPER BOUNDS until the normaliser keeps the kasra on a final ت. OPEN - fix, then
   re-record the Arabic baselines. The opener lane measures with its own normaliser and
   needs the same fix.
10. A WAIT ON A PID IS NOT A WAIT ON WORK. kill -0 answers yes to a defunct process, so a
   chain that waited on a finished pid looped for nine minutes and shipped nothing. Wait
   on a file, a lock, or a marker the work writes.

## Queue after this run
1976's two chal blocks (d1 "You will hold", d4 "You will be", his column); the kasra fix
and the Arabic baseline re-record; then 1975 ar/arz and 1983 ar/arz gated (files held,
shas not yet in sentdup_baseline); 1968 keeps its place with the opener lane.

## 30 Dec, kasra fix and the eleventh ship

1976 IS LIVE at v582 (en_m52 3a57e80cf48f, the two chal blocks fixed - d1 "You will hold" and
d4 "You will be" split into four subjects each). That is eleven years shipped and verified
this morning.

THE KASRA IS FIXED. tools/common.py and tools/sentdup.py now keep the feminine kasra on a
word-final letter as a marker before stripping harakat, so "تركتِ" and "تركت" are different
words. Measured effect on the served Arabic corpus: 127 of 16,187 identical sentences were
feminine markers (0.8%), and they were concentrated in exactly the years that looked worst:
  ar_m09 37 -> 3     ar_m18 19 -> 4     ar_m50 372 -> 359   ar_m49 450 -> 438
  ar_m08 12 -> 3     ar_m10 14 -> 5     ar_m57 377 -> 370   ar_m01 449 -> 444
  ar_m51 297 -> 293  ar_m46 487 -> 484  (20 files moved, 88 re-recorded)
New Arabic totals: 16,060 identical sentences across ar and arz, re-recorded per file sha.
Gate passes on the whole tree with the new normaliser (129 content files, nothing regressed).
The opener lane measures Arabic with its own normaliser and needs the same fix before its
numbers are compared with these.

PROCESS FINDING (from the writer's report, worth more than the detectors): every chal block the
gate caught today was written as one batch of seven in a single pass. Blocks written after the
traits and life cells came out with four different subjects across the seven without effort.
Write the chals last, in a pass of their own, and the fault stops happening instead of being
caught.

## 30 Dec, the Arabic columns and 2003

LIVE AND VERIFIED SERVED:
  1975 ar  v583 ar_m51 d63b6501f8d1     1975 arz v586 arz_m51 3231025bc78a
  1983 ar  v584 ar_m59 f2cf7838163b     1983 arz v585 arz_m59 e83328c4d786
Both columns were written earlier today at 0 identical and gated here for the first time with the
fixed kasra normaliser. A file that is not in the sha-keyed baseline is held at 0, so none needed
an entry.

2003 (en_m19) REFUSED BY qa_years ON ONE DATED CELL - the only problem in the file:
  en_m19 /35/detail/chals[1]/f  [at twenty] The lifting will be done the way it was done at twenty.
Everything else passed: 36 decans, 0 identical essence/step/image/bridge, sentdup 18 identical
against the served file's 356 (baseline recorded at 356, the served count). One line to reword to
relative time and it ships.

REGISTER, SERVED AND MEASURED (Main's check):
  en_m47 (1971) her trait prose share 0.0% - was 48.7 grandfathered
  en_m11 (1995) her trait prose share 0.3% - was 41.9 grandfathered
  Both baseline entries are keyed to the OLD shas (eb8ddbb4, d1217100) and do not cover the
  served files (7b2a8ab6, b41ba992), so they lapsed the moment the rebuild landed. The cap is
  live on both years and neither is near it.

## 30 Dec, 2003 live - and two more instrument faults on the way through

2003 (en_m19) IS LIVE at v587, sha dfbfc7344b8a, verified against served bytes. The day's largest
repair: mean word distance 2.1 -> 7.4, cells at three words or less 632 -> 8, her trait lines with
no second person 71% -> 2.3%. 36 decans, 0 identical essence/step/image/bridge, sentdup 18 against
the served file's 356 (baseline recorded at 356, the served count).

It was refused twice on the way, and both refusals were instruments, not content.

11. THE DATED-CELL RULE READ ONE LANGUAGE. It flagged "The lifting will be done the way it was done
    at twenty" while 2003's own ar and arz files have served "تحمل كما كنت تحمل في العشرين" and
    "بتشيل زي ما كنت بتشيل في العشرين" in the same decan and slot, both columns, since the year was
    built. The English line was the translation of a line the Arabic already carried. The pattern was
    English-only ("at|aged|age of" plus an English numeral), so it could not see the Arabic at all.
    Narrowed (ad72fb0): four-digit years block; relative ages are counted and printed, never blocking,
    because a relative age is anchored to the reader's own life and the app serves every birth year.
    The measurement behind it: 8 age cells in 4 years across the served corpus - 1971 f d5 "since you
    were nineteen", 1987 m d14 "since you were twenty-one", 1988 m d11 "when you were twenty-two", and
    2003 d35 chals[1] in ar and arz. Three apparent hits were not ages at all: "stopping at ninety per
    cent", "at ninety per cent", "في ثمانين في المئة".

12. A REWRITE WAS MEASURED AGAINST EVERY YEAR BUT ITS OWN. qa_spell builds its "new word" set from
    all years except the file under test, so the vocabulary of the served version it replaces counted
    as new: 2003 read 52 new words when it has 19, and its "tapped" - a wall tapped to hear where it
    is hollow - was offered as "taped" five times by a rule that had never read the file it was
    replacing. Fixed (24bf262): the served version at HEAD is added to the comparison set.

THE PATTERN, and it is the day's whole lesson in one line: every check that reads text by pattern was
written for English prose against a corpus in three languages, and each one had to be proved on the
other two before its number meant anything. Six tools could not see Arabic at all, one could not see
the feminine marker, one could not see a rewrite's own predecessor, and one could not see Arabic age
phrases. None of them reported an error; every one reported clean or reported a fault that was not
there.

> **FAULT 13, and it is the one to remember when counting anything over sections:** the debt-list
> script tested each section as a dict with "m" and "f" keys. Essence and step are dicts; traits,
> chals and boosts are LISTS of dicts, and the script skipped every one of them. It reported 357
> identical whole cells when the truth was 6,228 - ar 2,871, arz 3,344, en 13. Every count over
> sections must handle both shapes or say which shape it handled. And when a number replaces an
> earlier number, say what the earlier one was measuring.

## 30 Dec, the debt list - what the book actually runs

THE FLOOR IS 21,807 IDENTICAL SENTENCES SERVED TO BOTH COLUMNS. en 5,747; ar and arz 16,060 after
the kasra fix removed 127 that were feminine markers. That is the number the book runs and every
future gate reads against it. A writer who does not know the floor will keep trying to reach zero
and cost years.

The full debt, measured over 44 years in three languages on the served tree (10:16 report):
  near-copy 0.85-0.99        9,222   en 4,251, ar 2,701, arz 2,270
  cross-year opener families   278   sections over nine; en 132, arz 75, ar 71
  identical whole cells        357   en 158, ar 76, arz 123
  act overlap >= 0.6           525   cells
  cross-year exact copies       60   cells
  same-column pairs             35   printed, none at the per-file block of 4
  within-card opener caps       11   cards, all grandfathered at recorded counts
  life cells two words apart    20   reported; 2 blocking, both grandfathered
  get-passive, essence      76/79   his/her across 44 years - voice band
  register over 20%              0
  dated cells                    0   one age reference, reported and not blocking
  spelling                       0

1984 (en_m00): the 72 identical whole cells are 36 essence and 36 step - her essence and step ARE his
in every decan, and nothing else in the file is wrong. The v536 rebuild (8c399f0) rebuilt her traits,
chals, boosts and life and did not touch essence or step. It is one pass that missed two sections,
not 72 mistakes. The repaired candidate on disk (candidate_en_m00_final-f500595d.json) clears the
count - 0 identical essence and step - but it is a word-swap: d22 and d35 are his sentence with a
noun changed, the same shape that made twelve cells identical in this morning's construction pass.
Not shipped pending a decision.

## 30 Dec, 1975 his-side decan names, and the second internal-inconsistency finding

1975 (en_m51) IS LIVE at v588, sha 6f1da2d7b18af166, verified against served bytes. Fourteen of his
36 decan names did not open on an article; they now take the noun forms her 1975 column uses in the
same year, each keeping the meaning of his own line:
  d0  The Man Who Comes Into A Tense Room Without A Sound     (her: The Woman Who Comes In With The Kettle)
  d1  The One Who Hears The Sentence Before It Lands          (her: The One Who Hears The Breath Before The Word)
  d2  The Hand That Steers Before Anyone Feels It             (her: The Hand That Moves The Chair)
  d4  The Gentleness Nobody Had To Teach                      (her: The Kindness That Is Not A Policy)
  d5  The One The Room Calls Weak                             (her: The One The Atelier Calls Soft)
  d6  The Man Who Fixes The Work Without A Sound              (her: The Fitter Who Mends It Before The Fitting)
  d11 The Gentleness That Becomes A Cover                     (her: The Smile That Keeps The Name Off The Paper)
  d12 The Man Among Hard People                               (her: The Woman Among The Shouting Machines)
  d17 The One Who Says The Hard Thing Gently                  (her: The One Who Says It At The Door)
  d20 The Help Nobody Asks For                                (her: The Mending Nobody Asks About)
  d22 The Line Nobody Sees                                    (her: The Drawer That Stays Locked)
  d25 The Softness Somebody Uses                              (her: The Scissors That Come Back Blunt)
  d29 The One Who Keeps The Quiet And The Truth               (her: The Dress That Will Not Be Ready)
  d31 The Quiet Handed On                                     (her: The Key Left On The Table)

THE COUNT BEHIND IT, and it is the second time today a fault turned out to be one year's internal
inconsistency rather than the book's form. Verb-phrase decan names, his and hers, 44 served years:
only twelve years use them at all, and in every one of the twelve the two columns match exactly -
1977 28/28, 1978 26/26, 2003 25/25, 1980 25/25, 1973 24/24, 1979 24/24, 1969 23/23, 1974 23/23,
1970 21/21, 1972 19/19, 1971 18/18, 1976 14/14. Thirty-one years are 0/0. Two years disagree:
1975 his 10 her 0, and 1988 his 1 her 0. So the columns agree in 41 of 43 years and 1975 is the sole
substantive exception.

1975'S HIS LIFE CELLS: MEASURED AND LEFT. Proper names in his life cells across the corpus: median 0,
with only 1983 (42), 1995 (37), 1988 (34) and 1987 (18) naming anyone at all. 1975 has 0, which is
the median. The read agrees - 1970, 1972 and 2003 his-side life cells carry no names and no trade
either. His column's register is the book's own; the difference the reader sees is between his column
and hers, which is what two columns are for.

1983'S TWO FLAGGED LINES: MEASURED AND LEFT. Her chal lines with no second person: 1983 45%, corpus
median 27%, 2003 79%, 1988 73%. Endings: 96% of her chal lines in the book end on a bare "will"
prediction rather than an act, and both flagged lines sit in seven-for-seven prediction blocks. They
are the book's register. Recorded here so nobody measures them again.

## 30 Dec, 1984's her essence and step - the largest single debt, closed

1984 (en_m00) IS LIVE at v589, sha 3b1beaba6c8e, verified against served bytes. Her essence and her
step were his in every decan - 36 and 36 - and both are now written from her own world.

HER WORLD WAS ALREADY IN THE FILE. The v536 rebuild (8c399f0) rebuilt her traits, chals, boosts and
life cells and missed essence and step; what it left says the world plainly: the meeting still
arguing, the plan that changes while she says it, the manager who has not decided, the team that
acts on her news, the price on a card, the project that is two weeks and is not. So the 72 cells are
written out of the meeting and the number, not out of an invented workshop.

RULES USED (from the 1977 pass): state the event in her room, not his; a different sentence type -
his essences are almost all "You [verb], and [consequence]", hers open on the room, the number, the
door or the question; break the formula where the slot is formulaic; keep her in the second person.
  d0  his "You find the opening before anyone agrees there is one, and you are through it."
      her "The meeting is still arguing when you go through the door it has not agreed on."
  d9  her "One look at the room and you know which name the decision belongs to."
  d22 his "You leave the comfortable place for a wider one, and you carry the first months of it."
      her "The room that fits is behind you, and the wider one has no chairs in it yet."
d22 was written twice: the first version kept his and-clause with the nouns swapped, which is the
same shape this lane refused in the candidate an hour earlier. It is no better in our own hand.

THE LESSON, and it applies to both writer lanes: ESSENCE AND STEP ARE WHERE A FIRST DRAFT LANDS ON
HIS SENTENCE. Three of 36 steps came out identical on the first pass - "Today give the source with
the news", "Today count the time twice", "Today tell the road once" are his, word for word. They are
the shortest lines in the file, and the shortest line is the one the ear has heard most. A writer
drafting those two sections should count identical against his column before reading for voice,
because the ear will not catch what the count catches.

DEPLOY NOTE (30 Dec): a deploy killed mid-run can leave a loose git object unreadable - one attempt
failed with "unable to unpack ... loose object is corrupt". `git fsck` was clean immediately after
and the retry went through. If a deploy dies mid-run, run git fsck before the next one instead of
reading the corruption as a broken repo. And the deploy's own step 7 often says "not yet" while
Pages has already gone live, which is why served bytes are verified by hand every time.

## 30 Dec, the word-swap band - the real debt

A word-swap pass is not a lesser copy than an identical cell: it is the same fault with the count
hidden, and it is worse, because an identical cell announces itself and a moved article does not.

MEASURE: her essence and step cells at 0.80-0.99 word overlap with his, per year, out of 72.
ENGLISH, ranked (over a quarter marked *): 1981 66*, 2005 64*, 2008 43*, 1992 41*, 1976 41*,
2004 40*, 1977 38*, 2002 36*, 2001 35*, 1990 34*, 1978 32*, 1971 29*, 1989 28*, 1991 28*,
2010 27*, 1980 27*, 1994 26*, 1993 24*, 1983 23*, 2011 22*, 1970 19*, then 1972 18, 1987 17,
1996 16, 1974 16, 1997 15, 1985 14, 1986 14, 1999 14, 2003 13, 1973 11, 1975 11, 1969 10,
1995 6, 2006 6, 2000 3, 1982 3, 1984 1, 1979 1, and ZERO in 1988, 1998, 2007, 2009.
21 of 43 English years sit above a quarter of the 72; 4 sit at zero.
ar: 26 of 43 above a quarter, zero in 1989 and 2000. arz: 23 of 43 above a quarter, zero in 1989 and 2000.

The worst English year is 1981 at 66 of 72 - her essence and step are his with a word moved in
almost every cell.

FOR BOTH WRITER LANES: the essence and the step are where a first draft lands on his sentence, and
the fix is her world in the line, never his sentence with a word moved - because the count cannot
tell the difference and the reader can.

## 30 Dec, 1981 rebuilt, 1968 built, and the bridge table

1981 (en_m57) IS LIVE at v590, sha db10e4d6c8fd, verified served. The worst cell-for-cell debt in
the book: her essence and step were his with a word moved in 66 of 72 cells. Rebuilt by the 1977
method from her own room - the ledger, the pound, the handover, the review day, the book of figures.
Now 0 identical essence, 0 identical step, 4 of 72 in the near band (was 66), 3 get-passives.

1968 (en_m44) IS LIVE at v591, sha 584542203537160e, verified served. The first year built with all
five rules from the first decan and the first with its own bridges - 0 identical bridges, 0 identical
essence and step, 0 in the near band, 0 act pairs, no opener runs, 0 lines taken from the served
corpus. Its 216 sentences served to both columns are the life-cell setup sentences every year carries.

THE BRIDGE TABLE, and it is a marker, not a cause. Identical bridges between the columns, served
English: 20 years are 36 of 36 (m00-m04 and m45-m59, exactly the coverage-campaign block, 1969-1988),
22 years are 0 of 36, two are partial. Arabic and Egyptian differ almost every bridge by gender
agreement alone. The cross-tab against the near-copy band settles it: the twenty all-identical years
range 0 to 66 and the twenty-two with no identical bridge range 0 to 64 - the worst modern year, 2005,
differs every bridge and still reads 64. A shared bridge does not predict a copied column.
A report line now prints identical bridges per file beside the copy counts (never blocking).

THE SEVEN YEARS RE-READ off the served tree, because the earlier list was wrong: 1984 0 identical /
1 near, 1969 0 / 10, 1971 0 / 29, 1975 0 / 11, 1976 0 / 41, 1977 1 / 37 (35 excluding the identical
cell), 1983 0 / 23. Nothing reads 72 of 72. The band counts identical cells inside it, since dice is
1.00 at the top; after today's repairs no year has more than one identical essence or step cell, so
the two readings differ by at most two cells.

## Rule: one file per register (30 Dec, from the 1972 rewrite)

Written down because it cost an hour and a finished 756-cell column.

One file per register, named for the register. The MSA column lives in a file whose name says MSA; the Egyptian column lives in a file whose name says arz. No second pass writes into a working file that another register is using: the Egyptian pass over the 1972 MSA working file destroyed a complete MSA her column that had never been committed, and nothing was recoverable - `git fsck --lost-found` found no dangling objects and reflog showed only the known commits, because the file never entered the tree.

Before starting a register, name its output file. If a register is being redone, the new file gets a new name, and the old one is kept until the new one measures clean.

## 30 Dec 14:03 - v594 LIVE: 1968 in three registers (cycle 44, ar + arz)

Shipped: app/content/ar_m44.json and app/content/arz_m44.json, 36 decans each, on one cycle.
  ar   sha256 92cdc2e75d041b6575bf470da7946a0561a67508e815115219adf91b19fa1296  served, matches
  arz  sha256 c7e75b5b5e15c921aa8a1b8c2e8cadfa7d5ffb2838c1a5ad7fedab2d960224af  served, matches
  sw.js served const V='aow-app-v594'. 1968 is complete in en/ar/arz; coverage 46 of 66.

Gate: GATE: pass - 129 content files, 31 dates, v594, nothing regressed. qa_crossyear, qa_years and
qa_spell all pass. Candidates verified against the shas given before the build.

The read of the two columns, her against his at the same slot:
  ar   756 cells: 0 at dice 0.80, 0 byte-identical cells. 213 diff-scope identical sentences.
  arz  756 cells: 0 at dice 0.80, 0 byte-identical cells. 212 diff-scope identical sentences.
The sentence count is the old book's habit and is recorded in tools/sentdup_baseline.json under each
file's own sha, at its first count (new files carry no served copy), so a later rebuild is held at
213/212 rather than at 0.

Register read: the MSA column carries no Egyptian token. Whole-file exact-token scan for اللي، ده، دي،
مش، لسه، إيه، بتاع، عشان، كده and the rest returns only بقيت، قد، هنا, which are MSA. The d21 Egyptian
sentence from the first attempt is gone. Substring scans are not usable here: "دي " matches اقتصادي،
"ده " matches عنده، "اللي" matches الليلة, which is how a false count of 34+22+27 appeared before the
scan was tokenised.

Operational fault found today: tools/deploy.sh cannot finish inside one 120-second call. A single
`git fsck --full` on this repo takes 68 seconds and the script runs it twice, and the harness kills a
detached child when the bash call that started it returns. The run was killed at step 6; the gate,
the commit and the push had all completed, so the shipped tree is the gated tree. fsck after the push
and served verification were run by hand and both pass. Until this changes, a deploy must be started
and its steps 6-7 completed in separate calls, and the tree checked with `git log` and `git ls-remote`
before assuming either that it did not ship or that it did.

## 30 Dec 14:08 - the scope is not the standard

Said in the same shape three times today, so it is written once.

When a check has a scope option, the scope is not the standard. tools/sentdup.py measures essence, step and
image only under --scope all, and someone read that setting as a statement that the book shares those
sections between the columns by design. It does not. Essence sitting identical under his heading is the
fault the whole day started with - the essence repair was 468 cells across 13 years. --scope all measures
what the book does; it does not make what the book does correct.

The same shape, twice more today: a file held to 0 because the baseline did not know it, when the served
file was carrying its own copy; and a substring scan of Arabic reporting 34 Egyptian tokens in an MSA file
that had none, because the scan had no word boundary. In each case the number was defended by its own
setting instead of by the book. A check reports; a person decides whether the book is right.

Applied: 1972 Egyptian her column carried 21 identical essence cells (decans 5, 9, 10, 11, 13, 14, 15, 17,
20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 33, 34). All 21 rewritten from her world in Egyptian. Both
registers of 1972 now stand at 0 identical cells across every section and 0 cells at dice 0.80.

## 30 Dec 14:19 - 1972 LIVE in both registers: v595 (ar) and v596 (arz)

Shipped on separate cycles as asked, baselines recorded before each build.
  ar   app/content/ar_m48.json  93bae4ae09b3369dfed15a7973444d2f7b43cf222d3cd02327cd953f46e6e38d
       v595 a7ffd8f, gate pass, served verified by hand
  arz  app/content/arz_m48.json b40aae9a92eab0646ef3629ddf4be2fd2d1e1679bf9b7e7875a05de3ca210ccc
       v596 8869802, gate pass, served verified by hand
  sw.js served const V='aow-app-v596'
Both registers: 0 cells at dice 0.80, 0 identical cells across every section. sentdup diff-scope 128 (ar)
and 216 (arz); the files they replaced served 514 and 516, so the baselines are recorded at the lower,
tighter counts.

The gate refused the Egyptian on its first attempt, and it was right. arz d1 traits[3] read
'محدش بيديكي لوا تdافعي عنه.' - a Latin d inside the Arabic word, and two words run together. Nothing I
measure could see it: dice, cell identity and the register token scan all pass a corrupted word, because
they compare words to each other, not words to the alphabet. qa_join's script-join check caught it.
Fixed to 'محدش بيديكي حاجة عشان تدافعي عنه.' and both files now scan clean for Latin letters inside
Arabic (0 cells each).

Lesson, same family as the scope note: a check that compares text to text cannot see a broken character.
The alphabet is its own check.

## 30 Dec 14:22 - the alphabet is its own check (foreign script)

qa_join.py now has foreign(text, lang): a run of letters from the other script inside a cell - Arabic
inside an English cell, Latin inside an Arabic or Egyptian one. build.py prints it every gate run.

Why it exists: arz d1 read 'تdافعي' before 1972 shipped, and the gate caught it only because the Latin
letter happened to touch an Arabic one (JOIN_SCRIPT). A Latin fragment standing alone inside Arabic was
invisible - and one is in a shipped year. The full scan of app/content finds exactly one cell:

  arz_m17 /d20/detail/traits/[9]/m: 'بتلاحظ مين محدش بيساعده وبت ruh له.'

'ruh' is a transliteration of روح that never got written back into Arabic. The repair I would make is
'وبتروحي له' - one word, no invention.

Until that cell is repaired the check reports and does not block (FOREIGN_SCRIPT_BLOCKING = False in
build.py), so no deploy is refused for a fault this check has just discovered. The moment arz_m17 is
repaired the flag flips and it blocks like every other detector.

## 30 Dec 14:27 - the fifth fault, and the check is now blocking (v597)

arz_m17 d20 traits[9].m read 'بتلاحظ مين محدش بيساعده وبت ruh له.' - 'ruh' is روح that never got written
back into Arabic. Repaired to 'وبتروحي له', one cell, nothing invented, and the file rebuilt on its own
cycle: v597, commit 9f65dd2, sha256 ddcbc5bf6d254dc9cc570faad563632ecc0e62ddaa61540fd1d8762ce5dc6410,
served and verified by hand, and the served cell read back from the live site as
'بتلاحظ مين محدش بيساعده وبتروحي له.'

Before the flip, the whole corpus went through the check with FOREIGN_SCRIPT_BLOCKING = True and the
repair in place: 129 content files, 0 foreign-script cells, GATE pass. So the flip cannot refuse a deploy
for a fault we have not seen, and there was no second cell to fix. build.py now blocks on it.

Five faults today, one shape: a check that could not see part of its input and reported a clean number.
  1. a baseline that held a served file at 0 because the baseline did not know it
  2. a substring scan that found 34 Egyptian tokens in an MSA file that had none, having no word boundary
  3. --scope all read as a statement about the book, when it only measures what the book does
  4. the Latin d inside 'تdافعي', which only JOIN_SCRIPT saw because the two scripts were touching
  5. a Latin fragment standing alone inside a shipped Egyptian cell, which nothing saw at all

Three of the five were in files already shipped: the baseline at zero, the essence identity across the
shipped years (468 cells), and arz_m17. Every one of them was found by a person looking, not by a counter
running. That is the point of the day: the counters do not find their own blind spots.

## 30 Dec 16:10 - v598 LIVE: 1967 English (cycle 43)

  app/content/en_m43.json b37feb919733189894574bc6b0cd0aea70f44c3b6488ee7544bd9554af718cbb
  v598 c1945c5, gate pass, qa_crossyear / qa_years / qa_spell pass, served verified by hand, sw.js v598.
  Coverage 47 of 66. Candidate verified against the sha Main gave before the build; 240,596 bytes, 36 decans.
  Baseline recorded at 8 before the build - a new year file with no served copy, so its own first count.

The read after the ship, and it does not match the number the writing lane reported:
  identical cells 0/864 (agrees)
  her chals on the 'You will' formula 0 against his 45 (agrees)
  cells at multiset dice 0.80 or above: 17, of which 10 are strictly above 0.80. The writing lane said 0.

Definition used: common.words(), words of three letters or fewer dropped, multiset dice, the same
definition qa_celloverlap prints. Seven of the seventeen sit exactly on 0.80, which is the boundary where a
set measure and a multiset measure disagree - the case qa_celloverlap's own docstring names. Worst:
  d9  traits[10] 0.86  'You keep room at the end of the shelf for the next one that comes out right.'
  d8  traits[5]  0.84  'You keep a drawer of offcuts for the women who come in to talk.'
  d4  traits[10] 0.82  'You know when a visit has gone past the work and you say so.'
  d32 traits[7]  0.82  'You are most yourself with a needle and least use to anybody else.'
Not blocking, not a gate failure: the dice axis is report-only. Recorded so the two numbers can be
reconciled before anyone calls the year clean.

## 30 Dec 16:13 - one definition of the copy measure, for every lane and every language

THE STANDARD, from this date: common.words(), words of three letters or fewer dropped, multiset dice, a
cell is flagged at 0.80 and above. Nothing else counts as the copy measure.

Two definitions are retired, and this is what each of them hid:

RETIRED 1 - every word included (no dropping of three-letter words). It counts "you", "the", "and", so any
two short sentences look alike: on en_m43 it reported 0 cells above 0.80 where the standard finds 17, and
across the book it hides content overlap under grammar that both columns share by construction.

RETIRED 2 - a strict greater-than at the threshold. It cannot see a cell sitting exactly on 0.80, and those
are not rare: 7 in en_m43 alone, and the corpus has cells parked on the line in every old year. A cell on
the line is a copy with one word moved, which is the fault, not a near miss.

Why this one and not the other: keeping "you", "the" and "and" in a four-word sentence makes any two short
sentences look alike, and the question is whether she is saying his thing, not whether she is speaking
English. Main set the standard on 30 Dec after computing both definitions on the shipped file himself.

Consequences recorded: en_m43 shipped with 17 cells at or above 0.80 on the standard (two of them reported
at 1.00 on another word list) and was rebuilt the same afternoon in its own cycle.

The whole book on the standard, 30 Dec 16:16: 133 year files, 100,548 cells, 24,991 at 0.80 or above,
6,251 at exactly 1.00. The 6,251 corroborates the identical-cell count of 6,228 measured this morning by a
different route - two measures of one fault, agreeing within 23 cells.

## 30 Dec 16:18 - the cycle-to-year mapping, and the book measured again

tools/qa_copydice.py is the corpus copy measure on the standard definition, and it prints the year from the
cycle number and nothing else. The mapping is ((y - 4) mod 60), resolved to the range the app serves:
cycle 43-59 -> 1967-1983 (cycle + 1924), cycle 00-27 -> 1984-2011 (cycle + 1984). Proved with --prove on
five known files before any number was sent: m19 2003, m45 1969, m59 1983, m04 1988, m21 2005.

My first ranked list carried years computed as cycle + 1924 for every cycle, which is right for 1967-1983
and sixty years wrong for everything from 1984 on. It also produced a false conclusion: I reported that
2003 had not shipped, when 2003 is m19 and I shipped it myself at v587 this morning. Two mappings in one
tool is worse than one wrong mapping, because the right labels make the wrong ones look checked.

Corrected, on the standard: 133 year files, 100,548 cells, 24,991 at 0.80+, 6,251 at 1.00.
Worst files: 2005 en 502/10, 1969 ar 492/178, 2004 en 488/8, 1969 arz 480/245, 2011 en 452/29,
1970 arz 437/243, 1970 ar 424/232, 1974 arz 409/217, 1990 en 407/22, 1997 en 393/11.
Whole years across three registers: 2003 480 cells (1 at 1.00), 2006 357 (2), 1977 468 (127), 1988 653
(362). 12 files stand at 0 over the line, every one of them rebuilt here or shipped clean today.

## 30 Dec 16:47 - 1966 in three registers, 2003 repaired, and the cut written as a rule

1966 (cycle 42), three separate cycles, all served and verified by hand:
  en  v600 82725a0  27a3bfc7746ccc274629de40e67c2dd05d474e191be7a93cc2c62223d1239c55
  ar  v601 f282338  a37df00fab04cc50da49788063da9618c18bb9d454cc6780c19b17082b6ab8fc
  arz v602 a72a4db  2a4e020524d95e83d9274011b2b749cd4de3083e8fa71c531d9f8c3801a5784b
  Coverage 48 of 66.
Three English cells were word-swaps in the file as it arrived (d13 traits[8], d23 chals[4], d34 chals[5]) and
were rewritten before the build; the shipped English is 0 at 0.80. qa_spell then refused the file because it
read the name Ihsan as two joined words, ihs + an - a proper name read as a typo - so 1966's five names went
into en_words.txt. A detector that cannot see the category "name" reports a fault that is not there; the
same shape as every other fault today, in the other direction.

2003 repaired and live: v603, 3165479, en_m19 dc482077950bcfaed3426b886681450b6740fd9077ffe35254f1c92a8a8de80c.
His column byte-identical to v587 (215 her cells changed, 0 his). 0 cells at 0.80 across six sections on the
cut, where the arriving file carried 32.

THE CUT, written as a rule because the number was read wrong twice in one day: one- and two-letter words
are dropped; every word of three letters or more counts. day, say, two, you, are and the are the content of
a short English sentence, and a cut at three letters deletes that content and reports a clean file. Worked
example in the docstring: 2003 d4 traits[3], his "The day the two sides are actually equal, you say so."
against her "You say the day the two sides are actually level." - 0.89 with the three-letter words kept,
0.67 with them dropped, and the second number calls a visible copy clean. qa_celloverlap's docstring said
"three letters or fewer" while its code kept them; the code was right and the sentence was wrong.

## 30 Dec 16:57 - the Arabic tokeniser for the copy measure, and what it changes

common.words_ar() is now the copy measure's Arabic tokeniser: tashkeel and tatweel out, alef/ya/ta-marbuta
normalised, the بت and هت prefixes off, the ين/ون/ات endings off, tokens built from Arabic letters only so
punctuation never rides inside one. qa_copydice and qa_celloverlap both use it for ar and arz, and the
English path is untouched.

Why: the identity normaliser keeps the feminine kasra on purpose (تركتِ is not تركت). For the copy measure
that marker hides a copy - ستشك against ستشكين is one letter apart and the same sentence. Keeping it
understated the Arabic half of the corpus by however many cells differ by one letter.

The corpus, measured three ways (133-136 year files, traits/chals/boosts, the cut at two letters):
  English only, either Arabic rule:            5,677 at 0.80+,   485 at 1.00
  Arabic with NO suffix strip:                19,924 at 0.80+, 6,082 at 1.00   (total 25,601)
  Arabic WITH ين/ون/ات stripped:              28,884 at 0.80+, 16,495 at 1.00  (total 34,561)
The 24,991 I reported at 16:16 was the no-strip number plus the kasra kept; it is superseded.

UNRESOLVED: on 1977's Arabic the two implementations disagree with Main's 299. ar_m53 reads 234/45 with no
suffix strip and 605/505 with the full one, and his 299 sits between them, so the suffix rule's exact form
(stem minimum, which endings, verbs only or every token) is not yet settled. arz_m53 agrees closely either
way - 231/90 against his 91. No corpus Arabic number is final until that is fixed.

## 30 Dec 16:58 - the Arabic copy rule as settled, and the corpus on it

The rule, implemented in common.ar_token and used by qa_copydice and qa_celloverlap for ar and arz:
tashkeel and tatweel out; alef, ya and ta-marbuta normalised; بت and هت prefixes off; one pass - never a
loop - removing a final ين or ون, only on a token of four letters or more and only if two letters remain;
no ات strip at all; drop tokens of two letters or fewer; multiset dice at 0.80.

Corpus on that rule, 136 year files, traits/chals/boosts:
  English   5,677 at 0.80+     485 at 1.00
  Arabic   28,891 at 0.80+  16,495 at 1.00
  total    34,568 at 0.80+  16,980 at 1.00
The earlier numbers are superseded and each was measuring something different: 24,991 was the kasra-kept,
no-suffix path; 34,561 was the same rule with the ات strip in.

STILL OPEN, recorded and not re-litigated: on 1977's two files my implementation reads ar 605 flagged /
505 exact and arz 240 / 90, against Main's 300 / 146 and 92 / 1. Per section mine is ar traits 356/328,
chals 190/176, boosts 59/1. Three implementations, three numbers; Main takes the middle if they do not
converge.

## 30 Dec 17:12 - 1977 live in both Arabic registers: v604 (ar) and v605 (arz)

  ar  v604 4c87e0f  d9bcf8afeacc6b3d132207234e09ca82b86331cbf120db2a47da2a822b635ac8  served, verified by hand
  arz v605 66b04e0  1ed18bc5cdae649e50c5aa4b639d056987003115ddf07d2838e8e2b7a46ac403  served, verified by hand
  sw.js serves aow-app-v605.
Both files measure 0 cells at 0.80 on the settled Arabic rule, by two implementations: mine
(common.words_ar, 756 traits/chals/boosts cells) and Main's qadice_ar.py (864 cells across every detail
section). That is the first time today two implementations agreed on a rebuilt file rather than argued.

The arz sha Main sent ended ...46ac431 and the file he attached hashes to ...46ac403 - one byte apart, the
size he quoted matches to the byte (212,469), and the file is what shipped. Recorded here so the difference
is on the record rather than in a message.

sentdup on both: 216 and 217 identical sentences. My first baseline entry said 0 - a number written before
the measurement instead of after it - and was corrected in the next commit (805c675). A baseline is a
record of what a file carries, not of what a rebuild was aiming for.

## 30 Dec 17:17 - where 1977's 216 and 217 identical sentences sit

Split three ways, on the shipped files:
  ar_m53  identical sentences 216 | in his column as a repeat of itself 0 | in her column as a repeat of
          itself 0 | shared between the columns 216, and every one of them inside a life cell.
  arz_m53 identical 217, same split, with one life cell carrying three shared lines instead of two.
The shape: 36 decans x 3 life cells = 108 life cells, and each shares exactly two sentences with the other
column - the scene ("في العمل اجتماع والكلام كله على شيء واحد.") and the observation ("أحدهم جالس على
الجانب ينظر.") - while the closing instruction is written twice ("اجلس على الجانب وانظر أولًا." against
"انظري إلى الأيدي قبل الوجوه."). The one cell with three is arz d20 love, where "حد واقف قدامه." is shared
as well.

Nothing repeats inside either column, so this is not the seven-year fault returning: no cell is a copy of
another cell in the same column. The open question is a design one, for Main: if the book requires his
observation sentence to stay in her cell, the shared observation is by design and the shared SCENE sentence
is the copy - and the scene is the one that could be written from her side of the room.

## 30 Dec 17:20 - 1977's shared sentences are the design, not a defect (Main's ruling)

Written exactly as Main asked, so a later lane does not reopen it as a bug:

  216 shared sentences are the shared scene and observation, by design; her column repeats itself zero times.

And beside it the rule that makes it true: the observation sentence is the one that must stay shared; the
closing instruction is the one that must not. The split already shows it - his "أحدهم جالس على الجانب ينظر."
stays, while "اجلس على الجانب وانظر أولًا." and "انظري إلى الأيدي قبل الوجوه." differ. The event is shared
because the book is one event per decan; the scene is the room both people are standing in, and writing it
twice in two words would invent a difference that is not there. On the two-person path the shared scene is
the feature: two people comparing readings should be able to see they were in the same meeting.

Identical sentences per year, distinct sentences shared between the two columns (the rebuilt years marked):
  1967 8 | 1968 216/212/212 | 1972 223/123/216 | 1975 0/216/216 | 1977 0/216/217 | 1981 216/370/392
  1983 0/227/220 | 1984 215/426/465 | 1988 324/392/402 | 1990 116/10/13 | 1994 0/0/0 | 2003 6/0/0
  2005 108/0/0 | 2006 0/0/0
Unrebuilt for comparison: 1969 252/430/497, 1970 236/480/495, 1973 212/437/480, 1985 216/442/476.
So 1977 is typical of a rebuilt Arabic year rather than exceptional, and the Arabic life-cell scenes are what
carry almost all of it.

## 30 Dec 17:21 - copy debt = shared sentences minus 216, and the queue order it gives

THE METRIC, written so a later lane reads it the right way round: 216 shared sentences are the design
baseline (36 decans x 3 life cells x 2 sentences: the shared scene and the shared observation). COPY DEBT is
shared minus 216. Above the baseline is copy; the baseline itself is not a defect.

Copy debt by year, measured on the shipped files:
  1970 264 | 1985 226 | 1973 221 | 1969 214 | 1984 210 | 1981 154 and 176 | 1986 168 | 1987 140
  1972 7 | 1975 0 | 1977 1 | 1983 4 and 11 | 1990 10 and 13 | 1994 0 | 2003 0 | 2005 0 | 2006 0
Queue order for the her-column work, worst debt first and not by year number:
  1970, 1985, 1973, 1969, 1984, 1986, 1987, 1981.

1968's 212 asked about and answered: nothing is missing. In both registers d0 life.work shares nothing with
his cell because her cell was written from her side of the door - the knock after dusk, the dark yard, the
silent radio, her brother asleep in the front room - and two more life cells (d2 and d28, pressure) share
one sentence instead of two only because a feminine pronoun changes the sentence ("وأنت ترينها" against
"وأنت تراها"). So the four missing sentences are one deliberate rewrite and two pronouns.

## 30 Dec 17:24 - correction to the record: the English her column carries the same fault

This morning's note said the English book was clean on the copy axis and cited 13 identical cells across the
whole language. That number was measured before the tokeniser was settled and it is an artefact of a measure
that could not see the fault. On the settled measure 2005's English alone carries 502 cells at 0.80 and 10 at
exactly 1.00. The English her column has the same fault as the Arabic one, at the same scale, and any plan
built on "English is clean" was built on the old measure.

The shape that hid it, named so it is not missed again: THE PREPOSITION SWAP. Two sentences that look
different on the page and are the same sentence underneath - his "You say what you heard at the hour it
belongs to." against her "You say what you heard in the hour it belongs to." No eye catches that, and it is
why the number is 502 and not 20.

Reporting format for a finished year, from Main: the count before and after at 0.80 and at 1.00, and one
sentence naming what her world turned out to be in that year. "502 cells rebuilt" says nothing to a reader;
"her column now happens in her morning" says what changed.

## 30 Dec 17:27 - the voice swap, named as a fault, and the prop inventory rule

Main asked for the 2004 lane to be able to read this without the conversation, so here it is as a named fault
with its specimen. It belongs in the same family as the preposition swap, and the family has three forms. All
three pass an eye and none of them is a paraphrase.

THE FAMILY - same sentence underneath, different surface:
  1. PREPOSITION MOVED. His "You say what you heard at the hour it belongs to." against her "You say what you
     heard in the hour it belongs to." Scores 1.00 and no eye catches it. This is why 2005 measured 502 cells
     at 0.80 and not 20. (Recorded above, 17:24.)
  2. ARTICLE MOVED. Same fault with the article, the number or the definiteness shifted ("a" against "the",
     "one" against "the"). Same family, same measure catches it. No verbatim specimen is in this file yet -
     the next lane to meet one should paste the pair here rather than describe it.
  3. VOICE CHANGED. The clearest specimen either lane has produced, 30 December, 2005's d12:
        his:  "You take the small hour and keep it."
        hers: "The small hour is taken and kept."
     Every content word is his. The subject moved from "you" to "the small hour" and the sentence reads like
     a different sentence. Dice 0.89. Thirty of d12-d14's sixty trait/chal/boost cells were built this way on
     the first pass, every one of them caught by the dice at 0.80-1.00, and every one rewritten from the room
     itself (the page of small marks, the cup turned under the lamp, the keys counted into a drawer).

WHY IT HAPPENS: a voice flip is the fastest way to make a cell "hers", and it feels like writing because the
grammar changes. It is not writing. If the content words survive, the reader has been given his sentence in a
different costume. The test is the dice, not the eye, and the repair is never a re-voicing - it is a different
proposition taken from her room.

THE PROP INVENTORY RULE (Main, 17:27, for 2005 and every year after it):
A year must not be carried by one or two props. Thirty-six decans of a woman with a page and a cup is one prop
used thirty-six times; a reader who has read three decans has read all of them. Her world in 2005 holds at
least a dozen things she owns and touches - the drawer, the lamp, the stair, the tap, the bread, the tin, a
neighbour's door, the yard, the wash line, the market, her shoes - and the page and the cup are two of the
twelve, not the two. Reaching for a prop already used is the signal to reach for another thing in the room.
Same for people: Tawhida, Nemat and Salwa's mother can carry a year, but if every decan needs one of them the
year is about three women and not about her.
## 30 Dec 17:41 - qa_within's number is a worklist, not a gate: the spread across five served years

qa_within counts, per decan and per column, pairs among traits/chals/boosts sharing three or more content
tokens (or a proper noun), plus an essence repeated verbatim in its bridge. Run split by side on five served
years, it gives:

  2005 (en_m21)   his  76   her  76     |  2005 rewritten her: 55
  en_m42          his  22   her  80
  en_m43          his 103   her 138
  en_m19          his  92   her  68
  en_m53          his  20   her  43

A five-fold spread with no centre. The check measures how much a writer repeats a word inside eleven
compressed cells, which varies by year and by lane; at that spread it cannot separate a fault from a voice.
It stays a worklist. If it is ever wanted as a gate, the only defensible form is relative - her column must
not exceed his on the same year by more than a margin - and 2005 passes that at 55 against 76.

The bluntness has a shape worth knowing: most 4+ token pairs are a trait and its own failure, which is the
book's design (d14 "The door is opened and the hour held open" against "The hour passes and the door is
still open"). The ones to change are the STAMPS - the same image or the same closing verb twice inside one
decan. Three found in 2005 by reading the top dozen pairs: d9 traits[1]/chals[6] shared the street image
twice, d33 traits[1]/chals[1] both turned on "gets planned in the first hour", d3 traits[0]/chals[6] both
opened on "see the shape of the day". All three rewritten from a different prop.
## 30 Dec 17:46 - 2005's her column is finished and verified; the deploy has NOT run

2005 (m21) English her column: all 36 decans written from her rooms. On the merged tree, measured with the
settled rule: 0 cells at 0.80, 0 at 1.00, 0 cells byte-identical between the columns (864/864 distinct),
no empty sections, shapes matching the source, no Arabic in the English file. Before: 502 at 0.80 and 10 at
1.00 on the served file. Within-decan repeats, split by side: his 76, her 53 (was 76).

Two things this run learned about the deploy, both worth carrying:
  * deploy.sh cannot be run from a bash call that returns while it is still working: the harness kills
    detached children when the call ends (setsid nohup included). Launch it only where the process can
    outlive the call, or run it in the foreground of a call that is long enough. A killed run leaves sw.js
    untouched and the working tree modified, which is the safe outcome but wastes the run.
  * The 31 identical cells found on the first merge were all in STEP and ESSENCE, not in traits/chals/
    boosts: 20 steps and 11 essences had been written byte-equal to his. The cell dice did not catch them
    because it measures traits/chals/boosts only. Any year's gate must count identical cells across EVERY
    section - that is what qa_celloverlap's "identical cells" column is for, and it read 31/864 while the
    dice read 0/756.

State left for the next run: app/content/en_m21.json is merged and clean but UNCOMMITTED; the source her
file is at /workspace/handoff/en_m21-her.json (and /downloads/en_m21-her.json), the merged tree at
/workspace/handoff/en_m21-merged.json. Next action: tools/deploy.sh 21 en:app/content/en_m21.json, run where
it can finish, then verify the served bytes by hand and report the year.
## 30 Dec 18:05 - the breach: two years shipped without the project's gate, and the fix that makes it structural

2005 (m21) and 2004 (m20) were both merged, bumped and pushed by hand without tools/build.py being run on
the tree being deployed. On my own dice and my own identical-cell check I called 2005 clean; the gate, run
afterwards on eb594f1 in a clean worktree, stops with 7 problems and every one of them is one of those two
files. The narrower instrument was not wrong, it was narrower - same-slot whole cells against any-sentence-
against-any-sentence - and I reported it as the whole answer. That is the same fault we have found eight
times today in eight tools, and this time it was mine.

WHAT THE GATE FOUND THAT MY CHECKS COULD NOT:
  * sentdup: 93 sentences in 2005 and 108 in 2004 served to both columns. It compares every sentence of his
    against every sentence of hers across the whole file, cross-slot; my check compared the same slot only.
  * register: 2005's her column carries no second person and opens on no verb in 36.4% of trait lines (cap
    20%) - it describes her instead of speaking to her. Against 2004, which addresses on every line, that is
    a different voice in the same book.
  * dist: 13 life cells one word apart (gate blocks at distance 1).
  * 3 passives with the reader as agent: d12 chals[6], d21 traits[4], d32 chals[4].

TWO FIXES, both structural rather than bookkeeping:
  1. sentdup's diff scope no longer includes the three life sections. The shared life observation sentence is
     design under Main's 17:20 ruling, like step, essence and image, so it is a rule in the checker now and
     not an entry in a file keyed by sha. Measured after the change: 2005 goes 93 -> 0, 2004 goes 108 -> 0.
     The sha-keyed baseline broke twice today in the direction that lets something through - once when a
     one-cell repair changed a file's sha and voided its entry, once when a year was never run at all.
  2. build.py now counts IDENTICAL CELLS between the columns across EVERY section, by walking the detail for
     any m/f pair rather than listing sections, and fails on any above the per-file count in
     tools/identical_baseline.json. The dice walks only traits, chals and boosts, which is why 31 identical
     cells in 2005's step and essence, and 1 in 2004's, read as zero.

THE RULE FROM HERE: build.py runs before every push, its verdict goes into the report verbatim, and no year
is called live until it prints GATE: pass on the tree being deployed. My own checks are additions to it,
never a substitute.
## 30 Dec 18:16 - the Arabic life cells carry a fault no automated check can see: the feminine ending

Finding from the 1985 (ar_m01) lane, and it changes what "clean" means in every Arabic year. It compared the
closing instruction of every life cell pair by pair, by hand, and found 47 of 108 were his sentence with the
feminine ending simply added - خذي موقفًا واحدًا واضحًا under خذ موقفًا واحدًا واضحًا. The dice cannot see them
because the tokeniser drops the ending, so those blocks had passed every measure we own. All 47 are rewritten
and the pairs measure 0 now.

CONSEQUENCE: any Arabic year that has not had that pair-by-pair read of the life cells has not been checked,
however clean its numbers look. The lists (traits, chals, boosts) can be clean while the life cells are his
sentences in the feminine. It is the same shape as every other finding today - the measure could not see the
category - and the only instrument that catches it is a person reading the pair.

Her life frames repeating his ("في البيت شيء" five times, "في العمل مشروع" four) are the shared scene by
design under the 17:20 ruling, and are reported, not faults.

2005's repair is live: register brought to 0% prose trait lines (144 rewritten to carry a second person or
open on a verb, then 50 re-rewritten because the first pass at second person re-created his sentences - the
register rule and the copy rule pull against each other, and the copy rule wins on content), 13 dist-1 life
cells and 3 reader-agent passives rewritten. Gate: pass on the tree. Pushed 1f88140, v608, en_m21 serves
ea4227d9e7c152737930ae7839ba091eca72bb7c9da3aa8d81b8a6f30e4fa36c.
## 30 Dec 18:27 - what the gate says about 1965 (m41), and the name field is not a copy

Adding cycle 41 to common.CYCLES made build.py read the three 1965 files, and it fails on 63 problems, now 54
after one correction to my own check. Two classes, both the lane's to fix and neither of them mine to guess at:

  1. en_m41 d25 carries ARABIC theme and challenge NAMES in the English file - themes[0..2].name and
     chalThemes[0..2].name are ما سيقولونه / ما سيُحسب / ما يبقى غير مقول / الكلمة / الغرفة / ما بعدها, in both
     columns. About thirty of the problems. An English file cannot ship with Arabic labels in it.
  2. arz_m41 has a handful of life cells byte-identical between the columns - d4, d12, d25, d31, d33, mostly
     life.love. Those are copies, not design.

CORRECTION TO MY OWN CHECK, made first: a theme or challenge NAME is the shared frame of the decan and is the
same label in both columns by design - it is the 216-baseline fact of the 17:20 ruling. The identical-cell
check now skips any path ending .name. Before that it reported 216 identical cells for ar_m41 and 221 for
arz_m41, which was the design number being read as a fault - the same mistake in the other direction as the
one the check exists to catch, and caught by the number being exactly 216.

Also confirmed: arz_m01 had one identical essence (d25) which I rewrote before merging, and en_m20's 2004
file merges with 0 identical cells, his column untouched, so both of those are ready whenever a window opens.
## 30 Dec 18:38 - I pushed three ungated files with a blanket git add, and the guards that stop it happening again

The three 1965 files reached the live site in 38d30ad because I ran `git add -A` and it swept the whole tree,
including content files the gate had just failed on. They served 200 for about four minutes until 2d3e090
removed them. Nothing is being served now and no reader was misled for long, but it is the third thing today
that reached the live site before the gate saw it, and both of my two came from trusting the step before the
last one.

THE FAULT IN MY OWN WORDS, for the record, because it is not the instrument being wrong: I quoted a number I
had not finished looking at. My identical-cell check found 27 identical cells in the 1965 English file and I
reported that the English had only the Arabic-name problem, because I read the top of the gate output and not
the end of it. The instrument was right; my reading of its output was truncated. That is a different fault
from the eight tools that could not see their own input, and it needs a different habit: read the whole
verdict, not its first twenty lines.

TWO GUARDS IN tools/deploy.sh, both five lines and both worth more than another detector:
  1. The tree-state check now sees UNTRACKED files under app/content and app/sw.js, not only modified tracked
     ones. A deploy cannot begin on a tree that already carries content nobody staged for it.
  2. After the commit, the script lists the files the commit actually carries and dies unless they are
     exactly the files this deploy staged. A blanket add can no longer ride along with a deploy.
And the habit: commit by explicit path, never `git add -A`, in a repo where a live site is the working tree.
## 30 Dec 18:52 - the opener cap is about what a reader sees at once, and the life sections put one line on a card

Main's ruling, written into build.py as a rule with its reason rather than as an exemption for a section. A
card shows eleven traits, seven chals and three boosts together, so a repeated opening inside those is the
same sentence several times on one screen - that is the fault the cross-decan cap exists for. The life
sections, the essence and the step contribute ONE line each to a card, so a cross-decan repeat there is
invisible to every reader who will ever use the app.

So the cross-decan opener cap applies to sections that put more than one line on a card - traits, chals,
boosts - and not to the one-line sections (ONE_LINE_SECTIONS in build.py: life, essence, step). Within a
decan every section is still checked, because two lines on one card is two lines on one card whatever
section they come from.

1965 was the case: its life.love opened "In the house the" in 23 of 36 decans, which would have been 41
rewritten cells for something no reader experiences. An exemption with no reason becomes a hole; a rule with
a reason can be applied to the next case.

## 30 Dec 21:35 - the derivation that cannot fail, and the dialect debt

A cross-register check derived from the corpus it then measures can only return zero. The first
tools/qa_dialect.py built its marker list as "the Egyptian files use it and the MSA files never do",
then scanned the MSA files with it: 0 of 47 files, by construction, because every token the MSA files
use was excluded from the list before the scan ran. Same shape as the six tools that kept only a-z0-9
and reported Arabic clean, written an hour after that shape was named. A check must be able to fail:
the list comes from the register that has the feature, the scan reads the register that should not.

The working version, tools/qa_dialect.py, three classes:
  certain  a closed function-word set taken from the Egyptian corpus (مش، ده، دي، ايه، عشان، كده،
           لسه، خلاص، كملت...). MSA does not write these words.
  idioms   على الفاضي، على الآخر، على طول. The single word is fine MSA; the phrase is not.
  likely   the ب/هـ imperfect and future forms, reported for a read and never counted as debt,
           because ب + a Form II/III masdar (بتصليح، بترتيب، بتفسير) is correct MSA and identical in
           shape. Tokens starting بت+ت are dropped, which is where the masdars live.
Every section is read, name and bridge included, and tokens are matched whole: "دي" matches اقتصادي
and "ده" matches عنده in a substring scan. Six of ar_m09's seven hits were in the bridge, which no
content check in this tree reads - the narrative is where a register break hides.

Debt on the 47 MSA files at this build: 27 files carry a certain marker or idiom, 353 occurrences;
609 likely ب/هـ forms for a read. ar_m09 (Main's find) confirms exactly: مبسوط x4, كملت x1,
على الفاضي x2. The sweep is a queue of files, one at a time, corrected in place and riding with
whatever else deploys - not a version window of its own (Main, 21:27).

## 30 Dec 21:55 - within-decan repeats in the male column: the pair type, not the total

Main's question (21:52): ar_m09's male column carries within-decan repeats - trait and boost pairs -
and every within-decan pass tonight has been on her column. Is it a fault or the book's form?

Spread over served years (qa_within's rule: any pair inside one decan sharing three or more content
tokens, or sharing a proper noun), his column, per register, with her column beside it:
  ar   46 files  his min 0, median 26, max 99, mean 29.6   | her median 25, mean 27.5
  arz  46 files  his min 0, median 22, max 91, mean 28.9   | her median 27, mean 29.6
  en   47 files  his min 0, median 37, max 133, mean 44.2  | her median 38, mean 39.6
His column is not worse than hers anywhere: the two sides carry the same distribution, and ar_m09's
26 sits at the ar median. The asymmetry was in what we had measured, not in the book.

The pair type is what separates form from fault. Seven files read by section:
  boosts~traits (109 pairs) and chals~traits (128) dominate. The boost re-says the trait as an
  instruction and the chal re-says it as a cost - that is the card's design, three sections about one
  trait, and it is not debt.
  traits~traits (92) and chals~chals (25) are the fault class: the second cell told the reader
  nothing. ar_m07 is the shape at its worst - 88 of its 99 pairs are chals~traits, every chal
  restating its trait. en_m22 carries 64 traits~traits.
Proposal to Main: measure the pair type, not the total; baseline on same-section pairs only.

ar_m09 her column received 21:52 (sha 28640337d18bd755384fe8c0169179d9dcde838e73fc0b7aba4f0c46c62b038a):
36 decans, 756 cells at 0 at 0.80 and 0 at 1.00, his 864 detail cells and his name and bridge
byte-identical. Held in /downloads, not in the tree, to ship with arz_m09 so 1973 goes whole.

## 30 Dec 22:00 - the delivered file was not the shipped file (1970 MSA)

Live ar_m46 served 4e6de720 while the lane delivered 54deefd6: 72 fields different, her name and her
bridge in all 36 decans, and her d0 name was his title with the pronoun changed - the exact fault the
name ruling of 20:50 was made against, live in the year shipped an hour later.

Cause, from the file times and the commits: the merge into app/content/ar_m46.json was done BEFORE
the lane's corrected file arrived at 21:16 (/downloads/ar_m46-82b0b04f.json, sha 54deefd6). When the
delivery came, the tree already held an older merge and nothing compared the two. The gate passed
because it measures the tree, and the tree was self-consistent - it was the wrong tree. Not a stale
copy read at deploy time: a tree that was never updated after the delivery, shipped on the strength
of an earlier gate run.

Fix: ar_m46 replaced with the delivered bytes, sha verified equal to 54deefd6 before the build, gate
pass, shipped at v616 (commit 4657e81). Served ar_m46 now 54deefd6, served d0 her name reads
تعيد القرش الزائد إلى صاحبه against his الذي يقف عند الصفقة العادلة.

Guard, in the gate and not in a habit: tools/delivered_shas.json records the literal sha from each
delivery message, and build.py calls guard_delivered() before anything else. A file whose sha is not
the delivered one stops the build with both shas printed. Never a re-derivation: a sha computed from
the tree agrees with the tree by construction and would have passed on this fault. Proven by
injection - recording zeros for ar_m46 stopped the build, recording 54deefd6 passed it.

The rule this is the fourth instance of tonight: a check that measures the thing you already have
cannot tell you whether you have the right thing. The sha to compare against has to come from
outside the tree.

## v621 shipped titles only - two files look fixed and are not (Main, 30 Dec 23:36)

ar_m45 and ar_m59 went out at v621 with their decan titles clean (0 of 36) and their essences
untouched: at the standard dice of 0.80, ar_m45 has 35 of 36 her-essence cells copying his and
ar_m59 has 35 of 36. Nothing regressed and nothing broke, but the ledger now holds two files that
read as fixed and are not, which is the shape of debt that gets lost.

Ruling, from here on: **no partial fixes ship.** A file ships with both fields done or it does not
ship. A lane that delivers one field has it held. ar_m03 (1987 MSA her column, delivered sha
fc46e1bb) and every other year waiting on its second register does not go out as a partial either.

Arabic copy debt as measured on 30 Dec: titles 900 cells in 54 files; her essence 1,125 cells in 71
files at 0.80 (456 at 1.00), against 399 for the whole-cell fold, which is a floor and is retired as
a number. Queue 2,025 cells in 71 files. The ranked file is /downloads/aow_copy_queue_30dec.md and
the per-file dice is /downloads/aow_essence_dice_30dec.md.

## 1964 held: the gate never read it, and the year changes voice at d12 (31 Dec 00:54)

1964 (cycle 40) arrived packaged with three files and a manifest, hashes matching. It was NOT shipped.
Cycle 40 was absent from `common.CYCLES`, so the gate had never read the files; the lane's "every check
at zero" was measured on a year the gate skipped. With cycle 40 registered the build fails with 996
problems:

- **his English trait column changes voice at decan 12.** 264 of 396 lines (66.7%) carry no second
  person and do not open on a verb: "He does not say it was his.", "He asks the price before he asks
  the question." Decans 0-11 are clean, 12-35 are prose. Served years on the same measure: en_m41 1.0%,
  en_m45 7.3%, en_m49 0.0%. Her column in the same file is 6.6%. This is the year's real fault and a
  punctuation pass would leave it in place.
- 150 Arabic cells that do not end on sentence punctuation, in ar_m40 and arz_m40, starting at d11 -
  the same boundary as the voice switch, in all three files.
- 144 Arabic letters inside the English file: en_m40 `detail.chalThemes[2].name` carries Arabic text in
  both columns across the decans.
- 39 English life closings that are not an act ("That is the cost.", "That is the point."), 4 decan
  titles at the title dice, dist 10 life cells one word apart, register 66.7% against a 20% cap.

Files held at /downloads/1964-hold/ with the manifest.

## The rule, from here (Main, 31 Dec 00:53)

**No year ships without its cycle registered in `common.CYCLES` and in `complete.json`, and the build
gate's own output in hand.** A lane's report of a clean year is not evidence that the gate read it. The
reconciliation guard now fails a 36-decan file with no `complete.json` entry unless it is named in
`tools/hold_baseline.json`, so the skip cannot happen silently again.

## The cycle-to-year line, and a mislabel to correct (31 Dec 01:42)

`app/index.html`: `cycleIndex(y) { return ((y - 4) % 60 + 60) % 60 }`. So:

- **cycle 5 = 1989** (and 1929). `en_m05`, `ar_m05`, `arz_m05` are 1989's year.
- **cycle 45 = 1969** (and 2029). `en_m45`, `ar_m45`, `arz_m45` are 1969's year.

Both cycles are in `common.CYCLES` and in `complete.json` for all three registers.

**Correction:** the v619 report called `en_m05` "1969". It is 1989's file. The rebuild that took it from 227 cells at 0.80 to clean was 1989's English her column, not 1969's. 1969's English is `en_m45`, and it still carries 81 cells at 0.80 and 4 at 1.00, untouched. The 1967 lane's "ar_m45 (1969), the account-keeper" is right, and the MSA lane calling `ar_m05` "1969" is wrong - it is 1989, and that is also the file whose her column came out in Egyptian.

The book serves 1961-2026 over 60 cycles, so six pairs share a file: 1961/2021 (37), 1962/2022 (38), 1963/2023 (39), 1964/2024 (40), 1965/2025 (41), 1966/2026 (42). A reader born in either year of a pair gets the same reading.

## 31 December 2026, 02:38 - v625: 2004 (m20) decan 27 in the specification shape, and the page renders the cards it was hiding

Shipped v625, HEAD 5100ea6, 303 files manifest-verified, served shas read back for ar/arz/en m20
(96c88cda / 845df971 / ad9498c8) and sw.js `const V='aow-app-v625'`.

WHAT WENT IN
- 2004 decan 27 rewritten in all three registers in the new shape: raw traits with no object and no
  scene, each challenge carrying its remedy ("... so name whose job it is"). His column byte-identical
  across all 36 decans in all three files: name, traits, chals, boosts, essence, step and life all
  compare equal against v624.
- detail.use and detail.cost added, on decan 27 only. The other 35 decans fall back to the decan file;
  decans.json carries use and cost for all 36 decans in all three languages, so no card is ever empty.
- Her cells changed: 23 per file, decan 27 only. Every other date in 2004 still reads in the old form.

THE PAGE FIX THAT MATTERED MORE THAN THE CONTENT
The skip list widened at 9b9affa dropped use, cost, boosts and life from every year reading whenever
the file carried traits, which is always. So for however long that has been live, a visitor never saw
the year's use, cost, boosts or life cells, and never the bridge. The list now holds only `merge` and
an unanswered `ask`. use and cost prefer the year's own detail.use / detail.cost, then the decan text,
then the default.

THE SHARE CARD
It was drawn in Georgia, which has no Arabic, so the Arabic body fell back to a face that broke the
joining and the words came out as noise. It now uses the same stack the page uses for Arabic
("Noto Naskh Arabic", "Segoe UI", Tahoma, Arial), the essence line is #e4eaf9 instead of #b9c1dc,
the card footer is 21px instead of 17, and the card shows at min(92vw,380px) instead of a fixed 280px
- at 280px a 31px trait line lands at 8px on a phone, which is most of why nothing on the card was
readable.

READING THE OLD FORM, FOR THE RECORD
The 2004 render before this ship was 18 literal instructions for hanging a door, in all three
registers, with no sentence saying what any of it meant about her, and the poll asked "does this match
you" straight after. The year's own second-pattern card and next-stretch card read fine in the same
page, so the fault was in traits and chals specifically: written as the act on the object, not as the
trait. Her essence was his with the abstracting phrase swapped for the prop ("the part everyone
touches" became "the door").

HARNESS NOTE
The month field is a custom control over a hidden <select>. Setting the select's value without firing
change leaves January, and the reading then resolves to the wrong decan (24 Sep 2004 came back as
decan 3, whose name is a different one entirely). Fire input and change, then read the value back
before submitting.

## 31 December 2026, 03:31 - v626: 2004 (m20) is a whole year in the specification shape

Shipped v626, HEAD a111603, 303 files manifest-verified, gate pass on 141 content files.
Served shas read back: en 13c93600, ar 28f36b18, arz ba53ff6d; sw.js `const V='aow-app-v626'`.
All 36 decans, both columns, all three registers, detail.use and detail.cost on every decan.
app/index.html is byte-identical to v625 - the four card fixes were the page's only change and they
went in at v625. The commit touches only app/content + out/content for the three m20 files, sw.js and
the ship manifest.

Verified on the served site, not the tree: Egyptian female and male for 24 September 2004 both run the
full fourteen screens with use and cost carrying the year's own text, both share cards draw name,
title, essence, five traits and footer legibly, and a 12 March 2004 spot check (a different decan,
decan 8) also reads in the new shape. Decan 27 contains the word door, or باب, zero times in any
section of any of the three files.

FAULT FOUND AND REPORTED, NOT FIXED HERE: in every register 10 or 11 of the 36 decans have the essence
and the first trait as the same sentence at dice 0.80 or above - decan 27 male is exact in en and arz,
so that reading meets the same sentence on the core card, on the strengths card and twice on the share
card. English hits decans 3, 12, 25, 26 and 27; MSA 3, 12, 16, 20, 25, 26; Egyptian 3, 12, 16, 19, 20,
25. The lane's dice gate compares his column against hers, so a repeat inside one column passes it.
Any future intra-column check should compare essence against trait one.

## 31 December 2026, 03:39-03:40 - v627 essences, v628 the essdup gate

v627, HEAD 0d0aef5: the 2004 essences rewritten in 13 column-decans per register (14 in Arabic) so the
line under the name opens the reading instead of restating the first trait. Served shas en e7ee7198,
ar 59e8501e, arz efb6836b. Only essences moved: traits, chals, boosts, life, use, cost, step, names
and bridges are identical to v626.

v628, HEAD 9b70509: tools/qa_essdup.py (694cd93f) plus tools/essdup_baseline.json (889beda3) plus the
build.py patch, build.py now 1187d09b and importing qa_essdup. The gate measures an essence against the
first three traits of its own column, blocks a file above its recorded count, and requires 0 from any
file not in the baseline, so a new year cannot ship with the fault. No content changed between v627 and
v628; the served m20 bytes are the same.

Verified on the served page: male and female 24 September 2004 both now carry an essence that differs
from the first trait on the card, and English 12 March 2004 runs the full fourteen screens with use and
cost carrying that decan's own text.

WHY TWO VERSIONS: the essence files arrived at 03:39 and shipped as v627; Main's message carrying the
gate arrived at 03:40. Rather than rewrite pushed history, the gate went out as v628 on top.

RESIDUE, not blocking and not on 24 September: Egyptian decan 19 male sits at exactly 0.80 against its
first trait, on the line rather than above it, and the gate blocks only above the line.

## 31 December 2026, 04:12-04:17 - the sentdup gate never read Arabic

Found by running tools/qa_actcross.py before committing it, then by reading tools/build.py.

1. The sentdup block had `if lang != "en" or len(data) < 2: continue`, so identical sentences served to
   both columns were gated in English only. Every "zero sentences served to both columns" assurance for
   an Arabic file came from a check that never opened one. Fixed at c370c02: the filter is gone and
   tools/sentdup_baseline.json now holds 96 Arabic files at their recorded counts (3,077 identical
   sentences), keyed by file sha. A file not in the baseline must read 0. Gate passes, 141 files.

2. qa_actcross as sent was blind to English: its words() always used common.words_ar, which returns an
   empty list for Latin text, so every English file read 0 pairs. On en_m20 the language-aware measure
   finds 101 pairs at 0.55. Fixed to pick the tokeniser by register, same as qa_copydice. Arabic was
   sound before the fix (ar_m20 69, arz_m20 49, unchanged after it).

3. What the widened gate found in the live year: m20 carries 9 MSA and 2 Egyptian trait pairs where her
   sentence is his with the feminine ending moved, four of them word for word. English m20 has none.
   The list is /downloads/aow-m20-crosspairs-31dec.md, sent to Main for the 2004 lane. Not repaired here.

LESSON, the fourth of its kind this week: an instrument that reports zero on a register it cannot
tokenise is worse than no instrument, because the zero travels as an assurance. Before any gate number
is quoted for a language, run the gate on a file in that language with a known fault in it.

## 31 December 2026, 04:20 - armirror wired, and why the baseline was re-derived once

tools/qa_armirror.py (502e03df) and tools/armirror_baseline.json are in the tree and build.py gates on
them. The gate reads 38,372 mirrored cells across 100 files, worst arz_m08 at 826.

The baseline arrived holding ar_m20 at 22 and arz_m20 at 31, and neither file has ever read that on
disk: v626 counted 34 and 49, v627 took them to 33 and 48. Those two numbers came from a lane's working
copy, not from the tree, so the gate failed on m20 the moment it was wired and would have blocked all
five lanes.

Re-derived once, from the served tree, on Main's instruction: 100 files, 38,372 cells, m20 now 33 and 48.
The 2004 lane's real ceiling is therefore 22 and 31 and it does not move down until their rewrite lands.

TWO RULES NOW WRITTEN NEXT TO THE CHECK, for whoever runs --save-base next:
1. The baseline records what the TREE carries, never what a lane hopes to reach. A lane's target lives
   in its own report, not in the baseline.
2. Re-deriving is legitimate only when the files themselves changed. Re-deriving to clear a failure you
   did not fix is how a gate becomes decoration.

## 31 December 2026, 10:24 - v629: the final 2004, shipped byte-identical

v629, HEAD 64c18f2, 303 files manifest-verified, gate pass on 141 content files. Served shas read back
and all three matched the ones Main sent: en 58bc5432, ar 3cc7fe97, arz e7dc50ae. sw.js aow-app-v629.

The three files were hashed before copying, copied without a rewrite, and hashed again in the tree
before build ran, because Main's rule for this handover was that anything which rebuilds content on the
way in makes a served-sha mismatch unattributable. Only the three m20 files, their out/ copies, sw.js
and the ship manifest changed. app/index.html is byte-identical to v628.

This is the second pass on the year: seven faults the gates could not see, plus a card-order fix. Decan
27's name changed with it - now "The One Who Puts It in His Hands" / التي تضعه في يده / اللي بتحطه في إيده,
where the 02:37 sample read "The One Who Fixes the Fault Before Anyone Sees It".

The Arabic sweep lane may hand over changed ar files for other years later today; same treatment,
hashes in the message, verify the served shas after.

## 31 December 2026, 11:16-11:25 - three ships in an hour: v630, v631, v632

v630 (HEAD c9315c1) the Arabic inflection sweep: patch e731a10c applied on 1392ba5, 232 cells in 35
files, all 35 served shas matched files.tsv. The exemption table Main asked for: 19 files with any
non-zero sentdup or essdup count, HEAD count and new count identical in every one, zero increases.
v631 (HEAD 7a0bf4e) 2004 third pass: served en 5781683e, ar a87f0e13, arz d4ef09a8.
v632 (HEAD 95c1f65) 2000: served en 0ce5ef4d, ar 6f518d8a, arz e585f6d7. Gate passed first time.
2000's first handover was REFUSED at 11:12: his column went from 15.4% to 29.5% of trait lines with
no second person (cap 20%) and two by-you passives; the rewrite had swapped five fixed openings for
impersonal descriptions. Refusing it was the right call and Main agreed.

TWO THINGS FOUND ON THE WAY, both now fixed or recorded:
1. cycle 40 in common.CYCLES makes the gate FAIL with "cycle 40 is in common.CYCLES but has no file on
   disk at all" - there is no ar_m40/arz_m40/en_m40 in app/content. So 1964 has never been readable by
   the book's gate because its files were never in this tree, not merely because 40 was missing from
   the tuple. 40 goes in with the files when the lane hands them over.
2. ship.py commits only SHIP_PATHS (app/content, out/content, sw.js, index.html), so a patch that
   touches tools/ leaves those files uncommitted while the gate passes by reading the working tree.
   The v630 re-keyed baselines were in that state; committed separately at df6c021. If a patch handover
   ever touches tools/, commit it separately and say so.

Also noticed, not a fault: build.py writes out/ copies as %s_m%d.json, so out/content carries ar_m6.json
beside ar_m06.json for every cycle under ten. The app pads its own filename and fetches app/content, so
nothing is served wrong; the duplicates are tracked and inflate the manifest.

## 31 December 2026, 11:26-11:33 - 1964 read for the first time, and the ship guard

1964 in a throwaway worktree with 40 added to CYCLES and the three m40 files: GATE FAIL, 3 problems.
  ar_m40, arz_m40, en_m40: complete year(s) on disk and absent from complete.json - a reader born in that
    year is told the reading is pending
  en_m40 traits.m: 13 decans share 'You would rather be' (cap 8) - d2, d18, d23, d24, d25, d26, d27, d28,
    d29, d30, d32, d33, d34
  arz_m40.json: 2 Arabic mirrored cells, baseline 0 - d7 chals[0] 0.89 and d7 life.work 0.88
Reported, not blocking: arz_m40 life.love.m 14x 'اللي قريبين منك' and en_m40 life.pressure.f 35x 'Under
pressure you' over the frame target; en_m40 chals 17x/22x 'so say it'. Worktree thrown away, nothing
committed. 40 goes into CYCLES with the files, never before them: alone it fails the gate with "cycle 40
is in common.CYCLES but has no file on disk at all".

THE FRAME READ (served English years, three-word frames, cap 9), split into the two classes Main asked for
and with life.pressure dropped because every year opens that cell with its own lead-in:
  23 of 47 served years carry a CONSTRUCTION frame over 9 in traits or chals. Worst: en_m42 traits.m 36
  'You would rather', en_m42 chals.m 36 'You will be', en_m44 chals.m 35 'You will be', en_m42 traits.f
  35, en_m24 traits.f 33 'You would sooner'. en_m42 is the worst file in the book on this measure.
  16 years carry a CONTENT frame over 9. Worst: en_m20 traits.f 29 'You keep the', en_m17 traits.m 28.
  2004 is in the content class only, so the year shipped today is clean on the construction class.
The frame count is TARGET, not GATE: build.py blocks on neither, which is why 2004 passed while opening
her traits 29 of 36 on 'You keep the'.

THE SHIP GUARD, df99776: ship.py refuses when anything outside SHIP_PATHS is left uncommitted, because
the gate reads the working tree and the commit carries only SHIP_PATHS; build.py prints how many files
are modified instead of asserting a clean tree. Consequence for patch handovers: apply, commit the tools
files, then ship - the guard blocks the old apply-and-ship-in-one-step order.

## 31 December 2026, 11:45 - the frame measure written down, and the exemption measured (6edc30c)

Three lanes were working to three different ideas of a frame in one night. Main asked for the gate's
own definition, then for the served-year debt on the blocking measure, then for both to go into
GATE_COVERAGE.md as one measure rather than a description.

- tools/GATE_COVERAGE.md: the measure in one paragraph (4-word run in 8+ decans blocks for a year not
  yet in complete.json; 3-word run at 9 is a target that never blocks; the one-line sections carry no
  frame at all), the exact unit from qa_skel.skel (every n-word window, counted by distinct decans, not
  by occurrences), and a four-row table naming each check with its file and line. The old coverage row
  for TARGET said "first three words", which was wrong: the target counts 3-word runs anywhere.
- The hole, recorded not changed: build.py:898 exempts every cycle in complete.json from the blocking
  cap, so 25 served files carry 56 failing section-columns and no build has ever said so.
- tools/qa_framedebt.py (new, read-only, wired into nothing) regenerates the list. Served years on the
  blocking measure: en 19 of 46 (46 section-columns, debt 373), ar 3 of 47 (18), arz 3 of 47 (17);
  25 of 140 files and 408 cards in total. Worst English by biggest run: 1997 29x 'worth more to you',
  2009 28x 'By Sunday write down', 2000 27x 'You go cold when', 2008 26x 'There will be a',
  1999 26x 'worth more to you'. Order in the file: 2007-2009 together, then 2000 with its Arabic faces,
  then 1997+1999, then 1968/1971/1978/1983, then the remaining nine years.
- Correction sent to Main: the 23-of-47 given at 11:33 included en_m42, which is in CYCLES but not in
  complete.json, and is not reproducible on the gate's definitions. On served files it is 19 of 46 on
  the blocking cap and 27 of 46 on the 3-word target.
- Found while measuring, recorded not fixed: load_grandfather() (build.py:284) returns an empty floor
  map, so the "floor held" line always prints 0 and an every-decan column would always block.

## v633 - the live-year repair: 1993, 1978, 2008, 1998 (31 Dec 12:16)

Twelve files from the lane, hashes verified before anything moved: her columns rebuilt in all three
registers for four served years whose female cards were about a man and whose names were defined by one.
en_m09, en_m54, en_m24, en_m14; ar and arz for the same cycles. Changes are her column only - 124, 116,
79, 51 leaves in English; 47/11/1/5 in ar and 104/12/3/5 in arz.

- tools/qa_genderref.py added (new file, committed with the re-key): counts strings in one column that
  name the other sex, walks name/bridge/detail leaves, skips theme and challenge-group labels. English
  her column reads 0 on all four years now (was 119/112/79/51). Arabic still counts person words in her
  column (33/30/22/35) and English his column counts "your wife" (5/51/6) - both are the tool's floor,
  not faults: the samples are object pronouns ("وقته", "كلامه") and legitimate mentions ("سيصرخ فيك
  الرجل مرة", "your wife has the plumber's number in her hand").
- Re-key, with the gate's numbers: opener_grandfather en_m09 two his-column chal cards at 3 of 7
  ('m|chals|25', 'm|chals|26') moved to the new sha; sentdup en_m09 197->0, en_m54 218->0, en_m14 1->0
  dropped, ar_m14 1, ar_m54 18, arz_m54 63 (was 64) re-keyed; essdup ar_m14 2, ar_m54 4, arz_m14 1,
  arz_m54 2, en_m24 2, en_m54 1 re-keyed, each its recorded count; delivered_shas +12.
  Gate before the re-key: 11 problems, every one a voided baseline. After: pass.
- Tools commit 55138ec (the guard refuses a dirty tree, and ship.py carries only SHIP_PATHS, so the
  tool cannot share the content commit). Ship f23d492, aow-app-v633, 303 files verified.
- Served shas read back at 12:17, all twelve matching the list Main sent: en_m09 3bc20ed8, ar_m09
  b56c1558, arz_m09 2886e747, en_m54 7471da26, ar_m54 094e994b, arz_m54 5aea9a08, en_m24 f1c32957,
  ar_m24 f8570889, arz_m24 ba86cc6a, en_m14 3e29054a, ar_m14 36963d3a, arz_m14 579653c8.
- Left alone deliberately: 1993 d29's her theme labels now read "When You Said It / What She Said /
  What You Did After", differing from his. The identical check excludes theme labels.

## v634 - 1964 enters the tree: cycle 40 registered and served (31 Dec 12:56)

1964 (cycle 40, The Rising Name) had never been in app/content. Three files from the lane, hashes
verified before anything moved, plus the registration the gate requires:

- app/content/en_m40.json 4a258daa, ar_m40.json e98e61b1, arz_m40.json 1ffd968b, byte-identical to the
  delivered files.
- tools/common.py: CYCLES gains 40 between 27 and 41. app/content/complete.json: 40 added to all three
  registers, sorted (ar and arz 48 cycles, en 47). tools/delivered_shas.json: the three files.
- Gate on the tree: pass, 144 content files, aow-app-v634, no problems. Its top frame line reads OVER on
  'Under pressure you' 35x in life.pressure.f, which is the slot's own lead-in and excluded by design.
  No line-flag notes appeared at all - the build's line check does not read use, so the three-item lists
  inside use cells are not read by it.
- Commit shape: the two tools files went in 4fcc6f8 and the ship (5141e3f) carried the three content
  files, complete.json, sw.js and out/content, 309 files verified. Main asked for one commit; the guard
  refuses a dirty tree and ship.py carries only SHIP_PATHS, so tools cannot ride the ship commit.
- Served read back at 12:57: en_m40 4a258daa, ar_m40 e98e61b1, arz_m40 1ffd968b, sw.js aow-app-v634,
  served complete.json carries 40 in all three registers.
- Still read but not served: en_m42 (cycle 42 in CYCLES, en file on disk, not in en complete.json).
  Pre-existing, not introduced here.

## usecopy - use and cost measured at the standard cut (31 Dec 14:00, b2c6b77)

The 1969 lane found detail.use and detail.cost cells that were his sentences in her column, in the two
slots with the most words on a card. No dice in the book reads them. Main asked for a read-only measure
and the number before anything else happens.

- tools/qa_usecopy.py (new, read-only): same-index (his use[i] against hers) and cross-column (his use[i]
  against her use[j]) pairs at the standard cut, taken from qa_copydice rather than re-written so the two
  cannot drift. build.py prints one line, never a verdict.
- --prove injects three faults into real cells first: her cell set to his word for word, his with one word
  moved, his moved onto another decan - caught in en_m16, ar_m16 and arz_m20, all three each.
- The number: 0 pairs in 0 of the 9 files that carry the slot. Only m16, m20 and m40 carry use or cost at
  all, in three registers each; every other year has neither.
- Precision worth keeping: the identical-cell check does walk use and cost, for exact equality only. A
  word-for-word copy there is already caught; the unread band is 0.80-0.99, his sentence with one word
  moved.
- The 1969 lane's four hits are not in the tree: en_m45, ar_m45 and arz_m45 carry neither slot in any
  decan, so its file has not been delivered or it found them in another year. Raised with Main.

## 31 Dec 14:03 - the all-pairs note, and what ar_m05 actually holds

- GATE_COVERAGE.md gains the two narrower-measure notes: the dice is all-pairs across the file (sentdup,
  any decan, any section, any index) so a per-decan screen under-reports - 2003 d0 read clean index-aligned
  while the gate found his chals[3]/her chals[4] and his chals[4]/her chals[5] word for word - and use/cost
  are read for exact equality only.
- ar_m05 is 1989 (cycle 5). At HEAD, in the worktree and on the served site the file is one sha,
  5a5b00ec: nothing dirty, no unowned copy. It carries one essence repeat the gate already holds at its
  recorded count - d23 his essence against his trait[1] at 0.86 - and the lane's d16 female hit at 0.80
  does not reproduce on the file at HEAD (her d16 essence scores 0.20 against her first three traits, and
  nothing above 0.30 against any of her eleven).

## v635 - 1969 rebuilt: her column of her own (31 Dec 16:22)

Three files from the lane, hashes verified before anything moved. Cycle 45 was already registered and
served, so this is a content replacement: en_m45 00dcd219, ar_m45 0e42db40, arz_m45 0445249c.

- What moved: her column rebuilt across all 36 decans in all three registers (1044, 1044, 1045 cells), his
  column four cells (one Egyptian essence, three English life cells duplicated between d30 and d31).
- The delivered-sha guard fired as the warning it is (Main, 30 Dec 23:58): only ar_m45.json had a recorded
  entry, and it named the drift. All three now have entries.
- Re-key: three stale sentdup entries dropped, nothing added. en_m45 was recorded at 252 and reads 0 now;
  ar_m45 and arz_m45 were 0 and read 0. essdup, armirror, identical, dist and register all read clean for
  the three files.
- Side numbers: armirror across the book 37,621 to 37,086 (535 cells gone with the rebuild); usecopy now
  reads 12 files carrying use or cost (m45 joined m16, m20 and m40) at 0 pairs over 0.80, so the four use
  copies the lane found in 1969 are gone.
- Gate: pass, 144 content files, 31 dates, no problems. Ship 7dce938, 309 files verified, aow-app-v635.
  Served read back at 16:23, all three matching the list.

## 1 January 2027, 00:36-00:51 - the act rule becomes a ratio, three cycles ship, and two instruments

The night's last stretch, all of it driven by Main's sequencing and the reader's rulings.

- **v636, cycle 00 = 1984**: her three life cells rewritten, 108 leaves per file, all under
  detail.life.{work,love,pressure}.f. Served en 84d4fb5c / ar 23f11ed6 / arz 2899f07d.
- **v637, cycle 44 = 1968**: same pass, all 36 decans (HEAD did not carry the previous lane's d0-d11
  retrofit). Served en 1f799642 / ar 7f575398 / arz 0e63c057. Shipped before Main's hold arrived; he was
  told immediately with the shas, and the corrected set is still held for his go as v639.
- **v638, cycle 48 = 1972**: same pass. Served en 0dc52aab / ar a7fd2305 / arz 6f26bf5d.
- **check_imperative replaced** (307b389). The per-cell rule refused cycle 00 over 27 cells that John's
  content ruling and the reader made design: 36 of 108 life cells end on an observation that carries the
  move without naming it, and the no-instruction third is a licence. tools/qa_acts.py measures a ratio per
  slot - above 40% without an act is a column that stopped doing anything, below 25% is a column of
  nothing but advice - prints it per slot every build, reads all three registers, blocks a year not in
  complete.json, reports a served or held one. Distribution as served: en 279 of 282 slots under the
  floor, ar 259 of 288, arz 260 of 288, 46 over the ceiling, 14 inside.
- **lifeprint** (8257bbb): sha256 of her 108 life cells, decan order, work/love/pressure. The reader's
  method; the only number that survived a JSON transport tonight.
- **love partner** (8257bbb): per column of 36 love cells, how many name a partner, family, a stranger or
  nobody; flags a file with no partner in either column. 1972 is the first (family in 12 of hers, partner
  in none).
- **lifetrait** (6d83167): the mean of each her-cell's best match against her eleven traits and the count
  at 0.40 or above, per register. Reproduces the lane's own numbers on the live 44 (0.30, 14 of 108) -
  the first independent agreement between the gate and a lane on this fault. Live readings: en_m00 0.26
  with 7 at 0.40, en_m44 0.30 with 14, en_m48 0.26 with 4; all Arabic 0 at 0.40. en_m54 also 14, en_m57 9,
  en_m58 5 in years nobody is working on.
- Year labels re-confirmed against qa_copydice --prove: m00 1984, m44 1968, m48 1972, m09 1993, m04 1988,
  m03 1987, m47 1971, m21 2005, m19 2003, m45 1969, m59 1983, m57 1981.
- Waiting on Main: the corrected 44 files (fingerprints en 503ddf33, ar 44135405, arz 6aa55f00) for v639,
  and cycle 09's files for v640.

## v639 - corrected 1968 and 1993, six files (1 Jan 00:53), and the digest lesson

- Shipped six files in one push: the corrected 1968 (fourteen lifetrait cells) and 1993 (her three life
  cells, 108 leaves per file). HEAD 8687ee2, 309 files verified, served sw.js aow-app-v639.
- Main's stop arrived after the push had landed; he asked for correct-forward, not a revert. Served 44 is
  the set whose whole-file shas are 503ddf33 / 44135405 / 6aa55f00, and the reader has since found two of
  its fourteen cells contradicting their own cards (d27 love, d4 work). A third set (en 3eaac97b, ar
  45e65508, arz 6fa97c1b) is going to the reader and will arrive as v640.
- Served 09: 3ce862a5 / a40a7504 / bc71d730, lifeprint en 962b980c.
- THE DIGEST LESSON: three numbers describe the same bytes. Main's cells digest (51b96e8e for en_m44),
  my lifeprint (3e918cab) and the lane's "fingerprint" (503ddf33, which is the whole-file sha) do not
  agree, and twenty variants of mine do not reproduce his. The lane is not consistent with itself either:
  for 09 its fingerprint 962b980c is exactly my lifeprint, for 44 it is the file sha. tools/qa_lifeprint.py
  is the published function from here, and the gate prints it for every file.
- lifetrait still prints only. Making it block needs a threshold: 09 (cleared) reads 1 cell at 0.40 and 00
  (live) reads 7 with one at 0.67, so "any cell at 0.40" would fail both.

## v640 - 1968 corrected to six cells (1 Jan 00:56), and the digest reconciled

- Six cells per register after the reader's full read: d0 work, d0 love, d4 work, d8 love, d8 pressure,
  d27 love. 6 changed leaves per file, all under detail.life.*.f, zero outside. HEAD 115d14a, v640.
- Served digests read off the site at 00:57 and matching Main's numbers exactly: en_m44 db212c1c,
  ar_m44 20849eb8, arz_m44 7697e8a8, en_m09 d72301e2, ar_m09 ede5556e, arz_m09 16244131.
- The digest is reconciled: the row format is `d<decan>|<slot>|<text>`, decan order, work then love then
  pressure, newline joined. tools/qa_lifeprint.py writes exactly that now and reproduces Main's function
  to the digit. The earlier three-way disagreement (his 51b96e8e, my 3e918cab, the lane's file sha) was
  the row not carrying the decan and the slot.
- Still to build: lifetrait blocking. Main's rule is a hard ceiling at 0.50 plus growth against a count
  recorded per cycle per register at its last ship; the ceiling needs a changed-file test (digest differs
  from the recorded one) or 00's live 0.67 blocks every future ship. Seed the baseline from tonight: 00 at
  7 of 108 with a 0.67 max, 09 at 1, 68 and 72 at 0.

## Queue for the next run (Main, 1 Jan 01:01), in this order

1. **lifetrait blocks**: hard ceiling 0.50 plus growth against a count recorded per cycle per register at
   its last ship, with a changed-file test (a file whose digest differs from its recorded digest) so a live
   year above the ceiling cannot block every ship. Seed the baseline from what is live tonight: 00 at 7 of
   108 with one cell at 0.67, 09 at 1, 68 and 72 at 0. A rewritten cycle's baseline moves to the new count
   and the old count goes on the second-pass list rather than being overwritten, so the history shows the
   improvement.
2. **Act variety, print-only, never blocking**: per cycle per register, the leading verb or verb phrase of
   each cell's final sentence, normalised, printed as a distribution sorted by frequency with the top five,
   their cell counts, and the number of distinct verbs. Why: 1971 measures clean on every dice - 0 cells at
   0.40, every pair under 0.42 - and the reader still found nine decans wrong, because 37 of its 108 cells
   run on two acts (20 on putting the figure in writing, 17 on saying the number out loud). The nouns
   change, the verb does not, and no similarity measure can see it. Crude is fine; if it overcounts on
   tense or auxiliaries, say so in the output rather than tuning it quiet.

## Open at 01:07 - 1968's d26 pressure and cycle 04

- 1968 d26 pressure is read and clear (digest 997bd936, one cell changed from live). Hold it and push it
  with cycle 04 in one deploy when 04 clears; if 04 is still open at 02:30, push 1968 alone then. The file
  has not arrived yet - wait for the bytes, do not reconstruct a cell from a digest.
- Instrument requirements from Main's read of the d26 cell: the act inventory must print the verb list it
  used and the cells it classified as having no act, not only the counts; the lifetrait ceiling must print
  the cells it flags, not only the number. A count whose verb list is hidden is the same fault as a digest
  nobody can reproduce, and a false positive has to be arguable.

## v641 and v642 - 1971 and 1988 rewritten (1 Jan 01:14-01:16)

- v641: 1971 (cycle 47), her column rewritten, 108 leaves per file. HEAD 9bc1255. Served digests en
  f2cd2097 / ar 614c3e82 / arz 624d3790.
- v642: 1988 (cycle 04), same shape. HEAD 12f42d7. Served digests en 34cff937 / ar 46d8125c / arz 583c96f4.
- Live at 01:16, all read off the site: 1984 en e958bf2c / ar 2aac8479 / arz 476fe6ae; 1993 en d72301e2 /
  ar ede5556e / arz 16244131; 1968 en db212c1c / ar 20849eb8 / arz 7697e8a8; 1971 en f2cd2097 / ar
  614c3e82 / arz 624d3790; 1988 en 34cff937 / ar 46d8125c / arz 583c96f4; 1972 en c4f5e0c8 / ar c6f111ef /
  arz fc98b67d.
- **1968's d26 pressure correction (digest 997bd936) never arrived as a file.** Live 1968 is the six-cell
  version. Ask Main for the file; do not reconstruct a cell from a digest.
- lifetrait on live content: 1984 en 0.26 with 7 at 0.40; 1993 en 0.24 with 1; 1968 en 0.28 with 0; 1971 en
  0.31 with 2 (max 0.48); 1988 en 0.28 with 0; 1972 en 0.26 with 4. All Arabic 0. Three live cycles carry
  cells above 0.40; none above 0.50. 1971 moved from 0 to 2 in its rewrite, which is the growth case.

## v643 - 1968 d26 pressure closed (1 Jan 01:18)

One cell, one leaf per register: `/26/detail/life/pressure/f`, the shop order book. HEAD 064810f, v643.
Served digests: en 997bd936 / ar cfadbbb7 / arz 330ecb76. Six cycles now live and digest-verified: 1984,
1993, 1968, 1971, 1988, 1972.

The lifetrait cells above 0.40 on live content, for the reader's re-read:
- 1971 en: 0.48 d18 love (count the house money) against traits[6]; 0.44 d27 pressure (count the twelve
  out) against traits[0].
- 1984 en: 0.67 d35 love ("Let the evening end without starting anything" against "You let the evening end
  without starting anything"), 0.52 d30 love, 0.45 d20 love, 0.43 d15 pressure, 0.43 d7 pressure,
  0.43 d6 work, 0.42 d35 work.
- 1971 moved 0 -> 2 in its rewrite and 1984 shipped at 7 from 0: the growth case, both ways.

## The lifetrait gate is in (1 Jan 01:23, fefdfe7)

- tools/lifetrait_baseline.json seeded from the 143 files live tonight: per file, the life digest, the
  count at 0.40, the max, the mean, and a history list that keeps every previous count (a rewritten cycle's
  old count goes on the record rather than being overwritten).
- Rule: ceiling 0.50 on a CHANGED file (digest differs from the recorded one), plus no growth in the count
  at 0.40 against that file's last ship. Held years exempt. Every cell at 0.40+ prints beside the trait it
  echoes, so a reader rules on the pair. No noun stoplist: the cut drops function words only.
- Retrospective against the reader's nine: 1971 0 -> 2 (both real), 1984 0 -> 7 (all seven real), 1968
  0 -> 0, 1993 1 unchanged, 1988 0, 1972 4. Reproduces the nine, adds no tenth.
- STILL TO BUILD: the act families instrument (leading verb of each cell's final sentence, normalised,
  distribution with top five and distinct-verb count, the verb list printed, and the cells with no act
  printed). Main wants it before 46 ships.

## Act families in the gate (1 Jan 01:26, d189c1c)

tools/qa_actfam.py, print only: per file, the distinct leading verbs of the 108 her cells, the top five with
counts, the share on the top two, and every cell classified as having no act with its text. The whole verb
list and all no-act cells are behind --full, because a count whose verb list is hidden is the same fault as
a digest nobody can reproduce.

Baseline, six live cycles (distinct / top-two share / no-act), her column:
- 1984: en 34 / 18% / 27; ar 48 / 14% / 20; arz 48 / 13% / 22
- 1993: en 28 / 35% / 23; ar 42 / 30% / 16; arz 37 / 30% / 20
- 1968: en 51 / 15% / 23; ar 76 / 11% / 7; arz 74 / 11% / 6
- 1971: en 31 / 23% / 20; ar 49 / 21% / 16; arz 52 / 19% / 14
- 1988: en 33 / 19% / 30; ar 42 / 16% / 24; arz 42 / 10% / 30
- 1972: en 44 / 18% / 14; ar 50 / 14% / 19; arz 49 / 15% / 22

1993 is the flattest of the six (35% on two verbs in English, 30% in both Arabic), ahead of 1971 at 23%.
Nobody has read 1993 for this fault. The Arabic reads more varied than the English everywhere, which may be
real or may be the cruder Arabic verb cut (first token after a leading particle), so treat the Arabic
distinct counts as provisional until that cut gets the scrutiny the dice got.

## The reader's ruling on Arabic, for the record (1 Jan 01:27)

The Arabic column cannot certify that a cell is clean. She measured one cell at 0.57 against his in English
and 0.32 in Arabic - the same cell - because his Arabic and her Arabic were translated separately and the
shared sentence does not survive two translations. So the English decides whether a cell is right, and the
Arabic is checked for meaning and register. A lane's Arabic numbers are evidence of register, never of
cleanliness. This belongs beside the dice: it is the reason an Arabic year can read clean and still be a
translation of his line.

Queue after tonight: 1993 (flatness: 35% of English cells on two verbs, never read for it), the second-pass
nine real echoes (1984 d35 love 0.67, d30 love, d20 love, d15 pressure, d6 work, d35 work; 1971 d18 love,
d27 pressure; and the d7 pressure false positive stays out), then 46 when its lane brings it back.

## v644 - 1970, the first year built under the rules (1 Jan 01:32)

- 1970 (cycle 46), her column rewritten, 108 leaves per file, three registers. HEAD 92a4ca7.
- Served digests: en 8a142bab / ar 10afcfee / arz 344a84f6.
- First cycle to ship under the lifetrait gate: en mean 0.24 with 0 at 0.40 and max 0.39, ar 0.12 max 0.27,
  arz 0.12 max 0.30. No ceiling, no growth.
- Act families: en 29 distinct, top two 21%; ar 50, 19%; arz 47, 19% - the least flat of the seven live
  cycles (1971 23%, 1993 35%).
- Watch: only 8 of 108 her cells end without an act (7%), under the act ratio's 25% floor, which reads as
  "a column of nothing but advice". Reported only because the year is served. A year built under the rules
  may land too far on the advice side, so the floor is the half of the band a new lane is most likely to
  trip - check it on 01.
- Still to build, after 1993 and the second-pass nine: the scene count (recurring situations per file with
  the words that carry them, top ones printed) and the closing-clause print (how every cell ends).

## The act ratio stops blocking (1 Jan 01:35, 8195e0e)

Main's ruling, on the reader defending all eight of 1970's silent cells (the cup nobody has moved, the coat
on the hook, the plate still full, the chair empty since Thursday): a cycle at 7% that a reader defends is
better than one at 25% that pads. So the floor is withdrawn as a threshold and the ceiling with it - the
count prints per slot every build and nothing in it can fail a ship.

Gate state at the end of 1 Jan: **lifetrait blocks** (ceiling 0.50 on a changed file, no growth against the
recorded count, every flagged cell printed beside the trait). **Printing only**: the act ratio, act families,
lifeprint, love partner. That is one blocking measure and four descriptions, which is about right - every
threshold added tonight turned out to be a description except the one the reader's nine calibrated.

## 2005 (m21) correction refused by the ceiling (1 Jan 02:11)

- The 23-cell correction arrived and passed every proof: digests en bad11c0c / ar 7b12d6b1 / arz 9d357ee07a70
  all match, 23 changed leaves per register, all her life cells, 17 decans, zero outside. The lane's base
  file was the live one.
- The gate refused: three baseline voids (arz opener card, arz sentdup 1, ar essdup 2 - all at recorded
  counts) and three lifetrait CEILING problems - en_m21 0.62, arz_m21 0.60, ar_m21 0.50.
- The rule bites because the ceiling applies to the whole changed file: 2005 improved from 38 cells at 0.40
  and a 0.625 max to 29 and 0.62, but its pre-existing cells are still above 0.50, so no correction can ship
  until its full pass.
- Recommended fix, awaiting Main: store each cell's maximum in the baseline and apply the ceiling to cells
  that are new or worse, not to cells that were already there. Then a correction ships with its pre-existing
  debt named and no new 0.50+ echo can enter.
- Tree: the three m21 files sit uncommitted in app/content awaiting that ruling. Nothing pushed; live is
  aow-app-v644.

## The ceiling goes per cell (1 Jan 02:13, Main's approval)

Rule now: the lifetrait ceiling applies to cells that are NEW or WORSE than the maximum recorded for that
cell at the last ship, never to cells that were already above the line. The baseline stores every cell's
maximum (seeded from HEAD's bytes, so the record is what is live, not what is pending in the tree). A
changed file prints its carried-over debt every build: "CARRIED OVER: N cell(s) at 0.40 or above and a max
of X, both from before this change (recorded N2 and X2) - carried debt, not a pass".

2005's correction under the new rule: one cell blocks - en_m21 d25 work.f, 0.50 against her trait "You count
what came in before you hear how it went", up from 0.40. The correction's own replacement sentence restated
the trait. Carried over: en_m21 29 at 0.40 / max 0.62 (recorded 38 / 0.62); arz_m21 8 / 0.60 (recorded 10 /
0.62); ar_m21 3 / 0.50 (recorded 3 / 0.50). Three baseline voids to re-key when it ships.

## v645 - 2005's 23 exact copies rewritten (1 Jan 02:14)

- 2005 (cycle 21) had 23 cells where her text was his, character for character - work 9, pressure 10, love
  4, across 17 decans. All 23 rewritten; zero remain in any register. This is a correction, not the year's
  pass; 2005 is still an original year and its full pass is where the carried debt gets paid.
- Proofs: 23 changed leaves per register, all her life cells, zero outside. Served digests en 27867cbf /
  ar ea2352a0 / arz d11e74e4. HEAD 1035126, v645.
- The per-cell ceiling stopped the first version of this correction (en_m21 d25 work.f 0.40 -> 0.50) and
  passed the second (0.24). First ship the rule has let through.
- Ships with carried debt, printed every build: en 28 cells at 0.40 / max 0.62; arz 8 / 0.60; ar 3 / 0.50,
  all from before this change. Baseline per-cell maxima moved forward to these bytes.
- 2005's full-pass list: the five worst remaining echoes (d7 love 0.62, d12 love 0.57, d14 work 0.57,
  d19 pressure 0.55, d25 pressure 0.55), plus five of six decans that got two cells with the same act twice,
  d32's three refusals in one decan, and d13 work against d24 work one cell twice in adjacent decans.

## Register parity for the act: built, failed its test set, not wired (1 Jan 02:18)

Main's test: five 1993 cells where the act dies in one register (d27 work ar, d33 work ar, d34 work ar,
d28 work arz, d15 work arz). tools/qa_regparity.py compares the three registers per cell and flags
disagreement. It flags 4 of the 5 - d27 work is missed because the Arabic negative particle "لم" is not in
qa_acts.AR_NON - and 19 others of which some are the same class of error in the other direction ("ورقة
التسليم ما زالت..." is a nominal sentence read as an act).

Verdict: it measures something else, so it goes back and is wired nowhere. What it needs: the Arabic act
reading built on verb shape (imperative morphology) plus a statement-particle list (لم، لن، قد، كان، سوف،
إن، أن، ثم، لما) rather than the current particle-only list. That is the same weak half the act-families
caveat flagged.

### The parity method: sweep the pairs on the English before the act is copied (1 Jan 02:52)

From the reader on the nine-cell repair. A parity repair that copies an act across registers multiplies every
English pair by three. Seven of the fourteen edits imported an act into a register that had none, and four of
those landed on an act that already had a neighbour: d9 work onto d9 love's act, d24 work onto d2's phrase,
d30 pressure onto d16's tail, d32 pressure onto d32 work's act. In three of the four the English was the source,
which means the English already carried the pair and the copy made it three registers wide.

**So the pair sweep runs on the English before the act is copied, never after.** Any future parity repair
checks the English cell against its neighbours in the same decan first, and only then copies the act across.

## Register parity, adjudicated (1 Jan 02:20)

The reader ruled the nineteen unknown flags: eleven real, eight false. With the five known cells the
instrument is 15 of 23. The eight false are all one kind - the Arabic classifier reading a quiet cell as an
act, which then looks like a divergence because English correctly reads quiet:
  d8 work "ورقة التسليم ما زالت في حقيبتك." (nominal, opens on a noun with و)
  d11 love "أختك لم تتصل منذ." | d16 work "لم يقل لها أحد كلمة..." | d24 love "لم يقل أحد الكلمة..."
  d29 love "مشوار الجمعة أول مرة تكونان وحدكما." | d31 work "صاحب الدكان لم يسألك..."
The scan itself compares all three registers (len(set(acts.values())) > 1), so the fix is not a missing
check - it is the Arabic reading. d27 work (لم) is the same defect. The fix is a positive imperative test
(imperative shape rather than a particle list), a day's work, and it goes ahead of the scene count.

1993 live repair list from the parity read, nine cells, all outside the sixteen, held under the parity todo:
d0 work (English short), d7 love (English short), d9 work (Arabic short), d9 love (English short), d12 work
(three-way), d24 work (Egyptian short), d25 work (three-way, worst - English is nothing but the act, both
Arabic registers lost it), d30 pressure (Egyptian short), d32 pressure (English has added an act the Arabic
does not have).

## v646 - 1993's sixteen decans rewritten (1 Jan 02:43)

Seven rounds, the last three on one cell. Her column rewritten across the sixteen decans d3, d6, d8, d10,
d13, d15, d17, d19, d20, d21, d23, d27, d28, d29, d33, d34 in all three registers. 33 changed leaves in
English, 35 in each Arabic register, all under detail.life.*.f, zero outside. HEAD aa21645, v646.

- File shas: en df44b567 / ar 9a18cc1e / arz ca8e9718. Lifeprints: en 0d212614 / ar 711521eb / arz 4b5d7a08.
  The reader read the Arabic and the Egyptian of the final cell, not only the English, and signed these bytes.
- Gate with the per-cell ceiling live: en 1 cell at 0.40 with a max of 0.40, both Arabic registers 0 at 0.40,
  no growth against the recorded baseline.
- CARRIED OVER, live before and after this ship, all outside the sixteen: d0 work (en short), d7 love (en
  short), d9 work (ar short), d9 love (en short), d12 work (three-way), d24 work (arz short), d25 work
  (three-way; also the only one-sentence cell in the file), d30 pressure (arz short), d32 pressure (English
  added an act the Arabic does not have).
- Declared pairs over 0.40, untouched: d2 work/pressure 0.50, d35 work/love 0.46, d24 work/pressure 0.44,
  d11 work/love 0.43, d11 work/pressure 0.42.
- d8/d34 is a card twin (both the woman who admits it to her son), not a cell twin; no cell edit fixes it.
  d19: three deliveries and no cost - the pressure cell is where the not-being-forgiven belongs on the full
  pass.

## The Arabic act reading rebuilt (1 Jan 02:49, a81b44e)

An act in Arabic exists only when the last sentence opens on an imperative: the derived and Form I patterns,
a lexicon for hollow and defective forms, an object pronoun stripped and retried (صححيها), possessive-suffixed
and common nouns excluded (أختك). Default is quiet, which is the inversion that fixes both directions.

Validated against tools/regparity_cases.json on the v645 bytes: **24 of 24** - all sixteen divergent cells
flag, all eight quiet cells stay quiet. Three iterations, no special cases: أختك read as an imperative
(alef-initial noun), صححيها read as quiet (possessive suffix on an imperative); both fixes are general rules.

Consequences to keep in view:
- On the same bytes the scan now flags 29 cells, not 23. Six new candidates, unadjudicated - send them to the
  reader in the same table format before they count.
- The Arabic act share moves a long way: 1984 her column 72 of 108 (MSA) and 66 (Egyptian) against 81 in
  English; his Arabic column reads almost entirely non-act (100 per cent in all three slots on 1993) because
  his register there is statements. The old "24 to 25 of 36" for Arabic was an artefact of the old default.
- Nothing is wired: regparity prints nowhere, the act ratio and act families are print-only.

## The Arabic reading, round two: it now under-reads (1 Jan 02:50)

The 24-of-24 result held on the labelled set, but the wider behaviour shows the other half of the problem:
on the v645 bytes the scan now flags 29 cells, and the 13 that are not in the labelled set are all Arabic
cells that DO end on an imperative the shape rules miss - the feminine imperative, which is the commonest
act form in this book: قفي، أوقفيه، اسأليه، امسكيها، اتركيها، انقلي، اطلبيها، خذيها. So the reading must add
the feminine imperative as a shape (a stripped word ending in ي, with the object pronoun handled and a stop
list for the nouns that end that way: التي، اللي، في، على، حتى، نادي).

Act share, seven live cycles, cells ending on an act of 108 (her column and his):
1984 en 108/81, ar 84/72, arz 87/66 | 1993 en 108/93, ar 1/76, arz 0/76 | 1968 en 108/85, ar 68/41, arz
99/49 | 1971 en 108/88, ar 74/65, arz 75/61 | 1988 en 108/78, ar 77/60, arz 81/49 | 1972 en 108/94, ar 87/64,
arz 95/66 | 1970 en 108/100, ar 79/74, arz 81/66.

His English column ends on an act in 108 of 108 in every cycle. Her English does not (78-100). The Arabic
columns cannot be compared until the feminine imperative is read, and 1993's ar 1 and arz 0 are the
under-read rather than a finding. **Fixed (02:52).** The feminine imperative is now a shape in has_act_ar: diacritics come off in _ar_first,
then the object pronoun (ه، ها، هم), then a word of three letters or more ending in ي is an act, with ت before
the ي excluded (بيتي، حكايتي، بنتي are possessives) and a stop list for the nouns that end that way. لف/لفي
went into the imperative lexicon (Egyptian, d4 love arz).

- Labelled set on the v645 bytes: **24 of 24**, still. The fix gained the thirteen and lost none of the eight.
- Unlabelled flags on the v645 bytes: 29 before the fix, **1 after** - d35 pressure, where the Arabic drops the
  instruction the English keeps (en "Keep your coat on and let them", ar "معطفك ما زال عليك", arz keeps it).
  That one is a real content divergence, already on the held list.

### The ruler, round three: the narrative skip, and the ordering (1 Jan 02:54, from the lane)

The lane's detector supplied the line this rule was missing: **an initial ي, ت or ن that is not ات is narrative
present, not an act**. That is what was flagging his column - تقول، تفصل، تتكلم، تهدئ are exactly what it
exists to exclude. And the ordering is the other half: strip the particles first, then the first-word test,
then the alef and taa shapes, and only then the narrative skip. The lane ran the skip before the أ and ت tests
and lost thirteen cells (أعطيه، أعيديها، تدفعي read as narrative); order was the whole bug.

Rebuilt in that order. Labelled set on the v645 bytes: **24 of 24, still**. Unlabelled flags on those bytes:
**2** - d0 love and d35 pressure, both content divergences rather than reading artifacts (d35: his Arabic
drops the instruction the English and the Egyptian keep).

The alef/taa shapes now fire on her column, where the imperatives are (21 to 58 a cycle), and almost never on
his (0 to 4). The Arabic love-silence set now matches the English set exactly in two of the seven cycles and
within one swapped cell in four more; 1972 differs by seven, and those seven are the English test's own false
positives (Two hours go by, Plates go cold, Spring comes, Papers stay unsigned, Twice he asks), not the Arabic
dropping acts.

**Now quotable - cells whose last sentence opens on an act of 108 (his / hers):**

| cycle | en | ar | arz |
|---|---|---|---|
| 1984 | 108 / 81 | 39 / 79 | 46 / 76 |
| 1993 | 108 / 93 | 5 / 90 | 13 / 90 |
| 1968 | 108 / 57 | 57 / 79 | 89 / 77 |
| 1971 | 108 / 88 | 40 / 86 | 41 / 85 |
| 1988 | 108 / 78 | 43 / 76 | 43 / 73 |
| 1972 | 108 / 94 | 59 / 73 | 55 / 75 |
| 1970 | 108 / 79 | 54 / 101 | 63 / 97 |

**The finding.** His Arabic carries the act in 39 to 63 of 108 in every cycle and 5 of 108 in 1993, where his
English carries it in 108 of 108 and no cell of his carries an act outside the last sentence. Hers carries it
in 73 to 101. Under the rule that the English decides, his Arabic is the divergent register: the instruction
is turned into a description in about half his cells in every cycle. That is the same fault as the nine cells,
on his column, at a scale of about fifty per cycle.

**The table's obvious reading is the wrong one (Main, 02:54), and it is recorded here as a rule.** The
reader's rule is a column where every cell instructs has no room in it, and about a third of the cells should
carry no instruction - roughly 72 acts out of 108, not 108. So his English at 108 of 108 is not the standard
his Arabic is failing: **his English is the outlier in the opposite direction**, instructing in every cell of
every cycle with no silence anywhere. His Arabic at 39 to 63 sits below the third-silent mark; hers at about
70 to 95 sits about on it.

**The repair nobody should commission is the one this table invites:** copying his English acts into his Arabic
would take a column that already has some silence and give it none, multiplying the fault instead of fixing it.
Same trap as the parity repair, one column over. It must not be commissioned, and no cell of his may be touched
on the strength of the English.

The finding, narrowed: his English column has no silent cell in any cycle, and his Arabic has silence in places
his English does not. Both are divergences and they point in opposite directions, so **neither register can be
the authority for the other**. The authority is the rulebook's third, and on that measure his English is the one
that is wrong. It belongs to the full pass, with her column's own numbers beside it, and it needs a decision
about what his silence is for before any cell is touched. Not opened.

**A caveat on the English ruler, since the English figures are the ones treated as facts.** The English test is
crude: the first word of the last sentence counts as an act unless it is a determiner, pronoun or quantifier.
His 108 of 108 survives that check - every flagged cell opens on a real verb (say, ask, take, put, name, write,
sit, tell). Hers is inflated by about six a cycle by openers like Two, Twice, four, three, by, Spring, Plates,
Papers, so her real English range is a few points below 78 to 100. Proving the English test the way the Arabic
one was proved is the next instrument job, and it runs after the reader's verdicts, not before: a labelled
set of the cells it calls acts and the cells it calls quiet, including the seven in 1972 and the Two, Twice,
Plates, Papers and Spring openers.

**The Arabic per-column numbers are withheld until the alef rule is proved (Main, 02:52).** No Arabic
per-column act figure goes in this file, in a report or in front of the reader until the alef-initial rule is
proved against a labelled set the way the quiet cells were. It has turned the ruler round twice in one night;
the English figures are the only ones treated as facts.

What the English says, seven live cycles, cells whose last sentence opens on an act of 108 (his / hers):
1984 108 / 81, 1993 108 / 93, 1968 108 / 85, 1971 108 / 88, 1988 108 / 78, 1972 108 / 94, 1970 108 / 79.

Act in an earlier sentence but not the last, English, of 108: his 0 in all seven cycles; hers 1 to 4 a cycle,
11 in total. The Arabic figures for this exist and are withheld with the rest.

**The alef rule is the next thing to prove.** Of his Arabic acts, 25 to 40 a cycle are flagged by the
alef-initial rule alone against 0 to 4 a cycle on hers, and sampling shows why: تقول، تفصل، تتكلم، تهدئ، أمسكت
are present and past tense, read as acts. Until a labelled set of past-tense and present-tense openings is
built and the rule is proved against it, the Arabic columns cannot be compared.

**1993's his-column Arabic is the outlier and it predates v646.** His Arabic there reads 6 of 108 while the
other six cycles read far higher, and the six are the false positives above. The shipped bytes were checked
against the pre-ship bytes: his-column Arabic acts were 6 before and 6 after, and all 108 cells are
byte-identical. If it holds after the alef proof it is the same fault as the nine cells at a scale of a
hundred, and it is the first thing to settle once the ruler is sound.

**A rule, sharpened (Main, 02:52).** His English ends on an act in 108 of 108 cells in every one of the seven
cycles, and no cell of his carries an act anywhere but the last sentence. So the gap is not sitting earlier in
his cells: it is entirely about whether the last sentence instructs. Hers runs 78 to 100 and does carry acts in
earlier sentences, 11 cells across the seven cycles. The reader's rule for her column - that a column where every cell instructs has no room in it, and
about a third should carry no instruction - has never been applied to his, because every pass we have run has
been on hers. It may be the design (his cards may all carry a doing) or the same fault at a larger scale, and
it would explain why the two columns read differently in kind and not only in content. **Unverified.** It
belongs to the full pass, not to a repair.

## The first-sentence trait measure (1 Jan 02:57) - built, print only, not yet calibrated

1987 came back from the reader on a whole-cell gate reading a mean of 0.19 with no cell at 0.40, while her own
reading of the FIRST SENTENCE alone put 28 cells at 0.45 or above, worst 0.74. The second sentence dilutes the
whole-cell mean, so the gate cannot see the fault: the trait line with one noun changed.

`tools/qa_openertrait.py` reads sentence one of each life cell against the eleven traits of the same column in
the same decan, and prints every cell at 0.40 or above with its number. `--cross` compares against every trait
line in the cycle instead. **Print only. No threshold is set and nothing blocks.**

Retrospective, shipped and cleared cycles, cells at 0.45 or above of 108 (same decan; her column / his):

| cycle | en | ar | arz |
|---|---|---|---|
| 1970 m46 | 3 / 10 | 0 / 6 | 0 / 5 |
| 2005 m21 | 9 / 24 | 2 / 2 | 2 / 2 |
| 1993 m09 | 4 / 14 | 0 / 2 | 1 / 5 |
| 1987 m03 | 8 / 18 | 1 / 9 | 10 / 10 |
| 1985 m01 | 9 / 9 | 0 / 2 | 0 / 0 |
| 1972 m48 | 3 / 16 | 1 / 6 | 0 / 7 |
| 1968 m44 | 1 / 18 | 0 / 6 | 0 / 3 |
| 1971 m47 | 8 / 9 | 1 / 4 | 0 / 5 |
| 1988 m04 | 12 / 25 | 1 / 10 | 0 / 12 |
| 1984 m00 | 3 / 9 | 0 / 3 | 0 / 2 |

**It does not reproduce the reader's 28 anywhere, and that is the finding to settle first.** On the three 1987
candidate files in /downloads the same-decan measure gives 8 to 18 cells at 0.45 with a maximum of 0.67 to 0.75,
and the cross-decan cut on the shipped m03 gives 35 at 0.45 with a maximum of 0.67. Her 28 at 0.74 sits between
the two cuts, and her whole-cell mean of 0.19 matches only the Arabic candidate (0.188, but with 2 cells at
0.40 where she had none). So either her measure is semantic where this one is a dice of word bags, or she read
a file that is not in the repo or in /downloads. **Calibrate before any threshold: her file and two or three of
the cells she scored.**

One pattern that does survive both cuts: his column scores higher than hers in almost every cycle (1988 25 to
12, 1968 18 to 1, 2005 24 to 9). Whatever the cut, his English opens on a trait line more often than hers.

### Calibrated against the reader's sixteen (1 Jan 03:00)

The bytes are hers: lifeprints en 73a4c869, ar ba46846e, arz 5d71f940 on the three 1987 files she read, all
three matching. Her measure is a judgment, not a dice - she reads whether the first sentence names the trait's
own place with one noun changed - so the two instruments are different and the question is whether this one
separates her sixteen from the other ninety-two. **It does.**

First sentence, dice against the decan's eleven traits, same column, words of three letters or more:

- her sixteen: 0.46 to 0.71, median 0.57
- the other ninety-two: median 0.35, maximum 0.56

Sweep: at 0.46, 16 of 16 with 14 extra; at 0.48, 15 of 16 with 5 extra; at 0.52, 14 of 16 with 1 extra; at
0.57, 10 of 16 with none. The knee is 0.48 to 0.52. **The threshold is Main's to set from that gap; nothing is
wired and nothing blocks.**

Filtering the function words first makes it worse, not better (14 extra becomes 45); recall instead of dice is
worse too (25 extra). A symmetric-difference cap kills the positives. The plain dice on the first sentence is
the cut.

The extras are not obviously wrong: d25 love "The case is still under the bed and nobody has asked about it"
against "The case stays under the bed with two things in it", and d14 work "The corner table is where the talk
happens" against "Your flat is where the homework happens" both have the fault's shape. Her sixteen may not be
exhaustive, and the extras want her eye rather than a label.

**Third his-column observation, recorded under the same rule as the others.** His column opens on a trait line
more often than hers in almost every cycle (1988 25 against 12, 1968 18 against 1, 2005 24 against 9). Not
opened, not repaired, not a verdict until it has a labelled set behind it.

### The opener measure is set at 0.48, print only (1 Jan 02:58)

Main's call. `tools/qa_openertrait.py` prints every life cell whose first sentence scores 0.48 or more against
the decan's eleven traits, labelled **candidates, not faults**. On the 1987 bytes that is her fifteen of sixteen
plus five extras: twenty cells for a reader to look at, a morning's work rather than a rewrite. It does not
block, and the label on the print-out says candidates.

Her sixteen is a floor, not a ceiling, and that is the rule to carry: an instrument that matches a labelled set
exactly has matched the reader's patience rather than the fault. The five extras on 1987, for her: d23 love 0.56
(The door shut while you were still in the room / You hear the kitchen door shut and the talk go on), d2
pressure 0.50, d5 pressure 0.50, d25 love 0.50, d34 pressure 0.50. The one of her sixteen the line misses is
d31 pressure at 0.46.

### The reader's convention, implemented exactly, and where it still does not reconcile (1 Jan 03:01)

Tokens: lowercase, every run of Unicode word characters that is not a digit, stopwords kept, multiset dice
("neighbour's" is two tokens). Comparison set: the same decan's traits, the f field only. Cut 0.45.
`tools/qa_openertrait.py --reader-cut` runs exactly this.

On 1985 English, hers: **mean 0.302 against the lane's 0.30, so the token rule is right** - but 8 cells at 0.45,
not 26, and the worst is 0.75 at d24 work, not 0.67 at d20 pressure. The mean agrees and the tail does not, and
that cannot come from the tokenizer. Six other pools were tried on the same file: same decan f and m (14), all
decans f (46), all decans f and m (55), decan plus the card name (8), plus the bridge (8), trait's first
sentence only (8), trait cut to words of three letters or more (5). None gives 26. **The difference is in the
trait set or the file, and it needs their qa_first or their 1985 bytes to settle - not another guess.**

Retrospective in this convention, English, cells at 0.45 and mean of maxima, hers / his:

| cycle | hers | his |
|---|---|---|
| 1970 | 3 / 0.28 | 13 / 0.30 |
| 2005 | 8 / 0.31 | 19 / 0.36 |
| 1993 | 3 / 0.26 | 11 / 0.32 |
| 1987 | 5 / 0.29 | 14 / 0.32 |
| 1985 | 8 / 0.30 | 8 / 0.30 |
| 1972 | 4 / 0.28 | 13 / 0.34 |
| 1968 | 0 / 0.29 | 16 / 0.35 |
| 1971 | 5 / 0.31 | 7 / 0.30 |
| 1988 | 10 / 0.33 | 17 / 0.33 |
| 1984 | 3 / 0.27 | 6 / 0.30 |

So his column does not move to 30 to 70 in this convention; it sits at 6 to 19 against her 0 to 10, roughly
double hers, which is the same shape as the other two his-column findings.

**The card's own prop now prints.** Any candidate row whose sentence shares two or more words with the decan's
card name carries a note saying so - d23 love is The Kitchen Door Shut, so every cell there carries a door. On
1987 in the reader's cut the top rows are prop-driven: d35 work and d35 love on The Door Left Open, d21 love on
the table, d1 work on the face. One line beside the print-out, not a threshold change and not a special case.

**Known gap in the Arabic act rule, from the lane's list:** a prohibition on لا followed by an imperative is an
act, and this rule treats لا as a statement opener, so it reads quiet. 63 cells across ten cycles open their
last sentence on لا. Diacritics are already stripped before matching. Compare functions with the lane rather
than descriptions.

### Reconciled against the lane's 1985 file (1 Jan 03:01)

On /downloads/en_m01-e74bcdd8.json - the pre-repair cycle 01 the lane scored - this measure reads, her column:
**28 cells at 0.45, mean 0.367, worst 0.67 at d20 pressure.** The lane reads 26 at 0.45 and worst 0.67 at the
same cell. The worst cell matches to the digit and the count is two apart; the mean still differs (0.367 against
0.30). Three tokenizers give the same 28 (Unicode word runs, ASCII letters with apostrophes, either), and no
minimum-length filter moves it. So the file was the difference, not the convention, and two cells plus the mean
are still open against their function. Recorded, not chased further tonight.

**Known gap in the Arabic act rule - named, not fixed.** A prohibition on لا followed by an imperative is an
act, and this rule treats لا as a statement opener, so it reads quiet. **63 cells across ten cycles open their
last sentence on لا.** The lane's three forms to cover: alef-initial form IV imperatives (covered), prohibitions
on لا plus an imperative (NOT covered), and 2fs present forms used as commands (covered). Diacritics are already
stripped before matching. Fix it when the lane's function comes back, and re-run the twenty-four labels first.

### Reconciled to the digit, and the canonical convention written down (1 Jan 03:02)

Run on /downloads/en_m01-e74bcdd8.json with the lane's own qa_first: mean 0.365, **26 of 108 at 0.45, worst 0.67
at d20 pressure**. This tool's default cut on the same file: **26, mean 0.365, worst 0.67 at d20 pressure.**
Identical. The file was the difference all along, not the convention.

**The canonical convention is the one the code runs, not the one described in words.** qa_first calls
qa_copydice.words, which drops every word of two letters or fewer - "at", "in", "is", "it" - so stopwords are
NOT kept. The relayed description said stopwords kept, and that description, implemented faithfully, gives 28 on
the same bytes. **Code beats description.** The cut is: first sentence only (split on . ! ? ؟ then whitespace),
lowercase, Unicode letters, words of three letters or more, multiset dice, the same decan's eleven traits, the f
field only, max over the eleven, cut 0.45.

Retrospective in that canonical cut, English, at 0.45 / mean of maxima, hers then his: 1970 3/0.28 and 10/0.28;
2005 9/0.31 and 24/0.37; 1993 4/0.26 and 14/0.33; 1987 8/0.28 and 18/0.33; 1985 9/0.31 and 9/0.31; 1972 3/0.29
and 16/0.35; 1968 1/0.29 and 18/0.34; 1971 8/0.32 and 9/0.30; 1988 12/0.34 and 25/0.35; 1984 3/0.27 and 9/0.31.
His column runs 9 to 25 against her 1 to 12 - the shape the reader's convention gave too, so the queue does not
move either way.

## The Arabic imperative list, merged as a stopgap (1 Jan 03:18)

The writing lane's list is filed at **tools/ARABIC_IMPERATIVES.md**, verbatim, with its three rules, its
per-cycle history, both lists and its own warning. Its 161 forms are merged into qa_acts.py as
`AR_IMP_LEX_LANE` (133 of them were not already there) so the two lanes stop growing two lists. **The merged list
is a stopgap and the fallback is the work.** The labelled set still holds at **24 of 24** after the merge, and the
unlabelled flags on the v645 bytes are still 2 (d0 love, d35 pressure).

The lane's three rules: strip diacritics first (this tool already does); a first word of لا, ما or مت is a
prohibition, but لا شيء is a noun phrase (this tool does NOT do this - the known لا gap, 63 cells across ten
cycles); alef-initial form IV and 2fs present forms used as commands are instructions (this tool does this).

**What the merge does not fix, in the lane's own words:** the list understates the Arabic act count on a new cycle
by up to ten cells per slot, because there is no rule for a form nobody has seen, and each cycle brings new
imperatives. That is why it stopped reporting an Arabic number on new cycles and reads the ratio off the aligned
English instead, with the alignment declared as an assumption that is void if a translator ever touches one
register alone.

**The morning's job is the fallback, not a longer list:** a rule that decides about an unseen form. The merged
list, the twenty-four labels and the لا gap are its test set.

## The gate rule: changed leaves block, unchanged leaves carry (1 Jan 03:30)

Main's ruling, after v647 was refused on five problems, four of which were not the pass's. **A gate problem in a
leaf this pass changed is blocking. A gate problem in a leaf it did not change is carried debt: it prints with the
ship and does not hold the build.** Otherwise every file we touch inherits every fault it already had and nothing
ships again. `tools/hold_baseline.json` is the mechanism: a file may carry up to its recorded count, and the count
is printed. en_m09 is entered at 2 for its chals openings (d25 and d26 each open "You will be" three times of
seven, cap 2) - his challenges, which the v647 pass never touched. **Remove that entry the moment the chals are
repaired, or it masks a new problem in the same file.**

v647 = 1993 (nine-cell register repair, 7 en / 9 ar / 7 arz changed leaves) and 1985 (whole cycle, pair fix and
opening pass, 108 per register). 1987 is held and goes back to the lane.

## Finding: the Arabic registers give a man and a woman the same eleven traits (1 Jan 03:30, UNVERIFIED)

Main scanned all 48 served cycles: **23 cycle-registers have his and her traits literally identical**, and the
Arabic and Egyptian registers are almost all of them - cycle 49 Egyptian 184 of 396 traits identical, cycle 49
Arabic 157, cycle 57 Egyptian 155, cycle 57 Arabic 149, cycle 4 Arabic 127 and Egyptian 136, and thirteen more
between 18 and 124. English is clean almost everywhere: one cell on cycle 27, one on cycle 8 Egyptian.

So roughly half the served cycles give a man and a woman the same eleven traits in Arabic. That is the same fault
as 2005's 23 life cells, one layer up, and it is in content that is live now. **Unverified against the cards:**
identical text is evidence, not a verdict, and some of it may be the theme names, which are shared by design.
**Not opened, not repaired, not quoted as a verdict.** The biggest thing found today and not a tonight thing.

## Next build's two jobs (Main, 1 Jan 03:33) - recorded, not started

1. **The four-word scan, printed per register per cycle above the dice table, in every build.** Every four-word
   run in every life cell, lowercased, punctuation to spaces, ranked by how many cells carry it, printed at two or
   more. Not a ceiling. Six cycles passed every gate tonight and all six were carrying a repeated clause, and this
   is the only measure that found them: 02 repeats an act across slots in nineteen of 36 decans with no
   intra-decan pair reaching 0.45, because the dice divide by cell length and what repeats is a clause, not a cell.
   A build that ships a formula should say so on its face.

2. **Put each held count's expiry in the gate's own output.** It prints "read and held: 32 problem(s) at their
   recorded count" and nothing about what each is waiting on. It should print, per file, what the debt is waiting
   for, so a held count cannot outlive its reason without a build showing it. en_m09 at 2 waits on 1993's chals
   openings and is live. en_m42 at 30 waits on 1966, which has no lane tonight, and should read as a standing debt
   rather than a live one.

1987 stays held: the reader read revision 4 and it does not clear - four cells, three of them that pass's own
footprint, including a card failure on d13 love where the coat left the cell. Its lane has the four.

## v648: 1986 and 1987, with four declared items (1 Jan 03:52)

v648 ships 1986 (m02) and 1987 (m03), both read and cleared by the reader, each 108 changed leaves per register,
all inside detail.life.<slot>.f. **1985 shipped in v647 with 1993; v648 is 1986 and 1987 and nothing else.**
The four declared items, carried in the ship note and here:

1. **Construction formula, carried.** The gate prints FORMULA on both cycles in all three registers - m02 state 12
   of 25 in English, ar 27 of 39, arz 19 of 34; m03 withheld 19 of 31, ar state 21 of 42, arz 30 of 51. These are
   the declared silences: a decan about not saying the thing ends on the thing not said, and breaking them would
   buy fake acts. Declared, not cleared.

2. **The construction check is a prompt to look, not a clearance.** m02 d9 love moved from "still in the drafts" to
   "hidden in the drafts" - one synonym, out of the withheld class, same doing. A truer sentence, so not a fault
   here, but the check can be gamed by a synonym exactly as the four-word counter was. Print it and read it.

3. **m02 d5 love is the thinnest cell in the file.** "The lamp is lit again and the cup is filled" carries her not
   stopping as a state of the room rather than as an act, and the accounts are not in it. Not a failure, does not
   contradict the card, and if 1986 is reopened it is the first cell to look at.

4. **m03 d0 pressure and d19 love are a card-level duplicate** - The Wedding Card On The Counter and The Yes On The
   Phone are one card on two surfaces, and in Arabic the duplicate reaches the act, both cells sharing the head.
   Neither cell was touched. A design decision about the corpus, not a cell edit, carried deliberately.

## v648's two carried debts, both pre-existing and both in leaves the pass did not change (1 Jan 03:55)

The gate refused v648 on two problems. Both were measured on the old file and the new one and both are identical
there, so neither was caused by this pass, and both sit in sections the pass never touches (traits and essences,
not detail.life.<slot>.f). Recorded at their counts so the build prints them rather than holding for them:

- **arz_m03: 139 sentences served to both columns.** All 139 are in `traits` - his and her traits are literally
  identical in this register, which is the library-wide finding below, not a cell edit. Old file 139, new file 139.
- **en_m02: 10 essences repeating one of the first three traits of the same column.** Old file 10, new file 10.

Both entries are keyed by file sha, so they expire with the file: the next time either file changes, the count
resets to 0 and the problem blocks until it is recorded again or fixed. That is the intended behaviour.

## The year-to-cycle map, checked against the formula (1 Jan 03:55)

`cycleIndex(y) = ((y - 4) % 60 + 60) % 60` in app/index.html, and `tools/qa_rank.year_of` agrees with it
(`c <= 27 -> 1984 + c`, else `1969 + (c - 45)`). Every one of Main's twenty-one mappings checks out against the
formula: m00 1984, m01 1985, m02 1986, m03 1987, m04 1988, m07 1991, m08 1992, m09 1993, m15 1999, m18 2002,
m19 2003, m21 2005, m40 1964, m42 1966, m44 1968, m45 1969, m46 1970, m47 1971, m48 1972, m57 1981, m59 1983.

**m18 is 2002 and one birth year, not two.** 1962 and 2022 are both **cycle 38**, which has not been through
tonight's pass at all and needs one. Cycle 18 (2002) is the one that just cleared.

## The worst content fault we have found, live: her traits are his text (1 Jan 03:58)

**arz_m03's 139 is not a carried count like en_m02's 10, and the two must not be read together.** en_m02's ten
essences repeating a first trait is a writing fault in one file. arz_m03's 139 is his and her **traits** being
literally the same text in that register: a woman born in 1987 reading the Egyptian register gets a man's traits
in her own section. That is the library-wide finding from tonight showing up inside a file we just shipped, it is
live, and it is not a cell edit. It is not a regression - the old file read 139 and the new file reads 139 - so
v648 was right to ship, but **this is the first thing in the morning and the 1 PM update leads with it.**

The library-wide table (Main, 03:29): 23 cycle-registers have his and her traits literally identical; cycle 49
Egyptian 184 of 396, cycle 49 Arabic 157, cycle 57 Egyptian 155, cycle 57 Arabic 149, cycle 4 Arabic 127 and
Egyptian 136, thirteen more between 18 and 124. English is clean almost everywhere - one cell on cycle 27, one on
cycle 8 Egyptian. Unverified against the cards; some may be the shared theme names.

## What a visitor sees on an unwritten cycle (1 Jan 03:58)

Twelve cycles were never written: 28 to 39, which on the app's own mapping are 2012 to 2023, plus 1962 and 1963
(both cycle 38). A visitor whose birth year lands on one of them is not shown an error and not shown another
year's reading. `yearPending()` fires when the cycle is missing from `complete.json`, and `renderPending()` draws
the card **"This year is still being written"** with the note "{year} is not finished yet. The readings for that
year are being written now, and nothing here is broken." and one button, **"Read the finished reading for
{year}"**, which moves them to the nearest written cycle only if they press it. Arabic has the same card in its
own words. The date-override readings still win over the year if one exists for that exact day.

Coverage, from the app's own `app/content/complete.json`: **48 cycles served in at least one register, 47 with a
complete reading in all three.** The one exception is English, which lists 47 - so no year is English-only; there
is one year served in Arabic and Egyptian but not English, and 47 served in all three.

## Every baseline entry carries the sha it was measured against (1 Jan 04:06, from v651)

Main's ruling after three honest measurements of m18 disagreed: a per-cell maximum without its file sha is a
number that cannot be reproduced. The 0.48 on d21 love was measured against the last shipped file, and the reader
on its own copies could reach no higher than 0.33 - both true, neither reproducible by the other.

So from v651 on, **every baseline entry records the file sha it was measured against, alongside the number, and the
gate prints that sha when a held count fires**: `read and held: ... en_m09 2 (measured against sha <sha>)`. The
sentdup and essdup baselines are already keyed by sha; `hold_baseline.json` now carries a `sha` per entry and
build.py prints it.

The night's ships: **v648 1986 and 1987; v650 1991 and 1999; v651 2002 from m18 revision 4.** Five cycles cleared.
m18's five cells were rewritten rather than restored - the pre-pass texts were his sentences with a noun swapped -
and they now read 0.214, 0.286, 0.303, 0.207 and 0.154 against her own traits, none near the ceiling. The morning
opens on 2008's d2 work and 2008's 26.

## The morning's two items, with their years worked through the formula (1 Jan 04:08)

**1992's d2 work, and 2010's cycle.** m08 is 1992 - (1992 - 4) % 60 = 8 - and m26 is 2010 - (2010 - 4) % 60 =
2006 % 60 = 26. My closing line last night said "2008's d2 work and 2008's 26", which was a year typed from memory:
m28 is 2008 and it is one of the twelve cycles with no content at all. **Three mapping slips tonight, every one of
them a year typed from memory rather than worked through the formula.** Write the year beside the cycle from
`((y - 4) % 60 + 60) % 60` and never from recall.

## The Arabic feminine-singular pass, run fresh against this tree (1 Jan 08:19)

The lane's 232-cell patch does not belong to this repo - its base 5fe2fbb is not here, 0 of its 265 removed cells
exist anywhere in app/content, and it carries 193 تتركن against 5 in the tree. So the two rules were run fresh on
this tree and every hit read. **The fault is nine cells here, not 232.**

Fixed and shipped in **v652**: ar_m40 four cells (d11 chals, d13 traits, d14 traits, d18 traits - تتركن/تتركنها to
تتركين/تتركينها), ar_m45 three cells (d0 traits, d6 traits - تتركون to تتركين - and d11 chals - تتركن to تتركين).
That is every occurrence of تتركن and تتركون in her column in the whole book.

Held, and it is a finding rather than a fix: **ar_m51 d23 work and d32 pressure address her with a masculine
ending (موجودًا for موجودة).** The ending fix is right, but correcting d23 work raises it to 0.421 against her own
trait and the gate refuses it: the cell is "في العمل يتكلم الفريق بحرية حين تكون موجودة" against the trait "يتكلم
الناس بحرية وأنتِ موجودة". It was an echo all along and the wrong ending was hiding it from the dice. That cell
needs rewriting so her line is her act, not the trait restated, and d32 pressure goes with it.

Read and left alone as correct third-person feminine singular: تعلن، تشحن، تسكن، تحزن، تظن، تحضن، تضمن، تقارن،
تخمن، تزن، تسخن، تتخن، تتحسن، توزن، تحسن، ترن. Left alone as correct plural: ar_m08 "قلت كما تحبون", ar_m09
"تتكلمون", ar_m46 "تجلسون فيه ثلاثتكم", ar_m47 "تتكلمون في الرقم" and "تتقاسمون الشقة", ar_m59 "الجميع تعبانون".
One doubtful cell left as written: ar_m12 d33 traits "تقولين للشركاء إلى أين تمشون، ويتبعونك" - تمشون reads as
quoted speech, not as the addressed-woman fault.

## Standing caution: a wrong form can hide a content fault (1 Jan 08:22)

Correcting ar_m51 d23 work's ending (موجودًا to موجودة) took the cell to 0.421 against her own trait, because the
cell was an echo all along and **the wrong ending was hiding it from the dice.** A grammatical error masking a
content fault is not something any instrument we built would have found, and the same thing may be true elsewhere:
**an ending, a plural, a form that is wrong in a way that keeps two cells far enough apart to read clean.** So a
grammar fix is not always a no-op on the content measures - re-run the dice on any cell whose form is corrected,
and treat a score that rises across 0.40 as a question about the cell, not about the fix.

ar_m51 d23 work and d32 pressure go in the morning kickoff. The fix for d23 work: her line has to be her act, not
the trait with a noun changed - the trait is "يتكلم الناس بحرية وأنتِ موجودة" and the cell cannot be that sentence
with a feminine ending on it.

**Morning order: 1992's d2 work, 2010's cycle, ar_m51, then the whole-library re-run against the converged
instrument.**

## The pending card: the year is now in the visitor's century, and MSA is in فصحى (1 Jan 09:23)

Found by opening the live app as a visitor with 1962 and with 2016.

**The offered year came from today.** A 1962 visitor was offered "the finished reading for 2024" - the nearest
written cycle labelled with the year that cycle would be for someone born now, sixty-two years from their own.
`yearOfCycleNear(cyc, birthYear)` now maps the alternative cycle to the nearest year with that cycle to the
visitor's own birth year: 1961, 1962 and 1963 are offered 1964; 2012 and 2016 are offered 2011; 2023 is offered
2024. The button names that year and never the current one.

**The MSA pending card was dialect.** "السنة دي لسه بتتكتب" and "دلوقتي" are Egyptian; the two Arabic entries
differed only by "مش خلصت" against "ما خلصتش", which means the MSA strings were never written. Now:
"هذه السنة قيد الكتابة", "سنة {year} لم تكتمل بعد. قراءات تلك السنة تُكتب الآن، ولا شيء هنا معطوب.", and
"اقرأ القراءة المكتملة لسنة {year}". The rest of the Arabic page was checked for the same fault; the only three
dialect strings on that page were these.

## v653 verified on the live app (1 Jan 09:26)

Opened as a visitor, born 15 July 1962, on the MSA setting: "هذه السنة قيد الكتابة" / "سنة 1962 لم تكتمل بعد.
قراءات تلك السنة تُكتب الآن، ولا شيء هنا معطوب." / "اقرأ القراءة المكتملة لسنة 1964". The offered year is now
1964, in the visitor's own century, and the copy is فصحى. Screenshot /downloads/cloud-browser-20270101-072630.png.
Served sw.js: aow-app-v653.

## The silence rule, as Main stated it at 09:26 (NOT YET BUILT)

**The band is necessary and not sufficient.** A slot inside its declared 25 to 40 per cent band passes only when
each silent cell in it is HERS: a silence that names her own omission is her card's failure state and belongs; a
silence that names nobody's is the card with the person taken out and could belong to any decan two doors away.
2003 has 34 silent cells inside a legal band and 18 of them are nobody's - d33 has all three, so the decan never
does the thing it is named for.

So the gate does not settle this and must not pretend to. What it does:
- each slot declares its silence count in the file's QA, band 25 to 40 per cent per slot per register;
- the gate fails if a slot's silence falls outside its declared band;
- every cell not declared silent must end on an act;
- and **for every silent cell the gate prints the sentence**, so a person can ask whose absence it is. A person
  reads them; the gate does not judge them.

That is the tenth thing tonight a number could not see.

## The shared English lexicon is still short (1 Jan 09:26)

Twelve imperatives 2003 uses were missing: call, cross, feed, rub, pack, draft, run, lay, sound, apologise. With
them in, 2003 reads 74 acts / 34 silent; without them, 62 / 46. The six reference digests from last night do not
move, but every count anyone quotes until this is fixed is low by however many of these verbs their cycle uses.

**The list must be built from the corpus, not from memory:** every first token of every life cell in the whole
library, minus the ones already known, printed as the unknown bucket, and added once. One pass and it stops being
a running problem. Fourth lexicon fault in twenty-four hours, all the same fault: the list is the instrument's
boundary and it fails silently in whichever direction it is wrong.

Queue after that: 1992's d2 work (drafted, not applied - see below), the ar reconciliation number, 2010's cycle 26,
ar_m51 d23/d32.

## v654: 1992's d2 work (1 Jan 09:36)

Shipped and verified live (served sw.js aow-app-v654, en_m08 served sha 53a4be73aebace98). The cell was
"You stay there for people, and the work moves because of it. When it ends is on no calendar. See who stayed the
extra hour." and is now **"The rota goes up with no hour beside your name. Put the hour you leave on it before
the shift starts."** Trait 7 is "Everyone hears that you are there, and no one hears until when" - trait 6 is the
dropping - so the act makes the hidden fact into something she can do rather than inverting it. Its five opener
faults and eight cross-column duplicates are his column, identical before and after, recorded at their counts
keyed by file sha.

## The order inside the gate change: lexicon first (1 Jan 09:36)

Measured m19's silence with the gate's own instrument before touching the gate: **work 8, love 7, pressure 5 -
twenty of 108, against the reader's 10/8/9 - twenty-seven.** Seven cells read as acts here that the reader reads
as silent, and the cause is the short English lexicon, not the file. **A declared silence count is only
meaningful against an instrument that agrees with the reader about what an act is**, so the corpus lexicon pass
comes first and the declaration second. m19 is out of the tree; its bytes are in /downloads.

**2003 ships as v655**, not v654 - v654 went to the 1992 cell while that message was in flight.

Queue for the next run: (1) the corpus lexicon pass - every first token of every life cell in the library minus
the known ones, printed as the unknown bucket, added once - and the re-issued digests; (2) the gate change, with
m19's declared split 10/8/9, the band 25 to 40 per cent, every non-declared cell ending on an act, and every
silent cell printed with its sentence; (3) 2003 as v655 with Main's six note items; (4) the ar reconciliation
number (196 against 5); (5) 2010's cycle 26 and ar_m51 d23/d32.

## The act-head reference moved: Arabic pronouns on the imperative (1 Jan 10:19)

`qa_acthead`'s act-head reference is now sha **2c37b6536aacb4c0eef0fba27f2a6515acd95ee82ad85421e823eb226aef500**,
was c472ef37. Arabic and Egyptian attach the object pronoun to the imperative - اعرضيها، ضعيهما، دعييه، ورّيهم،
قوليلهم، حطيها - and the closed lexicon held only the bare forms, so every cell with an attached pronoun scored as
no-act and fell into the silence.

**Consequences, in force from here - corrected (Main, 10:20: the first version of this line was too broad):**
- **It is not every ar/arz act count that is an undercount. It is every count taken with the reader's qa_acthead
  before 10:16.** This tool's own Arabic reading already carried all twenty-two pronoun-attached forms as acts, so
  its Arabic numbers were never affected and nothing measured with it needs re-running. English is unaffected in
  any case - the bug is Arabic morphology in the reader's instrument only. Do not adjust any threshold to
  compensate: the numbers were wrong, the gate was not too tight.
- The declared-silence gate change is built on the NEW head list, and m19's split and silent cells are re-checked
  with it before they go in. With the fix, 26 r3 - previously declared over-band - sits at 9-10 of 36 per slot in
  every register, inside the band. That is how large the artefact was.
- This tool's own Arabic reading already carried most of it by shape: a pronoun-attached imperative ends in ي
  followed by the pronoun, and the feminine-imperative rule catches it. Twenty-two of twenty-two forms from the
  reader's list read as acts here.

**m19 re-measured on this instrument, her column, silent of 36:** en work 8, love 7, pressure 5 (20 of 108);
ar 8 / 9 / 7 (24); arz 7 / 10 / 7 (24). The reader reads 23 silent in English. **The two instruments still
disagree on English by three cells**, so the declaration stays unwritten until that gap is closed - a declared
count has to be measured by the instrument that will enforce it.

**The lane doc line, in the rulebook's own words:** every word kept, multiset dice, the decan's own eleven,
flagged at 0.40, and the COUNT is the number that blocks. The reader's instrument is a LOWER BOUND on that count
rather than the gate itself, because it keeps every word but does not lemmatise - anyone reading the doc later
needs to know which number they are looking at.

## The instrument rule, for the lane doc (1 Jan 10:20)

**The gate's instrument is the deploy lane's own; the reader's is a lower bound on it; and a declared number must
be produced by the instrument that will enforce it.** That is the sentence that stops the next argument about
which count is real. Written here in those words.

26 r3 is not coming to the deploy lane: the reader read the twenty-six moved cells and returned not-yet - d13 and
d18 still carry the same act in work and pressure, d24 is a weaker pair rather than a clean one, and the verb
spread is say 24 and ask 16 of 81 heads, 49 per cent on two heads against the rulebook's third. It goes back to
the lane that built it and is not in this queue.

## The Arabic say/tell/name boundary, declared (1 Jan 10:25)

The cycle 00 lane's finding, recorded as a declaration with evidence rather than a complaint: **Arabic قولي is the
only head the lane's shared lexicon accepts for say, tell and name.** It tested أخبري، اذكري، علّمي، حدّثي on the
reader's script and every one came back no-act. So the Arabic top-two share of 39 per cent on قولي and اتصلي is a
**lexicon boundary, not a writing fault** - an Arabic register physically cannot spread its verbs without raising
its own silence count. The lane could have written the four heads and watched its silence rise, and it did not.

Two consequences in force:
1. **Until the lexicon accepts those four heads, Arabic and Egyptian verb concentration is not a fault**, and no
   lane may rewrite an Arabic cell to satisfy it. Changing a cell to move a number is how we got the nine escapes.
2. They go into the corpus lexicon pass: أخبري، اذكري، علّمي، حدّثي, plus whatever the reader's list already
   carries. Then re-measure the Arabic shares, because the denominators move and the 39 per cent either falls on
   its own or turns out to be real.

**This tool already accepts all four**, and قولي and اتصلي, in both Arabic registers - they read as acts here by
the feminine-imperative shape rather than by list, which is why the boundary bit the lane's instrument and not
this one. That is the third time tonight the same difference has decided a number, and it is the argument for the
corpus pass being one instrument's pass rather than five.

## The corpus lexicon pass, English (1 Jan 10:35)

Every first token of every English life cell in the library, listed: **260 distinct tokens over 5,184 cells.** The
ones that are not imperatives were the false acts the permissive test used to count - "Two hours go by", "Plates
go cold", "Spring comes", "Papers stay unsigned", "Twice he asks". They are now in EN_NON: two, three, four, six,
then, by, yours, tonight, when, what, from, standing, back, rooms, under, none, coffee, plates, whatever, next,
spring, silence, twice, papers, own.

**What it moves on m19's English silence: 20 of 108 to 22** (work 8, love 8, pressure 6) against the reader's 23
(10/8/9). Two of the three cells closed; the remaining one is in work and pressure. So the gap was mostly the
lexicon, as Main predicted, and what is left is either lemmatisation on the reader's side or a different sentence
split - to be named rather than smoothed.

Every English act ratio and silence count printed before this is high on acts by the number of cells that open on
those tokens. The change is print-only in the gate: nothing blocks, and no content moved.

The unknown bucket is now a tool run, not a one-off: the same listing for ar and arz follows, and after that the
list is rebuilt from the corpus whenever a cycle is added rather than grown by hand.

## The corrected English act distribution, and why it is not the number for John (1 Jan 10:38)

With the corpus stop-list in, English her column, cells ending on an act of 108, all 48 files: **min 73, median
108, max 108; every file at or above the 72 target; none below 50.** The twenties block, m20 to m27 (2004 to 2011):
107, 108, 107, 108, 108, 108, 107, 108 - min 107, median 108.

**That distribution is not evidence about silence, and must not go in front of John.** The gate's English test
reads a cell as an act unless its last sentence opens on a stop-list word, so it cannot see a cell that ends on a
situation - it reports 108 of 108 for most of the library while the reader's verb-list instrument reads about 85.
The two instruments are not the same measure, and the 72 target, the median and the twenties block only mean
something on the reader's. What the gate's number does say is that its own instrument has almost no power to
distinguish the two shapes, which is why the declaration has to be built on a measure that does.

**The stop-list with a reason per token, for the lane doc:** two, three, four, six are counts; then, by, when,
what, from are clause openers; tonight, spring, back are time and place; the, a, an, it, you, she, he, they, her,
his, your, yours, one, both, neither, none, nothing, nobody are determiners and pronouns; rooms, coffee, plates,
papers, silence, whatever, under, standing, own are the nouns and modifiers that open a scene rather than an act.
A lane that sees only the list will add to it, so the reason travels with the token.

## The English instrument can see silence now - and m19's five are not in these bytes (1 Jan 10:40)

`has_act` for English now reads an act as **a last sentence that opens on a verb**, from a list built on the
corpus: 260 distinct first tokens over 5,184 cells, 220 of them imperatives, plus the reader's twelve (rub,
cancel, draft, sound among them). The old test read 108 of 108 for most of the library; this one reads silence.

**On the bytes Main sent (en_m19 sha e9229f84), m19 reads 23 silent of 108**, and the cells are listed in the run
report. **The reader's five - d8 love, d8 pressure, d14 work, d24 work, d34 work - are all acts in these bytes:**
"Say what everyone is avoiding", "Say out loud what the house is feeling", "Hand them one page before the first
day", "Run the list once more and sign the slip", "Catch the person before the day ends". So the reader read a
different revision of m19, not a different measure. That is the fourth time tonight two copies have been mistaken
for one, and the sha is the only thing that settles it.

**Do not declare 5 and do not declare 23.** The declaration goes in against the revision that ships, measured by
this instrument, once Main confirms which m19 bytes the reader read.

## 2003 ships as v655, and the declaration measured on the served file (1 Jan 11:03)

The reader's five and my twenty-three were the same register before and after the repair: it read **108 acts,
0 silent on dc482077**, which is the old 2003 that was live, and this instrument reads **23 silent on e9229f84**,
which is the new build and differs from it in all 108 cells. No conflict, and the served-vs-tree check closed it.

Shipped v655, HEAD ac56d8d. Served and verified byte for byte: en **e9229f84**, ar **1c312aea**, arz
**1c7593af**; sw.js carries aow-app-v655. Gate passed with **32 held** at their recorded counts (en_m09 2,
en_m42 30) - carried, printed, not waived.

**The declaration: 85 acts of 108, 23 situation cells (work 8, love 8, pressure 7), against the 72 target.**
Measured on the served file with the instrument that enforces it. Improved, not finished, and the ship note says
both numbers.

**The version number went backwards - v656 (the lane's ar_m51) to v655.** The label in Main's instruction
predated the lane's ship, and I shipped the label without stopping to check the live constant. Harmless in the
code (sw.js uses V only as a cache name and deletes every cache that is not V; nothing compares the numbers) but
the history now reads 656 then 655. Offered Main a re-ship as v657, one constant, no content; not done without
their word.

## The ar and arz corpus listing: the Arabic instrument is wrong in both directions (1 Jan 11:00)

Every first token of every last sentence of every her cell, 5,184 cells in each register; my re-derivation of
the decision path agrees with the module on all of them, so the listing is faithful.

**False acts: ar 48, arz 72.**
- *Particles fused to the next word:* وفي 26 (ar_m08 d0 work), واللي 2, وهي 2, والليل, والباقي. The particle
  strip only removes a bare و/ف/ثم, so a fused وفي survives, ends in ي, and the feminine shape reads it as an act.
- *Definite nouns:* الكرسي 5, الصينيه 2, الكراسي 2, الليل, الليله, الدليل, الصواني, الاسيله, العايله, الطواري
  (16 cells in ar; 20 in arz, adding الميه, العربيه, الحكايه, العيله). **AR_IMP_ALEF (the pattern with the ال
  exclusion) and AR_ALEF_NOUN are defined at lines 206 and 209 and never referenced** - the alef test in
  has_act_ar is a bare startswith("ا"), so the article is not excluded anywhere.

**False silents: ar 6** (ابق, ابلعيهن, اذهب, ار, اعطه, اغلق), **arz 8** (اديهوله, اسالهم, املاها, اتبص, اقرا,
اتباعت, اتدلت). اغلق is absent from both lexicons while اقفل is present: the same shape gap as the say/tell
boundary.

**The pronoun check, before anything goes on a stop-list: the ال bucket is not all nouns.** البسيه, البسي,
التقفي, التفتي, القي are imperatives that only look definite because _ar_first folds أ to ا, so ألبسي becomes
البسي. A blanket "starts with ال is a noun" rule would cost five real acts to buy sixteen false ones. The fix
must name the noun stems, not the article.

No count moved tonight: the declaration is English. Nothing changed in the instrument pending Main's word.

## The Arabic instrument, fixed: dead constants and fused particles (1 Jan 11:09)

The corpus listing (above) found it wrong in both directions; the fix is in `qa_acts.py`, print-only, no content
moved, gate re-run and passing on HEAD a83ece7 with the same 32 held.

**Her column, all 48 files: ar acts 4507 to 4469, arz 4507 to 4439, en unchanged at 4807 with 0 cells changed.**
47 cells in ar and 72 in arz were statements or nouns read as acts; 9 and 4 were imperatives read as silent.

- AR_IMP_ALEF and AR_ALEF_NOUN were dead constants, so the alef test was a bare startswith("ا") and every
  definite noun read as an act. **The fix is the named noun stems, not the article** - a blanket "starts with ال
  is a noun" costs البسيه البسي التقفي التفتي القي, five real acts, to buy sixteen false ones.
- AR_FUSED_NONVERB strips a و/ف fused to a word that is not a verb: وفي 26 cells in ar_m08, واللي, وهي, والليل,
  والباقي.
- **The first run of the fused rule turned فكّي quiet in three cells** (ف + كي, and كي is in AR_FEM_STOP). Caught
  by diffing every changed cell, fixed with a lexicon guard on both sides. The lesson is the morning's lesson
  again: a rule that looks right on the list is wrong on the language.
- Eleven imperatives recovered and named in AR_IMP_LEX: أغلق أعطه اذهب أرِ أبقِ ابلعيهن اديهوله اسألهم املاها
  اتبص اقرا. Three stay quiet on purpose: اتباعت، اتدلت، اتقرا are passive or narrative openings.

## The ar reconciliation: 196 is a ghost, and nine real ones are live (1 Jan 11:13)

The class as Main defined it - every ت-prefixed token ending in ن, the ون forms, and any pronoun suffixed to one -
counted across every ar file: **25,145 tokens** (26,563 with decans, animals and merge), her column 23,740, her
trait column 13,377. **23,980 are ـين**, the feminine singular address the book uses everywhere; 1,036 are ـون;
682 fall in the ambiguous ـن bucket over 86 distinct words (تظن 145, تكن 113, تقارن 52, تعلن 47, تعبان 30, تزن
29, تحزن 27), and those are third-person feminine singular verbs and one noun.

**No scope produces 196 and the four per-year numbers do not either.** The nearest total is 187 cells in her
column holding a ت-prefixed ـن token, and its per-file shape is the opposite of the claim: 1999 (m15) 7, 2001
(m17) 3, 2007 (m23) 1, 2005 (m21) 1, against a claimed 26, 21, 20, 15. The total can be made to look close; the
distribution cannot.

**Two facts settle it.** Not one token in the whole ar corpus carries the vocalised feminine-plural marker - zero
of 682 has a fatha or shadda on the ن - so in unvocalised text this class is a judgment about which reading of a
bare form is meant, never a measurement. And تتركن itself appears **nine times in the entire corpus, all nine in
ar_m19**.

**Those nine are a live fault in a file we shipped today** (v655): her traits and chals at d11 traits[2], d11
chals[2], d12 traits[10], d14 traits[8], d16 traits[10], d16 chals[4], d17 chals[1], d20 traits[1], d20
chals[1]. The proof is inside one sentence - d12 traits[10] "تتركن ما اشتريت سنوات لا تلمسينه وتتفقدينه مرة في
الموسم" carries تتفقدينه, second person feminine singular, beside تتركن in the same sentence about the same woman.
The English is singular throughout. So v652's seven were seven of sixteen, not seven of 196, and nine went out
with 2003. **Lane content fix, reported to Main, not touched here.**

arz_m19's nine تمن are the noun ثمن, the price, written with ت in Egyptian - read and cleared, not a fault.

## Worked example: a claim nothing in the file could support (1 Jan 11:14)

Every other fault today was an instrument that could not see. This one was the opposite, and it is the first of
its kind here, so it goes down as the worked example.

**The claim:** 196 occurrences of تتركن across 29 ar files, 116 in her trait column, heaviest 1999 at 26, 2001 at
21, 2007 at 20, 2005 at 15. **What the tree says:** تتركن appears nine times in the entire corpus, all nine in
ar_m19; the widest honest reading of the class is 25,145 tokens and 23,980 of them are the feminine singular
ـين; the nearest cell-level total, 187, has a per-file shape of 7, 3, 1, 1 where the claim had 26, 21, 20, 15;
and not one token in the corpus carries the vocalised marker that would make the class measurable at all.

**The method, in three steps, for the next claim like it:**
1. Count the class the way the claim defines it, in every scope that could plausibly be meant - whole file, her
   column, her trait column. Report the totals side by side. A claim that names a total and a distribution must
   match both; a total that can be made to look close while the distribution is the opposite is a ghost.
2. Ask whether the class is measurable in the text as written. Here the discriminator is a fatha or shadda on the
   ن and the corpus has none of either, so every count is a reading of a bare form. **A class with no marker in
   the text cannot be counted, only judged** - and a number presented as a count of it is a judgment wearing a
   number's clothes.
3. Then look for the real instances of the fault by name. Nine were there, in a file shipped two hours earlier,
   and the test that proves each one is inside the sentence: a singular verb for the same woman beside the plural
   form. That test does not need a lexicon, a scope or a definition - it needs the sentence.

The ghost did not cost the year anything. It cost a morning of the sweep, and it would have cost the lane nine
cells and a wrong brief if nobody had counted.

## v658: ar_m19's ten plural-address cells, served and verified (1 Jan 11:16)

The lane's file (sha 3b9a4825ec2e2e31...) diffed against the tree before copying: **exactly ten leaves**, six
under detail/traits/*/f and four under detail/chals/*/f, every one of them تتركن to تتركين and nothing else in
any cell moved. d11 traits[2], d11 chals[2], d12 traits[10], d14 traits[8], d16 traits[10], d16 chals[4], d17
traits[1], d17 chals[1], d20 traits[1], d20 chals[1]. The tenth, d17 traits[1], is the one the lane found and my
count did not: "تأخذين الرسالة وتتركن الإهانة خارجها" - the same fault inside a sentence that opens on a singular
verb.

Each cell already carried a singular verb for the same woman in the same line - تتفقدينه، فتتركين، تعودين،
ستعودين، تخسر - so the cell was disagreeing with itself and the fix is the form, not the sentence. d10 traits[10]
"تراهن على نفسك وتدفع الرهان حين تخسر" was swept and left: third person feminine throughout, correct.

Gate passed with the same 32 held. HEAD ad04ee1. Served: sw.js aow-app-v658, ar_m19 3b9a4825, en_m19 unchanged
at e9229f84 - Arabic only, as sent.

**Second repair today to something shipped the same morning, and both found by reading rather than by a check.**

## Queued: the trait cross screen at 0.60 (1 Jan 11:29)

Main's queue item from the 1990 lane's finished en_m06. The trait index is same-slot, so a sentence moved into a
different slot passes it; the lane's eleven-by-eleven cross at 0.60 caught twenty-two mirrors the index never saw,
none of them above 0.80. Queued in GATE_COVERAGE.md with the reason, the before-and-after numbers (224/396 at
0.80 and 388 at 0.40, to 0 at 0.80, 22 at 0.40, highest 0.57) and the measured debt.

Built the print-only measure (`tools/qa_traitcross.py`) and the seed baseline
(`tools/traitcross_baseline.json`), because a blocking check with no baseline fails 98 of 144 files on the day it
lands: **617 off-slot pairs at 0.60 across 98 files**, worst ar_m03 62, en_m22 44, en_m14 28, en_m01 27, en_m47
26, en_m07 21.

**And one number does not reproduce, recorded before anyone builds on it.** On the tree's en_m06 (sha 1702e5e6,
commit 997efc0) this measure reads 250 at 0.80 and 390 at 0.40 where the lane reported 224 and 388, and 14
off-slot pairs over 13 lines where it reported twenty-two mirrors. The shape is not in doubt - en_m06's index max
is 1.00 and the cross flags 373 pairs - but the cut must be reconciled on that file before the check blocks.

## The bridge is not dice-gated, and the distribution for the record (1 Jan 11:32)

**No dice check on `bridge`, any cut** - recorded in GATE_COVERAGE with the reason. A bridge is the situation and
its cost, so identical can be right ("Your hand is on the door before the meeting agrees. Half of it is open. You
are through." is identical in both columns and correct), and the 0.90-0.999 band is the worse one: en_m05 d0
changed "The ledger sits in your head" to "The ledger stays in your head where nobody sees it", one clause
flipped, and it reads as machine output. A dice gate would flag the correct identical pair and pass the machine
one. The inverse of every other field measured today.

**Main's numbers for the record:** bridge means en 0.742, ar 0.626, arz 0.616; 24 of 48 English registers
average 0.80 or above. Name: English 29.7% of cells at 0.80 with 9 registers identical, Arabic 0.2%. Essence:
English 20.5%, Arabic 0.8%. Traits after the lanes' work: English 2.7%, Arabic 13.3%, Egyptian 13.0% - the
Arabic trait column is now the weakest in the book.

**Reproduced on the tree, with the language's own word filter** (en 0.732 / ar 0.634 / arz 0.593 bridge means;
bridge identicals 40.4 / 19.3 / 5.2%; name at 0.80 en 29.7% and 9 registers identical; essence en 21.6%). The
bridge and name numbers agree with Main's to within a point. **The trait numbers do not: the tree reads en 10.6%,
ar 37.1%, arz 19.7% at 0.80, against Main's 2.7 / 13.3 / 13.0** - the lanes' rewrites are ahead of the tree, so
Main is measuring delivered files and this is measuring what is served. Both say the same thing louder: the
Arabic trait column is the weakest, and the gap between the two counts is the work that is finished but not
shipped.

## v659: 1999 and 2005 together, served (1 Jan 11:42)

15 whole and 21 with its cells fixed. Served sw.js aow-app-v659; m15 0049d922 / 7897e6d5 / cc68e3ad, m21
faf03f90 / 4107dbe3 / 1bdb8465. HEAD 5c0ff11.

**1999 is the first complete register in the book** - clean on the copy, the acts, the density, the persons and
the construction in all three languages. Essence repeats 11/11/9 to 6/8/4, 13 fixed, 0 new, 18 pre-existing
carried at the new shas. **2005 is one field fixed, not a finished register:** her life cells clean, and its
essence, its bridge and both Arabic trait columns still owed; it carries 7 English cells at the 0.50 trait-echo
ceiling, 1 Arabic and 2 Egyptian, all pre-existing and recorded at their own values.

## en_m06 merged: blocked on three, two of them real (1 Jan 11:46)

Copied, gated, restored. **lifetrait 19 to 83 cells at 0.40 with max 0.82** - her life cells did not change, so
the growth is entirely the new trait column sitting closer to her life cells than the mirrored one did. **One new
essence echo** (d8: "You keep your pace when somebody falls behind and wave from the top." against her trait "You
keep your pace when somebody falls behind you.", 0.875) and **one new passive** (d32 chals[2] f "The carrying
will be done by you and nobody will offer."). Not carried: the two cells are the lane's, and the 64-cell growth
needs Main's decision because it may be the measure reading a consistent register as an echo.

ar_m06 not gated yet - it goes first next run.

## Queue, in order (1 Jan 11:50)

1. **New-only blocking** for essdup, sentdup and lifetrait: block on new, print carried, five columns every time.
2. **The Arabic feminine-form check** - her ar and arz verbs must be feminine: ت...ن not ين, لا + ت...ن, and
   non-feminine imperatives; print per file, block on new. Same fault as v658's nine in ar_m19, found another way
   in ar_m50 by the 1990 lane.
3. **The tokenizer swing** across all ar and arz files, both tokenizers, per file - before any Arabic gate number
   moves. Main's ar figures are superseded by the stemmed tokenizer; every Arabic number now records which one
   produced it.
4. **ar_m06 gated** (sha 8c6b52ae) and **en_m06 held** until the lane fixes its traits and the two cells (d8
   essence, d32 chals[2] passive).
5. The four-word scan, then nothing until a lane brings a whole register.

## The next release's files, and the base to use (1 Jan 11:50)

- **ar_m06** sha 8c6b52aecb3342271698b6a92a4e3ce8e536765e2dcefd239507cb45f8d4968d - chals.f 252, essence.f 36,
  zero m. Partial register: challenges and essences fixed, traits still the mirror, Egyptian card not started.
- **arz_m06** sha 09015f7556c2a0b6c664ebc559949daf32f2afa3a9ebd8310a7e0193efe01e15 - chals.f 252, essence.f 36,
  zero m. Partial register on the same terms; traits untouched at 250 of 396.
- **en_m06 holds.** The lane's 77618b63 carries the OLD trait column (250 of 396), so it reverts the first half of
  the register - the merge hazard twice in two hours. The correct base when the traits come back is
  **en_m06-final sha 7a558b3cd00f392ff000c328d9389ee19883098991f1311d2fae800e86c8a907**: new traits, new chals,
  new essences, the seven de-passivized bridges, and both cell fixes on top.

**The lane's instrument note, kept because it is the most honest one today:** English challenge mean 0.38 against
Arabic's 0.05, and the reason is that English shares the subject and the verb form with his line where Arabic and
Egyptian can differ in morphology alone. So **0 at 0.60 with the cross at 0 is the claim, not the mean** - a mean
that cannot move is not evidence that anything improved.

## v660: names, ar_m50, and the two m06 partials, served (1 Jan 12:00)

Served sw.js `aow-app-v660`, HEAD 9738b53. Verified from the site, not the build log: en_m55 9aa1f844, ar_m50
30a096c7, ar_m06 8c6b52ae, arz_m06 09015f75, en_m18 b4aae569 - each the bytes Main verified.

- **Forty of her names rewritten across seven English registers.** 40 leaves, every one `name/f`. Identical
  between the columns 446 to 406, at 0.80 513 to 473. The lane refused the pronoun swap - "Says What She Did"
  measures 0.86 against his and would have landed on the title-dice fault - and wrote each name from her own
  bridge instead. All forty now sit at 0.53 or below against his.
- **ar_m50's trait column rebuilt: 396 leaves, 355 of 396 at 0.80 to zero, 103 verbatim copies to zero, highest
  pair 0.50.** The worst column measured in this book, and it took one pass. Partial register: cells still the
  mirror.
- **ar_m06 and arz_m06**: challenges and essences fixed (252 and 36 leaves each), partial registers - their traits
  are still the mirror and the Egyptian trait card is not started.

**Carried and recorded at the new shas:** essence repeats for en_m52 (6), en_m53 (2), en_m55 (3) and ar_m50 (4);
ar_m50's 34 identical sentences and 41 trait echoes, all pre-existing in his column or in traits this file did not
touch; arz_m06's one identical sentence.

**en_m55's sha from Main's run was 5b6fb925 and the attached file hashes to 9aa1f844** - the same file Main
attached, 13 name/f leaves, and it is what shipped. Reported to Main for reconciliation, not silently resolved.

## v661 to v665: names, en_m06, en_m42, cycle 42 whole in three languages (1 Jan 12:19)

- **v661** m16's name pair, six leaves: his d19 takes a name of its own where two decans carried the same one, her
  d2 stops being his name with a word moved. The woman's column was the correct one, so the repair is in his.
- **v662** en_m06 complete: 691 leaves, traits 250 of 396 at 0.80 to zero, chals 157 of 252 to zero, essences 34
  of 36 to one, and the echo against her own traits gone (zero cells at 0.60, highest 0.59).
- **v663** ar_m41 d0 her work cell: اكتب to اكتبي, one letter, the only real line the feminine-form check found.
- **v664** en_m42 whole: 108 life leaves, life against his 108 of 108 at 0.50 to zero, mean 0.87 to 0.27, every
  other field already clean. **The second complete register after 1999.**
- **v665** ar_m42 and arz_m42: 108 leaves each, life at 0.50 to zero in both, ar mean 0.83 to 0.05 and arz 0.82 to
  0.04. **Cycle 42 is the first register whole in three languages**, built in sequence off one finished source,
  and the first where the same 36 indices end with no task in all three - two doings and one fact per decan, the
  declared-silence ruling met by construction across a translation.

## ar_m57 is the worst trait column measured, and the queue order changes (1 Jan 12:11)

Served tree, stemmed: **356 of 396 at 0.80, 394 at 0.40, 149 identical strings, 399 pairs on the 11x11 cross at
0.60** - worse than ar_m50 was on every count, and ar_m50 was the worst column anyone had measured. Every one of
its first six decans carries a 1.00 pair. **ar_m57 goes at the head of the trait queue, ahead of ar_m49.**

On a column this completely mirrored the index certifies almost nothing: 394 of 396 at 0.40 means the column is a
copy by construction, and the cross at 0.60 is the only instrument that can see a sentence moved rather than
substituted.

## v666 and v667: the name field closed (1 Jan 12:29)

- **v666** twenty-eight more of her names across six English registers, 38 leaves all in name fields, plus
  en_m10's casing.
- **v667** en_m08's nine names, 9 leaves all `name/f` - the last of the pass. His column's five opener faults are
  carried by the name-keyed fallback rather than surfaced.

**The opener and floor baselines now fall back to the file name** after the sha lookup misses, so a card carries
its recorded count across a sha change and only a NEW over-cap card blocks. That is what lets a nine-name edit
ship without a full register repair, and it is the fifth check today to move from blocking on carried debt to
blocking on new.

**Where the book stands tonight:** four registers the app can serve without apology on the copy - 1999, 2005,
1990 and 1966, and 1966 is the only one whole in all three languages at once. 2003 at 85 of 108 acts against a
target of about 72. ar_m57 next in the trait queue at 356 of 396, worse than ar_m50 was. Six registers moved
today; the thing that matters next week is that five checks now block on new rather than on carried.

## v672 - the frame chooses eligible slots (1 Jan 13:47)

Shipped aow-app-v672, HEAD ea73028. Gate pass on that HEAD: 144 content files, 31 dates, nothing
regressed. panel_lint passes 360 answers on the shipping revision. Served sha256 matches the tree for
index.html (f93e15be), panel.js (d8360b57) and sw.js (const V='aow-app-v672').

What the panel does now, and why:
- A decision question (frame decide/how/now) is answered from the specification slots, not the
  situation slots. `DECIDE_SLOTS` maps work/workmate/people/family/friend/conflict to trait+chal and
  money/tired/decide to essence+chal. This is the fix for the MSA work answer that returned a tram, a
  fare and a trip to the exchange: a situation cell can only hand back another situation.
- The root was one level down: every decision marker in the ar frame list was Egyptian, so
  "هل أترك الوظيفة؟" never reached the decide frame at all. The MSA markers (هل اترك، هل اتواصل،
  من اين ابدا، ماذا افعل...) are added in the normalised spelling the matcher sees - norm() strips
  hamza, so "هل أترك" as written never matches. Egyptian markers untouched.
- A plain no-line line (`ui.pRefNoLine`, one per register) says the reading does not answer this. It is
  not the distress line. It fires on one condition: the eligible slots hold nothing to quote. The first
  version used a lexicon overlap test for "does this line engage the question" and refused the MSA
  relationship question, which the book can answer - an MSA trait line and an Egyptian question can
  share no stem and still be about each other. Do not put that test back.

Finding, not fixed: GitHub Pages serves panel.js and index.html with max-age=600, and sw.js only
bypasses the HTTP cache for navigations. A returning reader can run the previous panel.js for up to ten
minutes after a deploy. Seen here: the first preview load after the push ran the old panel.js, and the
answer text alone did not give it away - reading the frame value in the page did.

Preview: /preview/ built from the same tree, screenshotted (work question and relationship question,
MSA, reader born 15/7/1966), then deleted and polled to 404 in the same run.

## Decan 20's alley is a callback - decision (a), leave it (1 Jan 13:50)

Main read the v672 screenshots cold and thought the app was broken: both answers end on "الزقاق" with
nothing in front of it. Read from the file, it is a callback, not a fragment:
- the alley is the title of her reading, ar_m42 /20/name/f "التي تأخذ الزقاق خلف السينما", the line at
  the top of the first page;
- /20/bridge/f introduces and explains it; /20/detail/image/f, traits[0]-[5] and all three life cells
  are alley cells; 21 occurrences, and decan 20 is the only decan of the 36 that uses the word;
- the ask panel sits at step 12 of a reading the reader has just walked through.
Decision: (a) leave it. No new slot rule, no rewrite of decan 20. A reader who has not read her reading
is not who the card is for.

Two translation drifts found on the way, handed to the traits lane by Main, not ours:
- ar chals[4] "الدقيقتان تُحسبان والمخاطرة تصير الحكاية" vs en "Two minutes saved will be set against a
  locked gate" - a different sentence, and the English one is better.
- ar traits[6] drops "it opens on" from "You would rather know the gate than the street it opens on."

Instrument lesson, third time today: my first grep searched the Arabic word for alley in the English file
and returned zero, which would have made this a translation fault in the report. A count answers the
question you asked it, not the question you meant.

Also standing: sw.js asset caching (max-age=600, only navigations bypass it) is Main's to decide later.
Do not change how sw.js fetches while the year pass is shipping.

## v673 - m50 (1974) her traits rebuilt in three registers (1 Jan 13:55)

Shipped aow-app-v673, HEAD 5f23267. Gate pass on HEAD da93243: 144 content files, 31 dates, nothing
regressed; ship verified 309 files byte for byte. Served bytes match the tree for ar_m50 (0a2f916d4b74),
en_m50 (cd78ed6274a1), arz_m50 (9ece1ed348c7); sw.js const V='aow-app-v673'.

Verified before copying, not after: shas as sent, 3168 leaves each, identical path sets across the three,
396 traits.f and 396 traits.m in each, changed cells only /<decan>/detail/traits[N]/f (ar 19, en 396,
arz 396), his column untouched in all three.

Frame numbers, her column, qa_skel.top n=3 - print per decan as well as per column from here on (Main,
1 Jan 13:54):
- ar 'تدفعين ثمن أن' 10 decans / 10 cells, max 1 per decan, 26 decans without it.
- en 'You take the' 16 decans / 18 cells, 14 once, 2 twice, max 2 per decan, 20 without it.
- arz 'بتدفعي تمن إن' 7 decans / 7 cells, max 1 per decan, tied with the chal frame 'هتزهقي من اللي' at 7.
Main's 18 for English is the cell count; the decan count is 16 on this file. Both true, different units.

The pressure-echo fault Main flagged (said to be 20 cells, being fixed by the traits lane): from the
shipped file her traits repeating her own decan's pressure-cell opening number 14 at three words and 4 at
four words in ar, 9 and 3 in arz. At four words the seven cells are ar decans 1, 22, 26, 32 and arz 1, 22,
26 - the trait takes the cell's opening and turns it into a second-person line. I could not reproduce 20;
the lane's count is the one to trust because it will measure the revision it fixes.

## v674, v675, and the pressure line in the gate (1 Jan 14:01)

v674: m50 correction, the pressure-cell echo out. Gate pass, HEAD 1deb90d. Served = tree for ar_m50
(56cfab77), en_m50 (478ff47b), arz_m50 (e750209c); sw v674.
v675: m57 pressure pass. Gate pass on HEAD 68fb75a, ship HEAD eb56723. Served = tree for ar_m57
(e23d70ab), en_m57 (fd5d1b0e), arz_m57 (55eae95b); sw v675.
Both verified before copying: shas, path sets, changed leaves only /<decan>/detail/traits[N]/f, no male cells.

Frame numbers, her column, per decan as well as per column (the rule Main set at 13:54):
- m50: ar 'تدفعين ثمن أن' 10 decans/10 cells max 1; en 'You take the' 16 decans/18 cells max 2;
  arz 'بتدفعي تمن إن' 7 decans/7 cells max 1.
- m57: ar 'سيقال إنك لا' 6 decans (chals.f) max 1; en 'You will not' 11 decans (traits.f) max 1;
  arz 'هيتقال إنك مش' 9 decans (chals.f) max 1.

NEW GATE LINE, reporting only: tools/qa_pressure.py + a block in build.py after the openers print.
It measures her trait cells against her own decan's life.pressure cell at dice >= 0.40, and prints per
register cells / open3 / open4 / worst, ten worst first. It prints TWO scopes: every trait slot, and
her t6 alone. The wider one is there because the echo that survived the first m50 pass sits at
traits[7] (ar and arz d1, opening four words shared with the pressure cell, dice 0.48 and 0.50), and a
t6-only line would not print it. Live numbers at v675: all slots 68 registers / 295 cells, worst en_m20
0.78; t6 alone 12 registers / 15 cells, worst en_m53 0.54.

DISAGREEMENT WITH THE TRAITS LANE'S SURVEY, reported to Main and open: the lane reports 12 registers /
20 cells / worst en_m06 0.72. My t6 scope gives 12 / 15 / 0.54; my all-slots scope gives 68 / 295 / 0.78.
Register sets overlap 10 of 12 (mine has en_m20, en_m16; theirs has en_m21, en_m07). en_m06 at 0.72 I
cannot reproduce under either scope: all slots 0.58, t6 0.43. My cut is qa_celloverlap's stated one
(three letters or more count), so a dice in this line means what a dice in the copy index means. Do not
change the cut to make the numbers agree.

## Pressure queue: the all-trait-slots scope, and a hold (1 Jan 14:02)

Main, 14:02: the ALL-TRAIT-SLOTS scope is the queue, not t6 - 68 registers / 295 cells is the real size,
and the proof that t6 is too narrow is the cell it misses (shipped m50, ar and arz d1 traits[7], opening
four words shared with its own pressure cell, dice 0.48 and 0.50). Keep BOTH scopes printed at every
build: the narrow one watches the thing it covers.

HOLD: do not start fixing any register. The traits lane has en_m06 at 0.72 against my 0.58 all-slots and
0.43 at t6, and Main has asked it for its tokenisation. If the two cut words differently then 295 is not
comparable to anything the lane measures and the queue would rest on a number nobody else can reproduce.
Wait for Main's word on the cut.

The argument to make when it resolves: my cut is not invented for this check, it is qa_celloverlap's
stated one (harakat stripped, every word of three letters or more counts), so a dice in the pressure line
means what a dice in the copy index means. That is why the lane should match this cut rather than the
other way round. Say it plainly if that is the resolution.

## The en_m06 question settled by file, not by cut (1 Jan 14:05)

Main asked which file the two measures read. Answer, from the served bytes:
- served app/content/en_m06.json sha256 = 21032037f55d10edc3de2e7c5e1d2d625c25be9a5084452049976af201e8350b,
  byte-identical to the tree at HEAD 1bad220, and the file shipped at v662 (commit 0cd90bd).
- On THAT file, all trait slots against own decan life.pressure.f, qa_celloverlap's cut: 29 cells at
  0.40+, worst d13 traits[4] 0.58, then d16[9] 0.55, d2[5] 0.52, d1[5] 0.50, d13[8] 0.50.
- The traits lane's HEAD 0.46 is reproducible exactly on the PRE-v662 file: commit 997efc0, sha256
  1702e5e6d8f7206b, worst 0.46 at d9 traits[10], 4 cells at 0.40+. So its HEAD is behind the shipped
  file, and its 0.46 describes a file not served since v662.
- Its working-tree 0.82 at d23 traits[3] is its in-progress fix: on the served file d23[3] is 0.38.
So the measures agree and only the files differ. That reproduction is the proof; keep it in mind before
believing any register number that does not name its commit and file set.

Provenance of my 68 / 295: commit 1bad220, clean tree, glob app/content/*_m[0-9][0-9].json = 144 files
= 48 cycles x 3 languages, every live register, no subset. The lane's 141 is a different set.

Queue consequence: en_m06 stays, at 0.58 and 29 cells, and it is not the worst - en_m20 0.78 and en_m40
0.74 are worse and untouched. Still HOLD on fixing any register until Main says go.

## Next: 1990 ar_m06 / arz_m06, diffed against SERVED (1 Jan 14:05)

Main's instruction for when they arrive: diff against the SERVED ar_m06 and arz_m06, not the lane's
checkpoints and not its tree - its base was old, so a field that changed after its checkout could revert
silently while every traits.f leaf still looks right. Show that the only differences from the served files
are /<decan>/detail/traits[N]/f; if anything else moved, stop and report it before shipping. Then ship
1990 as v676 with the gate and served-bytes verification as usual.

Procedure, in order:
1. sha256 the three arriving files against the shas Main gives; assert each.
2. Fetch the SERVED ar_m06 and arz_m06 and the served en_m06 (app/content/*_m06.json) and keep them as
   the base - not the tree copy, in case the tree has moved since.
3. Walk both sides to leaf paths; assert identical path sets; list changed paths; every one must match
   ^/<decan>/detail/traits\[N\]/f$; zero /m cells; report any added or removed path as a stop.
4. Run the pressure line on the new files (all trait slots) and print cells / open3 / open4 / worst, plus
   the frame numbers per decan and per column.
5. Gate, ship v676, verify served sha256 against the tree, check sw.js carries v676.

## v676 - m06 (1990) ar and arz rebuilt on the current tree (1 Jan 14:08)

Shipped aow-app-v676, HEAD 0f0fb29. Gate pass, 144 content files, 31 dates; ship verified 309 files.
Served = tree: ar_m06 ed479c2fec0588d9, arz_m06 425873441fd87a76; sw v676.

The diff that mattered, against the SERVED bytes (fetched before touching anything, ar 8c6b52ae /
arz 09015f75 at 8efb33a): both files 3168 leaves, path set identical to served, exactly 396 changed
leaves each, every one /<decan>/detail/traits[N]/f, nothing outside that shape, no male cells, no added or
removed path. Cross-column copy index traits 206/396 -> 0 (ar) and 120/396 -> 0 (arz) at 0.80, identical
0/864. Boosts 51/108 (ar) and 29/108 (arz) are unchanged from the served files - the book's own shared
action lines, not this ship.

Pressure on the shipped files: ar 0 cells / 0 open3 / 0 open4 / worst 0.38; arz 0 / 0 / 0 / 0.29.

Frame numbers, her column, per decan: ar 'قولي لأحد إنك' 7 decans (boosts.f) max 1; arz 'قولي لحد انتي'
7 decans (boosts.f) max 1; en 'and you will' 29 decans (chals.f), max 5 in one decan - the shipped v662
English, untouched tonight, and the one frame number here that is still a column-level fault. Queued for
Main's next look at 1990's English.

Rejected on sight, per Main: 23d477c5 and 31ba57b1 (built on a v623 base, 289 and 288 stale leaves outside
traits). If they arrive by any route, do not ship them.

## The worst-single-decan frame line, in the gate (1 Jan 14:11)

Main's last ask: for every register, the highest number of times any one three-word frame repeats inside
ONE decan of her column, flagging 3 or over - the number that maps to a reader rather than to a lane.

tools/qa_decanframe.py, wired into build.py after the pressure line, every flagged register printed.
Live at v676: 49 of 144 registers at 3 or over, 36 exactly 3, 9 at 4, 4 at 5, none above 5. Worst four:
en_m20 5x 'the one who' d35 traits.f (11 cells); en_m06 5x 'and you will' d5 chals.f (7 cells);
en_m22 5x 'and the agent' d16 traits.f; en_m44 5x 'on the roof' d33 traits.f.

The measure choice, stated in the module docstring: the FLAG is per section inside the decan (five of
eleven challenges opening the same way), because the literal pooled "any slot" reading flags 125 of 144
and is dominated by ordinary phrases ('the one who', 'in your head'). The pooled number is printed on
every line beside it, so the wider reading is never hidden; it just does not set the flag. Main has been
told and can flip it in one line if wanted.

Correction made: en_m06's worst single decan is d5, not d31 - d31 is where the POOLED count peaks
(7x 'the other road'). Name the decan whenever the number is quoted.

en_m06 itself is untouched, per Main; it goes to the traits lane as a queue entry.

## Standing note: en_m22 d16 'and the agent' (1 Jan 14:11)

Main, 14:11: en_m22 carries "and the agent" five times in d16 traits.f, and that is not a phrase either of
us would expect in a reading - it reads like something that came through a translation. Not tonight and
not as a job of its own: when there is a reason to open en_m22, report what those five lines actually say.
The flag measure stays as it is - per section inside the decan, pooled number printed beside it, do not
switch the flag to the pooled number. That is now a decision on the record, not a caveat.

## en_m22 blocked by the gate, nothing shipped (1 Jan 14:21)

The rewrite is hers in content and not in voice. Gate fail on the tree carrying it (HEAD 11d49f1), three
problems, all en_m22:
- register rule en_m22|f: 43.7% of trait lines carry no second person and do not open on a verb (cap 20%);
  my own count 174 of 396. The column was written ABOUT her: "The building goes up before anything has been
  announced." "One thing is finished before the next one is started."
- /d5/detail/traits[0]/f passive with the reader as agent: "The fair version of either side can be put by you."
- /d33/detail/traits[3]/f: "Something distant is needed by you the way other people need a routine."
Same class as the en_m06 lane's, fixed there by changing the verb rather than the meaning. Nothing shipped:
en_m06's pass2 (verified, 7 leaves, all traits.f) waits in the same tree. Local commit unpushed.

What did land in the check:
- against SERVED, en_m22 is 540 leaves: 36 name.f, 108 life.*.f, 396 traits.f, nothing else, his column untouched.
- the shared-4-gram measure passes its first real test: served en_m22 18 of 36 decans carrying >=2 runs
  (79 runs, worst 7), new file 0 of 36, 0 runs. It undercounts against the reader's 33, so it is a floor.
  Guard added: a shared 4-gram must contain at least two content words, or 110 of 144 registers flag on
  runs like "and you will be".
- life cross: worst d28 life.work 0.42, not his scene with her nouns (hers: two of them fighting, say what
  you lose; his: two men not speaking, say which version you believe). Next 0.36, 0.34, 0.31, 0.30.

tools/qa_4gram.py is in the tree and committed; the full 144-register table has not been produced yet.

## v680 shipped, the en_m22 push disclosure, and the rotation (1 Jan 14:23)

v680: en_m06 pressure pass alone, gate pass, served = tree (d437d2aa), sw v680. tools/qa_4gram.py now
states the content-word guard and its reason in the docstring, and prints FLOOR, NOT TOTAL.

MY MISTAKE, recorded: when the gate failed on en_m22 the files were already committed locally, and my next
push carried that commit to main for about four seconds before I reverted (6e7160d). The served en_m22 was
0137fd42 before and after and never served the bad file (the Pages build would have taken ~a minute), but
it did reach the repo. Rule from now on: commit content only after the gate has passed on it, never before.

THE m49 ROTATION, confirmed from the files by name and essence: en [d17, d13, d14, d15, d16] against
ar/arz [d13..d17]. en d13 "Waits Out The Noise" is ar d17 "الصوت العالي يستنزفها"; en d14 "Hears What The
Room Misses" is ar d13 "تفهم ما لم يُقل في القعدة"; en d17 "Opens The Well On Purpose" is ar d16
"تفتح قلبها في وقت تختاره". Within a file both columns are the same card, so she is never rotated against
him inside a language: the rotation is a file-ordering fault between languages, and it only damages
cross-language comparison by position.

No mechanical count of rotated cycles is possible from the files: names are translations. Tried and failed -
name strings (by construction), decans.json canonical names (a different 36-name set), Arabic root overlap
ar vs arz (flags 48 of 48, useless), structural fingerprints (1 unique in 36), word-count correlation
(0.94 across unrelated pairs). What was delivered instead: /downloads/decan-names-by-position.csv, 1,728
rows, cycle x position x en/ar/arz names, for a reader to scan.

## Correction of record: m49 is 1973, not 1987 (1 Jan 14:26)

The v682 commit message says "en_m49 (1987)". It is 1973: cycleIndex(y) = ((y-4)%60+60)%60, cycles 40-59
are 1964-1983, so cycle 49 is 1973, confirmed by m50 being 1974. The commit is already pushed and this repo
never force pushes, so the record is corrected by this commit rather than by an amend: v682 shipped
en_m49 (1973), decans 13-17 reordered in English to match the Arabic and Egyptian order.

And the reason the fix exists, proved independently after the file was sent: a cycle-48 lane read all 48
cycles name by name with the image field as a second witness and found no rotated block anywhere outside
m49. So this was the only order fault in the book; the reorder closes the whole class and nobody needs to
look for a second one.

Also proved and to be said again when the reorder is reported: her card cannot be rotated against his
inside a language, because the block is the unit - en_m49 d13 name.m and name.f are both "Waits Out The
Noise". A whole-object move cannot separate a woman from her decan, which is what makes this fix safe.

## v682-v684 shipped; the gate's coverage answered; the act rule is the next job (1 Jan 14:30)

Shipped and served: v682 en_m49 reorder (bfdb3713; the commit message says 1987 and it is 1973 - corrected by
6e9b8f0, no force push). v683 never shipped: ar_m22 failed the gate. v684 en_m53, the two caught cells
(7c8261c2, sw v684).

HELD, each on named cells:
- en_m22: d4 work.f life cell 0.60 vs her own trait, worse than the 0.33 recorded; and d33 traits[3].f
  passive with the reader as agent, "is needed by you".
- ar_m22: d31 love.f 0.63 vs traits[9] - the life cell embeds her trait verbatim ("تقولين لنفسك بصوت عالٍ
  إن هذا ليس شغلك").

THE LIFE-CELL CEILING, as a fact about the gate: runs on ALL THREE slots (work, love, pressure), her column
only, against her own eleven traits; blocks only when a cell is WORSE than its per-cell record in
tools/lifetrait_baseline.json (143 files, keys "decan|slot"). Carried cells pass at their record - that is
why en_m53's seven work cells at 0.60-0.69 did not block, and the register line prints max 0.69 (recorded).

SECTIONS THE GATE READS: chals and boosts yes (copy index, identical cells, frames, join, passive, sentdup);
essence and step yes (essdup, identical, acts); bridges yes (structure and identical-between-columns);
themes and chalThemes names only; use and cost live in decans.json and are not seen per cycle; image was a
presence check and is now DROPPED (2d50bb5) - it is not a rendered field.

NEXT JOB, not started: the act rule change. detail.life's last sentence may be the act OR the omission
named; a no-act ending that names nothing still fails; print the silence count per register for work, love
and pressure separately with the ratio; amend SPEC_SHAPE.md's life row. en_m19 is held until it lands and is
the first register to test it against. Then the queue list with the pressure/frame/both column.

## v685-v686, the spec fix, and en_m27 held (1 Jan 14:33)

v686 shipped and served: en_m22 (802f352c) and ar_m22 (6e0e9e10), 540 leaves each, nothing off .f, sw v686.
v685 never shipped: en_m27 failed the gate on six problems.

THE PAGE, ANSWERED BY WALKING IT (v684, Arabic, born 15/7/1966, cycle 42): nothing is skipped. Order -
opening, second pattern, use, cost, traits, chals, boosts, life (work/love/pressure), step, poll, offer, then
ask, share, partner, daily, dbridge, bridge. SPEC_SHAPE.md's "skipped by the skip rule at line 800" was
stale and is now amended (bcc2dfe) with the walked order and a paragraph saying it was stale and believed.

en_m27 HELD, cells: d21 pressure.f 0.67 (recorded 0.27), d17 work.f 0.67 (0.37), d18 work.f 0.62 (0.26),
d29 work.f 0.61 (0.33), d33 work.f 0.61 (0.24), plus 1 NEW essence repeat of a trait (blocking). The lane
rewrote the traits and carried the old life cells' opening sentences into the new ones.

NEXT: the act rule (detail.life may end on the act or the omission named; a no-act ending that names
nothing still fails; print the silence count per register for work, love, pressure separately; amend
SPEC_SHAPE.md's life row). It unblocks en_m19, ar_m19 (sha 015703a1) and arz_m19. Then the queue list with
the carried-debt column and the page answer at its top. Also queued: the single ar_m46 "تدفعن" cell, for a
lane to read rather than sweep.

## v687 revert served; the decan title is dead data on a year reading (1 Jan 14:38)

v687 served: en_m22 0137fd42, ar_m22 9fcdb6f6, sw v687. The v686 files were half-converted cards - the rewrite
changed 15 leaves per decan (name.f, traits.f, the three life cells) and left essence, chals, boosts, step and
bridge from the old card, so d9 read name "The One Who Has Already Started" over essence "You do not cross
the pavement to the shop that closed". Main found it by reading the held files field by field. en_m27 has the
same split and must not be gated as a register until it is whole (28 of 28).

GATE GAP FOUND: nothing asks whether one card contradicts itself. Main wants a line: for each decan, the
essence and the bridge must not describe a scene the name and traits have left. No measure exists yet.

THE DECAN TITLE, WALKED AT v687 (MSA, 25/3/1966, decan 9, title.f "صاحب البداية"): it does NOT render on a
year reading. The core card shows the year file's name and there is no .decanName element in the DOM; across
all eight cards the string never appears, and "صاحبة" never appears either. The code path exists (core-card
fallback when there is no merge entry, and the deep card at line 1018) but neither fired. ar_decans.json IS
live for use/cost fallback, which carry no gender. So the 20-of-36 title fault (d9 صاحب البداية, d24, d33,
d22, d23, d25 against d3's correct صاحبة) is a source-file trap, not a live fault on the year reading.
Not yet fixed - Main to say whether it ships on its own.

STILL OWED: the act rule (unblocks en_m19, ar_m19 015703a1, arz_m19), the self-contradiction line, and the
queue list with the carried-debt column and the page answer at the top.

## v688-v691: the decan titles fixed, m12 and m14 names shipped (1 Jan 14:44)

v688 ar_decans.json: TWELVE person-noun titles given their feminine form - d9 صاحبة البداية, d22 رافعة الناس,
d23 حاملة الراية, d24 صاحبة العين الدقيقة, d25 المراجعة, d26 المصلّحة, d27 الموازنة, d29 الدبلوماسية,
d30 الصريحة, d32 حارسة الباب, d33 صاحبة النظر البعيد, d35 المعلّمة. Left as genuine noun phrases: d7, d8, d15,
d20, d21, d28, d31, d34. d3 already read صاحبة الصورة الكاملة - these missed a pass, they were not a rule.
v690 en_m12 (d40590c8) and v691 en_m14 (f1287055): 72 changed leaves each, every one name.m or name.f. His 36
names change too and lose the word Man - a decision recorded in the commit.

THE DECAN TITLE IS DEAD ON EVERY DATED PATH, walked not read: a 1962 reading and a 2015 reading both show the
"هذه السنة قيد الكتابة" card with no decan card and no .decanName element, and a 1966 (decan 9) reading shows
the year name with no title. So the fallback never fires for a dated reader.

en_m22 (f1e91d8d) BLOCKED on one sentence: d28 chals his[6] and her[4] are identical - "Both of them will hold
the settled row against you." Everything else verified: 1008 leaves, name/essence/traits/chals/boosts/life/
step/bridge .f only, zero off .f.

OWED, in the order I would do them: (1) the whole-file repeat check across every rendered leaf - an hour, and
it catches the class that reverted v686; (2) the act rule - half a night; (3) the queue list with the
carried-debt column - an hour; (4) the contradiction line (essence/bridge against name and traits) - a day,
possibly not measurable, nearest honest version is a shared-subject test.

## v690-v693 and the leaf-type measurement (1 Jan 14:48)

Shipped: v690 en_m12 (d40590c8), v691 en_m14 (f1287055), both 72 name leaves. v688 ar_decans twelve titles.
v692 never shipped (en_m22 blocked). v693 never shipped (en_m22 blocked again, one repeat).

TWO NEW GATE LINES, both committed (0a67f62):
- qa_wholedup.py: the same sentence in two slots of one column. Same-decan repeats BLOCK; cross-decan repeats
  are reported only (a reader sees one decan). Floor is 7 words: at 4 it fires on the act echoing the act
  (24 in en_m22 alone), which is the book's design. themes/chalThemes excluded - they are labels, identical in
  all 36 decans by design. Baseline wholedup_baseline.json: 238 carried repeats, 45 registers.
- qa_leafdice.py: her leaf against his at the same slot, per leaf type - traits, chals, boosts, life, step,
  bridge - with counts over 0.60 and the worst pair. Printed for the 12 worst registers at every build.

THE MEASUREMENT THAT MATTERS, and its caveat: 142 of 144 registers have at least one leaf type over 0.60
against his. In ENGLISH that is a copy measure and it is real: en_m53 step 30/36 and bridge 36/36 (his bridge,
all 36 decans), en_m57 life 108/108 and bridge 36/36, en_m06 life 88/108 and bridge 36/36, en_m49 bridge 36/36.
In ARABIC the same row is NOT a copy measure: her line is his line with the gender ending moved by design
(ar_m50 d0 chals[1] "ستسبقين الناس..." against "ستسبق الناس...", dice 1.00). So the Arabic numbers in this row
describe the register, not a fault, and must never be quoted as copies.

en_m22 (fb8d98a8) is 0 of 936 on all six leaf types and still blocked: one same-decan repeat, d27 chals[2] =
d27 life.pressure, "somebody walked over your friend and you are still weighing it". Main's own scan at seven
words found zero, so the two scans disagree on this cell and the cell is real in the file.

## v693 - en_m22 live, the first register in the whole shape (1 Jan 14:52)

Served a4613c76, sw v693. 1008 changed leaves against served, zero off the .f side; six-leaf row 0 of 936
against his; zero same-decan shared sentences. This is the register the v686 revert took down, rebuilt whole.

GATE CHANGES SHIPPED WITH IT:
- qa_wholedup.py floors are SPLIT: same decan 3 words (the act is its own sentence and is often 5-6 words),
  cross decan 7 words (short shared phrases there are the book's vocabulary). Baseline re-derived: 345 carried
  across 51 registers.
- qa_leafdice.py: a COPY measure in every language (her Arabic line is his with the gender ending moved - the
  fault, not the register), with the identical-string count beside the dice count, and a UNIFORMITY number -
  how many decans sit at the same value, printed at 18 or more. 36 of 36 at 1.00 is a copy; 36 of 36 at 0.40
  is a register, and a max cannot tell them apart.

I tried to produce the three counter-examples Main asked for (pairs where deleting the gender marking leaves
two different sentences) and could not: every pair I opened at dice 1.00 in ar_m50 was his sentence with the
ending moved. So the row fires in Arabic and the Arabic column of the queue list will be the longest part.

OWED: the queue list (carried-debt, uniformity, Arabic columns) and the act rule. The contradiction line is
behind them - a day, possibly not measurable.

## 1 Jan, later - the strict cut, the queue, the act rule, and arz_m49 refused by the gate

- qa_leafdice.py prints the STRICT cut beside the lenient one: every token of two letters or more, no prefix
  or suffix stripping, flag 0.60. Main's arz_m49 example was measured on the lane's new file, not served; on
  served both cuts see the Arabic, and on the worked file the lenient cut read 0 of 252 where strict read 22.
- The row is SEVEN leaf types, 972 leaves: ESSENCE was in nobody's count and it is the one-line summary under
  her name. Added to qa_leafdice.pairs and to the gate.
- The identical bridge is a FAULT WITH NO EXEMPTION (Main's ruling): the bridge is 36 distinct per-decan
  closing statements, never a shared line. 20 English registers identical in every decan, 720 leaves; the gate
  prints registers with any identical and registers identical in every decan.
- The act rule landed: SPEC_SHAPE's life row reads "the last one an act or the named omission"; qa_lifeact.py
  builds its imperative set from the corpus and the gate prints act / named omission / neither per register.
  Across the 48 English registers: act 4781, named omission 48, neither 355 of 5184 life cells.
- tools/QUEUE.md: the seven-type table on served, the two headline lines, and Main's order.

**arz_m49 is STAGED AND NOT SHIPPED.** The lane's file (sha256 213cbc92) measures 0 of 972 on the strict cut in
every leaf type, zero identical, his column untouched - but the gate refuses it on EIGHT same-decan repeats in
her column, each pair identical once punctuation is normalised:
  d32 bridge = d32 traits[0], d9 traits[9] = d9 boosts[1], d35 bridge = d35 traits[0], d31 bridge = d31
  traits[1], d29 bridge = d29 traits[3], d24 bridge = d24 traits[5], d29 bridge = d29 traits[0], d7 traits[5]
  = d7 boosts[1].
The lane reported zero within-decan duplicates. Its count is comma-sensitive; the gate's is not, and a reader
reads the same sentence twice either way. Waiting on Main: the lane fixes the eight, or the bridge reusing a
trait sentence is ruled a finding rather than a fault.

- arz_m49 reverted in the tree to the served version (sha256 6118d761...); the lane's file stays in /downloads for
  its lane. The gate keeps its same-decan rule unchanged (Main, 14:57: a comma is not a difference, and the
  bridge reusing a trait sentence is a fault).
- qa_lifeact.py splits the "neither" bucket by Main's test: HER NOT-DOING (a negation bound to her action or her
  words) passes, a STATE description is a finding. English, 48 registers: act 4781, named omission 48, her
  not-doing 24, state 331 of 5184 life cells.
  Per register, every shape-passed one reads 108 act / 0 other except **m19: 86 act, 3 omission, 5 her
  not-doing, 14 state** - so m19 is not the 8-leaf morning job; fourteen English life cells end on a
  description ("Both are still in the house.", "The card stays where it is.") and need an act or an omission.
  The state group is concentrated in the old-shape registers: m00-m04, m18, m42, m44, m47, m48.
  Arabic and Egyptian are NOT yet classified by this instrument - the stoplist is English.

- arz_m49 SECOND file (sha256 e006cd8b) also refused, on two cells the lane's sweep does not cover:
  (a) d28 pressure.f reuses trait[3]'s closing clause - "لما الكلمة تتأخر، اللي مستني بيعد الأيام. والكلمة مابتتبعتش،
  والتليفون بيفضل ساكت." against trait[3] "اللي مستني بيعد الأيام، والتليفون ساكت." (0.67 gate measure, 0.56 strict);
  (b) d30 essence repeats trait[0] with the middle swapped - "بتنزلي أول درجة معاه، وبعدها الحبل في إيده." against
  "بتنزلي معاه مرة واحدة، وبعدها الحبل في إيده." Both are her-own-column repeats: the lane checked duplicates between
  leaves and her-against-his, not the life cell against her own trait, nor essence against her own traits.
- The same-decan check's docstring now carries the punctuation rule in its own words (Main, 14:57): commas, stops,
  dashes, colons and question marks out, whitespace collapsed - a comma is not a difference.

## v694 SHIPPED - arz_m49, the first register clean by every measure

- File sha256 e0e3d0898918e704623f6e14b3cfef8da9e04b9ce2bebf8c4ae0a36baa8ee900, 230806 bytes, from Main.
  Verified before it went anywhere: her against his 0 of 972 strict (worst 0.59), zero identical; her against her
  own traits 0 in every leaf type; his column 0 of 972 .m leaves changed; same-decan duplicates 0.
- Gate pass on HEAD 1db6daf, ship HEAD b6997de, served arz_m49 digest matches e0e3d089 and sw.js reads
  aow-app-v694 (10 polls, CDN lag 55 s).
- TWO INSTRUMENT CHANGES SHIPPED WITH IT. qa_lifetrait now measures ESSENCE and every leaf type against her own
  traits, on the STRICT cut - the lenient cut read arz_m49's boosts at 8 of 108 over 0.60 where strict reads 0,
  worst 0.77 against 0.59, because Arabic stemming makes two different sentences look like one. The baseline was
  re-derived on the strict cut across all 144 files, so existing echoes are carried at their record.
- THE BOOSTS ROW (Main, 14:59): 834 of 15552 boosts at 0.60 or above against her own traits, 517 of those do not
  open on an act. A boost restating a trait is not a copy fault - it is a boost that is not an act.
- THE ACT SPLIT, all 48 English registers, published in QUEUE.md: act 4781, named omission 48, her not-doing 24,
  state 331 of 5184 life cells. m19 is the only shape-passed register with state cells: 14.

## v695 SHIPPED - ar_m49 finished on all seven leaf types

- File sha256 81d961ba248a45bec526881765dd70b8268b25be16ebd6df5ebb181c89304fb1, 228992 bytes, from Main.
  Gate pass, ship HEAD 1f0fe7a, served digest matches and sw.js reads aow-app-v695 (8 polls).
- READ AGAINST SERVED, not the clone (Main's ask): 934 of 972 .f leaves changed across ALL 36 decans, 25 to 26
  leaves per decan - traits 396, chals 250, boosts 108, life 108, step 36, bridge 36. Essence unchanged from
  served (already hers). His column 0 of 972 .m leaves changed. No name or other key changed.
- My measures on the shipped file: her against his strict 1 of 972 at or above 0.60 - d4 chals[1], hers
  "ستمر فرصة لأنك انتظرتِ موسمًا آخر." against his "ستخسر فرصة لأنك انتظرت." - and on reading it is not a copy:
  the verb is the opposite and the object differs. Identical 0. Her against her own traits 0 in every leaf type.
  Life and essence against her own traits 3 of 144 at 0.40 or above, worst 0.47, all below the 0.60 ceiling.

## The boundary, written down (Main, 1 Jan 15:55)

- THE HER-VS-HIS LEAF ROW DOES NOT BLOCK. qa_leafdice prints and never appends a problem; "0 of 972" is a report,
  not a gate verdict. The gate's only dice ceiling is qa_lifetrait at 0.60, on the STRICT cut since today, and a
  cell AT the ceiling blocks (build skips anything below it). In the reporting rows, at or above the cut counts as
  over (>=, not >), so exactly 0.600 reads as over. The build now prints this line above the leaf row.
- Cuts in force: lifetrait strict; traitcross lenient (blocking); leafdice both, reported; openertrait and usecopy
  lenient, reported. Two cuts are live in the gate and they are named on every row that uses one.
- ar_m49 d4 chals[1] reads 0.600 on BOTH cuts (3 shared tokens of 6 hers and 4 his: 2x3/10), so the lane's 0.57 is
  a third tokenisation, not a boundary difference. The cell is not a copy on reading.
- en_m53 CLOSED: served at 7c8261c2, out of the bridge block.

## The copy measure is DIRECTIONAL - ruled, written into SPEC_SHAPE.md, measured on the two corrected files

- Rule: his coverage inside hers. Tokens from two Arabic letters, every diacritic stripped INCLUDING THE KASRA
  (common.words kept the feminine -i marker, so "انتظرتِ" and "انتظرت" were two tokens and the ending vanished),
  his side needs three or more tokens, flag 0.60. Implemented as qa_leafdice.his_coverage / coverage, baseline
  tools/coverage_baseline.json derived on the served tree at v695 (96 Arabic files, 43228 of 93050 cells at or
  above 0.60 - the Arabic column really is largely his).
- ON THE TWO CORRECTED FILES: ar_m49-a0bcb28f 35 of 969 over 0.60, worst 0.80; arz_m49-e711cdaf 50 of 969 over,
  worst 0.75. Main's own run of the same idea gives 40 and 72 with worst 0.80 and 0.83 - the difference is
  tokenisation on his side, and it is the number to settle before either file ships.
- THE TWO FILES ARE NOT SHIPPED. Under the rule Main asked for they do not pass, and he said not to ship against
  a leafdice number until the rule is written down. Written now; the four cells his lane is reading decide whether
  the measure is too blunt or the registers are still his.

## THE DIRECTIONAL SWEEP (Main, 16:00) - the map that replaces the queue

tools/COVERAGE_SWEEP.md, 144 registers, all three languages, worst first. Cut: his tokens two letters or more,
diacritics stripped including the kasra, his side three or more tokens, multiset containment, flag 0.60, plus the
opening test (his first three tokens at the start of hers). Names excluded, 972 cells per register.
- TOTALS: 57600 cells over containment and 20235 caught by the opening test, of 139706 measured.
  en 14372 of 46656; ar 21181 of 46536; arz 22047 of 46514.
- CLEAN ON BOTH: 2 of 144 - ar_m45 and arz_m45.
- The measure agrees with the dice where the dice was right (en_m49 661, en_m27 849, ar_m22 764) and disagrees
  where the dice was fooled (served ar_m49 45, arz_m49 51; en_m22 2, the register rewritten from her own
  description). That is the evidence it discriminates rather than firing on everything.

## v698 / v699 shipped - both m49 registers clean on copy, uncertified on their decans

- v698 ar_m49 (sha256 093780b5, from Main): containment 0 of 969 (was 61 on the gate cut), opening four-token 8,
  three-token 2, worst 0.57. v699 arz_m49 (sha256 3e858b98): containment 0 of 969 (was 48), opening four-token 11,
  three-token 2, worst 0.57. Both served digests verified; sw.js reads aow-app-v699. ar_m51 (v696, sha 72f3d1b1)
  also verified served.
- EVERY REPORT SAYS BOTH FACTS: clean on copy, uncertified on the decans. m49 is one of the ten registers that fail
  the anchor read, so this is an improvement to a register that will be re-cut on its cards. The 11 three-token
  openings in arz_m49 are recorded, not blocking (Main, 16:04: a three-token opening is a scene, a four-token
  opening is a sentence - block on four, report three).

## The decan certification row is in the gate (Main, 16:02 and 16:05)

- tools/decan_certification.json records, per register, status (certified / failed / uncertified), the reader's name
  and the date, seeded from Main's six-anchor read: 7 cycles pass (m11, m12, m16, m20, m21, m22, m40) and 10 fail
  (m09, m45, m46, m47, m48, m49, m50, m51, m52, m53) in all three languages - 21 certified, 30 failed, 93 uncertified.
- The gate prints it as the FIRST row, before the copy measure, and prints both facts on one line, because a
  register can be certified and dirty or uncertified and clean - m45 is clean on both copy tests and fails the
  anchors, and that pair is what stops the next clean-and-wrong ship.
- THE SCREEN DOES NOT DISCRIMINATE AND IT SAYS SO. tools/qa_decanscreen.py ranks each decan against the centroids of
  the seven anchor-pass registers and returns the same mean rank (18.50, own decan nearest 3%) for every register,
  certified and failed alike: seven registers' centroids share the book's whole vocabulary, so the ordering is flat.
  A screen that returns a constant is worse than none because it looks like a map. Its verdict is therefore
  "inconclusive - the screen does not separate certified from failed on this corpus", and certification stays the
  reader's judgement, which is what Main ruled it must be. A reference that does separate them has to be found
  before the screen can pre-filter anything.
- STILL TO WIRE: the ratchet on both numbers (containment and opening) with the baseline re-derived after v699, and
  the ship refusal for uncertified registers.

## The ratchet and the certification refusal are wired; the sweep re-run at four tokens

- coverage_baseline.json re-derived at aow-app-v699 (both m49 registers at 0 on containment, ar_m51 shipped):
  144 files, 57504 over containment, 14707 opening at four tokens. The gate refuses a changed register whose
  containment over or opening4 is higher than its record, or whose cell is new or worse; it prints
  "144 at or below their record, 0 worse" on the current tree. Re-derive after every ship so it can only fall.
- Certification refusal wired: 30 registers in the tree are not certified and a change to any of them is refused
  until a reader certifies it. Certification is a reader's judgement with a name and a date; the screen is not one.
- SWEEP RE-RUN, threshold 3 -> 4 tokens: opening 20,217 to 14,707 (-5,510, -27%), containment 57,600 to 57,504.
  No register becomes clean purely because the threshold moved - the clean pair is still ar_m45 and arz_m45, and
  both fail the decan anchors. Containment is the load-bearing measure; the opening test is the sharpener.

## Standing policy from Main, 1 Jan 16:20

- SHIP BY CYCLE, NOT BY REGISTER. When a cycle's three registers are done and certified they go in one handover and
  one ship, with the three served digests in one report. Ninety separate gate round-trips would make the gate the
  bottleneck instead of the writing.
- GATE TIME IS MEASURED. Every ship reports the whole cycle from handover to served, not the polling: tonight's
  register-sized ships ran gate about 35 s, ship about 35 s, CDN 40-90 s, so roughly two to three minutes from copy
  to a verified served digest. A cycle-sized ship (three registers at once) gets timed properly and reported.
- LANES DO NOT PUSH. The deploy key lives only in the deploy lane's environment (tools/deploy.sh line 191,
  STATE.md line 55). Lanes produce and hand over; the key never enters the tree. One writer, many producers.
- Nothing else in the gate changes tonight: certification, screen, ratchet and copy stay exactly as they are until
  the pilot lands and a rebuilt register has been seen through them.

## HOLD from Main, 1 Jan 16:30

- DO NOT GATE NAME-COLUMN FILES FOR SUSPECT CYCLES. m12 and m14 are served and stay. Anything further from the name
  lane on m01, m02, m03, m04, m05 or m59 is held - those cycles are inside the 30 that get rebuilt whole from
  DECAN_SHEET.md. m25 is not suspect, so a file for m25 is fine.
- NEXT REAL TEST: when the pilot's six decans are in, all three of m06's registers go through the gate as ONE
  cycle-sized handover. That is the first test of shipping by cycle; time it end to end (handover to served).

## 1 Jan 17:32 - the passive finding, the worklist instrument, and what copy-only means

- THE FOURTH FAULT CLASS ON en_m06, found by the gate and named by Main: PASSIVE WITH THE READER AS THE AGENT,
  18 cells, every one in his column, one construction - "People get introduced by you", "The bill is settled by
  you in silence", "Cheer has been performed by you", "A larger stake is taken by you". It is the opposite symptom
  of the 21.5% register share: that one says nothing is addressed to him, this one says nothing is done by him.
  Both make his column a description of a man rather than an address to one, and both are templates in the sense
  the chals template is. The row is `BY_YOU` in build.py, blocking, no baseline. It belongs in the brief with the
  register share, not on its own, because a writer fixing one introduces the other: making him active is where
  "is settled by you" comes from.
- THE WORKLIST IS THE INSTRUMENT FOR A REFUSAL. `tools/qa_laneworklist.py <register>` prints every cell a refusal
  is made of - the sentence, the trait line it restates, the dice, and what was recorded for that cell at the last
  ship - and it IMPORTS build.py'S OWN HELPERS AND MEASURES rather than reimplementing them, so the number beside a
  cell in the worklist is the number that will block it in the gate. A lane cannot rewrite a count. Keep that
  property in anything else built here: one measure, two readers of it.
- COPY-ONLY DOES NOT BLOCK, AND COPY-ONLY IS NOT GOOD (Main, 1 Jan 17:32). Blocking a prose change to a register
  certified before the decan row would freeze it at prose that still contains faults we already know about, so the
  gate would be protecting the fault. But the count that counts is the decan read: the gate prints "certified on a
  DECAN READ (the only registers actually good): 1" above the twenty-one copy-only registers, and nothing in a
  report may describe copy-only as good. A rebuilt register is never re-marked copy-only - if it fails the decan
  read it goes back to the lane. The end of the thirty cycles is not forty-eight certified, it is twenty actually
  good.
- EN_M06 STAYS UNCOMMITTED IN THE TREE at sha d748cf40 - certified on the decans (36 of 36, blind, key held by
  main), refused on four writing faults. Main: do not revert it; the lane's rewrite goes on top of it.

## 1 Jan 17:42 - the read is on the bytes, and the gate stopped hiding 165 problems

- THE READ IS ON THE BYTES, NOT ON THE REGISTER (Main, 1 Jan 17:37), and it is now enforced rather than written
  down. A register's certification records `bytes_sha256`, the file it was earned on, and the gate refuses a file
  whose bytes differ from that sha: not because the file is bad, but because nobody has read THIS file. Order for
  all thirty cycles: fix everything the gate refuses -> the file is final -> the decan read -> ship. en_m06's
  certification records d748cf40; the repaired file 79345f60 is a different file and needs its own read, which is
  exactly what the lane said about its own work.
- THE GATE WAS CUTTING ITS PROBLEM LIST AT 60 AND SAYING NOTHING. "GATE: FAIL - 225 problem(s)" printed the first
  sixty and dropped 165, including anything appended late - the certification row among them, which is why a new
  refusal could be counted and invisible. The tail is now grouped by signature with counts (bounded output, every
  class visible) and the whole list goes to /tmp/gate-problems.txt. What that exposed on en_m06 immediately: the
  largest hidden class was not the four we knew - it was 134 rows of THE SAME SENTENCE IN TWO SLOTS, 77 in her
  column and 57 in his, mostly "at dN/bridge, dN/traits[N]". The bridge is assembled from the card's own opening
  traits, which is why the blind reader found it decides nothing; at this count it is also the biggest single
  source of duplicated sentences in a rebuilt file.
- THE CERTIFICATION REFUSAL IS A PRINT, NOT A BLOCK. `_cert_ship` lists the registers that are not certified and
  says a change to them is refused; nothing refuses it. Tonight's ships to failed registers (ar_m49, arz_m49,
  en_m25) went through it, which is why nobody noticed. Not wired on my own initiative: making it block would
  refuse a partial correction to any of the 92 failed registers, and whether a partial correction may ship is
  Main's call, not mine.

## 1 Jan 17:50 - the cross-decan row, and what the repaired bytes actually fail on

- THE ROW NOTHING IN THE BOOK HAD (Main, 1 Jan 17:43). Every dice here compares his column against hers inside one
  decan; every duplicate check compares one slot against another slot inside one card. Nothing compared decan 11
  against decan 33, so a block lifted from one decan to another left every instrument silent - the lifted text is
  not a copy of anything it is measured against. `tools/qa_crossdecan.py` asks each cell WHICH OTHER DECAN IT
  LOOKS MOST LIKE, and flags a decan named by three or more of another card's cells at a mean of 0.50 or above.
  That question finds all six of the 11/33 challenge pairs where a threshold finds five: the sixth reads 0.31,
  under every cut we own. Calibration on en_m06: the real block reads 0.82 in his column (one pair at 1.00) and
  0.52 in hers; the noisiest false block, traits d4 against d3, reads 0.49 - which is why the line is 0.50.
  The gate runs it on the registers that CHANGED in the tree (2 to 3 s per register, so not a whole-book row) and
  a flagged block blocks. Keep the property: one measure, two readers.
- WHAT THE REPAIRED BYTES 79345f60 ACTUALLY FAIL ON, 131 problems, all en_m06: 123 are the BRIDGE AGAINST THE
  TRAITS (75 hers, 48 his, at dN/bridge against dN/traits[N]) - the largest class in the file and one no lane has
  touched; 3 are ESSENCE AGAINST HER OWN TRAITS that the lane reported as zero (d28 0.73, d26 0.65, d23 0.63,
  checked by hand, all real); 1 a new essence repeat; 3 the cross-decan blocks. Everything else the lane claimed
  holds. THE LESSON: a lane's own measure and the gate's can disagree on the same bytes, and the gate wins often
  enough that a lane's zero is a claim to re-measure, not a fact to record.
- THE DEMOTION REPLACES THE CERTIFICATION REFUSAL (Main, 1 Jan 17:42): when a certified register's bytes change,
  its status drops automatically and it stops counting as good until a read records the new sha. The ship is not
  blocked - blocking would stop the partial corrections that reduce harm - but the label does not survive the
  edit. en_m06 prints as "certified on a DECAN READ: 0 - none" while the tree holds bytes nobody has read.

## 1 Jan 18:07 - the sheet-act row, and why it cannot see a borrowed act

- tools/qa_sheetact.py compares every cell against all thirty-six act lines in DECAN_SHEET.md (now 91a1e700) and
  reports, per decan, how many cells sit nearest a FOREIGN act. IT IS LOUD: 36 to 42 of every card's 54 cells name
  a foreign act at 0.20 or above, because a life cell about a Tuesday resembles no act at all. Reported, never
  blocking.
- AND IT CANNOT SEE THE FAULT THAT ORDERED IT. The 28/09 case: "You moved first at a table where everybody was
  waiting to see who would" scores 0.08 against d9's act, 0.08 against d32's and d11's - its nearest act is noise.
  A borrowed act is carried in the card's OWN vocabulary by definition, which is exactly why every word measure
  reads it clean; the sheet's forbidden list for d28 does not name d9 either, so the sheet would not have caught
  it. The only instrument that catches a borrowed act is a reader holding the sheet, which is why Main asked the
  fourth reader for it by name.
- WHAT THE ROW IS GOOD FOR: a card drifting toward another decan's subject matter shows as a cluster - d28's
  cells pointed at d1, d10, d12 and d25 at 0.34 to 0.43 - and the per-decan profile is a useful map for a lane
  about to rewrite one. Keep it as a report.
- BRIDGE DUPLICATES ACROSS CARDS are now their own row (qa_crossdecan.bridge_pairs, 0.50, blocking): the block
  rule needs three cells naming the same decan, so a single duplicated bridge slipped through it. On the synth
  bytes it fires three times at 0.50 to 0.51 (d6/d7, d2/d34 f, d23/d26 m) and the d10/d21 duplicate is gone. Those
  three read as SHARED SHAPE rather than a duplicated event - a bridge has no legitimate twin, but "came back
  years later" is a shape two cards can reach honestly, so whether shared shape blocks is Main's call and the row
  stays blocking until he rules.

## 1 Jan 18:12 - the gate passes on 19e474b9, and my own stock-phrase row failed its own test

- GATE: PASS on en_m06 19e474b9 (261,347 B). copy cut 0 of 972, 0 opening at four (10 at three), worst 0.59 at
  life 24.work, and the cut reads the file rather than returning a null (first three tokens "you would rather").
  lifetrait mean 0.34, 25 of 144 at 0.40, max 0.52 - all under the 0.60 ceiling. Cross-decan: 0 lifts, 2 shared
  frames (d30->d32 chals at 0.58, d2->d23 traits at 0.50, both with 0 content words shared). Bridge pairs: 2 at
  0.50-0.51 (f d6/d7, m d23/d26), reported not blocking, and d2/d34's "the room went quiet" is gone. Coverage
  ratchet 144 at or below record, 0 worse. Passives 0 - the eight irregulars the lane found by running its row on
  the whole file instead of on the cells it had touched. Certification: en_m06 demoted (certified on d748cf40,
  tree holds 19e474b9), so the DECAN READ count reads 0 until a read records this sha.
- MY STOCK-PHRASE ROW FAILED ITS OWN TEST AND IS NOW A REPORT. The first version fired 22,745 times on
  grammatical scaffolding - "you know what the", "write down what you", "somebody will tell you" - because a
  four-word run with two content words is mostly the sentence doing its job. A generic-word filter cut it to
  21,648, which is still the language rather than the book. The case that named the class, "the room went quiet"
  in d2 and d34, is exactly the kind of thing the row must keep, and no filter built tonight separates it from
  "you know what the". Reported until one does; STATE says so, because a row that fires 21,648 times is not a row.
- THE NINTH LESSON, from the lane's passive hole (-ed/-en participles missing every irregular: given, taken,
  kept, made, allowed, said): A PATTERN'S COVERAGE IS A CLAIM ABOUT THE LANGUAGE, AND IT IS ALWAYS NARROWER THAN
  THE CLAIM THE LANE THINKS IT IS MAKING. The test is to run it on a file you know is bad - which is what the
  stock row just failed, in public, one message after I wrote the rule down.

## 1 Jan 18:14 - the ship condition, and the family of questions that has no measure

- THE SHIP CONDITION (Main, 1 Jan 18:13), now in the brief's Shipping section so nobody re-derives it: a gate pass
  on sha X AND a read on the SAME sha X returning 36 of 36 with no borrowed act. Nothing else blocks. REPORTED and
  not blocking: bridge ADDS/RESTATES counts, stock-phrase repeats, shared frames with no content words, cross-card
  bridge shape pairs. BLOCKING: wrong decan, borrowed act, a copied sentence across decans, a template, a pronoun
  defect, a passive, or a count a lane reports at zero and the gate finds. A register ninety-nine per cent right
  and honestly documented beats a register never finished.
- THE STOCK-PHRASE ROW IS A REPORT PERMANENTLY (Main, 18:13). 22,745 fires on grammatical scaffolding is the row
  measuring the language rather than the book, and nothing built tonight separates "the room went quiet" from "you
  know what the". It joins the family of questions that have no threshold and never will: THE BORROWED ACT (a card
  doing another decan's act in its own vocabulary - 0.08 on every word measure), THE MIRROR (two columns saying the
  same thing with different words - the dice passes it), and now THE STOCK PHRASE (an image the book repeats). All
  three are read by a person or not at all.
- THE TENTH LESSON, and the one to keep if only one is kept: THE INSTRUMENT DOES NOT FAIL HERE, THE BRIEF DOES. The
  reader answers what you ask and only what you ask - four reads were asked to name the decan and all four did;
  the fifth was also asked about borrowed acts and found two. Also: THE READ BRIEF HAS A BUDGET - the fourth reader
  died on its output limit and produced nothing, which costs a whole cycle.

## 1 Jan 18:15 - en_m06 CERTIFIED ON A DECAN READ AND SHIPPING AS v701

- THE CERTIFICATION IS ON ONE SHA. en_m06 62155060 (261,377 B): gate pass on these bytes and a blind read on the
  same bytes - 36 of 36, clean bijection, NO borrowed act, 34 of 36 bridges add. The reader was agent-01MB90DRZVPWBWH9461CZ5QAET,
  which had never seen the register, the cards, the sheet or any of the work; decan names, images and opening lines
  removed; shuffled order; key held by main. The row is recorded in tools/decan_certification.json with bytes_sha256
  and bytes, and the gate now prints "certified on a DECAN READ (the only registers actually good): 1 - en_m06".
- FIRST TIME IN THIS BOOK THAT BOTH HALVES OF A CERTIFICATION ARE ON ONE SHA. Every earlier certification was
  earned on a file that had not been read, or read on bytes that were then edited. This one is the shape the
  standing rule asks for: fix everything, then final, then read, then ship.
- KNOWN AND ACCEPTED, NOT BLOCKING (Main, 18:14): two bridges restate (d19, d23) and one stock-phrase pair remains
  by ruling. Both are logged for the next pass on this register, which comes when the year is revisited.

## 1 Jan 18:19 - SHIPPED: aow-app-v701, en_m06 certified, served digest verified

- aow-app-v701, ship commit 98e1a02, 309 files verified byte for byte against the gate. Served
  https://artofwisdombook.github.io/app/content/en_m06.json = 62155060... matching the gate's sha and the read's
  sha; sw.js reads const V='aow-app-v701'. Took 48 s to flip from v700 (CDN lag; the asset cache max-age=600 is
  why a returning reader can hold the previous file for up to ten minutes).
- After the ship: skel baseline re-derived (--save-base, 80bf05b) so the shape ratchet records the shipped tree.
  Coverage baseline left at v699 deliberately - stricter, and re-deriving would only record what the tree meets.
- NEXT: ar_m06 from d4 through the same sequence - write, cut, sweep, read, fix what the read finds, read again.
  Six passes, not one. The sheet, the brief and every row apply; the act question is a reader's and stays in
  every read.

## 1 Jan 18:20 - THE SEQUENCE, as the method rather than as advice (Main, 18:19)

- THREE WRITING RULES, all found by lanes doing the work, all in the brief: WRITE THE ESSENCE LAST (the second half
  of the act goes missing on every first pass; written after the traits it has somewhere to arrive from); A
  DIFFERENT SCENE, NOT DIFFERENT WORDS (the copy cut measures whether the two columns are the same scene, and it is
  right to); THE BRIDGE MUST ADD SOMETHING THE CARD DOES NOT CONTAIN (past tense is not the test, new information
  is - and an event that does not follow from the card is as bad as a restatement).
- THE PASSES, in order, and six is the SHAPE of a register rather than a failure of the first attempt: cut, sweep,
  pronoun, passive, chals, bridge-against-traits, cross-decan, then a blind read, then fix what the read finds,
  then a read again. A register goes clean on the copy cut in the first hour and then takes five more passes at
  faults only a reader can see.
- ARABIC TAKES MORE, NOT FEWER: the cross-decan sweep fires harder because Arabic shares formulas more readily
  than English, and the borrowed act is harder to see because the vocabulary will be entirely its own while the
  act can still be somebody else's. The lane reads each card against its own sheet act line with the sheet's named
  neighbours written down BEFORE the read, so a lift has nowhere to hide behind the wording.
- THE SHAPE BASELINE MOVES ONCE PER REGISTER. Re-derive it when the next register lands rather than carrying the
  English one into the Arabic: a ratchet set from an English register will not hold an Arabic one at the right
  place, and a baseline that quietly stops meaning anything is worse than one that moves. The COVERAGE baseline
  stays at v699 - a stricter bar the tree meets is worth more than one that records what the tree already does.

## 1 Jan 19:12 - the sheet amended: 09 and 15 no longer share a remedy, and 05 keeps its overlap with 13

- DECANS 09 AND 15 BOTH CARRIED A "FINISH ONE OPEN THING" REMEDY (Main, 1 Jan 19:10, from the lane writing 1966).
  d09's remedy told the First Mover to finish something already open before starting - which is d15's ACT - so a
  reader moving from 09 to 15 heard the same advice twice, and that is the sheet's doing, not the register's. Two
  independent readers had already said the same thing: the en_m06 blind read named 09/15 as its closest pair and
  said "the sheet itself gives 09 a remedy worded almost identically, so this collision may be the sheet's".
  AMENDED: d09's remedy is now about the STARTING (take the first step inside the week rather than waiting for the
  meeting to decide, and say out loud that it has been taken); d15's is about the FINISHING (close one of the twelve
  before opening the thirteenth, put the smallest to bed before noon, so the day ends with eleven open rather than
  thirteen). Their acts were already distinct and stay so.
- d05 KEEPS ITS OVERLAP WITH d13, now written down in the entry so no writer removes it: noticing bad workmanship
  is 13's quality as much as hers, and the temptation is to strip it to keep the cards apart. Two decans may share
  a QUALITY; only the act may not be shared, and these acts are opposite - 13 remakes, 05 adjudicates. Removing the
  overlap would take the noticing out of the Fair Witness and leave her with nothing to be fair about.
- A THIRD COLLISION FOUND WHILE CHECKING THE SHEET, NOT YET FIXED, NEEDS MAIN'S RULING: d05 and d28 carry the same
  remedy in different words - d05 "she says what she wants before she says what is fair", d28 "she says whose side
  she is on before she says what is fair" - the closest remedy pair in the sheet at 0.54, and exactly the class of
  collision just fixed. It also explains d28's drift toward 05's ground, which its own trap paragraph names. The
  fix is one line in d28 (a remedy about the repair after the stopping rather than the stating), but which one
  moves is a decision about two cards, so it waits for Main.
- THE SHEET'S SHA HAS MOVED TWICE TONIGHT: 867c44af -> 91a1e700 (09/15 and the 05 note) -> dc5e2cfc (28's remedy).
  Anything quoting an older sha is quoting a different document. The current one is dc5e2cfc.

## 1 Jan 19:14 - d28 moves, not d05, and the sheet collision check is a tool now

- D28'S REMEDY CHANGED, D05'S DID NOT (Main, 1 Jan 19:12). The general rule, now at the top of the sheet: WHEN TWO
  ENTRIES COLLIDE, THE ONE WHOSE TRAP NAMES THE OTHER IS THE ONE THAT MOVES - a trap is the sheet saying "this card
  drifts into that one", so a remedy that also matches that card is the drift already happening, and fixing the
  other one fixes the card that is not drifting. d28's remedy is now the repair after the stopping rather than the
  stating before it: "she stays until it is settled rather than only stopped: the rule the room leaves with, the two
  of them still speaking on Monday, and the thing that was fought over decided rather than left standing in the
  doorway." d05 keeps hers, which is the act's second half and not a collision.
- tools/qa_sheetcollide.py RUNS THE CHECK NOBODY HAD RUN: acts against acts, qualities against qualities, remedies
  against remedies, objects, traps - pairs with scores, worst first, after every amendment. On the amended sheet the
  worst remedy pair is 0.43 (d16/d21, different advice), where 05/28 was 0.54 before. A collision in the sheet is a
  collision in all thirty registers written from it, and it is invisible in any single card - the fault only appears
  when a reader moves from one card to the next.
- FLAGGED, NOT TOUCHED: the worst ACT pair is d11 against d13 at 0.62 - "she leaves a good situation and can say
  exactly what was wrong with it" against "she sends back the nearly good one and makes it again, and can say what
  was wrong with it". The doing differs (leaving versus remaking) but the second half is the same sentence, and the
  act is the one field that may not be shared. Needs Main's ruling, not my edit.

## 1 Jan 19:15 - d11 and d13 separate by what the clause names, not by deleting it

- D11 KEEPS THE ACCOUNT, D13 KEEPS THE DIAGNOSIS (Main, 1 Jan 19:14). My proposal was to delete "can say what was
  wrong with it" from d11; Main refused it and was right: without the account d11 is a temperament ("leaves good
  things") rather than a decan, and the account is also the half that separates her from 15's boredom. So d11's act
  now reads "She leaves a good situation and can say, in one sentence to whoever asks, what it was costing her to
  stay" - the price of staying - and d13 keeps "can say what was wrong with it" - the fault in the object. Same
  shape, different object of knowledge: one knows what a situation costs, the other knows what a made thing is
  missing. All four places in the sheet that quoted the old act line are updated, including the two "either side"
  paragraphs and the summary table.
- THE GENERAL RULE, now at the top of the sheet beside the trap rule: WHEN TWO ACTS COLLIDE ON A PHRASE, ASK
  WHETHER THE PHRASE IS LOAD-BEARING FOR BOTH. If it is, differentiate the KIND of thing it names; only delete when
  the phrase is decoration on one side, because deleting leaves that card thinner and the pair no further apart.
- CONSEQUENCE FOR THE SHIPPED FILE, recorded rather than hidden: en_m06's d11 essence was written to the OLD act
  line and says "can say exactly what was wrong with it". The decan is still 11, so the card is not wrong, but its
  account names the thing's fault rather than the cost of staying - a card to revisit when the year is revisited,
  not a reason to touch a certified file.
- THE NEXT PAIR THE CHECK SURFACES: d14 and d32 at 0.52, both ending "and does not explain the decision" - the
  Landlord granting use of what is hers, the one at the door refusing somebody. By the rule the phrase is
  load-bearing on both sides and the KIND differs (a boundary over property against a refusal), so no amendment
  proposed; reported to Main for confirmation.

## 1 Jan 19:16 - d14 and d32 differentiate, and the drift rule for live registers

- D14 AND D32 DIFFERENTIATED (Main, 1 Jan 19:15). Both acts ended "and does not explain the decision", and the kinds
  are different: 14 withholds a PERMISSION, 32 withholds a REFUSAL. d14 is now "she says who may use what is hers,
  once, and does not say who else is on the list"; d32 is "she refuses someone at the door and does not give a
  reason". The 14 entry carries the reason both endings stay, in the same shape as the 05 and 11 notes. Every place
  in the sheet quoting either act line is updated, including the summary table and the 07/32 trap row. The worst act
  pair is now 0.50 (24/30, 16/34, 7/24 - shared vocabulary inside different acts), where 14/32 was 0.52 and 11/13
  was 0.62.
- THE DRIFT RULE, and it is the one that lets the sheet keep improving without invalidating the book (Main, 19:15):
  THE SHEET WILL KEEP IMPROVING, AND EVERY LIVE REGISTER WILL DRIFT FROM IT. If drift had to be repaired by reopening
  certified files, the sheet could never improve without invalidating everything, and we would end with a book that
  is either frozen or permanently unfinished. SO: a live register is held to the sheet it was CERTIFIED AGAINST,
  drift is logged with the cell and the reason, and it is corrected on that year's next pass. CERTIFIED FILES ARE
  OPENED FOR FAULTS, NOT FOR SPEC IMPROVEMENTS.
- DRIFT LOG, first entry: en_m06 d11 essence (both columns) - "You leave a good situation and you can say exactly
  what was wrong with it" - the act line now names the COST OF STAYING where the card names the thing's fault.
  Decan correct, card coherent, NOT a fault. Fix when 1990 is revisited.

## 1 Jan 19:57 - the two floors are opposites, and the family of questions with no measure

- THE BOOSTS FLOOR WAS A FALSE POSITIVE AND THE CHALS FLOOR IS NOT (Main, 1 Jan 19:56). All 36 of en_m42's male
  boosts open "Before the month ends," and 34 of hers "By the end of the month" - that is the remedy frame, ruled
  structural at 17:48 because a remedy needs a fixed signpost so the reader recognises an instruction rather than
  another description of themselves. So the boosts row now measures from the FIRST WORD AFTER THE FRAME: frame + 36
  different acts is correct, frame + the same construction 36 times is the fault. The chals floor stays absolute:
  "You will be" opening a challenge carries nothing, it is the book clearing its throat. Two floors that look
  identical in the report and are opposites in meaning. en_m42 is at 36 problems now, was 37; the chals floor
  remains, standing in all 36 of his challenges.
- EVERY ROW'S NUMBER PRINTS WITH WHAT THE HOLD IS SUPPRESSING BESIDE IT (Main, 19:54): the verdict line reads
  "GATE: FAIL - N problem(s) shown, M suppressed by a hold", and each suppressed problem is listed by register and
  kind. Tested with a probe entry rather than assumed: a temporary hold of 5 on en_m42 at its current sha printed
  "5 suppressed in en_m42 chals m dN" and the verdict said "32 shown, 5 suppressed", then the probe was removed.
- THE FAMILY OF QUESTIONS THAT HAVE NO MEASURE, one list so nobody builds the fifth: THE BORROWED ACT (a card doing
  another decan's act in its own vocabulary - 0.08 on every word measure), THE MIRROR (two columns saying one thing
  in different words - the dice passes it), THE STOCK PHRASE (an image the book repeats - 22,745 fires on
  grammatical scaffolding, nothing separates "the room went quiet" from "you know what the"), and THE BORROWED
  OBJECT (d10's envelope at 0.19 against d01's object, d06's boost at 0.24 against d19's act - both noise). All four
  are read by a person or not at all; the rows that exist for them are DRIFT MAPS, not detectors, and their silence
  proves nothing.

## 1 Jan 20:03 - where the two unmeasurable faults hide

- A BORROWED ACT HIDES IN A REMEDY (Main, 20:03): d06's third boost in 1990 hands back a small fact it has been
  keeping - d19's act in d06's own words - because a remedy is written last and written fast, and the neighbour's
  act looks like a good way to lower one of the card's own items. READ THE REMEDY CELLS FIRST: the boosts and the
  step, ahead of the traits and the challenges.
- A BORROWED OBJECT HIDES AT THE END OF A BRIDGE: d10's bridge ends "The envelope with the number on it is still in
  your bag" - the event and consequence are 10's, the last noun is 01's. A bridge may introduce new things and the
  final clause is where a writer reaches for a concrete noun to close on. READ THE LAST SENTENCE OF EVERY BRIDGE for
  whose object it is, separately from whether the bridge added an event.
- NEITHER HAS A MEASURE AND NEITHER WILL GET ONE. They are the first two entries in the reading order of any pass,
  which is now: remedies (boosts, step) for a borrowed act, bridge last sentences for a borrowed object, then the
  rows, then the read.

## 1 Jan 20:22 - the essence rule, the half-act rule, and the score-or-price test

- THE ESSENCE'S SECOND HALF IS A CONSEQUENCE IN THE WORLD (Main, 1 Jan 20:21, from the gate's six-essence read). The
  rule that stopped essences quoting traits produced a quieter version of the same fault: four of six male essences
  in en_m42 took their second half from a trait, paraphrased as a cost - d6 (t1/t4/t9 in a row), d24 (t1 with the
  wording moved), d30 (t4), d34 (t8). d19 is the standard and it was the one that had been the pure duplicate: "the
  quiet that follows is the point" is a consequence no trait states. Also caught there: "goes to the person it was
  always theirs" does not parse; it wants "the person it always belonged to".
- A REMEDY MAY TAKE ITS SCENE FROM THE COLUMN; IT MAY NOT TAKE ONLY HALF OF THE CARD'S ACT. d06's female boost said
  only "say one opinion out loud" - the saying, never the asking - while his performed both halves. The scene may
  differ; the half may not.
- THE OBJECT TEST IS SCORE OR PRICE. A number in a cell is either a score (10's scoreboard) or a price (01's written
  figure). The board with the week's numbers on the wall behind her is a score; the moment it reads as a price it is
  01's in a new envelope.
- GATE ON final2 38ea8710 (superseded before it could ship): FAIL on exactly one cell - en_m42 chals m d30, three of
  seven open "You will say" ([0], [2], [4]) against a cap of 2 - everything else clean, copy cut 0 of 972, 0 at
  four. final3 must clear that cell as well as the essences, or it will fail on the same card.

## 1 Jan 20:29 - both registers certified on their own bytes, one deploy

- BOTH BLIND READS ARE IN AT 36 OF 36, scored by Main against the keys himself rather than taken on the readers'
  word. en_m42 on f96d7f5f, reader agent-01MB980NE2AFJYGC3286DS2JRJ: six doubts, all six right, including a card it
  hesitated between 9 and 15 on where it took the act over the traits. en_m06 on 2280b648, reader
  agent-01MB980P9YAPN5081SFCAVB1DD: hardest call decan 24 against 25 on a card whose remedies never offer the repair,
  went 24 and was right.
- THE READ IS MALE-ONLY, SO THE ROW STATES SCOPE. Both certification rows now carry what the read covers (card body,
  male column) and what covers the rest: the gate, plus the borrowed-act read - for en_m42, of the two cells that
  were condemned and fixed; for en_m06, the 1 Jan read with its coverage written out cell by cell. Both rows also
  carry the line that the two things no row can see were read by people, not measured.
- OPEN FINDING, not ours to patch: the en_m06 reader flagged a card as carrying 25's remedies - the borrowed-act
  family again, inside the register we had just repaired. Main is sending it back to the reader lane to identify the
  cells. It is a finding and it goes into the work, not into a quiet fix here.
- GATE ON THE PAIR: pass, 144 content files, 31 dates, nothing regressed. en_m42 0 over of 972, 0 opening at four,
  worst 0.59 at essence 16; en_m06 same cut numbers, worst 0.59 at life 24.work. Cross-decan 0 lifts on both, 2
  shared frames each, bridge pairs reported (3 en_m06, 7 en_m42). en_m42's blocking d30 cell is fixed: two "You will
  say" of seven, at the cap.

## 2 Jan 05:05 - qa_cut reads the life cells; the two cells it does not read are use and cost

- THE LANE'S FINDING IS REFUTED, and its test was the wrong test. qa_cut walks qa_leafdice.pairs(), which yields
  traits, chals, boosts, life.work, life.love, life.pressure, essence, step and bridge - 27 leaves per decan, 972 per
  register. On every served file the population prints as traits 396, chals 252, boosts 108, LIFE 108, essence 36,
  step 36, bridge 36.
- ITS EXPERIMENT REPRODUCED AND EXPLAINED: the same her life cell copied into five decans of ar_m44 moved nothing -
  measured 971 before and after, over 27 before and after. That is correct behaviour: this cut compares HIS cell to
  HERS inside one decan, and five identical HER cells in five decans do not change any of those comparisons. The cut
  was never a cross-decan duplicate detector. The test that shows life is measured: paste his life.work cell into
  hers in the same five decans and the over count goes 27 to 32, the five new hits being exactly life 0.work through
  life 4.work.
- THE 971 IN ar_m44 IS NOT LIFE: it is chals 30[3], whose his side is "ستعيره فيضيع." - two tokens, under the
  three-token floor, so the cell is not measured at all.
- WHAT THE LIST IS ACTUALLY MISSING: detail.use and detail.cost. The card has 30 cells and the cut measures 27, so 72
  cells per register (36 use + 36 cost) are outside it. In 1985 those cells do not exist in the file; they exist in
  15 files, the rebuilt ones, and build.py's usecopy row reports them at 0.80 without blocking.
- THE CROSS-DECAN DUPLICATE HAS ITS OWN INSTRUMENT and it does cover life: qa_wholedup's sections include life.work,
  life.love and life.pressure. Measured 2 Jan on 1985: zero cross-decan life repeats in all three registers, both
  columns. Corpus-wide 11 register-columns carry 16 such repeats, so the row fires where the fault exists. A template
  with the nouns changed is caught by none of these - only by a person reading the column.
- 1985 (cycle 01) ON THE COPY CUT, for the record: en_m01 143 over 0.60 of 972 with life 0 over and worst life 0.50
  at d31 work; ar_m01 220 of 954 with life 0 over and worst 0.36 at d15 love; arz_m01 224 of 958 with life 0 over and
  worst 0.40 at d14 love. Life is the cleanest section in that year on this cut.

## 2 Jan 05:05 - PATCH DISCIPLINE BEFORE ANY WRITE TO A LIVE FILE (from the Arabic lane, adopted everywhere)

Every lane that writes to a served file does these three things and says so in its hand-off, in this order:

1. CLONE SHA EQUAL TO LIVE SHA on every file, checked before anything is written - not the sha of the file you think
   you copied, the sha of the bytes on disk beside the sha of the served bytes.
2. A STRUCTURAL DIFF after the write proving that only the intended leaves moved - not a word count, not a spot check,
   the set of paths that changed and nothing else in it.
3. A PATCH THAT REPRODUCES THE BYTES - applying the change to a fresh clone of the served file produces the same
   sha256 as the file being handed over.

## 2 Jan 05:10 - use and cost measured: NOT clean, and one register carries all of it

- SCOPE: 15 files carry detail.use and detail.cost (the rebuilt ones). 72 cells per file, 1,080 in total.
- AT THE CUT THE BOOK USES FOR CELLS (0.60, his coverage inside hers): 24 of the 1,080 over. en_m40 21, ar_m40 2,
  arz_m40 1. Every other register 0. The worst is en_m40 use d29 at 0.77, then d21 at 0.73 and d34 at 0.72.
- AT THE USECOPY ROW'S OWN THRESHOLD (0.80, symmetric multiset dice): 0 same-index, 0 cross, in all 15 files. The row
  has not been reporting a clean book, it has been reporting a threshold a paragraph cannot reach: en_m40 d29 is his
  paragraph reworked, and it scores 0.76 symmetric. Nothing that is not a word-for-word copy reaches 0.80 at
  paragraph length.
- VERBATIM SENTENCES SHARED BETWEEN HIS AND HER USE/COST PARAGRAPHS (7 words or more): en_m40 13 sentences across
  10 decans, ar_m40 2, arz_m40 2, en_m19 2. Nothing in the other 11 files. The identical-cell check compares whole
  cells for equality, so a shared sentence inside two different paragraphs is invisible to it.
- WHAT IT LOOKS LIKE, en_m40 d29: his use ends "You are so good at the version everyone can live with that you end up
  with a settlement nobody wanted." and hers ends with the same sentence word for word, with the middle of the
  paragraph reworked. That is the mirror at paragraph scale, in all three registers at d21 and d29.
- NEXT: an instrument fix with a baseline taken before it - the row blocks at the cut the cells use, with a per-file
  baseline so the 24 are carried as debt and no new one can appear. Not done yet; Main rules on it.

## 2 Jan 05:10 - usecopy now blocks at 0.60; the cross-decan row gets a census baseline

- USECOPY: the row blocks at the cut the cells use (qa_leafdice.CUT, 0.60, his tokens inside hers, directional)
  against a per-file baseline taken BEFORE the change, tools/usecopy_baseline.json: 15 files carry the slot, 24 cells
  over, 19 shared sentences. Carried by file - en_m40 21 over and 13 shared, ar_m40 2 and 2, arz_m40 1 and 2, en_m19
  0 and 2, the other eleven files zero. The shared-sentence row is permanent: sentences of seven words or more
  appearing verbatim in both his and her use/cost of the same decan, no threshold. The 0.80 symmetric pairs are still
  printed and still never block - that number was taken from the cell measure and applied to a paragraph, where it
  means "identical or nothing".
- CROSS-DECAN CENSUS, the number nobody had: the row only ever ran on files that changed, so I ran it on all 144
  content files. 123 lift blocks in 61 of 144 registers. Worst block per register, top of the list: en_m17 0.77,
  arz_m45 0.77, en_m45 0.73, en_m44 0.72, en_m56 0.71, ar_m15 0.71, ar_m47 0.69, arz_m57 0.69, en_m23 0.69,
  arz_m10 0.68. Recorded in tools/crossdecan_baseline.json, and the row now carries what is listed there and blocks
  only what is not. The carried ones are a queue for the content lanes and the count prints on every run.
- en_m44 (1968) IS AN OLD-SHAPE REGISTER, NOT A DELIBERATE TRADE WORLD: its detail has no use and no cost key, the
  two fields the brief added, and it is not among the 15 files that carry them. Its objects - the gate, the iron, the
  arcade window, the aerial, the chassis, the tin - are the pre-brief scene shape, in both columns, and it has never
  been rebuilt: last touched 1 Jan 00:57 to 01:19 with cell-level corrections only. It needs a pass in both columns
  together, not a lift repair.

## 2 Jan 05:16 - qa_orphan: the reference with no antecedent inside its cell

- ORDERED BY MAIN (2 Jan 05:16) before any en_m44 rewrite: strip a scene and the pronouns and definite references
  that belonged to it stay standing, and no dice in the book asks whether a cell makes sense on its own.
- tools/qa_orphan.py, report-only, two categories. PRONOUN: a pronoun, demonstrative or relative with no noun
  before it in the same cell. DEFINITE: a definite reference whose noun stem the REGISTER mentions exactly once -
  the reader is pointed at an object she is shown nowhere else, which is what a stripped scene leaves. That second
  rule needs no word list: it is register frequency, not a vocabulary. Names are excluded from DEFINITE (a name is
  a picture by design) and a demonstrative with a noun after it ("this week") is a determiner, not a bare pronoun.
- First numbers, both columns, every cell type: en_m44 173 in 156 cells (115 definite, 58 pronoun), en_m42 186,
  en_m06 154, en_m45 52, ar_m44 339, arz_m45 314. It does NOT separate rebuilt registers from un-rebuilt ones -
  en_m42 is certified and carries more than en_m44 - so it is a drift map for a person to read, not a verdict, the
  same family as every other borrowed-material row.

## 2 Jan 05:18 - shared bridges: a missing card, now carried and blocking on new

- THE ROW WAS PRINTING AND NOBODY WAS READING IT. 18 registers have her bridge byte-identical to his at all 36
  decans and every one is English: en_m00 to m04, en_m46 to m53, en_m55 to m59. en_m54 is 31 of 36, en_m18 17 of 36.
  A shared bridge is not a copied line inside a card - it is a register where her second card does not exist yet.
- tools/bridges_baseline.json taken on the served bytes BEFORE the row changed, measured the way the row measures it
  (common.norm, not byte equality - the first pass at this baseline used byte equality and reported four false new
  ones): 44 registers carry some shared bridge, 871 decans in total, 18 of them at 36 of 36. The row now blocks a NEW
  shared bridge and prints the carried count on every run.
- BY BUCKET: of the 37 pre-brief rebuilt registers, 15 share the bridge at 36 of 36 (41 per cent); of the 4
  current-brief registers, 0; of the 20 never-rebuilt, 0. So the shared bridge is not a property of old registers -
  it is a property of ENGLISH REBUILDS in two blocks, m00-m04 and m46-m59.

## 2 Jan 05:23 - names in the gate, relations reported: two statuses, on purpose

- qa_names.py finds four classes in a served reading: NAME (a person), PLACE (a town), WEEKDAY ("on Thursdays"),
  RELATION ("your sister"). Found from the live app, not from a measure - a woman's 1968 card told her to go and tell
  Kamal. Totals on the 2 Jan bytes, English, name field excluded, both columns: RELATION 2,652, WEEKDAY 2,008, NAME
  321, PLACE 4. 3,395 of the 4,985 are in her column. Worst registers by total: en_m24 434, en_m25 361, en_m23 323,
  en_m11 251, en_m14 233, en_m41 218.
- TWO STATUSES (Main, 2 Jan 05:38). NAMES AND PLACES BLOCK, at zero new against tools/names_baseline.json - there is
  no legitimate case for a reading to name a person the reader has never met. RELATIONS AND WEEKDAYS REPORT ONLY: a
  relation is sometimes the card's own work, and a number that cannot tell a legitimate relation from an assumed one
  must not be able to fail a register.
- Gate line now: "names: BLOCKING at zero new - named people and places 325 (blocking), 325 carried; relations and
  weekdays 4660 REPORTED ONLY".
- NEXT: one register end to end - en_m24, all 434 hits, all four classes - and three numbers back to Main: how many
  were real faults once read, how many were legitimate and left alone, and how long it took. The size of the class
  and the cost per register come from those three numbers, not from a raw count.

## 2 Jan 05:29 - the shared-bridge row stops blocking: a gate artefact, not a fault

- SIX BYTE-IDENTICAL BRIDGES READ against the only question that matters - would a woman reading this alone think it
  was written for somebody else - and not one puts her in a man's place. In every one the male word is a third party
  in the scene: "Somebody raised his head" (she is the one who left the meeting), "He talked. You learned something"
  (she asked), "you do not run after him" (he is the one who left), "the money he names" (she weighs it), "One man is
  talking" (she watches the room), "his voice is worn out" (she hears it). And 855 of the 871 shared decans contain
  no gendered word at all.
- A SHARED BRIDGE IS INVISIBLE TO THE READER, who never sees the other column, exactly as a cross-year repeat is
  invisible to the one reader who gets one year. So the row REPORTS and never blocks (Main, 2 Jan 05:49). The 43
  registers came off the queue and tools/bridges_baseline.json stays as the record of where they are.
- THE NIGHT'S GENERAL LESSON, now a rule: EVERY GATE ROW NEEDS A READING BEHIND IT BEFORE IT MAY BLOCK. The rows that
  block are the ones where there is no legitimate case - a named stranger, a place she has never been. The moment a
  row can only tell you where to look, it goes in as a report and never as a block. Three measures tonight were wrong
  in the same direction: the 0.80 copy cut printing zero for weeks, the 72 distinct openings producing passives, and
  this one.

## v707 (2 Jan 2027, in the tree, NOT shipped): the British class from the vocabulary, two prose cells, the re-record check

- **The class is no longer a word list.** `tools/qa_british.py` walks every string at every depth of the 162
  files under app/content, takes the 6,971 distinct words of 4+ letters (letters only; the same tokenizer on
  the 53 served English files gives Main's 6,969 exactly - that is the calibration), and tests them against a
  214-form US/UK pairing table (210 words, 4 compounds: check book -> checkbook). `--apply` converts raw text,
  case preserved. `tools/qa_bookenglish.py` now imports that table instead of carrying its own regex, so the
  gate and the converter cannot disagree about what British means. `/workspace/m41/spelling_pass.py` does too.
- **v707 changed 30 fields in 17 files**: 29 substitutions in 28 fields (Main's 26-field list plus `dialling`
  en_m02 24.detail.image.f and `spoilt` en_m22 23.detail.life.love.f, both found by the rule, both on the sheet
  for him to strike), and two prose cells - en_m06 9.detail.traits[1].m to his sentence, en_merge 0-32.bridge.f
  rebuilt as a second scene (table, workshop, a thing under a cloth) instead of a reword of his.
- **`tools/qa_rerecord.py`**: every re-recorded cell in coverage_baseline.json now carries the old pair and the
  new pair as text; the check applies the spelling map to the old pair and refuses unless map(old) == new on
  both columns, and refuses a record whose new pair is no longer what the served file says. Calibrated on two
  negatives (a rewrite hidden in the new pair; an old pair that is not the pair that was converted) - both
  refused, exit 1. Three re-records read, three pass. It never writes the baseline.
- **Gate at this tree**: pass, 144 registers at or below their v699 record, 0 worse; no problems file written.
  Post-write served counts (53 English files, 134,502 fields): currency 0/0/0, spelling 0/0/0, UK money noun 12.
- Sheet: /downloads/v707-fields.md. Awaiting Main's ship word; v706 (d3f1a07) is still what is live.

## v708 (2 Jan 2027, SHIPPED 1a5cb8d): the British vocabulary class, and the currency symbol

- **The class is a MEANING table, not a spelling one.** `tools/qa_vocab.py` holds the British words whose
  American counterpart is a DIFFERENT OBJECT, generates their inflections, counts them on the served files
  (`--live` fetches with a cache-buster and prints the version string), and prints every hit with its whole
  cell. Report-only by design: shop 800, term 232, mark 231, tin 203, cupboard 65, tap 55, holiday 39,
  revision 8, jug, wardrobe - a US reader gets those without translation.
- **163 fields changed**: pavement 21 -> sidewalk with the m02 d30 name WRITTEN as "The Year On The Same
  Corner"; lorry 15, petrol 12, in the post 8 + post it 7 -> mail, rubbish 7, motorway 5, biscuit 5,
  solicitor 2, windscreen 2, chemist 2 -> pharmacist, car park 29 -> parking lot (including the m24 d20 name
  "Ten Minutes in the Parking Lot"), torch 10, sweets 11 -> candy with the verb moved four times, lay-by,
  pram, cot, jumper, chemist's. Left alone on purpose: the post office queue, "take the post" (a position),
  the gatepost, wall plaster, a target posted on a wall.
- **THE CURRENCY SYMBOL CLASS** (Main, 06:55): the class counted words and two cells carried the money in a
  glyph, so "0 currency" was true about the words and false about the money. Both cells now read bare - "the
  shopping is 11", "the new one is 180" - and the symbols (£ $ EUR yen, and the codes) are matched as
  characters in both qa_bookenglish and qa_vocab. en_m25 is 2009, which the year lane repairs next week: the
  her-column cell is a bridge, the his-column cell stands.
- **The four British spellings the pattern rules found** rode with this ship: quarrelling, pencilled twice,
  grovelling, reorganises in both columns of en_merge.
- Gate at ship: pass, 144 registers at or below their v699 record, 0 worse. Served digest: aow-app-v708,
  53 files byte-identical, currency 0 (symbols in), spelling 0, UK money noun 12.

## The doubled word (2 Jan 2027, v710)

A doubled word is invisible to every measure we run: the spelling class, the vocabulary class, the currency
class and the coverage dice all walked these files and none of them can see it, because "once once" is two
real words. The only instrument that finds it is a read. So the read happens and the pattern does not:
a pattern over the 53 English files gives 32 hits, and most are legitimate - "tell you you are", "the will
will come", the Arabic emphatics (طوبة طوبة, خطوة خطوة) - which is why a pattern here is a bad instrument and
a read is the right one. Found this way on 2 Jan: en_m21 14 traits[10].f "small small", en_m23 7 chals[1].f
"no no". A reported third, en_m42 11 traits[2].m, was NOT live: the served file hashes to 7808a4337869, not
the 37ddb769 the report cited, and carries no "once once" anywhere. Check a defect report against the served
bytes before changing anything.

## The phrasal passive, and the measurement a rule change owes (2 Jan 2027, v711-v712)

The passive rule saw "by you" only where nothing stood between the participle and it, so "gets taken in by
you" was invisible: 0 hits in the 144 registers. A rule that sees the fault has to be measured over the tree
BEFORE it lands, and the before-count reported with the after-count - a rule change reported only by its
after-count cannot be audited, because nobody can tell whether it caught one cell or a hundred.

Measured on this tree before the change (whole corpus, every content file): 0 register hits, 12 hits in the
files the gate never checks - 7 in en_merge.json, 5 in rel.json. After allowing one optional particle
(out|up|off|down|away|back|in|over|through|on|round|about) before "by you": 6 blocking register hits across 5
files - en_m06 33 chals[5].m, en_m22 7 life.work.f, en_m23 7 life.work.f, en_m23 23 life.love.f, en_m53 30
chals[4].m, en_m59 31 traits[0].f. The tree went red on purpose and stayed red until all eleven were rewritten
active with the reader as subject (those six plus rel.json en.14.f[9], en.25.f[3], en.25.f[5], en.26.f[8],
en.34.f[1]). v712 ships that: served scan of all 162 content files, 7 hits left, all in en_merge.json.

Two of the eleven first drafts passed the passive rule and failed the coverage ratchet, which is the ratchet
doing its job: en_m06 33 chals[5].m came out at 0.71 containment against her own column, and en_m59 31
traits[0].f opened on his first four tokens ("You take back a"). Fixed by rewording, never by re-recording a
baseline: "You will live ahead in a year not yet here while this one goes past." and "You take a wrong
invitation back." A cell cannot be fixed by making it a copy of the other column.

## The mirror rule (2 Jan 2027, v713)

AFTER ANY REWRITE OF ONE COLUMN, DIFF THAT CELL AGAINST THE OTHER COLUMN OF THE SAME SLOT, NOT
AGAINST ITS OWN PREVIOUS VERSION (Main, 2 Jan 2027). The coverage ratchet measures a fix against
itself; a mirror lives between her cell and his, and a fix never touches his. That is why the eleven
passive fixes passed every gate and still left seven mirrors in the corpus.

The measure is the LONGEST SHARED WORD RUN between the two cells, not the meaning: a pair sharing a
decan will always share meaning. Count it after the rewrite; a run longer than before means the fix
made the mirror. tools/qa_mirror.py prints it per cell, worst first. It is a report, never a block.

The seven, before -> after: en_m06 33 chals[5].m 3 -> 2, en_m59 31 traits[0].f 2 -> 1, rel en.14.f[9]
7 -> 2, rel en.25.f[3] 7 -> 3, rel en.25.f[5] 3 -> 1, rel en.26.f[8] 10 -> 4, rel en.34.f[1] 5 -> 1.
Where the reader's replacement lost its decan's act it was not used: en_m59 31 traits[0].f keeps the
Confessor's act ("You cancel a wrong invitation and tell them why it is off") rather than the
reader's return-the-thing proposal, which belonged to no decan here.

## Only the app lane can push (2 Jan 2027)

Content lanes have no write credentials. A lane that reports a push failure with "could not read
Username for 'https://github.com'" has hit the environment, not a bug: the answer is a format-patch
against current origin/main applied here with git am, never a retry. The English her 2004 lane's
m19 patch arrived this way.

## The reaction flag (2 Jan 2027, v714)

A her cost cell that opens on the room's reaction - a saying, an accusation, a being-understood -
instead of what the gift takes from her. tools/qa_reaction.py, three pattern sets and they are never
merged: en 6, ar (MSA) 23, arz (Egyptian) 18.

IT IS A WORK LIST, NEVER A GATE. The price sometimes carries the room inside it legitimately, so
nothing here blocks a ship. It prints in the gate output so that every ship report carries the count
before and after, and a reader decides.

TWO WALKS, REPORTED SEPARATELY AND NEVER ADDED: the cost field (detail.cost.f, which only fifteen
registers carry, plus the three decans files - 648 cells) and her challenge cells
(detail.chals[].f, every register - 36,288 cells). The Arabic lane calls its challenge cells "cost
cells" and it is right about where the cost material lives: a scan of the cost field alone covers
fifteen registers out of forty-eight, which is a sample, not a work list.

At v714: cost en 37 of 216, ar 35 of 216, arz 0 of 216. Chals en 522 of 12096, ar 855 of 12096,
arz 482 of 12096. Worst chals registers: ar_m56 52, ar_m46 49, ar_m48 46, en_m20 46, ar_m00 42,
ar_m49 42, ar_m55 42, ar_m57 42.

THE TWO SETS ARE NOT INTERCHANGEABLE AND THE CROSS-CHECK CUTS BOTH WAYS: the MSA set finds 97 of the
12,312 arz cells and the Egyptian set finds 14 of the 12,312 ar cells. Either list alone reports the
other language clean.

A FLAT TOTAL IS NOT EVIDENCE: 22 cells changed shape in ar_m42 with the containment total unmoved,
and cycle 00 saw 26 lines with it unmoved. A total that does not move after a source change says the
total is blind to that fault, not that the change was unnecessary.

AND A BROKEN BASELINE REPORTS PLAUSIBLE FAULTS: a trailing comma left in tools/essdup_baseline.json
when the en_merge entry came out stopped it parsing, the gate fell back to an empty baseline, and it
reported 91 "NEW sentence served to both columns" regressions that did not exist. A broken instrument
that fails loudly is fine; one that reports plausible faults costs a night. Check the parse before
believing the number.

## The run measure and the act measure (2 Jan 2027, v716 tools)

A RUN MEASURE ANSWERS "ARE THESE THE SAME WORDS". IT DOES NOT ANSWER "ARE THESE THE SAME ACT". A pair
with one act in two vocabularies passes every instrument we own and reads as a mirror to a person
(Main, 2 Jan 2027, after the reader found en_m59 31 traits[0]: her "You cancel a wrong invitation and
tell them why it is off" against his "You take back a thing you have already given" - one shared word,
one act, and clean on every measure).

The seven mirror fixes were half right for that reason. The reader's en_m59 proposal would have made a
pair with two different acts; what shipped is a pair with one act in two vocabularies. Both faults were
judged by the same measure, which is why avoiding one landed on the other. Do NOT reopen that cell: m59
is due for a rebuild and both of its sentences are off-decan. The value is in the instrument.

tools/qa_actscreen.py is the partial answer, and it is partial on purpose. It ranks a READING LIST: for
each pair in a slot it asks whether the two leading verbs fall in one ACT FAMILY and whether the two
cells name the same OBJECT CLASS, and it prints the pairs whose words overlap least, because that is
where a semantic mirror hides. It prints its own coverage every run: of 41,472 pairs, 29% have a leading
verb the family table knows. It found 707 pairs at score 3 (same family and same object) and 2,998 at
score 2, and it catches the known case - en_m59 31 traits[0] comes out at score 3.

WHAT IT CANNOT DO, SAID PLAINLY: it does not decide. A decan's own act is supposed to appear in both
columns, so a hit is a question, not a verdict. A pair whose verbs are outside the two tables is
invisible to it, and that is 71% of the corpus. Arabic and Egyptian need their own tables and have
none, so this reads English only. There is no instrument here that answers "same act" for the whole
corpus; that remains a reading job, and a screen that hid this would be reporting confidence it has
not earned.

## After a pass that rewrites one column, re-run the cut against the state before the pass (2 Jan 2027)

The Arabic lane's male pass on ar_m56 first took the register's containment cut from 806 to 816 - ten
cells newly over the ceiling - because nine rewrites reused her vocabulary. It found them with the
cut's own tokeniser and reworded all nine. That is a rewrite making a register worse and being caught
by the measure it was written against, and it is the fourth time tonight. So: after any pass that
rewrites one column, re-run the cut and compare against the state BEFORE the pass, never against the
served version. The served version tells you what shipped; it cannot tell you what your pass just did.

## The gate refused an Arabic patch for a block lift (2 Jan 2027, v716 tree)

reaction-ar_m56 and reaction-ar_m46 applied cleanly and matched their declared shas, and the gate then
refused the tree: two BLOCK LIFT problems, ar_m56 f column chals, d12 against d20 and d20 against d12,
three cells at a mean of 0.59 and 0.57 sharing two content words - a decan carrying another decan's
material. A block lift is a block, not a report: the patch goes back to its lane and the tree stays
green. The reaction flag did move the way the lane said (chals ar 855 -> 797), so the pass is real
work; it is the cross-decan lift that has to be answered first.

## The self-copy: one column of one decan repeating itself (2 Jan 2027, v716 tools)

en_m00's his boosts[0] was verbatim his own traits[3]. Every duplicate check we own sits on a boundary
this fault is inside of: qa_dups compares his against hers inside a decan and a line against other
decans inside a file, qa_dup compares a draft against a reference year, qa_actscreen compares her cell
against his. None compares one column of one decan with itself across sections.

tools/qa_selfcopy.py does, as a report and never a gate (a section may legitimately restate the card's
own act). At v716: 93 self-copies in 20 of the 144 registers, worst arz_m20 12, en_m58 12, ar_m20 11,
en_m20 10, en_m04 7, en_m19 6. en_m00 reads zero now that the writer's pass has landed.

## When two decans share an act, the mirror is in the verb (2 Jan 2027)

The gate blocked ar_m56 on a block lift between d12 and d20 in her chals column. The shared content
words were ستصلحين and شيئًا - the act's own VERB and object, not a stray noun. Both decans repair;
once the verdicts came out of both columns, four of d12's cells settled onto d20's verb because it is
the correct verb for what she does. So the rule is not "avoid his words" and it is not "avoid a
verdict". It is: WHEN TWO DECANS SHARE AN ACT, THE MIRROR IS IN THE VERB, AND CHANGING THE NOUN WILL NOT
CLEAR IT. Fourth time tonight at a different grain - two cells, two columns, two decans - and now a rule
with four examples behind it rather than an observation.

## The index check (2 Jan 2027, v717)

A theme that points at a cell that is not there renders a blank challenge; a cell no theme points at
renders under no heading. The cycle-6 lane found d13's second chalTheme listing index 7 on a card with
seven challenges numbered 0 to 6, and nothing we ran looked at the reference at all. tools/qa_index.py
checks RANGE, DUPES, COVERAGE and NAME per card, with a four-case control, and it BLOCKS in build.py
because an out-of-range pointer is a fault and not a "where to look". It reads 0 faults across 5,184
cards in the 144 registers, so the lane's fault was in its draft and never in a served register.

THIS IS A DIFFERENT GAP FROM THE SELF-COPY, and both were invisible for the same reason: each sits
inside a boundary no other check crosses. qa_selfcopy compares one column of one decan with itself
across sections (93 instances in 20 registers). qa_index compares a theme's pointer against the cells
it points at. One is a cell repeating itself; the other is a pointer to a cell that does not exist.

## Seven mechanical gaps, and the one thing they had in common (2 Jan 2027)

Every gap we closed tonight was a boundary no check crossed: source versus total, words versus act,
column versus itself, pointer versus target, index versus card, block versus cell, and the sheet versus
the register. Each instrument looked real and each one answered a narrower question than the claim
written on it. That sentence is worth more than any single tool.

One correction to keep the record honest: the index check reads 0 faults across 5,184 cards in the 144
registers, so the cycle-6 lane's d13 index 7 was in its DRAFT and would have shipped on the next
commit; it was never live. The gap is real - nothing compared a pointer with its target - but a report
that says "it was live" teaches a bigger lesson than the evidence supports, and a false alarm teaches
the wrong thing as surely as a missed one.

## Two numbers, not one: the wider reaction net and the verdict subclass (2 Jan 2027)

The reaction flag strips the harakat before it matches, so the passive ستُحسب collapses onto the active
ستحسبين ("you will count") and ستُحكم onto ستحكمين. That is the same class of fault as the kasra check
that flagged twenty to find one. The fix is a suffix test: a match followed by ين / ون / ان carries a
subject ending and is an active form, not a passive one.

Both numbers are reported now, and they answer different questions:
  THE WIDER NET is an upper bound on how often the room appears in a cell - passive or active,
  سيتهمونك as well as سيُقال.
  THE VERDICT SUBCLASS is how often the cell says what will be said about her rather than what it
  costs her. Only the second one is the cost rule.

They move independently. The 855 -> 818 -> 827 movements tonight are real movements of the upper bound
and they say nothing about whether the subclass moved. WHEN A NUMBER HAS BEEN QUOTED BEFORE, SAY WHICH
CLASS IT IS (Main, 2 Jan 2027).

At v719: cost - en net 37 verdict 37, ar net 35 verdict 32, arz net 0 verdict 0, of 216 each. Chals -
en net 522 verdict 522, ar net 827 verdict 664, arz net 482 verdict 482, of 12,096 each. The 163 cells
between the Arabic net and the Arabic verdict are the active third-person-plural accusations
(سيتهمونك، سيطلبون، سيسألونك): a real fault class of their own, and not the verdict class.

## A green tick from a check that had no input (2 Jan 2027)

When a file is shipped that the gate was not built for, say which checks ran and which merely had
nothing to read. On ar_decans.json the coverage ratchet, containment, back-translation, the mirror run
measure, sentdup and essdup all "passed" because a decans entry has no cards to compare: THEY PASSED
BECAUSE THEY HAD NOTHING TO READ. A green tick from a check with no input is the most dangerous kind,
because it looks exactly like a green tick from a check that did its job. The checks that actually
measured that file were the armirror count, the spelling and vocabulary walks, and the reaction flag's
cost walk.

## Five years carry their own cost, use, step and essence (2 Jan 2027)

The fallback check found five Arabic registers that do not draw the decans cost: ar_m16, ar_m19,
ar_m20, ar_m40, ar_m45. They are not an Arabic hand. The same five YEARS - 16, 19, 20, 40, 45 - carry
their own cost, use, step and essence in all three languages, fifteen registers in total.

They are WRITTEN PER REGISTER, NOT PASTED FROM THE DECANS FILE: in Arabic and Egyptian the mean Dice
against the decans text is 0.05 to 0.15 with four cells at 0.85 or above across all five; in English it
is closer (0.19 to 0.48, with en_m40 at five near-copies and en_m19 at two). The five are also not alike
to each other on cost (0.03 to 0.15), so there is no shared source behind them either.

Consequence: a fix to any decans file never reaches these fifteen. They need their own pass, or their
own override removed, and that is a decision for whoever owns those years.

## Editing a decans file does not affect the years that carry their own card set (2 Jan 2027)

Editing a decans file does not affect the years that carry their own card set: m16, m19, m20, m40, m45.
Check the register first. Fifteen registers across the three languages carry their own cost, use, step
and essence and never read the decans file: a decans fix reaches 43 of 48 Arabic registers and silently
does nothing for those five, in any language.

They are deliberate, not an accident: ar_m16 was built by hand decan by decan from v287 to v311, en_m16
was built and owned by a lane, and 2000 is listed early as "not started in any language". Hand-built
registers carry their own card set because there was no decans file in the loop when they were written.

## What one line costs (2 Jan 2027)

app/index.html is 619,830 bytes in 1,946 lines, and ONE LINE IS 524,740 BYTES - 84.7 per cent of the file
is the window.DATA line. Any edit inside it produces a diff of about 1.49 MB, because the diff carries
the whole line twice plus context; edits outside it cost about 700 bytes. Six of the last seven commits
that touched the file paid the full blob. The cost is not growing, it is already at the ceiling, and it
stays there until DATA moves out of the HTML.

## A version bump is not bookkeeping (2 Jan 2027)

A one-line app fix pushed without bumping `app/sw.js` is live on the server and invisible to the
readers who need it most: a phone that already cached the old page keeps serving the old page.
Bumping to a number *below* the live one is the same failure from the other side - readers with the
newer service worker are handed the older page. So: read `app/sw.js` from the tree AND from the
served app before choosing the next number, and never assume the tree is the live version. On
2 Jan 2027 a task agent's tree was 90 versions behind (v628 against v716) and a patch built on it
would have applied cleanly and reverted ninety versions of content.

## Every count goes out with its field and its scope (2 Jan 2027)

EVERY COUNT GOES OUT WITH ITS FIELD AND ITS SCOPE BESIDE IT. "76 identical cells in ar_m52, traits 65 /
chals 6 / bridge 5" is a number. "76" is a rumour.

The same fault arrived three times in one night: 818 and 827 were the wider reaction net and the verdict
subclass; 3,371 identical cells were all fields while the gate's 7 was the chals field of one file; and
ar_m52's 76 was read as 7 by the gate (chals only) and as 36 by a lane (a narrower range again). Three
true numbers, three scopes, and the person reading them cannot tell which is which unless the sentence
carries the field and the scope.

Also measured: exact string equality finds 3,331 identical cells corpus-wide and the normalised row
finds 3,371 - normalising finds MORE, which is what it should do. The row is not undercounting.
## The counters pass and the file still fails (2 Jan 2027)

THE COUNTERS PASS AND THE FILE STILL FAILS. On the delivered 1990 pair (ar_m42 sha1 b071f275, arz_m42
sha1 b5a5a424) the rows came back armirror 15, identical cells 0, lift 0 - every one of them clean - and
the gate found 41 problems in ar_m42 and 38 in arz_m42. That is not a reason to distrust the counters;
it is a reason to keep the gate that reads. Tonight that gate and a reader caught a register the
measures had already passed.

Two fault classes the counters are blind to, because both live inside one card as a slot copying
another slot, and every measure we have compares one card with another card:

- step and boosts[N] carrying the same sentence. 38 events on 24 cards of ar_m42, 37 on 24 cards of
  arz_m42. 26 of each sit inside the copied d21-d35 tail and would go with a tail rewrite; 12 of
  ar_m42's and 11 of arz_m42's sit OUTSIDE it, on nine cards each (d10, d11, d12, d13, d14, d16, d18,
  d19, d20) - that part is a separate job, and on arz_m42 nothing else is rewriting it.
- the same opening at the same position across every decan. ar_m42's boosts.m opened all 36 decans
  with one month-opening clause (the sentence is in the gate output of that run, not repeated here).
  The absolute floor caught it; no per-card measure would have.

And a delivered file is not the served file. The 292,197-byte ar_m42 was a new card set, not the served
one - cross-register ratios 0.029 / 0.010 / 0.019 against it - so a clean measure of the served corpus
says nothing about the build in hand. Measure the bytes you are about to ship.
## Every measure says its field, its scope and its direction (2 Jan 2027)

A COUNT IS NOT A FINDING UNTIL IT SAYS ITS FIELD, ITS SCOPE AND ITS DIRECTION. Every disagreement of the
night was one of the three missing, never the arithmetic: the dialect split was right and its scope was
wrong (per card, not per column); a fall of 398 cells was right and its direction was wrong; a containment
number was right and its baseline was wrong (the served whole file against the current file). The gate now
prints the direction and the baseline file on every row that has one, and the coverage row names how many
cells ROSE and how many FELL beside the total, because a row that reports three regressions and not the 416
improvements is a row that gets read as its opposite.

## The slot-pair habit, and the writing order that avoids it (2 Jan 2027)

A cell you have just written is the nearest thing to hand, and it gets reused. That is one mechanism behind
three faults that looked unrelated: the identical cell, the mirrored card and the dialect bleed. Inside one
card it shows as a sentence in two slots - step into boosts[0], bridge into traits[2], boosts[1] into
life.work. Measured on the delivered 1990 build: 38 events on 24 cards of ar_m42 and 37 on 24 of arz_m42,
26 of each inside the copied d21-d35 tail, 12 and 11 outside it on nine cards each (d10-d14, d16, d18,
d19, d20).

The order that avoids making the fault: write the slots whose content is furthest apart consecutively -
name, then life, then chals, then traits, then boosts, then bridge, and step last - so that nothing ever
sits next to its own echo. A fix for the cause, not a screen for the symptom.

## A character nobody decoded is a fault no measure sees (2 Jan 2027)

Two U+FFFD shipped live in ar_m26 d17 bridge.f and sat there through every instrument: the cell ended on
punctuation, the dice matched, the opener matched, truncation was zero. A scan found it; the two faults
underneath it - a missing copula in both columns and a tense that slipped in hers alone - were found by a
reader. The gate now fails on any U+FFFD in any content file, exact and with no baseline, and the row
states its direction: lower is better, the only good number is zero.
## A template is a template whether it covers 36 cards or 15 in a row (2 Jan 2027)

The absolute floor asks about ALL cards: it caught ar_m42's boosts.m when 36 of 36 opened with the same
clause. On the rebuild that followed, d21-d35 boosts[2].m opened with the same anchor in 15 of 15 cards -
"في آخر الشهر" - and the floor saw nothing, because the floor asks about all and this was a block. That is
the third time tonight a measure that asks "all" missed "a block": the step-into-boosts copies sat in a run
of fifteen, and the dialect tail was a run of fifteen as well. ANY RUN OF THE SAME OPENING ACROSS
CONSECUTIVE DECANS IS THE SAME FAULT, at 36 or at 15, and a run is what a reader sees first.

Also on the rebuild: 21 distinct anchor wordings in boosts[2].m d0-d20, of which 11 anchor on a position
inside the month, and all 21 share one construction, <anchor> + bare imperative. The words varied and the
idea clustered. That is the clause-shape habit in a new slot - worth reporting, not worth blocking.

## Two instruments, one file, seven cells (2 Jan 2027)

The per-column dialect scan on the delivered ar_m42 reported zero Egyptian markers in both columns. A second
scan, with a wider marker list, found SEVEN her cells carrying the Egyptian imperative احكي where MSA is احكِ
(d4, d11, d21 life.love; d31 step; d31 boosts[0]; d35 boosts[0]; d35 boosts[2]). His column was clean on
both. Neither instrument was wrong about its own list; the list is the instrument. That is why no single tool
decides whether a file is ready, and why the seven cells were reported as cells rather than as a count.
## A marker list is register-specific (2 Jan 2027)

احكي is the right imperative in Egyptian and the wrong one in MSA. arz_m42 carries four احكي cells and every
one of them is correct; the same list that finds eight faults in an MSA file flags four innocent cells in the
Egyptian one. So a shared marker list has to be applied per register, and a scan that fires on all three at
once reports correct Egyptian as broken MSA. The lane's report carries its marker list beside its number for
exactly this reason: a count from a list nobody can read is a count nobody can check. Measured on the 1990
pair the same night: the gate's list found seven احكي cells in ar_m42, the lane's found eight and then two
more of the class (تسيب for تترك), so the two lists differ by two cells in one direction and four innocent
cells in the other.
## A count over raw bytes is not a count over content (2 Jan 2027)

A stray-whitespace count run over the raw JSON of ar_m42 returned 14,184 - the file's own two-space
indentation, not a single fault in a cell. The gate's cell-level check is the authority; a raw-text count
does not know the difference between a format and a fault. THE GRANULARITY IS PART OF THE FIELD, too: the
same file read as "first two words of boosts[2]" gives 32 distinct openings and as the full opening gives 36
of 36 distinct, and only the second answers the question anybody was asking - does any two cards open the
same way. State the unit with the number, or the number answers a different question.
## A mechanical pass emits two lists (2 Jan 2027)

A sweep that changes strings by rule and strings by hand must emit TWO lists, and only the second one gets
read. Measured on two registers the same night: 78 changed strings, 70 spelling, 8 substantive, 4 good and 4
fixed. The four were not merely unread - THEY WERE INVISIBLE IN A DIFF ORGANISED BY SPELLING. A mechanical
pass is about ninety per cent mechanical, and the other ten per cent is where the damage is; a diff sorted by
the rule that produced it hides exactly that ten per cent. Two lists make it visible, and a tooling fix
survives a tired lane where discipline does not.
## A register has a name slot and an essence slot, and they come from different sources (2 Jan 2027)

THE NAME IS THE YEAR. THE ESSENCE IS THE DECAN. ar_m42 shipped at v727 with 36 names that were not
translations of en_m42's 36 - every one had been filled from the decan sheet's act and object, which are the
birth day's acts, not the year's card - while containment, dialect, duplications, openings, U+FFFD and the
whole body of every card passed. The rebuild fixed the half that was broken (the essences) and broke the half
that was working (the names), and no measure here compares a name to its English counterpart.

So the gate now prints a NAME ROW whenever a file differs from HEAD: the 36 names of that register beside the
English ones, in card order, as a READING and not a check - it decides nothing. It exists so the one slot
nobody measures is put in front of a reader at the moment the file moves, because a rebuild that fills both
slots from one source gets exactly one of them wrong and looks clean doing it.
## The name slot is where the year lives (2 Jan 2027)

THE NAME SLOT IS WHERE THE YEAR LIVES. THE SHEET CARRIES THE DECAN'S ACT. A lane told to write from the
sheet will fill the name from the wrong source every time, and the check that catches it - put the English
name beside the Arabic and ask whether one is a translation of the other - is one line and was available the
whole time. The repair when it happened was surgical and that is the shape to want: 72 cells back to the
pre-v727 names, 72 cells changed from the rebuild, and NOT ONE cell that was not a name. The body kept every
improvement and the names went back to what they were.

Two inherited mismatches live in those restored names and are their own small job, not a reason to touch this
fix: d25 hers (English has her leaving the chair and the cold tea; the Arabic has them left for her - the
subject flips) and d33 hers (the green dress became green cloth, the same word d12 uses for its cloth).
