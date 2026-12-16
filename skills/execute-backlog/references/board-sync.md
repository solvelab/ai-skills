# Board sync — status transitions and linking

Reuses the `backlog` skill's config (`project.owner`, `project.number`, `fields.status`) and the
same runtime-ID discipline: resolve project/field/option/item IDs fresh each run (see the
`backlog` skill's `skills/backlog/references/gh-projects.md` for the base recipes).

## Move the card

```bash
# from the repository, or from the workspace root; <issue> = number, owner/repo#n or URL
python3 <this-skill>/references/move-card.py <issue> --to ready        # then in_progress, then review; done only after the merge
```

The script reads the config, resolves every ID in one query, refuses a move that skips a column or
goes back, writes, and reads the status back. Its exit status is the answer:

| Exit | Meaning | What to do |
|---|---|---|
| 0 | the card is in that column, confirmed by the board | continue |
| 1 | refused: the message names the current column and, for a skip, the one that comes next | stop; make the missing move at its own moment, never two in a row to get past the refusal (a parent catching up with its part is the one exception: `references/split-sets.md`) |
| 2 | wrong usage | fix the command |
| 3 | not determined: no config, network, card or Status field | report it and continue |

`--to done` is refused while the issue is open, and only follows In review: a closed issue whose card was
left in progress takes `--to review`, then `--to done`, in the closing check — the events already
happened, so this is catching up, not getting past a refusal. The name "Done" is fixed: a board without a
column of that name exits 3, reported.

On a move to Ready or In progress the script also prints one `warning: blocked by <url> "<title>"` per
open blocker, and says when the blockers were not read, or not fully: an open one that the account cannot
see is counted, not named. The exit status stays the same: the stop belongs to the completeness gate,
before the first move. A blocker the user already accepted there is not asked about again; one that shows
up only here goes back to that question before the work continues.

An issue that is not on the board exits 3 and prints the `gh project item-add` command; run it, then
retry. From a workspace root, pass the URL unless the config sets `workspace.issues_repo`.

## Transitions — step by step, never skipping

The card advances one column per lifecycle event; it must never jump straight from Backlog to a
late column:

| Moment | Target column |
|---|---|
| Item created by the `backlog` skill | config `defaults.status` (usually "Backlog") |
| Completeness gate passed (item is executable) | config `columns.ready` (default: option named like "Ready") |
| Plan approved, implementation starting | config `columns.in_progress` (default: "In progress"), then the issue is assigned to the session's account (step 8 in SKILL.md) |
| PR(s) opened | config `columns.review` (default: "In review") |
| PR merged (issue closed via `Closes #n`) | "Done" — the board's workflow *Item closed → Done* may set it; the closing check of step 15 in SKILL.md reads the card and, still in review with the issue closed, runs `move-card.py <n> --to done` |

If a run starts with the card already past a column (e.g. resumed work, card manually moved),
apply only the transitions that are still ahead of its current position — never move a card
backwards without asking. Every issue of a session starts this table from the top, the second one
included.

The maintainer's `board-rite.py` hook, when the session wired it, denies creating the branch
`backlog/<n>-<slug>` while the card sits before Ready, and prints the command that resolves it.

Optional config extension (backwards-compatible — absent keys fall back to name heuristics):

```yaml
columns:
  ready: Ready
  in_progress: In progress
  review: In review
```

Configured/heuristic name not among the Status options → warn, leave status untouched, continue
(board sync is never a reason to fail the execution).

**Mirrors.** When the config declares `extra_projects` (see the `backlog` skill's
`skills/backlog/references/backlog-config.md`, in the `backlog` skill), apply every transition to those boards too — resolve each board's
own project/item/field/option IDs, match the column by **name**, and set Status only. Two boards
cloned from the same template can share option IDs, so reusing an ID from the primary board looks
correct until the day it silently writes the wrong column. A mirror that is unreachable, has no
Status field, or has no column with that name → warn and skip it; the primary board and the
execution result stand.

`move-card.py` applies this to every mirror on its own. Where python3 is not available, the move by hand
is one `item-edit` per board, followed by reading the status back:

```bash
gh project item-edit --project-id PROJECT_ID --id ITEM_ID \
  --field-id STATUS_FIELD_ID --single-select-option-id OPTION_ID
```

## A workflow that pulls the card back

A board's built-in workflows act on their own, seconds after the event, and can undo a move the script
already read back. Measured on #387 (2026-12-15, issue timeline): the pull request opened at 11:35:10, the
script moved the card to In review at 11:35:16, and `github-project-automation` moved it back to In
progress at 11:35:24 — the board had *Pull request linked to issue* enabled. Which column a workflow sets is
not in the API (`ProjectV2Workflow` exposes only its name, number and `enabled`), so the board is read, not
predicted:

- Move to review only after the pull request exists, never before.
- Read the column again at least 30 seconds after the pull request was opened (`move-card.py <n> --to review`
  answers `already in` when it held). Pulled back → run the same move once more, and report that the board's
  workflow did it, naming the workflow when the issue timeline shows the actor `github-project-automation`.
- Pulled back a second time → stop moving it and report the column and the workflow; changing a board's
  workflows is the person's decision, never the skill's.

The same holds for any other move the skill makes right after an event the board reacts to, Done included.

## PR ↔ issue linking

- Primary repo PR body: `Closes #<n>` (auto-closes on merge — the skill itself never closes).
- Last part of a split set, with the parent's criteria all proven: a second line, `Closes #<parent>`
  (`references/split-sets.md`, *The last part*). Anywhere else the parent is only `Relates to #<parent>`.
- Secondary repo PRs: `Relates to <issue-url>` — `Closes` across repos does not auto-close and
  misleads reviewers.
- Final issue comment: list every PR, validation summary, the acceptance-criteria verdict table
  (`references/acceptance-tracking.md`), and what was included during the run (*What is recorded* in
  `references/execution-flow.md`).

## Finding the item's PRs

Resolve them from the issue's **link graph**, never from a text search over PR bodies:

```bash
# PRs that will close the issue (Closes/Fixes #n) — authoritative
gh issue view <n> -R OWNER/REPO --json closedByPullRequestsReferences \
  --jq '.closedByPullRequestsReferences[] | "\(.number) \(.title)"'

# PRs that reference it without closing it
gh api repos/OWNER/REPO/issues/<n>/timeline \
  --jq '.[] | select(.event == "cross-referenced")
             | .source.issue.pull_request.html_url // empty'
```

**Do NOT use `gh pr list --search "<n> in:body"`.** It matches the bare number anywhere in any PR
body — a version string, a line count, an unrelated issue number. Measured on this catalog: for an
issue with **zero** linked PRs, that search returned **three**, none of them related. It also misses
a real link whose reference lives only in a commit message. Both failure directions at once.

## Recovery

| Failure | Recovery |
|---|---|
| `move-card.py` exits 3 | report its message; execution result stands |
| PR created but issue comment failed | `gh issue comment <url> --body-file <file>` |
| `gh issue edit <n> --add-assignee "@me"` fails (no permission) | report it; the run goes on, the assignee is not a gate |
| item missing from board | `gh project item-add` then retry the transition |
| mirror board (`extra_projects`) rejects the edit | report the board + exact command; the primary board's state stands |
