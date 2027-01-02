---
name: execute-backlog
description: >-
  Execute an existing GitHub backlog item end-to-end: locate the issue (number, URL or search),
  validate it is complete, re-analyze the repo/workspace, present an implementation plan
  for approval BEFORE touching code, implement on a branch with tests, run the repo's validations,
  tick the criteria evidence proves, open pull request(s) with Closes #n, move the
  Project item to review, and on the person's yes merge and check the card reached Done; on a parent
  issue, run its next free part. Use when the user invokes /execute-backlog <n>, says "implement
  issue #N", "execute this backlog item", "pick up this ticket", or wants an existing issue turned
  into a PR. Second half of the backlog-first rite: consumes the backlog skill's item.
  With a spec-driven workflow (an openspec/ directory) it re-checks the item's spec verdict and
  validates the change strict before the plan. Do NOT use for creating backlog items (that is
  backlog), for merging PRs this run did not open, for deploying, or for non-GitHub trackers.
metadata:
  author: solvelab
  version: 1.27.0
  category: process
license: MIT
compatibility: >-
  Requires the gh CLI (>= 2.73) authenticated with project,read:project scopes, write access to
  the affected repositories, and a local clone (repo mode) or workspace with clones (workspace
  mode). python3 (stdlib only) for the scripts. Reuses the backlog skill's config files.
---

# Execute-backlog — backlog item → implemented, validated PR

> **Verified against**: `gh 2.96.0` · `openspec 1.6.0` · `git 2.47.3`. Probed on 2026-09-05: the
> read recipes ran against the AI-SKILLS board and this repository (`gh issue view --json
> closedByPullRequestsReferences`, `gh api repos/<o>/<r>/issues/<n>/timeline --jq`, `gh api
> graphql`, `gh project item-list --owner --limit --format json --jq`), `gh project item-edit
> --project-id --id --field-id --single-select-option-id` moved a real card, and `openspec new
> change <id> --schema <name>` scaffolded a real change; every other flag this skill and its
> references prescribe (`gh issue edit --body-file`, `gh issue comment --body-file`, `gh pr create
> --title --body-file --base --head` among the 58 checked) is present in that client's `--help`.
> Nothing was merged or closed by the probe. Probed on 2026-10-04: the detection in
> `references/spec-rite.md` ran in throwaway repositories — from a repository root, a subdirectory,
> a path through a symlink, a linked work tree and a monorepo package it named the nearest
> `openspec/` up to `git rev-parse --show-toplevel` — and at a workspace root `(cd <repo> && openspec
> new change <id> --schema <name>)` and `(cd <repo> && openspec validate <id> --strict)` acted on
> that child, while the same `openspec validate` run from the workspace root answered `Unknown item
> '<id>'.` Probed on 2026-12-12 with `gh 2.106.0`: `references/move-card.py` read real cards, and
> refused Backlog → In progress and In progress → Ready on the AI-SKILLS board without writing. Probed
> on 2026-12-13 with the same client: the query of step 2 counted one open blocker in public issues whose
> `blockedBy` list, and its `totalCount`, left it out; `gh issue view` has no field for that summary. `gh pr checks --help` states exit status 8 for pending checks.
> Probed the same day in a private repository with a board whose built-in workflows were on: closing the only
> part of a parent left the parent open, with its card where it was, and merging a pull request with one
> closing reference to the last part and one to the parent closed both.
> Read, not run, on 2026-12-12 with Claude Code 2.1.318 installed (code.claude.com/docs/en/sub-agents):
> the `model` of an agent call takes an alias and wins over the definition's `model`, `inherit`
> included; the `effort` of a call needs 2.1.292 or later; an agent on another model with no effort
> set does not take the session's level.
> Probed on 2026-12-15 with `gh 2.106.0`: `gh pr merge --help` lists `--match-head-commit SHA` and
> `--squash`; the query of step 15 answered on this repository (`reviewThreads` without `first`
> fails with `MISSING_PAGINATION_BOUNDARIES`); a merged pull request reads `mergeable: UNKNOWN`.
> The merge of step 15 was run only in the simulations of #387.
> Probed on 2026-12-16 with `gh 2.106.0`: `gh issue edit --help` lists `--add-assignee` and
> `--remove-assignee` with `"@me"`, `gh pr create --help` lists `--assignee`, and `gh pr view --help`
> lists the JSON fields `author`, `assignees`, `reviewRequests` and `mergedBy`.
> Probed on 2026-12-16 with `gh 2.106.0`: `references/move-card.py --read` answered on this repository with the
> keys `open_blockers`, `hidden_blockers`, `parent`, `parts`, `assignees` and `login`, in one `gh api graphql`
> call and one `gh api user`.
> Probed on 2026-12-19 with `gh 2.96.0`: `gh pr checks` on a pull request with no checks printed `no checks
> reported on the '<branch>' branch` on stderr and exited 1 (solvelab/talk-to-me#4), the same exit as a
> failing check (#389); `gh pr view --json files` returned 100 of the 120 files of solvelab/ai-skills#134,
> whose `changedFiles` reads 120.

Drive an existing issue to a pull request, and on the person's yes to its merge, while keeping the board in sync. Companion
to the `backlog` skill; consumes the same config (`.github/backlog.yml` in repo mode,
`backlog.yml` in workspace mode), follows the repo's own conventions, and runs the validations
it can discover there (tests/lint/build/typecheck).

- **Gates, plan format, dispatch by tier, findings during the run, multi-repo**: `references/execution-flow.md`
- **Spec-driven gate: detection, verdict, upgrade/downgrade, archive timing**: `references/spec-rite.md`
- **Discovering each repo's validations, and the check level that says how many run**: `references/validation-matrix.md`
- **Ticking the item's checkboxes + evidence table + completeness gate**: `references/acceptance-tracking.md`
- **Board transitions + PR↔issue linking + recovery**: `references/board-sync.md`
- **Split sets: reading a parent, choosing the next part, closing the set**: `references/split-sets.md`
- **Having the plan and the result questioned by a cold reader**: `references/devils-advocate.md`
- **The quality score the code needs before it is sent, and the line that says it**: `references/quality-gate.md`

## CRITICAL: Safety rails

1. **Plan-before-code is a hard gate** — never modify a file before the user approves the plan.
2. **Never merge without the person's yes in this session. Never close the issue directly** — the merge
   runs only in step 15, on a pull request this run opened, after the person answered "review and merge" to
   the question of step 14 — an "ok" to another question is not that answer — and covers only the head
   commit read when it was asked, plus the archive pull request the question named; never inferred from an
   earlier yes, never in a command batch, never as auto-merge. Only the `Closes #n` reference on the primary PR closes the issue, when it is merged. The
   same holds for its parent.
3. **Never commit to the default branch** — all work on `backlog/<issue-number>-<slug>`.
4. **Scope is law, and what belongs to it is finished here** — the issue's Scope/Out of scope/Acceptance
   criteria bound the work. Each finding of the run gets a destination when it appears: `belongs` is done in
   this issue, without asking; `unrelated` goes to one list, shown at the end with one question; `dropped` is
   one line. In doubt, it belongs. A problem left by a quality review that passed is listed with its line, not
   corrected (`references/quality-gate.md`). A few cases still stop and ask, and no issue is created without an answer.
   **At the first finding, read *Findings during the run* in `references/execution-flow.md`**: the conditions
   and the cases that ask are there. The restate-before-acting block and the generic off-script guard are
   `verify-before-claiming`.
5. **Run only discovered commands** — validations come from the repo's own manifests/docs; never
   invent commands, never run migrations/deploys/destructive steps without an explicit ask. When
   discovery finds no command, report the gap instead of inventing one (`verify-before-claiming`).
6. **Faithful reporting** — failing checks are reported with their output; skipped validations are
   listed as skipped, never implied as passed.
7. **Every checkbox gets a verdict** — before the PR, each acceptance criterion (and each rite
   checklist item in the body) is either ticked because evidence proves it, or left unticked and
   reported as a gap. Never bulk-tick, never tick from intent instead of proof, never leave a box
   silently empty (`references/acceptance-tracking.md`).
8. **Code speaks English** — identifiers, file and module names, REST path segments and query
   params, DB tables and columns, enum values, event and topic names, config keys and log field keys
   are English even when the issue, the commits and the comments are not. Names come from the item's
   Glossary; a domain term with no faithful translation is kept only when that Glossary lists it. An
   unlisted term always stops and asks, never an improvised translation (`code-locale`), and never an
   inline `locale-ok` in place of the question. The answer enters the plan's Glossary, and only then the reason
   goes in the code. A detector wrong about an English word is not a term: it keeps the exits of `code-locale`.
   A comment posted on the issue is prose: it follows the language the item is written in, never the
   language of the conversation.
9. **The project's rite wins** — at every stage the card advances, discover and follow the target
   repo's own established process for that stage (spec/proposal rites, implementation and test
   rites, review templates). The generic workflow here is the fallback, never an override
   (`references/execution-flow.md`, *Per-stage rite discovery*).
10. **Spec-before-code is a hard gate too** — in a repo that runs a spec-driven workflow, no file
   **outside that workflow's own directory** is edited before the change exists and its strict
   validation is green. The policy belongs to the repo (`spec_rite.policy` in the backlog config);
   a repo that carries the workflow and states no policy is treated as requiring the change. The
   verdict the item carries is re-checked, never re-decided: raise it without asking, lower it only
   with the user. The workflow's own lifecycle is not restated here — it is `openspec` (or the
   project's fork, e.g. `openspec-drivezone`). Protocol: `references/spec-rite.md`.
11. **The card walks every column** — Backlog → Ready → In progress → In review, one at a time, for
    **every** issue executed in the session: the second one, and one created minutes ago, start at
    step 1 even when no new command was typed. No plan is presented before the board reads Ready, and
    no branch is created before it reads In progress. Done comes only from the closing check of step 15,
    which also cuts the archive branch after the card left In progress. A refused move stops the run; a
    board that cannot be read is reported and does not (`references/board-sync.md`).

## Workflow

1. **Locate** — argument may be a number, URL or search term. Resolve config (same
   discovery/precedence as `backlog`). Number/search → `gh issue view` in the primary repo (or
   search across workspace repos). Not found → clear error, stop.
2. **Read fully** — body, comments (later comments may amend scope), linked PRs, labels, board
   status. Existing open PR for the item → report and ask before duplicating work. Resolve linked
   PRs from the issue's own link graph, never from a text search — recipe and the measured failure
   of the search approach: `references/board-sync.md` (*Finding the item's PRs*). Read the native
   links, who holds the item and the session's account in one call, **the first command of this step,
   before the card moves**, and quote its JSON in the reply:

   ```bash
   python3 <this-skill>/references/move-card.py <n> --read
   ```

   It answers `open_blockers`, `hidden_blockers`, `parent`, `parts`, `assignees` and `login`, and moves
   nothing. `hidden_blockers` above zero: open blockers this account cannot see, or past the first 50;
   GitHub leaves them out of the list and of its total. A key in `not_read` is `null`: that reading failed,
   which is never the same as an empty list or zero.

   **A parent, or any part → read `references/split-sets.md` before step 3 and run its query**, the only one
   that returns the priority of the parts. An issue with parts is never planned itself: the run shows the parts with their state, proposes the next free one, waits for the
   answer, and the chosen part starts at step 1. One part per run. With neither, sets are not mentioned.

3. **Completeness gate** — the item must have enough to execute: goal, scope, acceptance
   criteria. Also re-check against the *current* codebase (drift since grooming: files renamed,
   feature landed meanwhile). Gaps/contradictions → report and ask: proceed as-is (user accepts
   risk), refine first (`/backlog refine <issue-url>`, which edits this issue after its own preview; this run
   ends and starts again at step 1), or abort. Never guess missing scope. A code-producing
   item with no Glossary is a soft signal, not a gap — flag it and derive the rows in step 5.
   **An open blocker stops the run here**, with the card where it is: name each one and ask — go ahead
   anyway, work on the blocker instead (it starts at step 1), or stop. `hidden_blockers` above zero stops
   it too: say how many open blockers were counted and not listed, and ask. A query that fails is reported
   as blockers not read, never as absent (`not_read` in the output), and the run goes on, unless the output it
   printed shows an open one.
   **An issue assigned to another login stops the run here too**, with the card where it is: name the
   assignee and ask — take it over (`gh issue edit <n> --remove-assignee <login> --add-assignee "@me"`,
   at step 8), work alongside (only `--add-assignee "@me"`, at step 8), or stop. Assigned only to the
   session's account is not a stop.
   **Gaps, blockers and assignee go in one message, as separate numbered questions**, each with its own choices:
   check the three before asking. Each gate needs its own answer, one that names a choice of that gate:
   silence, a general "ok" and the answer to another question never answer one, not even the last one open. A bare
   "go ahead" names a choice only when a single question is open and offers it; the assignee question does not.
   Ask again only what is still open, and move no card before every one is answered. Refining first, working on
   the blocker instead, aborting and stopping each end this run, whatever the other answers say.
4. **Card to Ready** — the gate passed, so move the card now, before any re-analysis. The script is
   in this skill's `references/`; run it from the repository (or the workspace root) and read its
   answer:

   ```bash
   python3 <this-skill>/references/move-card.py <issue> --to ready
   ```

   A parent's card follows its first part, here and in step 8 (*The parent's card* in `references/split-sets.md`).

   **Name the session** in the same step, from the conversation, never from an agent (a subagent cannot rename the session it runs in): wanted
   `<folder>-issue-<number>`, the folder the session was opened in as the app reports it (not the repository, not a worktree), the number of the
   issue being run, the part's own on a split set. In the Claude desktop app the session tools are deferred: find through the tool search the one
   that reads the session and the one that sets its title (today `mcp__ccd_session_mgmt__get_session` and `mcp__ccd_session_mgmt__set_session_title`;
   the names belong to the app). Read the session first. Rename, with one call, only if its `label` marks the title as app-generated (read on
   2026-12-14 as "auto-generated title") or the title already follows the pattern in any letter case; any other title, a missing or unreadable
   mark included, is the person's: no call, one line saying it was kept. A title already equal to the wanted one needs no call. No retry, no
   question; with the tool absent, a failure or a refusal, print one line with `/rename <name>` and go on.

5. **Context re-analysis** — re-read the affected repo(s) (issue's Affected repositories section in
   workspace mode; verify local clones, offer `gh repo clone` for missing ones), starting from the
   files the issue cites. Delegate to an Explore subagent only when the reading passes the three
   tests of `agent-delegation`, stating model and effort in the call: its `light` tier, unless the
   reading needs judgement. Collect: current state of cited files, conventions, test setup, related
   recent changes, and the identifier vocabulary the repo already uses for the item's concepts
   (`code-locale`).
   **An item that proved too large stops here**, before the spec change and the plan: several independent
   results, or an L or XL surface the item did not foresee. Say what was found and ask: go ahead whole, or
   split it first (*An item that proved too large* in `references/split-sets.md`).
6. **Spec rite** — repo with a spec-driven workflow only, detected for the target repository —
   from a workspace root, in each affected repository; skip when none of them runs one. Detect it
   and the schema it runs, re-check the item's verdict against the surface the re-analysis just
   measured, and — when the verdict requires it — create the change and validate it strict, in that
   repository, before step 7. Raising a verdict needs no permission; lowering one does. Full
   protocol, detection commands and archive timing: `references/spec-rite.md`.
7. **Implementation plan** — present: interpretation of the item, files to change per repo, the
   Glossary, test strategy, risks, estimated blast radius, and the **check level**: `local`, `area` or
   `full`, decided by what the change can reach, with the reason, what runs and what is left out
   (`references/validation-matrix.md`, *Check level*; read it before deciding). The user may change it.
   When the item ships a runtime artifact — a skill, a hook, a script someone runs — the plan also
   names **how it will be exercised end to end**, through the path its user takes, because that is what the sweep will ask
   for later. In a repo with a spec rite, also the change id, the capabilities its delta touches and
   the strict-validation output line. Where a binding from tier to model exists, also the slice
   table — tier, model, effort and reason on every row — which the user may change
   (`references/execution-flow.md`, *Dispatch by tier*). At level `area` or `full`, **before showing the plan, have it
   questioned**, and correct it; at `local`, no call, unless a standing rule of the person or the project asks for one. **Read `references/devils-advocate.md` before the call, not after it**: it says what
   the message carries, with model and effort both stated. The plan carries the line of that file either way.
   When the plan has code, it also says whether the `code-quality-reviewer` agent is available. When it is not and no stand-in
   is possible, or the ceiling is below `strong`, ask what to do in **a question of its own, with its own number**, which an
   approval of the plan does not answer (*When there is no score* in `references/quality-gate.md`). **Wait for approval.**
8. **Card to In progress** — the plan is approved, so move the card before the branch exists and
   before the first edit outside the spec workflow's own directory: the same script with
   `--to in_progress`. Then assign the issue to the session's account, the one `gh` is logged in as:
   `gh issue edit <n> --add-assignee "@me"` (with the swap chosen at step 3, when it was taken over); on a
   split set, the part, never the parent. A failed assignment is reported and the run goes on: the assignee
   tells the team who holds the item, it is not a gate. A run that stops for good before its pull request
   says in its report that the assignment stays, with `gh issue edit <n> --remove-assignee "@me"`.
9. **Implement** — branch `backlog/<n>-<slug>` per affected repo; follow repo conventions and
   project skills (e.g. `conventional-commit`, and the repo's spec rite when it has one). Names for
   anything new come from the approved Glossary (rail 8). A spec rite's task list is ticked task by
   task as each one lands and is validated, never in a batch at the end. With a binding, steps 9 to
   11 are dispatched slice by slice. **Before the first dispatch, read `references/execution-flow.md`
   (*Dispatch by tier*) and load `agent-delegation`.** State model and effort in each call, check each
   slice before accepting it, and count rejections per slice: the second one, from any check, sends
   the slice one tier up, to a new agent. What an agent found outside its slice gets its destination here
   (rail 4). Without a binding, the steps run here. What goes into
   commits, the board, the issue and the PR is decided and worded only in this loop. With a binding,
   the **commands** leave it as a command batch, one `light` agent per batch: the validations after
   the last slice (step 11), and the closing commands (steps 13 and 14). One call with a short
   output stays here.
10. **Tests** — add/update tests per the issue's test strategy and the repo's framework. A test suite
    the artifact passes is not proof it runs: **exercise it once through its real entry point** and
    record what you observed, with the case matrix as counts. A green selftest and a green pipeline
    shipped two defects that only an end-to-end run surfaced (measured 2026-08-26, issue #95). Where
    the repo's spec rite carries a simulation group, this is what fills it; breaking the artifact on
    purpose afterwards is `bug-hunter`, a different job. Where the repository or the user runs the
    red-green cycle, this step moves ahead of step 9 and its doctrine is `tdd`; the order above stays
    the default until they say so.
11. **Validate** — confirm the check level against the real diff, raising it when the diff reached more
    than planned, then run the checks it calls for (`references/validation-matrix.md`) and the adversarial
    review at the depth of the level (`bug-hunter`). What they find follows rail 4. After a fix, check again
    only what the fix touched.
    No level ends without one complete run of the suite on the final version, in the pull request
    pipeline or here. Report honest blockers. With a binding, the commands run as a batch that returns
    exit codes and failing lines; the fix is decided here. A repo that wires an identifier-locale check
    is running one of its own discovered commands — never invent one where none exists.
    **Then the quality score, when the change has code, at every level, `local` included.** Read
    `references/quality-gate.md` and follow it here, before step 12. Nothing is pushed before the change passes or
    the person accepts it.
12. **Question the result, then the acceptance sweep** — at level `area` or `full`, or where a standing rule asks, have the result questioned first,
    with the message, the model and the effort that `references/devils-advocate.md` asks for; what it changes is checked again before going on, and code changed here goes back to the quality reviewer
    (*The final version* in `references/quality-gate.md`). Then walk the item's checkboxes one by one, assign each a verdict backed by
    the validation evidence, tick the proven ones in the issue body (surgical read-modify-write),
    and gate on the rest: nothing that belongs is left out, an unmet criterion the run can still solve goes
    back to step 9 (or asks, rail 4), and only what depends on something outside the run is a gap, which stops
    for a decision before any PR is opened, together with a ticked box the run disproved and a criterion rewritten
    during it (`references/acceptance-tracking.md`). A spec rite's mandatory closure group is part
    of the sweep, not a separate afterthought. Its archive task is the exception: step 15 does it after the merge, so here
    it stays open and is not a gap. On the last open part of a set, the parent's criteria are
    swept too, in the same gate (*The last part* in `references/split-sets.md`).
13. **PR(s)** — one per changed repo; primary repo's PR body carries `Closes #n`, and a second closing line for
    the parent only when the last part proved the whole set; others reference `Relates to <issue-url>`, plus the evidence table, the check level with its reason and the checks left
    out, the simulation's measured counts when the item shipped a runtime artifact, an **Included during the
    run** section when a finding was solved here, the line of the check that nothing that belongs was left out,
    always, the lines of `references/devils-advocate.md` with what is open, the quality line of that repository with what is
    left (`references/quality-gate.md`, in every pull request), and a **Known gaps** section when the sweep left anything
    unticked (the archive task aside) or a finding was set apart or left out.
    Where the repo gates on a spec rite, the body also carries the line that gate reads — the change id, or the written waiver and its reason (`references/spec-rite.md`).
    Every pull request of the run is opened with `--assignee "@me"`; no `--reviewer`: reviewers come from the
    platform, such as a `CODEOWNERS` file. No auto-merge. Follow `conventional-commit` PR rules when present. With a binding, write the body
    and the issue comment to files first, then send push, PR, card move and comment as one batch. With or without one, the push and
    `gh pr create` go in **one command**, and the body file, with the quality line, is written in an earlier one.
14. **Sync & report** — once the PR exists, move the card to the review column (`--to review`), and the
    parent's too when the PR closes it, then read the column again after the board's own workflows had time
    to act (*A workflow that pulls the card back* in `references/board-sync.md`); for a part, check what the PR closes (`references/split-sets.md`); comment on the issue with
    links to the PR(s), the criteria table, the same **Included during the run** list, the same questioning lines, the quality line with what is left, and the **roles line**,
    every value read from GitHub at that moment, never written from memory
    (`gh issue view <n> --json author,assignees` and `gh pr view <pr> --json author,assignees,reviewRequests`):
    `Roles: created by @<author> · assigned to @<login> · pull request by @<author> · reviewers requested: none`,
    with the requested logins or teams in place of `none` when there are any; when a batch did it, read the PR and the card once before reporting. Where
    the complete run is the pipeline's, read its result, or say that it was not read. Present summary:
    the roles line, what changed, validation evidence, the check level, the checklist items applied by title and where the complete run
    happened, the criteria table with every verdict, the column moves the script confirmed, the line of
    the check that nothing that belongs was left out, the questioning lines with what is open, the quality line with what is left and the last answer of the reviewer, the lists of
    findings (included, unrelated, what depends on something outside the run) with the one question about the
    unrelated ones, for each finding set apart the offer to execute its item now, in this session
    (*A finding set apart* in `references/split-sets.md`).
    Until the merge, what a review finds and belongs goes to the same branch; code corrected then follows *The final version* in
    `references/quality-gate.md` before its push, and the line is corrected. For a part, also where the set stands: the part
    that comes next, or that the set is done. For dispatched slices, also the model each
    one used, the escalations and the tokens the harness reported, or that it reported none. A change
    left active on purpose is reported as pending, naming what closes it.
    **While the pull request is open the item is not finished**, and the report says so in those words: no
    "done", no offer to archive the session. Its last line is one question with two answers — **review and
    merge**, or **I review it myself**, and it names each question about the result still open. A pull request whose `gh pr checks <pr>` prints `no checks reported`
    is named in the question with why, for the head commit it is asked on: read `.github/workflows/` on the
    base branch against `gh pr view <pr> --json baseRefName,headRefOid,changedFiles,files`. Two reasons are
    accepted. The repository **runs none**: no workflow there runs on a pull request. Or **path filters skip
    it**: every `pull_request` workflow leaves out every file, its `paths` taking none of them or its
    `paths-ignore` taking all of them, patterns read in order, a later match overriding an earlier one.
    Events that never run on the pull request are ignored: `push` to other branches only, `workflow_run`,
    `schedule`, `workflow_dispatch`. Anything else is named **not evaluated**, and the question says the
    merge will wait: a `pull_request_target` workflow; a `push` whose branch filter takes the pull request's
    branch; a `branches` or `types` filter that leaves the pull request out; `paths` and `paths-ignore` on
    one event, which GitHub refuses; a changed file under `.github/workflows/`; no files; `changedFiles`
    above the files read (`files` stops at 100); a workflow or the file list that could not be read. In a
    repository with a spec rite the question says in full that the
    same yes also covers the merge of the pull request that archives the change. On a part, it offers the
    merge of that part.
15. **Merge & closing check** — the yes is for this pull request and the head commit it had when the
    question was asked, in this session; never inferred from another item or an earlier answer. A commit
    pushed after the yes (a review fix) asks the question again.
    - **On "review and merge"**, in the calling loop, read and merge only when every reading is clean:

      ```bash
      gh api graphql -F n=<pr> -f query='query($n:Int!){repository(owner:"OWNER",name:"REPO"){pullRequest(number:$n){
        mergeable mergeStateStatus reviewDecision headRefOid reviewThreads(first:100){totalCount nodes{isResolved}}}}}'
      gh pr checks <pr>        # 0 passed; 8 pending; any other exit is not clean, "no checks reported" only as below
      ```

      Clean: the same `headRefOid` the question was asked on; `mergeable` is `MERGEABLE` (`UNKNOWN` right
      after a push: read again after a few seconds, at most three times); `mergeStateStatus` is not
      `BLOCKED`, `BEHIND` or `DIRTY`; `reviewDecision` is not `CHANGES_REQUESTED`; no thread with
      `isResolved: false`, and `totalCount` within the 100 read; `gh pr checks` exits 0 — or prints `no
      checks reported` (exit 1, the code of a failing check too: only the message tells them apart) and the
      question said why before the yes: the repository runs none, which one read settles; or path filters
      skip it, and a second `gh pr checks` 30 seconds after the first still prints `no checks reported`. Any
      other pull request with no checks, one read right after a push included, is not clean. An open pull request
      whose base is this branch (`gh pr list --base <branch>`) is named and the merge waits for the person:
      deleting the base closes it for good, and its base is not changed here. Then
      `gh pr merge <pr> --<method> --match-head-commit <headRefOid>`, with the repository's method: the only
      one it allows, else the one its history shows (squash in this catalog); in doubt, ask. Anything not
      clean is reported with what blocks, and nothing is merged, nor offered to be merged anyway: past what
      blocks, the merge is the person's own command. A merge with no checks is reported as one, with the
      reason the question gave. A merge the harness refuses is reported with
      the command for the person, never worked around.
    - **On "I review it myself"**, wait. Nothing is merged; when the person says it is merged, run the check.
    - **Closing check**, after any merge, by the session or by the person. Read and report each line: the
      issue is closed (`gh issue view <n> --json state`); the card is in Done — with the issue closed, walk
      the columns still ahead with `move-card.py`, one by one (`--to review` if it was left in progress, then
      `--to done`), and report each move; the same for a parent the merge closed; the release, where the
      repository publishes one on merge (its latest release, or the run that publishes it); the roles line again,
      with `· merged by @<login>` read from `gh pr view <pr> --json mergedBy`; the remote branch
      is gone, or named as left, never deleted here; the local default branch brought up to date with
      `git pull --ff-only` where it is checked out and clean, or the line says it was not.
    - **Spec rite**: once the pull request is merged and every other task of the change is ticked (one still open →
      report the archive as pending, naming the task), archive the change on its own branch, `backlog/<n>-archive`,
      cut from the default branch just fetched, and its own pull request carrying `Relates to #<n>`
      and its quality line (`references/spec-rite.md`). Show its file list, then merge it under the same yes and the same readings,
      or report it pending, with the reason. Path filters that skip it are no reason to merge it with no
      checks: the question never read its head.
    - **Split set**: the check names the part the merge left free, or that the set is done
      (`references/split-sets.md`).
    Only when every line is in place does the report say the item is finished and the session can be
    archived. A line out of place is named, with what fixes it. A state this check allows is in place: the
    remote branch left (`git push origin --delete <branch>`), the local default branch not updated, with the
    reason (`git checkout <default> && git pull --ff-only`). Each is named with its command and does not hold
    back "finished"; the branch is never deleted here.
