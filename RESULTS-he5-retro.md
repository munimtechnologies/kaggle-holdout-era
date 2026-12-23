# RESULTS he5, arm R (exploratory): crowding index on Meta Kaggle 2020-2026

Graded by hand on 2026-12-21 against `PREREGISTRATION-he5.md` (commit c3a94c6, 2026-12-15T18:15Z;
public sha256 fb0bd226...c3b5, checked by the job before analysis). Run: Linux CPU machine, commit
c3a94c6, started 2026-12-15T22:21:37Z, finished 22:39:21Z, `DONE.txt` = OK, analysis 1,022 s,
peak memory 0.75 GB. Outputs: `results/he5_results.json`, `results/he5_calibration.json`,
`results/he5_competitions.csv`, `results/run-he5/`.

**Arm R is exploratory.** It re-uses the sample where the top-100 drop was first seen (he1 secondary,
2026-12-03). The pre-registration says its results are "never reported as a confirmation, whatever
they show". The confirmatory arm P runs on competitions ending 2026-11-06..2027-06-30, on a snapshot
taken on or after 2027-07-15.

## Short answer

In the sample where the drop was first seen:

- The index works. Gates C5, R0, R0b and G5 all passed. The crowding index g tracks top-100 rank
  agreement strongly in real competitions (K3: Spearman 0.779 over 233 competitions; 0.773 within
  2025-26 alone; both p < 0.001), close to what the noise-only simulation predicts (0.934).
- Crowding did **not** measurably rise (K2): median g 0.274 (2020-22) -> -0.278 (2025-26), the
  expected direction, one-sided p = 0.077.
- Crowding does **not** account for the drop by the pre-registered bar (K4): explained share 0.489
  (bar >= 0.5), era effect after adjusting for g -0.051 (p = 0.116). The 95% bootstrap interval for
  the share is -1.17 to 2.35, so the data cannot tell "none" from "all".
- Pre-registered verdict: **crowding account not supported** (`crowding_account_supported: false`).
  The measurement is too noisy to decide; arm P decides.

## Grading, in the pre-registered order

| Step | Pre-registered rule | Result | Pass |
|---|---|---|---|
| Data hashes | 3 parquet files of habedi/kaggle-knowledge-graph @ 51fe1e5, sha256 as pre-registered, manifest 2026-11-12 | all 3 `matches_prereg` and `matches_manifest` true; snapshot 2026-11-12 | yes |
| Code hashes | he5 code from commit c3a94c6 (the pre-registration commit); frozen `holdout_era.py` sha256 4cac5718...6cbb from he1 commit 15dfd9a | `RUN-INFO.txt`: run at c3a94c6, holdout_era.py 4cac5718...6cbb; `frozen.json` commit 15dfd9a; 19/19 unit tests OK before analysis | yes |
| Pre-registration public | public file equals local file | sha256 fb0bd226... both; seen 22:22:10Z, before analysis | yes |
| R0 | he1 rho100 medians over all 257 included: E0 0.5962796279627963, E2 0.4095949594959496 (1e-9) | identical to all digits | yes |
| R0b | he5 rho100 = frozen rho100 on every competition (1e-12) | 322 compared, max abs diff 0.0, 0 None mismatches | yes |
| C5a | pooled Spearman(g, rho100) on 12 simulated cells >= 0.6 | 0.934 | yes |
| C5b | cell medians of G and rho100 strictly fall with noise, each field size | 300: G 4.35>1.57>0.99>0.74, rho 0.96>0.78>0.51>0.33; 1000: 3.21>1.13>0.67>0.56, 0.93>0.67>0.45>0.27; 3000: 2.59>0.94>0.57>0.46, 0.90>0.62>0.38>0.22 | yes |
| C5c | explained share >= 0.5 under noise-only crowding; <= 0.25 under top-specific noise | 0.799; -1.323 | yes |
| Counts | he1-included 257 -> minus crowd exclusions 24 (zero_width 20, zero_noise 4; few_top 0) = 233 | E0 95, E1 87, E2 51 (sum 233) | consistent |
| G5 | >= 15 in E0 and >= 12 in late era | 95 and 51 | yes |

Hand checks on the gates:
- Calibration seed is 20261315 = SEED + 100, as written in the committed code (`calibrate(seed=SEED + 100)`).
- Before the run I estimated, with a toy normal model at 2,000 teams, G about 2.9 / 1.0 / 0.6 / 0.45 and
  rho100 about 0.95 / 0.72 / 0.44 / 0.26 for sigma 0.1 / 0.3 / 0.6 / 1.0. Interpolating the 1,000- and
  3,000-team cells gives about 2.9 / 1.03 / 0.62 / 0.51 and 0.92 / 0.65 / 0.41 / 0.25: close, so no sign
  of a bug. My pure-noise share guess (0.85-0.95) was a little above the simulated 0.80.
- OLS identity delta_raw = delta_adj + slope x (mean g late - mean g early) holds in every block:
  real data -0.0505 + 0.1472 x (-0.0932 - 0.2356) = -0.0989 (reported -0.0989); big fields
  -0.0460 + 0.1478 x (-0.0932 - 0.1650) = -0.0841 (reported -0.0841); simulation pure
  -0.0441 + 0.3925 x (-0.2500 - 0.1969) = -0.2195; top-specific -0.2639 + 0.3590 x 0.4186 = -0.1136.
- Explained share 1 - (-0.05051 / -0.09889) = 0.489 (reported 0.48925).
- Median g = ln(median G) in each era (odd n): ln 1.3155 = 0.2742; ln 0.6044 = -0.5035; ln 0.7576 = -0.2776.

Crowd exclusions by era (counted from `he5_competitions.csv`, he1-included rows only):

| Era | he1-included | zero_width (W = 0) | zero_noise (N = 0) | analysis set |
|---|---|---|---|---|
| E0 2020-22 | 103 | 6 | 2 | 95 |
| E1 2023-24 | 94 | 5 | 2 | 87 |
| E2 2025-26 | 60 | 9 | 0 | 51 |

Clipping of G to [0.05, 20] touched 39 of 233 (16.7%, as reported): 14 at the floor (E0 8, E1 4, E2 2)
and 25 at the ceiling (E0 12, E1 8, E2 5). Clipping cannot change the median tests (K1, K2); it bounds
g in the K4 regression.

## Hypotheses

| Test | Rule (one-sided, alpha 0.05) | 2020-22 (n 95) | 2025-26 (n 51) | p | Reading (arm R) |
|---|---|---|---|---|---|
| K1 rho100 lower | not a test in arm R; restates he1 on the analysis set | 0.640 | 0.461 | 0.100 | on the 233 with an index, the drop is smaller and not significant (he1 on all 257: 0.596 -> 0.410, p 0.047) |
| K2 g lower | median g lower in late era | 0.274 | -0.278 | 0.077 | not supported: crowding did not measurably rise |
| K3 g tracks rho100 | Spearman > 0, all eras pooled | 0.779 (n 233) | 0.773 (late only, n 51) | 0.0001 | supported |
| K4 crowding explains drop | share >= 0.5 and adjusted p >= 0.05 | delta_raw -0.099, delta_adj -0.051 | | 0.116 | share 0.489 < 0.5: not supported |

Joint reading (pre-registered wording, prefixed as required): **in the sample where the drop was first
seen**, crowding did not measurably rise, and crowding does not account for the drop by the
pre-registered bar. About half of the mean fall in rho100 lines up with the fall in g, but the
interval on that share (-1.17 to 2.35) is far too wide to say whether crowding explains none, some
or all of it.

My stated priors for arm R: median g lower in E2 about 55% (direction right, not significant);
explained share >= 0.5 about 40% (missed narrowly, 0.489).

## Secondary and robustness (reported, never the basis of a claim)

| Measure | 2020-22 | 2025-26 | one-sided p |
|---|---|---|---|
| log C (top-100 public spread / private-score scale) lower in late era | 0.366 | -0.041 | 0.175 |
| log N_rel (mid-table noise / scale) higher in late era | -0.169 | -0.513 | 0.877 (it fell) |
| eligible teams higher in late era (median) | 1,219 | 2,722 | 0.0001 |

Fields more than doubled in size. Relative split noise did not rise (it fell, not significantly).
If the top did get more crowded, it is because the top-100 spread shrank relative to the score
scale, not because the public/private split got noisier.

Big fields only (>= 400 eligible teams; E0 84, E2 51): K1 0.606 -> 0.461, p 0.126; K2 0.096 -> -0.278,
p 0.160; K4 share 0.454, adjusted p 0.154, delta_adj 95% CI [-0.132, 0.041]. Same picture.

Exploratory, by deadline year (median G / median rho100; n): 2020 0.85 / 0.39 (24); 2021 1.86 / 0.68
(37); 2022 1.54 / 0.82 (35); 2023 0.55 / 0.48 (51); 2024 0.81 / 0.52 (35); 2025 0.93 / 0.67 (28);
2026 0.51 / 0.38 (23). Year to year the two move together; neither has a steady trend.

## Outliers (ten smallest and ten largest unclipped G in the analysis set)

Smallest (most crowded top relative to split noise): tabular-playground-series-jan-2022 0.00091,
lish-moa 0.00092, hubmap-kidney-segmentation 0.0055, covid19-global-forecasting-week-4 0.0062,
icr-identify-age-related-conditions 0.0073, tabular-playground-series-jul-2021 0.016,
child-mind-institute-problematic-internet-use 0.017, tabular-playground-series-aug-2021 0.029,
playground-series-s5e9 0.030, playground-series-s4e5 0.034. Their rho100 runs from -0.25 to 0.57;
four are negative. ICR and Child Mind Institute are among Kaggle's best-known shake-ups, which is a
useful sanity check.

Largest (top well separated relative to split noise): rsna-intracranial-aneurysm-detection 4,255,
wikipedia-image-caption 840, waveform-inversion 632, icecube-neutrinos-in-deep-ice 382,
smartphone-decimeter-2022 254, rsna-2022-cervical-spine-fracture-detection 253,
lyft-motion-prediction-autonomous-vehicles 208, image-matching-challenge-2022 179,
foursquare-location-matching 164, czii-cryo-et-object-identification 138. Nine of the ten have
rho100 >= 0.91; the tenth (smartphone-decimeter-2022) has 0.81.
These are mostly image, physics and medical tasks where mid-table public and private scores barely
differ.

## Post-hoc note (not graded; motivates an arm P sensitivity, to be pre-registered separately)

The 20 zero_width competitions are boards whose top 100 public scores are tied: integer-scored
contests (AIMO 1-3, Konwinski Prize), contests whose real scoring ran on fresh data after the
deadline (Jane Street, Mitsui, Hull Tactical, NFL Big Data Bowl 2026 and others), and Playground
boards tied after rounding. They are the
extreme of crowding, but the index cannot be computed for them, so the pre-registration left them
out. They are 15% of E2 against 6% of E0, and E2's nine have low rank agreement (median rho100 0.16).
Leaving them out therefore works against K2 and K1, which helps explain why K1 is weaker here
(p 0.100) than in he1 (p 0.047). Part of that low agreement is mechanical: with tied public scores
the order inside the top 100 is set by tie-breaks. `AMENDMENT-3-he5-tied-boards.md` (dated
2026-12-21, before any arm P data exist) adds a sensitivity check that keeps these boards at the
floor of the index (G = 0.05). It does not change arm P's primary rule.

## Limits

Observational; the competition mix changed between eras. Public test sizes are not in the data. The
index needs at least 100 public ranks and a non-zero mid-table noise band. Arm R re-uses the sample
in which the drop was found, so it cannot confirm anything. The work was carried out with AI agents
working in MV2's name, and no human expert has checked it yet.

Code Apache-2.0; text CC BY 4.0; outputs derived from Meta Kaggle (CC BY-NC-SA 4.0).
