"""Known-answer test: reconstruction of EIA STEO Nov 2026 Table 3a annual values.

Expected values are the published annual figures on STEO-2026-11-PDF p.35 (PDF page index),
transcribed 2026-11-30. Passing shows the preserved workbook and the stated aggregation
reproduce the published table. It does not show that any forecast assumption is valid.

BAEA-003-R1 R09: this test reads the workbook, so it needs openpyxl and runs only in the CI extraction
job. test_steo_nov2026_derived_annuals.py checks the same published values against the committed
derived file with the standard library only.
"""
import importlib.util, pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("r", ROOT / "scripts/reconstruct_steo_balance.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)

PUBLISHED = {  # series: (2025, 2026, 2027), million b/d, two decimals as printed
    "papr_world": (106.29, 101.69, 108.40),
    "patc_world": (104.41, 102.38, 104.35),
    "t3_stchange_world": (-1.88, 0.69, -4.05),
    "t3_stchange_us": (-0.20, 0.65, -0.49),
    "t3_stchange_ooecd": (-0.10, 0.06, -0.75),
    "t3_stchange_noecd": (-1.58, -0.02, -2.81),
}

class Nov2026(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.dates, cls.data = r.read(r.ORIG / "nov26_base.xlsx")

    def test_day_weighted_reproduces_published(self):
        for k, vals in PUBLISHED.items():
            for yr, v in zip((2025, 2026, 2027), vals):
                self.assertAlmostEqual(round(r.annual(self.data[k], self.dates, yr), 2), v, places=6, msg=f"{k} {yr}")

    def test_simple_mean_does_not_reproduce_2027_balance(self):
        idx = [i for i, d in enumerate(self.dates) if d[0] == 2027]
        m = sum(self.data["t3_stchange_world"][i] for i in idx) / len(idx)
        self.assertNotEqual(round(m, 2), -4.05)

    def test_identities(self):
        d = self.data
        for i in range(len(self.dates)):
            self.assertLess(abs((d["patc_world"][i] - d["papr_world"][i]) - d["t3_stchange_world"][i]), 1e-6)
            self.assertLess(abs(d["t3_stchange_world"][i] - d["t3_stchange_us"][i] - d["t3_stchange_ooecd"][i] - d["t3_stchange_noecd"][i]), 1e-6)

    def test_us_row_includes_spr(self):
        """Derivation: Table 3a U.S. net withdrawals = 4a SPR + commercial crude + product net withdrawals."""
        import openpyxl
        ws = openpyxl.load_workbook(r.ORIG / "nov26_base.xlsx", read_only=True, data_only=True)["4atab"]
        sys.path.insert(0, str(ROOT / "scripts"))
        from steo_common import select_rows
        chosen, _ = select_rows(list(ws.iter_rows(values_only=True)), {"COSQ_DRAW", "COSX_DRAW", "PROD_DRAW"}, "4atab", len(self.dates))
        b = {k: list(v[2:2 + len(self.dates)]) for k, v in chosen.items()}
        us = self.data["t3_stchange_us"]
        for i in range(len(self.dates)):
            with_spr = b["COSQ_DRAW"][i] + b["COSX_DRAW"][i] + b["PROD_DRAW"][i]
            self.assertLess(abs(us[i] - with_spr), 1e-4)
        self.assertGreater(max(abs(us[i] - b["COSX_DRAW"][i] - b["PROD_DRAW"][i]) for i in range(len(self.dates))), 0.5)

if __name__ == "__main__":
    unittest.main()
