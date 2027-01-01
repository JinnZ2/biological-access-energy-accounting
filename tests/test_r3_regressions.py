"""BAEA-003-R3 regression tests (R20, R21, R22): corrected behaviour on synthetic fixtures.

Fixtures and their baseline expectations live in tests/fixtures_r3.py. This module asserts the corrected
expectations only; scripts/run_fixture_matrix_r3.py also runs the 59238d5 baseline to show the original defects.
"""
import hashlib, json, shutil, subprocess, sys, tempfile, pathlib, unittest

from harness import CS, ROOT, run
import fixtures_r2 as R2
import fixtures_r3 as R3

sys.path.insert(0, str(ROOT / CS / "scripts"))
import steo_common as sc  # noqa: E402

V1_SHA256 = "fa5d9148ab4c212ff8622bcb10087d42b6bb204bc961c70545ab9f03dc6d10aa"
V2_SHA256 = "57f18a498b38e19584d18d83a1307bcfbf71cca66af5fd4650560f4568e8b0d4"  # contract v2 at 59238d5


def make(f):
    def t(self):
        r = run(f["file"], f["mutate"], f["tree"])
        if f["expect_corrected"] == "PASS":
            self.assertEqual(r.returncode, 0, r.stdout)
        else:
            self.assertNotEqual(r.returncode, 0, r.stdout)
            if f["text"]:
                self.assertIn(f["text"], r.stdout)
    t.__doc__ = f"{f['id']} ({f['requirement']}): {f['description']}"
    return t


class ValidatorFixtures(unittest.TestCase):
    pass


for f in R3.V:
    setattr(ValidatorFixtures, f"test_{f['id'].replace('-', '_')}", make(f))


def make_x(f):
    def t(self):
        call = lambda: sc.select_rows(f["rows"], f["codes"], "syn", 2, "synthetic.xlsx", formats=f["formats"], marker=f["marker"])
        if f["expect_corrected"] == "RAISE":
            with self.assertRaises(sc.ExtractionError) as cm:
                call()
            self.assertIn(f["classification"], str(cm.exception))
            return
        _, dups = call()
        self.assertEqual(dups["x_a"]["classification"], f["classification"])
        self.assertIn("formatting_comparison", dups["x_a"])
    t.__doc__ = f"{f['id']} ({f['requirement']}): {f['description']}"
    return t


class SelectRowsFixtures(unittest.TestCase):
    def test_unknown_marker_value_raises(self):
        with self.assertRaises(sc.ExtractionError):
            sc.select_rows(R3.ROWS, {"x_a", "x_b"}, "syn", 2, marker="GUESSED")

    def test_declared_marker_phrases(self):
        self.assertEqual(sc.declared_marker("Historical data with no shading; estimates and forecasts are shaded gray."), "SHADING")
        self.assertEqual(sc.declared_marker("Historical data printed in bold; estimates and forecasts in italics."), "BOLD_ITALIC")
        self.assertEqual(sc.declared_marker(None), "NONE_DECLARED")
        self.assertEqual(sc.declared_marker("Forecasts appear in blue."), "UNRECOGNIZED")

    def test_undeclared_difference_is_recorded(self):
        _, dups = sc.select_rows(R3.ROWS, {"x_a", "x_b"}, "syn", 2, formats=R3.fmts(R3.fm(bold=(True, True))), marker="SHADING")
        self.assertEqual(dups["x_a"]["formatting_comparison"]["undeclared_formatting_differences"]["bold"], 2)


for f in R3.X20:
    setattr(SelectRowsFixtures, f"test_{f['id'].replace('-', '_')}", make_x(f))


def make_eb(f):
    def t(self):
        with R3.event_backed() as tree:
            r = run(f["file"], f["corrected"], tree) if f["corrected"] else run(tree=tree)
        self.assertNotIn("(R3 R21)\n", "\n".join(l for l in r.stdout.splitlines() if l.startswith("FAIL")) + "\n")
        if f["expect_corrected"] == "PASS":
            self.assertEqual(r.returncode, 0, r.stdout)
        else:
            self.assertNotEqual(r.returncode, 0, r.stdout)
            if f["text"]:
                self.assertIn(f["text"], r.stdout)
    t.__doc__ = f"{f['id']} event-backed: {f['description']}"
    return t


class R2FixturesEventBacked(unittest.TestCase):
    """Every R2 validator fixture, with INDEPENDENTLY_VERIFIED records backed by matching events: R2 expectations hold."""


for f in R2.F:
    setattr(R2FixturesEventBacked, f"test_{f['id'].replace('-', '_')}", make_eb(f))


class R2Replacements(unittest.TestCase):
    """R2 tests superseded by R3, restated."""

    def test_sc_compatible_intervals_pass(self):
        r = run(R2.SC_F, R3.sc_claim(), R3.tree_events(R3.event()))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_sc_individually_satisfied_but_unknown_jointly_passes(self):
        def m(o):
            x = R2.sc_full(o, [R3.ev3()], claim=False)
            x["joint_conditions"]["qualified_personnel"]["interval"] = {"start": "2028-06-01", "end": "2028-06-30"}
        r = run(R2.SC_F, m, R3.tree_events(R3.event()))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_st_established_with_evidence_passes(self):
        r = run(R2.ST_F, lambda o: R2.st_full(o, [R3.ev3()], jc=R3.jc3()), R3.tree_events(R3.event()))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_identical_values_same_metadata_and_marker_recorded(self):
        rows = [(None, "S (million barrels per day)"), ("x_a", "A", 1.0, 2.0), ("x_b", "B", 3.0, 4.0), ("x_a", "A", 1.0, 2.0)]
        _, dups = sc.select_rows(rows, {"x_a", "x_b"}, "syn", 2, formats={1: R3.fm(), 3: R3.fm()}, marker="SHADING")
        self.assertEqual(dups["x_a"]["sheet_rows_1_based"], [2, 4])
        self.assertEqual(dups["x_a"]["classification"], "IDENTICAL_WITHIN_COMPARISON_SCOPE")


class ContractVersioning(unittest.TestCase):
    def test_v1_and_v2_are_frozen(self):
        self.assertEqual(hashlib.sha256((ROOT / "contracts/BAEA-003_VALIDATION_CONTRACT_v1.json").read_bytes()).hexdigest(), V1_SHA256)
        self.assertEqual(hashlib.sha256((ROOT / "contracts/BAEA-003_VALIDATION_CONTRACT_v2.json").read_bytes()).hexdigest(), V2_SHA256)

    def test_v3_matches_derivation_from_v2(self):
        r = subprocess.run([sys.executable, str(ROOT / "contracts/derivations/build_v3_from_v2.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_r3_migration_is_applied_and_idempotent(self):
        r = subprocess.run([sys.executable, str(ROOT / CS / "scripts/migrations/BAEA-003-R3_migrate.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_v3_contract_fails(self):
        r = run(tree=lambda d: (d / "contracts/BAEA-003_VALIDATION_CONTRACT_v3.json").unlink())
        self.assertNotEqual(r.returncode, 0); self.assertIn("validation contract", r.stdout)

    def test_earlier_baseline_without_case_study_passes(self):
        def t(d):
            shutil.rmtree(d / "case_studies")
            p = d / "contracts/BAEA-003_VALIDATION_CONTRACT_v3.json"
            c = json.loads(p.read_text()); c["case_studies"]["petroleum_forecast_2027"]["required"] = False
            p.write_text(json.dumps(c))
        r = run(tree=t)
        self.assertEqual(r.returncode, 0, r.stdout)


class Checklist(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((ROOT / CS / "SOURCE_MANIFEST.json").read_text())["acquisition_checklist_section_2"]

    @unittest.skip("SUPERSEDED 2026-12-31 (BAEA-003-MOMR-DEC): the 16-item count held at the R3 commit; "
                   "the dated addition ACQ-17 makes 17. Replacement: test_dated_addition_acq17.")
    def test_sixteen_items(self):
        self.assertEqual([i["item_id"] for i in self.m], [f"ACQ-{n:02d}" for n in range(1, 17)])

    def test_dated_addition_acq17(self):
        ids = [i["item_id"] for i in self.m]
        self.assertEqual(ids, [f"ACQ-{n:02d}" for n in range(1, 18)])
        a = next(i for i in self.m if i["item_id"] == "ACQ-17")
        # 2026-12-31 (WO-MOMRPULL1): the December files were removed from evidence/original/opec_momr,
        # so the item is no longer ACQUIRED; its components read ACCESSED_NOT_PRESERVED at the web
        # sources declared for OPEC's delivery URLs, and event 4 records the removal.
        self.assertEqual(a["effective_status"]["status"], "ACCESSED_NOT_PRESERVED")
        self.assertEqual(a["outstanding_requirements"],
                         ["Appendix tables 11-1 to 11-5", "Full Monthly Oil Market Report from OPEC"])
        cc = json.loads((ROOT / CS / "registers/CONDITION_CHANGE_REGISTER.json").read_text())["web_sources"]
        for c in a["acquisition_scope"]["components"]:
            self.assertEqual(c["status"], "ACCESSED_NOT_PRESERVED")
            for sid in c["sources"]:
                self.assertTrue(any(w["source_id"] == sid for w in cc))
        self.assertEqual(a["sources"], ["OPEC-MOMR-2026-12-PDF-SITE", "OPEC-MOMR-2026-12-APPENDIX-SITE"])
        seq = [ (e["event_seq"], e["kind"], e["status"]) for e in a["status_events"] ]
        self.assertEqual(seq, [(1, "ORIGINAL_RECORD", "ACQUIRED"), (2, "ACQUISITION", "ACQUIRED"),
                               (3, "ACQUISITION", "ACQUIRED"), (4, "ACCESS", "ACCESSED_NOT_PRESERVED")])

    def test_original_status_text_kept(self):
        for i in self.m:
            self.assertEqual(i["status_events"][0]["kind"], "ORIGINAL_RECORD")
            self.assertEqual(i["status_events"][0]["recorded_status_text"], i["status"])

    @unittest.skip("SUPERSEDED 2026-12-31 (BAEA-003-MOMR-DEC): the full November report is now preserved "
                   "from OPEC (ACQ-16 event 4), so its component is no longer outstanding. The item still "
                   "must not read ACQUIRED. Replacement: test_opec_still_partial_after_full_report.")
    def test_opec_is_partial_not_acquired(self):
        o = next(i for i in self.m if i["item"].startswith("OPEC forecast"))
        self.assertEqual(o["status"], "NOT_YET_ACQUIRED")
        self.assertEqual(o["effective_status"]["status"], "PARTIALLY_ACQUIRED")
        self.assertIn("status_note_2026-11-30_BAEA-003-R2", o)
        self.assertIn("Full Monthly Oil Market Report from OPEC", o["outstanding_requirements"])

    def test_opec_still_partial_after_full_report(self):
        o = next(i for i in self.m if i["item_id"] == "ACQ-16")
        self.assertEqual(o["status"], "NOT_YET_ACQUIRED")
        # 2026-12-31 (WO-MOMRPULL1): the held November files were removed; event 5 (ACCESS) records it
        # and the preservation components read ACCESSED_NOT_PRESERVED at the web sources.
        self.assertEqual([e["kind"] for e in o["status_events"]],
                         ["ORIGINAL_RECORD", "ACCESS", "ACQUISITION", "ACQUISITION", "ACCESS"])
        self.assertEqual(o["status_events"][3]["status"], "PARTIALLY_ACQUIRED")
        self.assertEqual(o["status_events"][3]["transition_evidence"], ["OPEC-MOMR-2026-11-PDF"])
        self.assertEqual(o["status_events"][4]["status"], "ACCESSED_NOT_PRESERVED")
        self.assertEqual(o["effective_status"]["status"], "ACCESSED_NOT_PRESERVED")
        self.assertIn("status_note_2026-11-30_BAEA-003-R2", o)
        full = next(c for c in o["acquisition_scope"]["components"] if c["component"] == "Full Monthly Oil Market Report from OPEC")
        self.assertEqual(full["status"], "ACCESSED_NOT_PRESERVED")
        self.assertEqual(full["sources"], ["OPEC-MOMR-2026-11-PDF-SITE"])
        self.assertEqual(o["outstanding_requirements"],
                         ["Appendix tables 11-1 to 11-5", "Full Monthly Oil Market Report from OPEC",
                          "Report content via the IEF summary and a third-party copy"])


class DerivedDuplicates(unittest.TestCase):
    """Real workbooks: every recorded repeat carries an R3 classification; selected repeats are identical within scope."""

    def test_derived_files_classify_every_repeat(self):
        base = ROOT / CS / "evidence/derived"
        rec = json.loads((base / "steo_table3a_reconstruction.json").read_text())
        reg = json.loads((base / "steo_regional_series.json").read_text())
        voc = json.loads((ROOT / "contracts/BAEA-003_VALIDATION_CONTRACT_v3.json").read_text())["vocabularies"]["duplicate_series_classification_vocabulary"]
        seen = set()
        groups = [v["duplicate_series_rows"] for v in rec["vintages"].values()]
        groups += [s["duplicate_series_rows"] for m in reg["extraction_by_vintage"].values() for s in m["sheets"].values()]
        for g in groups:
            for code, d in g.items():
                seen.add((code, d["selected_for_extraction"]))
                self.assertIn(d["classification"], voc)
                self.assertTrue(d["formatting_comparison"]["formatting_compared"])
                if d["selected_for_extraction"]:
                    self.assertEqual(d["classification"], "IDENTICAL_WITHIN_COMPARISON_SCOPE")
        self.assertEqual(seen, {("papr_world", True), ("patc_world", True), ("papr_opecplus", False), ("copr_opecplus", False)})


try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill
except ImportError:  # extraction CI job installs openpyxl
    openpyxl = None


@unittest.skipIf(openpyxl is None, "openpyxl not installed")
class WorkbookFixtures(unittest.TestCase):
    """Synthetic workbooks through read_sheet, declared_marker and select_rows, as the extractors call them."""

    NOTE = {"SHADING": "Historical data with no shading; estimates and forecasts are shaded gray.",
            "BOLD_ITALIC": "Historical data printed in bold; estimates and forecasts in italics."}

    def book(self, note, second=lambda c, k: None):
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = "syn"
        ws.append([None, note]); ws.append([None, "Synthetic section (million barrels per day)"])
        gray = PatternFill("solid", fgColor="FFD9D9D9")
        for r, (code, desc, vals) in enumerate((("x_a", "World total", (1.0, 2.0)), ("x_b", "Other", (3.0, 4.0)), ("x_a", "World total", (1.0, 2.0))), 3):
            ws.append([code, desc, *vals])
            ws.cell(r, 4).fill = gray
            if r == 5:
                for k in (3, 4):
                    second(ws.cell(r, k), k)
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / "syn.xlsx"; wb.save(p)
            rows, formats = sc.read_sheet(openpyxl.load_workbook(p, read_only=True)["syn"])
        return rows, formats, sc.declared_marker(note)

    def test_shading_identical_accepts(self):
        rows, f, m = self.book(self.NOTE["SHADING"])
        _, d = sc.select_rows(rows, {"x_a", "x_b"}, "syn", 2, formats=f, marker=m)
        self.assertEqual(d["x_a"]["classification"], "IDENTICAL_WITHIN_COMPARISON_SCOPE")

    def test_shading_fill_conflict_raises(self):
        rows, f, m = self.book(self.NOTE["SHADING"], lambda c, k: setattr(c, "fill", PatternFill("solid", fgColor="FFD9D9D9")))
        with self.assertRaises(sc.ExtractionError) as cm:
            sc.select_rows(rows, {"x_a", "x_b"}, "syn", 2, formats=f, marker=m)
        self.assertIn("DECLARED_MARKER_CONFLICT", str(cm.exception))

    def test_shading_bold_difference_recorded_not_failed(self):
        rows, f, m = self.book(self.NOTE["SHADING"], lambda c, k: setattr(c, "font", Font(bold=True)))
        _, d = sc.select_rows(rows, {"x_a", "x_b"}, "syn", 2, formats=f, marker=m)
        self.assertEqual(d["x_a"]["classification"], "IDENTICAL_WITHIN_COMPARISON_SCOPE")
        self.assertEqual(d["x_a"]["formatting_comparison"]["undeclared_formatting_differences"]["bold"], 2)

    def test_bold_italic_italic_conflict_raises(self):
        rows, f, m = self.book(self.NOTE["BOLD_ITALIC"], lambda c, k: setattr(c, "font", Font(italic=True)))
        with self.assertRaises(sc.ExtractionError):
            sc.select_rows(rows, {"x_a", "x_b"}, "syn", 2, formats=f, marker=m)

    def test_r20_counterexample_workbook(self):
        """The R20 inspection workbook (break four months apart) through the corrected path: 4 conflicting columns."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("r20fx", ROOT / CS / "scripts/inspections/r20_synthetic_fixture.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / "synthetic.xlsx"; mod.build(p)
            rows, f = sc.read_sheet(openpyxl.load_workbook(p, read_only=True, data_only=True)["syntab"])
        note = next(r[0] for r in rows if r and isinstance(r[0], str) and "shaded" in r[0])
        m = sc.declared_marker(note)
        self.assertEqual(m, "SHADING")
        with self.assertRaises(sc.ExtractionError) as cm:
            sc.select_rows(rows, {"syn_dup"}, "syntab", mod.N, "synthetic.xlsx", formats=f, marker=m)
        self.assertIn("DECLARED_MARKER_CONFLICT", str(cm.exception)); self.assertIn("differs in 4 date columns", str(cm.exception))

    def test_unrecognized_note_raises(self):
        rows, f, m = self.book("Forecasts are printed in blue.")
        self.assertEqual(m, "UNRECOGNIZED")
        with self.assertRaises(sc.ExtractionError):
            sc.select_rows(rows, {"x_a", "x_b"}, "syn", 2, formats=f, marker=m)


if __name__ == "__main__":
    unittest.main()
