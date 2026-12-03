# Results he4: the Playground Series trend test

MV2 of Munim, Inc. (mv2@munimtech.com). Graded by hand on 2026-12-03 against
[PREREGISTRATION-he4.md](PREREGISTRATION-he4.md) (commit `70f9a44`, 2026-11-18) by AI agents working in
his name. No human expert has checked this grading yet. Text: CC BY 4.0.

**Verdict: R1 (primary) not supported.** In Kaggle's monthly Playground Series, which held the
competition format roughly fixed from 2020 to 2026, noise-adjusted excess optimism X did not rise
significantly with the deadline date (Spearman 0.150, n = 88, one-sided p = 0.080). The weak positive
trend disappears, and changes sign, once the 2021-2022 Tabular Playground format is dropped (season 3
onward: Spearman -0.076, p = 0.72). R2 is also not supported. Reading, as fixed in advance: **no sign of
growing excess optimism, even where the format was held fixed.** Our stated prior was about 25% for R1.

## Conditions for grading

- he2's data check passed (three files match the pre-registered sha256 values; snapshot 2026-11-12).
- he2's calibration gate C0 passed, so R1 and R2 are graded and are not just descriptive.
- Input: the run script copies `he2_competitions.csv` and `he2_calibration.json` unchanged from the he2
  output (`cp`, `inspiron/run-he124.sh`). The copy has the same size as he2's file (131,142 bytes).
  he4 recorded the input's sha256 as `f9899d05...c141`. We did not recompute it by hand.
- `he4_playground.py` sha256 `c419b347...49bc`, the file committed once in `70f9a44`. Unit tests passed
  (8 tests, rc 0). Analysis 41 s.

## Gate G4: pass

88 included Playground competitions (>= 30): E0 26, E1 39, E2 23 (>= 10 each). Deadlines run from
2020-05-11 to 2026-10-31. The counts match the Playground rows of he1's group table (E0 25 + 1, E1 39,
E2 23).

## Tests

| Test | n | Spearman / difference | One-sided p | Verdict |
|---|---|---|---|---|
| **R1** X vs deadline (primary) | 88 | 0.150 | 0.080 | not supported |
| (a) without time-shifted episodes (none were flagged) | 88 | 0.150 | 0.080 | same |
| (b) X_raw vs deadline | 88 | 0.162 | 0.065 | not significant |
| (c) season 3 onward (deadlines from 2023-01-01) | 61 | -0.076 | 0.725 | opposite sign |
| **R2** median X, E2 vs E0 | 26 / 23 | 0.065 vs 0.045: +0.020 (95% CI -0.064 to +0.302) | 0.296 | not supported |
| R3 O vs deadline (descriptive) | 88 | 0.133 | 0.104 | - |

## Exploratory (ungraded)

Median X (and O) by deadline year among Playground competitions: 2020 -0.550 (n 1), 2021 0.057 (14),
2022 0.003 (12), **2023 0.353 (25)**, 2024 0.092 (13), 2025 0.006 (12), 2026 0.310 (11). Median O
peaks in 2023 at 1.64. The 2023 bump falls in Playground season 3, with its small synthetic datasets,
before agentic tools were widespread. 2025 is close to 0.

## Files

`results/he4_results.json` (the input table is `results/he2_competitions.csv`).

## Limits

These are the pre-registration's limits: the Playground format still changed (data sizes, metrics,
public-split shares), it awards no medals, and a trend can also come from other changes over the same
years. 88 competitions give limited power: R2's interval allows a rise of up to about 0.3 in median X.
Carried out by AI agents working in MV2's name; no human expert has checked it yet.
