"""The validator must fail when an unknown bound is stored as 0 (no unknown-to-zero conversion)."""
import json, pathlib, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class ValidatorNegative(unittest.TestCase):
    def test_zero_bound_fails(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            shutil.copytree(ROOT / "registers", d / "registers")
            (d / "scripts").mkdir()
            shutil.copy(ROOT / "scripts/validate_registers.py", d / "scripts")
            p = d / "registers/UNKNOWN_REGISTER.json"
            u = json.loads(p.read_text()); u["unknowns"][0]["known_lower_bound"] = 0
            p.write_text(json.dumps(u))
            r = subprocess.run([sys.executable, str(d / "scripts/validate_registers.py")], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("is 0", r.stdout)

    def _run_with(self, name, mutate):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            shutil.copytree(ROOT / "registers", d / "registers")
            (d / "scripts").mkdir()
            shutil.copy(ROOT / "scripts/validate_registers.py", d / "scripts")
            p = d / "registers" / name
            o = json.loads(p.read_text()); mutate(o); p.write_text(json.dumps(o))
            return subprocess.run([sys.executable, str(d / "scripts/validate_registers.py")], capture_output=True, text=True)

    def test_quantity_in_correspondence_fails(self):
        def m(o): o["correspondences"][0]["physical_quantity"] = 1.0
        r = self._run_with("ENERGY_CHANNEL_LAYER_CORRESPONDENCE_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("must not hold quantities", r.stdout)

    def test_unrecorded_reference_to_expenditure_fails(self):
        def m(o): o["correspondences"][0]["physical_expenditure_refs"] = ["PX-ILL-001"]
        r = self._run_with("ENERGY_CHANNEL_LAYER_CORRESPONDENCE_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("referenced_by", r.stdout)

    def test_convention_without_provenance_fails(self):
        def m(o):
            for x in o:
                if x["transformation_id"] == "T-006":
                    x["accounting_convention_provenance"] = "n.a."
        r = self._run_with("TRANSFORMATION_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("T04 application needs", r.stdout)

    def _v(self, o, vid):
        return next(v for v in o["verification_obligations"] if v["obligation_id"] == vid)

    def test_closed_obligation_without_evidence_fails(self):
        def m(o):
            v = self._v(o, "V-003"); v["status"] = "CLOSED"; v["closure_evidence"] = []
        r = self._run_with("MEASUREMENT_REGIME_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("CLOSED without closure_evidence", r.stdout)

    def test_v002_closed_on_one_institution_fails(self):
        def m(o):
            v = self._v(o, "V-002"); v["status"] = "CLOSED"; v["closure_evidence"] = ["EIA document"]
            c = v["per_institution_checks"][0]; c["status"] = "CLOSED"; c["evidence"] = ["EIA document"]
        r = self._run_with("MEASUREMENT_REGIME_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("per-institution check is open", r.stdout)

    def test_clean_registers_pass(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/validate_registers.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

if __name__ == "__main__":
    unittest.main()
