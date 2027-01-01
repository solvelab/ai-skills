# research/code-quality

Backing evidence for issue #475: does the agent [`code-quality-reviewer`](../../agents/code-quality-reviewer.md) find the problem a change is known to have,
and does it approve a good one? This directory sits outside `skills/` and `agents/`, so `generate.sh` does not publish it.

| File | What it is |
|---|---|
| [`protocol.md`](protocol.md) | Cases, isolation, key, pass rule and spending limit, written before the first paid session |
| [`results.md`](results.md) | The trial, case by case, with the cost: passed |

## Status

**First trial, 2027-01-01: passed.** Three of four known problems found, the repeated code among them, two of three good changes approved, no false serious problem. Approved or
not was the same in three readings of two changes. US$ 7.78. The text was corrected after the scored readings, and those
changes were not read again with it. The specialist and the comparison with the commands of Claude Code were not run.
