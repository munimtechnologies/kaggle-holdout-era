"""Tests for he5_crowding.py (stdlib only). MV2 of Munim, Inc. (made with AI agents). Apache-2.0."""
import copy
import math
import random
import unittest

import he5_crowding as h5


def ladder(n=400, is_max=True, dmul=10.0, const_d=None, flat_top=False):
    """Oriented public x = 1000 - i for public rank i; gap d = (i % 5) * dmul (or const_d)."""
    teams = []
    for i in range(1, n + 1):
        x = 1000.0 - i
        if flat_top and i <= 100:
            x = 950.0
        d = const_d if const_d is not None else (i % 5) * dmul
        pub, priv = x, x - d
        if not is_max:
            pub, priv = -pub, -priv
        teams.append({"pub_rank": i, "priv_rank": i, "pub": pub, "priv": priv})
    return teams


def row(era, g, rho, n=1000, year=2021, deadline="2021-06-01"):
    return {"excluded": None, "era": era, "year": year, "deadline": deadline, "n": n, "rho100": rho, "g": g,
            "G": math.exp(g), "C": None, "Nrel": None, "crowd_excluded": None}


def crowded_table(n_early=16, n_late=13):
    t = [row("E0", 1.0 + 0.01 * i, 0.5 + 0.1 * (1.0 + 0.01 * i)) for i in range(n_early)]
    t += [row("E2", -1.0 + 0.01 * i, 0.5 + 0.1 * (-1.0 + 0.01 * i), year=2025, deadline="2025-06-01")
          for i in range(n_late)]
    return t


def tie(era, kind, rho, w, nz, excluded=None, year=2025, deadline="2025-06-01"):
    """A row whose index is undefined: kind is 'zero_width', 'zero_noise' or 'few_top'."""
    return {"excluded": excluded, "era": era, "year": year, "deadline": deadline, "n": 1000, "rho100": rho,
            "W": w, "N": nz, "G": None, "g": None, "C": None, "Nrel": None, "crowd_excluded": kind}


def tied_table():
    """crowded_table plus: two tied tops in E2, one flat noise band in E0 (W > 0), one board with both
    W = 0 and N = 0 in E2, and one tied top that he1's rules already exclude."""
    t = crowded_table()
    t.append(tie("E2", "zero_width", 0.1, 0.0, 2.0))
    t.append(tie("E0", "zero_noise", 0.9, 1.0, 0.0, year=2021, deadline="2021-07-01"))
    t.append(tie("E2", "zero_width", 0.2, 0.0, 3.0, deadline="2025-08-01"))
    t.append(tie("E2", "zero_noise", 0.3, 0.0, 0.0, deadline="2025-09-01"))
    t.append(tie("E2", "zero_width", 0.4, 0.0, 1.0, excluded="few_teams", deadline="2025-10-01"))
    return t


class TestCrowding(unittest.TestCase):
    def test_basic(self):
        m = h5.crowding_metrics(ladder(), True)
        self.assertIsNone(m["crowd_excluded"])
        self.assertEqual((m["n_el"], m["n_top"], m["n_b1"]), (400, 100, 100))
        self.assertAlmostEqual(m["W"], 79.2, places=9)
        self.assertAlmostEqual(m["N"], 40.0, places=9)
        self.assertAlmostEqual(m["G"], 1.98, places=9)
        self.assertAlmostEqual(m["g"], math.log(1.98), places=9)

    def test_lower_is_better(self):
        m = h5.crowding_metrics(ladder(is_max=False), False)
        self.assertIsNone(m["crowd_excluded"])
        self.assertAlmostEqual(m["G"], 1.98, places=9)

    def test_clip(self):
        m = h5.crowding_metrics(ladder(dmul=0.01), True)
        self.assertGreater(m["G"], 20.0)
        self.assertAlmostEqual(m["g"], math.log(20.0), places=12)

    def test_exclusions(self):
        z = h5.crowding_metrics(ladder(const_d=5.0), True)
        self.assertEqual(z["crowd_excluded"], "zero_noise")
        self.assertIsNone(z["G"])
        self.assertEqual(h5.crowding_metrics(ladder(flat_top=True), True)["crowd_excluded"], "zero_width")
        self.assertEqual(h5.crowding_metrics(ladder(n=25), True)["crowd_excluded"], "few_top")

    def test_rho100(self):
        self.assertAlmostEqual(h5.rho100_of(ladder(n=40)), 1.0, places=12)
        rev = ladder(n=40)
        for t in rev:
            t["priv_rank"] = 41 - t["pub_rank"]
        self.assertAlmostEqual(h5.rho100_of(rev), -1.0, places=12)
        self.assertIsNone(h5.rho100_of(ladder(n=25)))
        big = ladder(n=400)
        for t in big:
            if t["pub_rank"] > 100:
                t["priv_rank"] = 501 - t["pub_rank"]
        self.assertAlmostEqual(h5.rho100_of(big), 1.0, places=12)
        gaps = ladder(n=40)
        for t in gaps[:15]:
            t["priv_rank"] = None
        self.assertIsNone(h5.rho100_of(gaps))


class TestRegression(unittest.TestCase):
    def test_ols(self):
        a, c = h5.ols_line([0.0, 1.0, 2.0, 3.0], [1.0, 3.0, 5.0, 7.0])
        self.assertAlmostEqual(a, 1.0, places=12)
        self.assertAlmostEqual(c, 2.0, places=12)
        for v in h5.residuals([0.0, 1.0, 2.0, 3.0], [1.0, 3.0, 5.0, 7.0]):
            self.assertAlmostEqual(v, 0.0, places=12)
        self.assertEqual(h5.ols_line([1.0, 1.0, 1.0], [1.0, 2.0, 3.0]), (2.0, 0.0))

    def test_pure_crowding_is_fully_explained(self):
        g = [2.0, 3.0, 4.0, 5.0, 0.0, 1.0, 2.0, 3.0]
        late = [0, 0, 0, 0, 1, 1, 1, 1]
        r = h5.adjusted_era_effect(g, [0.1 * v for v in g], late)
        self.assertAlmostEqual(r["delta_raw"], -0.2, places=9)
        self.assertAlmostEqual(r["delta_adj"], 0.0, places=9)
        self.assertAlmostEqual(r["explained_share"], 1.0, places=9)
        self.assertAlmostEqual(r["slope_g"], 0.1, places=9)
        self.assertEqual((r["n_early"], r["n_late"]), (4, 4))

    def test_top_specific_is_not_explained(self):
        g = [0.0, 1.0, 2.0, 3.0, 0.0, 1.0, 2.0, 3.0]
        late = [0, 0, 0, 0, 1, 1, 1, 1]
        r = h5.adjusted_era_effect(g, [0.1 * v - 0.2 * l for v, l in zip(g, late)], late)
        self.assertAlmostEqual(r["delta_raw"], -0.2, places=9)
        self.assertAlmostEqual(r["delta_adj"], -0.2, places=9)
        self.assertAlmostEqual(r["explained_share"], 0.0, places=9)

    def test_mixed(self):
        g = [2.0, 3.0, 4.0, 5.0, 0.0, 1.0, 2.0, 3.0]
        late = [0, 0, 0, 0, 1, 1, 1, 1]
        r = h5.adjusted_era_effect(g, [0.1 * v - 0.1 * l for v, l in zip(g, late)], late)
        self.assertAlmostEqual(r["delta_raw"], -0.3, places=9)
        self.assertAlmostEqual(r["delta_adj"], -0.1, places=9)
        self.assertAlmostEqual(r["explained_share"], 2.0 / 3.0, places=9)

    def test_too_few(self):
        self.assertIsNone(h5.adjusted_era_effect([0.0, 1.0, 2.0, 3.0], [1.0, 2.0, 3.0, 4.0], [0, 0, 0, 1]))

    def test_perm_and_boot(self):
        g = [float(i % 5) for i in range(20)]
        late = [0] * 10 + [1] * 10
        y = [0.1 * g[i] - 1.0 * late[i] + 0.001 * i for i in range(20)]
        r = h5.perm_adjusted(g, y, late, n_perm=200, seed=3)
        self.assertAlmostEqual(r["delta_adj"], -0.99, places=9)
        self.assertAlmostEqual(r["slope_g"], 0.101, places=9)
        self.assertLess(r["p_one_sided_lower"], 0.05)
        b = h5.boot_adjusted(g, y, late, n_boot=100, seed=3)
        self.assertEqual(b["n_boot_used"], 100)
        self.assertLessEqual(b["delta_adj_boot95"][0], b["delta_adj_boot95"][1])
        self.assertLess(b["delta_adj_boot95"][1], -0.9)


class TestStats(unittest.TestCase):
    def test_quantile(self):
        self.assertAlmostEqual(h5.quantile(list(range(1, 101)), 0.9) - h5.quantile(list(range(1, 101)), 0.1), 79.2)
        self.assertEqual(h5.median([4, 1, 2, 3]), 2.5)

    def test_perm_median(self):
        a = [float(v) for v in range(1, 11)]
        b = [float(v) for v in range(101, 111)]
        obs, p = h5.perm_test_median_diff(a, b, n_perm=500, seed=1)
        self.assertAlmostEqual(obs, 100.0)
        self.assertLess(p, 0.02)
        obs2, p2 = h5.perm_test_median_diff(b, a, n_perm=500, seed=1)
        self.assertAlmostEqual(obs2, -100.0)
        self.assertEqual(p2, 1.0)

    def test_spearman_perm(self):
        x = [float(v) for v in range(20)]
        rho, p = h5.spearman_perm(x, list(x), n_perm=300, seed=2)
        self.assertAlmostEqual(rho, 1.0, places=12)
        self.assertLess(p, 0.02)


class TestSimulation(unittest.TestCase):
    def test_shape(self):
        lb = h5.sim_leaderboard(random.Random(3), 200, 0.3)
        self.assertEqual(len(lb), 200)
        self.assertEqual(sorted(t["pub_rank"] for t in lb), list(range(1, 201)))
        self.assertEqual(sorted(t["priv_rank"] for t in lb), list(range(1, 201)))
        first = [t for t in lb if t["pub_rank"] == 1][0]
        self.assertEqual(first["pub"], max(t["pub"] for t in lb))
        self.assertEqual(len(h5.sim_leaderboard(random.Random(4), 150, 0.3, top_noise_mult=3.0)), 150)

    def test_calibrate_small(self):
        res = h5.calibrate(seed=5, reps=6, ns=(300,), sigmas=(0.1, 1.0), n_two_era=8)
        lo, hi = res["cells"]["n300_s0.1"], res["cells"]["n300_s1.0"]
        self.assertEqual(lo["n"], 6)
        self.assertGreater(lo["median_G"], hi["median_G"])
        self.assertGreater(lo["median_rho100"], hi["median_rho100"])
        self.assertTrue(res["monotone_in_noise"])
        self.assertIsNotNone(res["two_era"]["pure_crowding"])
        self.assertIsNotNone(res["two_era"]["top_specific"])
        self.assertIn("C5_pass", res)


class TestAnalyse(unittest.TestCase):
    def test_crowding_account(self):
        table = crowded_table()
        table.append({"excluded": "few_teams", "era": "E0", "year": 2021, "deadline": "2021-01-01", "n": 50,
                      "rho100": None, "g": None, "G": None})
        extra = row("E2", 0.0, 0.9, year=2025, deadline="2025-07-01")
        extra.update(g=None, G=None, crowd_excluded="zero_noise")
        table.append(extra)
        res = h5.analyse(table, "E0", "E2", n_perm=300, n_boot=50, seed=1, late_from="2025-01-01")
        self.assertEqual((res["n_included_he1_rules"], res["n_with_rho100"], res["n_analysis"]), (30, 30, 29))
        self.assertEqual(res["n_analysis_by_era"], {"E0": 16, "E2": 13})
        self.assertEqual(res["crowd_exclusions"], {"zero_noise": 1})
        self.assertEqual(res["share_g_clipped"], 0.0)
        self.assertAlmostEqual(res["rho100_medians_all_included"]["E0"], 0.6075, places=9)
        self.assertAlmostEqual(res["rho100_medians_all_included"]["E2"], 0.4065, places=9)
        self.assertTrue(res["G5_pass"])
        self.assertAlmostEqual(res["K1"]["diff_early_minus_late"], 0.2015, places=9)
        self.assertTrue(res["K1"]["supported"])
        self.assertAlmostEqual(res["K2"]["diff_early_minus_late"], 2.015, places=9)
        self.assertTrue(res["K2"]["supported"])
        self.assertAlmostEqual(res["K4"]["explained_share"], 1.0, places=6)
        self.assertGreaterEqual(res["K4"]["p_one_sided_lower"], 0.05)
        self.assertTrue(res["crowding_account_supported"])
        self.assertAlmostEqual(res["K3_all_eras"]["spearman_g_rho100"], 1.0, places=9)
        self.assertTrue(res["K3_all_eras"]["supported"])
        self.assertEqual(res["K3_late_only"]["n"], 13)
        self.assertIn("robust_big_field", res)
        self.assertEqual(res["robust_late_from"]["late_from"], "2025-01-01")
        self.assertEqual(sorted(res["exploratory_by_year"]), ["2021", "2025"])

    def test_gates_block_support(self):
        res = h5.analyse(crowded_table(), "E0", "E2", n_perm=100, n_boot=20, seed=1, c5_pass=False)
        self.assertFalse(res["K1"]["supported"])
        self.assertFalse(res["crowding_account_supported"])
        few = h5.analyse(crowded_table(n_late=5), "E0", "E2", n_perm=100, n_boot=20, seed=1)
        self.assertFalse(few["G5_pass"])
        self.assertFalse(few["K1"]["supported"])
        self.assertNotIn("K3_late_only", few)

    def test_missing_late_era(self):
        res = h5.analyse(crowded_table(n_late=0), "E0", "E3", n_perm=50, n_boot=10, seed=1)
        self.assertFalse(res["G5_pass"])
        self.assertNotIn("K1", res)
        self.assertIn("K3_all_eras", res)


class TestSTies(unittest.TestCase):
    """AMENDMENT-3-he5-tied-boards.md: tied top -> G 0.05, flat noise band -> G 20, reported only."""

    def test_table_rules(self):
        base = row("E0", 0.5, 0.7)
        t = [base, tie("E2", "zero_width", 0.1, 0.0, 2.0), tie("E0", "zero_noise", 0.9, 1.5, 0.0),
             tie("E2", "zero_noise", 0.3, 0.0, 0.0), tie("E2", "few_top", 0.3, None, None)]
        before = copy.deepcopy(t)
        out = h5.s_ties_table(t)
        self.assertEqual(t, before)
        self.assertEqual(len(out), 5)
        self.assertEqual(out[0], base)
        self.assertIsNot(out[1], t[1])
        self.assertEqual(out[1]["G"], 0.05)
        self.assertAlmostEqual(out[1]["g"], math.log(0.05), places=12)
        self.assertEqual(out[1]["s_ties"], "zero_width")
        self.assertEqual(out[2]["G"], 20.0)
        self.assertAlmostEqual(out[2]["g"], math.log(20.0), places=12)
        self.assertEqual(out[2]["s_ties"], "zero_noise")
        self.assertIsNone(out[3]["g"])
        self.assertNotIn("s_ties", out[3])
        self.assertIsNone(out[4]["g"])
        self.assertNotIn("s_ties", out[4])

    def test_block(self):
        s = h5.s_ties_block(tied_table(), "E0", "E2", n_perm=200, n_boot=50, seed=1)
        self.assertTrue(s["reported_only"])
        self.assertEqual((s["n_analysis"], s["n_early"], s["n_late"]), (32, 17, 15))
        self.assertEqual(s["added_by_era"], {"zero_noise": {"E0": 1}, "zero_width": {"E2": 2}})
        # E0: g 1.00..1.15 plus ln 20 -> 17 values, 9th is 1.08
        self.assertAlmostEqual(s["K2"]["median_early"], 1.08, places=9)
        # E2: two at ln 0.05, then -1.00..-0.88 -> 15 values, 8th is -0.95
        self.assertAlmostEqual(s["K2"]["median_late"], -0.95, places=9)
        self.assertNotIn("supported", s["K2"])
        self.assertEqual((s["K4"]["n_early"], s["K4"]["n_late"]), (17, 15))
        self.assertIn("p_one_sided_lower", s["K4"])
        self.assertIn("explained_share_boot95", s["K4"])
        self.assertNotIn("K1", s)

    def test_primary_unchanged(self):
        table = tied_table()
        before = copy.deepcopy(table)
        r1 = h5.analyse(table, "E0", "E2", n_perm=100, n_boot=20, seed=1)
        h5.s_ties_block(table, "E0", "E2", n_perm=100, n_boot=20, seed=1)
        r2 = h5.analyse(table, "E0", "E2", n_perm=100, n_boot=20, seed=1)
        self.assertEqual(table, before)
        self.assertEqual(r1, r2)
        self.assertEqual((r1["n_with_rho100"], r1["n_analysis"]), (33, 29))
        self.assertEqual(r1["crowd_exclusions"], {"zero_width": 2, "zero_noise": 2})
        self.assertEqual(r1["n_analysis_by_era"], {"E0": 16, "E2": 13})


if __name__ == "__main__":
    unittest.main()
