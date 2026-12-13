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

Protocol: [`README.md`](README.md). Issue #322 filled this table, with executions of any repository.

| Issue | Size, kind | Pair | Conversation | Agents | Pair's total | Validations | Corrections asked | Escalations |
|---|---|---|---|---|---|---|---|---|
| solvelab/ai-skills#314 | L, new skill with script and hook | solvelab/ai-skills#270: M, script and hook in a skill | $7.05 | $5.38 | $5.25 | all pass | 2, then a change of design | none |
| solvelab/mydaily#82 | L, dashboard view with endpoints | solvelab/mydaily#28: L, dashboard screen with endpoints | $4.02 | $2.80 | $5.39 | all pass | none before it closed; see the notes | none |

### Verdict, 2026-12-13

**Routing does not become the default.** It stays as it was: off, until a backlog config or the user's own rules
bind the tiers to models.

- **Why:** the routed run cost more than its pair in both rows, $12.43 against $5.25 and $6.82 against $5.39. The
  protocol asks for a lower cost in at least two of three, which a third execution could no longer reach.
- **Two executions, not three.** The third, with the conversation on Fable, was waived by the maintainer on
  2026-12-13 because it could not change the decision. Whether a conversation on Fable leaves every slice to an
  agent stays unproven.
- **What held:** validations passed in both, and no slice was rejected or moved up a tier.
- **What this does not show:** that routing always costs more. These are two cases, one of them against a smaller
  pair, at API list prices.

Notes on solvelab/ai-skills#314, read on 2026-12-13:

- **The pair was changed, before the cost of either was used.** The plan named #269, whose execution does not
  appear under its number in this repository's transcripts. `measure.py` without `--root` answered with another
  repository's issue 269. #270 was named next, without its cost having been read.
- **The pair's cost stops at its merge.** Its session went on with an audit, so the transcripts were cut at
  2026-12-12T06:31:03Z, when the pull request merged. Uncut, the script gives $38.77.
- **The pair is smaller** (M against L) and used no agent. These two totals alone do not show a saving or a loss.
- **The cost goes up to the two corrections**, cut at 2026-12-13T01:56:30Z. It was $10.14 just before the pull
  request was opened.
- **The pull request never merged.** The exercise moved from the reply to a card, and the plugin to a repository of
  its own. That work is a new design, so it is not counted here; uncut, the script gives $20.60.
- **Not in the cost:** the simulation, $1.53 on Sonnet.
- **The calling loop corrected two slices after reading them:** answers that could be taken for an approval of work,
  and right answers the deck would call wrong. Neither went back to the agent, so no slice was rejected.
- **Corrections asked**, on the first real use: the placement test raised a level the learner had stated, and some
  questions asked for the answer in Portuguese.

Notes on solvelab/mydaily#82, read on 2026-12-13:

- **The pair was named after the execution, by an agent that had read no cost.** The calling loop had already seen
  the cost of the runs since 2026-12-12, so it did not choose. The cost of #28 was read only after it was named.
- **Both costs stop at the merge** of the pull request: 2026-12-13T02:39:59Z, and 2026-12-10T13:13:03Z for the pair.
- **The sizes are close:** 22 files, 1,757 lines added and 96 removed, against 17 files, 1,435 and 105.
- **The pair ran on Opus alone**, with no agent, in a session that had executed other issues before.
- **Three slices:** server on Opus, view on Sonnet, documentation on Haiku, each with model and effort stated. The
  calling loop fixed two layout defects of the view itself, so no slice was rejected.
- **Corrections asked:** the maintainer approved the delivery as it was. Minutes later they asked for shorter
  phrases in the view, which became an issue of its own, solvelab/mydaily#87.
- **Uncut, the script gives $20.87**, because #87 ran in the same session without a new command, and the script only
  starts an execution at a command.

## What the conversation spends on

Read on 2026-12-13 with `measure.py --since 2026-12-12 --by-work`: 34 executions, the conversation only, without the
agents. The kind is guessed from the command, so the split is approximate.

| Kind | API messages | Cost | Share |
|---|---|---|---|
| operation (git, `gh`, the board, deploys) | 791 | $76.24 | 29.3% |
| mixed (an operation that also writes a file in the same call) | 438 | $51.76 | 19.9% |
| validation (tests, linters, gates) | 294 | $40.48 | 15.6% |
| read | 332 | $33.56 | 12.9% |
| edit | 197 | $20.68 | 8.0% |
| text, no tool | 310 | $20.67 | 7.9% |
| other | 109 | $9.76 | 3.8% |
| agent calls | 52 | $6.87 | 2.6% |

The tiers sent the writing of code to agents and kept every command in the conversation. Operations and validations
alone are 45%, which fits the verdict above without proving its cause.

A command is sent by a message that reads the whole context again: $0.10 on average for an operation, against $0.13
for a message that calls an agent. So one command is not worth a dispatch, and a sequence may be. Estimated with $0.27
for each dispatch and its return, and $0.01 for each command in the agent:

| Sent to an agent | Net effect on the conversation's cost |
|---|---|
| Every operation or validation, however short the sequence | 18% more |
| Only sequences of three messages or more, as they happened | 6% less |
| The same, if the mixed calls were also in the sequences | up to 24% less |

The last row was read over 32 executions earlier the same day. It asks for the texts and edits to be ready before the
commands start, and it is a ceiling: part of those sequences decides something between two commands. Issue #329 wrote
the command batch from this reading. Whether a whole execution gets cheaper is not measured yet.

First real batch, in issue #329 itself: 16 validation commands in one Haiku agent at low effort, $0.0087 in three
messages, all exit codes returned. The dispatch and the reading of its return are conversation messages and are not
in that number. The conversation that held #325, the analysis and #329 had cost $3.55 when this was written, and its
two agents $0.29; the closing commands came later.
