# kaggle-holdout-era

**Has the public leaderboard on Kaggle become a worse guide to the private one in the era of AI coding
agents?** An open, pre-registered test on Meta Kaggle data from 2020 to November 2026, with a
noise-adjusted second test, a fixed-format natural experiment on the Playground Series, and a
prospective replication on competitions that have not ended yet.

By MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents working in his name. Code: Apache-2.0.

## Result (graded 2026-12-03): no sign that it did

All three pre-registered tests came back **not supported**:

| Test | What it asks | Result |
|---|---|---|
| he1 H1 ([RESULTS-he1.md](RESULTS-he1.md)) | Did top-of-board optimism O rise from 2020-22 to 2025-26? (257 competitions) | median 0.177 to 0.213, p = 0.41, 95% CI -0.16 to +0.37 |
| he2 Q2 ([RESULTS-he2.md](RESULTS-he2.md)) | Did *noise-adjusted* excess optimism X rise? (240 competitions) | median 0.013 to -0.058, p = 0.90, 95% CI -0.21 to +0.06 |
| he4 R1 ([RESULTS-he4.md](RESULTS-he4.md)) | Does X rise over time within the Playground Series? (88 competitions) | Spearman 0.15, p = 0.08; season 3 onward -0.08 |

Read together as fixed in advance: **no sign that Kaggle's public leaderboard became a worse guide to
the private one in the agent era, after allowing for noise.** This is a field replication of Roelofs et
al. (2019) on 2020-2026 data. It is consistent with the compression account of Bertran, Roth and Wu
(2026). We found no field-level counterpart of the public-score chasing that lab studies of coding
agents report (where, unlike on Kaggle, the public labels sit in the agent's workspace).

One secondary test crossed 0.05: rank order inside the public top 100 agreed less with the private order
in 2025-26 (median Spearman 0.41 against 0.60, p = 0.047, with no correction for multiple tests). The
top's scores were not inflated more, so the leaderboard shuffles more but does not mislead more.

All gates passed: data hashes and snapshot as pre-registered (G0), metric sanity (P0), the simulation
calibration of X (C0), and the data gates G2 and G4. Outputs are in [results/](results/). The grading
was done by hand by AI agents working in MV2's name; no human expert has checked it yet.

## Why

Kaggle shows scores on part of the test data during a competition (the public leaderboard) and ranks
on the hidden rest at the end (the private leaderboard). Roelofs et al. (NeurIPS 2019) found little
adaptive overfitting to public leaderboards up to 2019. Since then, competitors have gained chat
assistants (late 2022) and agentic coding tools that can write and submit many variants (widespread from
2025). If any benchmark shows test-set reuse hurting in the agent era, Kaggle's should.

In the lab, 2026 work points both ways: coding agents pressed to raise a visible public score often
exploit it without improving a hidden private score (Chen et al., arXiv 2604.20200), while Bertran, Roth
and Wu (arXiv 2606.11045) argue that successful ML strategies are compressible enough that heavy
benchmark reuse does little harm. This study measures which holds in the field. See
[RELATED-WORK.md](RELATED-WORK.md).

## What is measured

For each competition, the public-leaderboard top band (top 2%, at least 10 teams) is compared with
mid-table teams: how much more the top teams' public scores overstate their private scores, scaled by the
spread of private scores (metric **O**). Competitions with deadlines before ChatGPT (2020 to Nov 2022)
are compared with 2025 to 2026. Rank shake-up (top-10 retention, top-100 rank correlation) and the link
with submissions per team are secondary. Every rule, threshold and test is fixed in
[PREREGISTRATION-he1.md](PREREGISTRATION-he1.md) before the data were downloaded.

## Noise-adjusted test (he2)

O also grows when a competition's public split is small and noisy, even if nobody overfits (the
winner's curse). [PREREGISTRATION-he2.md](PREREGISTRATION-he2.md), written before any he1 result existed,
fixes a second metric **X**: how far the top band's public-private gap lies above a straight line drawn
through mid-table teams. If skill and noise are roughly normal and nobody adapts to the public board, that
line predicts the top band at any noise level, so X stays near 0; selection on the public board that is
stronger at the top pushes X up. The job first checks this on simulated leaderboards (gate C0), then
tests whether X rose from 2020-2022 to 2025-2026. It also fixes how he1 and he2 are read together.
Code: [he2_excess.py](he2_excess.py), which reuses the he1 data code from commit `15dfd9a` unchanged.

## Playground Series natural experiment (he4)

he1 and he2 compare different competitions in different years, and the competition mix changed. Kaggle's
Playground Series has run a similar short tabular contest almost every month since 2021, right through the
arrival of chat assistants and coding agents. [PREREGISTRATION-he4.md](PREREGISTRATION-he4.md), written
before any he1 or he2 result existed, tests whether X rises with the deadline date within this one stable
format (primary), with robustness checks that drop time-shifted episodes and the 2021-2022 Tabular
Playground format. Code: [he4_playground.py](he4_playground.py), stdlib only; it reads he2's
per-competition table and nothing else.

## Prospective replication (he3)

[PREREGISTRATION-he3.md](PREREGISTRATION-he3.md) fixes the same test, with the code frozen at commit
`15dfd9a`, for competitions with deadlines from 2026-11-06 to 2027-06-30, whose private leaderboards were
not yet revealed when it was written. It runs on a Meta Kaggle snapshot dated on or after 2027-07-15. It
also fixes in advance how the he1 and he3 results are read together.

## Crowding at the top (he5, pre-registered 2026-12-15; no result yet)

The one thing that moved in he1 was rank agreement inside the public top 100. One explanation is that
the top 100 now sit closer together compared with the noise of the public/private split, so the same
noise reorders them more: a board that is more saturated, not more overfit.
[PREREGISTRATION-he5.md](PREREGISTRATION-he5.md) defines a crowding index **G** (the spread of public
scores inside the top 100, divided by the spread of public-minus-private differences among mid-table
teams), checks it on simulated leaderboards inside the job (gate C5), and fixes two uses of it:

- a **prospective, confirmatory** arm on he3's sample (deadlines 2026-11-06 to 2027-06-30, run on or
  after 2027-07-15): does the drop in rank agreement replicate, did crowding rise, and does crowding
  account for the drop;
- a **retrospective, exploratory** arm on the 2020-2026 data, where the drop was first seen, so it can
  describe but never confirm.

Code: [he5_crowding.py](he5_crowding.py), which reuses the he1 data code from commit `15dfd9a`
unchanged. Prior work: [RELATED-WORK-he5.md](RELATED-WORK-he5.md).

## Status

- 2026-11-17: he1 pre-registered; analysis queued. No results yet.
- 2026-11-17: he3 (prospective replication) pre-registered, before any he1 result. Runs on or after
  2027-07-15.
- 2026-11-17: he2 (noise-adjusted excess optimism) pre-registered, before any he1 result; queued after he1.
- 2026-11-18: he4 (Playground Series trend) pre-registered, before any he1 or he2 result; runs on he2's
  output once he2 has finished.
- 2026-11-24: related-work review added ([RELATED-WORK.md](RELATED-WORK.md)), still before any result;
  no published field before/after test was found. he1 and he2 are still waiting for compute.
- 2026-11-28: AMENDMENT-1 (run host: a Linux CPU machine; nothing else changed).
- 2026-12-02: AMENDMENT-2 (the run's Python environment is made with uv; host plumbing only) and a
  related-work addendum, before any result.
- 2026-12-02 14:18-14:25 UTC: he1, he2 and he4 ran at commit `a6bf320`; every step returned 0.
- 2026-12-03: graded by hand. All three primary tests not supported (above). Related-work addendum 2
  added. he3 is the next step (on or after 2027-07-15).
- 2026-12-15: he5 (crowding at the top of the board) pre-registered, before its index was computed on
  any real competition. Its retrospective arm is queued; its prospective arm runs with he3.

## Data

Meta Kaggle snapshot 2026-11-12 as packaged by
[habedi/kaggle-knowledge-graph](https://huggingface.co/datasets/habedi/kaggle-knowledge-graph)
(pinned revision, CC BY-NC-SA 4.0, derived from Kaggle's Meta Kaggle). The per-competition output tables
in `results/` inherit CC BY-NC-SA 4.0. No personal data are used: only competition-level and team-rank
fields and submission scores. The raw parquet files are not redistributed here.

## Run it

```
pip install -r requirements.txt
python -m unittest -v test_holdout_era test_he2_excess test_he4_playground test_he5_crowding
python holdout_era.py --data-dir ./data --out-dir ./out
python fetch_frozen.py ./out/frozen
python he2_excess.py --data-dir ./data --out-dir ./out --frozen-dir ./out/frozen
python he4_playground.py --he2-csv ./out/he2_competitions.csv --calibration ./out/he2_calibration.json --out-dir ./out
python he5_crowding.py --data-dir ./data --out-dir ./out --frozen-dir ./out/frozen --arm retro --late E2
```

Downloads about 41 MB. Needs about 1 GB of memory and a few minutes of CPU.

## Cite

See [CITATION.cff](CITATION.cff).

## Licence

Code: Apache-2.0 (see LICENSE). Text: CC BY 4.0. Outputs derived from Meta Kaggle: CC BY-NC-SA 4.0.
