"""Temporary repository copies for validator tests (not a test module)."""
import json, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
CS = "case_studies/petroleum_forecast_2027"


def build(d, validator=None):
    shutil.copytree(ROOT / "registers", d / "registers")
    shutil.copytree(ROOT / "contracts", d / "contracts")
    for cs in (ROOT / "case_studies").iterdir():
        if cs.is_dir():
            shutil.copytree(cs / "registers", d / "case_studies" / cs.name / "registers")
            if (cs / "SOURCE_MANIFEST.json").exists():
                shutil.copy(cs / "SOURCE_MANIFEST.json", d / "case_studies" / cs.name)
            if (cs / "evidence/original/SHA256SUMS").exists():
                (d / "case_studies" / cs.name / "evidence/original").mkdir(parents=True)
                shutil.copy(cs / "evidence/original/SHA256SUMS", d / "case_studies" / cs.name / "evidence/original")
    (d / "scripts").mkdir()
    shutil.copy(validator or ROOT / "scripts/validate_registers.py", d / "scripts" / "validate_registers.py")


def run(name=None, mutate=None, tree=None, validator=None):
    """Copy the repository, apply a JSON mutation to one file and/or a tree mutation, run the validator.

    name: path relative to the case-study registers directory, or 'registers/<file>' / 'contracts/<file>'.
    validator: optional path to another validator file (BAEA-003-R2: baseline comparison in scripts/run_fixture_matrix.py).
    """
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        build(d, validator)
        if name is not None:
            p = d / name if name.startswith(("registers/", "contracts/")) else d / CS / "registers" / name
            o = json.loads(p.read_text())
            mutate(o)  # return value ignored, so list.pop / dict.pop mutations work
            p.write_text(json.dumps(o))
        if tree is not None:
            tree(d)
        return subprocess.run([sys.executable, str(d / "scripts/validate_registers.py")], capture_output=True, text=True)
