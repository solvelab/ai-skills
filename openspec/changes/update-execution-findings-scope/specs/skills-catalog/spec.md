## ADDED Requirements

### Requirement: Findings of an execution have a destination

The `execute-backlog` skill SHALL give each finding of a run, from the approval of the plan until the merge, one destination,
with one sentence of reason:

- `belongs` — the goal of the issue is not really reached without it; or this change caused it, exposed it or left something
  else contradicting it; or it is the same defect in another place of the same flow;
- `unrelated` — it would exist without this issue, and the goal is reached without it;
- `dropped` — no concrete effect can be described.

A finding in doubt between `belongs` and `unrelated` SHALL belong. The destination SHALL be decided by the calling loop: an agent
that executes a slice or a review SHALL return what it found and SHALL NOT decide it.

A finding that belongs SHALL be solved in the same issue and branch, without a question and without a new issue. It SHALL enter
the plan as one more step with its own acceptance check and follow the check level of the item, which rises when the finding
reaches further than the plan. When it goes beyond the registered spec change, the change SHALL be updated and its strict
validation SHALL pass before the code.

The run SHALL stop and ask, with a recommendation, only when a finding that belongs contradicts what the issue says is out of
scope, changes a public contract or stored data the plan did not mention, adds a dependency, cannot be undone, or would at least
double the work of the plan, counted together with what was already included. Pending questions SHALL be asked together. An issue whose goal or criterion
cannot hold as written is not a finding: the run stops and reports it.

A finding that belongs and that the person prefers to separate SHALL become an item through the `backlog` skill, and the run SHALL
offer to execute it in the same session. When the issue is a part of a set, the item SHALL be another part of the same parent;
otherwise the issue SHALL NOT become a parent.

Before the pull request, the skill SHALL check that every finding that belongs was solved or separated by the person. A gap SHALL be
accepted in the pull request only when it depends on an environment, a person, a decision or time passing, with that reason
written, and SHALL NOT become an issue by itself.

What was included SHALL be recorded in the pull request and in one comment of the issue: what was found, why it belongs and where it
was solved. The text of the issue SHALL NOT be rewritten. The final report SHALL carry three lists, each omitted when empty:
included, unrelated, and what depends on something outside the run; and one line for what was dropped. Unrelated findings SHALL be
shown once, each with its effect and its place, with one question for all of them, and no issue SHALL be created without the answer.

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
