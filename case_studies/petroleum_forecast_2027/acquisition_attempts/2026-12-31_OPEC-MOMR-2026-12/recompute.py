"""Recompute every DERIVED number in README.md from figures.json. Standard library only, no network.

python3 recompute.py          print the numbers
python3 recompute.py --check  exit 1 if README.md does not carry each of them
It checks arithmetic. It cannot show that a December figure matches OPEC's report.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "figures.json").read_text())
v = {f["id"]: f["value"] for f in d["december"] + d["november_held_on_pr3_branch"]["figures"]}

rows = [
    ("PU-003 2026 level, December minus November", v["D26"] - v["N_D26"], 2),
    ("PU-003/TP-009 2027 level, December minus November", v["D27"] - v["N_D27"], 2),
    ("2026 growth, December minus November", v["G26"] - v["N_G26"], 2),
    ("2027 growth, December minus November", v["G27"] - v["N_G27"], 2),
    ("implied 2025 level, December", v["D26"] - v["G26"], 2),
    ("OECD 2026, December minus November", v["OECD26"] - v["N_OECD26"], 2),
    ("non-OECD 2026, December minus November", v["NON26"] - v["N_NON26"], 2),
    ("OECD 2027, December", v["OECD26"] + v["OECDG27"], 2),
    ("non-OECD 2027, December", v["NON26"] + v["NONG27"], 2),
    ("OPEC minus IEA, 2025, December", v["IEF_OPEC25"] - v["IEF_IEA25"], 1),
    ("OPEC minus IEA, 2026, December", v["IEF_OPEC26"] - v["IEF_IEA26"], 1),
    ("OPEC minus IEA, 2027, December", v["IEF_OPEC27"] - v["IEF_IEA27"], 1),
    ("OPEC minus EIA, 2025, December", v["IEF_OPEC25"] - v["IEF_EIA25"], 1),
    ("OPEC minus EIA, 2026, December", v["IEF_OPEC26"] - v["IEF_EIA26"], 1),
    ("OPEC minus EIA, 2027, December", v["IEF_OPEC27"] - v["IEF_EIA27"], 1),
    ("OPEC minus EIA, 2025, November", v["N_D25"] - v["N_EIA25"], 2),
    ("OPEC minus EIA, 2026, November", v["N_D26"] - v["N_EIA26"], 2),
    ("Russia October, implied by December", v["RU11"] - v["RUCH"], 3),
    ("Russia October, December minus November", v["RU11"] - v["RUCH"] - v["N_RU10"], 2),
    ("Saudi October, secondary sources", v["SA11S"] - v["SACHS"], 3),
    ("Saudi change, direct communication", v["SA11D"] - v["SA10D"], 2),
    ("Saudi October, direct minus secondary", v["SA10D"] - (v["SA11S"] - v["SACHS"]), 2),
    ("Saudi November, direct minus secondary", v["SA11D"] - v["SA11S"], 2),
]

text = (HERE / "README.md").read_text() if "--check" in sys.argv else ""
missing = []
for name, x, n in rows:
    s = f"{x:.{n}f}"
    if float(s) == 0:
        s = s.lstrip("-")
    print(f"{s:>9}  {name}")
    if text and f"{name} | {s} |" not in text:
        missing.append(f"{name} = {s}")
if missing:
    sys.exit("not in README.md: " + "; ".join(missing))
