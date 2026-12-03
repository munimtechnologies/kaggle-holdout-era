# Results he2: excess public-leaderboard optimism beyond what noise predicts

MV2 of Munim, Inc. (mv2@munimtech.com). Graded by hand on 2026-12-03 against
[PREREGISTRATION-he2.md](PREREGISTRATION-he2.md) (commit `fcb5c73`, 2026-11-17) by AI agents working in
his name. No human expert has checked this grading yet. Text: CC BY 4.0. Output tables: CC BY-NC-SA 4.0
(derived from Kaggle's Meta Kaggle).

**Verdict: Q2 (primary) not supported, and the estimate points the other way.** Noise-adjusted excess
optimism X was slightly *lower* in competitions that ended in 2025-2026 than in 2020-2022 (difference of
medians -0.071, one-sided p = 0.90, bootstrap 95% interval -0.212 to +0.060). Q1 and Q3 are also not
supported. Read together with he1 (table below): **no sign that Kaggle's public leaderboard became a
worse guide to the private one in the agent era, after allowing for noise.** Our stated prior was about
20% for Q2.

## How it was run

Same run as he1 (commit `a6bf320`, Inspiron, 2026-12-02, `results/run/run.log`): unit tests rc 0;
`fetch_frozen.py` fetched he1's `holdout_era.py` from commit `15dfd9a` and recorded sha256
`4cac5718...cbb`, the same file the he1 step ran; the pre-registration was confirmed public; analysis rc
0 in 249 s, peak memory 0.75 GB. GitHub's history shows `he2_excess.py` was committed once, in `fcb5c73`.

## Data check

Identical to he1: all three files match the pre-registered sha256 values, revision `51fe1e5`, snapshot
2026-11-12.

## Calibration gate C0 (simulated leaderboards, run before the real data): pass

2,000 teams, public share 0.3, 400 leaderboards per setting, seed 20261118
(`results/he2_calibration.json`):

| Setting | median O | median X | gate: abs(X) < 0.5 x O |
|---|---|---|---|
| normal skill, no adaptivity, public noise sd 0.1 | 0.025 | -0.005 | pass (0.005 < 0.012) |
| normal skill, no adaptivity, noise sd 0.3 | 0.202 | -0.005 | pass (0.005 < 0.101) |
| normal skill, no adaptivity, noise sd 0.6 | 0.577 | +0.011 | pass (0.011 < 0.288) |
| skewed skill, no adaptivity, sd 0.3 (ungraded) | 1.359 | 1.182 | - |
| normal, everyone best of 10 (ungraded) | 0.076 | 0.001 | - |
| normal, top 10% best of 30, rest best of 3 (ungraded) | 0.464 | 0.324 | - |
| skewed, top best of 30, rest best of 3 (ungraded) | 1.435 | 1.286 | - |

X behaves as designed: under the noise-only model it stays near 0 while O grows with the noise.
Adaptivity that is stronger at the top pushes X up (0.32). As stated in advance, a crowded, skewed top
pushes X up too, with no adaptivity at all (1.18).

## Exclusions

As he1, plus **flat_mid** 17 (mid-table slope undefined): 257 - 17 = **240 included** (E0 97, E1 90,
E2 53). Per era, the flat_mid drops are 6, 4 and 7.

## Cross-check with he1

For the shared competitions, O in `he2_competitions.csv` equals O in `he1_competitions.csv` to every
printed digit. We checked 7 by hand (mayo-clinic-strip-ai 39.837, home-credit 22.430, amp-parkinsons
19.226, PANDA 10.853, playground-series-s5e3 10.691, rsna-intracranial-aneurysm 17.336,
playground-series-s6e7 6.276). Scale and the top-band medians also match. The stratum counts add up to
the E0 + E2 totals in both files (he1 163, he2 150).

## Pre-registered tests

- **G2 (data gate): pass.** 240 included, 97 in E0 and 53 in E2.
- **Q1 (existence): not supported.** X > 0 in 125 competitions and X < 0 in 115 (sign test p = 0.281);
  median X = 0.010. Next to the calibration, the real median is close to the normal noise-only value
  (about 0) and far from the skewed-null value (1.18).
- **Q2 (primary): not supported.**

| Test | E0 | E2 | E2 - E0 | One-sided p |
|---|---|---|---|---|
| **Q2** median X | 0.013 | -0.058 | -0.071 (95% CI -0.212 to +0.060) | 0.902 |
| (a) stratified (Playground x code competition) | | | -0.049 | 0.885 |
| (b) without time-shifted competitions (94 vs 50) | | | -0.074 | 0.924 |
| (c) X_raw (unclamped slope) | 0.077 | 0.022 | -0.055 | 0.847 |

- **Q3: not supported, and opposite in sign.** Spearman(log submissions per team, X) = -0.229 over 240
  competitions (one-sided p = 0.9998). Competitions where teams submitted more had *less* excess
  optimism. This direction was not pre-registered as a test, so we report it and do not grade it.

How tight the null is: the interval's upper end is +0.060. In our simulation, top teams picking their
best of 30 variants against best of 3 for everyone else gives median X = 0.32. A shift in the median of
anything like that size from E0 to E2 lies far outside the interval. Smaller shifts, or adaptivity that
affects only a minority of competitions, cannot be ruled out.

## he1 x he2 reading (fixed in the pre-registration)

| he1 H1 (O grew) | he2 Q2 (X grew) | Reading |
|---|---|---|
| not supported | not supported | **No sign that the public board became a worse guide in the agent era, after allowing for noise.** |

## Exploratory (ungraded)

- Median X by year: 2020 0.066, 2021 0.042, 2022 -0.001, 2023 0.015, 2024 0.050, 2025 -0.060,
  2026 -0.011.
- Median mid-table slope b (the share of public-score spread that looks like noise): E0 0.006,
  E1 0.065, E2 0.074; share of competitions with b > 0: 52%, 69%, 72%. Mid-table public scores carry
  more noise relative to skill in later years. This fits the drop in he1's top-100 rank correlation
  without any rise in excess optimism, but it is an after-the-fact reading.

## Files

`results/he2_results.json`, `results/he2_calibration.json`, `results/he2_competitions.csv`,
`results/run/RUN-INFO.txt`, `results/run/run.log`, `results/run/SUMMARY.txt`.

## Limits

These are the pre-registration's limits: X is exact only for roughly normal skill and noise; real
leaderboard shapes vary; the data hold about one leaderboard submission per team; and distribution shift
between public and private sets enters d. This is one snapshot and an observational comparison. he3
repeats it prospectively on competitions ending 2026-11-06 to 2027-06-30. Carried out by AI agents
working in MV2's name; no human expert has checked it yet.
