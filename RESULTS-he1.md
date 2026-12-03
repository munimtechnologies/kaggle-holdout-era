# Results he1: public-leaderboard optimism on Kaggle, 2020-2022 versus 2025-2026

MV2 of Munim, Inc. (mv2@munimtech.com). Graded by hand on 2026-12-03 against
[PREREGISTRATION-he1.md](PREREGISTRATION-he1.md) (commit `15dfd9a`, 2026-11-17) by AI agents working in
his name. No human expert has checked this grading yet. Text: CC BY 4.0. Output tables: CC BY-NC-SA 4.0
(derived from Kaggle's Meta Kaggle).

**Verdict: H1 not supported.** Top-of-leaderboard optimism O in competitions that ended in 2025-2026 was
not higher than in 2020-2022 (difference of medians +0.036, one-sided p = 0.41, bootstrap 95% interval
-0.163 to +0.373). The pre-registered robustness checks agree. Our stated prior was about 35% for H1.

## How it was run

- Host: a Linux CPU machine (Inspiron), as fixed in AMENDMENT-1 and AMENDMENT-2; run started
  2026-12-02T14:18:27Z at commit `a6bf320`, ended OK at 14:25:02Z (`results/run/run.log`).
- `holdout_era.py` sha256 `4cac5718...cbb` (`results/run/RUN-INFO.txt`). The same hash was recorded by
  he2's `fetch_frozen.py`, which downloads the file from commit `15dfd9a`, so the code that ran is the
  pre-registered code. GitHub's history shows `holdout_era.py` was committed once, in `15dfd9a`.
- Unit tests passed before the analysis (rc 0); `wait_public.py` confirmed the pre-registration was public.
- Peak memory 0.8 GB; 78 s of wall time.

## Data check (graded first)

All three parquet files match the pre-registered sha256 values and the manifest (`matches_prereg: true`
for each), revision `51fe1e5` was used (no fallback), and the manifest snapshot is 2026-11-12 as
pre-registered. 379 competitions and 755,902 submissions were in the data; 369 benchmark teams were
skipped.

## Exclusions

| Reason | Competitions |
|---|---|
| fewer than 100 eligible teams | 25 |
| unknown metric direction | 35 |
| excluded segment | 9 |
| no separate private set (>= 90% public = private) | 42 |
| zero scale | 4 |
| deadline outside the eras | 7 |
| **included** | **257** (E0 103, E1 94, E2 60) |

379 - 122 = 257, so the counts add up.

## Gates

- **G0 (data gate): pass.** 257 included (>= 60), 103 in E0 and 60 in E2 (>= 15 each).
- **P0 (sanity): pass.** Median O over all 257 competitions is 0.184 > 0: the public top overstates its
  private result more than mid-table teams do, as selection on a noisy board predicts.

## Pre-registered tests

| Test | E0 (2020-01..2022-11) | E2 (2025-01..2026-11) | Difference | One-sided p | Verdict |
|---|---|---|---|---|---|
| **H1** median O (primary) | 0.177 | 0.213 | +0.036 (95% CI -0.163 to +0.373) | 0.408 | not supported |
| H1 stratified (Playground x code competition) | | | -0.005 (residual medians) | 0.566 | same direction as H1: none |
| H1 without time-shifted competitions (94 vs 52) | | | +0.008 | 0.484 | none |
| S ret10: share of public top 10 also in private top 10 | 0.70 | 0.60 | 0.10 lower in E2 | 0.382 | not significant |
| S rho100: public vs private rank correlation, public top 100 | 0.596 | 0.410 | 0.187 lower in E2 | **0.047** | below 0.05 |
| H2 Spearman(log submissions per team, O), all 257 | | | rho = -0.069 | 0.858 | not supported |

Reading, as fixed in the pre-registration: H1 is not supported and its interval is not tight around 0.
Its upper end (+0.37) is about twice the E0 median, so he1 alone cannot rule out a moderate rise. he2 is
the sharper test.

One secondary result crossed 0.05: **rank order inside the public top 100 agreed less with the private
order in 2025-2026** (median Spearman 0.41 versus 0.60, p = 0.047). This is one of two shake-up tests,
with no correction for multiple tests (Bonferroni over the two S tests would need p < 0.025). It is not
adjusted for noise, and top-10 retention did not change significantly. The rank-correlation drop means
the top-100 order shuffles more. It does not mean the top's scores were inflated more (H1, and he2's
noise-adjusted X, say they were not). A plausible reading, which we have not tested, is that public
splits became noisier relative to the gaps between teams. he2's exploratory slope b points the same way.

## Sanity: the ten largest O

The ten largest O values are well-known shake-up competitions, which supports the metric:

| Competition | Deadline | Era | O |
|---|---|---|---|
| mayo-clinic-strip-ai | 2022-10-05 | E0 | 39.84 |
| home-credit-credit-risk-model-stability | 2024-05-27 | E1 | 22.43 |
| amp-parkinsons-disease-progression-prediction | 2023-05-18 | E1 | 19.23 |
| nfl-player-contact-detection | 2023-03-01 | E1 | 17.68 |
| rsna-intracranial-aneurysm-detection | 2025-10-14 | E2 | 17.34 |
| leash-BELKA | 2024-07-08 | E1 | 12.38 |
| tlvmc-parkinsons-freezing-gait-prediction | 2023-06-08 | E1 | 10.86 |
| prostate-cancer-grade-assessment | 2020-07-22 | E0 | 10.85 |
| playground-series-s5e3 | 2025-03-31 | E2 | 10.69 |
| osic-pulmonary-fibrosis-progression | 2020-10-06 | E0 | 8.85 |

Because O is a median comparison, these outliers do not drive H1.

## Exploratory (ungraded)

Median O by deadline year: 2020 0.400 (n 26), 2021 0.127 (40), 2022 0.132 (38), 2023 0.302 (55),
2024 0.235 (38), 2025 0.227 (33), 2026 0.199 (27). There is no trend across the agent years.

## Files

`results/he1_results.json`, `results/he1_competitions.csv` (one row per competition, with the exclusion
reason), `results/run/RUN-INFO.txt`, `results/run/run.log`, `results/run/SUMMARY.txt`.

## Limits

These are the pre-registration's limits: the design is observational, the competition mix changed
between eras, public test sizes are not in the data, and the packaged data hold only ranked or medal
teams' leaderboard submissions. The analysis was carried out by AI agents working in MV2's name, and no
human expert has checked it yet.
