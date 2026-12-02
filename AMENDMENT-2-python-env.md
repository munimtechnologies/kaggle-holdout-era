# Amendment 2: how the Python environment is made (host plumbing only)

Written 2026-12-02, before any he1, he2 or he4 result exists. Nobody has run `holdout_era.py`,
`he2_excess.py` or `he4_playground.py` on the real data yet. The first launch under Amendment 1
(2026-11-28) never started, because the Linux machine could not be reached that day. The
pre-registrations, the analysis code, the data and every metric, test, threshold and prior are unchanged.

## Why
`inspiron/run-he124.sh` makes its virtual environment with `python3 -m venv` if none exists yet. On
Ubuntu that command needs the `python3-venv` system package, which may not be installed, and the run
has no administrator rights to install it. Other open studies on the same machine make their
environments with `uv`, which is already installed for the user.

## What changes
Before `run-he124.sh` starts, the operator makes the environment once with
`~/.local/bin/uv venv --seed --python 3.12 ~/mv2-jobs/kaggle-holdout-era/venv`. `--seed` puts pip
in the environment, so the script's own `python -m pip install "pyarrow>=16"` step runs unchanged.
`run-he124.sh` then finds `venv/bin/python` and uses it as written. No file of the script or the
analysis code changes.

The effect on Amendment 1's note on Python versions is that the run uses CPython 3.12 (as the original
`python:3.12` container jobs would have), rather than Ubuntu's own Python. If `uv` is missing, the
script's own `python3 -m venv` route runs as Amendment 1 describes. `RUN-INFO.txt` records which
Python ran.

The code is taken with `git archive` from the commit that adds this file. That commit changes no
`.py` file, so the analysis code is still byte-identical to the frozen commits (he1: 15dfd9a, he2:
fcb5c73, he4: 70f9a44).

MV2 of Munim, Inc. (mv2@munimtech.com). Written with AI agents working in his name. CC BY 4.0.
