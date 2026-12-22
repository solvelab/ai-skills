# Acceptance tracking — tick what is proven, never what is hoped

Runs after validations, before the PR. Every checkbox in the item ends with an explicit verdict:
ticked with evidence, or left unticked and reported. Silence is not an option — an unticked box in
a closed issue is indistinguishable from forgotten work.

## Which checkboxes

Every checkbox list in the executed item's body that states a deliverable:

- Acceptance criteria — always.
- Rite checklists the repo's process adds to the body (test/bug-hunter groups, validation/closure
  sections, task mirrors of an OpenSpec `tasks.md`). The archive task is the exception: it stays open until
  step 15 and is not a gap.

Headings may be in the repo's working language (`Critérios de aceite`, `Testes & Bug-Hunter`) —
match by position and meaning, never by an English literal. That tolerance covers the item's prose
only; the code the item produces is English regardless (`code-locale`).

Never touch checkboxes outside the executed item: a sibling sub-issue or a linked tracking issue is
edited by whoever executes it. The parent issue has one exception: on its last open part, or with every
part closed, this run sweeps the parent's criteria too, with the same verdicts, evidence and editing rules
(`references/split-sets.md`, *The last part*).

## Verdicts

| Verdict | Action |
|---|---|
| Met — proven by a command, test, or artifact | tick, record evidence |
| Not met — out of what was implemented | leave unticked, back to implementation: the gate below |
| Unverifiable here — needs runtime, staging, human eyes, third party | leave unticked, report as `manual` with the exact steps to verify |

Evidence is a test name, a command output line, a migration result, a diff path. "Looks right",
"should work", or "code implements it" is not evidence — if nothing executed it, it is `manual`.

A `manual` criterion the user confirms in the session may be ticked; record who confirmed it and
when in the evidence row.

## Editing the body

There is no per-checkbox API. It is a read-modify-write of the whole body, so it must be surgical:

```bash
gh issue view <n> --repo ORG/REPO --json body --jq .body > acceptance-<n>.md
# flip only the proven lines
gh issue edit <n> --repo ORG/REPO --body-file acceptance-<n>.md
```

Rules:

1. **Re-fetch immediately before editing.** The body read back in the *Read fully* step is stale —
   a human may have amended scope since. Body changed → re-read it, re-map only the criteria whose text is
   identical, and say so in the report. One whose text changed is not ticked: it goes to *Gate before the PR*.
2. **Only `- [ ]` → `- [x]`, on the exact matched lines.** No rewrapping, no reordering, no
   heading/spacing/markdown normalization, no trailing-newline changes.
3. **Diff before writing.** `diff` the fetched body against the edited file; every hunk must be a
   checkbox flip. Any other hunk → abort the edit and report it.
4. Never untick a box someone else ticked, unless the person answers so in *Gate before the PR*: that one flip is
   then allowed by rules 2 and 3. One already `[x]` that the run disproved stays as it is: solve it
   when the run can, and name it in the report; otherwise it goes to the question of *Gate before the PR*.

## Evidence table

Same table in the PR body and in the final issue comment:

| # | Criterion (short) | Verdict | Evidence |
|---|---|---|---|
| 1 | migrations up/down clean | met | `alembic upgrade head` + `downgrade -1` green |
| 2 | invalid handle → 400 | met | `test_handle_rejects_reserved` (tests/api/test_profile.py) |
| 3 | docs/API.md updated | met | `docs/API.md:212` |
| 4 | zero-downtime on staging | manual | deploy to staging, check `/healthz` during rollout |

## Gate before the PR

First, nothing that belongs may be left out. Walk the findings of the run (*Findings during the run* in
`references/execution-flow.md`): each one that belongs has its check proven, or the person set it apart
or left it out. Those two go in **Known gaps**, even with every criterion ticked, and are not asked again.
The result of this walk is written down (*What is recorded* in `references/execution-flow.md`). Then the criteria:

- **Not met, and this run can still solve it** → go back and implement it, without offering it as a gap. When
  the solution is one of *The cases that still ask*, ask first; a refusal is a gap by the person's decision.
- **Not met or `manual`, because it depends on something the run does not have** → a gap. Four reasons are
  accepted: an environment, a person, a decision, or time passing.

A criterion this run tried and could not solve needs a decision: say what was tried and what came out.

Two more entries wait for a decision of the person, and enter the same list instead of a question of their own:

- **A box already ticked that the run disproved**, when this run cannot solve it → say what disproved it. The
  box is not changed before the answer, which may be to untick it.
- **A criterion rewritten during the run** → show the old and the new text, and do not change its box. The
  answer says which text counts; one this run can still meet goes back to implementation.

With an entry that the person has not decided yet → stop, present the list with the reason of each one, and ask
once for the whole list. One "open the PR" covers every plain gap. It does not decide a disproved box (keep it
ticked, or untick it) nor a rewritten criterion (the old text, or the new one): each of those is answered by
itself, and one left open is asked again before any PR. The answers for the gaps:

- open the PR with the gap documented — a **Known gaps** section in the PR body listing each
  unticked or disproved criterion, why this run cannot solve it and how to verify it, plus the same list in the
  issue comment, or
- abort.

"It takes longer", "it is in another file" and "it can be a follow-up" are not reasons. A gap does not
become an issue by itself.

Never open a PR that implies completeness it cannot prove. The primary PR carries `Closes #n`, so its
merge — by the session after the person's yes (step 15 in SKILL.md), or by the person — auto-closes the
issue with those boxes still empty: the gap has to be visible before the merge, and named in the
question of step 14, not discovered after it.

## Recovery

| Failure | Recovery |
|---|---|
| `gh issue edit` fails | report the exact command and the body-file path; the execution result stands, the ticks are pending |
| body changed between fetch and edit | discard the edit, re-fetch, re-map the criteria whose text is identical, redo the flip |
| criterion text no longer matches (item was rewritten mid-run) | do not guess a mapping; do not change the box, and put the mismatch in the question of *Gate before the PR* |
