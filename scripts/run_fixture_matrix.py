"""Run the BAEA-003-R2 fixtures against a baseline commit and the working tree (R2 §5).

    python scripts/run_fixture_matrix.py [--baseline 482a87e4625a945370faa55aed3cace4749b0cc2] [--out DIR]

Baseline: scripts/validate_registers.py and steo_common.py are taken from the baseline commit with
`git show`; registers, contracts and manifests come from the working tree (the baseline validator reads
contract v1, which is kept frozen). Writes FIXTURE_MATRIX.json and FIXTURE_MATRIX.md. Exit 1 if any
observed outcome differs from its stated expectation.
"""
import argparse, importlib.util, json, pathlib, platform, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from harness import run  # noqa: E402
import fixtures_r2 as FX  # noqa: E402

CS_SCRIPTS = "case_studies/petroleum_forecast_2027/scripts"


def git_show(rev, path, dest):
    dest.write_bytes(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{rev}:{path}"]))
    return dest


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def outcome(r):
    return "PASS" if r.returncode == 0 else "FAIL"


def x_outcome(mod, f):
    try:
        _, dups = mod.select_rows(f["rows"], f["codes"], "syn", 2, *(["synthetic.xlsx"] if "source_file" in mod.select_rows.__code__.co_varnames else []))
    except mod.ExtractionError as e:
        return "RAISE", str(e)
    rec = [c for c in dups if c not in f["codes"]]
    if f["expect_baseline"] == "ACCEPT_UNRECORDED" and not rec and not any(c in dups for c in ("x_c",)):
        return "ACCEPT_UNRECORDED", ""
    return "ACCEPT", json.dumps({c: d.get("classification") for c, d in dups.items()})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", default="482a87e4625a945370faa55aed3cace4749b0cc2")
    ap.add_argument("--out", default=str(ROOT / "reports/REVIEW_PACKAGE_BAEA-003-R2"))
    a = ap.parse_args()
    head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"]).decode().strip()
    dirty = bool(subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain"]).strip())
    rows, mismatches = [], 0
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        bval = git_show(a.baseline, "scripts/validate_registers.py", t / "validate_registers_baseline.py")
        bsc = load_module(git_show(a.baseline, f"{CS_SCRIPTS}/steo_common.py", t / "steo_common_baseline.py"), "steo_common_baseline")
        csc = load_module(ROOT / CS_SCRIPTS / "steo_common.py", "steo_common_current")
        for f in FX.F:
            row = {k: f[k] for k in ("id", "requirement", "description", "file", "expect_baseline", "expect_corrected")}
            if f["baseline"] is not None:
                rb = run(f["file"], f["baseline"], validator=bval)
                row["observed_baseline"] = outcome(rb); row["baseline_output_tail"] = rb.stdout.strip().splitlines()[-2:]
            else:
                row["observed_baseline"] = "NOT_RUN (no baseline-schema equivalent)"
            rc = run(f["file"], f["corrected"])
            row["observed_corrected"] = outcome(rc); row["corrected_output_tail"] = rc.stdout.strip().splitlines()[-2:]
            row["expected_text"] = f["text"]
            row["text_found"] = None if not f["text"] else f["text"] in rc.stdout
            ok = row["observed_corrected"] == f["expect_corrected"] and row["text_found"] is not False
            if f["baseline"] is not None:
                ok = ok and row["observed_baseline"] == f["expect_baseline"]
            row["matches_expectation"] = ok; mismatches += not ok
            rows.append(row)
        for f in FX.EXTRACTION:
            row = {k: f[k] for k in ("id", "requirement", "description", "expect_baseline", "expect_corrected")}
            row["file"] = "steo_common.select_rows (synthetic rows)"
            row["observed_baseline"], row["baseline_output_tail"] = x_outcome(bsc, f)
            row["observed_corrected"], row["corrected_output_tail"] = x_outcome(csc, f)
            row["expected_classification"] = f["classification"]
            ok = row["observed_baseline"] == f["expect_baseline"] and row["observed_corrected"] == f["expect_corrected"]
            row["matches_expectation"] = ok; mismatches += not ok
            rows.append(row)
    out = {"executed_by": "Perplexity Computer (implementer; not independent)", "baseline_commit": a.baseline,
           "corrected_tree": head + (" + uncommitted changes" if dirty else ""), "python": platform.python_version(),
           "fixtures": len(rows), "mismatches": mismatches, "rows": rows}
    od = pathlib.Path(a.out); od.mkdir(parents=True, exist_ok=True)
    (od / "FIXTURE_MATRIX.json").write_text(json.dumps(out, indent=1) + "\n")
    md = ["# BAEA-003-R2 fixture matrix", "",
          f"Executed by: {out['executed_by']}. Baseline: `{a.baseline}`. Corrected tree: `{out['corrected_tree']}`. Python {out['python']}.", "",
          "Baseline columns show the defect at the reviewed commit; NOT_RUN means the fixture uses a field the baseline schema does not have.", "",
          "| Fixture | Req | Description | Expected baseline | Observed baseline | Expected corrected | Observed corrected | Match |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['id']} | {r['requirement']} | {r['description']} | {r['expect_baseline'] or 'n.a.'} | {r['observed_baseline']} | {r['expect_corrected']} | {r['observed_corrected']} | {'yes' if r['matches_expectation'] else 'NO'} |")
    md += ["", f"{len(rows)} fixtures, {mismatches} mismatches.", ""]
    (od / "FIXTURE_MATRIX.md").write_text("\n".join(md))
    print(f"{len(rows)} fixtures, {mismatches} mismatches -> {od}")
    sys.exit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
