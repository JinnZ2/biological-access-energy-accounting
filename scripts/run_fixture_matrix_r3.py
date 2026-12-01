"""Run the BAEA-003-R3 fixtures against the reviewed commit and the working tree (R3 §6 steps 4-5).

    python scripts/run_fixture_matrix_r3.py [--baseline 59238d5d5aaf2aafb7dabceb7dd147c2cf725ca7] [--out DIR]

Four parts:
  1. R3 validator fixtures (R21, R22, and R2 must-accepts restated with events): the same input is given to the
     baseline validator (taken from the baseline commit with `git show`) and to the working-tree validator.
  2. R3 select_rows fixtures (R20): the baseline select_rows is called as the baseline extractors called it, with
     no formatting and no marker, because it has neither parameter; the corrected one gets both.
  3. R2 validator fixtures on the working tree, twice: as written in R2, and event-backed (every INDEPENDENTLY_VERIFIED
     record cites a matching independent event), so each must-reject fails for its own stated reason and not only
     because R21 now rejects unbacked verification. Fixtures R3 supersedes carry their R3 expectation and reason.
  4. R2 select_rows fixtures on the working tree, with the R3 expectation where superseded.
Writes FIXTURE_MATRIX.json and FIXTURE_MATRIX.md. Exit 1 if any observed outcome differs from its expectation.
Executed by the implementer; this is not independent execution.
"""
import argparse, importlib.util, json, pathlib, platform, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from harness import run  # noqa: E402
import fixtures_r2 as R2  # noqa: E402
import fixtures_r3 as R3  # noqa: E402

CS_SCRIPTS = "case_studies/petroleum_forecast_2027/scripts"
R2_OVERRIDE = {"F15-02": ("FAIL", "PASS"), "F15-04": ("FAIL", "PASS"), "F15-07": ("FAIL", "PASS"), "F16-07": ("FAIL", "PASS")}  # (as written, event-backed)
X_OVERRIDE = {"F18-05": "RAISE"}


def git_show(rev, path, dest):
    dest.write_bytes(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{rev}:{path}"]))
    return dest


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def outcome(r):
    return "PASS" if r.returncode == 0 else "FAIL"


def tail(r):
    return r.stdout.strip().splitlines()[-2:]


def x_call(mod, f, corrected):
    kw = {"formats": f["formats"], "marker": f["marker"]} if corrected else {}
    try:
        _, dups = mod.select_rows(f["rows"], f["codes"], "syn", 2, "synthetic.xlsx", **kw)
    except mod.ExtractionError as e:
        return "RAISE", str(e)
    return "ACCEPT", json.dumps({c: d.get("classification") for c, d in dups.items()})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", default="59238d5d5aaf2aafb7dabceb7dd147c2cf725ca7")
    ap.add_argument("--out", default=str(ROOT / "reports/REVIEW_PACKAGE_BAEA-003-R3"))
    a = ap.parse_args()
    head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"]).decode().strip()
    dirty = bool(subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain"]).strip())
    rows, mismatches = [], 0
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        bval = git_show(a.baseline, "scripts/validate_registers.py", t / "validate_registers_baseline.py")
        bsc = load_module(git_show(a.baseline, f"{CS_SCRIPTS}/steo_common.py", t / "steo_common_baseline.py"), "steo_common_baseline")
        csc = load_module(ROOT / CS_SCRIPTS / "steo_common.py", "steo_common_current")

        for f in R3.V:   # part 1
            row = {"part": "R3 validator", **{k: f[k] for k in ("id", "requirement", "description", "expect_baseline", "expect_corrected")}}
            row["file"] = f["file"] or "(tree only)"
            rb = run(f["file"], f["mutate"], f["tree"], validator=bval)
            rc = run(f["file"], f["mutate"], f["tree"])
            row.update(observed_baseline=outcome(rb), baseline_output_tail=tail(rb), observed_corrected=outcome(rc), corrected_output_tail=tail(rc),
                       expected_text=f["text"], text_found=None if not f["text"] else f["text"] in rc.stdout)
            ok = row["observed_corrected"] == f["expect_corrected"] and row["text_found"] is not False
            if f["expect_baseline"] is not None:
                ok = ok and row["observed_baseline"] == f["expect_baseline"]
            row["matches_expectation"] = ok; mismatches += not ok; rows.append(row)

        for f in R3.X20:   # part 2
            row = {"part": "R3 select_rows", **{k: f[k] for k in ("id", "requirement", "description", "expect_baseline", "expect_corrected")}}
            row["file"] = f"steo_common.select_rows (synthetic; marker {f['marker']}, formats {'given' if f['formats'] else 'none'})"
            row["observed_baseline"], row["baseline_output_tail"] = x_call(bsc, f, False)
            row["observed_corrected"], row["corrected_output_tail"] = x_call(csc, f, True)
            row["expected_classification"] = f["classification"]
            cls_ok = f["classification"] in row["corrected_output_tail"]
            ok = row["observed_baseline"] == f["expect_baseline"] and row["observed_corrected"] == f["expect_corrected"] and cls_ok
            row["matches_expectation"] = ok; mismatches += not ok; rows.append(row)

        for f in R2.F:   # part 3
            exp_raw, exp_ev = R2_OVERRIDE.get(f["id"], (f["expect_corrected"], f["expect_corrected"]))
            rc = run(f["file"], f["corrected"]) if f["corrected"] else run()
            with R3.event_backed() as tree:
                re_ = run(f["file"], f["corrected"], tree) if f["corrected"] else run(tree=tree)
            row = {"part": "R2 validator on current tree", "id": f["id"], "requirement": f["requirement"], "description": f["description"],
                   "file": f["file"], "superseded": R3.SUPERSEDED.get(f["id"]),
                   "expect_baseline": exp_raw, "observed_baseline": outcome(rc), "baseline_output_tail": tail(rc),
                   "expect_corrected": exp_ev, "observed_corrected": outcome(re_), "corrected_output_tail": tail(re_),
                   "expected_text": f["text"], "text_found": None if not f["text"] else f["text"] in re_.stdout}
            ok = row["observed_baseline"] == exp_raw and row["observed_corrected"] == exp_ev and row["text_found"] is not False
            row["matches_expectation"] = ok; mismatches += not ok; rows.append(row)

        for f in R2.EXTRACTION:   # part 4
            exp = X_OVERRIDE.get(f["id"], f["expect_corrected"])
            o, msg = x_call(csc, {**f, "formats": None, "marker": "UNSPECIFIED"}, True)
            row = {"part": "R2 select_rows on current tree", "id": f["id"], "requirement": f["requirement"], "description": f["description"],
                   "file": "steo_common.select_rows (synthetic; marker UNSPECIFIED, formats none)", "superseded": R3.SUPERSEDED.get(f["id"]),
                   "expect_baseline": None, "observed_baseline": "NOT_RUN", "expect_corrected": exp, "observed_corrected": o, "corrected_output_tail": msg}
            row["matches_expectation"] = o == exp; mismatches += o != exp; rows.append(row)

    out = {"executed_by": "Perplexity Computer (implementer; not independent)", "baseline_commit": a.baseline,
           "corrected_tree": head + (" + uncommitted changes" if dirty else ""), "python": platform.python_version(),
           "fixtures": len(rows), "mismatches": mismatches, "rows": rows}
    od = pathlib.Path(a.out); od.mkdir(parents=True, exist_ok=True)
    (od / "FIXTURE_MATRIX.json").write_text(json.dumps(out, indent=1) + "\n")
    md = ["# BAEA-003-R3 fixture matrix", "",
          f"Executed by: {out['executed_by']}. Baseline: `{a.baseline}`. Corrected tree: `{out['corrected_tree']}`. Python {out['python']}.", "",
          "Parts 1 and 2 give the same input to the baseline and the corrected code. In parts 3 and 4 (earlier fixtures on the current tree) "
          "the first pair of columns is the fixture as written in R2 and the second pair is the event-backed re-run; part 4 has no baseline column.", ""]
    for part in ("R3 validator", "R3 select_rows", "R2 validator on current tree", "R2 select_rows on current tree"):
        pr = [r for r in rows if r["part"] == part]
        h = ("As written", "Event-backed") if part.startswith("R2 validator") else ("Baseline", "Corrected")
        md += [f"## {part}", "", f"| Fixture | Req | Description | Expected {h[0].lower()} | Observed {h[0].lower()} | Expected {h[1].lower()} | Observed {h[1].lower()} | Match |",
               "|---|---|---|---|---|---|---|---|"]
        for r in pr:
            desc = r["description"] + (f" (superseded: {r['superseded']})" if r.get("superseded") else "")
            md.append(f"| {r['id']} | {r['requirement']} | {desc} | {r['expect_baseline'] or 'n.a.'} | {r['observed_baseline']} | {r['expect_corrected']} | {r['observed_corrected']} | {'yes' if r['matches_expectation'] else 'NO'} |")
        md.append("")
    md += [f"{len(rows)} fixtures, {mismatches} mismatches.", ""]
    (od / "FIXTURE_MATRIX.md").write_text("\n".join(md))
    print(f"{len(rows)} fixtures, {mismatches} mismatches -> {od}")
    for r in rows:
        if not r["matches_expectation"]:
            print("MISMATCH", r["part"], r["id"], r["observed_baseline"], r["observed_corrected"], r.get("corrected_output_tail"))
    sys.exit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
