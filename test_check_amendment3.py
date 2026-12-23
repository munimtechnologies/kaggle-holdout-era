"""Tests for check_amendment3.py (stdlib only). MV2 of Munim, Inc. (made with AI agents). Apache-2.0."""
import csv
import io
import json
import math
import unittest

import check_amendment3 as ca
import he5_crowding as h5

KEEP = ["id", "slug", "segment", "seg_group", "deadline", "era", "year", "total_teams", "time_shifted", "n",
        "scale", "O", "ret10", "rho100", "rho100_he5", "n_top", "n_b1", "W", "N", "G", "g", "C", "Nrel",
        "excluded", "crowd_excluded"]


def comp(i, era, year, G, rho, n, crowd=None, excluded=None):
    g = None if G is None else math.log(min(max(G, 0.05), 20.0))
    return {"id": 1000 + i, "slug": "c%d" % i, "segment": "Featured", "seg_group": "main",
            "deadline": "%d-06-%02d" % (year, 1 + i % 28), "era": era, "year": year, "total_teams": n,
            "time_shifted": bool(i % 2), "n": n, "scale": 0.1 + 0.013 * i, "O": 0.2 - 0.007 * i, "ret10": 0.5,
            "rho100": rho, "rho100_he5": rho, "n_top": 100, "n_b1": n // 4,
            "W": 0.0 if crowd == "zero_width" else 0.3 + 0.011 * i, "N": 0.0 if crowd == "zero_noise" else 0.2 + 0.007 * i,
            "G": G, "g": g, "C": None if G is None else 0.4 + 0.03 * i, "Nrel": None if G is None else 0.9 + 0.02 * i,
            "excluded": excluded, "crowd_excluded": crowd}


def table():
    t = [comp(i, "E0", 2021, 0.3 + 0.37 * i, 0.95 - 0.031 * i + 0.001 * (i % 3), 500 + 37 * i) for i in range(16)]
    t += [comp(16 + i, "E2", 2025, 0.2 + 0.29 * i, 0.85 - 0.04 * i + 0.002 * (i % 4), 900 + 53 * i) for i in range(13)]
    t.append(comp(40, "E2", 2025, None, 0.1, 2000, crowd="zero_width"))
    t.append(comp(41, "E0", 2022, None, 0.8, 700, crowd="zero_noise"))
    t.append(comp(42, None, 2019, None, None, 50, excluded="deadline_outside_eras"))
    return t


def as_csv(rows):
    """Write rows exactly as he5_crowding.run() does."""
    buf = io.StringIO(newline="")
    w = csv.writer(buf)
    w.writerow(KEEP)
    for r in rows:
        w.writerow([r.get(k) for k in KEEP])
    return buf.getvalue()


class TestParse(unittest.TestCase):
    def test_cells(self):
        self.assertEqual(ca.parse_cell("n", "545"), 545)
        self.assertIsInstance(ca.parse_cell("n", "545"), int)
        self.assertEqual(ca.parse_cell("n", "545.0"), 545.0)
        self.assertEqual(ca.parse_cell("g", "-1.5"), -1.5)
        self.assertEqual(ca.parse_cell("W", "0.0"), 0.0)
        self.assertIsNone(ca.parse_cell("excluded", ""))
        self.assertIsNone(ca.parse_cell("n", ""))
        self.assertIs(ca.parse_cell("time_shifted", "True"), True)
        self.assertIs(ca.parse_cell("time_shifted", "False"), False)
        self.assertEqual(ca.parse_cell("era", "E0"), "E0")

    def test_roundtrip_reproduces_analyse(self):
        t = table()
        back = ca.read_table(io.StringIO(as_csv(t), newline=""))
        self.assertEqual(len(back), len(t))
        for a, b in zip(t, back):
            self.assertEqual(a, b)
        r1 = h5.analyse(t, "E0", "E2", n_perm=100, n_boot=20, seed=7)
        r2 = h5.analyse(back, "E0", "E2", n_perm=100, n_boot=20, seed=7)
        self.assertEqual(r1, r2)
        j1 = json.loads(json.dumps(r1, default=str))
        self.assertEqual(ca.deep_diff(json.loads(json.dumps(r2, default=str)), j1), [])
        self.assertEqual(r1["n_analysis_by_era"], {"E0": 16, "E2": 13})
        self.assertEqual(r1["crowd_exclusions"], {"zero_width": 1, "zero_noise": 1})
        s = h5.s_ties_block(back, "E0", "E2", n_perm=100, n_boot=20, seed=7)
        self.assertEqual((s["n_early"], s["n_late"]), (17, 14))
        self.assertEqual(s["added_by_era"], {"zero_width": {"E2": 1}, "zero_noise": {"E0": 1}})


class TestDiff(unittest.TestCase):
    def test_equal(self):
        a = {"x": 1.0, "y": {"z": [1, 2]}, "b": True, "s": "E0", "n": None}
        self.assertEqual(ca.deep_diff(a, json.loads(json.dumps(a))), [])
        self.assertEqual(ca.deep_diff({"k": 1219}, {"k": 1219.0}), [])

    def test_differences(self):
        a = {"x": 1.0, "y": {"z": [1, 2]}, "b": True}
        b = {"x": 1.0, "y": {"z": [1, 3]}, "b": True, "extra": 1}
        d = ca.deep_diff(a, b)
        self.assertEqual(sorted(x["path"] for x in d), ["extra", "y.z[1]"])
        self.assertEqual(len(ca.deep_diff({"k": True}, {"k": 1})), 1)
        self.assertEqual(len(ca.deep_diff({"k": [1, 2]}, {"k": [1]})), 1)
        self.assertEqual(ca.deep_diff({"k": 0.1 + 0.2}, {"k": 0.3})[0]["path"], "k")

    def test_count_leaves(self):
        self.assertEqual(ca.count_leaves({"a": 1, "b": {"c": [1, 2, 3]}, "d": None}), 5)


class TestHand(unittest.TestCase):
    def test_hand_check(self):
        st = {"n_analysis": 257, "n_early": 103, "n_late": 60,
              "added_by_era": {"zero_width": {"E0": 6, "E1": 5, "E2": 9}, "zero_noise": {"E0": 2, "E1": 2}},
              "K2": {"median_early": 0.08205416465090498, "median_late": -0.6569994522109145},
              "K4": {"mean_g_early": 0.1009359847030, "mean_g_late": -0.5285499104917074}}
        rows = ca.hand_check(st)
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(r["match"] for r in rows))
        st["n_late"] = 59
        self.assertFalse(all(r["match"] for r in ca.hand_check(st)))

    def test_hand_medians_are_consistent(self):
        # the E2 median under S-ties is the mean of the 21st and 22nd smallest of the 51 analysed E2 values
        self.assertAlmostEqual((-0.6753374515142913 + -0.6386614529075377) / 2, ca.HAND["K2_median_late"], places=12)
        # era means of g under S-ties from the published means (E0 95 rows, E2 51 rows) and the added rows
        e0 = (95 * 0.2355719528276569 - 6 * math.log(20.0) + 2 * math.log(20.0)) / 103
        e2 = (51 * -0.09316478759836327 + 9 * math.log(0.05)) / 60
        self.assertAlmostEqual(e0, ca.HAND["K4_mean_g_early"], places=9)
        self.assertAlmostEqual(e2, ca.HAND["K4_mean_g_late"], places=9)


if __name__ == "__main__":
    unittest.main()
