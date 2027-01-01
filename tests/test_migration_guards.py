"""Checklist guards: what the migrations' own --check must refuse (BAEA-003 R22).

Each test edits a temporary copy of the manifest and runs the migration scripts on it. The manifest is never the
authority on which work order an entry belongs to, so several edits carry a listed work order's label on purpose.
"""
import contextlib, copy, json, pathlib, shutil, subprocess, sys, tempfile, unittest

from harness import CS, ROOT

LISTED = "BAEA-003-MOMR-DEC"
PULL = "BAEA-003-MOMR-PULL"   # 2026-12-31 (WO-MOMRPULL1): the removal of the held OPEC files
MIGRATIONS = CS + "/scripts/migrations"


@contextlib.contextmanager
def tree(mutate=None):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        shutil.copytree(ROOT / MIGRATIONS, d / MIGRATIONS, ignore=shutil.ignore_patterns("__pycache__"))
        (d / "registers").mkdir()
        shutil.copy(ROOT / "registers/VERIFICATION_EVENT_REGISTER.json", d / "registers")
        # 2026-12-31 (WO-MOMRPULL1): the removal migration also rewrites the three registers and the
        # checksums file, so the temporary tree carries them too.
        (d / CS / "registers").mkdir(parents=True)
        for f in ("PETROLEUM_UTILIZATION_REGISTER.json", "TEMPORAL_PROVENANCE_REGISTER.json", "CONDITION_CHANGE_REGISTER.json"):
            shutil.copy(ROOT / CS / "registers" / f, d / CS / "registers" / f)
        (d / CS / "evidence/original").mkdir(parents=True)
        shutil.copy(ROOT / CS / "evidence/original/SHA256SUMS", d / CS / "evidence/original/SHA256SUMS")
        m = json.loads((ROOT / CS / "SOURCE_MANIFEST.json").read_text())
        if mutate:
            mutate({i["item_id"]: i for i in m["acquisition_checklist_section_2"]}, m)
        (d / CS / "SOURCE_MANIFEST.json").write_text(json.dumps(m, indent=1, ensure_ascii=True) + "\n")
        yield d


def script(d, wo, *args):
    return subprocess.run([sys.executable, str(d / MIGRATIONS / f"{wo}_migrate.py"), *args], capture_output=True, text=True)


def event(it, wo, status="ACQUIRED"):
    last = it["status_events"][-1]
    return {**copy.deepcopy(last), "event_seq": last["event_seq"] + 1, "kind": "ACQUISITION", "work_order": wo,
            "at": "2027-01-01T04:00:00Z", "status": status, "basis": "synthetic"}


def promote(it, wo):
    """Narrow the scope to what is preserved, then call the item acquired: the R22 defect."""
    it["status_events"].append(event(it, wo))
    it["acquisition_scope"]["components"] = [c for c in it["acquisition_scope"]["components"] if c["status"] == "ACQUIRED_PRESERVED"]
    it["acquisition_scope"]["declared_scope"] = "Narrowed."
    it["outstanding_requirements"] = []
    it["effective_status"].update(status="ACQUIRED", as_of="2027-01-01T04:00:00Z", as_of_event_seq=it["status_events"][-1]["event_seq"])


def new_item(wo):
    def m(by_id, man):
        it = copy.deepcopy(by_id["ACQ-17"])
        it.update(item="Synthetic later item", item_id="ACQ-18")
        for e in it["status_events"]:
            e["work_order"] = wo
        man["acquisition_checklist_section_2"].append(it)
    return m


class ChecklistGuards(unittest.TestCase):
    def check(self, mutate=None, wo="BAEA-003-R3"):
        with tree(mutate) as d:
            return script(d, wo, "--check")

    def refused(self, mutate, wo="BAEA-003-R3"):
        r = self.check(mutate, wo)
        self.assertNotEqual(r.returncode, 0, "accepted: " + r.stdout)
        self.assertIn("nothing written", r.stderr)

    def test_current_record_is_accepted(self):
        for wo in ("BAEA-003-R3", LISTED, PULL):   # 2026-12-31 (WO-MOMRPULL1): the removal check too
            r = self.check(wo=wo)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_new_item_from_an_unlisted_work_order_is_refused(self):
        self.refused(new_item("BAEA-003-UNLISTED"))

    def test_new_item_carrying_a_listed_label_is_refused(self):
        self.refused(new_item(LISTED))

    def test_dated_addition_altered_is_refused(self):
        for key in ("status", "sources", "acquisition_scope"):
            with self.subTest(key):
                self.refused(lambda i, m: i["ACQ-17"].update({key: "altered"}))
                self.refused(lambda i, m: i["ACQ-17"].update({key: "altered"}), LISTED)

    def test_event_from_an_unlisted_work_order_is_refused(self):
        self.refused(lambda i, m: i["ACQ-04"]["status_events"].append(event(i["ACQ-04"], "BAEA-003-UNLISTED", i["ACQ-04"]["effective_status"]["status"])))

    def test_scope_text_of_an_extended_item_is_fixed(self):
        m = lambda i, m: i["ACQ-16"]["acquisition_scope"].update(declared_scope="Rewritten.")
        self.refused(m)
        self.refused(m, LISTED)

    def test_scope_text_of_an_untouched_item_is_fixed(self):
        self.refused(lambda i, m: i["ACQ-04"]["acquisition_scope"].update(declared_scope="Rewritten."))

    def test_promotion_by_narrowed_scope_and_a_listed_label_is_refused(self):
        self.refused(lambda i, m: promote(i["ACQ-04"], LISTED))

    def test_extended_item_promoted_by_dropping_a_component_is_refused(self):
        self.refused(lambda i, m: promote(i["ACQ-16"], LISTED))

    def test_requirements_and_components_of_an_extended_item_are_fixed(self):
        self.refused(lambda i, m: i["ACQ-16"].update(outstanding_requirements=[]))
        self.refused(lambda i, m: i["ACQ-16"]["acquisition_scope"]["components"].pop())

    def test_r3_events_are_fixed(self):
        for n in ("ACQ-04", "ACQ-16"):
            with self.subTest(n):
                self.refused(lambda i, m: i[n]["status_events"][0].update(basis="Rewritten."))

    def test_removal_events_are_fixed(self):
        # 2026-12-31 (WO-MOMRPULL1): the removal is a dated change like any other; its events are guarded.
        self.refused(lambda i, m: i["ACQ-17"]["status_events"][3].update(basis="Rewritten."), PULL)
        self.refused(lambda i, m: i["ACQ-16"]["status_events"][4].update(status="PARTIALLY_ACQUIRED"), PULL)

    def test_rebuilds_the_record_from_the_original_fields(self):
        """Strip every structured field and ACQ-17, run all three migrations: the record comes back the same."""
        # 2026-12-31 (WO-MOMRPULL1): the four manifest entries also go back to their pre-removal shape
        # (preserved_file restored, removal note dropped), so the MOMR-DEC script accepts them and the
        # MOMR-PULL script re-does the removal.
        HELD = {"OPEC-MOMR-2026-11-APPENDIX-XLSX": "evidence/original/opec_momr/momr-appendix-november-2026.xlsx",
                "OPEC-MOMR-2026-11-PDF": "evidence/original/opec_momr/momr-november-2026.pdf",
                "OPEC-MOMR-2026-12-PDF": "evidence/original/opec_momr/OPEC_MOMR_December_2026.pdf",
                "OPEC-MOMR-2026-12-APPENDIX-XLSX": "evidence/original/opec_momr/momr-appendix-december-2026.xlsx"}

        def strip(by_id, man):
            items = man["acquisition_checklist_section_2"]
            items.remove(by_id["ACQ-17"])
            by_id["ACQ-16"]["sources"] = ["OPEC-MOMR-2026-11-APPENDIX-XLSX"]
            for s in man["sources"]:
                if s["source_id"] in HELD:
                    s["preserved_file"] = HELD[s["source_id"]]
                    s.pop("note_update_2026-12-31_WO-MOMRPULL1", None)
            for it in items:
                for k in ("item_id", "status_events", "effective_status", "acquisition_scope", "outstanding_requirements"):
                    del it[k]
        with tree(strip) as d:
            self.assertNotEqual(script(d, "BAEA-003-R3", "--check").returncode, 0)
            for wo in ("BAEA-003-R3", LISTED, PULL):
                r = script(d, wo)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(script(d, "BAEA-003-R3", "--check").returncode, 0)
            rebuilt = json.loads((d / CS / "SOURCE_MANIFEST.json").read_text())
            others = {rel: (d / CS / rel).read_text() for rel in (
                "registers/PETROLEUM_UTILIZATION_REGISTER.json",
                "registers/TEMPORAL_PROVENANCE_REGISTER.json",
                "registers/CONDITION_CHANGE_REGISTER.json",
                "evidence/original/SHA256SUMS")}
        self.assertEqual(rebuilt, json.loads((ROOT / CS / "SOURCE_MANIFEST.json").read_text()))
        for rel, text in others.items():
            self.assertEqual(text, (ROOT / CS / rel).read_text(), rel)


if __name__ == "__main__":
    unittest.main()
