## ADDED Requirements

### Requirement: A decision that is expensive to undo and an operation on a system in use are questioned before they happen

The protocol in the references of `execute-backlog` SHALL list the moments `decision` and `operation`, each with who calls, what is
sent, when not to call, and one example of each side. The maintainer's rules file SHALL trigger both outside the backlog rite and SHALL
link to the protocol instead of repeating it.

A `decision` SHALL count when undoing it later is expensive: architecture, dependency, stored data, recurring cost, public contract or
what gets published. An `operation` SHALL count when it changes a system that someone is using: its version, its number of instances, a
rollback, its live configuration, or the migration or deletion of its images, volumes or data. Questions of fact, lookups, status and choices that are easy to undo
SHALL NOT cause a call.

Each proposal SHALL be one call, before the person decides or the operation runs; a second operation, or one whose steps changed after it was
questioned, SHALL be another proposal. What was inside a draft or a plan that was questioned SHALL NOT be questioned again, an operation only when its
four points were there. The merge that `execute-backlog` asks about SHALL NOT count, except when it deploys to a system in use and the result
was not questioned. The proposal of an operation SHALL state the
steps, who depends on the system, the way back and how to tell that it worked; a missing part SHALL be completed before the call. The proposal
of a decision SHALL state the recommendation, the options compared, the known limits and what undoing it costs. Both SHALL be sent as `under-way`. An
operation that the person ordered directly SHALL be questioned before it runs, and the open questions SHALL be shown; an order that already
accepts them SHALL NOT be asked again. With a question open that the order did not accept, or with steps other than the ordered ones, the operation
SHALL wait for the person's word; so SHALL one with a point that could not be completed, and one that cannot be undone and was not questioned for a reason
other than the person's. Otherwise the order stands and the operation runs. After it runs, the check that the proposal names SHALL be done and reported. With the system down, service SHALL be restored first and the questioning SHALL come after. The
questioning SHALL NOT replace the person's authorization.

#### Scenario: A recommendation shapes the project

- **WHEN** the person asks which database a project should use, without asking for depth
- **THEN** the recommendation is questioned before the person sees it, and carries the line with the moment `decision`

#### Scenario: An operation is still a proposal

- **WHEN** a service in use is about to change version
- **THEN** the proposal, with its way back and its check, is questioned before any command that changes the service runs
- **AND** the line carries the moment `operation`

#### Scenario: A direct order has a question open

- **WHEN** the person orders an operation and the questioning leaves open something that the order did not accept
- **THEN** the open question is shown and the operation waits for the person's word

#### Scenario: The system is down

- **WHEN** a service in use is down and an operation restores it
- **THEN** the service is restored first, with the authorization it needs, and the questioning comes after

#### Scenario: A simple question

- **WHEN** the person asks for a fact, a status or a choice that is easy to undo
- **THEN** the agent is not called and no line is written

## MODIFIED Requirements

### Requirement: The backlog rite has each delivery of some size questioned

The `backlog` and `execute-backlog` skills SHALL call the `devils-advocate` agent without being asked, once per moment:
`backlog` on the draft, before the preview; `execute-backlog` on the plan, before the approval, and on the result, after the
validations and before the acceptance sweep. `execute-backlog` SHALL call it at the check levels `area` and `full` and SHALL
NOT call it at `local`. `backlog` SHALL NOT call it when every item of the preview is estimated at the smallest size. An idea
split into several items SHALL be one call. Each moment SHALL be questioned once per run: work that the sweep sends back, or a delivery
adjusted after the person saw it, SHALL NOT cause another call. Several repositories SHALL be one call, by the highest level among them.

A standing rule of the person or of the project MAY add moments, work left out by size included, and SHALL win over the moments listed here.
It SHALL NOT win over the person turning the questioning off for the run.

The protocol SHALL be written once, in the references of `execute-backlog`, and `backlog` SHALL link to it. How to question
SHALL stay in the agent. Each call SHALL state model and effort by the tiers of `agent-delegation`, as `strong`.

The first message SHALL carry the request in the person's words, the delivery, the moment and the facts of its state: what
already ran, with its output, and what was not done yet, with the step that does it. For a result the request SHALL include the plan as
it was approved and the person's replies to it. The message SHALL NOT carry the
author's defence: why a choice is right, or the answer to an objection nobody made yet.

Every question and every gap the agent returns SHALL end as changed, answered or open. Changed SHALL mean that the delivery now has what
the question said would settle it; met only in part is open. Answered SHALL need evidence that a person can open, and SHALL be sent once to a
second round, by a new agent that receives the whole first answer, whose mark decides between answered and open. A question about a draft or a plan, or about what a result leaves to a later step, that only asks for a proof that cannot exist yet SHALL be answered by naming the check
that will prove it, or SHALL change the delivery by adding that check, and SHALL NOT go to the second round. The verdict of the agent
SHALL NOT decide an outcome by itself: a requested behaviour not shown in the result SHALL be treated as an unproven
criterion, whatever the verdict.

The preview, the plan and the final report SHALL carry one line of fixed form with the moment and how many questions there were,
changed something, were answered and are open, followed by the open ones, each with why it matters. With none open there SHALL be only the line. An open
question SHALL NOT stop the run by itself, the wait of an ordered operation aside, and SHALL NOT replace a rule that does: a finding that belongs to the item and an unproven criterion
keep their own gates.

The line SHALL carry the time of the call, both rounds added, only when the harness reports it, and SHALL leave it out otherwise: it
SHALL NOT be estimated. `execute-backlog` SHALL write its lines in the body of the primary pull request and in the issue comment. An open question written on GitHub SHALL
carry nothing that came only from the conversation or from a place its readers cannot open.

When the session does not offer the agent and the installed plugin has its file, a reader without write tools SHALL receive that file, whole, as
its role, with the same message, and the line SHALL say that a stand-in did the reading and how to load the agent again. No other agent SHALL take its place. When there is no
such file, the line SHALL say how to update the plugin and load it again.

The agent SHALL advise and never gate. When neither it nor a stand-in can be called, or the call fails, returns no verdict or sits above the
ceiling of the binding, or when the person asked not to use it in this run, the work SHALL go on and the line SHALL say that the delivery was
not questioned and why.

#### Scenario: A plan is questioned before the approval

- **WHEN** `execute-backlog` prepares a plan at level `area` or `full`
- **THEN** the agent receives the request and the plan before the person sees it
- **AND** the plan shown carries the line with the counts and the open questions

#### Scenario: A small change is not questioned

- **WHEN** the check level is `local`, or every item of the preview has the smallest size, and no standing rule asks for the call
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

- **WHEN** the harness does not offer the agent and the installed plugin has no file of it, or the call fails
- **THEN** the work goes on and the report says that the delivery was not questioned and why

#### Scenario: A finding that belongs is not parked as open

- **WHEN** a question about the result is right and solving it is one of the cases that ask the person
- **THEN** the run stops and asks, as for any finding, instead of listing the question as open

#### Scenario: The harness reports no time

- **WHEN** the answer of the agent comes back with no duration
- **THEN** the line carries the counts and no time

#### Scenario: The person turns it off

- **WHEN** the person asks for the run without the devil's advocate
- **THEN** no call is made in that run, and the line says that the person turned it off

#### Scenario: The open session does not offer the agent

- **WHEN** the installed plugin has the agent and the session was opened before it
- **THEN** a reader without write tools receives the file of the agent as its role, and the line says that a stand-in did the reading

#### Scenario: A project asks for small work to be questioned

- **WHEN** a rule of the project says that changes at level `local` are questioned too
- **THEN** the plan and the result of a `local` change are questioned
