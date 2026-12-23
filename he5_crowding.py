"""holdout-era he5: is the public top 100 on Kaggle harder to rank because it is more crowded?

Pre-registered in PREREGISTRATION-he5.md (read that first; this file implements it). The he1 data code
(holdout_era.py) is used unchanged, fetched from commit 15dfd9a by fetch_frozen.py and imported from
--frozen-dir. Everything else here is stdlib only.

Crowding index G of one competition: the spread of public scores inside the public top 100 (90th minus
10th percentile), divided by the spread of public-minus-private score differences among mid-table teams
(public ranks 25-50%, same percentiles). Low G = the top 100 sit close together compared with the noise
of the public/private split.

AMENDMENT-3-he5-tied-boards.md (dated 2026-12-21) adds one sensitivity check, S-ties (s_ties_table and
s_ties_block below). It is reported only, never the basis of a claim, and changes no primary output: the
results file gains one key, "S_ties", and nothing else in it or in the per-competition CSV changes.

MV2 of Munim, Inc. (made with AI agents working in his name). Code: Apache-2.0.
Usage: python he5_crowding.py --data-dir /data --out-dir /out --frozen-dir /out/frozen --arm retro --late E2
"""
import argparse
import csv
import json
import math
import os
import random
import sys
import time

FROZEN_COMMIT = "15dfd9adeaee03f0fd920a9ac70d96ed9255f5ff"
FROZEN_SHA256 = "4cac57187147a76ef5e4432ed0b7f817786db6b4d70378a9c94042447fd76cbb"
# he1's published medians of rho100 (results/he1_results.json, run at a6bf320); gate R0 of the retro arm
HE1_RHO100_MEDIANS = {"E0": 0.5962796279627963, "E2": 0.4095949594959496}
SEED = 20261215
N_PERM = 10000
N_BOOT = 5000
TOP_RANK = 100
MIN_TOP = 30
MIN_B1 = 10
Q_LO, Q_HI = 0.10, 0.90
G_CLIP = (0.05, 20.0)
G5_MIN_EARLY = 15
G5_MIN_LATE = 12
BIG_FIELD = 400
F_PUBLIC = 0.3
CAL_NS = (300, 1000, 3000)
CAL_SIGMAS = (0.1, 0.3, 0.6, 1.0)
CAL_REPS = 60
CAL_TWO_ERA = 150
CAL_ERA_SIGMA_MULT = 2.0
CAL_TOP_NOISE_MULT = 3.0
# Amendment 3 (S-ties): a tied public top goes to the lower clip, a flat noise band to the upper clip
S_TIES_G = {"zero_width": G_CLIP[0], "zero_noise": G_CLIP[1]}


# ----------------------------------------------------------------- small pure helpers (tested)
def finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def quantile(xs, q):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        raise ValueError("empty")
    h = (n - 1) * q
    lo = int(math.floor(h))
    hi = min(lo + 1, n - 1)
    return s[lo] + (h - lo) * (s[hi] - s[lo])


def median(xs):
    return quantile(xs, 0.5)


def avg_ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for t in range(i, j + 1):
            r[order[t]] = avg
        i = j + 1
    return r


def pearson(x, y):
    n = len(x)
    if n < 3:
        return None
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx <= 0 or syy <= 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def spearman(x, y):
    return pearson(avg_ranks(x), avg_ranks(y))


def rho100_of(teams):
    """he1's rho100: Spearman of public vs private rank among teams with public rank <= 100
    (both ranks present), None with fewer than 30 such teams. Same definition as holdout_era.comp_metrics."""
    top = [t for t in teams if t.get("pub_rank") and t.get("priv_rank") and t["pub_rank"] <= TOP_RANK]
    if len(top) < MIN_TOP:
        return None
    return spearman([t["pub_rank"] for t in top], [t["priv_rank"] for t in top])


def crowding_metrics(teams, is_max):
    """teams: dicts with pub_rank, pub, priv (scores of the team's public-best submission).
    W = Q90 - Q10 of oriented public score among eligible teams with public rank <= 100.
    N = Q90 - Q10 of oriented (public - private) among eligible teams at positions 25-50% (he1's band).
    G = W / N; g = log(G clipped to G_CLIP). 'crowd_excluded' is set when G is not defined."""
    out = {"W": None, "N": None, "G": None, "g": None, "n_top": 0, "n_b1": 0, "crowd_excluded": None}
    sign = 1.0 if is_max else -1.0
    el = [t for t in teams if t.get("pub_rank") and t["pub_rank"] > 0
          and finite(t.get("pub")) and finite(t.get("priv"))]
    n = len(el)
    out["n_el"] = n
    el.sort(key=lambda t: (t["pub_rank"], -sign * t["pub"]))
    top = [sign * t["pub"] for t in el if t["pub_rank"] <= TOP_RANK]
    b1 = [sign * (el[i]["pub"] - el[i]["priv"]) for i in range(n) if 0.25 * n < i + 1 <= 0.5 * n]
    out["n_top"], out["n_b1"] = len(top), len(b1)
    if len(top) < MIN_TOP or len(b1) < MIN_B1:
        out["crowd_excluded"] = "few_top"
        return out
    w = quantile(top, Q_HI) - quantile(top, Q_LO)
    nz = quantile(b1, Q_HI) - quantile(b1, Q_LO)
    out["W"], out["N"] = w, nz
    if not (nz > 0):
        out["crowd_excluded"] = "zero_noise"
        return out
    if not (w > 0):
        out["crowd_excluded"] = "zero_width"
        return out
    out["G"] = w / nz
    out["g"] = math.log(min(max(out["G"], G_CLIP[0]), G_CLIP[1]))
    return out


def ols_line(x, y):
    """Least-squares intercept and slope of y on x (slope 0 when x is constant)."""
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx <= 0:
        return my, 0.0
    c = sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx
    return my - c * mx, c


def residuals(x, y):
    a, c = ols_line(x, y)
    return [b - (a + c * v) for v, b in zip(x, y)]


def adjusted_era_effect(g, y, late):
    """OLS of y on [1, g, late] (late is 0/1). delta_raw = mean(y | late) - mean(y | early);
    delta_adj = coefficient of late (Frisch-Waugh); slope = coefficient of g in the same model;
    explained_share = 1 - delta_adj / delta_raw. None when an era has fewer than 2 rows."""
    i1 = [i for i, v in enumerate(late) if v]
    i0 = [i for i, v in enumerate(late) if not v]
    if len(i1) < 2 or len(i0) < 2:
        return None
    m1 = sum(y[i] for i in i1) / len(i1)
    m0 = sum(y[i] for i in i0) / len(i0)
    ry = residuals(g, y)
    rl = residuals(g, [1.0 if v else 0.0 for v in late])
    den = sum(v * v for v in rl)
    if den <= 0:
        return None
    d_adj = sum(a * b for a, b in zip(rl, ry)) / den
    g1 = sum(g[i] for i in i1) / len(i1)
    g0 = sum(g[i] for i in i0) / len(i0)
    gc = [g[i] - (g1 if late[i] else g0) for i in range(len(g))]
    yc = [y[i] - (m1 if late[i] else m0) for i in range(len(y))]
    sgg = sum(v * v for v in gc)
    slope = (sum(a * b for a, b in zip(gc, yc)) / sgg) if sgg > 0 else 0.0
    d_raw = m1 - m0
    return {"n_early": len(i0), "n_late": len(i1), "delta_raw": d_raw, "delta_adj": d_adj, "slope_g": slope,
            "mean_g_early": g0, "mean_g_late": g1,
            "explained_share": (1.0 - d_adj / d_raw) if d_raw != 0 else None}


def perm_adjusted(g, y, late, n_perm=N_PERM, seed=SEED):
    """adjusted_era_effect plus a one-sided permutation p that delta_adj is negative (era labels shuffled)."""
    obs = adjusted_era_effect(g, y, late)
    if obs is None:
        return None
    rng = random.Random(seed)
    ry = residuals(g, y)
    lab = [1.0 if v else 0.0 for v in late]
    cnt = 0
    for _ in range(n_perm):
        rng.shuffle(lab)
        rl = residuals(g, lab)
        den = sum(v * v for v in rl)
        d = (sum(a * b for a, b in zip(rl, ry)) / den) if den > 0 else 0.0
        if d <= obs["delta_adj"] + 1e-12:
            cnt += 1
    obs["p_one_sided_lower"] = (cnt + 1) / (n_perm + 1)
    return obs


def boot_adjusted(g, y, late, n_boot=N_BOOT, seed=SEED):
    """Bootstrap 95% intervals (competitions resampled within era) for delta_adj and explained_share."""
    rng = random.Random(seed)
    i1 = [i for i, v in enumerate(late) if v]
    i0 = [i for i, v in enumerate(late) if not v]
    ds, ss = [], []
    if len(i1) < 2 or len(i0) < 2:
        return {"delta_adj_boot95": None, "explained_share_boot95": None, "n_boot_used": 0}
    for _ in range(n_boot):
        idx = [i0[rng.randrange(len(i0))] for _ in i0] + [i1[rng.randrange(len(i1))] for _ in i1]
        r = adjusted_era_effect([g[i] for i in idx], [y[i] for i in idx], [late[i] for i in idx])
        if r is None:
            continue
        ds.append(r["delta_adj"])
        if r["explained_share"] is not None:
            ss.append(r["explained_share"])
    return {"delta_adj_boot95": [quantile(ds, 0.025), quantile(ds, 0.975)] if ds else None,
            "explained_share_boot95": [quantile(ss, 0.025), quantile(ss, 0.975)] if ss else None,
            "n_boot_used": len(ds)}


def perm_test_median_diff(a, b, n_perm=N_PERM, seed=SEED):
    """One-sided p for median(b) - median(a) > 0 (labels shuffled). Same definition as he1."""
    obs = median(b) - median(a)
    rng = random.Random(seed)
    pool = list(a) + list(b)
    na = len(a)
    cnt = 0
    for _ in range(n_perm):
        rng.shuffle(pool)
        if median(pool[na:]) - median(pool[:na]) >= obs - 1e-12:
            cnt += 1
    return obs, (cnt + 1) / (n_perm + 1)


def spearman_perm(x, y, n_perm=N_PERM, seed=SEED):
    """One-sided permutation p that the Spearman correlation is positive."""
    obs = spearman(x, y)
    if obs is None:
        return None, None
    rng = random.Random(seed)
    yy = list(y)
    cnt = 0
    for _ in range(n_perm):
        rng.shuffle(yy)
        r = spearman(x, yy)
        if r is not None and r >= obs - 1e-12:
            cnt += 1
    return obs, (cnt + 1) / (n_perm + 1)


# ----------------------------------------------------------------- simulation calibration (gate C5)
def sim_leaderboard(rng, n_teams, sigma1, f=F_PUBLIC, top_noise_mult=1.0):
    """One simulated leaderboard (higher is better): skill ~ N(0,1), public = skill + noise(sigma1),
    private = skill + independent noise(sigma1 * sqrt(f / (1 - f))). With top_noise_mult > 1 the top
    10% of teams by skill get that many times more public noise (a top-specific disturbance that the
    mid-table noise estimate cannot see)."""
    sigma2 = sigma1 * math.sqrt(f / (1.0 - f))
    skills = [rng.gauss(0.0, 1.0) for _ in range(n_teams)]
    skills.sort(reverse=True)
    pub, priv = [], []
    for j, s in enumerate(skills):
        s1 = sigma1 * (top_noise_mult if j < 0.1 * n_teams else 1.0)
        pub.append(s + rng.gauss(0.0, s1))
        priv.append(s + rng.gauss(0.0, sigma2))
    pr, vr = [0] * n_teams, [0] * n_teams
    for r, i in enumerate(sorted(range(n_teams), key=lambda i: -pub[i])):
        pr[i] = r + 1
    for r, i in enumerate(sorted(range(n_teams), key=lambda i: -priv[i])):
        vr[i] = r + 1
    return [{"pub_rank": pr[i], "priv_rank": vr[i], "pub": pub[i], "priv": priv[i]} for i in range(n_teams)]


def calibrate(seed=SEED + 100, reps=CAL_REPS, ns=CAL_NS, sigmas=CAL_SIGMAS, n_two_era=CAL_TWO_ERA):
    """Gate C5. (a) pooled Spearman(g, rho100) over a grid of field sizes and noise levels >= 0.6;
    (b) within each field size the cell medians of G and of rho100 fall strictly as the noise rises;
    (c) in a two-era simulation where only the noise doubles, G explains at least half of the drop in
    rho100, and where only a top-specific disturbance is added, G explains at most a quarter of it."""
    rng = random.Random(seed)
    res = {"seed": seed, "reps": reps, "f_public": F_PUBLIC, "cells": {}}
    gs, rs = [], []
    for n in ns:
        for s in sigmas:
            cg, cr = [], []
            for _ in range(reps):
                lb = sim_leaderboard(rng, n, s)
                cm = crowding_metrics(lb, True)
                r = rho100_of(lb)
                if cm["g"] is not None and r is not None:
                    cg.append(cm["G"])
                    cr.append(r)
                    gs.append(cm["g"])
                    rs.append(r)
            res["cells"]["n%d_s%s" % (n, s)] = {"n_teams": n, "sigma1": s, "n": len(cg),
                                                 "median_G": median(cg) if cg else None,
                                                 "median_rho100": median(cr) if cr else None}
    res["pooled_spearman_g_rho100"] = spearman(gs, rs) if len(gs) >= 3 else None
    mono = True
    for n in ns:
        mg = [res["cells"]["n%d_s%s" % (n, s)]["median_G"] for s in sigmas]
        mr = [res["cells"]["n%d_s%s" % (n, s)]["median_rho100"] for s in sigmas]
        if any(v is None for v in mg + mr):
            mono = False
            continue
        if any(not (a > b) for a, b in zip(mg, mg[1:])) or any(not (a > b) for a, b in zip(mr, mr[1:])):
            mono = False
    res["monotone_in_noise"] = mono
    res["two_era"] = {}
    for name, sig_mult, top_mult in (("pure_crowding", CAL_ERA_SIGMA_MULT, 1.0),
                                     ("top_specific", 1.0, CAL_TOP_NOISE_MULT)):
        g, y, late = [], [], []
        for era in (0, 1):
            for _ in range(n_two_era):
                n = int(round(math.exp(rng.uniform(math.log(200.0), math.log(4000.0)))))
                s = math.exp(rng.uniform(math.log(0.1), math.log(1.0)))
                if era:
                    lb = sim_leaderboard(rng, n, s * sig_mult, top_noise_mult=top_mult)
                else:
                    lb = sim_leaderboard(rng, n, s)
                cm = crowding_metrics(lb, True)
                r = rho100_of(lb)
                if cm["g"] is not None and r is not None:
                    g.append(cm["g"])
                    y.append(r)
                    late.append(era)
        res["two_era"][name] = adjusted_era_effect(g, y, late)
    a_ok = res["pooled_spearman_g_rho100"] is not None and res["pooled_spearman_g_rho100"] >= 0.6
    pc, ts = res["two_era"]["pure_crowding"], res["two_era"]["top_specific"]
    c_ok = bool(pc and ts and pc["delta_raw"] < 0 and ts["delta_raw"] < 0
                and pc["explained_share"] is not None and pc["explained_share"] >= 0.5
                and ts["explained_share"] is not None and ts["explained_share"] <= 0.25)
    res["C5a_pass"], res["C5b_pass"], res["C5c_pass"] = bool(a_ok), bool(mono), c_ok
    res["C5_pass"] = bool(a_ok and mono and c_ok)
    return res


# ----------------------------------------------------------------- analysis of a per-competition table (tested)
def summ(xs):
    xs = [v for v in xs if v is not None]
    if not xs:
        return {"n": 0}
    return {"n": len(xs), "median": median(xs), "q25": quantile(xs, 0.25), "q75": quantile(xs, 0.75)}


def lower_in_late(early, late, n_perm, seed):
    """One-sided test that the late-era median is LOWER than the early-era median."""
    obs, p = perm_test_median_diff(late, early, n_perm, seed)
    return {"n_early": len(early), "n_late": len(late), "median_early": median(early), "median_late": median(late),
            "diff_early_minus_late": obs, "p_one_sided": p}


def k_block(rows_early, rows_late, n_perm, n_boot, seed):
    """K1 (rho100 lower), K2 (g lower) and K4 (era effect on rho100 after adjusting for g) for two row sets."""
    out = {"K1": lower_in_late([r["rho100"] for r in rows_early], [r["rho100"] for r in rows_late], n_perm, seed),
           "K2": lower_in_late([r["g"] for r in rows_early], [r["g"] for r in rows_late], n_perm, seed + 1)}
    both = rows_early + rows_late
    g = [r["g"] for r in both]
    y = [r["rho100"] for r in both]
    late = [0] * len(rows_early) + [1] * len(rows_late)
    k4 = perm_adjusted(g, y, late, n_perm, seed + 4)
    if k4 is not None:
        k4.update(boot_adjusted(g, y, late, n_boot, seed + 5))
    out["K4"] = k4
    return out


def analyse(table, early="E0", late="E2", n_perm=N_PERM, n_boot=N_BOOT, seed=SEED, c5_pass=True,
            late_from=None):
    """table: one dict per competition with excluded, era, year, deadline, n, rho100, g, G, C, Nrel."""
    inc = [r for r in table if r.get("excluded") is None]
    with_rho = [r for r in inc if r.get("rho100") is not None]
    a = [r for r in with_rho if r.get("g") is not None]
    eras = sorted({r["era"] for r in inc if r.get("era")})
    by = {e: [r for r in a if r["era"] == e] for e in eras}
    res = {"early": early, "late": late, "n_included_he1_rules": len(inc), "n_with_rho100": len(with_rho),
           "n_analysis": len(a), "n_analysis_by_era": {e: len(v) for e, v in by.items()},
           "crowd_exclusions": {}, "share_g_clipped": None}
    for r in with_rho:
        if r.get("g") is None:
            k = r.get("crowd_excluded") or "unknown"
            res["crowd_exclusions"][k] = res["crowd_exclusions"].get(k, 0) + 1
    if a:
        res["share_g_clipped"] = sum(1 for r in a if r.get("G") is not None
                                     and not (G_CLIP[0] <= r["G"] <= G_CLIP[1])) / len(a)
    res["rho100_medians_all_included"] = {e: (median([r["rho100"] for r in with_rho if r["era"] == e])
                                              if any(r["era"] == e for r in with_rho) else None) for e in eras}
    res["era_summary"] = {e: {k: summ([r.get(k) for r in v]) for k in ("rho100", "G", "g", "C", "Nrel", "n")}
                          for e, v in by.items()}
    re_, rl_ = by.get(early, []), by.get(late, [])
    g5 = len(re_) >= G5_MIN_EARLY and len(rl_) >= G5_MIN_LATE
    res["G5_pass"] = g5
    res["C5_pass"] = bool(c5_pass)
    ok = bool(g5 and c5_pass)
    if len(re_) >= 2 and len(rl_) >= 2:
        res.update(k_block(re_, rl_, n_perm, n_boot, seed))
        res["K1"]["supported"] = bool(ok and res["K1"]["p_one_sided"] < 0.05)
        res["K2"]["supported"] = bool(ok and res["K2"]["p_one_sided"] < 0.05)
        k4 = res["K4"]
        res["crowding_account_supported"] = bool(
            res["K1"]["supported"] and res["K2"]["supported"] and k4 is not None
            and k4["p_one_sided_lower"] >= 0.05 and k4["explained_share"] is not None
            and k4["explained_share"] >= 0.5)
        # secondary: is it compression (top-100 width / private spread) or a noisier split (noise / private spread)?
        for key, name, direction in (("C", "S_compression_logC_lower", "lower"), ("Nrel", "S_noise_logNrel_higher", "higher")):
            xe = [math.log(r[key]) for r in re_ if finite(r.get(key)) and r[key] > 0]
            xl = [math.log(r[key]) for r in rl_ if finite(r.get(key)) and r[key] > 0]
            if len(xe) >= 10 and len(xl) >= 10:
                if direction == "lower":
                    res[name] = lower_in_late(xe, xl, n_perm, seed + 6)
                else:
                    obs, p = perm_test_median_diff(xe, xl, n_perm, seed + 7)
                    res[name] = {"n_early": len(xe), "n_late": len(xl), "median_early": median(xe),
                                 "median_late": median(xl), "diff_late_minus_early": obs, "p_one_sided": p}
        ne = [math.log(r["n"]) for r in re_ if finite(r.get("n")) and r["n"] > 0]
        nl = [math.log(r["n"]) for r in rl_ if finite(r.get("n")) and r["n"] > 0]
        if len(ne) >= 10 and len(nl) >= 10:
            obs, p = perm_test_median_diff(ne, nl, n_perm, seed + 8)
            res["S_field_size_logn_higher"] = {"median_n_early": math.exp(median(ne)), "median_n_late": math.exp(median(nl)),
                                               "diff_log_late_minus_early": obs, "p_one_sided": p}
        # robustness: big fields only (top 100 is at most a quarter of the field)
        be = [r for r in re_ if finite(r.get("n")) and r["n"] >= BIG_FIELD]
        bl = [r for r in rl_ if finite(r.get("n")) and r["n"] >= BIG_FIELD]
        if len(be) >= 10 and len(bl) >= 10:
            res["robust_big_field"] = k_block(be, bl, n_perm, n_boot, seed + 20)
        if late_from:
            sl = [r for r in rl_ if str(r.get("deadline") or "") >= late_from]
            if len(sl) >= 10:
                res["robust_late_from"] = dict(k_block(re_, sl, n_perm, n_boot, seed + 40), late_from=late_from)
    # K3: does g track rho100 across competitions?
    if len(a) >= 12:
        rho, p = spearman_perm([r["g"] for r in a], [r["rho100"] for r in a], n_perm, seed + 2)
        res["K3_all_eras"] = {"n": len(a), "spearman_g_rho100": rho, "p_one_sided": p,
                              "supported": bool(ok and p is not None and p < 0.05)}
    if len(rl_) >= 12:
        rho, p = spearman_perm([r["g"] for r in rl_], [r["rho100"] for r in rl_], n_perm, seed + 3)
        res["K3_late_only"] = {"n": len(rl_), "spearman_g_rho100": rho, "p_one_sided": p,
                               "supported": bool(ok and p is not None and p < 0.05)}
    years = sorted({r["year"] for r in a if r.get("year")})
    res["exploratory_by_year"] = {str(yv): {"n": sum(1 for r in a if r.get("year") == yv),
                                            "median_G": median([r["G"] for r in a if r.get("year") == yv]),
                                            "median_rho100": median([r["rho100"] for r in a if r.get("year") == yv])}
                                  for yv in years}
    return res


# ----------------------------------------------------------------- Amendment 3: S-ties (reported only, tested)
def s_ties_table(table):
    """AMENDMENT-3-he5-tied-boards.md. A copy of the table in which a tied public top (zero_width, N > 0)
    gets G = 0.05 and a flat noise band (zero_noise, W > 0) gets G = 20, with g = ln G. Rows where both
    W and N are 0, few_top rows and rows that already have g are copied unchanged. The input table and its
    rows are never modified. Changed rows carry "s_ties" = the old crowd_excluded reason."""
    out = []
    for r in table:
        r2 = dict(r)
        k = r.get("crowd_excluded")
        if r.get("g") is None and k in S_TIES_G:
            other = r.get("N") if k == "zero_width" else r.get("W")
            if finite(other) and other > 0:
                r2["G"] = S_TIES_G[k]
                r2["g"] = math.log(S_TIES_G[k])
                r2["s_ties"] = k
        out.append(r2)
    return out


def s_ties_block(table, early="E0", late="E2", n_perm=N_PERM, n_boot=N_BOOT, seed=SEED):
    """K2 and K4 re-run on the S-ties set exactly as in analyse (same row filters, order, seeds and counts).
    Reported beside the primary K2 and K4, never the basis of a claim: no 'supported' flags are set."""
    t2 = s_ties_table(table)
    a = [r for r in t2 if r.get("excluded") is None and r.get("rho100") is not None and r.get("g") is not None]
    re_ = [r for r in a if r.get("era") == early]
    rl_ = [r for r in a if r.get("era") == late]
    added = {}
    for r in a:
        if r.get("s_ties"):
            d = added.setdefault(r["s_ties"], {})
            d[r.get("era")] = d.get(r.get("era"), 0) + 1
    res = {"rule": "AMENDMENT-3-he5-tied-boards.md", "reported_only": True, "early": early, "late": late,
           "n_analysis": len(a), "n_early": len(re_), "n_late": len(rl_), "added_by_era": added}
    if len(re_) >= 2 and len(rl_) >= 2:
        kb = k_block(re_, rl_, n_perm, n_boot, seed)
        res["K2"] = kb["K2"]
        res["K4"] = kb["K4"]
    return res


# ----------------------------------------------------------------- data (frozen he1 code)
def load_tables(he, data_dir):
    """Same assembly as holdout_era.run (frozen), kept per team instead of summarised."""
    paths, data_rec = he.get_data(data_dir)
    comps = he.build_competitions(paths)
    tcols = he.read_cols(paths["nodes_team.parquet"],
                         ["Id", "CompetitionId", "PublicLeaderboardRank", "PrivateLeaderboardRank", "IsBenchmark"])
    team_comp, team_ranks, sign_of_team = {}, {}, {}
    for i, tid in enumerate(tcols["Id"]):
        cid = tcols["CompetitionId"][i]
        if tcols["IsBenchmark"][i]:
            continue
        comp = comps.get(cid)
        if comp is None or comp["is_max"] is None:
            continue
        team_comp[tid] = cid
        team_ranks[tid] = (he.as_int(tcols["PublicLeaderboardRank"][i]), he.as_int(tcols["PrivateLeaderboardRank"][i]))
        sign_of_team[tid] = 1.0 if comp["is_max"] else -1.0
    del tcols
    s = he.read_cols(paths["nodes_submission.parquet"],
                     ["Id", "TeamId", "IsAfterDeadline", "IsSelected", "PublicScoreFullPrecision",
                      "PrivateScoreFullPrecision", "SourceKernelVersionId"])
    rows = zip(s["Id"], s["TeamId"], s["IsAfterDeadline"], s["IsSelected"],
               (he.as_float(v) for v in s["PublicScoreFullPrecision"]),
               (he.as_float(v) for v in s["PrivateScoreFullPrecision"]), s["SourceKernelVersionId"])
    best = he.pick_public_best(rows, sign_of_team)
    del s, rows
    per_comp = {}
    for tid, cid in team_comp.items():
        pr, vr = team_ranks[tid]
        b = best.get(tid)
        per_comp.setdefault(cid, []).append({"pub_rank": pr, "priv_rank": vr, "pub": b[0] if b else None,
                                             "priv": b[1] if b else None, "kernel": b[2] if b else False})
    return comps, per_comp, data_rec


def build_table(he, comps, per_comp):
    """One row per competition: he1's inclusion rules and rho100 from the frozen code, plus he5's metrics."""
    table = []
    for cid, comp in sorted(comps.items(), key=lambda kv: (kv[1]["deadline"] or "", kv[0])):
        row = {k: comp.get(k) for k in ("id", "slug", "segment", "deadline", "era", "year", "total_teams",
                                        "time_shifted")}
        reason = None
        if comp["is_max"] is None:
            reason = "unknown_direction"
        elif (comp["segment"] or "").strip().lower() in he.EXCLUDED_SEGMENTS:
            reason = "segment"
        elif comp["era"] is None:
            reason = "deadline_outside_eras"
        teams = per_comp.get(cid, [])
        m = he.comp_metrics(teams, bool(comp["is_max"])) if comp["is_max"] is not None else {}
        for k in ("n", "scale", "O", "rho100", "ret10"):
            row[k] = m.get(k)
        if reason is None:
            reason = m.get("excluded")
        row["excluded"] = reason
        row["seg_group"] = "playground" if (comp["segment"] or "").strip().lower() == "playground" else "main"
        if comp["is_max"] is not None:
            cm = crowding_metrics(teams, bool(comp["is_max"]))
            row["rho100_he5"] = rho100_of(teams)
            for k in ("W", "N", "G", "g", "n_top", "n_b1", "crowd_excluded"):
                row[k] = cm[k]
            sc = m.get("scale")
            if finite(sc) and sc > 0 and cm["W"] is not None:
                row["C"] = cm["W"] / sc
                row["Nrel"] = cm["N"] / sc
        table.append(row)
    return table


def run(data_dir, out_dir, frozen_dir, arm="retro", late="E2", he_module="holdout_era", late_from=None,
        n_perm=N_PERM, n_boot=N_BOOT):
    t0 = time.time()
    os.makedirs(out_dir, exist_ok=True)
    cal = calibrate()
    with open(os.path.join(out_dir, "he5_calibration.json"), "w", encoding="utf-8") as f:
        json.dump(cal, f, indent=1)
    print(json.dumps({k: cal[k] for k in ("C5a_pass", "C5b_pass", "C5c_pass", "C5_pass",
                                          "pooled_spearman_g_rho100", "two_era")}, indent=1))

    sys.path.insert(0, os.path.abspath(frozen_dir))
    he = __import__(he_module)
    sha = he.sha256_file(os.path.join(frozen_dir, he_module + ".py"))
    frozen = {"module": he_module, "commit": FROZEN_COMMIT if he_module == "holdout_era" else None,
              "sha256": sha, "matches_he1_frozen": sha == FROZEN_SHA256}
    comps, per_comp, data_rec = load_tables(he, data_dir)
    table = build_table(he, comps, per_comp)
    del per_comp

    res = {"arm": arm, "frozen": frozen, "data": data_rec, "seed": SEED, "n_perm": n_perm, "n_boot": n_boot,
           "n_competitions_in_data": len(comps)}
    both = [(r["rho100"], r["rho100_he5"]) for r in table if "rho100_he5" in r]
    diffs = [abs(x - y) for x, y in both if x is not None and y is not None]
    res["R0b_rho100_same_as_frozen"] = {"n_compared": len(diffs), "max_abs_diff": max(diffs) if diffs else None,
                                        "n_none_mismatch": sum(1 for x, y in both if (x is None) != (y is None))}
    res["R0b_pass"] = bool(diffs) and max(diffs) < 1e-12 and res["R0b_rho100_same_as_frozen"]["n_none_mismatch"] == 0
    res.update(analyse(table, "E0", late, n_perm, n_boot, SEED, cal["C5_pass"], late_from))
    res["S_ties"] = s_ties_block(table, "E0", late, n_perm, n_boot, SEED)  # Amendment 3, reported only
    if arm == "retro":
        got = res["rho100_medians_all_included"]
        r0 = all(got.get(e) is not None and abs(got[e] - v) < 1e-9 for e, v in HE1_RHO100_MEDIANS.items())
        res["R0_reproduces_he1_medians"] = {"expected": HE1_RHO100_MEDIANS, "got": {e: got.get(e) for e in HE1_RHO100_MEDIANS}}
        res["R0_pass"] = bool(r0 and frozen["matches_he1_frozen"])
    res["seconds"] = round(time.time() - t0, 1)

    keep = ["id", "slug", "segment", "seg_group", "deadline", "era", "year", "total_teams", "time_shifted", "n",
            "scale", "O", "ret10", "rho100", "rho100_he5", "n_top", "n_b1", "W", "N", "G", "g", "C", "Nrel",
            "excluded", "crowd_excluded"]
    with open(os.path.join(out_dir, "he5_competitions.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(keep)
        for r in table:
            w.writerow([r.get(k) for k in keep])
    with open(os.path.join(out_dir, "he5_results.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=str)
    print(json.dumps({k: v for k, v in res.items() if not k.startswith("exploratory")}, indent=1, default=str))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="/data")
    ap.add_argument("--out-dir", default="/out")
    ap.add_argument("--frozen-dir", default="/out/frozen")
    ap.add_argument("--arm", choices=("retro", "prospective"), default="retro")
    ap.add_argument("--late", default="E2", help="late era label (E2 for the retro arm, E3 for the prospective arm)")
    ap.add_argument("--he-module", default="holdout_era", help="data module in --frozen-dir (he3's file for the prospective arm)")
    ap.add_argument("--late-from", default=None, help="YYYY-MM-DD: robustness block on late-era deadlines from this date")
    ap.add_argument("--n-perm", type=int, default=N_PERM)
    ap.add_argument("--n-boot", type=int, default=N_BOOT)
    a = ap.parse_args(argv)
    run(a.data_dir, a.out_dir, a.frozen_dir, a.arm, a.late, a.he_module, a.late_from, a.n_perm, a.n_boot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
