# Questioning a delivery — the protocol

A cold reader compares the request with the delivery before the person sees it. The reader is the
`devils-advocate` agent, published in the same plugin as this skill, and how it questions is written there. This file says
when to call it, what to send and what to do with each question. `backlog`, `execute-backlog` and any rule outside the
rite use it; none of them restates it.

It advises and never gates: no question, verdict or failure of the agent stops the run by itself. The rules that already
stop a run (a finding that asks, an unproven criterion) keep stopping it, whoever raised the point.

## Contents

- [When](#when)
- [What to send](#what-to-send)
- [What to do with each question](#what-to-do-with-each-question)
- [The second round](#the-second-round)
- [The line](#the-line)
- [When it cannot be called](#when-it-cannot-be-called)

## When

One call per moment, always before the person sees the delivery:

| Moment | Who calls | The delivery | Not called when |
|---|---|---|---|
| `draft` | `backlog`, before the preview | the whole preview: every item and its card | every item in it is estimated `XS` |
| `plan` | `execute-backlog`, step 7 | the plan, and the spec change when there is one | the check level is `local` |
| `result` | `execute-backlog`, start of step 12 | the diff, the tree and what the validations returned | the check level is `local` |
| `analysis` | the calling loop, outside the rite | an analysis or a recommendation the person asked to be deep | the person did not ask for depth |

- An idea split into several items is one call. With several repositories, one call takes them all and the highest level decides.
- **Each moment is questioned once per run.** A delivery adjusted after the person saw it, or work that the sweep sends back, is
  checked again and not questioned again; the line keeps its counts, unless an open question is settled (*Open questions*, below).
- A result that was `local`, and whose level goes up before the final report, is questioned then, although its plan was not. A plan that was
  `local`, and whose level goes up before the approval, is questioned before it is shown again.
- **The person can turn it off for the run**, in any words ("without the devil's advocate", "sem o do contra"). It holds for
  every moment still ahead. Do not offer it, and do not ask whether to call.

## What to send

Look for `devils-advocate` among the agents the harness offers, under whatever prefix it lists it. State model **and** effort in the
call: the `strong` tier of `agent-delegation`, through the binding (*Dispatch by tier* in `references/execution-flow.md`); with no
binding, or none for `strong` and no ceiling below it, the session's own model at high effort. What the harness does not accept is left out. It never runs
in the calling loop. The message has four parts and nothing else:

1. **Request** — copied whole, never summarised, in the person's own words: the idea; or the issue, on the last part of a set the
   parent too, and each comment with its author, because only the person's and the requester's change the request. In both cases, everything the person
   said in the conversation that changes it: limits given with the command, answers to the questions of the run, what they set apart. For a
   result, also the plan as it was approved and every reply to it, word for word: that is where a cut was approved.
2. **Delivery** — the text, or the paths to read. For a result: the work tree, the base to compare with, and the files changed.
3. **Moment** — `under-way` for a draft or a plan, `done` for a result or an analysis.
4. **State** — facts only: each command that ran, with its exit status and the output there is (from a batch, what the batch returned). Then
   what was not done yet, and the step that does it. For a draft or a plan: nothing was built, and where each proof is due. For a
   result: the boxes, the pull request, the complete run when it is the pipeline's, the archive after the merge.

**Never the author's defence in the first round**: why a choice is right, what was hard, the answer to an objection nobody made yet,
your own opinion of the delivery. A sentence that starts explaining is defence. Nor a limit on the answer, such as "be brief" or a number
of questions: its form is the agent's. A limit or a reason that the delivery, or the approved plan, itself states stays in it.

Wait for the answer before showing the delivery. `MISSING` in the answer → send what it asks for, once.

## What to do with each question

Every question and every gap ends in one of three outcomes. A gap that repeats a question counts once; an improvement may be
taken when it is inside the scope, and is not counted.

| Outcome | When |
|---|---|
| `changed` | the delivery changed and now has what the question said would settle it, or the missing part of the gap. In a plan with a spec change, the change is updated and validated strict again |
| `answered` | it needed no change, there is evidence the person can open (`path:line`, a command and its output, the person's own words), and the second round settled it |
| `open` | everything else: met only in part, no evidence, a doubt nobody could check, an answer the second round did not settle |

- **A question about the result that is right is a finding**: *Findings during the run* in `references/execution-flow.md` gives its
  destination, and stops to ask where it says so. Solved here → `changed`, and what it touched is checked again. `open` only when that
  table, or the person's answer, lets it stay out; an unrelated one is counted `open`, and below the line and in the
  question about the merge it is only a pointer to the list of unrelated findings.
- **A question that asks for a proof that cannot exist yet** is not a defect. The plan already names the check that will prove it →
  `answered`, citing that line. It does not → add the check: `changed`. Neither goes to the second round, and the proof is due in
  the call on the result. For a result this covers only what the *State* gave to a later step, where the proof is due, never a behaviour the request asks for.
- **The verdict decides no outcome.** The agent may call `holds` or `holds-with-gaps` a result with a requested behaviour that nobody
  saw happen. Either way that criterion is not proven, and the acceptance sweep treats it so.

## The second round

Only when some question or gap was answered instead of changed, because you do not close your own answer. Send it to a **new** agent, with
the same model and effort: the request, the delivery as it is now, the whole first answer with the outcome of each item, and the
answers with their evidence. Name the ones to judge; an answered gap takes the next number after the questions.

`settled` and `withdrawn` → `answered`; `open`, or no mark → `open`. The round fails → those stay `open`. There is no third round.

## The line

One line per moment, in this fixed form, in English whatever the language around it, so that it can be counted later:

```text
Questioned (plan): 4 questions, 2 changed, 1 answered, 1 open, 48 s
Not questioned (plan): agent not available
```

- The first number is the sum of the other three. No question at all is `0 questions, 0 changed, 0 answered, 0 open`.
- **The time is read, never estimated**: the duration the harness returns with each answer of an agent, the two rounds added, in whole
  seconds. In Claude Code it is `duration_ms`, in the usage block after the agent's answer or in the notification of a background agent.
  Any round without it, or one agent resumed for both → leave the time out: a resumed agent may count from its first launch.
- The reasons for not questioning: `local check level`, `smallest size`, `turned off by the person`, `agent not available`,
  `agent failed`, `above the ceiling`.
- With nothing open, the line is all there is. With something open, list only those below it, in the language of the text around: the
  question, why it matters and what would settle it; the agent's reason, when its last verdict was `does-not-hold`; and how many
  questions the agent said it left out of its list.

**Where it goes**: the `draft` line in the preview; the `plan` line in the plan; both lines of the run in the body of the primary pull
request, in the issue comment and in the final report. A run that stops before the pull request puts them in its report. A line that
cannot be recovered is said to be missing, never rebuilt from memory.

**An open question written on GitHub** carries nothing, quoted or reworded, that came only from the conversation or from a place the readers of
that repository cannot open. Such a question stays in the report, and only its count goes there. The rest of what the rite writes there keeps its own rules.

**Open questions** are shown with the plan, and those of the result are named in the question about the merge. An approval given with them in view
accepts them: they stay `open` in the record and are not asked again, and it answers no other gate. "Approved" is not an answer to a question. The person's own
words about one move it to `answered`, and later work that delivers what would settle it moves it to `changed`; never the author's own judgement. The line
is then corrected wherever it was written.

## When it cannot be called

The agent is not among those offered, the call fails or is stopped, or the answer has no verdict → go on without it, and the line says why. No
second try, no other agent in its place, and never a questioning made by the author under its name. A ceiling below `strong` → not
called, and the line says `above the ceiling`; the person may allow it.

> Read on 2026-12-25 in local transcripts of Claude Code 2.1.345 to 2.1.358: `duration_ms` reached the calling session in the result of
> an agent it waited for, and in the notification of one in the background. An agent resumed soon after its answer returned a time
> counted from its first launch, the pause included; after a long pause, only that of the new round.
