#!/usr/bin/env bash
# kaggle-holdout-era: run the pre-registered he1, he2 and he4 analyses on a Linux CPU machine.
# See AMENDMENT-1-run-host.md: code, data, metrics and gates are unchanged; only the host differs.
# MV2 of Munim, Inc. (made with AI agents working in his name). Apache-2.0.
# Usage: bash run-he124.sh <full commit sha>     (B = ~/mv2-jobs/kaggle-holdout-era)
set -u -o pipefail
C="${1:?usage: run-he124.sh <commit sha>}"
B="$HOME/mv2-jobs/kaggle-holdout-era"
S="$(printf '%s' "$C" | cut -c1-7)"
R="$B/results-$S"
CODE="$B/code-$S"
PY="$B/venv/bin/python"
RAW="https://raw.githubusercontent.com/munimtechnologies/kaggle-holdout-era/main"
mkdir -p "$R" "$B/data"
cd "$B" || exit 2

log() { printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" | tee -a "$R/run.log"; }
finish() { log "end: $1"; printf '%s\n' "$1" > "$R/DONE.txt"; exit 0; }
timed() {  # timed <time-file> <command...> : records peak memory when GNU time exists
  tf="$1"; shift
  if [ -x /usr/bin/time ]; then /usr/bin/time -v -o "$tf" nice -n 10 "$@"; else nice -n 10 "$@"; fi
}

date -u +%Y-%m-%dT%H:%M:%SZ > "$R/STARTED.txt"
log "start commit=$C"

[ -d repo/.git ] || git clone -q https://github.com/munimtechnologies/kaggle-holdout-era.git repo || finish "FAIL clone"
git -C repo fetch -q origin || finish "FAIL fetch"
if [ ! -f "$CODE/holdout_era.py" ]; then
  mkdir -p "$CODE" && git -C repo archive "$C" | tar -x -C "$CODE" || finish "FAIL archive"
fi
[ -x "$PY" ] || python3 -m venv "$B/venv" || finish "FAIL venv"
"$PY" -m pip install -q "pyarrow>=16" > "$R/pip.txt" 2>&1 || finish "FAIL pip"
{
  echo "commit $C"
  git -C repo log -1 --format='commit_date %cI' "$C"
  echo "os $(uname -sr)"
  "$PY" -V
  "$PY" -c "import pyarrow; print('pyarrow', pyarrow.__version__)"
  (cd "$CODE" && sha256sum *.py PREREGISTRATION-*.md)
} > "$R/RUN-INFO.txt" 2>&1
cd "$CODE" || finish "FAIL cd"

# ---- he1 (PREREGISTRATION-he1.md)
O1="$R/he1"; mkdir -p "$O1"
"$PY" -m unittest -v test_holdout_era > "$O1/unittest.txt" 2>&1; rc=$?; log "he1 unittest rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he1 unittest"
"$PY" wait_public.py "$RAW/PREREGISTRATION-he1.md" PREREGISTRATION-he1.md 30 "$O1/prereg_public.json" > /dev/null 2>&1
rc=$?; log "he1 prereg_public rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he1 prereg not public"
timed "$O1/time.txt" "$PY" holdout_era.py --data-dir "$B/data" --out-dir "$O1" > "$O1/stdout.txt" 2> "$O1/stderr.txt"
rc=$?; log "he1 analysis rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he1 analysis"

# ---- he2 (PREREGISTRATION-he2.md)
O2="$R/he2"; mkdir -p "$O2"
"$PY" -m unittest -v test_he2_excess > "$O2/unittest.txt" 2>&1; rc=$?; log "he2 unittest rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he2 unittest"
"$PY" fetch_frozen.py "$O2/frozen" > "$O2/fetch_frozen.txt" 2>&1; rc=$?; log "he2 fetch_frozen rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he2 fetch_frozen"
"$PY" "$O2/frozen/wait_public.py" "$RAW/PREREGISTRATION-he2.md" PREREGISTRATION-he2.md 30 "$O2/prereg_public.json" > /dev/null 2>&1
rc=$?; log "he2 prereg_public rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he2 prereg not public"
timed "$O2/time.txt" "$PY" he2_excess.py --data-dir "$B/data" --out-dir "$O2" --frozen-dir "$O2/frozen" > "$O2/stdout.txt" 2> "$O2/stderr.txt"
rc=$?; log "he2 analysis rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he2 analysis"

# ---- he4 (PREREGISTRATION-he4.md), reads only he2's output, copied unchanged
O4="$R/he4"; mkdir -p "$O4"
cp "$O2/he2_competitions.csv" "$O2/he2_calibration.json" "$O4/" || finish "FAIL he4 copy"
"$PY" -m unittest -v test_he4_playground > "$O4/unittest.txt" 2>&1; rc=$?; log "he4 unittest rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he4 unittest"
timed "$O4/time.txt" "$PY" he4_playground.py --he2-csv "$O4/he2_competitions.csv" --calibration "$O4/he2_calibration.json" --out-dir "$O4" > "$O4/stdout.txt" 2> "$O4/stderr.txt"
rc=$?; log "he4 analysis rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he4 analysis"

# ---- compact summary (for the operator's report; grading is by hand from the JSON files)
"$PY" - "$R" > "$R/SUMMARY.txt" 2>&1 <<'EOF'
import json, os, sys
R = sys.argv[1]
def load(p):
    try:
        with open(os.path.join(R, p), encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        return {"_error": str(e)}
def g(d, *ks):
    for k in ks:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d
def r(x):
    return round(x, 4) if isinstance(x, float) else x
a, b, c = load("he1/he1_results.json"), load("he2/he2_results.json"), load("he4/he4_results.json")
files = g(a, "data", "files") or {}
print("SUMMARY data matches_prereg=%s snapshot_ok=%s" % (
    all(v.get("matches_prereg") for v in files.values()) if files else None, g(a, "data", "snapshot_as_preregistered")))
print("SUMMARY he1 n=%s by_era=%s G0=%s P0=%s H1_p=%s H2_p=%s" % (
    g(a, "n_included"), g(a, "n_by_era"), g(a, "G0_pass"), g(a, "P0_pass"),
    r(g(a, "H1", "p_one_sided")), r(g(a, "H2", "p_one_sided"))))
print("SUMMARY he2 n=%s C0=%s G2=%s Q1_p=%s Q2_p=%s Q3_p=%s" % (
    g(b, "n_included"), g(b, "calibration_C0_pass"), g(b, "G2_pass"), r(g(b, "Q1", "p_one_sided")),
    r(g(b, "Q2", "p_one_sided")), r(g(b, "Q3", "p_one_sided"))))
print("SUMMARY he4 keys=%s R1_p=%s R2_p=%s" % (
    sorted(k for k in c if not k.startswith("exploratory"))[:20], r(g(c, "R1", "p_one_sided")),
    r(g(c, "R2", "p_one_sided"))))
EOF
finish "OK"
