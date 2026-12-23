"""Check the promises of AMENDMENT-3-he5-tied-boards.md on the arm R outputs, without the Meta Kaggle data.

Promise 1 (the code): adding S-ties leaves every primary output unchanged. Here we rebuild the
per-competition table from results/he5_competitions.csv (written by the arm R run at commit c3a94c6),
re-run analyse() from this commit with the run's own settings (seed, permutation and bootstrap counts,
late era, gate C5), and compare every field it produces with results/he5_results.json, exactly.
We also check that the S-ties step leaves the table unchanged and that analyse() gives the same
answer after it.

Promise 2 (the check): S-ties puts tied tops at G = 0.05 and flat noise bands at G = 20 and re-runs
K2 and K4 with the same seeds and counts. Its counts, medians and era means are compared with the hand
predictions in CHECK-AMENDMENT-3.md (HAND below), written on 2026-12-23 before this script ever ran.
S-ties is reported only, never the basis of a claim.

MV2 of Munim, Inc. (made with AI agents working in his name). Code: Apache-2.0.
Usage: python check_amendment3.py --csv results/he5_competitions.csv --results results/he5_results.json --out-dir out
   or: python check_amendment3.py --fetch-base https://raw.githubusercontent.com/munimtechnologies/kaggle-holdout-era/main
           --wait-minutes 150 --out-dir /out
"""
import argparse
import csv
import hashlib
import json
import os
import sys
import time
import urllib.request

import he5_crowding as h5

INT_COLS = {"id", "year", "total_teams", "n", "n_top", "n_b1"}
FLOAT_COLS = {"scale", "O", "ret10", "rho100", "rho100_he5", "W", "N", "G", "g", "C", "Nrel"}
BOOL_COLS = {"time_shifted"}
# keys of he5_results.json that run() writes from the data load, not from analyse()
RUN_ONLY = {"arm", "frozen", "data", "seed", "n_perm", "n_boot", "n_competitions_in_data",
            "R0b_rho100_same_as_frozen", "R0b_pass", "R0_reproduces_he1_medians", "R0_pass", "seconds", "S_ties"}
INPUTS = ("results/he5_competitions.csv", "results/he5_results.json")

# Hand predictions (CHECK-AMENDMENT-3.md, 2026-12-23), from he5_competitions.csv and he5_results.json
HAND = {
    "n_analysis": 257,
    "n_early": 103,
    "n_late": 60,
    "added_by_era": {"zero_width": {"E0": 6, "E1": 5, "E2": 9}, "zero_noise": {"E0": 2, "E1": 2}},
    "K2_median_early": 0.08205416465090498,
    "K2_median_late": -0.6569994522109145,
    "K4_mean_g_early": 0.100935984703,
    "K4_mean_g_late": -0.5285499104917074,
}


def parse_cell(col, s):
    """One cell of he5_competitions.csv back to the value run() wrote (csv writes None as '')."""
    if s is None or s == "" or s == "None":
        return None
    if col in INT_COLS:
        try:
            return int(s)
        except ValueError:
            return float(s)
    if col in FLOAT_COLS:
        return float(s)
    if col in BOOL_COLS:
        return {"True": True, "False": False}.get(s, s)
    return s


def read_table(f):
    return [{k: parse_cell(k, v) for k, v in r.items()} for r in csv.DictReader(f)]


def deep_diff(new, old, path="", out=None):
    """Every place where two JSON-like values differ; numbers must be exactly equal."""
    out = [] if out is None else out
    if isinstance(new, dict) and isinstance(old, dict):
        for k in sorted(set(new) | set(old), key=str):
            p = "%s.%s" % (path, k) if path else str(k)
            if k not in old:
                out.append({"path": p, "problem": "only in new"})
            elif k not in new:
                out.append({"path": p, "problem": "only in stored"})
            else:
                deep_diff(new[k], old[k], p, out)
    elif isinstance(new, list) and isinstance(old, list):
        if len(new) != len(old):
            out.append({"path": path, "problem": "length %d vs %d" % (len(new), len(old))})
        else:
            for i, (x, y) in enumerate(zip(new, old)):
                deep_diff(x, y, "%s[%d]" % (path, i), out)
    elif isinstance(new, bool) or isinstance(old, bool):
        if not (isinstance(new, bool) and isinstance(old, bool) and new == old):
            out.append({"path": path, "problem": "value", "new": new, "stored": old})
    elif isinstance(new, (int, float)) and isinstance(old, (int, float)):
        if new != old:
            out.append({"path": path, "problem": "value", "new": new, "stored": old, "abs_diff": abs(new - old)})
    elif new != old:
        out.append({"path": path, "problem": "value", "new": new, "stored": old})
    return out


def count_leaves(v):
    if isinstance(v, dict):
        return sum(count_leaves(x) for x in v.values())
    if isinstance(v, list):
        return sum(count_leaves(x) for x in v)
    return 1


def hand_check(st):
    rows = []

    def add(item, got, want, tol):
        ok = (got == want) if tol is None else (isinstance(got, (int, float)) and abs(got - want) <= tol)
        rows.append({"item": item, "hand": want, "code": got, "match": bool(ok)})

    k2, k4 = st.get("K2") or {}, st.get("K4") or {}
    add("n_analysis", st.get("n_analysis"), HAND["n_analysis"], None)
    add("n_early", st.get("n_early"), HAND["n_early"], None)
    add("n_late", st.get("n_late"), HAND["n_late"], None)
    add("added_by_era", st.get("added_by_era"), HAND["added_by_era"], None)
    add("K2 median_early", k2.get("median_early"), HAND["K2_median_early"], 1e-12)
    add("K2 median_late", k2.get("median_late"), HAND["K2_median_late"], 1e-12)
    add("K4 mean_g_early", k4.get("mean_g_early"), HAND["K4_mean_g_early"], 1e-9)
    add("K4 mean_g_late", k4.get("mean_g_late"), HAND["K4_mean_g_late"], 1e-9)
    return rows


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch(base, names, dest, wait_minutes, sleep_s=300):
    """Download each file, retrying while it is not yet public (the results commit may still be pending)."""
    os.makedirs(dest, exist_ok=True)
    deadline = time.time() + 60 * wait_minutes
    paths = []
    for name in names:
        url = base.rstrip("/") + "/" + name
        while True:
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    data = r.read()
                break
            except Exception as e:  # 404 until the results commit is public
                if time.time() + sleep_s > deadline:
                    raise SystemExit("inputs not public: %s (%s)" % (url, e))
                print("waiting for %s: %s" % (url, e), flush=True)
                time.sleep(sleep_s)
        p = os.path.join(dest, os.path.basename(name))
        with open(p, "wb") as f:
            f.write(data)
        paths.append(p)
    return paths


def check(csv_path, results_path):
    t0 = time.time()
    with open(results_path, encoding="utf-8") as f:
        stored = json.load(f)
    with open(csv_path, newline="", encoding="utf-8") as f:
        table = read_table(f)
    args = (stored["early"], stored["late"], stored["n_perm"], stored["n_boot"], stored["seed"])
    late_from = (stored.get("robust_late_from") or {}).get("late_from")
    before = json.dumps(table, sort_keys=True, default=str)

    new = json.loads(json.dumps(h5.analyse(table, *args, c5_pass=stored["C5_pass"], late_from=late_from), default=str))
    old = {k: v for k, v in stored.items() if k not in RUN_ONLY}
    diffs = deep_diff(new, old)

    st = h5.s_ties_block(table, *args)
    table_same = json.dumps(table, sort_keys=True, default=str) == before
    again = json.loads(json.dumps(h5.analyse(table, *args, c5_pass=stored["C5_pass"], late_from=late_from), default=str))
    diffs_again = deep_diff(again, new)

    hand = hand_check(st)
    p1 = not diffs and table_same and not diffs_again
    return {
        "inputs": {"csv": {"path": csv_path, "sha256": sha256_file(csv_path), "rows": len(table)},
                   "results": {"path": results_path, "sha256": sha256_file(results_path)}},
        "promise_1_primary_unchanged": {
            "pass": p1,
            "fields_compared": count_leaves(new),
            "keys_compared": sorted(new),
            "mismatches_vs_stored": diffs[:50],
            "n_mismatches_vs_stored": len(diffs),
            "table_unchanged_by_s_ties": table_same,
            "primary_same_after_s_ties": not diffs_again,
        },
        "promise_2_s_ties": json.loads(json.dumps(st, default=str)),
        "hand_predictions": hand,
        "hand_all_match": all(r["match"] for r in hand),
        "python": sys.version.split()[0],
        "seconds": round(time.time() - t0, 1),
    }


def summary_lines(res):
    p1, st = res["promise_1_primary_unchanged"], res["promise_2_s_ties"]
    k2, k4 = st.get("K2") or {}, st.get("K4") or {}

    def r(x):
        return round(x, 4) if isinstance(x, float) else x

    return [
        "CHECK promise1 pass=%s fields=%s mismatches=%s table_unchanged=%s same_after=%s" % (
            p1["pass"], p1["fields_compared"], p1["n_mismatches_vs_stored"], p1["table_unchanged_by_s_ties"],
            p1["primary_same_after_s_ties"]),
        "CHECK s_ties n=%s early=%s late=%s added=%s" % (st.get("n_analysis"), st.get("n_early"), st.get("n_late"),
                                                        json.dumps(st.get("added_by_era"), sort_keys=True)),
        "CHECK s_ties K2 g %s -> %s p=%s" % (r(k2.get("median_early")), r(k2.get("median_late")), r(k2.get("p_one_sided"))),
        "CHECK s_ties K4 raw=%s adj=%s share=%s p_lower=%s share95=%s" % (
            r(k4.get("delta_raw")), r(k4.get("delta_adj")), r(k4.get("explained_share")), r(k4.get("p_one_sided_lower")),
            k4.get("explained_share_boot95")),
        "CHECK hand_all_match=%s %s" % (res["hand_all_match"],
                                        "; ".join("%s %s" % (x["item"], "ok" if x["match"] else "DIFF") for x in res["hand_predictions"])),
        "CHECK inputs csv_sha256=%s results_sha256=%s python=%s seconds=%s" % (
            res["inputs"]["csv"]["sha256"], res["inputs"]["results"]["sha256"], res["python"], res["seconds"]),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=INPUTS[0])
    ap.add_argument("--results", default=INPUTS[1])
    ap.add_argument("--fetch-base", default=None, help="download both inputs from this URL prefix first")
    ap.add_argument("--wait-minutes", type=float, default=0.0)
    ap.add_argument("--out-dir", default="out")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    csv_path, results_path = a.csv, a.results
    if a.fetch_base:
        csv_path, results_path = fetch(a.fetch_base, INPUTS, os.path.join(a.out_dir, "inputs"), a.wait_minutes)
    res = check(csv_path, results_path)
    with open(os.path.join(a.out_dir, "check_amendment3.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    lines = summary_lines(res)
    with open(os.path.join(a.out_dir, "CHECK-SUMMARY.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
