## ADDED Requirements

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

## MODIFIED Requirements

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
