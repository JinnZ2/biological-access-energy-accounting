"""Record the environment and checksums behind the derived STEO files (BAEA-003-R1 R09).

Writes evidence/derived/SHA256SUMS and evidence/derived/BUILD_ENVIRONMENT.json.
Run after regenerating the derived files. Standard library only; reads installed package
versions from metadata and does not import openpyxl. No network access.

  python record_build_environment.py          write both files
  python record_build_environment.py --check  fail if the committed files are out of date
                                              (checksums only; the Python and package versions
                                              recorded are those of the machine that wrote them)
"""
import hashlib, json, pathlib, platform, sys
from importlib import metadata

CS = pathlib.Path(__file__).resolve().parents[1]
ROOT = CS.parents[1]
DER = CS / "evidence/derived"
ORIG = CS / "evidence/original"
OUTPUTS = ["steo_regional_series.json", "steo_table3a_reconstruction.json"]
SCRIPTS = ["scripts/steo_common.py", "scripts/reconstruct_steo_balance.py", "scripts/extract_regional_series.py"]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pins():
    out = {}
    for line in (ROOT / "requirements-extract.txt").read_text().splitlines():
        line = line.split("#")[0].strip()
        if "==" in line:
            name, ver = line.split("==")
            out[name] = ver
    return out


def build():
    sums = "".join(f"{sha(DER / f)}  {f}\n" for f in OUTPUTS)
    installed = {}
    for name in pins():
        try:
            installed[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            installed[name] = "NOT_INSTALLED"
    env = {
        "record": "BAEA-003-R1 R09 build environment for evidence/derived",
        "python_version": platform.python_version(),
        "pinned_extraction_dependencies": pins(),
        "installed_extraction_dependencies": installed,
        "source_checksums_file": "evidence/original/SHA256SUMS",
        "source_checksums_sha256": sha(ORIG / "SHA256SUMS"),
        "extraction_script_sha256": {s: sha(CS / s) for s in SCRIPTS},
        "derived_output_sha256": {f: sha(DER / f) for f in OUTPUTS},
        "note": "CI regenerates the derived files with Python 3.12 and the pinned dependencies and fails on any byte difference. "
                "python_version is the interpreter that wrote this record; it is not a claim that other versions differ.",
    }
    return sums, json.dumps(env, indent=1) + "\n"


def main():
    sums, env = build()
    if "--check" in sys.argv:
        problems = []
        if (DER / "SHA256SUMS").read_text() != sums:
            problems.append("evidence/derived/SHA256SUMS is out of date")
        old = json.loads((DER / "BUILD_ENVIRONMENT.json").read_text())
        new = json.loads(env)
        for k in ("pinned_extraction_dependencies", "source_checksums_sha256", "extraction_script_sha256", "derived_output_sha256"):
            if old.get(k) != new[k]:
                problems.append(f"BUILD_ENVIRONMENT.json {k} is out of date")
        print("\n".join(problems) or "build environment record current")
        sys.exit(1 if problems else 0)
    (DER / "SHA256SUMS").write_text(sums)
    (DER / "BUILD_ENVIRONMENT.json").write_text(env)
    print("wrote", DER / "SHA256SUMS", DER / "BUILD_ENVIRONMENT.json")


if __name__ == "__main__":
    main()
