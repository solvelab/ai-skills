## ADDED Requirements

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
