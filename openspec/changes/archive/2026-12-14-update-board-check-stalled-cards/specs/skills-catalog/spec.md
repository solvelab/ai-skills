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
