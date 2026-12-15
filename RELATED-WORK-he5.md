# Related work for he5 (leaderboard crowding)

By MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents working in his name. Text: CC BY 4.0.

Written on 2026-12-15, before the crowding index of PREREGISTRATION-he5.md was computed on any real
competition. It continues RELATED-WORK.md (addenda of 2026-12-02 and 2026-12-03), which is unchanged.

## What we searched (2026-12-15)

Web search, arXiv abstract pages and GitHub, with these queries: Kaggle public/private leaderboard
adaptive overfitting before and after AI coding agents; pre-registered re-tests of Roelofs et al. on Meta
Kaggle; Kaggle shake-up trend in the LLM era; public/private rank correlation, crowded top teams and
score gaps on Meta Kaggle by year; score or skill compression among top Kaggle teams with AI assistants;
leaderboard rank stability, signal-to-noise and score gaps at the top.

We found no study that measures, across Kaggle competitions and over time, how close the top of the
public leaderboard sits compared with the noise of the public/private split, and none that asks whether
that explains a change in public-to-private rank agreement.

## Closest work

- Blum and Hardt, "The Ladder: A Reliable Leaderboard for Machine Learning Competitions", arXiv
  1502.04585 (ICML 2015). On one Kaggle data set they show that the few rank changes in the top 10
  between two leaderboard mechanisms are within statistical noise. One competition; no measure across
  competitions or eras.
- Tötsch and Hoffmann, "Classifier uncertainty: evidence, potential impact, and probabilistic
  treatment", arXiv 2006.11105 (PeerJ Computer Science, 2021). For one Kaggle contest they build a probabilistic leaderboard and find that only the
  first few places are stable at that test-set size. One competition; shows the mechanism he5 measures
  at scale.
- Xu, Thomadsen, Zhang and Zhang, "SOTA or Luck? The Winner's Curse in LLM Leaderboards", arXiv
  2611.22227 (Nov 2026). For leaderboards
  of language models, resampling noise is far larger than the spacing between models inside a tier. Same
  idea (gaps against noise) on a different kind of leaderboard; not Kaggle, no era comparison.
- Roelofs et al., NeurIPS 2019. Treats rank reshuffling on Kaggle as compatible with evaluation noise
  rather than as evidence of adaptive overfitting. he5 puts a number on that noise-against-gaps ratio and
  follows it through 2020-2026 and into 2027.
- Bönisch and Losaria, "Kaggle Chronicles", arXiv 2511.06304. Plots a normalised public/private score
  discrepancy over time (their Figure 18). A score gap, not a top-of-board crowding or rank measure.
- Burtch, "The Hitchhiker's Guide to Monoculture", arXiv 2607.13077. Code on Kaggle became more alike in
  surface syntax after AI assistants spread, but not in approach. If he5 finds that the top 100 became
  more crowded, more similar code is one candidate reason; Burtch does not measure score gaps.
- "When AI Levels the Playing Field: Skill Homogenization, Asset Concentration, and Two Regimes of
  Inequality", arXiv 2603.05565. An economics model in which AI compresses skill differences, citing
  customer-support field evidence. he5 would be a direct look at such compression at the top of a
  competitive ML leaderboard.
- The community notebook "Meta Kaggle: Competition Shake-up" (J. Trotman, kaggle.com) charts rank
  changes per competition. We could not fetch it from this environment; from descriptions it is a
  per-competition shake-up chart, not a crowding index or an era test.
- `iamalif/re-test-leaderboard-overfitting` (GitHub; see RELATED-WORK.md addendum 2) still returned HTTP
  404 on 2026-12-15, and we found no preprint from it.

## What he5 adds

A crowding index defined before it was computed (top-100 public-score width over mid-table split noise),
validated on simulated leaderboards inside the job, and two pre-registered uses of it: a prospective test
on competitions ending 2026-11-06 to 2027-06-30, and a clearly labelled exploratory run on 2020-2026.
