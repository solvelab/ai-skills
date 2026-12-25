# Questioning a delivery — the protocol

A cold reader compares the request with the delivery before the person sees it. The reader is the
`devils-advocate` agent, published in the same plugin as this skill, and how it questions is written there. This file says
when to call it, what to send and what to do with each question. `backlog`, `execute-backlog` and any rule outside the
rite use it; none of them restates it.

It advises and never gates: no question, verdict or failure of the agent stops the run.

## When

One call per moment, always before the person sees the delivery:

| Moment | Who calls | The delivery | Not called when |
|---|---|---|---|
| `draft` | `backlog`, before the preview | the whole preview: every item and its card | every item in it is estimated at the smallest size (`XS`) |
| `plan` | `execute-backlog`, step 7 | the plan, and the spec change when there is one | the check level is `local` |
| `result` | `execute-backlog`, start of step 12 | the diff, the tree and the raw output of the validations | the check level is `local` |
| `analysis` | the calling loop, outside the rite | an analysis or a recommendation the person asked to be deep | the person did not ask for depth |

- An idea split into several items is one call. A delivery adjusted after the person saw it is not questioned again.
- The level that counts is the one in force at that moment. An item raised from `local` during the run has its result
  questioned, although its plan was not.
- **The person can turn it off for the run**, in any words ("without the devil's advocate", "sem o do contra"). It holds for
  every moment still ahead. Do not offer it, and do not ask whether to call.

## What to send

Look for `devils-advocate` among the agents the harness offers, under whatever prefix it lists it. State model and effort in the
call: the `strong` tier of `agent-delegation`, through the binding when there is one (*Dispatch by tier* in
`references/execution-flow.md`), else the session's own model at high effort. The message has four parts and nothing else:

1. **Request** — in the person's own words: the idea and the answers they gave, or the issue with its comments and what the
   person changed in the conversation.
2. **Delivery** — the text, or the paths to read. For a result: the work tree, the base to compare with, and the files changed.
3. **Moment** — `under-way` for a draft or a plan, `done` for a result or an analysis.
4. **State** — facts only: each command that ran, with its exit status and output. For a draft or a plan: that nothing was
   built yet, and in which step each proof is due.

**Never the author's defence in the first round**: why a choice is right, what was hard, the answer to an objection nobody made yet,
your own opinion of the delivery. A sentence that starts explaining is defence. A limit the delivery itself declares stays in it.

Wait for the answer before showing the delivery. `MISSING` in the answer → send what it asks for, once.

## What to do with each question

Every question and every gap ends in one of three outcomes. A gap that repeats a question counts once; an improvement may be
taken when it is inside the scope, and is not counted.

| Outcome | When |
|---|---|
| `changed` | the delivery changed because of it. In a plan that has a spec change, the change is updated and validated strict again |
| `answered` | it needed no change, there is evidence the person can open (`path:line`, a command and its output, the person's own words), and the second round settled it |
| `open` | everything else: no evidence, a doubt nobody could check, an answer the second round did not settle, a change that is outside the item |

- **A question about the result that is right is a finding**: *Findings during the run* in `references/execution-flow.md` gives its
  destination. Solved here → `changed`, and what it touched is checked again. Not solved here → `open`.
- **A question that asks a draft or a plan for a proof that cannot exist yet** is not a defect of the plan. The plan already names the
  check that will prove it → `answered`, citing that line. It does not → add the check: `changed`. Neither goes to the second round, and the
  proof is due in the call on the result.
- **The verdict decides no outcome.** The agent may call `holds` or `holds-with-gaps` a result with a requested behaviour that nobody
  saw happen. Either way that criterion is not proven, and the acceptance sweep treats it so.

**Second round** — only when some question was answered instead of changed: you do not close your own answer. Send the request, the delivery, those
questions and each answer with its evidence, to the same agent or to a new one. `settled` and `withdrawn` → `answered`; `open` → `open`.
It fails → those questions stay `open`. There is no third round.

## The line

One line per moment, in this fixed form, in English whatever the language around it, so that it can be counted later:

```text
Questioned (plan): 4 questions, 2 changed, 1 answered, 1 open, 48 s
Not questioned (plan): agent not available
```

- The first number is the sum of the other three. No question at all is `0 questions, 0 changed, 0 answered, 0 open`.
- **The time is read, never estimated**: the duration the harness returns with the answer of the agent, both rounds added, in whole
  seconds. In Claude Code it is `duration_ms`, in the usage block after the agent's answer or in the notification of a background agent. Any round
  without it → leave the time out of the line.
- The reasons for not questioning: `local check level`, `smallest size`, `turned off by the person`, `agent not available`,
  `agent failed`, `above the ceiling`.
- With nothing open, the line is all there is. With something open, list only those below it, in the language of the text around: the
  question, why it matters and what would settle it; and the agent's reason, when its last verdict was `does-not-hold`.

Where it goes: the `draft` line in the preview; the `plan` line in the plan; both lines of the run in the pull request body, in
the issue comment and in the final report. What goes to GitHub quotes nothing the person said only in the conversation. Open questions do not stop the run: they are shown with the plan, and named in the
question about the merge. An approval given with them in view accepts them, and they stay `open` in the record.

## When it cannot be called

The agent is not among those offered, the call fails, or the answer has no verdict → go on without it, and the line says why. No
second try, no other agent in its place, and never a questioning made by the author under its name. A ceiling below `strong` → not called,
unless the person allows it.

> Read on 2026-12-25 in local transcripts of Claude Code 2.1.345 to 2.1.358: `duration_ms` reached the calling session in the result of
> an agent it waited for, and in the notification of one in the background.
