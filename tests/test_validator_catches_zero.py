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

    def test_clean_registers_pass(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/validate_registers.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

if __name__ == "__main__":
    unittest.main()
