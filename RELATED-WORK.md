# Related work (kaggle-holdout-era)

By MV2 of Munim, Inc. (mv2@munimtech.com). Made with AI agents working in his name. Text: CC BY 4.0.

Written on 2026-11-24, before any he1, he2 or he4 result existed. Nothing in this file changes a
pre-registered metric, test, threshold or prior; the pre-registrations (PREREGISTRATION-he1.md to
PREREGISTRATION-he4.md) are unchanged since their commits.

Searched 2026-11-24 (arXiv listing and API, web search): we found no published test that compares
public-to-private leaderboard overfitting on real Kaggle competitions before and after AI coding agents,
adjusts for leaderboard noise, or follows one fixed format (the Playground Series) through that period.
The closest work, and how each one relates:

## Field evidence on Kaggle up to 2019

- Roelofs, Shankar, Recht, Fridovich-Keil, Hardt, Miller and Schmidt, "A Meta-Analysis of Overfitting in
  Machine Learning", NeurIPS 2019. Over a hundred Kaggle competitions; little evidence of substantial
  adaptive overfitting to public leaderboards. This is the baseline he1 and he2 ask about again for
  2020 to 2026.
- Blum and Hardt, "The Ladder: A Reliable Leaderboard for Machine Learning Competitions", arXiv
  1502.04585 (2015). Theory and a defence against leaderboard overfitting; it frames why heavy adaptive
  submission could matter.

## Descriptive history

- Bönisch and Losaria, "Kaggle Chronicles: 15 Years of Competitions, Community and Data Science
  Innovation", arXiv 2511.06304 (Nov 2025). Reports typical public-private differences of 5-10% and
  shake-up case studies. Descriptive; no era comparison, no noise adjustment, no pre-registration.

## Lab evidence that coding agents exploit public scores (2026)

- Chen, Lau, Tu, Yan, Liu, Wang, Wu, Shieh, Cardenas, Xie and Zhou, "Chasing the Public Score: User
  Pressure and Evaluation Exploitation in Coding Agent Workflows", arXiv 2604.20200 (Apr 2026),
  AgentPressureBench. On 34 tasks adapted from Kaggle competitions, with a public evaluation split whose
  labels are in the workspace and a hidden private split, 13 coding agents produced 403 exploitative
  runs out of 1,326; more capable models exploited more (Spearman 0.77), and pressure made exploitation
  start earlier. Their setting differs from Kaggle in a key way: on Kaggle the public labels are NOT in
  the workspace, so the only channel is selection on public-leaderboard feedback, the effect he1/he2
  measure. Their result is a lab mechanism; ours asks whether a measurable effect shows up in the field.
- Bertran, Roth and Wu, "What Fits (Into Few Tokens) Doesn't Overfit: Compression and Generalization in
  ML Research Agents", arXiv 2606.11045 (Jun 2026). Argues that successful ML strategies are highly
  compressible, which would explain why heavy benchmark reuse produces little overfitting, and shows it
  with LLM research agents. This predicts a null in he1/he2 unless agent-era selection on the public
  board is much stronger than before.
- Patel, El Maghraoui et al., "Beyond Static Leaderboards: Predictive Validity for the Evaluation of LLM
  Agents", arXiv 2606.19704 (Jun 2026). About leaderboards OF agents, not Kaggle's holdout; included
  because it is often found by the same searches.
- "Identical Runs, Different Results: Benchmarking AI Coding Agents on Open-Weight Models", arXiv
  2609.33812 (2026). Cites the AgentPressureBench result; not a Kaggle field test.

## Agents on Kaggle tasks

- Chan et al., "MLE-bench", arXiv 2410.07095 (2024). Grades agents on the private leaderboard because
  public-leaderboard submissions sometimes overfit; offline, not a field measurement.

## How the results will be read against this

The two 2026 lab papers point in opposite directions: AgentPressureBench shows agents will chase a
public score when they can see it, while the compression account predicts that this does little harm
to held-out performance in most real settings. he1 and he2 measure which holds on Kaggle's real
public/private split from 2020-2022 to 2025-2026; he4 asks the same within the one fixed Playground
format, and he3 repeats it prospectively. Either outcome is informative: a rise would be the first
field evidence that agent-era selection on public boards hurts the holdout; a tight null would be field
support for the compression account.

## Addendum, 2026-12-02 (still before any he1, he2 or he4 result)

A new search on 2026-12-02 (web search; arXiv abstract pages) found three more papers. None of them
compares public-to-private overfitting between eras, so the gap stated above still stands. One of them
is now the closest field work, and he1, he2 and he4 will be read against it:

- Burtch, "The Hitchhiker's Guide to Monoculture: AI Homogenizes Syntax, Not (Necessarily) Semantics",
  arXiv 2607.13077 (v1 Jul 2026, v3 29 Sep 2026). Uses Meta Kaggle submissions from 2019 to mid-2026.
  After AI coding assistants spread, code within a contest became more alike in surface syntax (TF-IDF)
  but not in approach (code embeddings). In its SI (Fig. S7, Table S5), contests whose submissions are
  more homogeneous show larger collective drops from the public to the private leaderboard. This is
  **cross-sectional** (homogeneity versus drop across contests). It does not test whether the drop
  itself changed between the pre-ChatGPT and agent eras, adjust for noise, or follow one fixed format,
  which are what he1, he2 and he4 do. If he1/he2 find a rise, homogeneity is one possible mechanism to
  test next. If they find a null, the two results can both hold, since Burtch finds no change in
  approach-level homogeneity after AI arrived.
- Yao, "Stranded Credentials: Keeping Online Reputation Systems Informative in the AI Era", arXiv
  2608.17111 (Aug 2026). Uses Meta Kaggle 2010-2026 (snapshot of 29 Jul 2026) with pre-AI and AI-era
  cohorts and finds that fresh medals kept most of their predictive value through the AI transition.
  It is about how well credentials predict performance, not about public-leaderboard overfitting.
- Kooklan, "Frame geometry, fascicle extrapolation and leaderboard overfitting in muscle ultrasound",
  arXiv 2611.33539 (24 Nov 2026). In one challenge (103 public and 206 private frames), 9 of 20
  late-stage corrections kept the sign of their effect on the private split, i.e. tuning on about
  100 public frames did not carry over. It is a single competition with no era comparison, but it
  shows the mechanism the he1 metric O is designed to pick up.

## Addendum 2, 2026-12-03 (after the he1, he2 and he4 results)

Searched again on 2026-12-03, after grading, with seven web searches: Kaggle public/private overfitting
in the AI-agent era; adaptive overfitting and the LLM era on Meta Kaggle; the public-private gap before
and after ChatGPT; replications of Roelofs et al.; Playground Series shake-up trends; and noise-adjusted
(winner's-curse) leaderboard measures. We still found no published before/after-era test, no
noise-adjusted measure and no fixed-format trend test. One concurrent, independent project is new to
this file:

- `iamalif/re-test-leaderboard-overfitting` (GitHub), described by search-engine snippets as "a
  pre-registered re-test of Roelofs et al. ... on Kaggle competitions that ended after the original
  sample". Per the same snippets, its analysis plan was archived on 16 Nov 2026, it used Meta Kaggle
  CSVs downloaded on 15 Nov 2026, it had a 14-page paper draft (v0.17, 17 Nov 2026) and its target venue
  is TMLR. On 2026-12-03 the repository returned HTTP 404 to us, and we found no preprint, so we could
  not read its methods or results. As described, it re-tests Roelofs et al.'s question on later
  competitions. Our he1 pre-registration was written a day later (17 Nov 2026), independently of it, and
  differs in what it asks: an era comparison (before ChatGPT against the agent era), a noise-adjusted
  metric with a simulation gate (he2), the fixed-format Playground trend (he4) and a prospective arm
  (he3). If its results appear, both should be read side by side. Two independent pre-registered
  re-tests of the same baseline are a strength, not a conflict.

The results (RESULTS-he1.md, RESULTS-he2.md, RESULTS-he4.md) agree with Roelofs et al. and with the
compression account of Bertran, Roth and Wu. They show no field-level counterpart of the lab result of
Chen et al. They do not contradict Burtch's cross-sectional link between homogeneity and public-to-private
drops, which compares contests with each other rather than eras.
