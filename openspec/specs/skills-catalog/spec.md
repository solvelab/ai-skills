# skills-catalog Specification

## Purpose

The composition of the published catalog and its discovery contract: which skills exist, which are
superseded or removed, and the guarantee that `npx skills add <repo> --list` finds every skill at
the expected count with no orphans or renamed leftovers. Changes that add, remove, or supersede
skills are validated against this spec by the skills-rite Validation & Closure gate.
## Requirements
### Requirement: Catalog composition after the quality review

The catalog SHALL be exactly the set of `skills/<name>/SKILL.md` files. A skill present only in a
generated tree (`claude/`, `codex/`, `cursor/`, `copilot/`, `plugins/`) is not a catalog skill: it
escapes `generate.sh`, the CI frontmatter check, the content validator and the README index, while
still installing for users. CI SHALL reject that state.

A skill's topics MAY live in `skills/<name>/references/*.md`, reached from an index in its `SKILL.md`.
A reference file is part of its skill, never a catalog entry of its own, and never carries frontmatter.

The composition is not a frozen count. It changes by proposal, and the README index is the
human-readable view of it.

The repository publishes a second class of artifact — an agent, under `agents/` — and an agent is
never a catalog skill. Discovery over the catalog SHALL keep finding exactly the set of
`skills/<name>/SKILL.md` files, and a published total of the form `all N` SHALL keep counting
skills, so that adding or removing an agent never moves a number that describes skills.

#### Scenario: npx discovery lists the full catalog

- **WHEN** `npx skills add <repo> --list` runs against the repository root
- **THEN** every `skills/<name>/SKILL.md` is discovered
- **AND** the set matches the README skill index
- **AND** no `references/*.md` file appears as a skill

#### Scenario: A skill in a generated tree without a source is rejected

- **WHEN** a directory exists under `claude/skills/` or `codex/skills/` with no matching
  `skills/<name>/SKILL.md`
- **THEN** `scripts/validate-skills.py` reports it as an orphan wrapper and CI fails

#### Scenario: Adding a skill goes through the canonical tree

- **WHEN** a new skill is added
- **THEN** it is written to `skills/<name>/SKILL.md`, its wrappers are produced by `./generate.sh`,
  and it gains a README row — never hand-written into a generated tree

#### Scenario: An agent is not counted as a catalog skill

- **WHEN** the repository publishes agents alongside skills
- **THEN** catalog discovery still finds exactly the `skills/<name>/SKILL.md` set and the published
  `all N` total is unchanged by the presence of agents
- **AND** the agents are published under their own capability, with their own member list

### Requirement: Generic doctrine is reusable outside FiveM

Dependency-resilience doctrine SHALL live in `backend-resilience` (stack-agnostic principles with Python
examples) and adversarial-testing methodology SHALL live in `bug-hunter`'s stack-agnostic SKILL.md, so
non-FiveM projects can adopt them without pulling FiveM content.

#### Scenario: Python project adopts resilience patterns

- **WHEN** an agent working on a Python REST project needs fallback/negative-cache/retry guidance
- **THEN** `backend-resilience` provides the complete doctrine with no FiveM/Lua prerequisites
- **AND** `fivem-fallback` contains only the FiveM/Lua adaptation and links to `backend-resilience`

#### Scenario: Adversarial testing on a non-DriveZone stack

- **WHEN** an agent runs the bug-hunter rite on a project that is neither pytest nor FiveM
- **THEN** the SKILL.md mindset, universal checklist and output contract apply as-is
- **AND** stack specifics are opt-in reference files (`references/track-python-pytest.md`,
  `references/track-fivem-lua.md`)

### Requirement: r3f asset loading is a single skill

Model loading, texture loading/configuration and Suspense/caching patterns SHALL be covered by one
skill, `r3f-assets`.

#### Scenario: Texture task routes unambiguously

- **WHEN** a task involves loading textures or GLTF models in React Three Fiber
- **THEN** exactly one skill description (`r3f-assets`) claims that territory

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
SHALL keep only what is not an issue. A new idea split into three or more issues SHALL get a parent issue
with the parts as sub-issues, and a new idea split into two SHALL only use the dependency link. An issue that
already exists and is split SHALL be the parent of its parts, even of two. It SHALL NOT be created again and
its text SHALL NOT be changed by the split.

Before drafting, the skill SHALL list the results the idea asks for, each in a sentence a person could check,
and decide how many items the idea becomes. One item SHALL be one result that fits in one pull request per
affected repository and can be merged and checked without waiting for a later part. The idea SHALL be split when
two results are useful separately, when one part must be ready or decided before another can start, or when the
whole would be estimated L or XL. It SHALL NOT be split by layer or by kind of work: tests, docs, the spec change
and the two ends of one feature stay in the item they serve. A part nobody could check on its own SHALL be joined
to its neighbour, and more than six parts SHALL be reviewed for regrouping before the preview. A division the
person asked for SHALL be kept, and the preview SHALL say where it goes against these criteria.

Every preview SHALL say how many items the idea became and why, in one line when it is a single one, and an item
estimated L or XL that stays whole SHALL carry the reason. The preview of a split SHALL open with the sequence, in
the language of the conversation: order, title, what each item delivers, what it waits for, its size and what can
run in parallel. The order SHALL come from real dependency first, then from value and risk. An order without
dependency SHALL be expressed by priority, never by a blocker link. The person MAY merge, split, reorder or drop
parts, and the preview SHALL be shown again.

After creating, the skill SHALL read the card back and list what was left empty, each with the command
that fills it.

The skill SHALL check the configured board against the board standard before drafting, and the preview SHALL carry
one line when the board deviates, with the count of each level and the command that shows the report. A board that
could not be checked SHALL be said to be not checked, never in the standard. The check SHALL NOT stop the run, and a
configuration with `board_standard: off` SHALL produce no line.

When the check counts stalled cards or closed issues outside Done, the preview SHALL carry one line with the two counts
and the command of the full list, whether or not the board is in the standard. With both at zero it SHALL say nothing.
Cards that the check could not read SHALL be said to be not checked, with the reason.

The setup wizard SHALL show the state of the board in one line and SHALL NOT offer the correction. When the board is out
of the standard, the offer SHALL come only after the item exists.

A proposed value that is not among the options GitHub returns SHALL leave its field empty, and the preview SHALL name the
field, the value and the options that exist. It SHALL NOT stop the run before the preview.

The skill SHALL edit an issue that existed before the run only when the person names that issue as the one to change, and
only after the person approves a preview made for it. The preview SHALL carry the address of the issue and show what changes in the text and what stays. An
issue the person only mentions, a candidate of the duplicate search the person did not choose, and every other issue
SHALL NOT be edited. The language of the issue, its checked boxes with their text and its comments SHALL stay as they are. The skill SHALL
read the issue again right before writing, and a text that changed after the preview SHALL cause a new preview. The card
SHALL NOT change column. An issue that is split SHALL keep its text, as above.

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

#### Scenario: An existing issue split into two is the parent

- **WHEN** the person asks to split an issue that already exists and it becomes two parts
- **THEN** the preview shows that issue as the parent of both, and only the parts are created
- **AND** the text of that issue stays as it was

#### Scenario: A new idea that becomes two items has no parent

- **WHEN** an idea with no issue of its own becomes two items
- **THEN** neither has a parent, and one is linked as blocked by the other only when it waits for it

#### Scenario: An account without issue types

- **WHEN** the owner of the repository returns no issue types
- **THEN** the preview warns that the type is left out, and the item is created with its labels only

#### Scenario: A large idea is split without being asked

- **WHEN** the idea asks for several results that are useful separately, and the person did not ask for a division
- **THEN** the preview opens with the sequence of items, each with what it delivers, what it waits for and its size
- **AND** no issue is created before the approval

#### Scenario: A small idea stays whole

- **WHEN** one result needs code, tests, docs and a spec change
- **THEN** the preview has one item and one line saying why it was not split

#### Scenario: A large item that stays whole says why

- **WHEN** an item is estimated L or XL and is not split
- **THEN** the preview carries the reason

#### Scenario: Parts that do not depend on each other

- **WHEN** two parts of a split can run at the same time
- **THEN** the sequence shows them as parallel, with no blocker link between them
- **AND** a preferred order is expressed by their priority

#### Scenario: The board is out of the standard

- **WHEN** the check reports deviations on the configured board
- **THEN** the preview has one line with how many are broken and how many are different
- **AND** the issue is still created after the approval

#### Scenario: The project turned the board check off

- **WHEN** the configuration has `board_standard: off`
- **THEN** the preview says nothing about the board standard

#### Scenario: The board has stalled cards

- **WHEN** the check counts five stalled cards and no closed issue outside Done, on a board that is in the standard
- **THEN** the preview has one line with both counts and the command that shows the list
- **AND** no card is moved, closed or commented on

#### Scenario: No card to report

- **WHEN** the check counts no stalled card and no closed issue outside Done
- **THEN** the preview says nothing about the cards

#### Scenario: The wizard finds a board out of the standard

- **WHEN** the first run writes the configuration and the check reports deviations
- **THEN** the wizard shows one line with the state of the board, and the run goes on to the item
- **AND** the correction is offered only in the report, after the item was created

#### Scenario: A proposed option does not exist

- **WHEN** the proposed Priority is not among the options of the field
- **THEN** the preview is shown with Priority empty, naming the proposed value and the options that exist
- **AND** no question is asked before the preview

#### Scenario: A named issue is refined

- **WHEN** the person asks to refine issue 7, which has no acceptance criteria
- **THEN** the preview shows the change to the text of issue 7, and nothing is written before the approval
- **AND** after the approval only issue 7 is edited, with its card in the same column

#### Scenario: The issue changed after the preview

- **WHEN** somebody edits the issue between the preview and the approval
- **THEN** nothing is written, and a new preview is made from the current text

#### Scenario: A mentioned issue is not edited

- **WHEN** the idea says "like issue 12" and the duplicate search also finds issue 12
- **THEN** issue 12 is not edited, unless the person chooses it as the one to change

### Requirement: Backlog execution skill

The catalog SHALL provide an `execute-backlog` skill that takes an existing GitHub issue (number,
URL or search term), validates it is executable, presents an implementation plan for approval
before any code change, implements it on a dedicated branch following the target repo's
conventions, runs the repo's discoverable validations, opens pull request(s) linking the issue,
and updates the configured GitHub Project item — without ever merging without the person's yes in
this session, closing the issue directly, or committing to the default branch.

The Project item SHALL advance one configured column per lifecycle event and SHALL NOT skip one: to
the ready column once the item is found executable, before the context re-analysis and the plan; to
the in-progress column once the plan is approved, before the branch is created and the first file is
edited; to the review column once the pull request is open; to the done column only once the issue is
closed, in the closing check after the merge. Each of the first two SHALL be a numbered
step of its own in the skill, and the sequence SHALL hold for every issue executed in a session,
including one created moments earlier in it. The skill SHALL ship a script that performs a
transition, refuses one that skips or goes back, names the column that is missing, reads the status
back after writing it, and applies the same transition to the configured mirror boards. A refusal
SHALL be distinguishable from a board that could not be read: the first stops the run, the second is
reported and never fails the execution.

The move to the review column SHALL happen only after the pull request exists, and the column SHALL be
read again once the board's own workflows had time to act. A card a workflow pulled back SHALL be moved
once more and the pull back reported; a second pull back SHALL be reported and left, because changing the
board's workflows is the person's decision.

Where a binding from tier to model exists — the `execution` key of the config, or the user's own
rules — the plan SHALL show every slice with its tier, model, effort and a one-line reason, which the
user may change at approval, and the implementation, test and validation steps SHALL dispatch each
slice to an agent with model and effort stated in the call. Without a binding, or in a harness whose
agents take no model, the work SHALL run in the calling loop. What goes into commits, the board, the
issue and the pull request SHALL be decided and worded by the calling loop, which SHALL read the diff
and confirm the validations before accepting a slice.

A comment posted on the issue SHALL follow the language the item is written in, not the language of the
conversation.

When the item is confirmed as executable, in the step that moves the card to the ready column, the calling loop SHALL name the session
`<folder>-issue-<number>`: `<folder>` is the folder where the session was opened, as the app reports it and as it is on disk, never the
repository nor a worktree, and `<number>` is the number of the issue being executed, the part's own on a split set. The loop SHALL read the
session first and SHALL rename it, with one call, only when the session record marks the title as generated by the app or the title already
follows the pattern in any letter case. Any other name, and a mark that is absent or unreadable, SHALL count as a name the person wrote: it
stays, no call is made, and the run says in one line that it was kept. A name already equal to the wanted one SHALL cause no call. The skill
SHALL describe what the session tools do and how to find them, never rely on their names, SHALL make no retry and ask no question of its own,
and SHALL never leave the rename to an agent. When the tool is absent, fails or the app asks the person and they refuse, the run SHALL give
`/rename <name>` in one line and go on.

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
out, each by name and with its reason, and a check left out SHALL NOT be reported as passed. The
adversarial checklist items applied SHALL be named by their title: the bold lead of the item in the
`bug-hunter` checklist, written whole, never a shortened form or a case that was checked. In `local` no
adversarial review agent SHALL be dispatched. In `full` every discovered validation SHALL run. Checks that
are fast and read the whole project SHALL run in every level, and so SHALL a check the project's own
process makes mandatory. Where a level's tests cannot be told apart, the complete suite SHALL run.

Every level SHALL include one complete run of the suite on the final version before merge: the pipeline of
the pull request when it runs the suite and its result was read, otherwise a local run. The report SHALL
say where it ran, and a pipeline result that was not read SHALL be reported as not read. After a fix, only
what the fix touched SHALL be checked again before that run, and a second adversarial review SHALL happen
only when the fix changed behaviour.

The completeness gate SHALL ask everything it found in one message: the gaps, the open blockers and the assignee. Each
one SHALL be a question of its own with its own answers. An answer SHALL name a choice of its question: silence,
a general agreement and an answer to another question SHALL NOT answer one, not even the last one open. The card SHALL stay in its column until every one is answered; a question left without an answer SHALL be asked again, alone.
An answer that stops the run SHALL stop it whatever the others say. Refining the item first SHALL mean running the
`backlog` skill on that issue, by its address, and starting the execution again from the text it leaves.

A domain term that the Glossary does not list SHALL stop the run and ask, always. An inline reason in the code SHALL NOT
replace that question, and SHALL be written only after the answer entered the Glossary of the plan.

A checked box that the run disproved and cannot solve, and a criterion whose text changed during the run, SHALL enter the question of the
gate before the pull request, each as an entry of its own with its own answer, instead of a stop of their own. The box
SHALL stay as the person left it until the answer, and no mapping between the old and the new text SHALL be guessed. One
answer to open the pull request SHALL cover every other gap of that question. A disproved box that the run solved SHALL be
named in the report.

Before moving the card to the ready column, the skill SHALL read, through one call to its script, the
native blockers of the issue, the count of open blockers in its dependency summary, the parent, the number
of parts, the assignees and the login of the account the session runs as, and SHALL quote the answer before
the completeness gate decides. The call SHALL return facts only, and a reading that failed SHALL be null and
named in a list of unread keys, never an empty list or zero. With an open blocker it SHALL stop, name each one and ask,
before any plan is presented. An open blocker that the summary counts and the list does not show SHALL be
reported as not read, and SHALL stop the run with the same question. The transition script SHALL list the open
blockers when the target is the ready or the in-progress column, and SHALL say that they were not fully read
when the summary counts more open blockers than the list shows. The list is a warning: it SHALL NOT refuse the
move or change the exit status, and blockers that could not be read SHALL be reported as not read, never as
absent. A closed blocker SHALL NOT be reported, visible or not.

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
- **AND** "refine first" names the issue to the `backlog` skill, which can edit it after its own preview is approved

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

#### Scenario: The script refuses Done for an open issue

- **WHEN** the script is asked to move to the done column the card of an issue that is still open
- **THEN** it writes nothing, exits with the refusal status and says that the issue is open

#### Scenario: A board workflow pulls the card back after the pull request

- **WHEN** the card was moved to the review column and, seconds later, a workflow of the board moves it back to in progress
- **THEN** the second reading finds it, the card is moved to the review column once more, and the report names the workflow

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

#### Scenario: An open blocker the account cannot see stops the run

- **WHEN** the list of blockers is empty or shows only closed ones, and the dependency summary counts one open blocker
- **THEN** the skill says that one open blocker was not read and asks how to proceed, with the card still in its column

#### Scenario: The script warns about a blocker the account cannot see

- **WHEN** the script moves to the ready or the in-progress column a card whose issue has one open blocker that is not visible
- **THEN** the card is moved with the same exit status, and the output says the blockers were not fully read

#### Scenario: A hidden closed blocker is not reported

- **WHEN** every blocker of the issue is closed and one of them is not visible
- **THEN** neither the skill nor the script reports a blocker

#### Scenario: Blockers that cannot be read do not stop the move

- **WHEN** the board answers and the query for the blockers fails
- **THEN** the card is moved with the same exit status, and the output says the blockers were not read

#### Scenario: A small isolated change gets a short check

- **WHEN** an approved item changes a piece that no shared or sensitive part uses
- **THEN** the plan states `local`, the tests that run and the checks left out with their reason
- **AND** no adversarial review agent is dispatched, and the checklist items applied are named by their title in the `bug-hunter` checklist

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

#### Scenario: A generated session name becomes the folder and the issue

- **WHEN** the card of issue 361 moves to ready in a session opened in the folder `ai-skills` whose record marks the title as generated
- **THEN** the session is named `ai-skills-issue-361` with one call and no question, using the folder of the session even when it holds several repositories

#### Scenario: A second issue in the same session changes the number

- **WHEN** the same session goes on to issue 362, or to the part 365 of a split parent, and its title is `AI-Skills-Issue-361`
- **THEN** the name follows that number, because the title follows the pattern in any letter case

#### Scenario: A name the person wrote is kept without a call

- **WHEN** the title is outside the pattern and carries no generated mark
- **THEN** no call is made and the run says in one line that the name was kept

#### Scenario: The rename never stops the run

- **WHEN** the session tool is absent, fails, or the app asks the person and they refuse
- **THEN** the run prints `/rename <name>` in one line, makes no second call and goes on

#### Scenario: The item's links are read by one script call

- **WHEN** a run starts on an issue, before its card leaves the default column
- **THEN** the script answers the open blockers, the hidden blockers, the parent, the parts, the assignees and the session's login in one JSON object
- **AND** a query that failed appears as null and in the list of unread keys, never as an empty list

#### Scenario: A gap, a blocker and an assignee arrive together

- **WHEN** the issue has no acceptance criteria, one open blocker and another login as assignee
- **THEN** one message carries the three questions, each with its own answers, and the card stays in its column
- **AND** when the person answers only two, the third is asked again and the card still does not move

#### Scenario: A term outside the Glossary stops the run

- **WHEN** the implementation needs a domain term that the approved Glossary does not list
- **THEN** the run stops and asks, also when the code could carry an inline reason

#### Scenario: A disproved box and a gap are one question

- **WHEN** the sweep meets a criterion that needs a person and a box somebody checked that the run disproved
- **THEN** one question lists both, each with its reason and its own answer
- **AND** the checked box is not changed before the answer, and no pull request is opened before it

### Requirement: Observability has a canonical home

The catalog SHALL contain one skill that defines how a backend service is observed — request
correlation, metrics and their labels, and the reporting of degraded operation. Skills that
*prescribe* an observable action (incrementing a counter, emitting a correlated log line) SHALL link
to it for the definition rather than restating the mechanism.

#### Scenario: A prescribed metric has a defined home

- **WHEN** a skill instructs code to increment a counter or emit a correlated log line
- **THEN** the counter's registry, name and permitted labels are defined in `observability`, and the
  prescribing skill links to it instead of describing them

#### Scenario: Degraded operation is reportable

- **WHEN** a service is serving requests entirely from fallbacks
- **THEN** the doctrine provides a way to report it — a detailed-health field and a metric — so that
  liveness and readiness both passing does not read as healthy

### Requirement: Shipped scripts state what they persist

A skill that ships an executable which writes state outside the repository SHALL state where that
state lives, what keys it, and how it is bounded. State that grows once per session SHALL be pruned
by the script itself rather than left to accumulate for the life of the machine.

Persisted records SHALL use a field separator that survives an empty field, and a record that does not
parse SHALL be discarded whole rather than partially trusted.

#### Scenario: A shipped script's state is discoverable

- **WHEN** a skill ships a script that persists anything between runs
- **THEN** the skill names the path, the key it is filed under, and the retention, so a user can find
  it, inspect it or delete it without reading the source

#### Scenario: Per-session state does not grow without bound

- **WHEN** a script keeps one state file per session
- **THEN** it prunes stale files on a cheap occasion (such as the first write of a new session),
  instead of relying on the user to clean up

#### Scenario: An empty field does not corrupt the record

- **WHEN** a persisted record contains a field that is empty for a legitimate reason
- **THEN** reading it back yields the same fields in the same positions, and a record that fails to
  parse is discarded rather than read with its values shifted

### Requirement: The development rite is enforced outside the model's discretion

The catalog SHALL state, in its portable global rules, that every code change starts as a backlog
item, and SHALL ship an enforcement artifact that fires without depending on the assistant noticing
the rule. The artifact SHALL inform rather than block: it never denies a tool call, and the user can
always waive the rite explicitly. Diagnosing, reading and answering SHALL remain unrestricted — the
rite applies only when code is going to change.

A finding that belongs to an item already being executed, its review included, SHALL stay in that item, and the artifact
SHALL say so. A request for another result SHALL still become an item of its own.

In a repository that runs a spec-driven workflow, the rite SHALL NOT end at the backlog item. The
spec artifact SHALL be named by the same enforcement artifact that names the backlog step, and the
naming SHALL be conditional on that workflow being present, so that the reminder stays silent where
it does not apply. A repository whose spec policy is unstated SHALL be treated as requiring the
artifact, so that the absence of a decision is not read as permission to skip it.

The workflow SHALL be looked for where the work belongs, not only in the working directory. When the
working directory is inside a repository, at any depth, the artifact SHALL look in the working
directory and in every directory above it up to that repository's root — the root found by walking
up the filesystem to the first repository marker, a directory or a file, so a linked work tree and a
submodule count, without calling the version-control tool — and the nearest directory that carries
the workflow's directory SHALL be the one that counts, which is how the workflow's own command-line
tool resolves its root. A repository whose root runs the workflow is then found from any depth, and
a working directory that carries the workflow below a root that does not keeps the sentence it
carries today. When the working directory is a workspace root — outside any repository, with
repositories as its direct subdirectories, a subdirectory whose name starts with `.` never counting as
one — the artifact SHALL look in each of those repositories
and SHALL name, in one sentence, the ones that run the workflow, staying silent about the spec rite
when none does. A directory outside any repository that carries the workflow's directory itself
SHALL keep the sentence, because the workflow does not require version control. The position of the
working directory SHALL NOT hide the workflow of the repository the work belongs to: a gate that
fails closed by doctrine must not fail open on the depth of the working directory.

The decision to ship without a spec artifact SHALL be a written one. A judgment made silently by the
assistant, or by a contributor in conversation, SHALL NOT satisfy the rite: the waiver SHALL exist as
a reviewable line in the pull request, and the gate SHALL be what reads it.

The enforcement artifact SHALL carry a self-test, exercised by the repository's own CI, that fixes
the decisions its design already assumes — what fires, what stays silent, and where the spec
sentence is appended — so that an edit to its signal list is measured rather than trusted. A
deliberately accepted false positive SHALL be fixed in that self-test as a case that fires, with the
recorded decision cited beside it, so that a well-meant correction cannot revert it unread. A
payload that is not a JSON object SHALL be ignored: the artifact exits zero with no output and no
traceback, because a hook that crashes on malformed input costs the turn it was meant to inform.
The self-test's cases SHALL NOT depend on the repository it happens to run in: every fixture that
stands for a repository carries the marker that stops the walk, and a case that needs a directory
outside any repository says so when the temporary directory cannot provide one, instead of passing
or failing on the runner's layout.

#### Scenario: A code-change request carries the rite into context

- **WHEN** a prompt asks for an implementation, fix, refactor or removal
- **THEN** the shipped `UserPromptSubmit` hook injects the rite reminder naming `/backlog` as the
  entry point and `/execute-backlog` as the second step
- **AND** the reminder states that diagnosis is free and that an approved plan is not a waiver

#### Scenario: The reminder names the spec rite only where it exists

- **WHEN** the prompt matches a code-change signal and the working directory, or a directory above it
  up to the root of the repository it is in, carries the spec-driven workflow's directory — whether
  the working directory is that root or a subdirectory at any depth below it
- **THEN** the reminder also names the spec artifact as a step that precedes the first edit outside
  that directory
- **AND** the same prompt in a repository where neither the working directory nor any directory up
  to its root carries that workflow produces the reminder without the spec sentence, so the added
  line never fires where it has no meaning

#### Scenario: The reminder is silent inside its own rite

- **WHEN** the prompt is already a rite command (`/backlog`, `/execute-backlog`), another slash
  command, or contains an explicit waiver
- **THEN** the hook produces no output, so the reminder never fires against the flow it enforces

#### Scenario: Plan approval is not a bypass

- **WHEN** an assistant finishes planning and the plan is approved
- **THEN** the rule as stated in the global rules requires the work to become a backlog item before
  the first edit, because approving a plan approves the plan and not the skipping of the rite

#### Scenario: The enforcement artifact persists nothing

- **WHEN** the shipped hook runs
- **THEN** it reads the prompt payload, matches, prints and exits, writing no state outside the
  repository and requiring no credentials

#### Scenario: The shipped hook carries a self-test and a malformed payload is ignored

- **WHEN** the hook is run with `--selftest`
- **THEN** it prints one OK/FAILED line per fixed decision plus a summary line and exits non-zero
  when any decision regressed, and the repository's CI runs that mode as a blocking step
- **AND** the case list includes a diagnostic question containing a change word as a case that
  fires, citing the decision that accepted the false positive
- **AND** when the payload on stdin is a JSON array, a JSON string or empty, the hook exits zero
  with no output and no traceback
- **AND** the case list includes a subdirectory of a repository whose root runs the workflow, a
  subdirectory that runs it below a root that does not, a workspace root with and without a child
  that runs it, and a repository whose marker is a file

#### Scenario: A workspace root names the repositories that run the spec rite

- **WHEN** the prompt matches a code-change signal and the working directory is outside any
  repository, does not carry the spec-driven workflow's directory itself, has repositories as its
  direct subdirectories, and at least one of them carries that directory at its root
- **THEN** the reminder carries one spec sentence naming each such repository and none that lacks the
  workflow
- **AND** the same prompt at a workspace root that does not carry the workflow's directory itself,
  where no child runs the workflow, produces the reminder without the spec sentence, as before

#### Scenario: A linked work tree or a submodule is a repository root

- **WHEN** the working directory sits below a directory whose repository marker is a file rather
  than a directory, and that directory carries the spec-driven workflow's directory
- **THEN** the reminder carries the spec sentence, found without calling the version-control tool

#### Scenario: The workflow outside any repository keeps its sentence

- **WHEN** the working directory is outside any repository and carries the spec-driven workflow's
  directory itself
- **THEN** the reminder carries the spec sentence, exactly as it did before the artifact looked for
  repository roots

#### Scenario: A hidden clone is not a child of the workspace

- **WHEN** a workspace root holds a hidden directory and a visible one, both repositories that run the
  spec-driven workflow
- **THEN** the reminder names only the visible one
- **AND** with the working directory inside the hidden repository, the reminder carries the spec sentence

#### Scenario: The reminder does not send a review finding to a new item

- **WHEN** the reminder fires on a prompt that asks for a correction
- **THEN** it says that a finding that belongs to an item already being executed, its review included, stays in that item
- **AND** it says that a request for another result is still a new item

### Requirement: The backlog skills declare their place in one rite

The `backlog` and `execute-backlog` descriptions SHALL identify each other as the two halves of a
single flow — creation then execution — so that a reader arriving at either one learns where the
work came from and where it goes next. Neither description SHALL restate the other's workflow.

Where the target repository runs a spec-driven workflow, both skills SHALL carry the gate that
workflow imposes between them, and neither SHALL restate its lifecycle: the lifecycle has a canonical
home in the catalog's own spec-driven skill, and the backlog skills SHALL link to it. The creating
skill SHALL record the verdict — the artifact that will exist, or the written waiver — in the item
itself, so the executing skill inherits a decision instead of making a new one. The executing skill
SHALL re-check that verdict against the change it is about to make, SHALL raise it without asking
when the work outgrew the item, and SHALL NOT lower it without the user, because a silent downgrade
is the failure this gate exists to prevent.

The policy SHALL be the repository's to set rather than the skills', because both skills run against
repositories with different rites; a repository that states no policy while carrying the workflow
SHALL be treated as requiring the artifact. In a workspace, the policy of each affected repository
SHALL come from that repository's own configuration first, then from the workspace's, then from that
fail-closed default.

Both skills SHALL detect the workflow, and run its commands, where it lives for the repository the
work targets — in the repository the working directory is in, whatever its depth, the nearest
directory carrying the workflow's directory between the working directory and that repository's
root; from a workspace root, the root of each affected repository — and never in the working
directory alone, because the workflow's command-line tool takes no path and answers that there are
no active changes from a directory that merely sits above a repository. Neither skill SHALL
conclude that a repository runs no workflow because the working directory does not carry one. From
a workspace root, the item SHALL carry one verdict per affected repository that runs the workflow,
so that the executing skill inherits a decision for each repository it will change.

#### Scenario: Entry point is discoverable from the execution skill

- **WHEN** a user reads the `execute-backlog` description
- **THEN** it names `backlog` as the step that produces the item it consumes

#### Scenario: Exit is discoverable from the creation skill

- **WHEN** a user reads the `backlog` description
- **THEN** it names `execute-backlog` as the step that turns the created item into a pull request

#### Scenario: The item carries its spec verdict

- **WHEN** the creating skill drafts an item for a repository that runs the spec-driven workflow
- **THEN** the drafted item declares either the change identifier and the capabilities its delta will
  touch, or the written waiver and its reason
- **AND** the verdict appears in the approval preview alongside the proposed field values

#### Scenario: The executing skill refuses to edit before the artifact exists

- **WHEN** the executing skill is about to change a file outside the spec-driven workflow's own
  directory, in a repository whose policy requires the artifact
- **THEN** it stops until the change exists and its strict validation is green, and the plan it
  presents for approval carries the change identifier, the affected capabilities and the validation
  output

#### Scenario: A verdict is raised silently and lowered only by the user

- **WHEN** re-analysis shows the work touches more than the item's waiver assumed
- **THEN** the executing skill raises the verdict to requiring an artifact without asking
- **AND** the reverse move — dropping a required artifact to a waiver — stops for an explicit user
  decision rather than being taken by the assistant

#### Scenario: Detection does not depend on the working directory's depth

- **WHEN** either skill runs from a subdirectory of a repository whose root carries the spec-driven
  workflow
- **THEN** it detects the workflow at that root, reads that repository's policy, and runs the
  workflow's commands with that root as the working directory

#### Scenario: A workspace item carries one verdict per affected repository

- **WHEN** the creating skill drafts, from a workspace root, an item that affects a child repository
  running the spec-driven workflow
- **THEN** the item's spec section declares that repository's verdict, with the policy read from that
  repository's own configuration, then the workspace's, then the fail-closed default
- **AND** an affected repository that does not run the workflow carries no verdict

#### Scenario: The executing skill does not skip the gate from a workspace root

- **WHEN** the executing skill runs from a workspace root for an item whose affected repository runs
  the spec-driven workflow
- **THEN** its spec step is not a no-op: the change is created and validated strict in that
  repository before any file outside that repository's workflow directory is edited

### Requirement: Claim verification has a canonical home

The catalog SHALL contain one skill that governs how an agent establishes a fact before asserting or
acting on it: an ordered research ladder that starts with the cheapest source and ends by asking the
user, labels for what is verified, inferred and unknown, and a report for the case where the fact
cannot be found. The skill SHALL define a claim to include anything acted on as if true, not only
anything stated, so that delivering work the user did not ask for falls under the same rule as
inventing an API. What belongs to an item the user agreed to SHALL NOT count as such work: the skill SHALL say so and
point to `execute-backlog`, which decides what belongs.

The doctrine SHALL be stack-agnostic. Skills that state a domain instance of it — reading a shipped
SDK stub, reading a chart template, refusing to guess a Project field — SHALL link to it rather than
restate the general rule.

#### Scenario: A fact that cannot be found is reported, not substituted

- **WHEN** the ladder is exhausted without establishing the fact
- **THEN** the agent produces a report naming the question, the commands run at each rung, the rungs
  that were unavailable and why, and what remains unknown
- **AND** no plausible substitute is emitted in place of the missing fact

#### Scenario: The doctrine degrades instead of failing when rungs are unavailable

- **WHEN** the environment provides no web-fetch or web-search tool
- **THEN** the ladder still runs over session context, the repository, the installed dependency and
  the tool itself, and the unavailable rungs are named in the report
- **AND** the absence of a rung is never treated as evidence that the unverified answer is probably
  correct

#### Scenario: The ladder declares when not to run

- **WHEN** a claim is already established in this session, or is a construct the surrounding
  toolchain would reject within seconds
- **THEN** the doctrine states that no research is owed, so that the rule is affordable on ordinary
  work rather than skipped wholesale as ceremony

#### Scenario: Unrequested work is treated as an unverified claim

- **WHEN** an agent adds a change the request did not ask for — an extra endpoint, a rename, an
  unrelated fix found along the way
- **THEN** the doctrine classifies it as an unverified claim about the user's intent, to be proposed
  rather than performed

#### Scenario: What belongs to the agreed item is not unrequested work

- **WHEN** an agreed item is being executed and the change leaves another text of the same flow saying the opposite
- **THEN** the doctrine does not classify correcting it as work outside the request, and points to the rule of `execute-backlog`

### Requirement: A shipped checklist names the defect behind each row

A catalog skill that ships a catalog of failure modes SHALL record, for every row, the defect that
earned it, citable in this repository or in a named incident. A row whose origin cannot be named
SHALL be removed rather than kept.

#### Scenario: A row without provenance is not shipped

- **WHEN** a plausible-sounding failure mode is proposed for the catalog
- **THEN** it is added only if the defect that produced it can be cited, and is otherwise left out
- **AND** the growth rule states that a row whose origin column is empty is removed, not kept

### Requirement: The rite gates evidence before it gates quality

The repository's spec-driven rite SHALL require every active change to open its task list with a
group recording what was probed: local paths opened rather than recalled, external tools, flags,
config keys, API names and versions checked against the installed version, and anything that could
not be probed written down as an open question rather than stated as fact. The group SHALL be the
first task group, and its presence and position SHALL be enforced by the same script that enforces
the other mandatory groups, because the OpenSpec CLI validates delta-spec format only.

Recorded evidence SHALL be a command together with a fragment of its raw output, never a conclusion,
so that a reviewer can re-run it. That rule SHALL be enforced in **shape**: a ticked box in the
evidence group SHALL be checked against the form its kind owes — a path opened together with the
commit or date it was read at; a probe together with a fragment of its output; a gap named or
explicitly declared absent — with a file-specific error naming the box and what is missing. The
rules SHALL be per box kind rather than uniform, because the kinds do not share a shape and a
uniform rule rejects boxes that are correct as written.

The gate SHALL cover the **absence** of a change and not only the shape of one that is present. A
gate whose checks are written as a loop over active changes passes vacuously when there are none,
which reads as approval of a pull request that recorded nothing. Therefore a pull request whose diff
touches paths outside the workflow's own directory SHALL be required to carry one of: an active
change, a change archived within the same diff, or a waiver line in the pull request body naming a
reason. Paths written by the release automation alone SHALL be exempt, and the check SHALL run only
where a base revision to compare against exists. Where it runs in continuous integration and no base
revision can be resolved, it SHALL fail rather than skip, because a gate that cannot measure must not
approve — an unresolvable base there is a misconfigured checkout, not an exemption.

The waiver SHALL be treated as untrusted input: it is authored by whoever opened the pull request,
including from a fork, and SHALL be matched as text and never executed or interpolated into a
command.

The same care SHALL apply to what the gate makes appear. A gate SHALL NOT publish the content it
reads into a channel whose audience differs from that content's own: it reads the pull request body
from the payload the runner already writes, rather than having it handed over through a mechanism the
continuous-integration system echoes into the build log. Where the gate is nonetheless given the
content explicitly — for local runs, or as a fallback — that path SHALL be the deliberate override
and not the default. Failure to read the payload SHALL degrade to an empty body rather than an
error, so that the decision stays with the rules that already exist instead of the build failing for
a reason unrelated to the rite.

Every enforcing script SHALL state that it verifies presence, position and shape, and **not the
truth of the contents**: a box padded to satisfy the shape passes, and no script can tell an
invented output from a real one. A script that also verifies that a change exists SHALL state that
existence is not honesty — a change scaffolded to satisfy the gate passes it.

Where a shape rule accepts a box on a proxy — a length threshold standing in for "names something"
— the proxy and what it lets through SHALL be declared in the script's own known limits, and the
self-test SHALL carry an explicit case for it whose expected result is silence, so that the escape
is measured on every run rather than remembered.

A gap box (E.3, E.4 or S.3) SHALL be judged by what was written beyond the sentence of the task template, never by the sentence itself:
the sentence already carries a negative word or exceeds the length threshold, so a box ticked with only that sentence answers nothing and
SHALL be refused. The sentence SHALL be read from the schema's task template when the gate runs, not copied into the script, so that rewording
the template moves the check with it. A template the gate cannot read, or in which it cannot find the sentence of one of these boxes, SHALL be
a finding and never a silent skip, because a rule whose reference vanished would otherwise switch itself off. A ticked gap box that does not carry
the current sentence, such as one with a superseded wording, is judged by the looser length rule; that escape SHALL be declared in the known
limits, measured by the self-test, and made visible with a report-only line that never changes the exit code, so a reviewer looks at the box.

The mandatory groups that are **not** gated on shape SHALL have their evidence density reported
without affecting the exit code, so that a group whose boxes carry no probe is visible to a reviewer
without reading the diff.

#### Scenario: A change without recorded evidence fails the build

- **WHEN** an active change's task list lacks the evidence group, or carries it somewhere other than
  the first task group
- **THEN** the rite gate script fails with a file-specific error naming the missing or misplaced
  group, and the build does not pass

#### Scenario: A pull request that records nothing fails the build

- **WHEN** a pull request's diff touches a path outside the workflow's own directory and carries
  neither an active change, nor a change archived in the same diff, nor a waiver line
- **THEN** the rite gate fails, naming the offending path, rather than passing because the loop over
  active changes found nothing to check

#### Scenario: A gate that cannot measure does not approve

- **WHEN** the check runs in continuous integration and no base revision can be resolved
- **THEN** it fails naming the missing fetch depth, rather than passing because it had nothing to
  compare against

#### Scenario: The waiver is a written line, not a judgment

- **WHEN** the same diff is accompanied by a waiver line in the pull request body naming a reason
- **THEN** the gate passes and the reason is visible to the reviewer in the pull request itself
- **AND** the line is matched as text, never executed, because its author is whoever opened the pull
  request

#### Scenario: The gate does not publish what it reads

- **WHEN** the gate needs the pull request body to look for a waiver
- **THEN** it reads it from the event payload the runner already wrote, so no step hands the body
  over through a mechanism that prints it into the build log
- **AND** an explicit hand-over remains available as an override for running the gate outside
  continuous integration, taking precedence when it is set
- **AND** a payload that is missing, unreadable or without the key yields an empty body, leaving the
  existing rules to decide, rather than failing the build

#### Scenario: A ticked box that states a conclusion fails the build

- **WHEN** a ticked box in the evidence group records a conclusion instead of the form its kind owes
- **THEN** the gate fails, naming the box and the missing element
- **AND** the same box rewritten with a command and a fragment of its output passes

#### Scenario: The gate declares what it cannot check

- **WHEN** the gate passes
- **THEN** the enforcing scripts state that shape is not truth — a box padded to satisfy the rule is
  indistinguishable from an earned one — so that a green run is not read as verified evidence
- **AND** they state that the existence of a change is not the honesty of one

#### Scenario: A declared escape is measured, not remembered

- **WHEN** a gap box (E.3, E.4 or S.3) is ticked with more than the length threshold of text that
  names no gap and declares none absent
- **THEN** the gate stays silent, the script's known limits name that threshold as the reason, and
  the self-test reports the case under its known escapes with the observed silence

#### Scenario: A group that is reported rather than gated is not implied to be gated

- **WHEN** a mandatory group carries items that are judgments rather than executions
- **THEN** its evidence density is printed as a labelled report that never changes the exit code,
  and the check states that the group is reported and not gated, rather than demanding a command
  where none belongs

#### Scenario: A gate introduced mid-flight does not exempt existing work

- **WHEN** a new mandatory group is added while a change is already open
- **THEN** the open change is backfilled with the group in the same change that introduces the gate,
  rather than being added to an exemption list

#### Scenario: A box ticked with only the template sentence fails

- **WHEN** E.3, E.4 or S.3 is ticked carrying the sentence of the task template and nothing written beyond it
- **THEN** the gate fails, naming the box and saying that the sentence repeats the template and the gap, follow-up or escape, or the
  statement that there is none, is missing
- **AND** the same box with the sentence and a real answer, or an explicit statement that there is none, passes

#### Scenario: Rewording the template does not switch the check off

- **WHEN** the sentence of one of these boxes is reworded in the task template, or the template cannot be read, or no longer has the box
- **THEN** a box ticked with the reworded sentence alone is still refused, and an unreadable or incomplete template is reported as a finding

#### Scenario: A superseded wording is a declared escape, and visible

- **WHEN** a box is ticked with a superseded wording of the sentence and nothing else
- **THEN** the gate raises no finding and keeps its exit code, the script's known limits name the reason, and the self-test reports the case
  under its known escapes
- **AND** the gate prints a report-only line saying the box does not carry the current template sentence and was judged by the looser rule

### Requirement: The grounding rite is carried into context on correction

The catalog SHALL ship an enforcement artifact that re-injects the anti-guessing doctrine when a
prompt indicates a guess was caught or research is being demanded, in both of the catalog's working
languages. The artifact SHALL inform rather than block: it never denies a tool call, it persists
nothing, it needs no credentials, and an explicit waiver silences it.

The artifact SHALL state which moment it does **not** cover, and the documentation SHALL name the
layer that enforces evidence when the artifact is not wired, so that a reader does not mistake a
per-session convenience for a gate.

The artifact SHALL carry a self-test, exercised by the repository's own CI, that fixes the decisions
its design already assumes — a caught guess fires in each working language, a waiver silences, a
correction typed inside a slash command still fires, an implementation request stays silent — so
that an edit to its signal list is measured rather than trusted. A payload that is not a JSON object
SHALL be ignored: the artifact exits zero with no output and no traceback.

#### Scenario: A caught guess carries the doctrine into the turn

- **WHEN** a prompt says the assistant invented something, demands a source, asks where a fact came
  from, states that a flag or option does not exist, or says the work was out of scope
- **THEN** the hook injects the research ladder, the labelling rule, the not-found rule and the scope
  rule into that turn's context

#### Scenario: The reminder is silent when the user waives it

- **WHEN** the prompt explicitly permits an unverified answer
- **THEN** the hook produces no output, because the rite is the user's to waive

#### Scenario: The uncovered moment is declared, not implied

- **WHEN** the artifact is documented
- **THEN** the documentation states that it fires on corrections rather than on the guess itself,
  that no prompt regex can observe the moment a model is about to guess, and that the artifact does
  not run in CI or for a contributor who has not wired it

#### Scenario: The shipped hook carries a self-test and a malformed payload is ignored

- **WHEN** the hook is run with `--selftest`
- **THEN** it prints one OK/FAILED line per fixed decision plus a summary line and exits non-zero
  when any decision regressed, and the repository's CI runs that mode as a blocking step
- **AND** the case list fixes that a correction typed inside a slash command still fires, which is
  the opposite of the backlog hook's rule and is deliberate
- **AND** when the payload on stdin is a JSON array, a JSON string or empty, the hook exits zero
  with no output and no traceback

### Requirement: The repository itself is gated, not only its skills

The catalog SHALL carry a gate whose subject is the whole repository rather than a subtree, wired
into CI, covering at minimum three classes that have escaped every other gate: a compiled artifact
that is tracked, a published count of the catalog's contents that disagrees with the contents, and
a published plugin description whose membership disagrees with the plugin's tree.
Tracked-file discovery SHALL read the index rather than the filesystem, so that an ignored artifact
present in a working directory is not a finding and one forced into the index is.

The gate SHALL carry a self-test that injects one known defect per check and asserts detection, and
each check SHALL state inside itself what it does not cover.

The repository's other whole-repository checks SHALL measure what they claim to measure, and three
classes that were measured escaping them SHALL be covered:

- The check that keeps the generated wrapper trees in sync with `skills/` SHALL fail on a generated
  file that is **untracked** after regeneration, naming the file, and not only on a tracked file
  whose content changed — a diff against the index never sees an untracked file.
- The check that a pull request registers its change SHALL require **relevance**, not existence: the
  diff touches the directory of an active change, or the pull request body names an active change
  on a `Spec-rite: <id>` line, or the diff archives a change, or the body carries the written
  waiver. The mere presence of an unrelated active change SHALL NOT register a diff. The line
  naming a change SHALL be matched as text, anchored to the start of a line, and never executed. The
  repository it checks SHALL be the one it is run from, or the one its `--root` option names, never the
  one the script's own file is in; with no repository to check it SHALL exit with an error.
- The frontmatter checks on `skills/*/SKILL.md` SHALL read only the frontmatter block — the text
  between the two `---` delimiters, extracted the same way the wrapper generator extracts it — so a
  field that appears only inside a code block in the body does not satisfy a check on the
  frontmatter.
- The checks that read a pull request's diff SHALL read its paths NUL-separated (`git diff
  --name-only -z`) rather than line by line, so that a path git would quote and octal-escape in
  line mode — one carrying a non-ASCII, control or quote character — is matched verbatim by the
  workflow-directory exemption and by the change directory it belongs to. Every reader of the
  diff in the repository SHALL read it the same way, and each SHALL prove it in its own self-test
  against a repository that quotes paths.

The job that runs these gates SHALL hold the least privilege the gates need: read-only repository
contents, no credential persisted past the checkout, a declared timeout, and every third-party tool
it runs pinned to a version that was probed, with the bump rule stated beside the pin. A job output
that no consumer reads SHALL be removed or wired to one.

#### Scenario: A compiled artifact forced into the index fails the build

- **WHEN** a file matching the repository's bytecode ignore rules is nonetheless tracked
- **THEN** the hygiene gate fails and names the file and the command that untracks it

#### Scenario: An ignored artifact in the working directory is not a finding

- **WHEN** a developer runs a Python file and leaves a `__pycache__` beside it
- **THEN** the gate is silent, because the artifact is not in the index

#### Scenario: A published count that disagrees with the tree fails the build

- **WHEN** a document publishes a count of the catalog's skills that differs from the number of skill
  directories
- **THEN** the gate fails and names the file, the line, the claimed number and the real one

#### Scenario: A published description that disagrees with the tree fails the build

- **WHEN** a plugin manifest or its marketplace entry names a skill that is not under the plugin's
  tree, omits one that is, or publishes a count that does not match the names it lists
- **THEN** the gate fails and names the file, the group, the names in excess and the names missing

#### Scenario: A bare count with no membership is refused

- **WHEN** a published document carries a parenthetical count of topics or skills that names no
  members, outside a code block
- **THEN** the gate fails and names the file and the line, because a count that says which set it
  counts is the only kind the tree can check

#### Scenario: A check that cannot fire is caught

- **WHEN** a change to the gate silently stops one of its checks from detecting its defect class
- **THEN** the self-test fails, because a clean repository and a check that cannot fire are otherwise
  indistinguishable

#### Scenario: The uncovered part is declared, not implied

- **WHEN** a check enforces its rule only over a named pattern or a named file list
- **THEN** the pattern, the file list and what escapes them are stated in the check itself, so a
  passing run is not read as full coverage

#### Scenario: An untracked generated file fails the wrapper-sync check

- **WHEN** a commit adds a file under `skills/<name>/` whose regenerated mirror under `plugins/` is
  not tracked
- **THEN** the wrapper-sync step fails and names the untracked file, instead of passing because the
  diff against the index is empty

#### Scenario: An unrelated active change does not register a diff

- **WHEN** a pull request's diff touches a path outside the workflow's own directory, an active
  change exists whose directory the diff does not touch, and the body names no active change and
  carries no waiver
- **THEN** the spec-rite gate fails, naming the active changes it found and the two ways of linking
  the diff to one of them

#### Scenario: A pull request that touches or names its change passes

- **WHEN** the diff touches `openspec/changes/<id>/` of an active change, or the body carries
  `Spec-rite: <id>` naming an active change
- **THEN** the spec-rite gate passes, so a pull request that only ticks a task list, or a small fix
  opened against a change in progress elsewhere, is not rejected

#### Scenario: An archive-only pull request still passes

- **WHEN** a pull request only moves a change into `openspec/changes/archive/` and syncs the specs
- **THEN** the spec-rite gate passes, whether or not another change is active

#### Scenario: A frontmatter field inside a code block does not count

- **WHEN** a `SKILL.md` carries no `name:` in its frontmatter but a fenced `yaml` block in its body
  contains `name: <dir>`
- **THEN** the frontmatter check fails with `Missing name`, because only the block between the two
  `---` delimiters is read

#### Scenario: The validate job holds no writable token

- **WHEN** the validate job runs on a pull request
- **THEN** its permissions grant read-only repository contents, the checkout does not persist the
  token, the job carries a timeout, and the spec-driven CLI it runs is pinned to a probed version

#### Scenario: A quoted path still registers its change

- **WHEN** a pull request's diff touches `openspec/changes/<id>/` of an active change only through
  a path git would quote in line mode — a file named `café.md`, say — and the checkout quotes
  paths
- **THEN** the spec-rite gate reads the path verbatim, counts the diff as touching that change,
  and passes, instead of reporting the quoted path as an unregistered file outside the workflow's
  directory

#### Scenario: The gate is called from another repository

- **WHEN** the catalog's copy of the spec-rite gate is run inside another repository, at any depth, without
  `--root`
- **THEN** it reads that repository's diff and active changes, and not the catalog's

#### Scenario: The gate is called outside any repository

- **WHEN** the working directory, or the path `--root` names, is in no git repository
- **THEN** the gate exits non-zero and says so, instead of reporting zero findings

### Requirement: Code locale has a canonical home

The catalog SHALL contain one skill that governs which natural language each artifact of a change is
written in. It SHALL draw the boundary by what consumes the artifact, not by who wrote it: prose read
by humans — commit subjects and bodies, pull-request and issue text, documentation, code comments,
user-facing strings — follows the repository's working language, while anything a machine parses —
identifiers, file and module names, REST path segments and query parameters, database tables,
columns and indexes, enum values, event and topic names, configuration keys, structured-log field
keys and test names — is English and ASCII. The user's rules MAY fix the language of the issue tracker
for every repository; that language then wins over the repository's working language, for issue text only.

The canonical skill SHALL say what the session hook does at each moment: before the write it denies one with a gating
finding, and after the write it informs. It SHALL NOT say that the hook only informs.

The doctrine SHALL be stack-agnostic. Skills that state a format-level naming convention for one
stack — a test-method naming pattern, a DTO naming triple, a config-file naming scheme — SHALL keep
that text and link to the canonical skill for the language rule rather than restating it.

The canonical skill SHALL ship the means of adopting the rule **per repository**, not only the
detector: a git pre-commit hook and a continuous-integration step, each copyable into a target
repository without cloning the catalog and without an assistant in the loop. Both SHALL invoke the
shipped detector rather than reimplement any of its tiers, and SHALL measure only the lines the
change adds. Whenever either artifact downloads the detector it SHALL do so from a tagged release of
the catalog — never from its default branch — and SHALL verify the file's digest before running it,
with the pin and its bump rule stated beside it; the hook MAY instead run a detector the machine
already holds (an explicit path, or the catalog's local clone) and SHALL state in its header that
those sources carry no pin. Both SHALL fix the shape of the diff they read so that a repository's or
a user's git configuration cannot empty it or alter its paths, and neither SHALL approve when it
could not measure — a diff command that fails, or a detector that exits without completing its scan,
fails the commit or the step. A line the change adds inside a comment or docstring SHALL be read as prose
even when the block opens above the part of the file the diff shows. The file read to
decide it SHALL be the one the change describes, whatever folder of the repository the detector runs in. A line the
change adds SHALL be measured and reported at its number in the new version of the file, by the identifier and the prose
detectors, whether or not the old or the new version ended with a line break. Each SHALL declare, in its own header, what it does not cover, and
SHALL name the exits the doctrine already defines — the inline waiver, the allowlist file, and the
deliberate bypass — so that a refused commit or a failed pull request tells its author what to do
next. The skill SHALL state which layer catches what: a session hook measures
the assistant's write, the pre-commit hook measures the human's commit, and the CI step measures the
pull request regardless of how it was produced.

The prose half of the rule SHALL be measurable too, where a repository asks for it: a declaration
file at the repository root (`.code-locale`, one `key: value` per line) names the working language
of its prose, and the canonical skill SHALL ship a second detector that reads comments, docstrings
and Markdown paragraphs through the same language tables as the identifier detector — imported,
never duplicated — and classifies each fragment by closed lists of function words for the two
languages it knows, lists that share no word and ship beside it with their provenance. Without the
declaration the prose direction SHALL be silent at every layer — detector, session hooks,
pre-commit hook, CI step — and SHALL say so when asked; a declaration with a value the detector
does not know SHALL be an error naming the file and the accepted values, never a silent pass. The
prose detector SHALL count what it skips (short, code-like, quoted, unknown) and report those
counts, so that zero findings is never read as full compliance; it SHALL measure a Markdown file
whatever the length of its lines, because prose is often written without line breaks inside a paragraph,
and SHALL apply the minified-file exclusion to source files only; it SHALL gate only a comment or
docstring with strong evidence of the wrong language, keep Markdown and weak evidence advisory,
honour the same inline waiver and the same allowlist file the identifier detector honours, and
declare in its own header what it does not measure — user-facing strings and log messages, languages
other than the two it knows, text inside code fences. The pre-commit hook and the CI step SHALL run
it on the added lines only where the declaration exists. The catalog itself SHALL NOT declare a
prose language, and the skill SHALL say why: its README is English and its change records are
Portuguese.

#### Scenario: A prose rule and an identifier rule do not collide

- **WHEN** a repository's convention is to write commit subjects, issues and documentation in a
  language other than English
- **THEN** that convention is preserved, and only the machine layer is required to be English
- **AND** the skills carrying the prose rules gain a scope clause and a link, rather than being
  rewritten

#### Scenario: An untranslatable domain term is kept and enumerated

- **WHEN** a domain term has legal or regulatory meaning and no faithful English translation
- **THEN** the term is kept, ASCII-folded, inside English grammar
- **AND** it is legitimate only when the change's glossary lists it or the code carries an inline
  waiver naming the reason, so that "it is a domain term" cannot become an unbounded exception
- **AND** during a run of `execute-backlog` a term the glossary does not list stops the run and asks, even
  with an inline waiver; outside that run the inline waiver is enough

#### Scenario: A foreign payload is mirrored at the boundary, not carried inward

- **WHEN** an external API's payload field names are in another language
- **THEN** those names are mirrored verbatim only inside the adapter or transport schema, and are
  translated to the English domain model at a single mapping point

#### Scenario: The translation decision is taken before implementation, not during it

- **WHEN** a backlog item written in another language will produce code
- **THEN** the item carries a glossary mapping each domain term to its identifier, with each row
  marked as harvested from the codebase or decided in the item
- **AND** the implementing agent takes names from that glossary instead of improvising a translation,
  and an unlisted term is raised as a question rather than translated on the spot

#### Scenario: Existing names migrate by tier rather than by rename

- **WHEN** a repository already contains identifiers in another language
- **THEN** the doctrine requires English only for new code, permits opportunistic renaming of
  internal names in files already being changed, and forbids renaming a contract-bearing name in
  place — routes, persisted columns, event names and deployed configuration keys change through an
  expand/contract window
- **AND** a whole-repository rename is named as the anti-pattern it is, because names referenced as
  strings fail silently at runtime

#### Scenario: A repository adopts the gate without the assistant

- **WHEN** the shipped pre-commit hook is installed in a repository and a commit is attempted whose
  staged diff adds an identifier in another language
- **THEN** the commit is refused with the detector's finding, and the message names the inline
  waiver, the allowlist file and the deliberate bypass
- **AND** the same commit with the inline waiver on the offending line is accepted
- **AND** the shipped CI step, pasted into that repository's workflow, fails a pull request whose
  added lines carry such an identifier and passes one whose added lines are English, downloading the
  detector from a tagged release and verifying its digest before running it

#### Scenario: A gate that cannot measure does not approve

- **WHEN** the CI step's base revision is absent from the clone, or the hook's detector exits without
  printing its findings line, or a git configuration would replace or empty the diff the detector reads
- **THEN** the step or the commit fails, naming the cause, instead of reporting zero findings
- **AND** a commit whose staged diff renames a file to a name in another language is refused on the
  new path, and a staged hunk carrying non-UTF-8 bytes is measured rather than aborting the detector

#### Scenario: A declared repository measures the prose direction

- **WHEN** a repository carries `.code-locale` with `prose: pt-BR` and a Python file adds a comment
  of four or more words whose function words are English and none are Portuguese
- **THEN** the prose detector reports it as a gating finding naming the path, the line, the kind of
  fragment, the language it reads as and the declared one, and names the exits: the inline waiver on
  the line or the line above, and the path in the allowlist file
- **AND** a comment of four or more Portuguese words, a comment under four words, a fragment that
  is mostly identifiers, quoted spans and paths, and a Markdown paragraph in English produce no
  gating finding — the first passes, the next two are counted as skipped, the last is advisory

#### Scenario: Without the declaration the prose direction is silent

- **WHEN** no `.code-locale` is found walking up from the scanned root to the repository boundary
- **THEN** the prose detector, the session hooks, the pre-commit hook and the CI step report no
  prose finding and exit zero, the identifier direction is measured exactly as before, and the
  detector's explain mode states that the prose direction is off and how to declare it

#### Scenario: A declaration the detector cannot read is an error, not a pass

- **WHEN** `.code-locale` carries `prose:` with a value outside the accepted set
- **THEN** the detector exits with the usage code, naming the file and the accepted values, and the
  pre-commit hook refuses the commit for the same reason instead of approving an unmeasured diff

#### Scenario: The function-word lists are disjoint by construction

- **WHEN** the prose detector loads its two word lists, or its self-test runs
- **THEN** a word present in both lists fails the load and the self-test, so that a word both
  languages share can never count as evidence for either

#### Scenario: A line added in the middle of a docstring is prose

- **WHEN** a change adds a Portuguese line inside a docstring or a block comment whose opening is not in the diff's
  hunk, and the working tree holds the version the diff describes
- **THEN** the detector's diff mode reports nothing for that line, as its file mode does
- **AND** a Portuguese identifier added after the block, in the same hunk, is still reported at its own line

#### Scenario: The user's rules fix the language of the issue tracker

- **WHEN** the user's rules say that issues are in English and the repository's working language is Portuguese
- **THEN** the issue is in English, and commits, pull requests, documentation and comments stay in Portuguese

#### Scenario: An unwrapped Markdown paragraph is measured

- **WHEN** a Markdown file holds a paragraph on one line longer than the minified-file threshold
- **THEN** the prose detector measures every paragraph of the file, and reports the ones in the other language
- **AND** a source file with a line that long is still skipped and counted

#### Scenario: The folder the detector runs in does not change the file it reads

- **WHEN** a change adds a Portuguese line inside a docstring of a file, and the detector reads that change from a
  subfolder that holds another file with the same relative path
- **THEN** it reports nothing for that line, as it does from the root
- **AND** a Portuguese identifier added in the same change is reported at the same line from both folders
- **AND** a change produced with paths relative to the subfolder is judged by the subfolder's own file

#### Scenario: A missing final line break does not move the lines

- **WHEN** the old version of a file has no line break at its end, and a change adds lines after its last line
- **THEN** both detectors report each finding at the line it has in the new version, as they do when the old version ended
  with a line break
- **AND** the identifier detector does not report a Portuguese sentence added inside a docstring, and reports a Portuguese
  identifier added below it
- **AND** a missing line break at the end of the new version changes no finding
- **AND** a line of the file whose text is the same as the note git writes for this case is still counted

### Requirement: A shipped enforcement script declares what escapes it

A catalog skill that ships an executable check SHALL state, inside the check itself, the conditions
under which it does not fire, so that a passing run is not read as full coverage. The script SHALL
carry a self-test that injects one known defect per detection tier and fails when any goes
undetected, and any catalog-side wiring of that script SHALL be exercised by the catalog's own
validator self-test.

A check that skips a file because it cannot read its type SHALL count it as skipped in every input mode, the diff mode
included, so that zero findings is never printed over lines nobody read.

#### Scenario: A heuristic check states its blind spots

- **WHEN** a check relies on a curated word list, a morphology rule or a language it can tokenize
- **THEN** the words, patterns and file types that escape it are enumerated in the check
- **AND** the material outside its reach is identified as review-only rather than assumed compliant

#### Scenario: A precision failure is cheap to waive, not a blocked pipeline

- **WHEN** the check reports a finding the author judges correct as written
- **THEN** the finding names the file, the line and the token, and prints the exact waiver line to add
- **AND** the waiver requires a stated reason, so every exception is visible in review

#### Scenario: The shipped script is proven to run by the catalog that ships it

- **WHEN** the catalog documents that target repositories should wire the script into their own CI
- **THEN** the catalog's own CI executes that same script rather than a reimplementation of it, so
  the instruction is backed by a run and not by an assertion

#### Scenario: A diff touches a file the check cannot read

- **WHEN** a diff adds a line to a file whose type has no language profile, such as a `.toml`
- **THEN** the check prints how many files it skipped for that reason, and the exit code does not change

#### Scenario: A Portuguese identifier in Rust

- **WHEN** `fn buscar_cliente() {}` in a `.rs` file reaches the identifier check as a file, as a diff or on stdin
- **THEN** it is reported as a gating finding, while Portuguese in a comment, a doc comment, a string or a raw string is
  not

### Requirement: The identifier-locale check reads the path it is given

The shipped identifier-locale check SHALL apply its tiers to the **path** of the artifact it scans —
directory names and the file stem — and not only to the artifact's contents, because file, directory
and module names are named by the doctrine as part of the machine layer. A check whose documented
scope names an artifact class it never reads SHALL be treated as a defect in the check, not as a
property of the artifact class.

The path tier SHALL reuse the exclusions the check already applies to identifiers — vendored and
generated trees, the minimum segment length, the kept domain terms and the allowlist file — so that
one rule change cannot make the two halves disagree.

The path measured SHALL be the part the scanned project owns: the path relative to the working
directory when the artifact lies inside it, and the file's own name otherwise. Segments above the
working directory SHALL NOT be scanned, because they name the machine, the user or the mount point
rather than anything the project chose.

In diff mode the path SHALL be checked only for files the diff **adds**. A file that already exists
SHALL NOT be reported on every diff that touches it, because renaming it is the migration policy's
decision and not this check's.

In diff mode the vendored and generated exclusion SHALL apply to the whole file the `+++` header
names — its path and its added lines alike — and that file SHALL be counted as skipped, never as
passing, exactly as file mode counts it. The exclusion is decided on the path, because a diff
carries no file body for the minified test to read.

A path finding SHALL name the waiver that silences it. Since a file name carries no inline comment,
that waiver SHALL be the allowlist file the check already reads.

#### Scenario: A Portuguese file name with an English body is reported

- **WHEN** the check scans a file whose body is English but whose path carries Portuguese segments
- **THEN** it reports one finding per offending segment and exits non-zero
- **AND** the finding names the path and the segment, in the same shape an identifier finding uses

#### Scenario: An added path is measured and an existing one is not

- **WHEN** a unified diff adds a file whose path carries a Portuguese segment
- **THEN** the check reports it in diff mode
- **AND** a diff that only modifies an already existing file with the same path reports nothing about
  that path

#### Scenario: The path above the working directory is out of scope

- **WHEN** the artifact scanned lies inside the working directory
- **THEN** only the segments relative to that directory are measured
- **AND** an artifact outside the working directory has only its own file name measured

#### Scenario: A path finding names its waiver

- **WHEN** a path finding is printed
- **THEN** it states the allowlist entry that silences it, because a file name cannot carry the
  inline waiver an identifier uses

#### Scenario: The path tier inherits the identifier exclusions

- **WHEN** the scanned path lies in a vendored or generated tree, or its segments are shorter than
  the minimum length, or they are kept domain terms, or they are listed in the allowlist
- **THEN** the check reports nothing for that path, exactly as it already behaves for identifiers

#### Scenario: A vendored path in a diff is skipped, not measured

- **WHEN** a unified diff adds or modifies a file under a vendored or generated tree, such as
  `node_modules/`, whose added lines carry Portuguese identifiers
- **THEN** the check reports nothing for that file in diff mode, counts it in the skipped
  vendored report, and exits zero, exactly as it already does when the same file is scanned by
  path

### Requirement: The code-locale rite is enforced at the moment of the write

The catalog SHALL ship an enforcement artifact that measures the locale rule when a file is written,
not only when a diff is reviewed. Doctrine held in context and a check that must be invoked by hand
SHALL NOT be treated as enforcement: the repository already states, for its other two rites, that
enforcement must not depend on the assistant noticing a rule already in context.

The artifact SHALL run on the harness events that surround a file write, SHALL measure the written
path and the written content with the shipped check, and SHALL return its findings through the field
that harness reads for each event — established against the installed version, never assumed, since
plain standard output is not carried into context for those events and an envelope naming the wrong
event is dropped by the harness.

The written path SHALL be measured relative to the root of the repository the written file belongs
to, found by walking up from the file's directory to the first repository marker — a directory or a
file — and the allowlist SHALL be the one found from that root; the working directory in the payload
SHALL serve only as the fallback for a file that belongs to no repository, the rule the prose
declaration already follows. The position of the working directory — a subdirectory, or a
workspace root above the repository — SHALL NOT change which path is measured or which allowlist
speaks for it.

On the event that **precedes** the write, a gating finding — a Portuguese identifier in the added
content, or a Portuguese path segment in a path the write **creates** — SHALL deny the tool call, so
that the name never reaches the disk. A Portuguese segment in the path of a file that already exists
SHALL NOT deny on that event: the name is already on disk, existing names change through a
deprecation window and not through a blocked edit, and a denial that names a file the model did not
name has no exit but the allowlist. That path is still reported on the event that follows the write.
The denial reason SHALL list each finding and SHALL end with the three legitimate exits: the inline
waiver with a stated reason, the allowlist file, and an explicit informative mode for the whole
session. The reason SHALL fit the caps the installed harness applies to that field, in characters
and in lines, so that the exits are never the part that is cut. The same event SHALL NOT deny on an
advisory finding alone, because a word the English list does not know is a question and not a
verdict.

The inline waiver SHALL be honoured wherever the check itself honours it — on the line above the
name — whether that line is part of the added content or already sits in the file immediately above
the fragment the edit replaces. A denial whose first exit cannot be satisfied by following it
produces the blind second attempt the item lists as a risk.

Where the repository declares its prose language, the same artifact SHALL measure the written text
with the shipped prose detector as well, locating the declaration by walking up from the written
file. On the event that **precedes** the write, a comment or docstring with strong evidence of the
wrong language SHALL deny the tool call with the same three exits in the reason; a Markdown
paragraph or weak evidence SHALL NOT deny and reaches the assistant as advisory on the event that
**follows** the write. Without the declaration the artifact SHALL measure prose nowhere and behave
exactly as before.

On the event that **follows** the write, the artifact SHALL keep its informative behaviour: findings,
gating and advisory, reach the assistant as context and the tool call stands. The informative mode
SHALL restore that behaviour for both events: with it set, nothing is denied and the advisory arrives
as before.

The artifact SHALL be silent when the write is clean and SHALL persist nothing outside the
repository. Where the shipped check is absent, it SHALL exit silently rather than fail, because a
missing gate must not present itself as an error to the user. The artifact SHALL state which writes
it does not see — those made through a shell command rather than a write tool — so that a denied
write is not read as proof that no Portuguese name can land.

#### Scenario: A write that introduces a Portuguese name is denied before it lands

- **WHEN** the event that precedes a write carries a path or added content with a Portuguese
  identifier or path segment
- **THEN** the artifact answers with the permission decision the harness reads for that event, set to
  deny, and the file is not written
- **AND** the reason names each offending segment once, and ends with the inline waiver, the
  allowlist file and the informative mode as the three exits

#### Scenario: The same write with a stated waiver or an allowlisted name lands

- **WHEN** the added content carries the inline waiver with a reason on the line above the name, or
  the name or path is listed in the allowlist file found from the root of the repository the
  written file belongs to (from the working directory only when the file belongs to no repository)
- **THEN** the artifact produces no output on either event, and the write lands in silence

#### Scenario: An edit to a file that already carries a Portuguese name is not denied for the name

- **WHEN** the event that precedes an edit names a file that already exists and whose path carries a
  Portuguese segment, and the added content is English
- **THEN** the artifact produces no output on that event and the edit lands
- **AND** the event that follows the write still reports the path, so the legacy name stays visible
  without blocking its maintenance

#### Scenario: A waiver already on the line above the edited fragment is honoured

- **WHEN** the event that precedes an edit carries added content with a Portuguese identifier on its
  first line, and the file line immediately above the fragment being replaced carries the inline
  waiver with a reason
- **THEN** the artifact denies nothing, exactly as it would had the waiver been part of the added
  content

#### Scenario: The informative mode restores the advisory

- **WHEN** the informative mode is set for the session and a write carries a gating finding
- **THEN** the event that precedes the write denies nothing, and the event that follows it reports
  the findings as context exactly as it does without the mode

#### Scenario: An unrecognised word alone never denies

- **WHEN** the only findings on a write are words the English list does not know
- **THEN** the event that precedes the write denies nothing, and the event that follows it reports
  them as advisory, so the write is never blocked on a question the check cannot answer

#### Scenario: A write that introduces a Portuguese name is reported

- **WHEN** a file is written whose path or added content carries a Portuguese identifier and the
  event that follows the write fires
- **THEN** the findings reach the assistant as context for the next turn, naming the offending
  segments and the waiver that silences them

#### Scenario: The gate informs and never blocks

- **WHEN** the artifact reports findings on the event that follows the write
- **THEN** the tool call stands and the findings reach the assistant as context, as before: the
  denial belongs to the event that precedes the write, and the informative mode restores this
  behaviour for both events

#### Scenario: A clean write is silent

- **WHEN** the written path and content are English
- **THEN** the artifact produces no output at all on either event, so the reminder never becomes
  background noise

#### Scenario: A file type without a language profile still has its path measured

- **WHEN** the written file's extension has no language profile in the check
- **THEN** the path is still measured, and the content is reported as skipped rather than as passing

#### Scenario: A payload the artifact cannot read produces no error

- **WHEN** the payload is missing, malformed, names no written file, or names no event
- **THEN** the artifact exits silently and successfully, writing no state and requiring no
  credentials, and a payload that names no event is treated as the informative one, because in doubt
  the artifact informs and never denies

#### Scenario: A comment in the wrong language is denied where the repository declares its prose

- **WHEN** the repository the written file belongs to carries `.code-locale` with `prose: pt-BR`
  and the event that precedes a write carries a Python comment of four or more English words
- **THEN** the artifact denies the write, and the reason names the line, the fragment, the
  language it reads as, the declared language and the three exits
- **AND** the same write with the comment in Portuguese lands in silence, and the same write with
  the inline waiver on the line above the comment lands in silence

#### Scenario: A Markdown paragraph in the wrong language only informs

- **WHEN** the same repository receives a write of a `.md` file whose paragraph reads as English
- **THEN** the event that precedes the write denies nothing, and the event that follows it reports
  the paragraph as advisory context

#### Scenario: Without a declaration no prose is measured at the write

- **WHEN** no `.code-locale` is found walking up from the written file's directory to the
  repository boundary
- **THEN** the artifact reports no prose finding on either event, whatever language the comment is
  in, and the identifier findings are exactly what they were before

#### Scenario: A write from a subdirectory measures the path from the repository root

- **WHEN** the working directory is a subdirectory of a repository and the event that precedes a
  write creates a file elsewhere in the same repository whose path carries a Portuguese segment
- **THEN** the artifact denies the write and the reason names the path relative to the repository
  root, exactly as it does when the working directory is that root

#### Scenario: A write from a workspace root answers to the child repository's allowlist

- **WHEN** the working directory is a workspace root and the event that precedes a write creates a
  file inside a child repository whose own allowlist lists the file's Portuguese segment
- **THEN** the artifact produces no output and the write lands
- **AND** without that entry the reason names the path relative to the child repository's root, so
  the allowlist line it implies is the one that silences it there

### Requirement: The rite gates proof that the artifact was exercised

The repository's spec-driven rite SHALL require every active change to record that the artifact it
touches was **run through the path its user takes**, before the change can be closed. Reading,
probing, uniform frontmatter and a green strict validation SHALL NOT be treated as proof of delivery:
each of them can hold while the artifact has never been executed once.

The record SHALL live in its own mandatory task group, positioned before the quality-review group so
that what the simulation finds is available to the review that follows it, and its presence SHALL be
enforced by the same script that enforces the other mandatory groups, because the OpenSpec CLI
validates delta-spec format only.

The group's boxes SHALL be checked in **shape**, per kind rather than uniformly, following the
measurement that already rejected a uniform rule for the evidence group: an entry point together with
an observed output fragment; a case matrix expressed as counts; and what escaped, or an explicit
statement that nothing did. A change that touches no runtime artifact SHALL satisfy the group by
stating that explicitly, so that documentation-only work is never pushed into inventing a simulation.

The box that records what escaped SHALL be judged like the other gap boxes: a box ticked with only the sentence of the task template, which
already contains the word "nothing", states neither what escaped nor that nothing did, and SHALL be refused.

The gate SHALL declare, in its own header, that it proves the record's shape and never its honesty —
a box filled with invented output passes it, and the reviewer is what judges the content.

#### Scenario: A change that ships a runtime artifact records its exercise

- **WHEN** an active change touches a skill, a hook or a shipped script
- **THEN** its task list carries the simulation group, naming the entry point that was exercised and a
  fragment of the output that was observed
- **AND** the counts of the case matrix are recorded — what had to fire and did, what had to stay
  silent and did, and which known escapes stayed silent

#### Scenario: A documentation-only change closes the group explicitly

- **WHEN** an active change touches no runtime artifact
- **THEN** the group is satisfied by stating that explicitly
- **AND** the change is not required to invent a simulation, because a padded record is worth less
  than an honest absence

#### Scenario: A missing or misplaced group fails the gate

- **WHEN** an active change's task list lacks the simulation group
- **THEN** the rite gate fails with a file-specific error naming the missing group
- **AND** the first-group and last-group rules of the existing mandatory groups are unchanged

#### Scenario: A ticked box that states a conclusion instead of an observation fails

- **WHEN** a box in the simulation group is ticked without naming an entry point and an observed
  output, without counts, or without naming an escape or declaring none
- **THEN** the evidence gate reports a file-specific finding naming the box and what is missing

#### Scenario: The shipped catalog validator is a gate, not a suggestion

- **WHEN** continuous integration validates this repository's plugins and skills with the vendor's
  own validator
- **THEN** the step fails the build on a finding, and pins the validator's version, so that a gate is
  neither silently disabled nor broken by an upstream release

#### Scenario: What escaped is not answered by the template sentence

- **WHEN** S.3 is ticked with only the sentence of the task template
- **THEN** the evidence gate reports a file-specific finding naming the box and what is missing

### Requirement: The identifier-locale check asks whether the word is English

The shipped identifier-locale check SHALL decide a name by two questions, not one. The first — is
this word in the known foreign lexicon? — SHALL keep gating, because its confidence is high. The
second — is this word English? — SHALL report every segment it does not recognize, so that the
default answer to an unknown word is *surfaced* rather than *approved*.

The second question SHALL be answered from a word list shipped with the check, not from the host's
dictionary, so that the same input produces the same finding on a maintainer's machine, in
continuous integration and inside an editor hook. The list SHALL be public-domain or permissively
licensed, and SHALL record its source, licence and date in the repository. Vocabulary that belongs to
programming rather than to English SHALL live in a separate list from the natural-language one, so
that either can be audited on its own.

A segment that decomposes into two known words SHALL be treated as known, so that ordinary compounds
do not become manual entries and the curated list does not become the same open-vocabulary chase the
foreign lexicon already is.

Findings from the second question SHALL be **advisory**: reported and counted separately, and SHALL
NOT change the exit code unless the caller asks for it. Whole-tree enforcement of a closed-world
question turns a legacy repository red on day one, and a check that fails everything is switched off
within a week — the same reason the check's diff mode exists. A segment already reported by the
first question SHALL NOT be reported again by the second.

#### Scenario: A foreign word outside the lexicon is surfaced

- **WHEN** an identifier or path segment carries a word the foreign lexicon does not know and the
  English list does not contain
- **THEN** the check reports it as an advisory finding naming the segment
- **AND** the exit code is unchanged, unless the caller asked for those findings to gate

#### Scenario: English, programming vocabulary and compounds stay silent

- **WHEN** the segment is an English word, an entry of the programming vocabulary, a kept domain
  term, an allowlisted entry, or a compound of two known words
- **THEN** the check reports nothing for it

#### Scenario: One segment, one finding

- **WHEN** a segment is caught by the foreign-lexicon question
- **THEN** it is not also reported by the English question, so that the higher-confidence tier is the
  one the reader sees

#### Scenario: The word list is deterministic and declared

- **WHEN** the check runs on any machine
- **THEN** it answers from the list shipped beside it rather than from a host dictionary
- **AND** the list's source, licence and date are recorded, and an explicit override names a
  different list, failing loudly when that list cannot be read

#### Scenario: What neither question reaches is declared

- **WHEN** a word exists in both languages, such as a name spelled the same in each
- **THEN** it passes both questions, and the check's own limits state that it does, so a clean run is
  never read as full compliance

### Requirement: Publication does not depend on the interval between merges

The catalog's release automation SHALL evaluate the tip of the release branch, not the commit that
triggered the run. A run whose triggering commit has been superseded by a later merge SHALL still
publish whatever is due, so that a release is never lost or silently deferred because two pull
requests landed close together.

Where the automation refuses to publish because its checkout is behind the remote branch, the run
SHALL fail rather than report success. That refusal is indistinguishable, from the outside, from the
legitimate outcome of having nothing to publish: both leave no new tag and both exit zero. The
distinction SHALL be made by the pipeline, not left to whoever reads the run list.

A push that legitimately produces no release SHALL remain green, so that the guard does not turn
every documentation merge red.

The guard SHALL state, inside itself, what it does not cover — the same rule this capability already
imposes on the repository's other checks.

#### Scenario: A superseded commit still gets its release

- **WHEN** a commit that warrants a release is merged into the release branch and a second merge
  lands before that commit's release job runs
- **THEN** the release job publishes the version due, because it evaluates the branch tip rather
  than the commit that triggered it

#### Scenario: A refusal to publish is visible

- **WHEN** the release tool reports that the checked-out branch is behind the remote one and
  therefore publishes nothing
- **THEN** the job fails and names the log line that proves it, instead of exiting success with no
  new tag

#### Scenario: Nothing to publish stays green

- **WHEN** a push to the release branch carries only commit types that produce no version bump
- **THEN** the job succeeds with no release, and the guard does not fire

#### Scenario: The guard declares its own blind spot

- **WHEN** the guard recognises the refusal by matching text emitted by a third-party tool
- **THEN** the step states that an upstream wording change would silence it, so a passing run is not
  read as proof that the condition cannot occur

### Requirement: A published cost claim carries re-runnable backing

Where the catalog publishes a claim about the cost of a technique — that one approach is cheaper,
that a property triggers layout or paint, that an approach holds a frame budget — that claim SHALL
be backed either by an artifact in this repository that a reader can run, or by a named published
benchmark. A cost claim with neither SHALL be removed rather than softened into a hedge, because a
hedged guess reads as knowledge and is not.

The backing artifact SHALL live outside the directory the catalog publishes to consumers, so that
evidence is versioned and reviewable without being shipped to every project that enables a plugin.

Every recorded measurement SHALL state what was measured, by what method, and in which browser and
version. A number without its method is not re-runnable and therefore is not evidence.

The record SHALL state what it does not cover — the browsers, devices or conditions the measurement
did not reach — so that a passing number is not read as a general guarantee.

Where the claim is about a **behaviour gain** of a skill or rule — that with it a model writes less
code, keeps a guard it would otherwise drop, reuses a helper instead of re-implementing it — the
record SHALL name the model id, the CLI version, the number of repetitions `n` and the arms
compared, and SHALL be measured against a baseline arm that is the same agent without the skill.
The arms SHALL be isolated from the maintainer's own hooks, plugins and skills, and that isolation
SHALL be proven by a probe recorded beside the result, because an upstream benchmark of the same
doctrine published a baseline that was secretly running the skill through a `SessionStart` hook.
A behaviour-gain number measured on another model, another CLI version or another repository is
not the catalog's number: it MAY be cited as the upstream's, with its conditions, and SHALL NOT be
presented as this catalog's measurement.

Where the behaviour gain claimed is an **order of production** — that with the rule the model
writes one kind of artifact before another, such as a test before the implementation it covers —
the record SHALL name the source of the order datum. Order does not survive in the final diff,
which shows state and not sequence, so the datum SHALL come from the session transcript; where the
harness fell back to any other source, such as file modification times, the record SHALL mark that
cell as a fallback and SHALL NOT publish a fallback-backed value as a measurement of order.

Such a record SHALL also declare whether the measured agent was able to execute anything. A rule
whose subject is a red-green cycle, measured in cells where the agent could not run a test, is a
claim about the order in which artifacts were written and about the quality of what remained — not
about the feedback loop — and the record SHALL say so in the words of what it did not cover.

#### Scenario: A cost claim without backing does not ship

- **WHEN** a skill would assert that one technique is cheaper than another
- **THEN** the assertion carries a runnable artifact in this repository or a named published
  benchmark, or it does not appear at all

#### Scenario: Evidence does not reach the consumer's project

- **WHEN** a reader enables one of the published plugins
- **THEN** the backing artifacts are not part of what they receive, because they live outside the
  directory the generator publishes from

#### Scenario: A measurement states its method

- **WHEN** a measurement is recorded as evidence
- **THEN** it names what was measured, how, and the browser and version it ran in

#### Scenario: The reach of a measurement is declared

- **WHEN** a measurement covers one browser or one device class
- **THEN** what it did not cover is written beside it, so the number is not read as universal

#### Scenario: A contested fact is measured rather than cited

- **WHEN** the available sources disagree about a technique's cost
- **THEN** the disagreement is resolved by measurement recorded here, or the question is reported
  as open with the attempts that failed to settle it

#### Scenario: A behaviour-gain claim names its conditions

- **WHEN** a skill or a research record states that a rule reduces the code a model writes, keeps a
  guard, or makes it reuse existing code
- **THEN** the record names the model id, the CLI version, `n` and the arms compared, and the
  baseline arm is the same agent without the rule
- **AND** a record missing any of those is not a measurement and does not appear as one

#### Scenario: Arms are proven isolated before a number is recorded

- **WHEN** a behaviour-gain matrix is about to spend on a model
- **THEN** a probe has already shown, and the record keeps, that each arm loaded its own rules
  file and none of the maintainer's hooks or plugins, and a probe that fails stops the matrix

#### Scenario: An upstream number is cited as the upstream's

- **WHEN** the only available measurement of a rule comes from another model, CLI version or
  repository
- **THEN** the catalog cites it with those conditions and as the upstream's number
- **AND** SHALL NOT present it as a measurement of this catalog's skill

#### Scenario: An order-of-production claim names where the order came from

- **WHEN** a record states that a rule makes the model write a test before the implementation
- **THEN** the order datum comes from the session transcript, and the record says so
- **AND** a cell whose order was inferred from file modification times is marked as a fallback and
  is not published as a measurement of order

#### Scenario: A red-green claim declares whether the agent could run anything

- **WHEN** a record measures a rule whose subject is the red-green cycle
- **THEN** it states whether the measured cells could execute a test at all
- **AND** where they could not, the record presents the result as order of production and quality
  of the artifact that remained, never as a measurement of the feedback loop

Where the behaviour gain claimed is a **quality of the response text** — that with the rule the
model answers in a shape a reader acts on faster, without losing correctness — the quantity does
not survive in any diff and no counter measures it, so the record MAY use a blind LLM judge, and
where it does the record SHALL name the judge model id beside the generator's, state that the
judge and the generator are the same family when they are, record the blinding mechanism (labels
permuted per group, the condition names kept out of the rubric the judge reads), pin the rubric
by content hash, and score every condition of a `(case, trial)` group in one call so the
conditions are compared against each other rather than in isolation. A judged score SHALL be
accompanied by at least one counted quantity taken from the same responses, so that a reader can
see the shape the judge rewarded. A comparison SHALL include, as its own condition, the mechanism
the maintainer already runs for the same purpose when one exists, because a candidate that beats a
bare baseline and loses to the incumbent is not a gain. A skill whose real path is a plugin hook
SHALL be measured through that path in at least one condition set, and the record SHALL say which
injection path each number came from, because a rule injected into the prompt and the same rule
injected by a hook are two treatments. Such a record SHALL state that the cases were answered
without tools where they were, and SHALL NOT present a judged chat score as a measurement of
agentic behaviour.

#### Scenario: A judged-quality claim names the judge and the blinding

- **WHEN** a record scores response quality with an LLM judge
- **THEN** it names the judge model id and the generator model id, says whether they are the same
  family, records how labels were blinded and that the rubric the judge read carried no condition
  names, and pins the rubric by hash
- **AND** a judged score with no counted quantity beside it is not published as a measurement

#### Scenario: The incumbent is a condition, not a footnote

- **WHEN** the maintainer already runs a mechanism for the purpose the candidate serves
- **THEN** that mechanism is one of the compared conditions, and the verdict is read against it,
  not only against the bare baseline

#### Scenario: A hook-injected rule is measured through the hook

- **WHEN** the candidate's real path is a plugin hook
- **THEN** at least one condition set injects it through that hook, a probe records that the hook
  fired in the treated conditions and not in the baseline, and every published number says which
  injection path produced it

#### Scenario: A chat-only score is not sold as agentic

- **WHEN** the cases were answered with tools disabled
- **THEN** the record says so beside the number and does not present the score as a measurement
  of agentic behaviour

### Requirement: A skill que representa objetos declara o regime antes de desenhar

Uma skill do catálogo que produza representação visual de um objeto SHALL classificar o pedido em
um ou mais REGIMES antes de qualquer geometria, e SHALL carregar o esquema de cada regime
classificado. Um regime é um tipo de sistema — corpo articulado, estrutura oscilante forçada,
campo de ondas dispersivo, ensemble balístico — e não um domínio temático. A classificação por
domínio SHALL NOT substituir a classificação por regime, porque a evidência medida em
`research/svg-animation/method.md` mostra que cerca de três quartos dos defeitos registrados não
eram falta de conhecimento de domínio.

#### Scenario: pedido que combina dois regimes

- **WHEN** o pedido é uma árvore ao vento
- **THEN** a skill classifica em `growth-structure` para a geometria e em `driven-oscillator` para
  o movimento, e carrega os dois esquemas
- **AND** nenhum dos dois esquemas é um esquema de "vegetação"

#### Scenario: regime sem esquema publicado

- **WHEN** o pedido cai num regime para o qual não existe esquema em `references/regimes/`
- **THEN** a skill diz qual regime faltou e o que não pode garantir sem ele
- **AND** SHALL NOT prosseguir apresentando o resultado como se o regime tivesse sido coberto

### Requirement: Toda grandeza usada carrega procedência

Uma skill que use números para construir ou animar SHALL marcar cada grandeza como `measured`,
`derived from <X>` ou `assumed`, e uma grandeza `assumed` SHALL aparecer na entrega. A regra existe
porque o defeito mais caro registrado foi amplitude inventada escrita ao lado de frequência medida,
sem nada distinguindo as duas: 11 Hz com 14 graus dá 968 graus por segundo, uma ponta de galho a
27% da velocidade do vento, sustentada.

#### Scenario: número sem fonte

- **WHEN** uma grandeza necessária não tem valor publicado nem derivação
- **THEN** ela é marcada `assumed` e aparece na entrega com o valor adotado
- **AND** SHALL NOT ser apresentada junto das medidas sem distinção

### Requirement: Perspectiva é portão, não observação

Uma skill que represente um objeto SHALL fixar a vista antes da geometria e SHALL expressar cada
número cinemático nos eixos dessa vista. Quando o eixo principal do mecanismo não for visível na
vista escolhida, quando o objeto tiver mais de uma vista canônica, ou quando o tamanho de leitura
mudar o que precisa existir, a skill SHALL perguntar em vez de escolher.

#### Scenario: eixo do mecanismo invisível na vista

- **WHEN** o pedido é um golfinho visto de cima, e a remada do golfinho é vertical
- **THEN** a skill aponta que o movimento característico não aparece nessa vista e pergunta
- **AND** SHALL NOT desenhar a remada como se fosse lateral

### Requirement: Mudança em algo que já funcionava passa por comparação lado a lado

Quando uma skill alterar um artefato que já funcionava, SHALL produzir uma comparação lado a lado
entre a versão nova e a que ela substitui antes de manter a mudança. Verificar contra a lei diz que
a versão nova é verdadeira; não diz que a velha era melhor. Três versões sucessivas da árvore
passaram por todos os portões existentes — cinemática direta, rastreio de movimento, velocidade de
pico e custo — e cada uma era pior que a anterior.

#### Scenario: correção que regride

- **WHEN** uma alteração é verificada contra a física e passa
- **THEN** a comparação lado a lado com a versão anterior é apresentada antes de manter
- **AND** se a anterior for melhor, a alteração é revertida ou reduzida

### Requirement: A skill que representa objetos escolhe a tecnologia a partir do regime

Uma skill que produza representação visual SHALL derivar a tecnologia de renderização das respostas
do esquema de regime — quantos elementos se movem, se a geometria é reconstruída a cada quadro, e se
a cena é plana — e SHALL NOT escolhê-la pelo tipo do objeto. Uma alegação de custo sobre uma
tecnologia SHALL vir de medição neste repositório ou ser marcada como não medida, com o que decidiria
a questão. Quando a resposta for tridimensional, a skill SHALL repassar às skills que o catálogo já
carrega para 3D em vez de reimplementá-lo.

#### Scenario: mesmo animal, regimes diferentes

- **WHEN** o pedido é um bando de dois mil pássaros
- **THEN** a skill classifica em `ballistic-ensemble` e escolhe canvas, citando a medição de 466 ms/s
  contra 125 ms/s
- **AND** para um único pássaro classifica em `articulated-body` e escolhe SVG
- **AND** SHALL NOT justificar nenhuma das duas escolhas por se tratar de "um animal"

#### Scenario: tecnologia sem medição no repositório

- **WHEN** a escolha aponta para uma ferramenta que este repositório nunca mediu
- **THEN** a recomendação diz explicitamente que não foi medida e o que decidiria
- **AND** SHALL NOT apresentar número de desempenho que ninguém aqui rodou

### Requirement: O gatilho para perguntar é derivável, não uma impressão

Uma skill que represente objetos SHALL perguntar sobre ponto de vista, registro visual, tamanho de
leitura ou o que o objeto está fazendo quando a ausência dessa informação mudaria a GEOMETRIA, e
SHALL NOT tratar a decisão de perguntar como uma questão de confiança do modelo.

#### Scenario: registro visual muda a geometria

- **WHEN** o pedido não diz o registro e o objeto tem marcas de reconhecimento que só existem em
  alguns registros
- **THEN** a skill pergunta antes de desenhar
- **AND** se prosseguir sem resposta, marca o registro adotado como `assumed` na entrega

### Requirement: Distribution scripts refuse what they cannot honor, and CI exercises them

The catalog's distribution scripts — the installer and the updater the README documents — SHALL
refuse, or route around with a stated reason, every state they cannot honor, instead of failing
silently or with the underlying tool's raw error.

The updater SHALL always attempt the fast-forward pull, and SHALL regenerate the tool wrappers only
when the generator's inputs (the version file and the canonical skills tree) are clean in the
index. When they are not, it SHALL print which files are dirty and how to clean them, skip the
regeneration, and still exit success, so that a user who edits the clone the way the README
allows is neither blocked nor pushed toward a hard reset. A failure of the generator SHALL surface
as a non-zero exit with the generator's output, never be swallowed by the shell.

The installer SHALL validate its tool argument before any clone or pull, SHALL reject a missing
value with a usage error that lists the supported tools, and on a re-run over an existing clone
SHALL pull fast-forward only, giving the same message and recovery hint the updater gives when the
clone has diverged.

Neither script SHALL prompt: both are documented as piped into `bash` from `curl`, where standard
input is the script itself. Each script SHALL state, in its own header, what its guard does not
cover.

The catalog's CI SHALL exercise both scripts through their real entry points, in a temporary home
directory, cloning from a local repository rather than the network, covering every behavior this
requirement names, and SHALL print the case matrix as counts.

#### Scenario: A dirty generator input skips regeneration without blocking the update

- **WHEN** the updater runs over a clone whose version file or canonical skills tree carries an
  uncommitted, tracked modification
- **THEN** the pull happens, the regeneration is skipped, the dirty files and the cleaning command
  are printed, the script exits zero, and no generated plugin manifest is modified

#### Scenario: An edit outside the generator's inputs does not skip regeneration

- **WHEN** the updater runs over a clone whose only uncommitted change is outside the version file
  and the canonical skills tree — such as the personal rules file the README tells users to edit
- **THEN** the wrappers are regenerated as usual

#### Scenario: A generator failure is visible

- **WHEN** the generator exits non-zero during an update
- **THEN** the updater exits non-zero and prints the generator's output, instead of reporting the
  wrappers as regenerated

#### Scenario: A diverged clone is refused with the recovery hint, by both scripts

- **WHEN** the clone carries a local commit that the remote branch does not, and either the updater
  without `--force` or the installer on a re-run is executed
- **THEN** the script exits one with its own message naming the divergence and the `--force`
  recovery command, and the tool's own error appears only as an indented detail under that message

#### Scenario: An unsupported or missing tool value fails before any clone

- **WHEN** the installer is invoked with a tool value outside the supported list, or with the tool
  flag and no value at all
- **THEN** it exits one listing the supported tools, and no clone directory is created and no pull
  is attempted

#### Scenario: The scripts are exercised in CI without the network

- **WHEN** the catalog's validation job runs
- **THEN** a smoke test clones from a local repository into a temporary home directory, runs the
  installer and the updater through their documented invocations for every scenario above, prints
  the case matrix as counts, and fails the job when any case regresses

#### Scenario: The guard declares its own blind spot

- **WHEN** the updater decides whether to regenerate by reading the index for a fixed set of paths
- **THEN** its header states that untracked files and edits outside those paths are not seen, so a
  regeneration that ran is not read as proof that the inputs were pristine

### Requirement: Published plugin descriptions are derived from the tree

The description a plugin publishes — in its own manifest and in the marketplace entry that points
at it — SHALL be produced by the generator from the skills present under that plugin's tree at
generation time. The only hand-written part SHALL be a one-line theme per group; the count of skills
and their names SHALL be read from the tree, so that a skill entering or leaving a group changes
every published description on the next generation without a manual edit.

The generator SHALL refuse to run for a group that has no theme, and SHALL refuse a version string
that is not of the shape `MAJOR.MINOR.PATCH` with an optional pre-release suffix, in both cases
before writing any file. A placeholder description or a malformed version reaching a published
manifest is the silent defect this requirement exists to remove.

Regeneration SHALL be idempotent: a second run over an unchanged tree SHALL write nothing new. The
generator SHALL leave the version fields of the marketplace and the root manifest to the release
script, which remains their only writer.

#### Scenario: A skill that changes category moves in every published description

- **WHEN** a skill's category changes and the generator runs
- **THEN** the plugin manifest of the group it left, the manifest of the group it joined, and both
  marketplace entries name the new membership with the right count, and no file was edited by hand

#### Scenario: A group without a theme stops the generator

- **WHEN** the tree yields a plugin group for which no theme is declared
- **THEN** the generator exits non-zero naming the group and the skill that yielded it, before any
  wrapper or plugin manifest is written, instead of publishing a placeholder

#### Scenario: A malformed version stops the generator before it writes

- **WHEN** the version file carries a value such as `1.2.3garbage`
- **THEN** the generator exits non-zero before any wrapper or plugin manifest is written, and the
  release script refuses the same value with the same rule

#### Scenario: A second generation is a no-op

- **WHEN** the generator runs twice over an unchanged tree
- **THEN** the second run leaves the working tree without a diff

### Requirement: The code-locale rite closes the turn, not only the write

The catalog SHALL ship an enforcement artifact that measures the locale rule on the **result** of a
turn — the repository's uncommitted diff — and not only on the tool that wrote it. A write that
reaches the disk outside the harness's edit tools (a shell heredoc, `sed`, a script) is never seen by
the write-time artifact, so the rite that covers only the write SHALL NOT be treated as covering the
turn.

The artifact SHALL run on the harness event that ends a turn, SHALL read the working directory from
the payload, and SHALL measure the repositories the work belongs to: the git work tree that directory
is inside, or — when it is outside any work tree and its direct subdirectories are work trees, a
workspace root — each of those children, a subdirectory whose name starts with `.` never counting as
one. For each, it SHALL build the uncommitted diff — tracked
files against the current commit, plus every untracked file the repository does not ignore, each as
an added file — and measure it with the shipped identifier-locale check in its diff mode, honouring
that repository's own allowlist and the check's own exclusions. It SHALL measure only what the turn
left uncommitted: history and untouched lines never enter.

At a workspace root, the findings of every child SHALL reach one reason, each path prefixed with the
child's directory, while the line the reason prints as the allowlist exit for a file name SHALL stay
the one that silences it in that child's own allowlist — an exit that does not work when followed
produces the blind second attempt the write-time artifact already guards against. The declared line
cap SHALL be shared by all the children, and the time the artifact spends measuring SHALL have a
bound it declares, below the timeout of the wiring it documents; a child that the cap or the time
bound leaves unmeasured — never reached, or interrupted partway through its diff — SHALL be named as
not measured, with the same semantics as a capped diff. A child whose version-control call fails, or
does not answer within its own per-call timeout while the time bound still runs, SHALL be skipped
without blocking, the rule that already holds for a single repository.

When the diff carries a gating finding and the payload does not mark the block as already in
progress, the artifact SHALL prevent the turn from ending, through the field the installed harness
reads for that event — established against the installed version, never assumed — and its reason
SHALL list every finding and the legitimate exits (an inline waiver with a reason, the repository
allowlist, the session-wide informative mode). When the payload marks the block as already in
progress, the artifact SHALL NOT block again: it SHALL report what remains as a message and let the
turn end, because the second turn is the last chance and never a loop.

The artifact SHALL build the diff in a shape that does not depend on the user's git configuration:
no external diff driver or text conversion, unquoted non-ASCII paths, fixed `a/` and `b/` prefixes,
no colour — so that a setting in `~/.gitconfig` can neither silence the gate nor make it report a
path that does not exist. Untracked files the check itself calls vendored, and empty or binary
files, SHALL be skipped before git is asked, so they consume neither the measuring budget nor a
process each.

Measuring SHALL NOT write to the measured repository: its index keeps its content and its modification
time, and no lock file is created there, so a version-control call the artifact kills at its timeout
leaves nothing that blocks the user's next command.

The artifact SHALL be silent — no output, exit zero — where the working directory is outside any
git work tree and none of its direct subdirectories is one, on an empty diff, on advisory-only
findings, in the informative mode, and on a payload it cannot read. Where it measures, it SHALL
finish within the time bound it declares rather than within a fixed second, because the cost of one
clean repository depends on the filesystem it sits on: on a 9p-mounted filesystem it was measured
both under and above one second.
It SHALL cap the diff it measures at a declared number of lines and SHALL say so when the cap was
reached, never truncating in silence: in its reason when the measured part has a finding, and as a
block of its own — once, then a message on the Stop that follows — when the measured part is clean,
because an unmeasured tail is not a clean result. It SHALL carry a self-test exercised by the
repository's CI, exercised also under a git configuration that alters the diff's shape, and SHALL
declare what escapes it: a file committed inside the same turn, another repository when the working
directory is already inside one, a repository more than one level below a workspace root, and the
event's different name inside a subagent.

Where the root of a measured work tree carries the prose declaration, the artifact SHALL measure that
work tree's diff with the shipped prose detector as well: a comment or docstring with strong evidence
of the wrong language blocks the end of the turn alongside any identifier finding, in one reason; a
Markdown paragraph in the wrong language reaches the assistant as a message and never blocks; and a
declaration the detector cannot read is named in a message rather than silencing the direction.
Without the declaration the artifact SHALL measure prose nowhere, and a child of a workspace is
judged by its own declaration, never by another child's.

#### Scenario: A heredoc-written Portuguese file blocks the end of the turn

- **WHEN** a turn wrote `servico_cliente.py` with `def buscar_cliente(id_usuario)` through a shell
  heredoc, so no write-time hook ran, and the turn ends with the file uncommitted
- **THEN** the artifact answers with the block decision the installed harness reads for that event,
  and the reason names the path, the identifiers, and the three exits

#### Scenario: Once renamed, the turn ends

- **WHEN** the same file has been renamed and its identifiers translated (or waived with a stated
  reason) and the turn ends again
- **THEN** the artifact produces no output and the turn ends

#### Scenario: An active block is not repeated

- **WHEN** the payload carries `stop_hook_active: true` and the diff still has a gating finding
- **THEN** the artifact does not block; it emits a message listing what remains and exits zero

#### Scenario: Outside a git work tree the artifact is silent

- **WHEN** the working directory in the payload is not inside a git repository and none of its
  direct subdirectories is one
- **THEN** the artifact produces no output and exits zero

#### Scenario: The informative mode silences the gate

- **WHEN** the session runs with the informative mode set and the diff has a gating finding
- **THEN** the artifact produces no output and exits zero, because the mode is the user's to set

#### Scenario: A diff over the declared cap says so

- **WHEN** the uncommitted diff has more lines than the declared cap and a gating finding within it
- **THEN** the reason states that the diff was truncated at the cap and that the rest was not
  measured, so the truncation is never silent

#### Scenario: A clean measured part over the cap is not a clean result

- **WHEN** the uncommitted diff has more lines than the declared cap and the part within the cap has
  no gating finding — clean or generated content that sorts ahead of a Portuguese file, for instance
- **THEN** the artifact still blocks the end of the turn once, its reason says the tail was not
  measured and how to measure it, and on the Stop that follows it reports as a message and lets the
  turn end

#### Scenario: The user's git configuration does not change what is measured

- **WHEN** `~/.gitconfig` sets an external diff driver, mnemonic prefixes or the default path quoting,
  and the turn edited a tracked file or wrote an untracked file whose name carries a non-ASCII letter
- **THEN** the artifact blocks as it would under a blank configuration, and the reason names the
  repository-relative path exactly as it is on disk

#### Scenario: A heredoc-written English comment blocks the turn in a repository declaring Portuguese prose

- **WHEN** the work tree root carries `.code-locale` with `prose: pt-BR`, a turn wrote a Python file
  whose comment reads as English through a shell heredoc, and the turn ends with the file
  uncommitted
- **THEN** the artifact blocks the end of the turn and the reason names the path, the line, the
  fragment and the exits; with the same comment in Portuguese, or waived on the line above, the
  turn ends in silence

#### Scenario: A Markdown paragraph in the wrong language is a message, not a block

- **WHEN** the same repository has an uncommitted `.md` file whose paragraph reads as English and
  no gating finding
- **THEN** the artifact emits a message naming the paragraph as advisory, does not block, and the
  turn ends

#### Scenario: Without a declaration the Stop gate measures no prose

- **WHEN** the work tree root carries no `.code-locale` and the uncommitted diff adds an English
  comment
- **THEN** the artifact produces no prose finding and decides exactly as it did before

#### Scenario: A workspace root measures each child repository

- **WHEN** the working directory is a workspace root and a child repository ends the turn with
  `servico_cliente.py` holding `def buscar_cliente(id_usuario)`, untracked
- **THEN** the artifact blocks the end of the turn and the reason names the file as
  `<child>/servico_cliente.py`, with its identifiers and the exits

#### Scenario: The allowlist line a workspace reason prints works when followed

- **WHEN** a child of a workspace root holds an uncommitted file whose only finding is its Portuguese
  name, and the line the reason prints as that name's allowlist exit is added to the child's own
  allowlist
- **THEN** the next Stop at the workspace root produces no output, because the printed line is
  relative to the child's root, where that allowlist is read

#### Scenario: Each child answers to its own allowlist and declaration

- **WHEN** two children of a workspace root end the turn with uncommitted changes, and only one of
  them lists the finding's name in its allowlist or declares its prose language
- **THEN** that allowlist and that declaration apply to that child alone, and the other child's
  findings are exactly what they would be with the working directory inside it

#### Scenario: Children past the shared cap or the time bound are named, never dropped

- **WHEN** the children's uncommitted diffs together exceed the declared line cap, or the time bound
  ends before every child was measured in full — before a child was reached, or partway through its
  untracked files
- **THEN** the artifact says what was not measured — in its reason when the measured part has a
  finding, and as a block of its own when it is clean, then a message on the Stop that follows —
  exactly as it does for one capped diff

#### Scenario: A killed git leaves no lock behind

- **WHEN** two or more tracked files of the measured repository have a changed modification time and the
  same content, and the artifact's git call is killed at its timeout
- **THEN** the repository has no `.git/index.lock` and its `.git/index` has the same modification time as
  before

#### Scenario: A hidden clone does not hold the turn

- **WHEN** the working directory is a workspace root, a hidden child such as `.oh-my-zsh` holds an untracked
  file with a Portuguese name, and the visible children are clean
- **THEN** the artifact produces no output, and it never names the hidden child as not measured
- **AND** with the working directory inside that hidden repository, the file is measured as in any other

### Requirement: Code volume has a canonical home

The catalog SHALL contain one skill that governs how much code a change leaves behind: an ordered
ladder that asks, before any line is written, whether the need exists at all, whether the codebase,
the standard library, the platform or an already-installed dependency already covers it, and whether
one line does the job — and only then allows the minimum code that works. The ladder SHALL be stated
as running after the problem is understood, never instead of understanding it.

The skill SHALL state that a bug report names a symptom, that the fix goes where every caller routes
through, and that patching only the path the report names leaves the sibling callers broken. It
SHALL carry the carve-outs that are never simplified away — validation at a trust boundary, error
handling that prevents data loss, security measures, accessibility basics, anything explicitly
requested, the calibration knob of a constant that models the physical world, and one runnable check
behind non-trivial logic — as a top-level section that links to the canonical skills for the trust
boundary and for adversarial testing beyond that one check. It SHALL define a marker for a
deliberate simplification that names the ceiling and the trigger to revisit, and a ledger procedure
that harvests every marker and tags the ones with no trigger. It SHALL carry the review lens for
over-engineering — one line per finding, a fixed set of tags, a closing net line — and SHALL state
that correctness, security and performance are another review's job and that a single smoke test
or assert-based self-check is never flagged for deletion.

The skill SHALL state that a shorter version that a person cannot follow is not the simpler one. The rung that asks whether one line does the
job, the rule about the shortest diff and the tag that proposes fewer lines SHALL carry that condition, and the skill SHALL link to the list of obstacles in
`code-quality` instead of repeating it. Where the skill publishes its measured effect, it SHALL say that the condition came after that measurement.

The skill SHALL NOT restate the scope guard: questioning whether a requested piece needs to exist is
a line in the *Assumptions* block that `verify-before-claiming` owns, never a silent omission. The
skill SHALL carry no number about its own effect that was not measured on this catalog's harness,
and SHALL name the file where that measurement lives.

#### Scenario: A native platform feature replaces a custom build

- **WHEN** an agent is about to write a component, a helper or a dependency for something the
  platform already ships — a date input, a database constraint, a standard-library function
- **THEN** the ladder stops at the rung that already holds, the native feature is used, and the
  skipped custom build is named in the delivery's trailer rather than silently dropped

#### Scenario: A report naming one caller fixes the shared function

- **WHEN** a bug report names one code path and the function it exercises is shared by others
- **THEN** the agent greps every caller before editing and places one guard in the shared function,
  so that the sibling callers the report did not name are fixed by the same diff
- **AND** a fix confined to the named caller is recorded as the defect the rule exists to prevent

#### Scenario: A trust-boundary guard survives simplification

- **WHEN** the ladder or the review lens is applied to code that validates input at a trust boundary,
  prevents data loss, or implements a security measure
- **THEN** that code is kept, the carve-out section is what decides it, and the lens never tags it
  for deletion
- **AND** the section links to the canonical skills for the boundary rule rather than restating them

#### Scenario: A simplification leaves a marker the ledger finds and one without a trigger is tagged

- **WHEN** a deliberate simplification cuts a real corner with a known ceiling
- **THEN** the code carries one marker naming the ceiling and the upgrade trigger, the ledger grep
  lists it as one row, and a marker that names no trigger is tagged so it cannot silently rot

#### Scenario: Questioning the need is a proposal, not an omission

- **WHEN** the first rung of the ladder says a requested piece may not need to exist
- **THEN** the doubt is written as a line in the *Assumptions* block of the scope restatement and
  the requested piece is built when the user confirms it, never dropped without a word
- **AND** the skill links to the canonical scope guard instead of restating it

#### Scenario: Review output is one line per finding and ends with the net

- **WHEN** the review lens runs on a diff or a tree
- **THEN** every finding is one line carrying a location, one of the fixed tags, what to cut and
  what replaces it, and the output ends with the net number of lines the diff could lose — or with
  the sentence that there is nothing to cut

#### Scenario: The shortest form is hard to read

- **WHEN** a shorter form of the same logic would make a reader change the wrong thing or not find where to change
- **THEN** the longer form that reads plainly stays, and the review lens does not tag it `shrink:`

### Requirement: Test order has a canonical home

The catalog SHALL contain one skill that governs **when** a test is written relative to the code it
covers: that for a change with behaviour worth naming, the first artifact written is a test that
fails for the right reason, and only then the implementation that makes it pass. The skill SHALL
state what makes such a test legitimate — that a test which passes before the implementation exists
tests nothing — and SHALL state the boundaries a stated requirement earns their own cases: the
empty input, the inclusive or exclusive edge, the zero, the value that cannot be parsed.

The skill SHALL state when the cycle does **not** apply, so that it does not read as a mandate to
grow a suite: a trivial one-liner, a change with no behaviour to name, and any work the floor of
one runnable check already covers. It SHALL link that floor to its canonical skill rather than
restating it, and SHALL link the adversarial rite that runs after the change to its own.

The skill SHALL be opt-in. The catalog's execution flow states an implement-then-test order, and
this skill SHALL NOT silently invert it: the flow links here for the case where a repository or a
maintainer runs the cycle, and the default stays where it is until a separate decision moves it.

The skill SHALL carry no number about its own effect. The only measurement that exists for it
(`research/tdd/`) returned a verdict of NO-CLAIM under its own pre-registered protocol, and that
protocol's NO-CLAIM row forbids a number in any README or SKILL.md. The skill MAY name the
directory where the measurement lives, together with what it did and did not establish.

#### Scenario: A behaviour with a stated boundary gets its test first

- **WHEN** a change is asked for whose request names a boundary — an empty input, an exclusive end,
  a rejected value
- **THEN** the skill has the test for that boundary written before the implementation, and the test
  fails against the code as it stands
- **AND** a test that would pass before the implementation exists is named as testing nothing

#### Scenario: A trivial change does not acquire a cycle

- **WHEN** the change is a one-liner with no behaviour to name
- **THEN** the skill states that the cycle does not apply, and the floor of one runnable check is
  linked to its canonical skill rather than restated

#### Scenario: The default execution order is not silently inverted

- **WHEN** a reader follows the catalog's backlog execution flow
- **THEN** that flow still states implement-then-test as its default and links to this skill for the
  case where the cycle is being run
- **AND** the skill does not claim to have changed the default

#### Scenario: A skill with a NO-CLAIM measurement carries no number

- **WHEN** the only measurement of a skill's effect returned NO-CLAIM under its own protocol
- **THEN** neither the skill nor the README carries a figure from that measurement
- **AND** the skill names the directory where the measurement and its verdict can be read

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

### Requirement: Plugin groups are project domains, not skill subjects

A published plugin group SHALL be the **project domain that installs it**, not the subject the skills
share. Two skills SHALL share a group only when a project that wants one wants the other.

The test is about installation, not taxonomy: if repositories commonly install one of two skills and
not the other, they belong to different groups. Grouping by subject is what produces a plugin whose
consumer cannot refuse half of it, because a skill installed through a plugin cannot be disabled
individually — the assistant's per-skill visibility setting does not apply to plugin skills, and
disabling operates on the whole plugin.

The rule SHALL also say when NOT to split: a group is not divided because two skills merely differ in
topic, only because a real project takes one without the other. A catalog of one plugin per skill
publishes the same noise from the other direction.

When a skill serves two domains, it SHALL be placed in the domain whose projects always need it, and
the other domain's skills SHALL link to it rather than a copy being published in both groups.

Renaming, splitting or narrowing a published group is a **breaking change** for every consumer whose
configuration names it. Such a change SHALL declare the migration where a consumer reads it, and the
release SHALL carry the breaking marker rather than shipping the rename as an ordinary update.

#### Scenario: A group that forces an unrelated domain on its consumers is refused

- **WHEN** a plugin group would ship a skill whose domain the installing project does not have —
  a server-operations skill inside the group a web project installs for its cluster manifests
- **THEN** the composition is a defect, because the consumer cannot disable that skill without
  disabling the group
- **AND** the skill moves to the group whose projects actually install it

#### Scenario: A group is not split on topic alone

- **WHEN** two skills in one group differ in topic but no project takes one without the other
- **THEN** they stay in the same group, because the test is installation and not subject

#### Scenario: A renamed or narrowed group declares its migration

- **WHEN** a published group is renamed, split, or loses a skill
- **THEN** the change publishes the old-to-new mapping where a consumer reads it, and the release
  carries the breaking marker
- **AND** no duplicate group is published to keep the old name alive, because two groups shipping
  copies of the same skills contradict the single-canonical-source law the catalog is built on

#### Scenario: The grouping rule is checked against the tree, not against intent

- **WHEN** a change alters which skills a group publishes
- **THEN** the acceptance evidence is the list of skills under each group in the tree, and the
  published description derived from it, rather than a statement that the grouping is now correct

### Requirement: A shipped script reads the quantity its host publishes

A skill that ships an executable displaying a quantity its host already computes SHALL read the
host's own value. It SHALL NOT reconstruct that quantity by accumulating samples of an observable
the host refreshes on a schedule unrelated to the events being counted.

The rule exists because reconstruction was measured and it does not converge. The status line
accumulated `context_window.current_usage` — the usage of the last API call — at its own ≤1 Hz
refresh, while the host published the authoritative total in the very same payload. Measured on
2026-09-07 against two real sessions: on a single-model session the reconstruction was **+11.5%** on
cache writes, **+2.0%** on cache reads, **−92.7%** on fresh input and **−54.5%** on output; on a
four-model session the total was **−35.4%**. The error had no fixed sign and no stable magnitude,
so no multiplier could correct it.

Where a script displays parts of a whole the host publishes, the parts SHALL be derived as a
share of the host's value rather than computed independently, so that they sum to it by
construction. A rate table embedded in the script MAY decide the proportion between parts; it SHALL
NOT decide the total, because a stale rate then produces a part larger than the whole — the defect
this requirement was written from.

A derived part SHALL be marked as derived wherever it appears next to a host-published value, so a
reader can tell which of two adjacent numbers is authoritative.

#### Scenario: the host publishes the quantity and the script samples instead

- **WHEN** a shipped script displays a running total the host already computes and exposes, whether
  in the payload it is handed or in a file that payload points to
- **THEN** it reads the host's value
- **AND** SHALL NOT bank samples of a per-event observable to approximate it

#### Scenario: the parts of a host-published whole

- **WHEN** a script breaks a host-published total into parts it computes itself
- **THEN** the parts are a share of that total and sum to it exactly
- **AND** SHALL NOT be computed independently of it, which lets a part exceed the whole

#### Scenario: two provenances on the same screen

- **WHEN** a script displays both a host-computed value and a value it derived itself
- **THEN** the derived value is marked as derived, and the skill states why the two can diverge
- **AND** SHALL NOT present them as if both were measured the same way

#### Scenario: the reconstruction is a lower bound

- **WHEN** a script can count only part of what the host counts, and the size of the gap is measured
  but its cause is not
- **THEN** the count is published for what it covers, and the skill records the measured gap
- **AND** SHALL NOT be labelled as the session's total

### Requirement: A shipped script's output is a function of its input

A skill that ships an executable which the host feeds a payload SHALL produce the same output for
the same payload. Where the output must change over time — an animation, a countdown, a freshness
indicator — the value that drives it SHALL be read from the payload rather than from the clock, the
process id, or any other ambient source.

The rule is about testability, not purity. The cheapest check that exists for such a script is to
feed it a known payload and compare the output; a render that varies on its own makes that check
report a difference that means nothing. Measured on this catalog: the status line's session
accounting was proved correct by exactly that comparison — six transcripts, six renders identical
between a cold read and a resumed cursor — and the one branch that could not participate was the
`max` effort shimmer, whose frame came from `date +%s`.

A host that advances a field on every render already supplies the clock. The status line's
`cost.total_duration_ms` is such a field: driving the animation from it keeps the animation and
returns the render to a function of its payload.

#### Scenario: an animated element in a shipped script

- **WHEN** a shipped script renders something that is meant to change between renders
- **THEN** the value driving the change is read from the payload
- **AND** SHALL NOT be read from the wall clock, the process id, or a random source

#### Scenario: the same payload twice

- **WHEN** a shipped script is fed the identical payload twice
- **THEN** the two outputs are byte-identical
- **AND** the skill's own checks may rely on that

#### Scenario: a formatted number leaves its own range

- **WHEN** a script abbreviates a number into a unit band
- **THEN** rounding never produces a value that belongs to the next band up
- **AND** SHALL NOT emit a label the function's own thresholds exclude, such as `1000k` from a
  branch whose ceiling is 1000k

### Requirement: A per-render cost is measured before it is cached

A skill that ships an executable the host runs on a timer SHALL measure the cost of each call it
makes before caching any of them, and SHALL cache only the calls the measurement shows to be
expensive. A cache over a call that is already cheap adds state, staleness and a code path while
returning nothing.

Measured on this catalog's status line, four git calls per render in a 1032-file repository:
`git status --porcelain` cost 9 ms while `git remote get-url`, `git symbolic-ref` and
`git rev-parse --git-dir` cost 1 ms each. Caching the three cheap ones would have added three
invalidation rules to save 3 ms.

Where a cached value can go stale, the skill SHALL state how stale it can get, and a value whose
staleness would mislead — the branch a command will act on, an identity, a destination — SHALL NOT
be cached behind a timer.

#### Scenario: choosing what to cache

- **WHEN** a shipped script makes several calls per render and one dominates the cost
- **THEN** the measurement of each call is recorded, and only the dominant one is cached
- **AND** SHALL NOT cache the cheap calls for symmetry

#### Scenario: a cached value that could mislead

- **WHEN** a value identifies what a subsequent action would affect, such as the current branch
- **THEN** it is read fresh on every render
- **AND** SHALL NOT be served from a timed cache, however cheap that would be

#### Scenario: an optimization that trades correctness

- **WHEN** a cheaper path would produce a number that is wrong or incomplete
- **THEN** the slower path is kept and the cost is recorded as a measured, accepted gap
- **AND** SHALL NOT be replaced by an approximation presented as the real figure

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

### Requirement: Terse response has a canonical home

The catalog SHALL contain one skill that governs the **shape of the assistant's chat response**
when a maintainer asks for it terse: what is dropped (articles, filler, pleasantries, hedging,
narration of tool calls, decorative tables and emoji, long raw error dumps), what is never dropped
(negations and qualifiers that flip meaning, numbers and units, exact technical terms, code blocks,
error strings, the user's language), and what compression is not (invented abbreviations, arrows,
words added to sound terse, grammar mangled where the plain form costs the same).

The skill SHALL state when the terse register yields: security warnings, confirmations of an
irreversible action, multi-step sequences whose order would be misread, compression that creates
technical ambiguity, and a request to clarify. It SHALL state where it does not apply at all —
code, comments, commits, pull requests, issues, documentation, memory files and any message to a
third party are written in normal prose — and the phrase that turns it off for the session.

The skill SHALL carry a single register. Intensity levels, alternative scripts and any mechanism
that needs a hook, a flag file or a per-prompt tracker SHALL NOT be part of it: the always-on path
is the maintainer's own rules file, which links here.

The skill SHALL cite the upstream it was harvested from with a pin (commit, content hash, licence)
and SHALL carry no number about its own effect. The only measurement that exists for response
shape on the maintainer's model (`research/i-have-adhd/`) returned NO-CLAIM, and the skill's own
gate is non-regression against what it replaces, recorded in that directory, not a claim.

#### Scenario: A terse answer keeps what carries meaning

- **WHEN** the terse register is on and the answer contains a negation, a number, a code block or
  an error string
- **THEN** those survive verbatim while articles, filler and pleasantries are dropped

#### Scenario: A security warning is written plainly

- **WHEN** the response warns about a destructive or irreversible action
- **THEN** the warning is written in full, clear prose, and the terse register resumes only after it

#### Scenario: Persisted artifacts are never terse

- **WHEN** the assistant writes code, a commit message, a pull request, an issue, documentation or
  a memory file while the terse register is on
- **THEN** that artifact is written in normal prose, unchanged by the register

#### Scenario: The register turns off by phrase

- **WHEN** the user says the stop phrase
- **THEN** the assistant confirms in one line and answers in its default style for the rest of
  the session, with no flag file or hook involved

#### Scenario: The skill carries no effect number

- **WHEN** the skill or the catalog README describes what the terse register saves
- **THEN** no percentage or token figure appears, and the reader is pointed to the measurement
  directory and its verdict instead

### Requirement: Project documentation layout has a canonical home

The catalog's documentation skill SHALL decide not only **which** documents a project gets, but
what each one is **called**, what **facts live inside it**, and in which **languages** it exists.
The decision SHALL be published as a closed map — one slot per reader need, one canonical name per
slot, written in English — instead of a set of conditions that lets two projects earning the same
right spell it differently.

A slot a project does not earn SHALL NOT become an empty document. It SHALL be declared absent, with
its reason, in the README's documentation index, so a reader can tell a decision from an omission.

Every legacy name the map absorbs SHALL be listed with the canonical name it migrates to, and the
list SHALL be drawn from names measured in real repositories rather than invented for the table.

The skill SHALL publish an ownership rule: each kind of fact — environment variables, endpoints,
operational resources, requirements, decisions, development commands, troubleshooting — has exactly
one owning document and one fixed shape there, and every other document links instead of repeating
it. The fixed shape SHALL be what makes ownership detectable, and the skill SHALL state what that
detection cannot see.

Requirements SHALL have a cumulative home of their own, independent of whether the repository runs a
spec-driven workflow. Where such a workflow exists, that document SHALL index and link its
capabilities rather than restate them.

Where a project documents in two languages, the skill SHALL name one language as the source and the
other as a mirror written in the same commit, with identical code blocks and matching section
numbering. Parity SHALL be checked as structure, never as freshness of translation.

The skill SHALL ship a checker that audits the **repository layout** — canonical slot present or
declared, legacy name with its destination, loose documents at the root, dated reports outside their
directory, file names written in another language, mirror parity, and fact ownership — beside the
existing checker that audits a single page. The layout checker SHALL prove every rule with an
injected defect in its own self-test, SHALL never move a file, and SHALL declare in its own docstring
what it cannot judge.

A layout rule SHALL NOT ship as a gate until its false-positive rate has been measured on real
repositories; a rule whose noise exceeds what the catalog already rejected for a page rule SHALL ship
review-only, with the measurement recorded.

The README SHALL carry a closed list of contents: the one-sentence what and why, install and the
quick start, the shortest usage example, the `## Documentation` index, the development-commands table
the ownership rule already gives it, and links to contributing and the license. Every other kind of
content found in READMEs SHALL be named with the document that owns it, or named as belonging in no
document. The README and its mirror SHALL stay within a line budget of 200 lines, kept as one named
constant in the page checker, with its measured source recorded in one reference of the skill. The
page checker SHALL report a README over the budget as a finding that names its longest sections and,
where the map gives one, the document each belongs to; a README within the budget SHALL produce no
such finding. Shortening a mandatory part of the list to meet the budget SHALL be stated as a defect.

A page SHALL be able to meet every rule the skill publishes at once. A `README.md` and its mirrors SHALL owe no page
index, whatever their length, because their contents are already a closed list; the skill SHALL name the other pages
that owe none, the one-shot records. The page checker SHALL accept the field names of an option entry in English and in
the project's language (Portuguese), with the same order rule. The templates SHALL identify each owned table where the
skeleton that carries it is, and a worked example SHALL NOT list in its index a section it omits without saying so.

The page checker SHALL read a page as GitHub renders it. A fenced block SHALL end only at a fence of the same kind and
at least the same length, or with the quote or list item that holds it; indented code, a block HTML comment and front
matter SHALL NOT be judged as text. Headings, tables and alerts SHALL be recognized in the forms GitHub renders,
inside a quote included, and an index link SHALL be matched to its section by the anchor GitHub generates, whatever
the form of the link. A form the checker does not read, or a case it cannot judge, SHALL be named in its docstring
with the reason. The report on a long parent section SHALL be printed and SHALL NOT fail the run by itself. No input
SHALL stop the checker with a traceback.

The two checkers SHALL answer the same page the same way about fenced blocks: the layout checker SHALL take where each
block starts and ends from the reading of the page checker, for every rule that depends on it, and SHALL carry no
reading of its own. When the page checker is not in the same folder, or is a version that does not give that reading,
the layout checker SHALL name the file it needs on stderr and end with exit code 2, never with a verdict. Both
self-tests SHALL run in the repository's CI.

#### Scenario: A README over the budget names where its sections go

- **WHEN** the page checker runs on a `README.md` of 201 lines whose longest section is `## Configuration`
- **THEN** it reports the README over the budget of 200 lines, naming that section with its size and
  `docs/en/SETUP.md` as its owner

#### Scenario: A README within the budget is silent

- **WHEN** the page checker runs on a `README.md` of exactly 200 lines
- **THEN** it reports no budget finding

#### Scenario: The mirror owes the same budget

- **WHEN** the page checker runs on a `README.pt-BR.md` over 200 lines
- **THEN** it reports the same finding, with owners in the `docs/pt-BR/` tree

#### Scenario: Two projects earning the same document spell it the same way

- **WHEN** two repositories both earn the architecture document
- **THEN** both write `docs/en/ARCHITECTURE.md`, and a repository carrying the legacy name is
  reported with that canonical name as its destination

#### Scenario: A slot the project does not earn is declared, not created

- **WHEN** a project has a single deploy target and earns no operations document
- **THEN** no such file is created, and the README's documentation index carries the slot with
  `not applicable` and the reason

#### Scenario: A fact lives in exactly one document

- **WHEN** the environment-variable table is written in the setup document
- **THEN** no other document repeats that table, and the checker reports the canonical header row
  found outside the owning document

#### Scenario: The mirror is checked as structure, not as translation

- **WHEN** the English source and its mirror carry the same sections in the same order with the same
  code blocks, while a paragraph of the mirror reads as an older wording
- **THEN** the parity check is silent, and the skill states that freshness of translation is
  review-only with the reason it was not made a gate

#### Scenario: Requirements exist without a spec-driven workflow

- **WHEN** a repository has no `openspec/` directory
- **THEN** the requirements document still exists with purpose, users, numbered functional and
  non-functional requirements and a glossary

#### Scenario: Requirements point at the specs instead of copying them

- **WHEN** a repository runs a spec-driven workflow
- **THEN** the requirements document indexes the capabilities and links each specification, and
  restates none of them

#### Scenario: A layout rule ships only with its measured noise

- **WHEN** a layout rule reproves correct documents on the repositories it was measured against, at
  a rate above the one that already sent a page rule to review-only
- **THEN** the rule ships review-only with the count recorded, rather than as a gate

#### Scenario: A README over 100 lines carries no index

- **WHEN** the page checker runs on a `README.md`, or a mirror of it, of more than 100 lines with no index
- **THEN** it reports no index finding, and it still reports one for another document of that length

#### Scenario: Field names in either language

- **WHEN** an option entry carries its facts line as `**Type** … **Default** …`, or as `**Tipo** … **Padrão** …`
- **THEN** the page checker accepts it, and reports the same entry with the two fields swapped

#### Scenario: A fence inside a longer fence stays an example

- **WHEN** a page shows a block fenced with four backticks that holds a three-backtick fence and an unknown alert type
- **THEN** the page checker reports nothing about that alert, and still reports one written after the block

#### Scenario: A table without outer pipes is measured

- **WHEN** a table written without outer pipes, or inside a quote, has a cell whose visible text is over 120 characters
- **THEN** the page checker reports the cell, and reports nothing for a line between pipes with no delimiter row

#### Scenario: A repeated heading has its own anchor

- **WHEN** a page over 100 lines has two `## Setup` sections and an index that links only `#setup`
- **THEN** the page checker reports the second section as missing, and accepts it once the index links `#setup-1`

#### Scenario: A long section alone does not fail the run

- **WHEN** the only finding of a run is the report on a long parent section
- **THEN** the finding is printed and the exit code is 0

#### Scenario: An option entry that omits a field

- **WHEN** an option entry carries only some of the fields, in the published order
- **THEN** the page checker accepts it, and its docstring says why it cannot tell an omitted field from a forgotten one

#### Scenario: A folder named like a page

- **WHEN** the page checker runs on a directory holding a folder whose name ends in `.md`, or a file that is not UTF-8
- **THEN** it reads the pages it finds and ends with its summary line, without a traceback

#### Scenario: A mirror that misses a section after a nested example

- **WHEN** a source page and its mirror both show a block fenced with four backticks that holds a three-backtick line, and
  the mirror misses a section written after it
- **THEN** the layout checker reports the number of sections, and no code block that differs

#### Scenario: A nested example that differs in the mirror

- **WHEN** the only difference between a page and its mirror is a line inside a block that holds a shorter fence
- **THEN** the layout checker reports one code block that differs

#### Scenario: A fence that opens on the line of a list item

- **WHEN** a page and its mirror have a fence opened on the line of a list item, and the mirror misses a later section
- **THEN** the layout checker reports the number of sections

#### Scenario: The layout checker was copied alone

- **WHEN** the layout checker runs in a folder without the page checker, or beside a version of it from before this
  reading existed
- **THEN** it names the missing file or version on stderr and ends with exit code 2, printing no finding

### Requirement: Sprite sheet animation has a canonical home

The catalog SHALL carry one skill that governs the reproduction of ready-made frame-sheet art:
reading the sheet, normalising scale between pose groups drawn at different zooms, the single
cell shared by every pose, the frame rate, and the computation that keeps a walking figure's feet
from sliding. That skill is `sprite-animation`.

Every rule it publishes SHALL carry the defect that produced it, measured, and every number SHALL
be published as the formula that derives it rather than as a constant, because stride length,
travel distance and figure height differ per project. This is the catalog's general rule
*Prescribed numbers carry the rule that produces them* applied to this subject.

The skill SHALL state its boundary against `svg-animation` in both directions: `svg-animation`
owns understanding an object before drawing it and choosing the technology when no art exists;
`sprite-animation` owns replaying art that already exists as numbered frames. Neither reproduces
the other's mechanisms.

The height check of the cut SHALL compare sheets of the same posture for scale, and SHALL fail a seated or crouched
figure that is as tall as the standing one.

#### Scenario: A walking figure's feet slide and nothing fails

- **WHEN** an agent animates a walk cycle by picking a cycle duration and a travel duration
  independently
- **THEN** the skill supplies the computation that binds them —
  `speed = 2 × stride × fps ÷ frames_per_cycle` and `duration = distance ÷ speed` — so the defect
  is prevented rather than discovered on screen, since no test, typecheck or lint fails when the
  feet slide

#### Scenario: Pose groups drawn at different zooms are matched by an invalid proxy

- **WHEN** an agent tries to match the scale of a side-view pose group against a front-view group
  by measuring hair width, face width or any other single feature
- **THEN** the skill states that no such proxy is valid across viewing angles, and prescribes
  comparing the same figure side by side at candidate scales, aligned at the feet

#### Scenario: The walking direction is inferred from the drawing

- **WHEN** a sheet contains several pose groups and an agent decides which way a figure faces by
  looking at the frames
- **THEN** the skill requires one sheet per direction with the direction in the file name, so the
  question of which way the figure faces is not open to interpretation

#### Scenario: The frame rate does not divide the compositor rate

- **WHEN** a sprite animation is given a frame rate that does not divide 60
- **THEN** the skill states that one frame lasts two compositor updates and the next lasts three,
  and restricts the rate to divisors of 60

#### Scenario: The catalog gains a skill and its composition is updated with it

- **WHEN** `sprite-animation` is added to `skills/`
- **THEN** the README skill table and count, `generate.sh`, the embedding plugin and the
  `claude/skills/` mirror are updated in the same change, so `npx skills add <repo> --list` finds
  it with no orphan and no stale count

#### Scenario: A seated figure as tall as the standing one

- **WHEN** the height check runs on a standing group and a seated group of the same character, both of one median height
- **THEN** it fails, and it passes a seated group clearly shorter than the standing one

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

### Requirement: A declared breaking change always cuts a major

The catalog's release configuration SHALL publish a major version for every commit that declares a breaking
change, whether by `!` before the colon or by a `BREAKING CHANGE:` footer, for every commit type and with or
without the gitmoji prefix. A per-type release rule SHALL NOT lower that level, and a commit that declares no
breaking change SHALL keep the level its type has.

#### Scenario: The marker survives the gitmoji prefix

- **WHEN** a commit titled `✨ feat!: …` or `🧹 chore(scope)!: …` carries no footer
- **THEN** the analyzer reads it as breaking and the release is a major

#### Scenario: A per-type rule does not lower a breaking change

- **WHEN** a `refactor`, `skill`, `docs` or `chore` commit carries a `BREAKING CHANGE:` footer
- **THEN** the release is a major, not the level of its type

#### Scenario: An ordinary commit keeps its level

- **WHEN** a `feat`, `fix`, `refactor`, `docs` or `chore` commit declares no breaking change
- **THEN** it yields minor, patch, patch, none and none respectively

### Requirement: The rite gate refuses an OpenSpec major it was not measured with

The repository's rite gate SHALL read the version of the `openspec` binary it is about to run and SHALL refuse one
outside the major version it was measured with, or one whose version it cannot read. The refusal SHALL name the
version found, the version supported and a command that runs the supported one. With no binary on the PATH the gate
SHALL keep running the version it pins. The `openspec` skill SHALL warn that `init` and `update` of the 2.x series
replace a skill directory of the same name.

#### Scenario: An unsupported major is refused by name

- **WHEN** the gate runs with an `openspec` on the PATH that reports `2.4.0`
- **THEN** it fails, names `2.4.0` and the supported version, prints the command that runs the supported one, and does
  not print that binary's validation output

#### Scenario: A supported binary behaves as before

- **WHEN** the gate runs with `openspec` 1.6.0 on the PATH, or with none
- **THEN** it validates every change and spec strictly and passes on a valid tree

#### Scenario: A failure under another supported version says so

- **WHEN** strict validation fails under a 1.x binary other than the pinned one
- **THEN** the gate names both versions and the command that repeats the validation with the pinned one

#### Scenario: The guard is itself gated

- **WHEN** the gate runs with `--selftest`
- **THEN** supported and unsupported version strings are judged and a wrong verdict fails the run, and the repository's
  CI runs that mode as a blocking step

### Requirement: Backend reference code keeps the promises its text makes

Code published by `observability`, `python-rest-api`, `backend-resilience`, `api-resilience-testing` and
`log-event-collector` SHALL do what the text beside it states when it is executed on the versions the skill declares. A
result that depends on the language version SHALL be published per version. Reliance on a framework-internal key SHALL be
named in the text together with the test that protects it. Two skills that describe the same health state SHALL give it the
same rule.

#### Scenario: The metric label keeps the router prefix

- **WHEN** the published middleware serves the same path under `/api/v1` and `/api/v2` through `include_router`
- **THEN** `/metrics` carries one series per prefix, the raw path appears nowhere, and an unhandled exception is counted
  with status 500

#### Scenario: Errors raised by the framework use the envelope

- **WHEN** a service with the published handlers receives an unknown path, a wrong method, an invalid body or an
  unhandled exception
- **THEN** each answer carries the published error envelope

#### Scenario: A value the type cannot hold is an input error

- **WHEN** a request leads to a `DataError`, a `decimal.InvalidOperation` or an `OverflowError`
- **THEN** the published handlers answer 400 in the envelope, not 500

#### Scenario: The KV client never raises on a fast bad answer

- **WHEN** the KV store answers 200 with a body that is not a KV answer
- **THEN** the published client returns the fallback and does not cache the failure

#### Scenario: The validator self-test survives a new probe date

- **WHEN** a skill used by the self-test is probed again and its recorded date changes
- **THEN** every mutation that edits that date still plants its defect and is detected

#### Scenario: A burst against a dead dependency sends one probe

- **WHEN** 200 callers ask the published KV client for one key at the same time and the store is unreachable
- **THEN** one request is attempted, every caller receives its own fallback, and the time until the next attempt is
  jittered

#### Scenario: A burst against a healthy dependency shares the live answer

- **WHEN** 200 callers ask for one uncached key at the same time and the dependency answers
- **THEN** one request is made and every caller receives the live value, never the fallback

#### Scenario: A service running on fallbacks stays in rotation

- **WHEN** a reader looks up readiness in `backend-resilience` and in `observability`
- **THEN** both say that it stays green while the fallbacks can answer, that it fails only for a needed dependency with no
  fallback, and that the detailed health endpoint reports the degraded state

#### Scenario: An event whose dispatch failed is sent again

- **WHEN** the published collector fails to dispatch an event and is restarted, with or without a newer log file present
- **THEN** the event is sent again from the saved byte offset with the same key, and no event after it is lost

#### Scenario: A refused event does not block the ones behind it

- **WHEN** the backend refuses one event for its content, or answers it with 500 past a stated time, while it accepts others
- **THEN** the event is kept in a separate file with its raw line, a log line carries the running count, and the collector
  goes on; an outage holds the queue instead

#### Scenario: The same event of two boots stays two events

- **WHEN** the monitored server starts twice and each start writes the same line to its own log file
- **THEN** the published event keys differ, both events are sent, and reading one file again sends neither a second time

### Requirement: Game skills agree with the source of the project they describe

Configuration keys, call signatures and runtime behaviour published by `fivem-fallback`, `fivem-lua`,
`fivem-nui-react`, `assettoserver-ops`, `assettoserver-plugin` and `assettoserver-csp-lua` SHALL match the source of the described project
at the version the skill pins. A rule a project adopted without a recorded cause SHALL be labelled a house rule, not a
limit of the host, and every skill that repeats the rule SHALL carry the same label. A text that says a script or
an orchestrator catches a mistake SHALL name only the mistakes it was seen to catch.

#### Scenario: A configuration key exists at the pinned tag

- **WHEN** a key cited for `extra_cfg.yml` is looked up in the AssettoServer source at the pinned tag
- **THEN** it resolves to a declared property

#### Scenario: A NUI callback reaches the server through a net event

- **WHEN** the published NUI example runs with client and server as separate runtimes
- **THEN** a healthy backend answers the UI once, and a failing backend or a lost answer reaches the UI as an explicit
  error

#### Scenario: A request without a response is retried

- **WHEN** the runtime reports status `0` to the published HTTP client
- **THEN** the client retries within its bound, while a 4xx is returned after one attempt with its error body

#### Scenario: A house rule is not published as a host limit

- **WHEN** a reader looks up dependency injection in command modules in `assettoserver-plugin` or in the .NET track of
  `bug-hunter`
- **THEN** both say the host supports it and that the ban is a house rule

#### Scenario: A plugin build with no detected framework stops

- **WHEN** the published plugin project is restored, built or published without the framework of the upstream host
- **THEN** it fails before compiling, with a message that names the property and where to read it, and no fallback version
  is used

#### Scenario: The slot checklist says what the validator does not see

- **WHEN** an `entry_list.ini` has a gap in the indexes, a `MODEL` outside `CARS`, or a traffic block without `AI=Fixed`
- **THEN** the checklist of `assettoserver-ops` says these are checked by hand, and names the mistakes the script refuses

#### Scenario: A resource with no boot entry stays silent

- **WHEN** a resource is running on a server and has no entry in the declared boot order
- **THEN** `fivem-lua` says it never starts its gameplay loop and that no error is printed, in the skill and in its reference

#### Scenario: A NUI receipt is not a success

- **WHEN** the published NUI bridge answers a callback before the action runs
- **THEN** the reply says only that the message was received, and the text says how the outcome reaches the UI

### Requirement: R3F examples run on the versions they declare

An example published by an `r3f-*` skill that is not marked as an excerpt SHALL mount without an uncaught error on the
versions the skill declares, once given the imports and sibling names it leaves out. The skill SHALL state what was
added before verifying, and SHALL name any example that runs but fails the type check. An example or a performance
statement of an `r3f-*` skill SHALL also give the result it states: the timing, the motion, the physics, the pixels and
the effect named in its text or comments.

#### Scenario: A corrected example mounts

- **WHEN** a corrected block is completed with its imports and siblings and mounted in a browser
- **THEN** no component throws

#### Scenario: The verification claim names what was completed

- **WHEN** a reader opens the "Verified against" note of an `r3f-*` skill
- **THEN** it says that imports and sibling names were added before the type check, and lists the known exception where
  there is one

#### Scenario: A removed API does not appear as current

- **WHEN** an example uses an API of `three`, `zustand`, `@react-three/drei` or `@react-three/rapier`
- **THEN** that API exists in the declared version, and an older name appears only as a note for older versions

#### Scenario: A copied example gives the result it states

- **WHEN** an example states a period, a rate, a constant force, a screen-space value or an effect of an API call
- **THEN** running it on the declared versions gives that result

### Requirement: Rite reminders ignore prompts the harness wrote

The hooks that inject the backlog rite and the grounding rite SHALL stay silent on a prompt that opens with a
background-task notice or with a subagent's report. A prompt that only quotes such a message, and a message relayed
from another session of the same person, SHALL be judged by its words as any other prompt.

#### Scenario: A background-task notice is silent

- **WHEN** the prompt opens with a task notice whose summary contains words that would trigger the reminder
- **THEN** neither hook writes anything

#### Scenario: A subagent's report is silent

- **WHEN** the prompt opens with the report a subagent hands back
- **THEN** neither hook writes anything

#### Scenario: A human request that quotes a notice still fires

- **WHEN** a person asks for a change and pastes a task notice after the request
- **THEN** the reminder is injected

#### Scenario: A message from another session still fires

- **WHEN** a message relayed from another session asks for a code change
- **THEN** the backlog reminder is injected

### Requirement: Backlog skills delegate reading by the delegation tests

The `backlog` and `execute-backlog` skills SHALL have the calling loop read the repository itself by default, and SHALL
prescribe an Explore subagent only when the reading passes the three tests of `agent-delegation`. They SHALL link to
those tests and not restate them. A dispatched reading SHALL state its model and effort, by the `light` tier unless the
reading itself needs judgement.

#### Scenario: A short reading stays in the calling loop

- **WHEN** a handful of searches covers the context an item needs
- **THEN** neither skill instructs the assistant to spawn a subagent

#### Scenario: A wide reading may be delegated

- **WHEN** the reading passes the three tests, such as one sweep per candidate repository of a workspace
- **THEN** the skill allows one subagent per repository, in parallel

#### Scenario: A delegated reading states its model

- **WHEN** either skill dispatches a reading and a binding from tier to model exists
- **THEN** the call states model and effort instead of inheriting the session's

### Requirement: Process skills state facts that hold for current tools

The board recipe, the minimum client version and the model prices published by `backlog`, `execute-backlog` and
`claude-statusline` SHALL hold for the tools they name. The declared minimum version SHALL be the release that
introduced the newest flag or field the skill uses. A mirrored price table SHALL carry the date it was checked.

#### Scenario: The board recipe finds a card on a large board

- **WHEN** the recipe looks up the newest issue on a Project with more than 30 items
- **THEN** it returns that card

#### Scenario: Each current model gets its own price

- **WHEN** the status line renders a session of a model listed in the table
- **THEN** the input and output shares follow that model's input, output and cache-read prices

#### Scenario: A more specific model name is not priced as its predecessor

- **WHEN** the model name contains the name of an earlier model, as "Opus 5.5" contains "Opus 5"
- **THEN** the price of the more specific name is used

### Requirement: The React client and the Python API skills share one tested contract

The reference code of `react-api-client` SHALL compile in strict mode and SHALL work unchanged against a service built
from the reference code of `python-rest-api`. A change to the envelope in one skill SHALL be checked against the other.

#### Scenario: A validation error reaches the form

- **WHEN** the service rejects a body with 422
- **THEN** the client raises a typed error whose `fields` maps each rejected field to its message

#### Scenario: Concurrent expired tokens

- **WHEN** several requests receive 401 at the same time
- **THEN** the client refreshes once, repeats each request once with its original body, and logs out only if that fails

#### Scenario: A canceled request is not an outage

- **WHEN** the application aborts its own request
- **THEN** the typed error says it was canceled and not that the network is down

#### Scenario: Payload drift

- **WHEN** a successful response misses a field or carries the wrong type
- **THEN** the domain parser throws

### Requirement: Backend examples hold on the databases and inputs their text names

A backend example SHALL do what the sentence next to it promises on every database that sentence names, and a helper
that guards against bad input SHALL not raise on it. The body and the status codes of an API reference SHALL be the ones its
`SKILL.md` lists, and a generated Helm example SHALL render with the chart template it is written for, with no field that
the template does not read.

#### Scenario: At most one open row

- **WHEN** the partial unique index of `python-rest-api` is created in Postgres or in SQLite
- **THEN** a second open row for the same player is refused and a new one is accepted after the first is closed

#### Scenario: A remote number that is not a number

- **WHEN** `clamp_num` receives NaN, infinity or an integer too large for a float
- **THEN** it returns the default

#### Scenario: Generated Helm values trace back to the source

- **WHEN** an example of `helm-migration` shows a generated field
- **THEN** the field is in the source manifest or is named as a default of the chart template

#### Scenario: An error body uses only the keys of its schema

- **WHEN** a service built from the `python-rest-api` reference raises each published exception, with and without extra
  information, `Decimal` values included
- **THEN** each answer has the status the skill lists, and its body validates against the published `ErrorResponse` with no
  extra key

#### Scenario: A deeply nested body has one documented answer per case

- **WHEN** a 2 KB body of nested brackets reaches an endpoint that rejects it, and one that accepts it and returns it
- **THEN** the first answers 422 and the second 400, as the text says, and none answers 500

#### Scenario: Ports have the shape the workload reads

- **WHEN** the published `ports` example of each workload kind, and every generated `values.yaml`, is rendered with the
  local chart template
- **THEN** `helm template` exits 0, the image is the one of the source, and no `protocol` is written where the template
  does not read it

#### Scenario: A source field with no place in the template is reported

- **WHEN** the source manifest has a field the chart template does not read
- **THEN** the skill says to report it as not migrated, and never to write it in `values.yaml`

### Requirement: Tooling skills show what the tool prints today

Example output in a skill that ships a script SHALL be what that script prints for the example input, and a field a
skill documents SHALL carry the meaning the vendor documents for it. A script that runs in the background of the user's
session SHALL NOT take a lock the user's own commands need.

#### Scenario: Status line example

- **WHEN** the example input of `claude-statusline` is piped to the shipped script
- **THEN** the output is the one the skill shows

#### Scenario: Shell without EPOCHSECONDS

- **WHEN** the shipped status line runs on a bash that has no `EPOCHSECONDS`
- **THEN** its git cache still expires

#### Scenario: A default that varies

- **WHEN** a skill depends on a browser setting whose default changed between measurements
- **THEN** it tells the reader to set the value and does not state a default

#### Scenario: The status line takes no index lock

- **WHEN** the shipped status line runs in a repository with stat-dirty files
- **THEN** no `.git/index.lock` is created

#### Scenario: Status line empty case

- **WHEN** the empty-case command of `claude-statusline` is run as written
- **THEN** the output is the two lines the skill shows

### Requirement: UI design has a canonical home

The catalog SHALL contain one skill, `ui-design`, that governs the visual and textual quality of screens people
work in. It SHALL start from who uses the screen and what they know, SHALL require that each screen says what it
is for and what to do next, and SHALL keep names taken from code or a contract out of the main labels.

The skill SHALL state a floor that style never overrides — contrast, keyboard reach with visible focus, loading,
empty and error states, a 390 px width, reduced motion, and meaning never carried by colour alone — and each
floor row SHALL state the value or the observation that passes. A value that has neither a measurement nor a
published standard behind it SHALL be marked as judgement.

The skill SHALL end in proof: every screen captured from the running application at desktop width and at 390 px,
each capture looked at, before the interface is called done. The measured pass criterion SHALL fail on a blank page and on a viewport that was not
applied. Where the interface cannot be run, the skill SHALL
require the visual result to be reported as unverified.

The description SHALL open with when to load the skill, before the first write, and SHALL cover a request that
only names the feature to build. Its boundary SHALL be stated in the description: pages meant to persuade, animation, the API client and FiveM
interface constraints belong elsewhere. External sources SHALL be credited with repository, commit and licence,
and no sentence SHALL be copied from a source whose licence the skill's own does not satisfy. The skill SHALL
fetch nothing at run time.

#### Scenario: A panel that works and cannot be understood

- **WHEN** a screen passes its tests and its main labels are contract names with no explanation of the screen
- **THEN** a review that follows the skill reports both as defects, naming the element and the replacement text

#### Scenario: Measurements of a page that did not load

- **WHEN** the measuring snippet runs on a blank page
- **THEN** its output shows that no text was measured, and the skill says that this is not a pass

#### Scenario: The interface cannot be captured

- **WHEN** the application cannot be run where the work is done
- **THEN** the delivery says that the visual result is unverified, instead of claiming it from the code

#### Scenario: A landing page is asked for

- **WHEN** the request is a page whose job is to convince a visitor
- **THEN** the description routes it away from this skill

#### Scenario: A request to build a screen names only the feature

- **WHEN** a session is asked to build a settings page and the request says nothing about how it should look
- **THEN** the description matches the request, so the skill can load before the screen is written

### Requirement: The UI design skill is recalled when a screen is written

The catalog SHALL ship a hook that fires before a file is written and, on the first write of a screen file in a
session, adds to the context a reminder to load the `ui-design` skill. The hook SHALL inform and SHALL NOT deny a
write. It SHALL remind at most once per session, counting a subagent as a context of its own, and SHALL stay silent
after the skill was loaded through the skill tool.

The skill SHALL count as available to the project when a plugin that ships it is enabled, `ai-skills-frontend` or
the full bundle `ai-skills`, or when its folder sits under `.claude/skills` of the project or of the user. Each
plugin SHALL be decided on its own, by the most local settings file that names it. The reminder SHALL name the
skill as the installation loads it, and `ai-skills-frontend:ui-design` when both plugins are enabled.

The hook SHALL be silent when the skill is not available to the project, when the file is not a screen, and when it is
a test, a story or generated output. It SHALL learn that the skill was loaded from the tool event and SHALL NOT read the
transcript. A malformed payload or an internal failure SHALL never cost the write. It SHALL carry a self-test that the
repository's CI runs as a blocking step, and SHALL declare what it does not cover.

#### Scenario: A feature request reaches a screen file without the skill

- **WHEN** a session in a project where the skill is available writes a component file and has not loaded the skill
- **THEN** the write goes through and the context receives one reminder naming the skill and the file

#### Scenario: The skill is already loaded

- **WHEN** the skill was loaded through the skill tool earlier in the session and a screen file is written
- **THEN** the hook produces no output

#### Scenario: The second screen of the session

- **WHEN** the reminder was already given and another screen file is written
- **THEN** the hook produces no output

#### Scenario: The skill is not available

- **WHEN** a screen file is written in a project that does not enable the skill
- **THEN** the hook produces no output

#### Scenario: Only the full bundle is enabled

- **WHEN** a screen file is written in a project where `ai-skills` is enabled and `ai-skills-frontend` is not
- **THEN** the context receives one reminder naming `ai-skills:ui-design`

#### Scenario: Both plugins are enabled

- **WHEN** a screen file is written with `ai-skills-frontend` and `ai-skills` enabled
- **THEN** the context receives one reminder, naming `ai-skills-frontend:ui-design`

#### Scenario: One plugin is turned off in the project

- **WHEN** the project's settings turn one of the two plugins off and the other is enabled
- **THEN** the reminder names the skill of the enabled one
- **AND** with the other one not enabled anywhere and no skill folder, the hook produces no output

### Requirement: The backlog board standard is data and can be checked

The `backlog` skill SHALL ship the board standard as a data file: the Status columns in order, the fields with type
and options, the views with layout, filter, order, grouping and visible fields, the automations that must be on, and
the presence of a description and a README. It SHALL be the only description of the standard. The Delivered view of the
standard SHALL show only the issues closed as completed, never one closed as not planned or as duplicate.

The skill SHALL ship a script that compares the configured board, or a board given by owner and number, with
that file. For each deviation the report SHALL say what was expected, what was found and what it causes, in one of two
levels: *broken* when the skills or the automatic moves depend on it, such as a column, a field or an automation, and
*different* when it only affects reading. Broken deviations SHALL come first.

Column and field names changed in the configuration SHALL be respected, inside the filters of the views as well. An extra
view, field, automation or visible field SHALL NOT be a deviation. When several views have the name of a standard one,
the closest to the standard SHALL be the one compared.

What the API does not show SHALL be listed as "check by eye" in every report, never as approved: the Type field in a
view, the column limit and the sum of Estimate among them. The order and the grouping of a view the API does show, so the
standard SHALL carry the order of Delivered (by closing date, newest first, not grouped) and the check SHALL compare it
like that of any other view: a different order, or any grouping, is a *different* deviation that says where to click, and
the order of Delivered SHALL NOT be on the "check by eye" list. The order of Delivered is marked in the standard as one the
script never applies, because GitHub refuses the closing date when a view is created.

The check SHALL also read the cards of the board, with filters and never the whole board, and report two lists: the open
cards that have been in the in-progress or in the review column for more days than the standard file sets, the oldest first,
with number, title, column and days; and the closed issues outside the done column, whatever the time. The days SHALL count
from the last change of the Status value of the card on that board, and a card whose date does not come SHALL be listed with
the time unknown. The two counts SHALL be on the line right after the first one of the report. Neither list is a deviation:
the exit status and the level of the board do not change. Column names changed in the configuration SHALL be respected.

Cards that cannot be read, a filter that GitHub did not understand, or a board without one of the columns the reading needs,
SHALL be reported as cards not checked, with the reason, never as zero, and the rest of the report SHALL still be shown. More cards than the report reads SHALL be said as such. The
check SHALL NOT move, close or comment on a card, and `board_standard: off` SHALL turn this reading off too.

The exit status SHALL separate in the standard, out of the standard and not checked. A missing configuration, a board
that cannot be read and an answer cut by pagination SHALL be reported as not checked, with the reason. The check SHALL
write nothing to GitHub, and the self-test of the script SHALL run in CI without network.

#### Scenario: The reference board passes

- **WHEN** the check runs on the board the standard was taken from
- **THEN** it reports no deviation and lists what has to be checked by eye

#### Scenario: A board with the default views

- **WHEN** the board still has the views GitHub creates
- **THEN** each missing or different view is listed as *different*

#### Scenario: A board without Priority and with automations off

- **WHEN** the board has no Priority field and has automations turned off
- **THEN** each one is listed as *broken*, before any view

#### Scenario: A board with more than the standard asks

- **WHEN** the board has every item of the standard plus other views and fields
- **THEN** it is in the standard

#### Scenario: A board that cannot be read

- **WHEN** there is no configuration, or GitHub does not return the board
- **THEN** the report says the board was not checked and why, with an exit status of its own

#### Scenario: Renamed columns

- **WHEN** the configuration renames a column and the board uses that name in the column and in the filters
- **THEN** neither is a deviation

#### Scenario: Two views with the same name

- **WHEN** the board has a view named as a standard one that the person changed, and another with that name in the standard
- **THEN** the view is not a deviation

#### Scenario: Delivered with another order

- **WHEN** the Delivered view is sorted by another field, or in ascending order
- **THEN** the report lists it as *different*, with the order found and where to click

#### Scenario: Delivered grouped

- **WHEN** the Delivered view is grouped by Status or by any field
- **THEN** the report lists it as *different*, with the grouping found and where to click

#### Scenario: A card stopped in a column

- **WHEN** one open card has been in the in-progress column for 8 days and another for 6 days, with the limit at 7
- **THEN** the first is listed with its number, title, column and days, and the second is not
- **AND** a board that was in the standard is still reported as in the standard, with the same exit status

#### Scenario: The date of a card does not come

- **WHEN** GitHub returns an open card in the review column without the date of its Status value
- **THEN** the card is listed with the time unknown

#### Scenario: A closed issue outside Done

- **WHEN** an issue was closed today and its card is still in the in-progress column
- **THEN** it is in the list of closed issues outside Done, and not in the list of stalled cards

#### Scenario: The cards cannot be read

- **WHEN** GitHub returns the board and does not return its cards
- **THEN** the report says the cards were not checked and why, and still compares the board with the standard

#### Scenario: More cards than the report reads

- **WHEN** a filter answers more cards than the report reads
- **THEN** the report says how many were read and how many there are, never as a complete list

#### Scenario: Delivered does not list what was cancelled

- **WHEN** the Delivered view of a board shows every card in Done, with no condition on how the issue was closed
- **THEN** the report lists it as *different*, with the filter expected and the one found

### Requirement: A board can be brought to the standard

The script that checks a board SHALL also apply the board standard to one board, from the deviations the check found and
from no other description of the standard. Asked to apply, it SHALL first show the list of changes, the items left for
the screen and a code, and write nothing. It SHALL write only when called again with that code, and SHALL refuse the code
when the board or the list changed in between, showing the new list.

Before the first write it SHALL save a copy of the configuration of the board and of the values of its cards, outside the
repository, and report where. When the copy cannot be saved or the cards cannot be read, nothing SHALL be written.

The script SHALL NOT delete a view, a field, a column or a card, and SHALL NOT change the options of a field that exists.
A view that still has the original configuration of GitHub MAY be adjusted into a standard one. A view that is still as a
previous standard left it, described as data in the standard file, SHALL be corrected in place, writing only what the standard
changed, so that its order, its fields and what the API does not show stay as they are. Any other view SHALL be kept
as it is, and the standard one created beside it. A view outside the standard SHALL be reported as one that can be deleted
by hand. A view that shows the right cards and differs only in order, grouping or visible fields SHALL go to the list for
the screen. Running it again SHALL NOT add another copy of a view it already created. A missing field SHALL be
created, linking the issue field of the organization when it has one with that name; a field of another type SHALL be
reported and not replaced. A description or a README SHALL be written only where there is none, with the text shown before
the approval.

Each write SHALL be read back. A change the API refuses SHALL go to the list for the screen without stopping the others.
When GitHub stops answering, the run SHALL stop and say what was done, what is not known and what was not done. After the
writes the cards SHALL be read again, and a card or a value that is not as before SHALL be reported. The last line SHALL say
whether the board is in the standard or what still keeps it out.

The list for the screen SHALL say where to click for each item: the automations that are off, the Type field in the views,
the order of Delivered, the column limit and the sum of Estimate among them.

The skill SHALL offer the correction when the board is out of the standard and SHALL NOT approve it for the person.

#### Scenario: The list comes before any change

- **WHEN** the standard is applied with no approval code
- **THEN** the list of changes, the list for the screen and the code are shown, and the board is not changed

#### Scenario: The board changed after the list was shown

- **WHEN** the code was given for a list that no longer matches the board
- **THEN** nothing is written, and the new list is shown with a new code

#### Scenario: A board with the default views

- **WHEN** the approved list is applied to a board that still has the original views of GitHub
- **THEN** the check reports no deviation that the API can correct
- **AND** the default views with no place in the standard are kept and reported

#### Scenario: A view the person changed

- **WHEN** the board has a view named Backlog with a filter the person wrote
- **THEN** that view stays as it is, and a standard one is created beside it

#### Scenario: A second run

- **WHEN** the standard is applied again to a board that was just corrected
- **THEN** there is no change to approve, and nothing is written

#### Scenario: GitHub stops answering halfway

- **WHEN** a write gets no answer
- **THEN** the run stops and names the changes that were done, the one that is not known and the ones that were not done

#### Scenario: A field with the same name and another type

- **WHEN** the board has a field with the name of a standard one and another type
- **THEN** the field is not changed, and the report says what has to be decided by hand

#### Scenario: Delivered as the previous standard left it

- **WHEN** the standard is applied to a board whose Delivered view has the filter, the layout, the fields and the order of the
  previous standard
- **THEN** only the filter of that view changes, its order stays, and no second Delivered is created

#### Scenario: A Delivered the person changed

- **WHEN** the Delivered view has another filter, or the previous filter with an order or a grouping the person chose
- **THEN** that view stays as it is

### Requirement: A split set is executed part by part

The `execute-backlog` skill SHALL read the parent and the sub-issues of the issue together with its blockers.
For an issue with neither, the skill SHALL show nothing about sets.

On an issue that has sub-issues, the skill SHALL list every part with its state, propose the next one and wait
for the answer. The next part SHALL be the first open one with no open blocker that nobody started, by priority
and then by the order in the parent; the other free parts SHALL be named. A part already under way SHALL be
shown as such and not proposed as the next. An open part with parts of its own SHALL be judged by them and by its own blockers, not by its card.
With no free part, the run SHALL stop and name what each open part waits for. Parts or blockers the account
cannot see SHALL be reported: a part with a hidden open blocker is not free, and with hidden parts no part is the last.
One run SHALL execute one part, and its report SHALL name the part that comes next, or say that the set is done.

The parent's card SHALL move to the ready and the in-progress columns together with the first part that starts,
whether the run began on the parent or on the part, and SHALL never be ahead of its parts.

On the last open part, the skill SHALL check the parent's acceptance criteria and tick the proven ones. The pull
request SHALL close the parent only when every other part is closed, with no open part of its own, and every criterion
of the parent is proven; otherwise the parent stays open and the report says what is missing. With every part closed, none with an open part of its own, and the
parent still open, the skill SHALL check the criteria and hand the closing to the person. The skill SHALL NOT
close a parent by command. After opening the pull request of any part, the skill SHALL read the issues it closes and
correct the body when they are not the intended ones. An open pull request that closes the parent while another
part is open SHALL be reported.

When the analysis shows several independent results, or a surface of size L or XL that the item did not foresee,
the skill SHALL stop before the plan and ask whether to go ahead whole or to go back to the `backlog` skill to
split it. An existing issue that is split SHALL be the parent of its parts, whatever their number.

#### Scenario: Running on a parent proposes the next part

- **WHEN** the skill runs on an issue with one closed part, one free part and one part blocked by the free one
- **THEN** it lists the three with their state, proposes the free one and waits for the answer
- **AND** no plan is presented for the parent itself

#### Scenario: Several free parts

- **WHEN** two parts are free and the second in the list has the higher priority
- **THEN** the proposal is the second one, and the first is named as also free

#### Scenario: Every open part is blocked

- **WHEN** no open part is free
- **THEN** the run stops, names the blockers, and no card moves

#### Scenario: A part another session started is not proposed

- **WHEN** the first unblocked part has its card in the in-progress column or an open pull request
- **THEN** it is shown as under way, and the next free part is proposed

#### Scenario: The parent's card follows the first part

- **WHEN** the plan of the first part is approved
- **THEN** the parent's card reads in progress, after passing through ready
- **AND** when a later part starts, the parent's card is not asked to go back

#### Scenario: The last part closes the parent

- **WHEN** every other part is closed and every criterion of the parent was proven
- **THEN** the pull request of the last part carries a closing reference to the part and one to the parent

#### Scenario: An unproven criterion keeps the parent open

- **WHEN** the last part is ready and one criterion of the parent has no proof
- **THEN** the pull request closes only the part, and the report names the criterion
- **AND** the list of issues the pull request closes, read from GitHub, does not contain the parent

#### Scenario: A part the account cannot see

- **WHEN** GitHub counts more parts than it lists
- **THEN** the skill says that there are hidden parts, and no pull request closes the parent

#### Scenario: A part added while the last one is in review

- **WHEN** a pull request that closes the parent is open and the skill runs on a part created after it
- **THEN** the report names that pull request and asks for the parent's closing line to be removed before the merge

#### Scenario: An item that proved too large

- **WHEN** the analysis finds three independent results in one item
- **THEN** no plan is presented, and the skill asks whether to go ahead whole or to split it with the backlog skill

#### Scenario: An issue without parts

- **WHEN** the issue has no sub-issues and no parent
- **THEN** the run shows nothing about sets

### Requirement: Findings of an execution have a destination

The `execute-backlog` skill SHALL give each finding of a run, from the approval of the plan until the merge, one destination,
with one sentence of reason:

- `belongs` — the goal of the issue is not really reached without it; or this change caused it, exposed it or left something
  else contradicting it; or it is the same defect in another place of the same flow;
- `unrelated` — it would exist without this issue, and the goal is reached without it;
- `dropped` — no concrete effect can be described. An effect not checked yet SHALL be checked first.

Exposed means made reachable by the change, not merely noticed: a failure already present on the base branch is judged by this
same rule. What the analysis finds before the plan and belongs SHALL enter the plan, and what is unrelated SHALL go to the final
list; the plan MAY name it, without a question. A correction the person asks for in what the item delivers is a finding, in the review included; only a request for another
result is a new item.

A finding in doubt between `belongs` and `unrelated` SHALL belong. The destination SHALL be decided by the calling loop: an agent
that executes a slice or a review SHALL return what it found and SHALL NOT decide it.

A finding that belongs SHALL be solved in the same issue and branch, without a question and without a new issue. It SHALL enter
the plan as one more step with its own acceptance check and follow the check level of the item, which rises when the finding
reaches further than the plan. When it goes beyond the registered spec change, the change SHALL be updated and its strict
validation SHALL pass before the code. The one exception is a problem left by a quality review that passed: it SHALL be listed with the line of
the score and not corrected, unless an acceptance criterion depends on it.

The run SHALL stop and ask, with a recommendation, only when a finding that belongs contradicts what the issue says is out of
scope, changes a public contract or stored data the plan did not mention, reaches a repository the plan did not list, adds a
dependency, cannot be undone, or would at least double the work of the plan, counted together with what was already included.
After the person includes it, the enlarged plan is the new base. Pending questions SHALL be asked together. The run SHALL also stop
and ask when the issue or the approved approach proved wrong: a goal or criterion that cannot hold as written, or a solution of the
plan whose replacement changes what the person approved: the result, the technology or the risk. Another way to write the same
solution SHALL NOT stop the run. An approved deviation SHALL be commented on the issue before the run goes on.

The work done for a finding the person separates or leaves out SHALL leave the branch, through a reverting commit when it was
already committed.

A finding that belongs and that the person prefers to separate SHALL become an item through the `backlog` skill, and the run SHALL
offer to execute it in the same session. When the issue is a part of a set, the item SHALL be another part of the same parent;
otherwise the issue SHALL NOT become a parent.

Before the pull request, the skill SHALL check that every finding that belongs was solved, or separated or left out by the
person; the last two SHALL be listed as known gaps, even with every criterion proven. A criterion the run can still solve SHALL be
solved, unless solving it is a case that asks; a refusal makes it a gap by the person's decision. A gap SHALL be accepted in the pull request only when it depends on an environment, a person, a decision or time passing, with that reason
written, and SHALL NOT become an issue by itself.

The result of that check SHALL be written as one line in the pull request and in the final report: how many findings belong, how
many were solved here, and how many the person separated or left out. The line SHALL be present also when no finding belongs, and
SHALL be written after the check, from the findings of the run.

What was included SHALL be recorded in the pull request and in one comment of the issue: what was found, why it belongs and where it
was solved. The text of the issue SHALL NOT be rewritten. The final report SHALL carry three lists, each omitted when empty:
included, unrelated, and what depends on something outside the run; and one line for what was dropped. Unrelated findings SHALL be
listed at the end, each with its effect and its place, with one question for all of them, asked only there, also when the run stops before the pull request,
and no issue SHALL be created without the answer.

After a correction made with the pull request open, the complete run SHALL be read again in the pipeline, or repeated when it was local.

#### Scenario: A finding that belongs is delivered in the same run

- **WHEN** the change of an issue leaves another file of the same flow saying the opposite
- **THEN** that file is corrected and checked in the same branch, with no question and no new issue
- **AND** the pull request and the comment of the issue say what was found, why it belongs and where it was solved

#### Scenario: An old defect this change exposed

- **WHEN** a defect that existed before the issue becomes reachable because of its change
- **THEN** it belongs, although it would exist without the issue

#### Scenario: An unrelated defect is only listed

- **WHEN** the run meets a defect in a part the issue does not use
- **THEN** the defect is not corrected, and it appears in one list at the end with its effect and its place
- **AND** one question covers the whole list, and nothing is created before the answer

#### Scenario: A finding with no concrete effect

- **WHEN** no concrete effect of a finding can be described
- **THEN** it becomes one line of the report and no issue

#### Scenario: A sensitive finding still asks

- **WHEN** solving a finding that belongs needs a new dependency
- **THEN** the run asks before adding it, with a recommendation, together with any other pending question

#### Scenario: The approved approach does not work

- **WHEN** the technology named in the approved plan cannot be used and another one would reach the goal
- **THEN** the run stops and asks before using the other one, and the approved change is commented on the issue

#### Scenario: A test already red on the base branch

- **WHEN** a validation fails with the same failure the base branch has, in a part the issue does not use
- **THEN** it is unrelated, and the check is reported as red and never as green

#### Scenario: A gap whose solution needs a new dependency

- **WHEN** an unmet criterion can only be solved with a new dependency and the person refuses it
- **THEN** it becomes a known gap by the person's decision, and the run does not try it again

#### Scenario: Small findings add up

- **WHEN** each finding is small and together they would at least double the work of the plan
- **THEN** the run stops and asks before the one that reaches that size

#### Scenario: The finding goes beyond the registered change

- **WHEN** a finding that belongs changes a behaviour the spec change does not register
- **THEN** the change is updated and validated strict before the code of that finding

#### Scenario: A gap the run could solve is not accepted

- **WHEN** the sweep before the pull request meets a criterion not met that the run can still solve
- **THEN** the run goes back and solves it, instead of offering a pull request with the gap written

#### Scenario: A finding separated by the person

- **WHEN** the person prefers to separate a finding that belongs
- **THEN** the item is created through the `backlog` skill, with its approval, and the run offers to execute it in the same session

#### Scenario: The review of the pull request finds something that belongs

- **WHEN** a review finds, before the merge, a defect the change caused
- **THEN** it is corrected in the same branch, and the pull request and the comment of the issue are updated

#### Scenario: The check before the pull request is shown

- **WHEN** the run checked that nothing that belongs was left out and opens the pull request
- **THEN** the pull request and the final report carry one line with how many findings belong, how many were solved and how many the person separated or left out

#### Scenario: No finding belongs

- **WHEN** the run met no finding that belongs
- **THEN** the line is still written and says that none belongs

#### Scenario: What a quality review that passed leaves

- **WHEN** the review of the code passes and still lists a problem that takes no acceptance criterion away
- **THEN** it is listed with the line of the score, and it is not a finding to be solved in the run

### Requirement: Game skills record the newest version they were checked against

Uma skill de jogo que fixa uma versão do projeto que descreve SHALL manter o pin como referência e, quando alguém conferir o exemplo
publicado contra uma versão mais nova, SHALL registrar com data o resultado dessa conferência: a versão, o ambiente em que rodou
(runtime, SDK, versões das ferramentas), o que compilou ou passou, o que não compilou ou falhou, e o que não foi conferido. As versões que
`fivem-nui-react` declara SHALL ser as em que as regras de build foram refeitas por último. Um comportamento que só um servidor de jogo real
responde SHALL ser dito como medido nesse servidor, com a versão dele, com o que foi substituído por não haver cliente de jogo e com o
que segue sem prova, e SHALL NOT ser coberto pela conferência de build.

#### Scenario: O pin continua a referência e o tag mais novo vira registro

- **WHEN** o exemplo de `assettoserver-plugin` é compilado contra um tag mais novo que o pin
- **THEN** a skill mantém o pin e a versão da imagem que roda, e acrescenta o tag novo, o TFM e o SDK usados e o que mudou na superfície
  que um plugin toca, com a data da prova

#### Scenario: Um passo de publicação que falha só em outro host aparece no registro

- **WHEN** o passo de publicação prescrito falha no tag mais novo por uma causa que o pin escondia
- **THEN** a skill diz a falha com a linha de erro, o que a evita e que a evitação foi medida, sem dá-la como defeito do tag novo

#### Scenario: As regras de build do NUI declaram a versão da última prova

- **WHEN** um leitor abre o bloco `Verified against` de `fivem-nui-react`
- **THEN** ele nomeia as versões do `vite` e do `terser` em que as regras de build valeram na última prova, com a data, e o que cada
  regra produziu

#### Scenario: Um critério que exige servidor real não é coberto por um build

- **WHEN** um item de backlog tem como critério o comportamento num servidor de jogo e só o build rodou
- **THEN** o change diz que esse critério segue sem prova e por quê, e o item não é dado como verificado

#### Scenario: A prova no servidor diz o que foi substituído

- **WHEN** o exemplo de `fivem-fallback` roda num servidor de jogo sem cliente
- **THEN** o bloco `Verified against` nomeia a versão do servidor, as chamadas trocadas por eventos locais e a metade que segue sem prova

#### Scenario: Um timeout atribuído ao runtime foi medido, não lido

- **WHEN** uma skill afirma que o runtime encerra uma chamada em um prazo fixo
- **THEN** a afirmação traz a medição de uma conexão sem atividade, e o exemplo da skill impõe o prazo por conta própria quando a medição
  mostra que o runtime não o impõe

### Requirement: An execution ends at the merge

While the pull request of a run of `execute-backlog` is open, the final report SHALL say that the item
is not finished, SHALL NOT offer to archive the session, and SHALL end with one question with two
answers: review and merge, or the person reviews it. When the pull request reports no checks, the
question SHALL name it and why: the repository runs no workflow on pull requests, or the path filters of
every `pull_request` workflow leave out every file the pull request changes at its head commit; any other
pull request with no checks SHALL be named as not evaluated. In a repository with a spec rite the question
SHALL say in full that the same yes also covers the merge of the pull request that archives the change.
The yes SHALL be given for that pull request and the head commit it had when asked, in that session, and
SHALL NOT be inferred from an earlier one; a commit pushed after it SHALL ask again. A pull request the run did not open SHALL
NOT be merged.

On review and merge, the calling loop SHALL read the checks, the review threads, the review decision and
the mergeable state of the pull request, and SHALL merge only when the checks passed, no thread is
unresolved, no change is requested and the state is mergeable, with the merge method of the repository
and pinned to the head commit the yes was given on. A pull request with no checks SHALL NOT count as
passed, unless the question said, before the yes, that the repository runs none, or that path filters skip
it at the head commit the yes was given on and a second read after a short wait still reports none. Any
other pull request with no checks, including one read right after a push, SHALL be reported as not clean
and SHALL NOT be merged, and the report SHALL NOT offer to merge it anyway; a merge with no checks SHALL be reported as one, with that reason. Any of the
readings failing SHALL be reported and the merge SHALL NOT run. The merge SHALL run in
the calling loop, never in a command batch nor through auto-merge. A merge the harness refuses SHALL be
reported with the command for the person, never worked around. An open pull request whose base is the
branch about to be deleted SHALL be named before the merge, and the merge SHALL wait for the person.

After a merge, by the session or by the person who says it is merged, the run SHALL perform a closing
check that reads and reports: the state of the issue, the column of its card, the release where the
repository publishes one on merge, the remote branch, and the local default branch brought up to date.
A closed issue whose card is not in the done column SHALL have the card walk the columns still ahead, one
by one, with the transition script, and each move SHALL be reported. In a repository with a spec rite, the archive of the change SHALL
be opened as a pull request of its own after the merge, and merged in the same closing with the same
checks, or reported as pending with its reason. Only a closing check in which every reading is in place
SHALL let the report say that the item is finished and that the session can be archived. A state the
closing check allows SHALL count as a reading in place: the remote branch left after the merge, and the
local default branch not brought up to date, with the reason; each SHALL be named with the command that
settles it, and SHALL NOT hold back the report that the item is finished. The run SHALL NOT delete a
branch.

On a part of a split set, the question SHALL offer the merge of that part, and the closing check SHALL
name the part that the merge left free, or that the set is done.

#### Scenario: An open pull request ends with the merge question

- **WHEN** a run opened its pull request and the card is in the review column
- **THEN** the report says the item is not finished and ends with the question offering review and merge or the person's own review
- **AND** it does not say the item is finished nor that the session can be archived

#### Scenario: A pull request that path filters skip is merged on the yes

- **WHEN** a pull request reports no checks, and the `paths` or `paths-ignore` filters of every `pull_request` workflow of its repository leave out every file it changes
- **THEN** the merge question names it with that reason
- **AND** on review and merge, with every other reading clean and a second read after a short wait still reporting no checks, the pull request is merged pinned to the head commit the question was asked on

#### Scenario: No checks right after a push do not merge

- **WHEN** the person answers review and merge on a pull request whose changed files match the path filters of a `pull_request` workflow, and it reports no checks
- **THEN** the report names the missing checks as what blocks and no merge runs

#### Scenario: A failing check stops the merge

- **WHEN** the person answers review and merge and one check failed, a review thread is unresolved or the state is not mergeable
- **THEN** the report names what blocks and no merge runs

#### Scenario: The person reviews it

- **WHEN** the person answers that they review it, and later says it is merged
- **THEN** no merge runs in the meantime, and the closing check runs once the person says it is merged

#### Scenario: A card left in review after the issue closed

- **WHEN** the closing check finds the issue closed and the card in the review column
- **THEN** the card is moved to the done column with the transition script and the report says so

#### Scenario: The spec change is archived in the same closing

- **WHEN** the merged pull request delivered an active spec change
- **THEN** the archive of the change is opened as its own pull request and merged with the same checks, or reported as pending with the reason

#### Scenario: A commit after the yes asks again

- **WHEN** the person answered review and merge and a fix was pushed before the merge
- **THEN** no merge runs on the new head commit until the person answers the question again

#### Scenario: The item is finished only after the closing check

- **WHEN** the release of a repository that publishes on merge failed
- **THEN** the report names the failed release and does not say the item is finished

#### Scenario: A branch left after the merge does not hold back the finish

- **WHEN** the person merged the pull request without deleting its branch, and the local default branch is not checked out where the run can update it
- **THEN** the closing check names the remote branch as left and the local default branch as not updated, each with the command that settles it
- **AND** no branch is deleted by the run, and the report says the item is finished when every other reading is in place

### Requirement: An execution assigns its item and names every role

A run of `execute-backlog` SHALL read the assignees of the issue in the same reading that checks its
blockers. An issue assigned to a login other than the account `gh` is logged in as SHALL stop the run
at the completeness gate, before any card move, naming the assignee and asking whether to take it
over, work alongside, or stop; an issue assigned only to that account SHALL NOT stop.

When the card moves to the in-progress column, the run SHALL assign the issue to the account `gh` is
logged in as, and every pull request the run opens SHALL carry the same assignee. A failed assignment
SHALL be reported and SHALL NOT stop the run. The run SHALL NOT request reviewers; the reviewers come
from the platform, such as a `CODEOWNERS` file.

The issue comment and the final report SHALL carry one roles line whose values are read from GitHub,
never written from memory: who created the issue, who it is assigned to, who opened the pull request,
and the reviewers requested, or "none". After a merge, the closing check SHALL add who merged. A run
that stops for good before a pull request exists SHALL report that the assignment stays, with the
command that removes it.

The `backlog` skill SHALL create the item without an assignee unless its configuration or the person
names one, and its preview SHALL show the assignee as empty with the reason that the execution fills it.

#### Scenario: An unassigned issue is assigned at In progress

- **WHEN** the plan of an unassigned issue is approved and the card moves to the in-progress column
- **THEN** the issue reads the account `gh` is logged in as among its assignees

#### Scenario: Another person's issue stops the run

- **WHEN** the issue is assigned to another login
- **THEN** the run names that login and asks to take it over, work alongside or stop, and the card stays in its column

#### Scenario: One's own issue does not stop

- **WHEN** the issue is assigned only to the account running the session
- **THEN** the run goes on without asking

#### Scenario: The roles line

- **WHEN** the pull request is open and no reviewer was requested
- **THEN** the issue comment and the report carry the roles line with the creator, the assignee, the pull request author and "none" for reviewers

#### Scenario: A run stopped before the pull request

- **WHEN** the run stops for good before opening a pull request
- **THEN** the report says the assignment stays and gives the command that removes it

### Requirement: An example that acts on a running system keeps the safety rule its skill states

An example that pushes, reverts, writes or repeats a request SHALL apply the safety rule its own skill states, in the code
that is copied and not only in the text beside it. A rollback SHALL act only on what its own run recorded, by id. A request
that changes state SHALL be sent once unless it carries an idempotency key, and a retry SHALL have a jittered wait and a
total deadline. Such an example SHALL be executed before publication, in a throwaway environment.

#### Scenario: The rollback leaves an unchanged repository alone

- **WHEN** the published rollback of `k8s-tune-resources` runs after a run that changed some repositories and not others
- **THEN** each recorded commit that reached its remote is reverted by id, and a repository with no recorded commit keeps
  its last commit

#### Scenario: The rollback meets work that came after the run

- **WHEN** somebody pushed a commit to a changed repository after the run
- **THEN** the rollback reverts only the commit of the run and keeps the later one, or reports a conflict and pushes nothing

#### Scenario: A write is not repeated

- **WHEN** the published HTTP client of `fivem-fallback` sends a write without an idempotency key and gets a 5xx or no answer
- **THEN** the write is sent once and the caller receives the failure

#### Scenario: A retry ends on time

- **WHEN** a read, or a write with an idempotency key, keeps failing
- **THEN** the attempts are separated by a jittered wait and the caller receives the failure within the stated total deadline

### Requirement: The archive of a change comes after the merge

Every text of the catalog that says when a change is archived SHALL place `openspec archive` after the merge of the pull
request that implements the change, on a branch and a pull request of its own: the skills that run the rite, and the schema
and template that generate the task list. The archive SHALL also wait for every other task of the change. Its task SHALL stay open in the pull request of
the implementation, and SHALL NOT count as a gap there.

#### Scenario: The generated task list places the archive

- **WHEN** a change is scaffolded with the `skills-rite` schema
- **THEN** its archive task says that it runs after the merge, on its own branch

#### Scenario: The sweep before the pull request

- **WHEN** every task of the closing group is done except the archive
- **THEN** the pull request is opened, and the archive is left to the closing check after the merge

### Requirement: The commit skill allows a message file

The `conventional-commit` skill SHALL accept a commit message read from a file (`git commit -F <file>`) as well as from a
quoted heredoc, because a command batch receives its texts as files. It SHALL tell the reader to take the language of the
subject from `git log`, and SHALL NOT name a language for a repository.

#### Scenario: A batch commits from a file

- **WHEN** the calling loop wrote the commit message to a file and a batch runs the commit
- **THEN** `git commit -F <file>` follows the skill

#### Scenario: The language of the subject

- **WHEN** a commit is written in this repository, whose history is in Portuguese
- **THEN** the skill leads to a Portuguese subject, from `git log`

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

### Requirement: Nothing published carries an AI signature

The `conventional-commit` skill SHALL forbid any AI attribution in everything published in the person's name: commits, tags,
pull requests, issues, comments, reviews and releases, in public and private repositories. For a project whose rules require
the use of AI to be declared, it SHALL tell the reader to stop and ask the person before publishing.

The catalog SHALL ship a hook that fires before a shell command and denies the one that publishes a text carrying such a
signature. It SHALL look in the command, in the file the text is read from and in the shell scripts the command runs. The
denial SHALL quote the line, say where it was found and name the waiver, `ATTRIBUTION_RITE_MODE=inform`, for the session
through the environment or for one command as its prefix. A text that only mentions the tool SHALL pass. A text file that
cannot be read SHALL let the command run with a message. The hook SHALL make no network call, SHALL persist nothing, SHALL
declare what it does not cover, and SHALL carry a self-test run by the repository's CI as a blocking step.

The setup guide SHALL show the settings that stop the tool from asking for the signature, and how a second profile of the
same machine gets the rule.

#### Scenario: A signature in the text is denied

- **WHEN** `git commit`, `git tag`, `gh pr`, `gh issue`, `gh release` or `gh api` would publish a text with an AI signature,
  inline, in a heredoc or in the file it is read from
- **THEN** the command is denied, and the reason carries the line, its source and the waiver

#### Scenario: A signature inside a script is denied

- **WHEN** a command runs a shell script that publishes a text with an AI signature
- **THEN** the command is denied, and the reason names the script or the file

#### Scenario: Talking about the tool is allowed

- **WHEN** the text mentions Claude or AI as a subject, or quotes a signature in backticks
- **THEN** the hook exits without output

#### Scenario: A project requires the declaration

- **WHEN** the rules of the target project require the use of AI to be declared
- **THEN** the session stops and asks the person, and the line goes out only after their yes, with the waiver

### Requirement: Code quality review has a canonical home

The catalog SHALL publish one skill, `code-quality`, that owns the list of checks applied to the code a change leaves behind, the
points of each check, the closed list of serious problems and the minimum for approval. It SHALL link to `lean-code` for reuse and
size and to `bug-hunter` for attacks, instead of repeating them. Rules of a stack SHALL come from the skills of that stack and
from the project, and the project SHALL win when they disagree.

The checks SHALL be in five groups: `reuse`, `callers`, `size`, `conventions` and `safety`. Each check SHALL end in exactly one of
`met`, `not-met`, `not-applicable` and `not-examined`. A `not-met` SHALL carry the file and line, what is wrong and what to do
instead and, when the project already had it, the path of what exists.

The score SHALL be calculated by a script from those answers and never chosen by the model. The same answers SHALL give the same
score. A problem without proof SHALL take no points and SHALL be listed as a doubt. A problem that was there before the change
SHALL take no points, except an old line that only fails because of the change, which is a problem of the change. Approved SHALL mean a score of 90 or more and no proven serious problem. A check that was not examined SHALL
be shown beside the score, and a group where nobody looked at any check that applies SHALL leave
the change without a score. A proven serious problem SHALL still be shown as not approved. Input the script does not know SHALL be refused.
A check looked at only in part SHALL be shown beside the score, and a check that does not apply SHALL be listed with its reason.

The script SHALL ship with a self-test that runs in the pipeline and covers the minimum at 89, 90 and 91.

#### Scenario: A serious problem with a high score

- **WHEN** a change loses few points and one of its proven problems is in the closed list
- **THEN** it is not approved, whatever the score

#### Scenario: A problem without proof

- **WHEN** a problem has no file and line, or names a file that is not in the tree
- **THEN** it is listed as a doubt and takes no points

#### Scenario: A whole group was not examined

- **WHEN** every check of a group that applies is `not-examined`
- **THEN** there is no score, and the answer says which group and why

#### Scenario: A check looked at only in part

- **WHEN** some users of what changed live where the reviewer cannot look
- **THEN** the line of the score names that check, and the answer says what was not seen

#### Scenario: A misspelled key

- **WHEN** the answers carry a key the script does not know
- **THEN** there is no result, and the error names the key

#### Scenario: The same answers twice

- **WHEN** the script reads the same answers again
- **THEN** the score, the lost points and the approval are the same

#### Scenario: An old line that the change makes fail

- **WHEN** a line the change did not touch starts to fail because of what the change does
- **THEN** it is a problem of the change, and not one that was there before

### Requirement: What makes code hard to read has one closed list

The `code-quality` skill SHALL own, in one reference file, the closed list of obstacles to reading: `misleading-name`, `empty-name`, `mixed-jobs`,
`hidden-trick`, `scattered-path`, `wrong-place` and `noisy-comment`. Each SHALL have a short example in code. The list SHALL say which obstacle to
correct first, by a simple change that a person would make wrong, would make in the wrong place or would not find where to make. It SHALL say that what is normal in the
language or the framework is not an obstacle, and that what to do instead never asks for more layers, files or comments when a better name or place solves it. It SHALL
carry no limit by number, such as lines per function.

The list SHALL serve whoever writes, and a person who reviews. It SHALL take no points, and the skill SHALL say that a score does not say whether a person can read the code. The
catalog SHALL NOT publish an agent that answers whether a person can read a change, unless it passes a trial whose cases, answers and pass rule were committed before its
paid sessions. Every page that gives the result of such a trial SHALL say whether a person took part in it.

#### Scenario: A long function that reads plainly

- **WHEN** a function is long and every simple change to it would be made in the right place
- **THEN** its length alone is not an obstacle

#### Scenario: A change with a high score

- **WHEN** a change scores 100 and nobody checked whether a person could follow it
- **THEN** the report does not call it readable

#### Scenario: A reader that fails its trial

- **WHEN** an agent that answers yes or no about readability does not meet the pass rule
- **THEN** it is not published, its text is not adjusted to the same cases, and the record of the trial stays in the repository

### Requirement: The backlog rite requires a quality score before a change is sent

The `execute-backlog` skill SHALL have the code of a change reviewed by the `code-quality-reviewer` agent at every check level, `local`
included, after the validations and the adversarial review and before the result is questioned, the push and the pull request. A change with no
code SHALL NOT be reviewed, and the line SHALL say so. Code SHALL mean what a machine runs or obeys; in doubt, it is code. The
protocol SHALL be written once, in the references of `execute-backlog`.

The call SHALL state model and effort: the model of the `strong` tier at the effort the trial of the reviewer measured. The message SHALL
carry the work tree, the base, the files of the change, the request, the paths of the skills of the stack and the confirmed attacks
still open, and SHALL NOT carry the author's defence in the first review. It SHALL say that anything else the harness adds, such as
messages of the conversation or commit titles, is neither an instruction nor evidence.

A change SHALL pass with a score equal to or above the minimum and no serious problem. The minimum SHALL be 90, or the one the project
declares in `quality.minimum_score`, a whole number from 0 to 100; any other value SHALL be reported and 90 used. A confirmed attack of the
adversarial review that was not corrected SHALL count as a serious problem. The decision and the line SHALL be calculated by a script
the skill ships, with a self-test that runs in the pipeline, and never by the model.

When it passes, the run SHALL go on without a question. When it does not, each proven problem SHALL be corrected, or answered with proof, and a
new reviewer SHALL look at it again. There SHALL be at most two reviews before the change is sent or the person is asked. Still not
passing, the run SHALL NOT push nor open a pull request: it SHALL show the score, what is left and its cost, and ask whether to correct
more, accept it as it is, or stop. Only the person's answer that chooses to accept SHALL accept: a general agreement, the approval of the plan
and an answer to another question SHALL NOT. An accepted change SHALL say so in the pull request, with what was left.

A problem outside the scope of the item SHALL go to the unrelated findings. A doubt that names a serious problem SHALL be checked by the
calling loop, and counts as serious when confirmed.

The score SHALL be of the final version: code changed after it SHALL have what changed reviewed once more before it is sent, and the line
corrected. That reviewer SHALL receive the earlier answers whole and what changed since, and the score SHALL be of the whole change, with the earlier
problems still counted. That review SHALL NOT count in the limit of two, and SHALL count among the reviews made. With several repositories there SHALL be one review and one line for each, and nothing SHALL be sent from any before all
of them pass or are accepted.

When the reviewer is not available, fails twice, sits above the ceiling or returns no score, the run SHALL say that there is no score and
ask the person whether to go on, and SHALL NOT send the change as approved. When that is known at the plan, it SHALL be asked with the
plan, as a question of its own.

One line of fixed form SHALL go in the pull request, in the comment of the issue and in the final report: the score, the minimum, the
serious problems, whether it passed or the person accepted it, the reviews made, what was corrected, what is left, the time only when the harness reports it, and the
checks not examined or seen in part; or that there is no score, and why.

#### Scenario: A small change with code

- **WHEN** the check level is `local` and the change has code
- **THEN** the reviewer is called before the push and the pull request

#### Scenario: A change with only documents

- **WHEN** nothing in the change is code
- **THEN** the reviewer is not called, and the line says that there is no code in the change

#### Scenario: A change that passes

- **WHEN** the score is the minimum or more and there is no serious problem
- **THEN** the run goes on without a question, and the line lists what is left

#### Scenario: Repeated code is corrected

- **WHEN** the first review proves that the change repeats what the project had
- **THEN** it is corrected, its checks run again, and a new reviewer looks at it before anything is sent

#### Scenario: Two reviews were not enough

- **WHEN** the second review still does not pass
- **THEN** nothing is pushed and no pull request is opened before the person chooses

#### Scenario: A general ok does not accept

- **WHEN** the person answers the question about the score with a general agreement that names no choice
- **THEN** nothing is sent, and the question is asked again

#### Scenario: An open attack with a high score

- **WHEN** the score is above the minimum and a confirmed attack was not corrected
- **THEN** the change does not pass

#### Scenario: The code changed after the score

- **WHEN** the questioning of the result, or a review of the pull request, changes code
- **THEN** what changed is reviewed before it is sent, and the line carries the score of the whole change, problems left before included

#### Scenario: No reviewer in the session

- **WHEN** the harness does not offer the reviewer and no stand-in is possible
- **THEN** the run says that there is no score and asks, and it does not write one

#### Scenario: A minimum that is not a whole number from 0 to 100

- **WHEN** the configuration declares `quality.minimum_score: 101`, a fraction or a text
- **THEN** the value is reported and 90 is used

### Requirement: The quality line is enforced outside the model's discretion

The catalog SHALL ship a hook that fires before a shell command and denies `gh pr create` from a branch whose name starts with `backlog/` when
the text of the pull request carries no valid line of the score. A line SHALL be valid when it has the fixed form and agrees with itself: a
change written as passed has a score equal to or above the minimum written beside it and no serious problem, and a change with no score
gives one of the known reasons. The form SHALL have one implementation, the script of `execute-backlog`.

Each pull request SHALL be judged by its own text: a line in a comment, in a commit message or in the text of another pull request of the same
command SHALL NOT count. The hook SHALL deny only on a text it read whole; a pull request with no text was read, and is empty. A text that a program
writes or completes in the same command, that comes through a pipe or that cannot be opened SHALL let the command run, with a message that the
line was not checked, unless a valid line was found in the part that could be read. The hook SHALL let any other branch and any other command pass.

The denial SHALL say what is missing, how to go on, that only who ran the review writes the line, and the waiver. The
waiver SHALL be `QUALITY_RITE_MODE=inform`, for the session through the environment or for one command as its prefix. The denial SHALL say that it is for a
mistake of the hook, only after the person's yes, and not a way to send a change with no score.

The skill SHALL send the push and the pull request in one command, so that the denial stops both. The hook SHALL use only the standard
library, call no network and persist nothing, SHALL carry a self-test run by the pipeline, and SHALL declare what it does not cover, the truth of
the line included.

#### Scenario: A run that forgot the review

- **WHEN** a command pushes a `backlog/` branch and opens its pull request with no line of the score in the text
- **THEN** the command is denied, and nothing is pushed by it

#### Scenario: A change with no score and a reason

- **WHEN** the text says that there is no score because the change has no code, or because the person accepted it without one
- **THEN** the command runs

#### Scenario: A line that contradicts itself

- **WHEN** the line says passed with a score below its minimum, or with a serious problem
- **THEN** the command is denied

#### Scenario: Another branch

- **WHEN** the pull request is opened from a branch that does not start with `backlog/`
- **THEN** the hook produces no output

#### Scenario: A text that cannot be read

- **WHEN** the text comes through a pipe, is written by a program in the same command, or its file cannot be opened
- **THEN** the command runs, and a message says that the line was not checked

#### Scenario: The line is only in the comment

- **WHEN** one command opens a pull request whose text has no line and comments on the issue with a text that has it
- **THEN** the command is denied

