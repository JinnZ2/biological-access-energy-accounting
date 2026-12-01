"""BAEA-003-R1 §4 regression tests: acceptance and rejection on synthetic mutations.

Note 2026-11-30 (BAEA-003-R2): eight tests below are skipped as SUPERSEDED, each with the reason and its
replacement. Their code is kept unchanged as the record of the R1 expectation.

Every mutation is applied to a temporary copy. The values used (dates, source ids, boundaries) are
synthetic test inputs; none is a facility-level dependency or a claim about real capacity.
"""
import json, pathlib, shutil, sys, unittest

from harness import CS, ROOT, run

sys.path.insert(0, str(ROOT / CS / "scripts"))
import steo_common as sc  # noqa: E402

SYN_EVIDENCE = ["STEO-2026-11-PDF"]  # resolves in SOURCE_MANIFEST; synthetic use only


def ok(t, r):
    t.assertEqual(r.returncode, 0, r.stdout)


def bad(t, r, text):
    t.assertNotEqual(r.returncode, 0, r.stdout)
    t.assertIn(text, r.stdout)


def zero_field(status, value=0, **extra):
    def m(o):
        v = o["vintage_series"][0]
        v["synthetic_q"] = value
        v["quantity_status"]["synthetic_q"] = status
        v.update(extra)
    return m


class ZeroSemantics(unittest.TestCase):  # R01
    def test_valid_measured_zero_passes(self):
        ok(self, run("FORECAST_REVISION_REGISTER.json", zero_field("MEASURED_ZERO")))

    def test_valid_derived_and_estimated_zero_pass(self):
        ok(self, run("FORECAST_REVISION_REGISTER.json", zero_field("DERIVED_ZERO", 0.0)))
        ok(self, run("FORECAST_REVISION_REGISTER.json", zero_field("ESTIMATED_ZERO")))

    def test_sibling_status_form_passes(self):
        def m(o):
            o["vintage_series"][0].update(synthetic_q=0, synthetic_q_status="MEASURED_ZERO")
        ok(self, run("FORECAST_REVISION_REGISTER.json", m))

    def test_unknown_to_zero_fails(self):
        bad(self, run("FORECAST_REVISION_REGISTER.json", zero_field("UNKNOWN")), "an unknown must not become a number or 0")
        bad(self, run("FORECAST_REVISION_REGISTER.json", zero_field("UNMEASURED")), "an unknown must not become a number or 0")
        bad(self, run("FORECAST_REVISION_REGISTER.json", zero_field("NOT_APPLICABLE")), "an unknown must not become a number or 0")

    def test_zero_with_nonzero_status_fails(self):
        bad(self, run("FORECAST_REVISION_REGISTER.json", zero_field("MEASURED")), "without MEASURED_ZERO")

    def test_zero_status_with_nonzero_value_fails(self):
        bad(self, run("FORECAST_REVISION_REGISTER.json", zero_field("MEASURED_ZERO", 1.5)), "is not 0")

    def test_unknown_as_null_passes(self):
        ok(self, run("FORECAST_REVISION_REGISTER.json", zero_field("UNKNOWN", None)))

    def test_below_detection_floor(self):
        # The floor is itself a number, so it carries its own status
        ok(self, run("FORECAST_REVISION_REGISTER.json", zero_field("BELOW_DETECTION_FLOOR", None, synthetic_q_detection_floor=0.05, synthetic_q_detection_floor_status="MEASURED")))
        bad(self, run("FORECAST_REVISION_REGISTER.json", zero_field("BELOW_DETECTION_FLOOR", None)), "detection_floor")
        bad(self, run("FORECAST_REVISION_REGISTER.json", zero_field("BELOW_DETECTION_FLOOR", 0)), "an unknown must not become a number or 0")

    def test_nonfinite_register_number_fails(self):
        bad(self, run("FORECAST_REVISION_REGISTER.json", zero_field("MEASURED", float("nan"))), "not finite")


class Identifiers(unittest.TestCase):  # R04
    def test_duplicate_identical_declaration_fails(self):
        bad(self, run("REPLACEMENT_COMPONENT_REGISTER.json", lambda o: o["records"].append(dict(o["records"][0]))), "duplicate declaration of CP-001 (identical)")

    def test_duplicate_conflicting_declaration_fails(self):
        def m(o):
            x = dict(o["records"][0]); x["note"] = "synthetic conflict"; o["records"].append(x)
        bad(self, run("REPLACEMENT_COMPONENT_REGISTER.json", m), "duplicate declaration of CP-001 (conflicting)")

    def test_duplicate_web_source_declaration_fails(self):
        def m(o):
            o["web_sources"].append({"source_id": "WORLDSTEEL-2026-11-24", "title": "dup", "url": "https://example.org", "retrieval_date": "2026-11-30", "preserved_copy": False})
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", m), "duplicate declaration of source WORLDSTEEL-2026-11-24")

    def test_repeated_references_pass(self):
        ok(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", lambda o: o["records"][1]["source_references"].extend(o["records"][0]["source_references"])))

    def test_wrong_namespace_fails(self):
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", lambda o: o["records"][0].update(record_id="CP-901")), "outside namespace SC-NNN")

    def test_missing_identifier_fails(self):
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", lambda o: o["records"][0].pop("record_id")), "has no record_id")

    def test_dangling_typed_reference_fails(self):
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", lambda o: o["records"][0]["unknowns"].append("U-999")), "U-999 is dangling")

    def test_wrongly_typed_reference_fails(self):
        # CC-001 exists, but an unknowns field may only hold U- identifiers
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", lambda o: o["records"][0]["unknowns"].append("CC-001")), "CC-001 is dangling or of the wrong type")

    def test_dangling_source_reference_fails(self):
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", lambda o: o["records"][0]["source_references"].append("NOSUCH-2026-01")), "NOSUCH-2026-01 does not resolve")

    def test_dangling_web_source_pointer_fails(self):
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", lambda o: o["web_source_pointers"].append({"source_ref": "NOSUCH-2026-01", "declared_in": "METALLURGICAL_TRANSFORMATION_REGISTER.json"})), "web_source_pointer NOSUCH-2026-01")


class RequiredStructure(unittest.TestCase):  # R10, R02
    def test_missing_mandatory_register_fails(self):
        bad(self, run(tree=lambda d: (d / CS / "registers/SERVICE_COMPLETION_REGISTER.json").unlink()), "required register SERVICE_COMPLETION_REGISTER.json missing")

    def test_missing_case_study_fails(self):
        bad(self, run(tree=lambda d: shutil.rmtree(d / "case_studies")), "directory missing but required")

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R2 contract v2: edits the v1 file, which is now frozen. Restated as test_r2_regressions.ContractVersioning.test_earlier_baseline_without_case_study_passes")
    def test_earlier_baseline_without_case_study_passes(self):
        # A baseline where the contract does not require the case study and the directory is absent
        def t(d):
            shutil.rmtree(d / "case_studies")
            p = d / "contracts/BAEA-003_VALIDATION_CONTRACT_v1.json"
            c = json.loads(p.read_text()); c["case_studies"]["petroleum_forecast_2027"]["required"] = False
            p.write_text(json.dumps(c))
        ok(self, run(tree=t))

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R2 contract v2: deletes the v1 file, which the validator no longer reads. Restated as test_r2_regressions.ContractVersioning.test_missing_v2_contract_fails")
    def test_missing_contract_fails(self):
        bad(self, run(tree=lambda d: (d / "contracts/BAEA-003_VALIDATION_CONTRACT_v1.json").unlink()), "validation contract")

    def test_unlisted_register_fails(self):
        bad(self, run(tree=lambda d: (d / CS / "registers/EXTRA_REGISTER.json").write_text("{}")), "not in the validation contract")

    def test_empty_collection_fails(self):
        bad(self, run("MAINTENANCE_ACCUMULATION_REGISTER.json", lambda o: o.update(records=[])), "missing or empty")

    def test_missing_mandatory_field_fails(self):
        bad(self, run("TEMPORAL_PROVENANCE_REGISTER.json", lambda o: o["measurements"][0].pop("expiry_condition")), "missing required fields ['expiry_condition']")

    def test_missing_vocabulary_definition_fails(self):
        bad(self, run("REPLACEMENT_COMPONENT_REGISTER.json", lambda o: o.pop("standardization_class_vocabulary")), "vocabulary standardization_class_vocabulary not declared")

    def test_widened_register_vocabulary_fails(self):
        def m(o):
            o["capacity_status_vocabulary"].append("SYNTHETIC_OK"); o["records"][0]["capacity_status"] = "SYNTHETIC_OK"
        r = run("INDUSTRIAL_INTERRUPTION_REGISTER.json", m)
        bad(self, r, "differs from contract"); self.assertIn("SYNTHETIC_OK not in contract", r.stdout)

    def test_removed_required_correspondence_list_fails(self):
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", lambda o: o.pop("correspondences_required")), "correspondences_required missing or differs")

    def test_trimmed_correspondence_list_does_not_weaken(self):
        # Register list trimmed to four and the fifth label left UNKNOWN: ESTABLISHED must still fail
        def m(o):
            o["correspondences_required"] = o["correspondences_required"][:4]
            x = o["records"][0]; x["functional_availability"] = "ESTABLISHED"
            for k in o["correspondences_required"]: x[k] = "SATISFIED"
        r = run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", m)
        bad(self, r, "differs from contract"); self.assertIn("without five SATISFIED correspondences", r.stdout)

    def test_removed_correspondence_field_fails(self):
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", lambda o: o["records"][0].pop("temporal_correspondence")), "temporal_correspondence")

    def test_removed_required_service_condition_list_fails(self):
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", lambda o: o["joint_conditions_required"].remove("successful_verification")), "joint_conditions_required missing or differs")

    def test_removed_service_condition_on_record_fails(self):
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", lambda o: o["records"][0]["joint_conditions"].pop("successful_verification")), "joint condition successful_verification missing")


class TemporalProvenance(unittest.TestCase):  # R03
    def tp(self, interval, pub, basis):
        def m(o):
            x = o["measurements"][9]
            x.update(physical_measurement_interval=interval, publication_date=pub, measurement_interval_basis_class=basis)
        return run("TEMPORAL_PROVENANCE_REGISTER.json", m)

    def test_coincident_dates_with_source_stated_basis_pass(self):
        ok(self, self.tp("2026-11-18", "2026-11-18", "SOURCE_STATED_SECONDARY"))
        ok(self, self.tp("2026-11-18", "2026-11-18", "SOURCE_STATED_PRIMARY"))

    def test_coincident_dates_with_inferred_basis_fail(self):
        bad(self, self.tp("2026-11-18", "2026-11-18", "INFERRED_FROM_SOURCE_TEXT"), "without a source-stated basis")

    def test_measurement_after_publication_fails(self):
        bad(self, self.tp("2026-12-01", "2026-11-18", "SOURCE_STATED_PRIMARY"), "starts after publication")

    def test_na_interval_needs_na_basis(self):
        bad(self, self.tp("n.a. (forecast)", "2026-11-18", "SOURCE_STATED_PRIMARY"), "disagree")

    def test_basis_class_outside_vocabulary_fails(self):
        bad(self, self.tp("2026-11-18", "2026-11-18", "PUBLICATION_DATE"), "not in contract measurement_interval_basis_vocabulary")


def full_conditions(o, intervals=None, geo=None, func=None):
    x = o["records"][0]
    for i, k in enumerate(o["joint_conditions_required"]):
        iv = (intervals or {}).get(k, {"start": "2027-03-01", "end": "2027-04-30"})
        x["joint_conditions"][k] = {"status": "SATISFIED", "interval": iv,
                                    "geographic_boundary": (geo or {}).get(k, x["aggregate_geographic_boundary"]),
                                    "functional_boundary": (func or {}).get(k, x["functional_requirement"]),
                                    "evidence": SYN_EVIDENCE}
    return x


class ServiceCompletion(unittest.TestCase):  # R05, R06
    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R2 R15, R16: accepted bare identifiers and label equality as evidence of compatibility (fixtures F15-01, F16-01). Restated as test_r2_regressions.R1Replacements.test_sc_compatible_intervals_pass")
    def test_compatible_intervals_pass(self):
        def m(o):
            x = full_conditions(o); x.update(joint_compatibility="JOINTLY_COMPATIBLE", completion_status="FUNCTIONAL_OPERATION_VERIFIED", verification_outcome="VERIFIED_WITHIN_SCOPE")
        ok(self, run("SERVICE_COMPLETION_REGISTER.json", m))

    def test_incompatible_intervals_fail(self):
        def m(o):
            x = full_conditions(o, intervals={"qualified_personnel": {"start": "2027-06-01", "end": "2027-06-30"}})
            x.update(joint_compatibility="JOINTLY_COMPATIBLE")
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", m), "intervals do not overlap")

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R2 R16: bare identifiers are no longer evidence records. Restated as test_r2_regressions.R1Replacements.test_sc_individually_satisfied_but_unknown_jointly_passes")
    def test_individually_satisfied_but_unknown_jointly_passes(self):
        # Disjoint intervals are allowed if the record does not claim joint compatibility
        def m(o):
            full_conditions(o, intervals={"qualified_personnel": {"start": "2027-06-01", "end": "2027-06-30"}})
        ok(self, run("SERVICE_COMPLETION_REGISTER.json", m))

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R2 R15: different boundary labels no longer fail automatically (fixture F15-02)")
    def test_mismatched_geographic_boundary_fails(self):
        def m(o):
            x = full_conditions(o, geo={"required_operating_access": "Synthetic region B"}); x.update(joint_compatibility="JOINTLY_COMPATIBLE")
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", m), "boundaries differ")

    def test_satisfied_without_evidence_fails(self):
        def m(o):
            x = full_conditions(o); x["joint_conditions"]["qualified_personnel"]["evidence"] = []
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", m), "SATISFIED without interval, boundaries and resolvable evidence")

    def test_verified_without_verification_outcome_fails(self):
        def m(o):
            x = full_conditions(o); x.update(joint_compatibility="JOINTLY_COMPATIBLE", completion_status="FUNCTIONAL_OPERATION_VERIFIED")
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", m), "without verification_outcome VERIFIED_WITHIN_SCOPE")

    def test_unsupported_verification_outcome_fails(self):
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", lambda o: o["records"][0].update(verification_outcome="VERIFIED_WITHIN_SCOPE")), "without verification evidence")
        bad(self, run("SERVICE_COMPLETION_REGISTER.json", lambda o: o["records"][0].update(verification_outcome="CONFIRMED")), "not in contract verification_outcome_vocabulary")


def full_correspondences(o, ivs=None):
    x = o["records"][0]
    for k in o["correspondences_required"]:
        x[k] = "SATISFIED"
        x["correspondence_evidence"][k] = {"evidence": SYN_EVIDENCE, "interval": (ivs or {}).get(k, {"start": "2027-01-01", "end": "2027-12-31"}),
                                           "geographic_boundary": "Synthetic region", "operating_conditions": "Synthetic conditions"}
    x.update(functional_availability="ESTABLISHED", verification_outcome="VERIFIED_WITHIN_SCOPE", evidence_basis="SYNTHETIC")
    return x


class SpatiotemporalCapability(unittest.TestCase):  # R05
    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R2 R16: accepted bare identifiers as evidence (fixture F16-01). Restated as test_r2_regressions.R1Replacements.test_st_established_with_evidence_passes")
    def test_established_with_evidence_passes(self):
        ok(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", full_correspondences))

    def test_established_without_verification_fails(self):
        def m(o):
            full_correspondences(o)["verification_outcome"] = "NOT_VERIFIED"
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", m), "ESTABLISHED without verification_outcome")

    def test_established_without_operating_conditions_fails(self):
        def m(o):
            full_correspondences(o)["correspondence_evidence"]["resource_correspondence"]["operating_conditions"] = None
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", m), "operating conditions")

    def test_established_with_disjoint_intervals_fails(self):
        def m(o):
            full_correspondences(o, {"temporal_correspondence": {"start": "2029-01-01", "end": "2029-12-31"}})
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", m), "intervals do not overlap")

    def test_established_with_not_acquired_basis_fails(self):
        def m(o):
            full_correspondences(o)["evidence_basis"] = "NOT_ACQUIRED"
        bad(self, run("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", m), "NOT_ACQUIRED")

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R2 R16: capacity now rests on capacity_status_evidence records, not source_references (fixture F16-05). Restated as test_r2_regressions.R1Replacements.test_operational_capacity_without_source_fails")
    def test_operational_capacity_without_source_fails(self):
        def m(o):
            x = o["records"][0]; x["capacity_status"] = "OPERATIONAL"; x["source_references"] = []
        bad(self, run("INDUSTRIAL_INTERRUPTION_REGISTER.json", m), "without a resolvable source")


class AnnualAggregation(unittest.TestCase):  # R07 (steo_common, synthetic series)
    def dates(self, year, months):
        return [(year, m) for m in months]

    def test_complete_year_day_weighted(self):
        d = self.dates(2025, range(1, 13)); v = [float(m) for m in range(1, 13)]
        a, p = sc.annual_mean(v, d, 2025)
        days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        self.assertIsNone(p); self.assertAlmostEqual(a, sum(m * x for m, x in zip(range(1, 13), days)) / 365)

    def test_leap_year_weighting(self):
        v = [0.0] * 12; v[1] = 366.0  # February only
        a24, _ = sc.annual_mean(v, self.dates(2024, range(1, 13)), 2024)
        a23, _ = sc.annual_mean(v, self.dates(2023, range(1, 13)), 2023)
        self.assertAlmostEqual(a24, 366.0 * 29 / 366); self.assertAlmostEqual(a23, 366.0 * 28 / 365)

    def test_incomplete_year_is_partial_not_annual(self):
        a, p = sc.annual_mean([1.0] * 11, self.dates(2026, range(1, 12)), 2026)
        self.assertIsNone(a); self.assertEqual(p["months_missing"], [12]); self.assertEqual(p["status"], "PARTIAL_PERIOD_NOT_ANNUAL")

    def test_blank_month_is_partial(self):
        v = [1.0] * 12; v[5] = "-"
        a, p = sc.annual_mean(v, self.dates(2026, range(1, 13)), 2026)
        self.assertIsNone(a); self.assertEqual(p["months_missing"], [6])

    def test_duplicate_month_fails(self):
        with self.assertRaises(sc.ExtractionError):
            sc.annual_mean([1.0] * 12, self.dates(2026, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 11]), 2026)

    def test_duplicate_date_header_fails(self):
        with self.assertRaises(sc.ExtractionError):
            sc.parse_dates([2026] + [None] * 12, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Dec"])

    def test_wrong_year_not_counted(self):
        a, p = sc.annual_mean([1.0] * 12, self.dates(2025, range(1, 13)), 2026)
        self.assertIsNone(a); self.assertIsNone(p)

    def test_nonfinite_value_fails(self):
        for bad_v in (float("nan"), float("inf")):
            v = [1.0] * 12; v[3] = bad_v
            with self.assertRaises(sc.ExtractionError):
                sc.annual_mean(v, self.dates(2026, range(1, 13)), 2026)

    def test_unexpected_cell_fails(self):
        v = [1.0] * 12; v[3] = "1.2*"
        with self.assertRaises(sc.ExtractionError):
            sc.annual_mean(v, self.dates(2026, range(1, 13)), 2026)

    def test_bad_month_header_fails(self):
        with self.assertRaises(sc.ExtractionError):
            sc.parse_dates([2026, None], ["Jan", "Fbr"])


class SourceSeries(unittest.TestCase):  # R08 (synthetic worksheet rows)
    rows = [("x_a", "A", 1.0, 2.0), ("x_b", "B", 3.0, 4.0), ("x_a", "A again", 1.0, 2.0)]

    def test_missing_expected_series_fails(self):
        with self.assertRaises(sc.ExtractionError):
            sc.select_rows(self.rows, {"x_a", "x_c"}, "syn", 2)

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R2 R18: its fixture repeats x_a with descriptions 'A' and 'A again'; identical values with differing metadata now fail (fixture F18-01). Restated as test_r2_regressions.R1Replacements.test_identical_values_same_metadata_recorded")
    def test_identical_duplicate_recorded(self):
        chosen, dups = sc.select_rows(self.rows, {"x_a", "x_b"}, "syn", 2)
        self.assertEqual(dups["x_a"]["sheet_rows_1_based"], [1, 3])

    def test_differing_duplicate_fails(self):
        rows = self.rows + [("x_b", "B again", 3.0, 9.9)]
        with self.assertRaises(sc.ExtractionError):
            sc.select_rows(rows, {"x_a", "x_b"}, "syn", 2)

    def test_unit_text_required(self):
        with self.assertRaises(sc.ExtractionError):
            sc.require_text([(None, "Table 3d. World Crude Oil Production (thousand tonnes)")], "million barrels per day", "syn")

    def test_series_outside_unit_section_fails(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("rb", ROOT / CS / "scripts/reconstruct_steo_balance.py")
        rb = importlib.util.module_from_spec(spec); spec.loader.exec_module(rb)
        rows = [("TOC", "Table 3a. synthetic"), (None, "End-of-period inventories (million barrels)"), ("papr_world", "x", 1.0)]
        with self.assertRaises(sc.ExtractionError):
            rb.check_rows(rows, [(2026, 1)], {"papr_world": [1.0]})


if __name__ == "__main__":
    unittest.main()


class SourceProvenanceFields(unittest.TestCase):  # R11
    def _web(self, f):
        def m(o):
            f(o["web_sources"][0])
        return m

    def test_web_source_missing_reporting_level_fails(self):
        bad(self, run("METALLURGICAL_TRANSFORMATION_REGISTER.json", self._web(lambda w: w.pop("reporting_level"))),
            "missing reporting_level")

    def test_web_source_undeclared_content_class_fails(self):
        bad(self, run("METALLURGICAL_TRANSFORMATION_REGISTER.json",
                      self._web(lambda w: w.__setitem__("content_class", "SYNTHETIC_CLASS"))), "content_class")

    def test_manifest_checksum_mismatch_fails(self):
        def m(o):
            next(v for v in o if v.get("preserved_file"))["sha256"] = "0" * 64
        r = run(None, tree=lambda d: _mutate_manifest(d, m))
        bad(self, r, "checksum does not match")


def _mutate_manifest(d, m):
    p = d / CS / "SOURCE_MANIFEST.json"
    o = json.loads(p.read_text())
    m(o["sources"])
    p.write_text(json.dumps(o))


class UnknownBoundaries(unittest.TestCase):  # R13
    def test_unknown_without_boundary_fails(self):
        def m(o):
            next(u for u in o["unknowns"] if u["unknown_id"] == "U-044").pop("applicable_boundary")
        bad(self, run("registers/UNKNOWN_REGISTER.json", m), "U-044: applicable_boundary missing")

    def test_unknown_without_revalidation_condition_fails(self):
        def m(o):
            next(u for u in o["unknowns"] if u["unknown_id"] == "U-060")["revalidation_condition"] = ""
        bad(self, run("registers/UNKNOWN_REGISTER.json", m), "U-060: revalidation_condition missing")

    def test_dangling_case_study_reference_in_top_level_register_fails(self):
        def m(o):
            next(u for u in o["unknowns"] if u["unknown_id"] == "U-060")["associated_node"] = "ST-999"
        bad(self, run("registers/UNKNOWN_REGISTER.json", m), "dangling case-study reference ST-999")
