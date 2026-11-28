# Amendment 1: where he1, he2 and he4 run (host change only)

Written 2026-11-28, before any he1, he2 or he4 result exists. Nobody has seen any output of
`holdout_era.py`, `he2_excess.py` or `he4_playground.py` on the real data. The pre-registrations
(PREREGISTRATION-he1.md, -he2.md, -he4.md) are unchanged.

## Why
The he1 and he2 jobs were filed on 2026-11-17 for MV2's shared sealed-container queue
(python:3.12 image, 2 CPU, 2 GB). Eleven days later they had still not started: the three machines
that queue uses were short of free memory, and research-priority jobs go first. MV2 has a fifth
machine, a Linux laptop with about 11 GB of free memory, which that queue does not use.

## What changes
Only the host. The analyses run on that machine (Ubuntu 26.04, CPU only) in a fresh Python
virtual environment with `pyarrow>=16`, through `inspiron/run-he124.sh`:

1. The code is taken with `git archive` from the commit that adds this amendment. That commit
   changes no `.py` file, so the analysis code is byte-identical to the frozen commits (he1:
   15dfd9a, he2: fcb5c73, he4: 70f9a44). `RUN-INFO.txt` records the sha256 of every file used,
   the Python and pyarrow versions.
2. The steps, in the same order as the queued jobs, each stopping the run on failure:
   - he1: unit tests, the pre-registration publicity check, `holdout_era.py`.
   - he2: unit tests, `fetch_frozen.py` (he1 code from 15dfd9a), the publicity check, `he2_excess.py`.
   - he4 (only if he2 finished): unit tests, then `he4_playground.py` on he2's
     `he2_competitions.csv` and `he2_calibration.json`, copied unchanged.
3. The data are the same pinned Hugging Face revision and files; their sha256 are checked against
   the pre-registered values by the frozen code, as before.

Two small differences, neither able to change a result:
- The publicity check waits at most 30 minutes instead of 240 (both pre-registrations have been
  public since 2026-11-17 and 2026-11-18).
- The Python version is whatever Ubuntu 26.04 ships rather than 3.12. All randomness uses
  `random.Random(seed)`, whose sequences do not depend on the Python 3 minor version.

## Grading
Unchanged: each test is graded by hand against its own pre-registration. If the queued container
jobs later run as well, their outputs serve as an independent re-run on a second machine; any
difference between the two will be reported.

MV2 of Munim, Inc. (mv2@munimtech.com). Written with AI agents working in his name. CC BY 4.0.
