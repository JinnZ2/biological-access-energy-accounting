"""Negative tests for case-study register rules (BAEA-003 §13, §15, §21)."""
import json, pathlib, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CS = "case_studies/petroleum_forecast_2027/registers"

def run(name, mutate):
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        shutil.copytree(ROOT / "registers", d / "registers")
        shutil.copytree(ROOT / CS, d / CS)
        (d / "scripts").mkdir()
        shutil.copy(ROOT / "scripts/validate_registers.py", d / "scripts")
        p = d / CS / name
        o = json.loads(p.read_text()); mutate(o); p.write_text(json.dumps(o))
        return subprocess.run([sys.executable, str(d / "scripts/validate_registers.py")], capture_output=True, text=True)

class CaseStudyNegative(unittest.TestCase):
    def test_probability_field_fails(self):
        r = run("INDUSTRIAL_STABILITY_REGISTER.json", lambda o: o["mechanisms"][0].update(failure_probability=0.2))
        self.assertNotEqual(r.returncode, 0); self.assertIn("probability", r.stdout)

    def test_zero_for_unknown_fails(self):
        r = run("INDUSTRIAL_STABILITY_REGISTER.json", lambda o: o["mechanisms"][0].update(measured_difference=0))
        self.assertNotEqual(r.returncode, 0); self.assertIn("numeric 0", r.stdout)

    def test_detailed_public_level_fails(self):
        r = run("INDUSTRIAL_STABILITY_REGISTER.json", lambda o: o["mechanisms"][0].update(public_detail_level="FACILITY"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("AGGREGATE", r.stdout)

    def test_dangling_edge_fails(self):
        r = run("INDUSTRIAL_STABILITY_REGISTER.json", lambda o: o["mechanisms"][0].update(dependency_references="G-999"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("G-999", r.stdout)

if __name__ == "__main__":
    unittest.main()
