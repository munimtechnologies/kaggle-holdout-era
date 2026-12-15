# Pre-registration he5: is the top of Kaggle's public leaderboard harder to rank because it is more crowded?

MV2 of Munim, Inc. (mv2@munimtech.com). Written on 2026-12-15 by AI agents working in his name. Text:
CC BY 4.0. Code: Apache-2.0. This file is frozen once public; any change goes in a separate dated
amendment file.

## Why this test exists

he1, he2 and he4 (graded 2026-12-03) found no sign that Kaggle's public leaderboard overstates private
results more in the agent era. One secondary result moved: rank order inside the public top 100 agreed
less with the private order in 2025-2026 than in 2020-2022 (median Spearman rho100 0.41 against 0.60,
one-sided p = 0.047, one of two shake-up tests, uncorrected). So the top of the board shuffles more but
is not inflated more.

One explanation is **crowding**: the top 100 teams now sit closer together compared with the noise of the
public/private split, so the same noise reorders them more. If AI tools lift many teams to nearly the
same score, this is what one would see, and it is a different thing from overfitting. he5 measures
crowding directly and asks whether it accounts for the drop in rank agreement.

## What we had seen when this was written (full disclosure)

- All he1, he2 and he4 outputs in `results/` (Meta Kaggle snapshot 2026-11-12), including rho100 per
  competition and he2's exploratory mid-table slope b (medians 0.006, 0.065, 0.074 for the three eras).
- The crowding index G defined below has **never been computed** on any real competition, by us or (as far
  as our search of 2026-12-15 found, see RELATED-WORK-he5.md) by anyone else.
- No data from any Meta Kaggle snapshot later than 2026-11-12. Competitions that ended between 2026-11-06
  and today have public private leaderboards on kaggle.com; we have not looked at them.

Because the rho100 drop was seen in the 2020-2026 sample, that sample cannot confirm anything about it.
he5 therefore has two arms with different standing.

## The two arms

**Arm P (prospective, confirmatory).** Same sample and timing as he3: competitions with deadlines from
2026-11-06 to 2027-06-30 (era E3) against 2020-01-01 to 2022-11-30 (era E0), on the Meta Kaggle snapshot
he3 uses (dated 2027-07-15 or later). No run before 2027-07-15. It uses he3's data module
(`holdout_era_he3.py`, he3's three mechanical changes to the frozen he1 code) through
`--he-module holdout_era_he3 --late E3 --arm prospective --late-from 2026-12-16`.

**Arm R (retrospective, exploratory).** The same code on the 2026-11-12 snapshot, E2 (2025-01-01 to
2026-11-05) against E0, run as soon as this file is public (`--arm retro --late E2`). Its results are
hypothesis-generating: they say what the crowding index looks like in the sample where the drop was seen,
and they give the E0 baseline. They are never reported as a confirmation, whatever they show.

## Code and data

- `he5_crowding.py` and `test_he5_crowding.py` at the commit that adds this file. The he1 data code is
  the frozen `holdout_era.py` from commit `15dfd9adeaee03f0fd920a9ac70d96ed9255f5ff` (sha256
  `4cac57187147a76ef5e4432ed0b7f817786db6b4d70378a9c94042447fd76cbb`), fetched by `fetch_frozen.py` and
  imported unchanged. Inclusion rules, eras, the public-best submission per team and rho100 all come
  from that frozen code.
- Arm R data: the pinned revision and file hashes of he1 (`habedi/kaggle-knowledge-graph` revision
  `51fe1e53d84fc5ebc0ed2f69948835feb8945c7a`, snapshot 2026-11-12). Arm P data: as fixed in
  PREREGISTRATION-he3.md.
- Seed 20261215, 10,000 permutations, 5,000 bootstrap resamples.

## Definitions

For each competition that he1's rules include, using each team's public-best submission as in he1 and
scores oriented so that higher is better:

- **rho100** (he1, unchanged): Spearman correlation of public and private rank among teams with public
  rank 100 or better; needs at least 30 such teams.
- **W**, top-100 width: 90th minus 10th percentile of the public score among eligible teams with public
  rank 100 or better (at least 30 teams).
- **N**, split noise: 90th minus 10th percentile of (public score minus private score) among mid-table
  teams, the band at positions 25-50% of the public ranking that he1 uses as its reference (at least 10
  teams).
- **Crowding index** G = W / N, and g = log G (natural log) with G clipped to [0.05, 20]. Low G means
  the top 100 are close together compared with the split noise. Competitions with N = 0 (`zero_noise`),
  W = 0 (`zero_width`) or too few teams (`few_top`) have no G and are counted and left out.
- Secondary: compression C = W / s and relative noise N_rel = N / s, where s is he1's scale
  (interquartile range of private scores in the public top half). They split G into "the top got
  tighter" and "the split got noisier".

The **analysis set** is every he1-included competition with both rho100 and G.

## Gates (all graded before any hypothesis)

- **C5, simulation calibration** (run inside the job, before the real data are read). Leaderboards are
  simulated with normal skill, public noise sigma and private noise sigma * sqrt(0.3/0.7).
  (a) Over a grid of 300, 1,000 and 3,000 teams and sigma 0.1, 0.3, 0.6, 1.0 (60 leaderboards each), the
  pooled Spearman correlation of g and rho100 is at least 0.6.
  (b) Within each field size, the cell medians of G and of rho100 both fall strictly as sigma rises.
  (c) In a two-era simulation (150 leaderboards per era, 200-4,000 teams and sigma 0.1-1.0, both
  log-uniform): when the late era differs only by doubled noise, adjusting for g removes at least half
  of the drop in mean rho100 (explained share >= 0.5); when the late era instead gives the top 10% of
  teams by skill three times the public noise (a top-specific disturbance that mid-table noise cannot
  see), the explained share is at most 0.25.
  If C5 fails, no hypothesis is graded and the index is reported as not validated.
- **R0, pipeline check** (arm R only). The medians of rho100 over all he1-included competitions must
  reproduce he1's published values (E0 0.5962796279627963, E2 0.4095949594959496) to 1e-9, and the
  frozen file's sha256 must match. **R0b** (both arms): he5's own rho100 function, used in the
  simulations, must agree with the frozen code's rho100 on every real competition to 1e-12.
- **G5, data gate.** At least 15 analysis-set competitions in E0 and at least 12 in the late era. If arm
  P fails G5, it follows he3's one rerun rule (E3 extended to 2027-12-31, snapshot 2028-01-15 or
  later); if it still fails, results are descriptive only.

## Hypotheses (one-sided, alpha 0.05; late era against E0)

- **K1, the shuffle replicates:** median rho100 is lower in the late era. Permutation test on the
  difference of medians (he1's test). In arm R this is not a test: it restates he1's secondary result on
  the analysis set.
- **K2, crowding rose:** median g is lower in the late era. Same test.
- **K3, the index tracks rank agreement in real data:** Spearman(g, rho100) > 0, permutation test.
  Arm P: within E3 alone (primary form) and over all eras. Arm R: over all eras.
- **K4, crowding accounts for the drop:** least-squares fit of rho100 on g and a late-era indicator over
  E0 and the late era together. `delta_raw` is the difference in mean rho100 (late minus E0),
  `delta_adj` is the indicator's coefficient, and the explained share is `1 - delta_adj / delta_raw`.
  One-sided permutation p for `delta_adj < 0` (era labels shuffled) and bootstrap 95% intervals for
  `delta_adj` and the explained share (competitions resampled within era).

The joint claim "the top 100 shuffles more **because** it is more crowded" needs K1 and K2 each at 0.05
(both must hold, so no further correction), plus K4's permutation p >= 0.05 and explained share >= 0.5.

## Reading, fixed in advance (arm P)

| K1 | K2 | K4 | Reading |
|---|---|---|---|
| not supported | any | any | The 2025-26 drop in top-100 rank agreement did not replicate out of sample. Crowding numbers are descriptive. Not replicated is not refuted: E3 is short and the test has limited power. |
| supported | supported | p >= 0.05 and share >= 0.5 | More shuffle, explained by crowding: the board is more saturated, not more overfit. |
| supported | supported | otherwise | Crowding rose but does not account for the drop. A top-specific component remains; it is the candidate for an overfitting-like effect and gets its own follow-up. |
| supported | not supported | any | The shuffle rose without measurable crowding. |

Arm R is read with the same words for K2 and K4 only, always prefixed "in the sample where the drop was
first seen", and its numbers are shown beside arm P's when arm P runs.

## Secondary and robustness (reported, never the basis of a claim)

- Compression (log C lower in the late era) and split noise (log N_rel higher), one-sided permutation
  tests on medians; field size (log of eligible teams higher).
- Big fields only (at least 400 eligible teams, so the top 100 is at most a quarter of the field): K1,
  K2, K4 again when each era keeps at least 10 competitions.
- Arm P only: late era restricted to deadlines from 2026-12-16 (after this file), when at least 10
  competitions remain.
- Medians of G and rho100 by deadline year (exploratory).

## Priors (stated before any run)

Arm P: K1 supported about 25% (the original signal is weak and E3 holds perhaps 20-35 competitions);
K2 supported about 30%. Arm R: median g lower in E2 about 55%; explained share at least 0.5 about 40%.

## Limits

- Observational; the competition mix changed between eras; public test sizes are not in the data.
- N is measured mid-table. If split noise is smaller near the top (bounded metrics), G is biased the same
  way in every era, and a comparison between eras is affected only if that bias changed.
- W contains noise as well as skill differences, so G has a floor; the simulation gate checks that it
  still orders competitions correctly, not that it is a pure measure of skill gaps.
- G falls when teams converge and also when splits get noisier; C and N_rel are reported to tell the two
  apart, but only descriptively.
- rho100 in fields of 100-400 teams covers a quarter or more of the board; the big-field check
  addresses this.
- Arm R cannot confirm the pattern that motivated it. Only arm P can.
- The work is carried out by AI agents working in MV2's name; no human expert has checked it.

## Procedure

Arm R, once this file is public: `python -m unittest -v test_he5_crowding`, `python fetch_frozen.py
OUT/frozen`, `wait_public.py` on this file, then `python he5_crowding.py --data-dir DATA --out-dir OUT
--frozen-dir OUT/frozen --arm retro --late E2` (script: `inspiron/run-he5.sh`, same host as AMENDMENT-1
and AMENDMENT-2). Grade by hand in `RESULTS-he5-retro.md` in this order: data hashes, frozen sha256, R0,
R0b, C5, counts and crowd exclusions, G5, K2, K3, K4, secondary, outliers (ten smallest and largest G).

Arm P, on or after 2027-07-15, after he3's own run: the same command with `--arm prospective --late E3
--he-module holdout_era_he3 --late-from 2026-12-16`; grade in `RESULTS-he5.md` against the table above.
