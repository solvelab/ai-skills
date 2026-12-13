## MODIFIED Requirements

### Requirement: Backlog item creation skill

The catalog SHALL provide a `backlog` skill that turns a natural-language idea into a structured
GitHub issue added to a configured GitHub Project v2 with fields filled, using only per-target
config files (repo `.github/backlog.yml` or workspace-root `backlog.yml`) and the user's own `gh`
CLI authentication. The skill SHALL contain no user-, org- or project-specific data.

An item that produces code SHALL carry an *Execution profile* section naming, per slice, the tier
and the reason, by the criterion of `agent-delegation`, without naming models. The skill's config
reference SHALL define an optional `execution` key that maps each tier to a model and an effort and
sets a ceiling tier, and a config without the key SHALL keep working.

The language of the item, title, headings and body alike, SHALL come from the first source that
answers: the user's rules, what the repository declares in its own rules file or in `.code-locale`,
the language of its README. When none answers the skill SHALL ask. The language of the conversation
SHALL NOT be a source. The preview SHALL name the language and the source that decided it. When the
conversation is in another language, the preview SHALL open with a summary in the conversation's
language that carries everything the approval covers: title, goal, scope, what stays out, acceptance
criteria, field values and the spec verdict, with the full body beside it.

Before creating the issue the skill SHALL run the prose detector of `code-locale` on the body and
rewrite every fragment it reports, advisory ones included, because in Markdown the detector never
fails the run. It SHALL read the title, the headings and the tables itself, which the detector does
not measure. A run that measured no fragment SHALL be read as not measured, never as clean. A language
the detector does not know, a detector that is not installed, or a run that measured nothing SHALL be
reported in the preview and SHALL NOT block the creation.

The item SHALL be created with its whole card. The preview SHALL show the issue type, the parent item,
the blockers, the labels and the field values. The type SHALL be one the organization of the repository
returns as enabled. An account without issue types, or a `gh` client without the options, SHALL produce a
warning in the preview and SHALL NOT fail the creation.

A dependency on another issue that prevents the work from starting SHALL be a native *blocked by* link.
A related issue and one already delivered SHALL NOT be linked as blockers. The *Dependencies* section
SHALL keep only what is not an issue. An idea split into three or more issues SHALL get a parent issue
with the parts as sub-issues, and an idea split into two SHALL only use the dependency link.

After creating, the skill SHALL read the card back and list what was left empty, each with the command
that fills it.

The body SHALL open with a summary of up to three lines, with no file path and no acronym, followed by
what the person decides on: problem, goal, scope, what stays out and acceptance criteria. Technical
material SHALL come after it in collapsible blocks, and acceptance criteria SHALL NOT be inside one.
Each section SHALL have one name per language, taken from a table in the template.

#### Scenario: Repo mode creation

- **WHEN** `/backlog <idea>` runs inside a git repository containing `.github/backlog.yml`
- **THEN** the skill drafts a structured issue enriched with real repository context, shows a
  preview, and only after approval creates the issue in that repository and adds it to the
  configured Project with mapped fields set

#### Scenario: Workspace mode creation

- **WHEN** `/backlog <idea>` runs in a directory that is not a git repository but contains multiple
  repositories of one org, with `backlog.yml` at its root
- **THEN** the skill analyzes which repositories the idea affects, includes an Affected
  repositories section, and creates the issue in the primary affected repository (or the
  `issues_repo` override), adding it to the org's configured Project

#### Scenario: Missing Project scopes abort cleanly

- **WHEN** the authenticated `gh` token lacks the `project` scope
- **THEN** the skill stops before any write, printing the exact
  `gh auth refresh -s project,read:project` remediation

#### Scenario: First run without config launches the wizard

- **WHEN** `/backlog <idea>` runs where no config file exists
- **THEN** the skill discovers the owner from git remotes, lists that owner's Projects, maps fields
  by name after the user picks one, and writes the config file before proceeding

#### Scenario: The item records how hard each slice is

- **WHEN** the drafted item produces code
- **THEN** the preview shows an *Execution profile* with a tier and a one-line reason per slice
- **AND** no model name appears in it

#### Scenario: The chat and the item are in different languages

- **WHEN** the idea is given in Portuguese and the user's rules say that issues are in English
- **THEN** the title, the headings and the body of the item are in English
- **AND** the preview opens with a summary in Portuguese and names the language and the rule that decided it

#### Scenario: A repository that works in another language keeps it

- **WHEN** no rule of the user fixes the language of issues and the README of the repository is in Portuguese
- **THEN** the item is created in Portuguese, whatever the language of the conversation

#### Scenario: A fragment in the wrong language is fixed before the creation

- **WHEN** the detector exits zero and reports an advisory fragment in the drafted body
- **THEN** the fragment is rewritten and the detector runs again before the issue is created

#### Scenario: The detector cannot measure the language

- **WHEN** the language of the item is one the detector does not accept, or the detector is not installed
- **THEN** the preview says that the language was not measured, and the creation goes on after the approval

#### Scenario: A run that measured nothing is not a clean run

- **WHEN** the detector reports zero findings, no advisory and zero measured fragments for the drafted body
- **THEN** the preview says that the language was not measured, instead of saying that nothing was found

#### Scenario: The card is complete when the item is created

- **WHEN** the approved item is created in an organization that has issue types
- **THEN** the issue carries the approved type, and the skill reads it back from GitHub
- **AND** every field left empty is reported with the command that fills it

#### Scenario: A blocking issue becomes a native link

- **WHEN** the work of the item cannot start before another open issue is done
- **THEN** the issue is created with a native *blocked by* link to it
- **AND** the body does not repeat it in the *Dependencies* section

#### Scenario: An idea split into three gets a parent

- **WHEN** an idea becomes three or more issues
- **THEN** a parent issue is created first and each part is its sub-issue
- **AND** each issue has exactly one card on the board

#### Scenario: An account without issue types

- **WHEN** the owner of the repository returns no issue types
- **THEN** the preview warns that the type is left out, and the item is created with its labels only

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
model is not the one `strong` maps to. After the last slice the whole validation set SHALL
run on the final tree. A failure the slice did not cause SHALL NOT count as a rejection. An item without an *Execution
profile* SHALL NOT block: the tiers are decided in the plan. The final report SHALL state, per slice,
the model used, the escalations and the tokens, or that the harness did not report them.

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
