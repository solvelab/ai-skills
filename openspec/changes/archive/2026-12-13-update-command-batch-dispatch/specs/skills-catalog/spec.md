## MODIFIED Requirements

### Requirement: Delegation and the artifact boundary have a canonical home

The catalog SHALL contain one skill that governs two decisions the catalog makes repeatedly and has
never written down: which artifact a cross-cutting rule becomes, and when dispatching a subprocess
pays for itself.

The artifact boundary SHALL be stated as an ordered choice between the artifact kinds this
repository actually ships — a skill that enters the model's context before the task, a hook the
harness fires without the model noticing, a deterministic script the build runs, and an agent that
executes isolated work — and each kind SHALL be anchored to a real artifact of this repository
rather than described in the abstract.

Delegation SHALL be gated on three tests a piece of work must pass before it becomes an agent:
that it is heavy enough in reading for isolation to pay, that its context is separable from the
caller's, and that its output is a narrow contract the caller can check. The skill SHALL name the
anti-patterns it refuses: one agent per skill, an agent standing in for a deterministic validator,
and an agent granted write access to files the calling loop should write.

The skill SHALL state model and effort tiering as a criterion — task difficulty, the subagent's
separate context, and the effect on the calling loop's prompt cache — rather than as a list of
model names, so that the rule outlives the models it was written under. It SHALL require
least-privilege `tools` and a written output contract for every agent defined.

The skill SHALL name three tiers of difficulty — `light`, `standard` and `strong` — and the criterion
that puts a slice of work in each. Work that touches a trust boundary, authentication, money, data
migration, concurrency or a public contract, or that still needs a design decision, SHALL be
`strong`; in doubt between two tiers, the stronger one holds. A slice rejected twice SHALL move up
one tier carrying what was already tried, and a slice rejected at the ceiling SHALL stop the run.

Implementation SHALL be admitted as work an agent writes only when the slice has a written contract,
a validation the agent can execute, and a caller that reads the diff before accepting it. Commits
and every outward-facing write SHALL be decided and worded by the calling loop, which MAY hand their
execution to a command batch.

A command batch SHALL be defined as commands the calling loop already decided, run by a `light` agent
that writes no text of its own, stops at the first failure nobody foresaw, and returns the exit status
and the output that decides. The doctrine SHALL keep in the calling loop any work that one call with a
short output finishes, and SHALL keep out of every batch merges, deploys, migrations, destructive
commands and anything that waits for the user's approval. The calling loop SHALL read the resulting
state before it goes on.

The doctrine SHALL be about which artifact exists and what privilege it holds, and SHALL link to
`lean-code` for how much code a change leaves behind rather than restating that ladder.

#### Scenario: A deterministic check is not delegated to a model

- **WHEN** a rule can be decided by a script that reads the tree and exits non-zero
- **THEN** the doctrine routes it to a CI script, not to an agent
- **AND** an agent is admitted only for the judgement the script cannot make, and is advisory there

#### Scenario: A rule stated only in personal configuration is published

- **WHEN** a cross-cutting rule is stated only in a file the repository publishes as an example of
  personal configuration
- **THEN** the doctrine treats that as no canonical home at all, because a file that tells the
  reader not to adopt its defaults cannot be the contract a consumer installs
- **AND** the rule moves into the catalog and the personal file links to it

#### Scenario: The tiering rule survives a model rename

- **WHEN** the model names current at authoring time are superseded
- **THEN** the published rule still decides, because it is written on difficulty, separate context
  and prompt-cache effect rather than on the names
- **AND** a repository or a maintainer naming specific models does so as a local instance of the
  published criterion

#### Scenario: An agent is refused write access the caller should hold

- **WHEN** delegated work would produce a file — a test, a fix, a document
- **THEN** the doctrine has the agent return what to write and the calling loop write it, unless
  writing inside the agent is itself the isolated work being bought
- **AND** the agent's `tools` are declared at the minimum the contract needs, never omitted

#### Scenario: A trust boundary is never routed to a cheap tier

- **WHEN** a slice touches authentication, money, data migration, concurrency or a public contract
- **THEN** the doctrine classifies it as `strong`, however small its diff is

#### Scenario: Implementation is delegated only under a checkable contract

- **WHEN** a slice has no validation the agent can execute, or no written contract
- **THEN** the doctrine keeps the writing in the calling loop

#### Scenario: A twice-rejected slice moves up

- **WHEN** the calling loop rejects the same slice for the second time
- **THEN** the slice is dispatched one tier up with what was tried and why it failed
- **AND** at the ceiling the run stops and reports instead of trying again

#### Scenario: Decided commands leave the calling loop

- **WHEN** several commands are already decided and need more than one call, or return a long output
- **THEN** they run as one batch on the `light` tier, with every text written by the calling loop

#### Scenario: A single call is not dispatched

- **WHEN** one call with a short output finishes the work
- **THEN** the calling loop makes the call, because the dispatch costs more

#### Scenario: A batch never repairs

- **WHEN** a command in a batch fails in a way its contract did not foresee
- **THEN** the agent stops and returns the failure, and the calling loop decides

#### Scenario: A merge is never in a batch

- **WHEN** the next command is a merge, a deploy, a migration or destroys work
- **THEN** it stays in the calling loop, under the approval it already needs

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

With a binding, the validations of the final tree, and the commands that commit, push, open the pull
request, move the card and comment on the issue, SHALL run as command batches by the criterion of
`agent-delegation`. After each batch the calling loop SHALL read the resulting state before it reports it.

An item for which dispatching costs more than doing SHALL be done in the calling loop, and the plan
SHALL say so, unless the calling loop's model is one no tier maps to, or the item is `strong` and that
model is not the one `strong` maps to. After the last slice the whole validation set SHALL
run on the final tree. A failure the slice did not cause SHALL NOT count as a rejection. An item without an *Execution
profile* SHALL NOT block: the tiers are decided in the plan. The final report SHALL state, per slice,
the model used, the escalations and the tokens, or that the harness did not report them.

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
