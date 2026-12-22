# research/opus-5-6-audit

Backing evidence for issue #408: does the text of this catalog still fit Claude Opus 5.6, and what should change? The
maintainer's daily model is now Opus 5.6, and the last audit was made for Opus 5.5.

This directory sits **outside `skills/`** on purpose: `generate.sh` publishes only `skills/`, so nothing here is
installed in a project. The audit changed no skill, agent or rule.

## Read in this order

| File | What it is |
|---|---|
| [`results.md`](results.md) | **The report.** The terse register first, then effort, the inventory of the 41 skills and three agents, the findings and the stops of `execute-backlog`. |
| [`drafts.md`](drafts.md) | The proposed fixes, in order, each with goal, scope and acceptance criteria. None is an issue yet. |
| [`protocol.md`](protocol.md) | How the replies were compared and the decision rule, written before the first reply. The amendments are dated. |
| [`findings.json`](findings.json), [`stops.json`](stops.json) | The same findings and stops, for the check. |
| [`requests.json`](requests.json), [`effort-task.py`](effort-task.py) | The input: six requests with their required facts, and a file with eight planted defects. |
| [`run.py`](run.py) | The runner. |
| [`results/`](results) | The replies, the reader's verdicts, the probes and the cost of every session. |

## Running it

```bash
# offline
python3 research/opus-5-6-audit/run.py --selftest
python3 research/opus-5-6-audit/run.py check     # each quote is on its line, and no skill is missing
python3 research/opus-5-6-audit/run.py report    # the tables

# PAID, from a temporary folder that is not a session's scratchpad (Claude Code ignores a CLAUDE.md there)
root=$(mktemp -d)
python3 research/opus-5-6-audit/run.py probe --root "$root"
python3 research/opus-5-6-audit/run.py replies --root "$root" --arms terse plain
python3 research/opus-5-6-audit/run.py read --root "$root" --against terse
```

A reply that already exists is not paid for again. The runner refuses a session that could pass US$ 4.50 in total.

## Status

**Measured on 2026-12-22, US$ 4.26 in 98 sessions.** The terse register loses: plain replies were preferred in 10 of 12
pairs. 28 skills to change, 13 to keep, none to trim. The limits are at the end of `results.md`.
