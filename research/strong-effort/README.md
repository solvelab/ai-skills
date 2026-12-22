# research/strong-effort

Backing evidence for issue #418: can the `strong` tier, Claude Opus 5.6 on the hardest work, start at `medium` instead
of `high`?

This directory sits **outside `skills/`** on purpose: `generate.sh` publishes only `skills/`, so nothing here is
installed in a project. It changes no tier.

| File | What it is |
|---|---|
| [`results.md`](results.md) | **The report**, with the recommendation first |
| [`protocol.md`](protocol.md) | The slices, the grading, the decision rule and the spending limit, written before the first paid session |
| [`prompts.md`](prompts.md) | The exact text each session receives |
| [`slices.py`](slices.py) | The scripts under review, taken from git, the key and the grader |
| [`run.py`](run.py) | The runner, the rule and the report |
| [`results/`](results) | The answers, the blind verdicts, the grades and the cost of every session |
| [`power.py`](power.py) | What a sample of this size can and cannot show |

```bash
python3 research/strong-effort/run.py --selftest   # free; needs bwrap, PyYAML and the full git history
python3 research/strong-effort/run.py stand-in     # free; the whole path against a local server
python3 research/strong-effort/run.py report       # free; the tables, from results/
```

`run.py trial` and `run.py round` cost money, and refuse a session that could pass US$ 4.80 in total.

## Status

**Measured on 2026-12-22, US$ 4.14 in 12 sessions.** On reviews, `medium` found almost the same known defects as `high`
(a gap of 1.9 points) for 26% less. The `strong` tier stays at `high`, because the slice that writes code did not finish
within its cap. The limits are at the end of `results.md`.
