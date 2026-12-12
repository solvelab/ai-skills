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

## ADDED Requirements

### Requirement: The board transition is enforced outside the model's discretion

The catalog SHALL ship a hook that fires before a shell command and denies the creation of a branch
named `backlog/<n>-<slug>` while the Project card of issue `<n>` sits before the ready column. The
hook SHALL read the card through the script the `execute-backlog` skill ships, so the column sequence
has one implementation. The denial SHALL name the issue it consulted, the current column, the exact
command that resolves it and the waiver.

The hook SHALL deny only on a card it read. When the network, the configuration, the card or the
script is missing, it SHALL let the command run, and SHALL say so when a lookup was attempted and
failed. It SHALL make no network call for a command that does not create such a branch, and SHALL
persist nothing. The waiver SHALL be `BOARD_RITE_MODE=inform`, for the session through the
environment or for one command as its prefix.

The hook and the script SHALL each carry a self-test that needs no network, run by the repository's
CI as a blocking step, and SHALL declare what they do not cover.

#### Scenario: The branch is denied while the card is before ready

- **WHEN** a command creates `backlog/<n>-<slug>` with `git switch -c`, `git checkout -b` or
  `git worktree add -b`, and the card of issue `<n>` is in the default column
- **THEN** the command is denied, and the reason carries the issue, the column and the command that
  moves the card to ready

#### Scenario: The branch is allowed from ready onwards

- **WHEN** the same command runs with the card in the ready column or any later one
- **THEN** the hook produces no output

#### Scenario: A lookup that fails never blocks

- **WHEN** the same command runs and the card cannot be read
- **THEN** the command is allowed and a message says the column was not verified

#### Scenario: Other commands cost nothing

- **WHEN** a command does not create a `backlog/<n>-<slug>` branch, including one that only mentions
  such a name or switches to an existing one
- **THEN** the hook exits without output and without a network call
