# research/execution-routing

Backing evidence for issue #317: what an `/execute-backlog` run costs, by model, and whether sending
each slice of the work to a model that fits its difficulty changes that without lowering quality.

This directory sits outside `skills/`, so `generate.sh` does not publish it. No skill cites a saving:
two real executions were compared, and in neither did the routed run cost less than its pair. The third was
waived, because it could no longer change the decision: the verdict is in [`results.md`](results.md). Issue #329
then read what the conversation itself spends on, and added the command batch; its effect on a whole execution is
not measured yet.

| File | What it is |
|---|---|
| [`measure.py`](measure.py) | Reads Claude Code's local transcripts and reports cost per execution and per model; `--by-work` splits the conversation by kind of work. `--selftest` runs without network. |
| [`results.md`](results.md) | The baseline, the simulation, the table the real executions fill, and what the conversation spends on. |

```bash
python3 research/execution-routing/measure.py --selftest
python3 research/execution-routing/measure.py --since 2026-11-12 --markdown
python3 research/execution-routing/measure.py --root ~/.claude/projects/<project> --issue 314 --markdown
```

## Protocol, fixed before any routed execution

1. At least three real issues, executed with the tiers bound. No bench paid apart.
2. Record for each: size, kind of work, cost in the conversation and in agents, validations, review
   corrections asked after the pull request, and escalations.
3. Compare each with an earlier execution of similar size and kind, named before reading its cost.
4. **The routed flow becomes the default only if** every validation passes, the corrections asked are
   not more than in the pair, and the cost of the pair is lower in at least two of the three. Anything
   else: the default stays as it is, and the result is recorded all the same.
5. No percentage is published from three cases.

## What a number here does not say

- The published results use the API list prices read on 2026-12-12; the table in `measure.py` carries
  the date of its own reading. How each model weighs on a subscription limit is not stated in the
  documentation that was read.
- An execution lasts until the next one starts or the session ends, so other work done later in the
  same session is counted in it. Compare sessions that did only the issue.
- The transcripts are the maintainer's and stay private. A stranger can re-run the self-test and the
  script on their own transcripts, not reproduce these numbers.
