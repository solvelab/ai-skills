## ADDED Requirements

### Requirement: The backlog rite has each delivery of some size questioned

The `backlog` and `execute-backlog` skills SHALL call the `devils-advocate` agent without being asked, once per moment:
`backlog` on the draft, before the preview; `execute-backlog` on the plan, before the approval, and on the result, after the
validations and before the acceptance sweep. `execute-backlog` SHALL call it at the check levels `area` and `full` and SHALL
NOT call it at `local`. `backlog` SHALL NOT call it when every item of the preview is estimated at the smallest size. An idea
split into several items SHALL be one call.

The protocol SHALL be written once, in the references of `execute-backlog`, and `backlog` SHALL link to it. How to question
SHALL stay in the agent. Each call SHALL state model and effort by the tiers of `agent-delegation`.

The first message SHALL carry the request in the person's words, the delivery, the moment and the facts of its state: what
already ran, with its output, and, for a draft or a plan, that nothing ran yet and where each proof is due. It SHALL NOT carry the
author's defence: why a choice is right, or the answer to an objection nobody made yet.

Every question and every gap the agent returns SHALL end as changed, answered or open. Answered SHALL need evidence that a
person can open, and SHALL be sent once to the second round of the agent, whose mark decides between answered and
open. A question about a draft or a plan that only asks for a proof that cannot exist yet SHALL be answered by naming the check
that will prove it, or SHALL change the delivery by adding that check, and SHALL NOT go to the second round. The verdict of the agent
SHALL NOT decide an outcome by itself: a requested behaviour not shown in the result SHALL be treated as an unproven
criterion, whatever the verdict.

The preview, the plan and the final report SHALL carry one line of fixed form with the moment and how many questions there were,
changed something, were answered and are open, followed by the open ones, each with why it matters. With none open there SHALL be only the line. An open
question SHALL NOT stop the run.

The line SHALL carry the time of the call, both rounds added, only when the harness reports it, and SHALL leave it out otherwise: it
SHALL NOT be estimated. `execute-backlog` SHALL write its lines in the pull request body and in the issue comment.

The agent SHALL advise and never gate. When it is not available, fails or returns something outside its contract, or when the
person asked not to use it in this run, the work SHALL go on, with no substitute, and the line SHALL say that the delivery was not
questioned and why.

#### Scenario: A plan is questioned before the approval

- **WHEN** `execute-backlog` prepares a plan at level `area` or `full`
- **THEN** the agent receives the request and the plan before the person sees it
- **AND** the plan shown carries the line with the counts and the open questions

#### Scenario: A small change is not questioned

- **WHEN** the check level is `local`, or every item of the preview has the smallest size
- **THEN** the agent is not called, and the line says why

#### Scenario: The level goes up during the run

- **WHEN** the real diff raises a `local` item to `area` before the result is reported
- **THEN** the result is questioned, although the plan was not

#### Scenario: A plan is asked for a proof that cannot exist yet

- **WHEN** a question about a plan asks where a behaviour was seen to happen, and nothing was built yet
- **THEN** the plan names the check that will prove it, and the question is counted as answered or changed
- **AND** the call on the result is where that proof has to exist

#### Scenario: The author answers instead of changing

- **WHEN** the author answers a question with evidence and changes nothing
- **THEN** the second round of the agent decides whether it is settled, and one that is not settled is shown as open

#### Scenario: The agent is not installed

- **WHEN** the harness does not offer the agent, or the call fails
- **THEN** the work goes on and the report says that the delivery was not questioned and why

#### Scenario: The harness reports no time

- **WHEN** the answer of the agent comes back with no duration
- **THEN** the line carries the counts and no time

#### Scenario: The person turns it off

- **WHEN** the person asks for the run without the devil's advocate
- **THEN** no call is made in that run, and the line says that the person turned it off
