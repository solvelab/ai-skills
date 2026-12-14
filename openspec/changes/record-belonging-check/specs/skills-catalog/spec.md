## MODIFIED Requirements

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
validation SHALL pass before the code.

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
