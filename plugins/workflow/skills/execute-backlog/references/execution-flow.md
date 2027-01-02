# Execution flow details

## Completeness checklist (gate before planning)

Executable item needs, at minimum:

- [ ] Goal — observable outcome.
- [ ] Scope + Out of scope — boundaries of the work.
- [ ] Acceptance criteria — verifiable statements.
- [ ] Affected repositories (workspace mode) or the issue lives in the repo to change.

Soft signals worth flagging (not blockers): missing test strategy, missing technical requirements,
stale file references (drift), and a code-producing item with no Glossary — derive the rows during
re-analysis rather than blocking (`code-locale`). Present gaps as a short list with a
recommendation: proceed / refine with `/backlog refine <issue-url>` / abort. Open blockers and another login as
assignee go in the same message, each as a question of its own (step 3 in SKILL.md).

## Plan format (presented for approval)

```markdown
## Plan — #<n> <title>

**Interpretation**: 1-2 sentences — what will exist when done.
**Spec rite**: change id + capabilities the delta touches + the strict-validation output line, or
the written waiver and its reason (omit the whole line in a repo with no spec rite)
**Repos/branches**: org/repo → backlog/<n>-<slug> (one line per repo, primary marked)
**Changes**: per repo, file-level bullets (path → what and why)
**Glossary**: term → identifier (from the item; rows derived here are marked NEW)
**Slices**: only with a binding (*Dispatch by tier*) — | Slice | Tier | Model | Effort | Reason |
**Tests**: what will be added/updated, framework, where
**Check level**: `local` / `area` / `full` — the reason; the commands that run; the adversarial review, with
its checklist items by title (`bug-hunter`, *Depth by check level*); what is left out, each with its reason; where the complete run happens (`references/validation-matrix.md`, *Check level*)
**Risks**: item risks + anything new found in re-analysis
**Questioning**: the line, and the open questions when there are any (`references/devils-advocate.md`)
**Quality review**: the reviewer is available, or a stand-in is; neither, or a ceiling below `strong` → question <number>, answered apart from the
approval; or no code in the plan (`references/quality-gate.md`)
**Out of scope (respected)**: restate the issue's exclusions
```

Approval options: approve / adjust (loop back with changes, the check level included) / abort. Record substantive
adjustments as an issue comment before starting.

## Dispatch by tier

The tiers, the escalation, the ceiling and the conditions for an agent to write code are
`agent-delegation`. This section is only how they enter the issue flow.

**Binding** — what maps each tier to a model and an effort. The first that exists answers: the
`execution` key of the backlog config (`skills/backlog/references/backlog-config.md` in the `backlog`
skill); the user's own rules file, loaded in context; none. With none, or in a harness whose agents
take no model parameter, everything runs in the calling loop and the plan carries no slice table.

**Slices** — they come from the item's *Execution profile*. An item without one does not block:
decide the tiers in the plan.

- **Small item — classify it, then decide this before drawing the table.** When the whole item is a
  few edits in files step 5 already read, the calling loop does it: starting an agent and checking its return is more
  work than the edit. The plan says so in one line, in place of the slice table. Three limits: a
  `strong` item stays here only if the loop runs on the model `strong` maps to; a loop whose model no
  tier maps to dispatches it as one slice anyway; and the exception never covers one slice of a
  larger item, not even one whose tier maps to the loop's own model, because the dispatch also buys a
  short context.
- A slice whose tier is unbound, or that does not meet the conditions for an agent to write it, stays
  in the calling loop. If that loop's model implements nothing, or is weaker than a `strong` slice
  asks for, the plan asks the user.

**Before the first dispatch** the work tree is clean. Changes that were already there are the user's:
stop and ask, never commit, stash or discard them.

**The agent receives** its slice of the plan, the acceptance criteria it serves, the files, the
Glossary, the validation commands, and what is off limits to a slice: commits; the board, the issue, the PR and
any other outward-facing write; migrations, deploys and destructive steps; git commands that discard
work (`stash`, `reset`, `checkout --`, `restore`, `clean`); other slices' files; and anything the plan
does not cover, which it returns instead of doing.

**The agent returns** what changed per file, the raw output of the validations, what it could not
do, and what it found outside its slice, with no destination: the calling loop gives it one (*Findings
during the run*). A finding is not a rejection and does not go up a tier.

**The calling loop checks** by reading the diff and running the slice's validations, without
re-reading the tree. The agent's account is a claim, not evidence (`verify-before-claiming`).
Accepted → commit, then dispatch the next slice, so the uncommitted diff is always one slice.
Rejected → the escalation of `agent-delegation`. A rejection is any check that sends the slice back:
the diff, a validation or an outside service, including one that reveals a rule nobody had stated.
Count them per slice, and write the count in the message that sends it back. An outage, a flaky test
or a failure that already exists on the base branch is not the slice's: do not count it. The last one
follows *Findings during the run*; the others are reported as blockers. A slice that can only go green with
a later one is badly cut: join the two.

The next agent starts from the rejected diff and is told so; it may rewrite it. When the run stops at
the ceiling, or because the next tier is unbound, that diff stays uncommitted and the report says it.

**After the last slice**, the checks of the item's level run on the final tree, before the acceptance
sweep: slices that pass alone can break each other. With more than one slice, the tests cover what all of
them touched together.

**Command batches** — what a batch is, its contract and what never enters one are `agent-delegation`. In
the issue flow there are two, and neither takes a row in the slice table unless the tier is unbound:

| Batch | Commands | Written here first | Read here after |
|---|---|---|---|
| Validation | every command the check level calls for, on the final tree | the list, in order, and which ones may be missing | exit codes and failing lines; a fix is decided here, and what it touched is checked again (`references/validation-matrix.md`, *After a fix*) |
| Closing | commit, push and `gh pr create --body-file` in one command, `move-card.py --to review`, `gh issue comment --body-file` | commit message, PR body and comment, each in a file outside the work tree, the quality line already in the last two; the exact paths to stage | one call that reads the PR, its files and the card, at least 30 seconds after the PR opened (`references/board-sync.md`, *A workflow that pulls the card back*) |

With `light` unbound, both run in the calling loop and the plan says so. Merging is in neither: the merge
of step 15 runs in the calling loop, after the person's yes (`agent-delegation` keeps it out of every batch).
A batch that stops halfway returns what already ran, and the calling loop continues from there. It never sends the same batch again, because a pull request or a comment would be duplicated.
A denial of the quality hook stops the batch: the agent returns the message. Only the calling loop writes the quality line
(`references/quality-gate.md`).

## Findings during the run

A **finding** is anything the run meets that the approved plan does not cover: a hidden dependency, a
defect, a text that now says the opposite of the change. It gets one destination when it appears, with one
sentence of reason, from the approval of the plan until the merge and whoever found it: this loop, a slice,
a validation, the adversarial review or the review of the pull request. Before the plan, what the analysis finds
and belongs goes into the plan itself, and what is unrelated goes to the final list: the plan may name it, but
does not ask about it. A correction the person asks for in what this item delivers is a finding, in the review
included. Only a request for another result is a new item.

Test in this order; the first that holds decides:

| Destination | When | What happens |
|---|---|---|
| `dropped` | no concrete effect can be described | one line in the report, no issue |
| `belongs` | the goal is not really reached without it; **or** this change caused it, exposed it or left something else contradicting it; **or** it is the same defect in another place of the same flow | done now, in this issue and this branch, without stopping to ask |
| `unrelated` | it would exist without this issue, and the goal is reached without it | not touched; one list at the end |

**In doubt between `belongs` and `unrelated`, it belongs.** An effect not proven yet is not `dropped`: check it
first. Exposed means made reachable, not merely noticed: an old defect this change made reachable belongs,
and a test already red on the base branch is judged by the table like any other finding. The calling loop
decides the destination, never an agent.

### A finding that belongs

1. It enters the plan as one more step, with its own acceptance check: the test, command or reading that
   proves it is solved. With a binding, it is a slice like the others.
2. In a repo with a spec rite, when it goes beyond what the change registers, update the change and validate
   it strict again **before** the code. A written waiver that no longer holds is raised first
   (`references/spec-rite.md`).
3. It follows the check level of the item. When it reaches further than the plan, the level goes up
   (`references/validation-matrix.md`).
4. Solve the cause for every caller, not only the place where it showed (`lean-code`), and go on.

**One exception**: a problem left by a quality review that passed is listed with the line of the score and not corrected, unless an
acceptance criterion depends on it (`references/quality-gate.md`).

### The cases that still ask

A finding that belongs stops the run only when solving it:

- contradicts what the issue says is out of scope;
- changes a public contract or stored data that the plan did not mention;
- reaches a repository that the plan did not list;
- adds a dependency;
- cannot be undone;
- would at least double the work of the plan, **counted together with what was already included**. After
  *Include it*, the enlarged plan is the new base.

It also stops when **the issue or the approved approach proved wrong**: a goal or criterion that cannot hold as
written, or a swap that changes what the person approved: the result, the technology or the risk
(`verify-before-claiming`, *Off-script guard*). Another way to write the same solution does not ask.

Leave no half-applied refactor, go on with what does not depend on the answer, then ask everything pending in
one question: what was found, why it belongs, which case it is, and a recommendation. The answers:

- **Include it**, or change the approach → comment the approved deviation on the issue, then follow the steps above.
- **Set it apart** → it becomes an item of its own: *A finding set apart* in `references/split-sets.md`. The
  person may also ask this for a finding that needed no question.
- **Leave it out** → it is not done.

The last two take the work done for it out of the branch, and nothing else; what was already committed comes
out with a new commit that reverts it. Both go in **Known gaps**.

### What is recorded

- **Pull request**: an **Included during the run** section, one line per finding: what was found, which
  condition makes it belong, where it was solved.
- **Issue**: the same list, inside the one comment that links the pull request. The text of the issue is not
  rewritten.
- **Final report**: three short lists: included; unrelated, each with its effect and where it is; and what
  depends on something outside the run. An empty list is not shown. What was dropped is one line.
- **The check before the pull request** (*Gate before the PR* in `references/acceptance-tracking.md`): one line
  in the pull request body and in the final report with how many findings belong, how many were solved here
  and how many the person set apart or left out. It is written also with zero findings (none belongs),
  because unlike an empty list its absence would read as "nobody checked". It is written after the walk, from
  the findings of the run, and its numbers match the **Included during the run** and **Known gaps** sections.
  Example: `Checked before the pull request: 3 findings belong, 2 solved here, 1 set apart by the person.`
- **The questioning lines** (`references/devils-advocate.md`): the plan's, the result's and any other of the run, in the pull request, in that same issue comment
  and in the final report.
- **The quality line** (`references/quality-gate.md`, *Where the line goes*): in the same three places, with what is left below it.
- **A finding set apart** gets its offer in the final report: execute its item now, in this same
  session, or after the merge when it needs the code of this pull request. "It can start too" is not an offer.
- **Unrelated findings** are listed at the end, also when the run stops before the pull request, with one
  question for the whole list, asked only there: which of them become items. Nothing is created without the
  answer, and what is chosen goes through the `backlog` skill, with its preview and approval.

### Until the merge

What a review or a check finds after the pull request is open follows the same table, and what belongs goes
to the same branch. Check what the fix touched and the complete run (*After a fix* in
`references/validation-matrix.md`). When it changed code, have it reviewed before the push (*The final version* in
`references/quality-gate.md`). Then update the pull request body and that same comment, the
**Included during the run** list in both, and with it the line of the check before the pull request, the quality line when the code was reviewed again, and the questioning
lines when one was settled, instead of posting another. The run ends at the merge and its closing check (step 15 in SKILL.md), not at the open
pull request.

## Per-stage rite discovery (respect the project's own process)

Each project may have its own rite for each Kanban stage. Before acting in a stage, discover how
the target repo runs that stage and follow it — the generic flow in SKILL.md is the fallback,
never an override. When a rite exists, its artifacts (proposal, tasks file, checklists) become
part of the deliverable and must appear in the plan.

| Stage | What to look for | Examples |
|---|---|---|
| Ready (grooming gate) | Does the project require a formal proposal/spec before code? | A spec-driven workflow is not an example here — it is a hard gate with its own protocol: `references/spec-rite.md`. Other shapes: RFC/ADR templates in `docs/` |
| In progress (implementation) | Implementation and test rites, commit conventions | The spec rite's task list ticked task by task; adversarial-test rites (e.g. bug-hunter); `conventional-commit` |
| In review (PR) | Review rites: PR templates, required checklists, CI gates | `.github/PULL_REQUEST_TEMPLATE*`, CONTRIBUTING review rules, project code-review skills |

Discovery sources, in order:

1. Project skills active in the session (they encode the rite explicitly).
2. Repo docs: `CLAUDE.md`, `CONTRIBUTING.md`, `README`, `docs/`.
3. Structural markers: `openspec/` dir, PR/issue templates, CI required checks.

Conflict between the generic flow and a project rite → the project rite wins; state in the plan
which rite is being followed per stage so the user sees it before approving.

Discovery is a judgment, and a judgment is exactly what fails silently. Where the rite is
spec-driven, do not rely on this table: rail 10 and `references/spec-rite.md` make it a gate with a
default that fails closed.

## Multi-repo orchestration (workspace mode)

- Source of truth for targets: the issue's *Affected repositories* section; re-validate it against
  the re-analysis (drift may have added/removed repos → surface in the plan).
- Missing local clone → offer `gh repo clone org/repo` into the workspace root; never work on a
  repo the user declined to clone.
- Implement repos in dependency order stated in the plan (e.g. backend before consumer).
- One PR per changed repo. Primary PR: `Closes #n`. Secondary PRs: `Relates to <issue-url>` plus a
  link to the primary PR. Cross-link all PRs in the final issue comment.

## Branch & commit rules

- Branch: `backlog/<issue-number>-<kebab-slug>` from the repo's default branch, freshly pulled.
- Commits: repo's own convention (check its history and skills; `conventional-commit` applies when
  present — no AI attribution).
- A spec rite's artifacts are committed **before** the first commit that changes anything else, so
  the history shows the registration preceding the work rather than trailing it.
- Small, reviewable commits; no squashing of unrelated concerns.
