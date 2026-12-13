# Results

## Baseline: before routing

Executions that started from 2026-11-12 to 2026-12-12, before any routed one, Claude Code up to 2.1.318.
75 executions, read with `measure.py`. The sessions of the simulation below are left out.

| Where | Model | API messages | Cost | Share |
|---|---|---|---|---|
| Conversation | claude-opus-5-5 | 38,858 | $3,083.23 | 57.7% |
| Conversation | claude-fable-5-2 | 1,209 | $218.08 | 4.1% |
| Agents | claude-opus-5-5 | 26,981 | $1,950.98 | 36.5% |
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

## Pilot: issue #317 itself

The execution that wrote these rules already followed them: the plan listed the slices with tier,
model, effort and reason before approval, and each slice went to an agent. It is not one of the three
of the protocol, because the text changed while it ran and no pair was named.

| Where | Model | API messages | Cost |
|---|---|---|---|
| Conversation | claude-opus-5-5 | 84 | $8.29 |
| Agents | claude-opus-5-5 | 16 | $1.79 |
| Agents | claude-sonnet-5-5 | 9 | $0.54 |
| Agents | claude-haiku-5-5 | 7 | $0.01 |

Read on 2026-12-12, before the closing work. Four agents, three slices and one review, all with the model
stated in the call. No slice moved up a tier. The caller corrected the text of two slices and one
defect of the script after accepting them. The simulation sessions are not in this cost.

## Routed executions

Protocol: [`README.md`](README.md). Each row belongs to the issue that fills it, as one of its
acceptance criteria. The third one also writes the verdict: whether routing becomes the default.

| Issue | Size, kind | Pair | Conversation | Agents | Pair's total | Validations | Corrections asked | Escalations |
|---|---|---|---|---|---|---|---|---|
| #314 | L, new skill with script and hook | #270: M, script and hook in a skill | $4.76 | $5.38 | $5.25 | all pass | 3 so far | none |
| #315 | M, hook; conversation on Fable | | | | | | | |
| #316, or the third routed issue of any project if it comes first | | | | | | | | |

Notes on #314, read on 2026-12-13 at 00:55 UTC, before the pull request was opened:

- **The pair was changed, before the cost of either was used.** The plan named #269, whose execution does not
  appear under its number in this repository's transcripts. `measure.py` without `--root` answered with another
  repository's issue 269. #270 was named next, without its cost having been read.
- **The pair's cost stops at its merge.** Its session went on with an audit, so the transcripts were cut at
  2026-12-12T06:31:03Z, when the pull request merged. Uncut, the script gives $38.77.
- **The pair is smaller** (M against L) and used no agent. The two totals do not show a saving or a loss.
- **Not in the cost:** the simulation, $1.53 on Sonnet.
- **The calling loop corrected two slices after reading them:** answers that could be taken for an approval of work,
  and right answers the deck would call wrong. Neither went back to the agent, so no slice was rejected.
- **Corrections asked** after the pull request, on the first real use: the placement test raised a level the learner had
  stated, and some questions asked for the answer in Portuguese. Then the exercise moved from the reply to a card of the
  plugin, a change of design asked by the maintainer.
