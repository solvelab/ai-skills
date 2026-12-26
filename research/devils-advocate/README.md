# research/devils-advocate

Backing evidence for issue #451: does the agent [`devils-advocate`](../../agents/devils-advocate.md) find what a delivery missed,
without knocking down a good one? This directory sits outside `skills/` and `agents/`, so `generate.sh` does not publish it.

| File | What it is |
|---|---|
| [`protocol.md`](protocol.md) | The first trial: cases, isolation, key, pass rule and spending limit, written before the first paid session |
| [`results.md`](results.md) | The first trial, case by case, with the cost: not passed |
| [`protocol-2.md`](protocol-2.md) | The second trial: new deliveries, a corrected agent and a package that says what was taken out |
| [`results-2.md`](results-2.md) | The second trial, case by case, with the cost: passed |
| [`protocol-3.md`](protocol-3.md) | The third trial, for issue #469: operations, decisions, and whether a new session calls the agent |
| [`cases-3/`](cases-3/) | What each reading and session of the third trial received, all invented |
| [`results-3.md`](results-3.md) | The third trial, with the cost and the decision about a specialised agent: passed |

## Status

**First trial, 2026-12-25: not passed.** One of three known misses found, no good delivery refused, US$ 2.57. The text of the agent
was corrected after it.

**Second trial, 2026-12-25: passed**, on other deliveries. Three of three known misses found, no good delivery refused, US$ 2.93.

**Third trial, 2026-12-26: passed**, on two operations and two decisions. Both known misses found, neither good proposal refused. No specialised agent is
created. The sessions that call it met what was expected on the second run. US$ 2.54.
