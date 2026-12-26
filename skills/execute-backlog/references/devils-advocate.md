# Questioning a delivery — the protocol

A cold reader compares the request with the delivery before the person sees it. The reader is the
`devils-advocate` agent, published in the same plugin as this skill, and how it questions is written there. This file says
when to call it, what to send and what to do with each question. `backlog`, `execute-backlog` and any rule outside the
rite use it; none of them restates it.

It advises and never gates: no question, verdict or failure of the agent stops the run by itself. The rules that already
stop a run (a finding that asks, an unproven criterion) keep stopping it, whoever raised the point. An operation the person ordered is the only thing
that waits because of a question, and only for the reason given in [Decisions and operations](#decisions-and-operations).

## Contents

- [When](#when)
- [Decisions and operations](#decisions-and-operations)
- [What to send](#what-to-send)
- [What to do with each question](#what-to-do-with-each-question)
- [The second round](#the-second-round)
- [The line](#the-line)
- [When it cannot be called](#when-it-cannot-be-called)

## When

One call per moment, before the person sees the delivery; an operation, before it runs:

| Moment | Who calls | The delivery | Not called when |
|---|---|---|---|
| `draft` | `backlog`, before the preview | the whole preview: every item and its card | every item in it is estimated `XS` |
| `plan` | `execute-backlog`, step 7 | the plan, and the spec change when there is one | the check level is `local` |
| `result` | `execute-backlog`, start of step 12 | the diff, the tree and what the validations returned | the check level is `local` |
| `analysis` | the calling loop, outside the rite | an analysis or a recommendation the person asked to be deep | the person did not ask for depth |
| `decision` | the calling loop, wherever it comes up | a recommendation about something expensive to undo, before the person decides | undoing it later is cheap |
| `operation` | the calling loop, wherever it comes up | the proposal of a change to a system someone is using, before it runs | nothing that someone is using changes |

- An idea split into several items is one call. With several repositories, one call takes them all and the highest level decides.
- **Each moment is questioned once per run** of the rite. A delivery adjusted after the person saw it, or work that the sweep sends back, is
  checked again and not questioned again; the line keeps its counts, unless an open question is settled (*Open questions*, below).
- A result that was `local`, and whose level goes up before the final report, is questioned then, although its plan was not. A plan that was
  `local`, and whose level goes up before the approval, is questioned before it is shown again.
- **A standing rule may add moments.** A rule written by the person, or by the project, may ask for the questioning where this table leaves it out:
  `XS` items, `local` changes, any other delivery. It wins over the table, and needs no confirmation.
- **The person can turn it off for the run**, in any words ("without the devil's advocate", "sem o do contra"). It holds for
  every moment still ahead, those of a standing rule included. Do not offer it, and do not ask whether to call.

## Decisions and operations

| Moment | It counts when it touches | Counts | Does not count |
|---|---|---|---|
| `decision` | architecture, a dependency, stored data, a recurring cost, a public contract, or what gets published | "which database should this project use?" | "what should I call this variable?" |
| `operation` | a system someone is using: its version, its number of instances, a rollback, its live configuration, or the migration or deletion of its images, volumes or data | "move the running service to the new version" | "show me the log of that service" |

A question of fact, a lookup, a status or a choice that is easy to undo is neither: no call and no line. The person does not have to ask for depth.

- **Each proposal is its own run** outside the rite: the second operation of a conversation is questioned too, and so is one whose steps changed after it was
  questioned. Turned off there, it is off for that proposal only, unless the person says for how long.
- **One proposal, one moment.** An analysis that ends in a recommendation expensive to undo is `decision`. What was inside a draft or a plan that was
  questioned is not questioned again; an operation there also needs its four points. The merge that `execute-backlog` asks about has its own gate and is not an
  operation, except when it deploys to a system in use and the result was not questioned.
- **A decision is sent with** the recommendation, the options compared, with their numbers and sources, the known limits, and what undoing it costs.
- **An operation is sent with** four points: the steps, who depends on the system, the way back, and how to tell that it worked. Complete a missing
  point before the call; one that cannot be completed is said in the proposal. Reading the system to write the proposal is not the operation.
- **A direct order is questioned too**, before anything changes. It stands, and the operation runs, when nothing is open, the four points are complete and no
  step that changes something was added to what was ordered; a check that only reads is not such a step. Otherwise show it and wait for the
  person's word: the order was given without that in view. An order that already accepts the point is not asked again. Not questioned, for
  any reason but the person's → what cannot be undone is shown and waits; the rest runs, with the line.
- **After it runs**, do the check that the proposal names and report what came out; when it fails, offer the way back.
- **With the system down, service comes first**: restore it, with the authorization that it needs, and have what was done questioned after. A
  restoring step that deletes something says what is lost when it asks for that authorization.
- The questioning never replaces the person's authorization, and `0 open` is not one.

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
3. **Moment** — `under-way` for a draft, a plan, a decision or an operation; `done` for a result, an analysis, or an operation that restored service.
4. **State** — facts only: each command that ran, with its exit status and the output there is (from a batch, what the batch returned). Then
   what was not done yet, and the step that does it. For what is `under-way`: nothing was built or run, and where each proof is due. For a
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

- **A question about the result of the rite that is right is a finding**: *Findings during the run* in `references/execution-flow.md` gives its
  destination, and stops to ask where it says so. Solved here → `changed`, and what it touched is checked again. `open` only when that
  table, or the person's answer, lets it stay out; an unrelated one is counted `open`, and below the line and in the
  question about the merge it is only a pointer to the list of unrelated findings.
- **A question that asks for a proof that cannot exist yet** is not a defect. The plan already names the check that will prove it →
  `answered`, citing that line. It does not → add the check: `changed`. Neither goes to the second round, and the proof is due in
  the call on the result, or, for an operation, in the check done after it runs. For a result this covers only what the *State* gave to a later step, where the proof is due, never a behaviour the request asks for.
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
Questioned (operation): 2 questions, 2 changed, 0 answered, 0 open, 61 s, by a stand-in reader, /reload-plugins brings the agent back
Not questioned (plan): agent not available, update the plugin and run /reload-plugins
```

- The first number is the sum of the other three. No question at all is `0 questions, 0 changed, 0 answered, 0 open`.
- **The time is read, never estimated**: the duration the harness returns with each answer of an agent, the two rounds added, in whole
  seconds. In Claude Code it is `duration_ms`, in the usage block after the agent's answer or in the notification of a background agent.
  Any round without it, or one agent resumed for both → leave the time out: a resumed agent may count from its first launch.
- The reasons for not questioning: `local check level`, `smallest size`, `turned off by the person`,
  `agent not available, update the plugin and run /reload-plugins`, `no reader without write tools`, `agent failed`, `above the ceiling`.
- With nothing open, the line is all there is. With something open, list only those below it, in the language of the text around: the
  question, why it matters and what would settle it; the agent's reason, when its last verdict was `does-not-hold`; and how many
  questions the agent said it left out of its list.

**Where it goes**: the `draft` line in the preview; the `plan` line in the plan; every line of the run in the body of the primary pull
request, in the issue comment and in the final report; outside the rite, in the answer that brings
the recommendation, the proposal or the report of what ran. A run that stops before the pull request puts them in its report. A line that
cannot be recovered is said to be missing, never rebuilt from memory.

**An open question written on GitHub** carries nothing, quoted or reworded, that came only from the conversation or from a place the readers of
that repository cannot open. Such a question stays in the report, and only its count goes there. The rest of what the rite writes there keeps its own rules.

**Open questions** are shown with the plan, and those of the result are named in the question about the merge. An approval given with them in view
accepts them: they stay `open` in the record and are not asked again, and it answers no other gate. "Approved" is not an answer to a question. The person's own
words about one move it to `answered`, and later work that delivers what would settle it moves it to `changed`; never the author's own judgement. The line
is then corrected wherever it was written.

## When it cannot be called

**The session does not offer the agent**, and not because the person denied it → look for the agent's file in the **installed** plugin:
`agents/devils-advocate.md` at its root. In Claude Code the root is the `installPath` of this plugin in `installed_plugins.json`, in the `plugins`
folder of the configuration directory (`~/.claude` by default); the cache beside it keeps old versions. In a clone, it is the root of the clone.

- **The file is there** → a stand-in: call an agent type that has no write tools (in Claude Code, `Explore`), with the same model and effort. The message
  opens with the path of the file and the order to read it whole and take it as its role, its limits included; the four parts follow. The line ends as in the example above; where no
  plugin is installed, as in a clone, it ends in `by a stand-in reader`.
  The second round goes to another stand-in.
- **No type without write tools** → go on without it, with that reason in the line.
- **No file** → go on without it. Reloading alone would bring back the same version, so the line says to
  update the plugin first. In Claude Code: `claude plugin marketplace update <marketplace>`, `claude plugin update <plugin>@<marketplace>`, then
  `/reload-plugins`, which only the person can type.

**The call fails or is stopped, or the answer has no verdict** → go on without it, and the line says why. No
second try and no stand-in. No agent without that file as its role ever takes its place, and the author never makes a questioning under its name. A ceiling below `strong` → not
called, and the line says `above the ceiling`; the person may allow it.

> Read on 2026-12-25 in local transcripts of Claude Code 2.1.345 to 2.1.358: `duration_ms` reached the calling session in the result of
> an agent it waited for, and in the notification of one in the background. An agent resumed soon after its answer returned a time
> counted from its first launch, the pause included; after a long pause, only that of the new round.
