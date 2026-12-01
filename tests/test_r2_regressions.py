"""BAEA-003-R2 regression tests (R15-R19): corrected behaviour on synthetic fixtures.

Fixtures and their baseline expectations live in tests/fixtures_r2.py. This module asserts the corrected
expectations only; scripts/run_fixture_matrix.py also runs the 482a87e baseline to show the original failure.

Note 2026-11-30 (BAEA-003-R3): the tests and fixtures R3 changes are skipped as SUPERSEDED, each with the reason
and its restatement in tests/test_r3_regressions.py. Bodies are kept as written. Every R2 validator fixture is
also re-run event-backed in test_r3_regressions.R2FixturesEventBacked.
"""
import hashlib, json, pathlib, shutil, subprocess, sys, unittest

from harness import CS, ROOT, run
import fixtures_r2 as FX
from fixtures_r3 import SUPERSEDED as R3_SUPERSEDED

sys.path.insert(0, str(ROOT / CS / "scripts"))
import steo_common as sc  # noqa: E402

V1_SHA256 = "fa5d9148ab4c212ff8622bcb10087d42b6bb204bc961c70545ab9f03dc6d10aa"  # contract v1 at 482a87e


def make(f):
    def t(self):
        r = run(f["file"], f["corrected"]) if f["corrected"] else run()
        if f["expect_corrected"] == "PASS":
            self.assertEqual(r.returncode, 0, r.stdout)
        else:
            self.assertNotEqual(r.returncode, 0, r.stdout)
            if f["text"]:
                self.assertIn(f["text"], r.stdout)
    t.__doc__ = f"{f['id']} ({f['requirement']}): {f['description']}"
    if f["id"] in R3_SUPERSEDED:
        t = unittest.skip(f"SUPERSEDED 2026-11-30 by BAEA-003-R3 {R3_SUPERSEDED[f['id']]}")(t)
    return t


class ValidatorFixtures(unittest.TestCase):
    pass


for f in FX.F:
    setattr(ValidatorFixtures, f"test_{f['id'].replace('-', '_')}", make(f))


def make_x(f):
    def t(self):
        if f["expect_corrected"] == "RAISE":
            with self.assertRaises(sc.ExtractionError):
                sc.select_rows(f["rows"], f["codes"], "syn", 2, "synthetic.xlsx")
            return
        chosen, dups = sc.select_rows(f["rows"], f["codes"], "syn", 2, "synthetic.xlsx")
        rep = [d for d in dups.values()]
        self.assertTrue(rep)
        self.assertEqual(rep[0]["classification"], f["classification"])
        for o in rep[0]["occurrences"]:
            for k in ("locator", "code", "description", "section_heading", "footnote_markers", "values_sha256"):
                self.assertIn(k, o)
    t.__doc__ = f"{f['id']} ({f['requirement']}): {f['description']}"
    if f["id"] in R3_SUPERSEDED:
        t = unittest.skip(f"SUPERSEDED 2026-11-30 by BAEA-003-R3 {R3_SUPERSEDED[f['id']]}")(t)
    return t


class ExtractionFixtures(unittest.TestCase):
    def test_classification_is_recorded_for_raised_cases(self):
        for f in FX.EXTRACTION:
            if f["expect_corrected"] == "RAISE":
                occ = None
                try:
                    sc.select_rows(f["rows"], f["codes"], "syn", 2, "synthetic.xlsx")
                except sc.ExtractionError as e:
                    occ = str(e)
                self.assertIsNotNone(occ, f["id"])
                self.assertIn("CONFLICTING" if f["classification"] == "CONFLICTING" else "unresolved metadata", occ, f["id"])


for f in FX.EXTRACTION:
    setattr(ExtractionFixtures, f"test_{f['id'].replace('-', '_')}", make_x(f))


class ContractVersioning(unittest.TestCase):
    def test_v1_contract_is_frozen(self):
        self.assertEqual(hashlib.sha256((ROOT / "contracts/BAEA-003_VALIDATION_CONTRACT_v1.json").read_bytes()).hexdigest(), V1_SHA256)

    def test_v2_matches_derivation_from_v1(self):
        r = subprocess.run([sys.executable, str(ROOT / "contracts/derivations/build_v2_from_v1.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_migration_is_applied_and_idempotent(self):
        r = subprocess.run([sys.executable, str(ROOT / CS / "scripts/migrations/BAEA-003-R2_migrate.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R3 contract v3: deletes v2, which the validator no longer reads. Restated as test_r3_regressions.ContractVersioning.test_missing_v3_contract_fails")
    def test_missing_v2_contract_fails(self):
        # Replaces test_r1_regressions.RequiredStructure.test_missing_contract_fails (v1 path)
        r = run(tree=lambda d: (d / "contracts/BAEA-003_VALIDATION_CONTRACT_v2.json").unlink())
        self.assertNotEqual(r.returncode, 0); self.assertIn("validation contract", r.stdout)

    def test_missing_bound_contract_fails(self):
        r = run(tree=lambda d: (d / "contracts/UNKNOWN_BOUND_SEMANTICS_v1.json").unlink())
        self.assertNotEqual(r.returncode, 0); self.assertIn("bound contract", r.stdout)

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R3 contract v3: edits v2, which is now frozen. Restated as test_r3_regressions.ContractVersioning.test_earlier_baseline_without_case_study_passes")
    def test_earlier_baseline_without_case_study_passes(self):
        # Replaces the R1 test of the same name, which edits the v1 file
        def t(d):
            shutil.rmtree(d / "case_studies")
            p = d / "contracts/BAEA-003_VALIDATION_CONTRACT_v2.json"
            c = json.loads(p.read_text()); c["case_studies"]["petroleum_forecast_2027"]["required"] = False
            p.write_text(json.dumps(c))
        r = run(tree=t)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_removed_joint_correspondence_fails(self):
        r = run(FX.ST_F, lambda o: o["records"][0].pop("joint_correspondence"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("joint_correspondence", r.stdout)


class R1Replacements(unittest.TestCase):
    """R1 tests whose fixtures used bare identifiers or label comparison, restated in the v2 schema."""

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R3 R21: INDEPENDENTLY_VERIFIED evidence with no verification event. Restated as test_r3_regressions.R2Replacements.test_sc_compatible_intervals_pass")
    def test_sc_compatible_intervals_pass(self):
        r = run(FX.SC_F, lambda o: FX.sc_full(o, [FX.ev()], jc=FX.jc_all()))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_sc_incompatible_intervals_fail(self):
        def m(o):
            x = FX.sc_full(o, [FX.ev()], jc=FX.jc_all())
            x["joint_conditions"]["qualified_personnel"]["interval"] = {"start": "2028-06-01", "end": "2028-06-30"}
        r = run(FX.SC_F, m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("intervals do not overlap", r.stdout)

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R3 R21: as above. Restated as test_r3_regressions.R2Replacements.test_sc_individually_satisfied_but_unknown_jointly_passes")
    def test_sc_individually_satisfied_but_unknown_jointly_passes(self):
        def m(o):
            x = FX.sc_full(o, [FX.ev()], claim=False)
            x["joint_conditions"]["qualified_personnel"]["interval"] = {"start": "2028-06-01", "end": "2028-06-30"}
        r = run(FX.SC_F, m)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_sc_satisfied_without_evidence_fails(self):
        def m(o):
            FX.sc_full(o, [FX.ev()], claim=False)["joint_conditions"]["qualified_personnel"]["evidence"] = []
        r = run(FX.SC_F, m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("SATISFIED without interval, boundaries and resolvable evidence", r.stdout)

    def test_sc_unsupported_verification_outcome_fails(self):
        r = run(FX.SC_F, lambda o: o["records"][0].update(verification_outcome="VERIFIED_WITHIN_SCOPE"))
        self.assertNotEqual(r.returncode, 0); self.assertIn("without verification evidence", r.stdout)

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R3 R21: as above. Restated as test_r3_regressions.R2Replacements.test_st_established_with_evidence_passes")
    def test_st_established_with_evidence_passes(self):
        r = run(FX.ST_F, lambda o: FX.st_full(o, [FX.ev()], jc=FX.jc_all()))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_st_established_with_disjoint_intervals_fails(self):
        r = run(FX.ST_F, lambda o: FX.st_full(o, [FX.ev()], jc=FX.jc_all(t="NON_OVERLAPPING"), ivs={"temporal_correspondence": {"start": "2029-01-01", "end": "2029-12-31"}}))
        self.assertNotEqual(r.returncode, 0); self.assertIn("intervals do not overlap", r.stdout)

    def test_st_established_without_operating_conditions_fails(self):
        def m(o):
            FX.st_full(o, [FX.ev()], jc=FX.jc_all())["correspondence_evidence"]["resource_correspondence"]["operating_conditions"] = None
        r = run(FX.ST_F, m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("boundary information is absent", r.stdout)

    def test_operational_capacity_without_source_fails(self):
        def m(o):
            x = o["records"][0]; x["capacity_status"] = "OPERATIONAL"; x["capacity_status_evidence"] = [FX.ev(src="NOSUCH-2026-01")]
        r = run(FX.II_F, m)
        self.assertNotEqual(r.returncode, 0); self.assertIn("does not resolve", r.stdout)

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R3 R20: no marker is given, so the repeat is now NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED and raises. Restated as test_r3_regressions.R2Replacements.test_identical_values_same_metadata_and_marker_recorded")
    def test_identical_values_same_metadata_recorded(self):
        rows = [(None, "S (million barrels per day)"), ("x_a", "A", 1.0, 2.0), ("x_b", "B", 3.0, 4.0), ("x_a", "A", 1.0, 2.0)]
        chosen, dups = sc.select_rows(rows, {"x_a", "x_b"}, "syn", 2)
        self.assertEqual(dups["x_a"]["sheet_rows_1_based"], [2, 4]); self.assertEqual(dups["x_a"]["classification"], "VERIFIED_DUPLICATE")


class DerivedDuplicates(unittest.TestCase):
    """Real workbooks: every recorded repeat carries a classification; selected repeats are VERIFIED_DUPLICATE."""

    @unittest.skip("SUPERSEDED 2026-11-30 by BAEA-003-R3 R20: VERIFIED_DUPLICATE is replaced by IDENTICAL_WITHIN_COMPARISON_SCOPE. Restated as test_r3_regressions.DerivedDuplicates.test_derived_files_classify_every_repeat")
    def test_derived_files_classify_every_repeat(self):
        base = ROOT / CS / "evidence/derived"
        rec = json.loads((base / "steo_table3a_reconstruction.json").read_text())
        reg = json.loads((base / "steo_regional_series.json").read_text())
        seen = set()
        groups = [v["duplicate_series_rows"] for v in rec["vintages"].values()]
        groups += [s["duplicate_series_rows"] for m in reg["extraction_by_vintage"].values() for s in m["sheets"].values()]
        for g in groups:
            for code, d in g.items():
                seen.add((code, d["selected_for_extraction"]))
                self.assertIn(d["classification"], ("VERIFIED_DUPLICATE", "NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED", "CONFLICTING"))
                if d["selected_for_extraction"]:
                    self.assertEqual(d["classification"], "VERIFIED_DUPLICATE")
        self.assertEqual(seen, {("papr_world", True), ("patc_world", True), ("papr_opecplus", False), ("copr_opecplus", False)})


if __name__ == "__main__":
    unittest.main()
