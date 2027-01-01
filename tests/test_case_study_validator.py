"""Negative tests for case-study register rules (BAEA-003 §13, §15, §21)."""
import unittest

from harness import run  # noqa: E402  (BAEA-003-R1: shared copy also carries contracts/ and SOURCE_MANIFEST.json)

class CaseStudyNegative(unittest.TestCase):
    def test_probability_field_fails(self):
        r = run("INDUSTRIAL_STABILITY_REGISTER.json", lambda o: o["mechanisms"][0].update(failure_probability=0.2))
        self.assertNotEqual(r.returncode, 0); self.assertIn("probability", r.stdout)

    def test_zero_for_unknown_fails(self):
        # BAEA-003-R1 R01: a bare 0 now fails because it has no quantity status, not because it is 0
        r = run("INDUSTRIAL_STABILITY_REGISTER.json", lambda o: o["mechanisms"][0].update(measured_difference=0))
        self.assertNotEqual(r.returncode, 0); self.assertIn("without a quantity status", r.stdout)

    def test_detailed_public_level_fails(self):
        r = run("INDUSTRIAL_STABILITY_REGISTER.json", lambda o: o["mechanisms"][0].update(public_detail_level="FACILITY"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("AGGREGATE", r.stdout)

    def test_dangling_edge_fails(self):
        r = run("INDUSTRIAL_STABILITY_REGISTER.json", lambda o: o["mechanisms"][0].update(dependency_references="G-999"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("G-999", r.stdout)

    # BAEA-003-A/B/C
    def test_publication_date_as_measurement_interval_fails(self):
        # BAEA-003-R1 R03: equality alone no longer fails. Copying the publication date into the interval
        # fails when the basis is not source-stated (here: the basis class is set to INFERRED).
        def m(o):
            x = o["measurements"][0]; x["physical_measurement_interval"] = x["publication_date"]
            x["measurement_interval_basis_class"] = "INFERRED_FROM_SOURCE_TEXT"
        r = run("TEMPORAL_PROVENANCE_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("without a source-stated basis", r.stdout)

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
            for k in o["joint_conditions_required"]: x["joint_conditions"][k]["status"] = "SATISFIED"
            x["joint_conditions"]["compatible_replacement_components"]["status"] = "UNKNOWN"
        r = run("SERVICE_COMPLETION_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("joint condition", r.stdout)

    def test_completion_with_all_joint_conditions_labels_only_now_fails(self):
        # Passed at 8dfed60 (labels only). BAEA-003-R1 R05/R06: SATISFIED labels without intervals,
        # boundaries and evidence no longer establish completion.
        def m(o):
            x = o["records"][0]; x["completion_status"] = "FUNCTIONAL_OPERATION_VERIFIED"
            for k in o["joint_conditions_required"]: x["joint_conditions"][k]["status"] = "SATISFIED"
        r = run("SERVICE_COMPLETION_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("SATISFIED without interval", r.stdout)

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
        self.assertNotEqual(r.returncode, 0); self.assertIn("without five SATISFIED correspondences", r.stdout)

    def test_functional_availability_with_all_five_labels_only_now_fails(self):
        # Passed at 8dfed60. BAEA-003-R1 R05: labels without evidence do not establish availability.
        def m(o):
            x = o["records"][0]; x["functional_availability"] = "ESTABLISHED"
            for k in o["correspondences_required"]: x[k] = "SATISFIED"
        r = run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("without resolvable evidence", r.stdout)

    def test_capacity_status_outside_vocabulary_fails(self):
        r = run("INDUSTRIAL_INTERRUPTION_REGISTER.json", lambda o: o["records"][0].update(capacity_status="CLOSED"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("capacity_status", r.stdout)

if __name__ == "__main__":
    unittest.main()
