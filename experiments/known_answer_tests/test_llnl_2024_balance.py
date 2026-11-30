"""KAT-LLNL-2024: internal-balance checks on the LLNL 2024 U.S. energy flow chart.

What passing establishes: the transcribed chart is internally consistent, and its
end-use 'energy services' values are reproduced by input x stated efficiency.
What it does not establish: that the efficiencies are measured, or that 'rejected'
energy is avoidable. Test 6 is evidence that services are model-derived (D04).
"""
import json, pathlib, unittest

FX = json.loads((pathlib.Path(__file__).resolve().parents[2] /
                 "evidence/original_measurements/llnl_us_energy_flow_2024.json").read_text())
ROUND = 0.02  # chart values are independently rounded to 0.01 quad

class KAT(unittest.TestCase):
    def test_1_sources_sum_to_headline(self):
        self.assertAlmostEqual(sum(FX["sources"].values()), FX["headline_total"], delta=ROUND)

    def test_2_services_sum(self):
        self.assertAlmostEqual(sum(s["services"] for s in FX["sectors"].values()), FX["services_total"], delta=ROUND)

    def test_3_rejected_sum(self):
        r = sum(s["rejected"] for s in FX["sectors"].values()) + FX["electricity_generation"]["rejected"]
        self.assertAlmostEqual(r, FX["rejected_total"], delta=ROUND)

    def test_4_electricity_balance(self):
        e = FX["electricity_generation"]
        self.assertAlmostEqual(e["input"] - e["rejected"], e["distributed_total"], delta=ROUND)
        self.assertAlmostEqual(sum(e["distributed_to"].values()), e["distributed_total"], delta=ROUND)

    def test_5_each_sector_closes(self):
        for name, s in FX["sectors"].items():
            with self.subTest(sector=name):
                self.assertAlmostEqual(s["services"] + s["rejected"], s["input"], delta=ROUND)

    def test_6_services_are_input_times_assumed_efficiency(self):
        for name, s in FX["sectors"].items():
            with self.subTest(sector=name):
                self.assertAlmostEqual(s["input"] * FX["stated_end_use_efficiency"][name], s["services"], delta=ROUND)

    def test_7_whole_balance(self):
        self.assertAlmostEqual(FX["services_total"] + FX["rejected_total"], FX["headline_total"], delta=ROUND)

if __name__ == "__main__":
    unittest.main()
