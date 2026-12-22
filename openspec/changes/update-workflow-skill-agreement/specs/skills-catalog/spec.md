## ADDED Requirements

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
even when the block opens above the part of the file the diff shows. Each SHALL declare, in its own header, what it does not cover, and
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
