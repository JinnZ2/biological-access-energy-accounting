# biological-access-energy-accounting: what holds up the open pull requests

Read 2026-12-28 23:10 UTC. **Out of date as soon as anything merges.**

To rerun it, in the folder that holds `pr_map.py` and `holds.jsonl` ([one copy, in JinnZ2/JinnZ2](https://github.com/JinnZ2/JinnZ2/tree/main/pr-map)):

```sh
python3 pr_map.py fetch
python3 pr_map.py build
```

Then reread any line marked `RECHECK` or `VOID`, change it in `holds.jsonl`, not on this page, and build again. Each repo's page comes out as `repos/<repo>.md`; it goes in that repo as `pr-map/README.md`.

All repos on one page: [ALL.md](https://github.com/JinnZ2/JinnZ2/blob/main/pr-map/ALL.md).

```text
3 OPEN

WAITING ON, HERE OR UP THE CHAIN
REVIEW    ████████████   3

OPEN GAPS ████████       2
          named in their own text, counted apart
```

## The narrow points

```text
  3 ◄─ 1
    │  REVIEW: a look by a named family
    │  from: Kimi
    │  order: WO-REVIEWS1228
    └─ 2 3

  2 ◄─ 2
    │  REVIEW: a look by a named family
    │  from: Kimi
    │  order: WO-REVIEWS1228
    └─ 3

```

**How to read it.** In the bars a pull request counts once under each kind it waits on, so the bars add to more than the total. In the branches, the number on the left is how many pull requests wait at that point, itself included. Everything on the branches below it is stuck behind it.

`OBSERVED` = read off the pull request, its branch, its checks or the bus. `DERIVED` = worked out from those. `VOID` = nobody has said. `RECHECK` = something moved since the line was read.

`MERGE` = nothing was found missing: it goes in on the evidence, by any agent that holds the [merge gates](https://github.com/JinnZ2/JinnZ2/blob/main/AGENT_ROUTINE.md). `DECISION` = a yes or no from the one named.

`GAP` on a row = a question the pull request's own text leaves open, with the family asked and the order. These are counted apart from the bars, because no order says a gap stops the merge.

Knowledge holds point at the [gap map](https://github.com/JinnZ2/JinnZ2/blob/main/dispatch/GAP_MAP_2026-12-10.md) by id; `VOID` there means the gap has no entry yet.

## Every open pull request

| PR | What it is | Held by | Lacks | From | GitHub shows | Basis |
|---|---|---|---|---|---|---|
| [1](https://github.com/JinnZ2/biological-access-energy-accounting/pull/1) | voice notes, filed | · | REVIEW: a look by a named family (WO-REVIEWS1228) | Kimi | checks none | OBSERVED, OWED.md |
| [2](https://github.com/JinnZ2/biological-access-energy-accounting/pull/2) | first source survey | 1 | PR: its base is that branch |  | checks green | OBSERVED, base branch |
| then |  | · | REVIEW: a look by a named family (WO-REVIEWS1228) | Kimi |  | OBSERVED, OWED.md |
| then |  | · | GAP: measured energy efficiencies; three small made-up cases (WO-GAPS1228 G8, G17) | DeepSeek and GLM |  | OBSERVED, bus order |
| [3](https://github.com/JinnZ2/biological-access-energy-accounting/pull/3) | petroleum forecast case | 2 | PR: its base is that branch |  | checks green | OBSERVED, base branch |
| then |  | · | REVIEW: a look at the current head (WO-REVIEWS1228) | Grok |  | OBSERVED, PR body |
| then |  | · | GAP: an energy outlook beside a forecast (WO-GAPS1228 G5) | Luna |  | OBSERVED, bus order |
