# Results

## Baseline: before routing

Executions that started from 2026-11-12 to 2026-12-12, before any routed one, Claude Code up to 2.1.318.
75 executions, read with `measure.py`. The sessions of the simulation below are left out.

| Where | Model | API messages | Cost | Share |
|---|---|---|---|---|
| Conversation | claude-opus-5-5 | 38,746 | $3,074.00 | 57.6% |
| Conversation | claude-fable-5-2 | 1,207 | $218.00 | 4.1% |
| Agents | claude-opus-5-5 | 26,982 | $1,951.15 | 36.6% |
| Agents | claude-fable-5-2 | 360 | $56.52 | 1.1% |
| Agents | claude-sonnet-5-5 | 1,100 | $33.90 | 0.6% |
| Agents | claude-haiku-5-5 | 88 | $0.50 | 0.0% |

Median per execution: $16.95. Median prompt per message in the conversation, taken per execution: about
222 thousand tokens.

The total and the typical run say different things:

| | Cost in agents |
|---|---|
| All 75 executions, weighted by cost | 38% |
| Without the 5 most expensive, which are 57% of the total | 20% |
| Median execution | 4.5% (30 of the 75 used no agent) |

Issue #317 put 97% of the cost in the conversation and 3% in agents. It had read only the sessions
where the command was typed; most executions start through the `Skill` tool. Its number is close to the
typical run and wrong for the total, where a few long runs with many agents weigh most. Of the 910
agents, 815 were called with no model stated, and Opus is 96% of what agents cost.

## Simulation: does the text do what it says

Claude Code 2.1.318, 2026-12-12, `claude -p` with the changed plugin loaded by `--plugin-dir`, user
settings left out, a restricted list of allowed commands, a throwaway repository, a fake `gh` and an
acceptance service that refuses twice. Total cost: $8.48. One run per case, so this shows that the path
works, not how often.

| Case | Expected | Observed |
|---|---|---|
| Binding present, three slices | plan shows tier, model, effort, reason | yes; one plan left the reason out, and the text was changed to ask for it on every row |
| Slice on a trust boundary | `strong`, sent to an agent | classified `strong`; first run kept it in the conversation, after the fix it went to Opus at high effort |
| Two refusals of one slice | moves up one tier | failed twice, passed on the third version: Haiku, Haiku again, then a new agent on Sonnet, accepted |
| Small item, conversation on Opus | done in the conversation, reason in the plan | first run dispatched it; after the fix, done in the conversation |
| Small item, conversation on Fable | dispatched | yes, in the plan; that run was not carried to implementation |
| No `execution` key | as before | yes, all of it in the conversation, no model in the plan |

After the runs, a review of the text added rules that no session has exercised: a `strong` small item, a
work tree that is not clean, failures the slice did not cause, and the full validation at the end. The
implementation with the conversation on Fable was not exercised either.

The escalation failed because the session worked from `SKILL.md` alone and never opened the reference
that held the rule. The count of refusals now sits in the step that dispatches.

## Routed executions

Not run yet. Protocol: [`README.md`](README.md).

| Issue | Size, kind | Pair | Conversation | Agents | Pair's total | Validations | Corrections asked | Escalations |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |
