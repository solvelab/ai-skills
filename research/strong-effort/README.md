# research/strong-effort

Backing evidence for issue #418: can the `strong` tier, Claude Opus 5.6 on the hardest work, start at `medium` instead of
`high`?

This directory sits **outside `skills/`** on purpose: `generate.sh` publishes only `skills/`, so nothing here is installed in
a project. It changes no tier.

| File | What it is |
|---|---|
| [`protocol.md`](protocol.md) | The slices, the grading, the decision rule and the spending limit, written before the first paid session |
| [`prompts.md`](prompts.md) | The exact text each session receives |
| [`slices.py`](slices.py) | The scripts under review, taken from git, the key and the grader |
| [`run.py`](run.py) | The runner, the rule and the report |
| [`power.py`](power.py) | What a sample of this size can and cannot show |

```bash
python3 research/strong-effort/run.py --selftest   # free; needs bwrap, PyYAML and the full git history
python3 research/strong-effort/run.py stand-in     # free; the whole path against a local server
python3 research/strong-effort/run.py report       # free; the tables, from results/
```
