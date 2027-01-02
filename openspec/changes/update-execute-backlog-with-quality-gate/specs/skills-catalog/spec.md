## ADDED Requirements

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
