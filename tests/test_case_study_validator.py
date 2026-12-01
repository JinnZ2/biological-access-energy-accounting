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

    # BAEA-003-A/B/C
    def test_publication_date_as_measurement_interval_fails(self):
        def m(o):
            x = o["measurements"][0]; x["physical_measurement_interval"] = x["publication_date"]
        r = run("TEMPORAL_PROVENANCE_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("publication date substituted", r.stdout)

    def test_claim_status_outside_vocabulary_fails(self):
        r = run("CONDITION_CHANGE_REGISTER.json", lambda o: o["changes"][5].update(confirmation_status="CONFIRMED"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("confirmation_status", r.stdout)

    def test_facility_level_change_fails(self):
        r = run("CONDITION_CHANGE_REGISTER.json", lambda o: o["changes"][0].update(public_detail_level="FACILITY"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("AGGREGATE", r.stdout)

    def test_dangling_chemical_reference_fails(self):
        r = run("CONDITION_CHANGE_REGISTER.json", lambda o: o["changes"][0]["linked_records"].append("CI-099"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("CI-099", r.stdout)

    def test_allocation_basis_outside_vocabulary_fails(self):
        r = run("PETROLEUM_UTILIZATION_REGISTER.json", lambda o: o["utilization"][0].update(allocation_basis="ASSUMED_FROM_IEA"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("allocation_basis", r.stdout)

    # BAEA-003-E
    def test_completion_without_joint_conditions_fails(self):
        def m(o):
            x = o["records"][0]; x["completion_status"] = "FUNCTIONAL_OPERATION_VERIFIED"
            x["joint_conditions"] = {k: "SATISFIED" for k in o["joint_conditions_required"]}
            x["joint_conditions"]["compatible_replacement_components"] = "UNKNOWN"
        r = run("SERVICE_COMPLETION_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("joint condition", r.stdout)

    def test_completion_with_all_joint_conditions_passes(self):
        def m(o):
            x = o["records"][0]; x["completion_status"] = "FUNCTIONAL_OPERATION_VERIFIED"
            x["joint_conditions"] = {k: "SATISFIED" for k in o["joint_conditions_required"]}
        r = run("SERVICE_COMPLETION_REGISTER.json", m)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_cause_outside_vocabulary_fails(self):
        r = run("INDUSTRIAL_INTERRUPTION_REGISTER.json", lambda o: o["records"][0]["reported_causes"].append("SANCTIONS"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("cause_vocabulary", r.stdout)

    # BAEA-003-D
    def test_functional_availability_needs_all_five_correspondences(self):
        def m(o):
            x = o["records"][0]; x["functional_availability"] = "ESTABLISHED"
            for k in o["correspondences_required"]: x[k] = "SATISFIED"
            x["geographic_correspondence"] = "PARTIALLY_SATISFIED"
        r = run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("correspondence is not SATISFIED", r.stdout)

    def test_functional_availability_with_all_five_passes(self):
        def m(o):
            x = o["records"][0]; x["functional_availability"] = "ESTABLISHED"
            for k in o["correspondences_required"]: x[k] = "SATISFIED"
        r = run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", m)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_capacity_status_outside_vocabulary_fails(self):
        r = run("INDUSTRIAL_INTERRUPTION_REGISTER.json", lambda o: o["records"][0].update(capacity_status="CLOSED"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("capacity_status", r.stdout)

if __name__ == "__main__":
    unittest.main()
