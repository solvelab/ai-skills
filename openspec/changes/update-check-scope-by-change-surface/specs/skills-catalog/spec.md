## MODIFIED Requirements

### Requirement: Backlog execution skill

The catalog SHALL provide an `execute-backlog` skill that takes an existing GitHub issue (number,
URL or search term), validates it is executable, presents an implementation plan for approval
before any code change, implements it on a dedicated branch following the target repo's
conventions, runs the repo's discoverable validations, opens pull request(s) linking the issue,
and updates the configured GitHub Project item — without ever merging, closing the issue directly,
or committing to the default branch.

The Project item SHALL advance one configured column per lifecycle event and SHALL NOT skip one: to
the ready column once the item is found executable, before the context re-analysis and the plan; to
the in-progress column once the plan is approved, before the branch is created and the first file is
edited; to the review column once the pull request is open. Each of the first two SHALL be a numbered
step of its own in the skill, and the sequence SHALL hold for every issue executed in a session,
including one created moments earlier in it. The skill SHALL ship a script that performs a
transition, refuses one that skips or goes back, names the column that is missing, reads the status
back after writing it, and applies the same transition to the configured mirror boards. A refusal
SHALL be distinguishable from a board that could not be read: the first stops the run, the second is
reported and never fails the execution.

Where a binding from tier to model exists — the `execution` key of the config, or the user's own
rules — the plan SHALL show every slice with its tier, model, effort and a one-line reason, which the
user may change at approval, and the implementation, test and validation steps SHALL dispatch each
slice to an agent with model and effort stated in the call. Without a binding, or in a harness whose
agents take no model, the work SHALL run in the calling loop. What goes into commits, the board, the
issue and the pull request SHALL be decided and worded by the calling loop, which SHALL read the diff
and confirm the validations before accepting a slice.

A comment posted on the issue SHALL follow the language the item is written in, not the language of the
conversation.

With a binding, the validations of the final tree, and the commands that commit, push, open the pull
request, move the card and comment on the issue, SHALL run as command batches by the criterion of
`agent-delegation`. After each batch the calling loop SHALL read the resulting state before it reports it.

An item for which dispatching costs more than doing SHALL be done in the calling loop, and the plan
SHALL say so, unless the calling loop's model is one no tier maps to, or the item is `strong` and that
model is not the one `strong` maps to. After the last slice the checks of the item's check level SHALL
run on the final tree. A failure the slice did not cause SHALL NOT count as a rejection. An item without an *Execution
profile* SHALL NOT block: the tiers are decided in the plan. The final report SHALL state, per slice,
the model used, the escalations and the tokens, or that the harness did not report them.

Every executed item SHALL carry a check level, chosen by what the change can reach and never by the number
of lines: `local` for an isolated change, `area` for behaviour changed inside one module, `full` for a
shared or sensitive piece. The skill SHALL list what is always `full`: a public contract, access and
permissions, money, stored data and migrations, concurrency, code shared by several modules,
dependencies, and build or pipeline settings. In doubt the higher level SHALL hold. Raising a level needs
no permission; lowering one SHALL need the person. The level SHALL be confirmed against the real diff
before the validations run.

The plan and the pull request SHALL state the level, its reason, the checks that run and the checks left
out, each by name and with its reason, and a check left out SHALL NOT be reported as passed. In `local` no
adversarial review agent SHALL be dispatched. In `full` every discovered validation SHALL run. Checks that
are fast and read the whole project SHALL run in every level, and so SHALL a check the project's own
process makes mandatory. Where a level's tests cannot be told apart, the complete suite SHALL run.

Every level SHALL include one complete run of the suite on the final version before merge: the pipeline of
the pull request when it runs the suite and its result was read, otherwise a local run. The report SHALL
say where it ran, and a pipeline result that was not read SHALL be reported as not read. After a fix, only
what the fix touched SHALL be checked again before that run, and a second adversarial review SHALL happen
only when the fix changed behaviour.

Before moving the card to the ready column, the skill SHALL read the native blockers of the issue. With an
open blocker it SHALL stop, name each one and ask, before any plan is presented. The transition script
SHALL list the open blockers when the target is the ready or the in-progress column. The list is a warning:
it SHALL NOT refuse the move or change the exit status, and blockers that could not be read SHALL be
reported as not read, never as absent.

#### Scenario: Plan approval gates implementation

- **WHEN** `/execute-backlog <n>` runs on a well-formed issue
- **THEN** the skill presents scope, affected files, test strategy and risks derived from the
  current codebase state
- **AND** no file is modified until the user approves the plan

#### Scenario: Incomplete item is not executed

- **WHEN** the referenced issue lacks scope or acceptance criteria, or contradicts the current
  codebase
- **THEN** the skill reports the gaps and asks whether to proceed anyway, refine the item first,
  or abort — it never fills missing scope by guessing

#### Scenario: Execution outcome is linked and tracked

- **WHEN** an approved plan is implemented and validations pass
- **THEN** a pull request referencing the issue (`Closes #n` on the primary repo) is opened from a
  dedicated branch
- **AND** the Project item moves to the configured review column
- **AND** the issue itself is not closed by the skill

#### Scenario: Workspace mode resolves affected repositories

- **WHEN** the issue contains an Affected repositories section and the skill runs in a workspace
- **THEN** work is orchestrated per affected repo (missing local clones offered via
  `gh repo clone`), with one PR per repo that changes

#### Scenario: The card passes through ready before the plan

- **WHEN** the completeness gate passes for an issue whose card is in the default column
- **THEN** the card is moved to the ready column and read back before the plan is presented
- **AND** it moves to the in-progress column after the plan is approved and before the branch exists

#### Scenario: A second issue in the same session follows the same sequence

- **WHEN** a session that already executed one issue starts another, with or without a new command
- **THEN** the second card passes through the ready and in-progress columns in that order

#### Scenario: The script refuses a skipped or backward transition

- **WHEN** the script is asked to move a card from the default column to in progress, or to a column
  behind the current one
- **THEN** it writes nothing, exits with the refusal status and names the current column and, for a
  skip, the column that comes next

#### Scenario: A board that cannot be read does not fail the execution

- **WHEN** the network, the configuration, the card or the status field is missing
- **THEN** the script writes nothing and exits with a status distinct from the refusal, naming what
  it could not read

#### Scenario: The plan shows who does what

- **WHEN** a binding exists and the plan is presented
- **THEN** every slice carries tier, model, effort and reason before the approval is asked

#### Scenario: No slice inherits the model by omission

- **WHEN** a slice is dispatched
- **THEN** the call states the model and the effort, whatever the agent definition declares

#### Scenario: A planning-only model does not implement

- **WHEN** the calling loop runs on a model that no tier maps to
- **THEN** every slice is dispatched, including the single slice of a small item

#### Scenario: A small strong item is not done by a weaker conversation

- **WHEN** a one-line authentication fix is executed with the conversation on the `standard` model
- **THEN** it is dispatched as a `strong` slice

#### Scenario: Pre-existing changes are never swept into a slice

- **WHEN** the work tree is not clean before the first dispatch
- **THEN** the run stops and asks, and no such change is committed, stashed or discarded

#### Scenario: Without a binding nothing changes

- **WHEN** neither the config nor the user's rules map tiers to models
- **THEN** the skill implements in the calling loop and the plan carries no model column

#### Scenario: The closing commands run as a batch

- **WHEN** a binding exists, the slices are accepted and the pull request text is written
- **THEN** push, pull request, card move and issue comment go to one `light` agent with model and effort stated
- **AND** the calling loop reads the pull request and the card before it reports them

#### Scenario: The comment follows the item

- **WHEN** an item written in English is executed in a conversation in Portuguese
- **THEN** every comment the skill posts on the issue is in English, and the report in the conversation stays in Portuguese

#### Scenario: A blocked item stops before the plan

- **WHEN** the issue has an open native blocker
- **THEN** the skill names the blocker and asks how to proceed, with the card still in its column
- **AND** no plan is presented until the user answers

#### Scenario: The script warns about an open blocker

- **WHEN** the script moves to the ready or the in-progress column a card whose issue has one open and one closed blocker
- **THEN** the card is moved, the open blocker is listed and the closed one is not

#### Scenario: Blockers that cannot be read do not stop the move

- **WHEN** the board answers and the query for the blockers fails
- **THEN** the card is moved with the same exit status, and the output says the blockers were not read

#### Scenario: A small isolated change gets a short check

- **WHEN** an approved item changes a piece that no shared or sensitive part uses
- **THEN** the plan states `local`, the tests that run and the checks left out with their reason
- **AND** no adversarial review agent is dispatched, and the checklist items applied are named

#### Scenario: A one-line change to a public contract is checked in full

- **WHEN** a change of a few lines alters a public contract
- **THEN** the plan states `full`, and every discovered validation and the complete adversarial review run

#### Scenario: The diff reached more than the plan

- **WHEN** the real diff touches something that is always `full`, or a failure or confirmed finding lands outside the area
- **THEN** the level is raised before the remaining checks run, without asking, and the report says so

#### Scenario: The complete run is never assumed

- **WHEN** the pull request pipeline does not run the suite
- **THEN** the complete suite runs locally, once, on the final version
- **AND** when the pipeline runs it and its result was not read, the report says that it was not read

### Requirement: The adversarial rite separates enumerating, generating and scoring

The catalog's adversarial-testing rite SHALL distinguish three activities rather than presenting one:
**enumerating** the scenarios an author can list, **generating** inputs from a stated invariant, and
**scoring** whether the resulting suite would notice the defect. Enumeration is the default and
always applies; each of the other two SHALL carry the condition under which it pays and a ceiling
naming the trigger that would raise it, so a small change is not made to carry a technique sized for
a large one.

The depth of enumeration SHALL follow the check level of the change, whose definition lives in
`execute-backlog`: in `local`, only the items that fit, applied in the conversation; in `area`, one review
limited to the diff and to the lines of attack that fit; in `full`, the whole checklist. The checklist
SHALL NOT be prescribed whole to any change, and the items applied and left out SHALL be named. The review
agent SHALL accept the level and the lines of attack from its caller, and SHALL report a change that
reaches beyond them.

A technique SHALL NOT be prescribed on a number taken from outside this catalog. Its yield SHALL be
measured against code in this repository before publication, with the conditions of the measurement
stated, and a measurement that came out unfavourable SHALL be published as measured rather than
replaced by a citation.

Every stack track SHALL answer both conditional layers rather than omitting them. Where the track's
ecosystem offers a usable tool, the track SHALL carry the probed command; where it offers none, the
track SHALL carry the probe that establishes the absence — the command and its output — and what the
rite does in its place. Silence in a track reads as "the layer does not exist here", which is a
claim, and an unprobed one.

A tool a track names without having run it SHALL be marked as unprobed at the point it is named. A
pointer stated as a prescription is the failure this requirement exists to prevent.

A track that records the **absence** of a tool SHALL also carry how the absence is re-established, so
a dated claim can be re-measured rather than trusted. A method a track publishes in place of a
missing tool SHALL be executable from the published text itself, and the check that executes it SHALL
read it from there rather than from a copy, so example and execution cannot drift apart while both
keep passing.

A check that cannot run SHALL report that it did not run. A script that exits successfully having
done nothing is a stronger false signal than no script at all.
#### Scenario: A generation technique is prescribed

- **WHEN** the rite prescribes generating inputs instead of listing them
- **THEN** it states the condition that makes the technique pay — a stateable invariant, not a
  category of code — and the ceiling at which enumeration remains sufficient
- **AND** it names what the technique yielded when it was measured here, including "no defects" when
  that is the measured result

#### Scenario: A scoring technique is prescribed

- **WHEN** the rite prescribes scoring an existing suite by breaking the code under it
- **THEN** the scope prescribed is the surface the change touched, not the repository
- **AND** the measurement that motivates the rule names the module, the suite, the tool version and
  the counts, so a reader can reproduce or refute it

#### Scenario: A prescribed technique carries the wrong command too

- **WHEN** the ecosystem's best-known tool for a prescribed technique fails or misleads under this
  catalog's conventions
- **THEN** the stack track names that command as the wrong one, with the failure it produces, beside
  the command that works

#### Scenario: A track whose ecosystem has no tool for a layer

- **WHEN** a stack track's ecosystem offers no usable tool for generating or for scoring
- **THEN** the track records the probe that establishes it — the command run and what it answered —
  and states what the rite does instead there
- **AND** the track does not leave the layer unmentioned, because silence claims the layer does not
  apply

#### Scenario: A tool named but not run

- **WHEN** a track points a reader at a tool this catalog has not executed
- **THEN** the tool is marked as unprobed where it is named, rather than presented as prescribed

#### Scenario: A declared absence carries its re-measurement

- **WHEN** a track records that its ecosystem offers no tool for a layer
- **THEN** the repository carries a command that re-runs the probes behind that record and fails
  naming whichever claim stopped holding

#### Scenario: A published method is executable from the text

- **WHEN** a track publishes a worked example as the method it prescribes in place of a missing tool
- **THEN** the check that exercises it reads the example out of the published track, not out of a
  copy
- **AND** the check proves the example witnesses the defect it claims to, by breaking the code under
  it and requiring the example to fail

#### Scenario: A check that cannot run says so

- **WHEN** the tooling a check needs is absent from the environment
- **THEN** the check reports a skip and a non-success result, never a pass

#### Scenario: The caller limits the review

- **WHEN** the review agent receives a diff, the level `area` and three lines of attack
- **THEN** it attacks along those three and reports the others as not examined, never as tried
- **AND** a piece that is always `full` found in the diff is reported first, so the caller raises the level
