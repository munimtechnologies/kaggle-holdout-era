#!/usr/bin/env bash
# kaggle-holdout-era he5, retrospective arm: crowding index on the 2026-11-12 snapshot (E2 against E0).
# See PREREGISTRATION-he5.md. Same host and environment as AMENDMENT-1 and AMENDMENT-2.
# MV2 of Munim, Inc. (made with AI agents working in his name). Apache-2.0.
# Usage: bash run-he5.sh <full commit sha>     (B = ~/mv2-jobs/kaggle-holdout-era)
set -u -o pipefail
C="${1:?usage: run-he5.sh <commit sha>}"
B="$HOME/mv2-jobs/kaggle-holdout-era"
S="$(printf '%s' "$C" | cut -c1-7)"
R="$B/results-he5-$S"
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
if [ ! -f "$CODE/he5_crowding.py" ]; then
  mkdir -p "$CODE" && git -C repo archive "$C" | tar -x -C "$CODE" || finish "FAIL archive"
fi
[ -f "$CODE/he5_crowding.py" ] || finish "FAIL he5_crowding.py not in commit"
[ -x "$PY" ] || python3 -m venv "$B/venv" || finish "FAIL venv"
"$PY" -c "import pyarrow" > /dev/null 2>&1 || "$PY" -m pip install -q "pyarrow>=16" > "$R/pip.txt" 2>&1 || finish "FAIL pip"
{
  echo "commit $C"
  git -C repo log -1 --format='commit_date %cI' "$C"
  echo "os $(uname -sr)"
  "$PY" -V
  "$PY" -c "import pyarrow; print('pyarrow', pyarrow.__version__)"
  (cd "$CODE" && sha256sum he5_crowding.py test_he5_crowding.py holdout_era.py fetch_frozen.py PREREGISTRATION-he5.md)
} > "$R/RUN-INFO.txt" 2>&1
cd "$CODE" || finish "FAIL cd"

O5="$R/he5"; mkdir -p "$O5"
"$PY" -m unittest -v test_he5_crowding > "$O5/unittest.txt" 2>&1; rc=$?; log "he5 unittest rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he5 unittest"
"$PY" fetch_frozen.py "$O5/frozen" > "$O5/fetch_frozen.txt" 2>&1; rc=$?; log "he5 fetch_frozen rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he5 fetch_frozen"
"$PY" "$O5/frozen/wait_public.py" "$RAW/PREREGISTRATION-he5.md" PREREGISTRATION-he5.md 30 "$O5/prereg_public.json" > /dev/null 2>&1
rc=$?; log "he5 prereg_public rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he5 prereg not public"
timed "$O5/time.txt" "$PY" he5_crowding.py --data-dir "$B/data" --out-dir "$O5" --frozen-dir "$O5/frozen" --arm retro --late E2 > "$O5/stdout.txt" 2> "$O5/stderr.txt"
rc=$?; log "he5 analysis rc=$rc"
[ "$rc" -eq 0 ] || finish "FAIL he5 analysis"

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
a, c, p = load("he5/he5_results.json"), load("he5/he5_calibration.json"), load("he5/prereg_public.json")
files = g(a, "data", "files") or {}
print("SUMMARY data matches_prereg=%s snapshot_ok=%s frozen_ok=%s prereg_public=%s prereg_match=%s" % (
    all(v.get("matches_prereg") for v in files.values()) if files else None,
    g(a, "data", "snapshot_as_preregistered"), g(a, "frozen", "matches_he1_frozen"), g(p, "public"), g(p, "match")))
print("SUMMARY gates C5=%s (a=%s b=%s c=%s spearman=%s) R0=%s R0b=%s G5=%s" % (
    g(c, "C5_pass"), g(c, "C5a_pass"), g(c, "C5b_pass"), g(c, "C5c_pass"), r(g(c, "pooled_spearman_g_rho100")),
    g(a, "R0_pass"), g(a, "R0b_pass"), g(a, "G5_pass")))
print("SUMMARY sim explained_share pure=%s top_specific=%s" % (
    r(g(c, "two_era", "pure_crowding", "explained_share")), r(g(c, "two_era", "top_specific", "explained_share"))))
print("SUMMARY n analysis=%s by_era=%s crowd_exclusions=%s clipped=%s" % (
    g(a, "n_analysis"), g(a, "n_analysis_by_era"), g(a, "crowd_exclusions"), r(g(a, "share_g_clipped"))))
print("SUMMARY K1 rho100 %s -> %s p=%s | K2 g %s -> %s p=%s" % (
    r(g(a, "K1", "median_early")), r(g(a, "K1", "median_late")), r(g(a, "K1", "p_one_sided")),
    r(g(a, "K2", "median_early")), r(g(a, "K2", "median_late")), r(g(a, "K2", "p_one_sided"))))
print("SUMMARY K3 all eras rho=%s p=%s | K4 raw=%s adj=%s share=%s p_lower=%s share95=%s" % (
    r(g(a, "K3_all_eras", "spearman_g_rho100")), r(g(a, "K3_all_eras", "p_one_sided")),
    r(g(a, "K4", "delta_raw")), r(g(a, "K4", "delta_adj")), r(g(a, "K4", "explained_share")),
    r(g(a, "K4", "p_one_sided_lower")), g(a, "K4", "explained_share_boot95")))
print("SUMMARY secondary logC p=%s logNrel p=%s field p=%s seconds=%s" % (
    r(g(a, "S_compression_logC_lower", "p_one_sided")), r(g(a, "S_noise_logNrel_higher", "p_one_sided")),
    r(g(a, "S_field_size_logn_higher", "p_one_sided")), g(a, "seconds")))
EOF
finish "OK"
