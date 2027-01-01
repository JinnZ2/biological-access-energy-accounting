"""Replays the acquisition checklist through its known migrations, in order.

A migration's --check has to accept what a later work order added, without accepting anything else. Reading the
`work_order` text inside the manifest cannot do that, because the edit under test can write that text itself.
So the accepted states are computed here from the migration scripts, and the manifest is compared with them.

CHAIN is the allow-list. Adding a later work order means adding its file here, one deliberate edit, and giving that
file an `extend_checklist(items)` function that changes a list of items exactly as its migration does.
"""
import copy, importlib.util, pathlib

HERE = pathlib.Path(__file__).resolve().parent
CHAIN = ["BAEA-003-R3_migrate.py", "BAEA-003-MOMR-DEC_migrate.py",
         "BAEA-003-MOMR-PULL_migrate.py"]  # 2026-12-31 (WO-MOMRPULL1): the removal of the held OPEC files
FIELDS = ("item_id", "status_events", "effective_status", "acquisition_scope", "outstanding_requirements")


def _load(name):
    spec = importlib.util.spec_from_file_location("chain_" + name.split("_")[0].replace("-", "_"), HERE / name)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def states(items):
    """The checklist after each link of CHAIN, starting from the original fields of the planned items."""
    plan = _load(CHAIN[0]).PLAN
    cur = [{k: copy.deepcopy(v) for k, v in it.items() if k not in FIELDS} for it in items if it["item"] in plan]
    out = []
    for name in CHAIN:
        _load(name).extend_checklist(cur)
        out.append(copy.deepcopy(cur))
    return out


def differences(items, state, allow_missing=False):
    """Where the structured fields of `items` differ from one computed state; extra, absent or moved items too."""
    have, want = [i["item"] for i in items], [i["item"] for i in state]
    if have != want:
        return [f"checklist items differ from the migration plan: unexpected {[i for i in have if i not in want]}, "
                f"missing {[i for i in want if i not in have]}"]
    # An item a later work order added is compared whole; a planned item on the fields the migrations write.
    plan = _load(CHAIN[0]).PLAN
    return [f"{i['item']}: {k} already present with different content" for i, s in zip(items, state)
            for k in (FIELDS if i["item"] in plan else sorted(set(i) | set(s)))
            if (k in i or not allow_missing) and i.get(k) != s.get(k)]


def position(items):
    """Index in CHAIN of the state the checklist is in, or stop. Only the first state may have fields missing."""
    found = [differences(items, s, allow_missing=(n == 0)) for n, s in enumerate(states(items))]
    for n, d in enumerate(found):
        if not d:
            return n
    raise SystemExit(min(reversed(found), key=len)[0] + "; nothing written")
