"""Known-answer test on the committed derived file (standard library only; BAEA-003-R1 R09).

Expected values are the published annual figures on STEO-2026-11-PDF p.35, as in
test_steo_nov2026_balance.py. Passing shows the committed derived file matches the published table.
It does not show that any forecast assumption is valid.
"""
import json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "evidence/derived/steo_table3a_reconstruction.json"
PUBLISHED = {
    "papr_world": (106.29, 101.69, 108.40),
    "patc_world": (104.41, 102.38, 104.35),
    "t3_stchange_world": (-1.88, 0.69, -4.05),
    "t3_stchange_us": (-0.20, 0.65, -0.49),
    "t3_stchange_ooecd": (-0.10, 0.06, -0.75),
    "t3_stchange_noecd": (-1.58, -0.02, -2.81),
}

class DerivedNov2026(unittest.TestCase):
    def setUp(self):
        self.v = json.loads(OUT.read_text())["vintages"]["nov26"]

    def test_annuals_match_published(self):
        for k, vals in PUBLISHED.items():
            for yr, x in zip(("2025", "2026", "2027"), vals):
                self.assertAlmostEqual(round(self.v["annual"][k][yr], 2), x, places=6, msg=f"{k} {yr}")

    def test_no_partial_periods_in_complete_years(self):
        self.assertEqual(self.v["partial_periods"], [])

    def test_duplicate_world_production_row_recorded(self):
        self.assertTrue(self.v["duplicate_series_rows"]["papr_world"]["values_identical"])

if __name__ == "__main__":
    unittest.main()
