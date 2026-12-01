"""Known-answer test: revision trace of EIA STEO 2026 monthly crude estimates (BAEA-003-A §8, FSA14 input).

Expected values were read from the preserved base workbooks (sheet 3dtab) on 2026-11-30 and are
pinned here so a change to the extraction or the files is caught. Passing shows the trace is
reproducible. It does not show which value is closer to physical production.
"""
import json, pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "evidence/derived/steo_regional_series.json"

class RevisionTrace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # BAEA-003-R1 R09: reads the committed derived file (standard library only). The extraction job
        # in CI regenerates that file with pinned openpyxl and fails if it differs.
        cls.v = json.loads(OUT.read_text())["vintages"]

    def m(self, vint, code, month):
        return self.v[vint][code]["monthly_2026"][month]

    def test_saudi_crude_values_are_revised_after_first_publication(self):
        self.assertEqual([self.m(x, "copr_sa", "2026-08") for x in ("sep26", "oct26", "nov26")], [6.25, 6.53, 6.35])
        self.assertEqual([self.m(x, "copr_sa", "2026-09") for x in ("oct26", "nov26")], [8.1, 8.5])

    def test_russia_crude_same_value_jun_to_first_aug(self):
        self.assertEqual(self.m("sep26", "copr_rs", "2026-06"), self.m("sep26", "copr_rs", "2026-08"))
        self.assertNotEqual(self.m("oct26", "copr_rs", "2026-08"), self.m("sep26", "copr_rs", "2026-08"))

    def test_country_crude_not_forecast(self):
        for code in ("copr_sa", "copr_rs", "papr_sa"):
            self.assertEqual(self.v["nov26"][code]["last_month_with_value"], "2026-10")
            self.assertIsNone(self.v["nov26"][code]["annual"]["2027"])
        self.assertEqual(self.v["nov26"]["papr_rs"]["last_month_with_value"], "2027-12")

if __name__ == "__main__":
    unittest.main()
