# Checking Amendment 3's promises (written 2026-12-23, before the check ran)

`AMENDMENT-3-he5-tied-boards.md` (dated 2026-12-21) promised two things before he5's confirmatory arm P
(snapshot on or after 2027-07-15):

1. **The code.** The S-ties check goes into `he5_crowding.py` as a separate, unit-tested function, in a
   commit made before 2027-07-15, and that commit leaves every primary output unchanged: run on the arm R
   data it must reproduce `results/he5_results.json` field for field, apart from the new S-ties block.
2. **The check itself.** Tied public tops (`zero_width`, N > 0) enter at G = 0.05 and flat noise bands
   (`zero_noise`, W > 0) at G = 20; boards with both W = 0 and N = 0, and `few_top` boards, stay out.
   K2 and K4 are re-run with the same seeds and permutation and bootstrap counts. S-ties is reported,
   never the basis of a claim; if it disagrees with the primary rule, the primary reading stands and the
   disagreement goes in the first paragraph of the arm P results.

## What this commit adds

- `he5_crowding.py`: one constant (`S_TIES_G`), two functions (`s_ties_table`, `s_ties_block`), one line
  in `run()` that writes their output to a new `S_ties` key, and a docstring paragraph. Nothing else
  changed. The arm P command is unchanged
  (`--arm prospective --late E3 --he-module holdout_era_he3 --late-from 2026-12-16`) and now also writes
  `S_ties`.
- `test_he5_crowding.py`: three new tests (the table rules, the block's counts and medians on a toy
  table, and that the primary analysis and the input table are unchanged by S-ties). The 19 original
  tests are unchanged.
- `check_amendment3.py` (+ `test_check_amendment3.py`): tests promise 1 **without the Meta Kaggle
  data**. It rebuilds the per-competition table from `results/he5_competitions.csv` (the arm R output),
  re-runs `analyse()` from this commit with the run's own settings, and compares all of its fields with
  `results/he5_results.json` exactly. A full re-run on the data, for the data-loading half of `run()`
  (which this commit does not touch), happens with arm P. Then it runs S-ties on arm R **for side-by-side
  display only**, as the amendment allows, and compares the result with the hand predictions below.

## Hand predictions for S-ties on arm R (from the published CSV and results, before any run)

Counted from `results/he5_competitions.csv`, he1-included rows only:

| | E0 2020-22 | E1 2023-24 | E2 2025-26 |
|---|---|---|---|
| analysis set (primary) | 95 | 87 | 51 |
| + tied tops (`zero_width`, every one has N > 0) | 6 | 5 | 9 |
| + flat noise bands (`zero_noise`, every one has W > 0) | 2 | 2 | 0 |
| S-ties set | 103 | 94 | 60 |

So S-ties uses all 257 he1-included competitions; no board has both W = 0 and N = 0.

- **K2 medians.** E0 gains 6 values at ln 0.05 and 2 at ln 20, so its median moves two places down the
  sorted list of the 95: from 0.27422 to **0.0820541647** (the 46th smallest of the 95, commonlitreadabilityprize,
  g = 0.08205416465090498). E2 gains 9 values at ln 0.05, so its median becomes the mean of the 21st and 22nd
  smallest of its 51: (-0.67534 + -0.63866) / 2 = **-0.6569994522**. The gap widens from 0.552 to
  **0.739**. The p-value cannot be done by hand; my guess is that it falls below 0.077, perhaps below 0.05.
- **K4 era means of g.** (95 x 0.235572 - 4 ln 20) / 103 = **0.1009359847**;
  (51 x -0.093165 + 9 ln 0.05) / 60 = **-0.5285499105**.

## What the tied boards are (a caution for reading S-ties, not a change to it)

Of the 20 tied tops, 11 are time-shifted contests (Jane Street 2021, MLB, Optiver 2021, G-Research,
Ubiquant, Enefit prosumers, WSDM Cup, Konwinski Prize, NFL Big Data Bowl 2026, Mitsui, Hull Tactical;
time_shifted = True in the data), 3 are the AI Mathematical Olympiad boards scored in whole problems,
and 6 are others (M5, machine unlearning, Optiver 2023, Playground S3E25, S5E3, S5E7) whose top public
scores are equal at the stored precision.
For many of them the public board is not a noisy holdout of the same task, so "most crowded" (G at the
floor) may describe how the board is scored rather than how close the teams are. Their rank agreement is
low (median rho100 -0.16 in E0, 0.16 in E2) partly by construction: inside a tie, public order is set by
tie-breaks. This is why S-ties stays a sensitivity check. The rule is not changed.

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com). Text CC BY 4.0;
code Apache-2.0.
