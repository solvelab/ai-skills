---
name: backlog
description: >-
  Turn a natural-language idea into a structured GitHub backlog item: analyze the repository (or
  multi-repo workspace), draft a rich issue (summary, problem, scope, criteria, risks, files),
  preview it for approval, then create it and add it to the configured GitHub Project v2
  with the card set (type, parent, blockers, Status/Priority/Size/Estimate) via the gh CLI; or refine
  the one issue you name. Use when the user invokes /backlog <idea>, says
  "create a backlog item", "add this to the backlog", "turn this idea into an issue", "groom this
  idea", "refine issue #N", or wants an idea registered in a GitHub Project. Entry point of the backlog-first rite:
  execute-backlog turns the item created here into a branch and a pull request. In a repository with
  a spec-driven workflow (an openspec/ directory) the item declares its spec verdict: a change
  id or a written waiver. Do NOT use for implementing an existing issue (that is execute-backlog),
  for creating pull requests, or for non-GitHub trackers (Jira, Linear, Trello).
metadata:
  author: solvelab
  version: 1.18.0
  category: process
license: MIT
compatibility: >-
  Requires the gh CLI (>= 2.42; issue type, parent and blocker links need >= 2.94.0, without them it
  warns and goes on) authenticated with project,read:project scopes and write access to the target
  repository. Works in any git repository or multi-repo workspace directory.
---

# Backlog — idea → structured GitHub Project item

> **Verified against**: `gh 2.96.0` · `openspec 1.6.0` · `git 2.47.3`. Probed on 2026-09-05: the
> read recipes ran against the AI-SKILLS board (`gh project list/view/field-list/item-list --owner
> --format json --jq`, `gh issue view --json --jq`, `gh issue list --search --state --json`, `gh
> label list --json`, `gh auth status`); `gh project item-edit --project-id --id --field-id
> --single-select-option-id` moved a real card the same day; every other flag this skill and its
> references prescribe (58 flags across 18 subcommands, `gh issue create --title --body-file
> --label` and `gh project item-add --url` among them) is present in that client's `--help`.
> Nothing was created, closed or merged by the probe. Probed on 2026-10-04: the step 7 detection ran
> in throwaway repositories — from a repository root, a subdirectory, a path through a symlink, a
> linked work tree and a monorepo package it named the nearest `openspec/` up to `git rev-parse
> --show-toplevel`; at a workspace root, where `git rev-parse` exits 128 and a bare `openspec list`
> answers `No active changes found.`, `(cd <repo> && openspec list)` listed that child's workflow.
> Read, not run, on 2026-12-12 with Claude Code 2.1.318 installed (code.claude.com/docs/en/sub-agents):
> the `model` of an agent call takes an alias, which is what the `execution` config key holds.
> Probed on 2026-12-13 with `Python 3.14.5`: `check-prose-locale.py --prose en --report` over nine real issue
> bodies exited 0 on all of them, the three written in Portuguese included, and listed 11 to 13
> `[advisory]` fragments on each of those three; `--prose fr` exited 2 naming the accepted values.
> Probed on 2026-12-13 with `gh 2.106.0`, in a temporary private repository and board of an organization:
> `gh issue create --type --parent --blocked-by` and its failure that leaves the issue created, the
> repairs with `gh issue edit`, the read back with `gh issue view --json`, and `gh project item-add` on a
> sub-issue the board had already added; `orgs/<login>/issue-types` answered 404 for a personal account.
> Probed on 2026-12-13 with `gh 2.106.0` and `Python 3.14.5`: `check-board.py` on three boards of an
> organization answered exit 0 on the reference board, exit 1 on one with GitHub's default views and on
> one with no Priority field and five automations off, and exit 3 on a number that does not exist.
> Probed on 2026-12-13 with the same versions, on temporary boards with fake cards: `check-board.py --apply`
> corrected one with GitHub's default views, an empty one of an organization and an empty one of a personal
> account, kept a view with a changed filter, refused a wrong code, and had nothing to do on the second run.
> Its card reading ran on a board in use with 694 cards, without writing to it.
> Probed on 2026-12-14 with the same versions, reading only: `check-board.py` counted the stalled cards of eleven
> boards in use with one more query of 1 point each; `reason:completed` left out the issues closed as not planned and as
> duplicate; a filter by a field that does not exist answered zero cards and no error, so the script checks for it.

Enrich a raw idea with real repository context and publish it as a GitHub issue inside the
configured GitHub Project v2 — never a copy of the user's sentence, always grounded in the actual
codebase. The first run per repo/workspace launches a config wizard that writes
`.github/backlog.yml` (repo mode) or `backlog.yml` (workspace mode). The spec verdict the item
declares is what `execute-backlog` inherits, instead of making a new decision.

- **Issue section template + writing guidance**: `references/issue-template.md`
- **One item or several: criteria, order, worked examples**: `references/split-decision.md`
- **Config schema (both modes, precedence, wizard, `spec_rite`, `execution`)**: `references/backlog-config.md`
- **Board standard, its check and how to bring a board to it**: `references/board-standard.json`,
  `references/check-board.py`, `references/board-readme.md`; what the API cannot do: `references/gh-projects.md`
- **gh recipes (type, parent, blockers, Projects v2 IDs, item-edit, reading back, recovery)**: `references/gh-projects.md`

## CRITICAL: Ground rules

1. **Preview gate** — nothing is created on GitHub before the user approves the full preview
   (issue markdown + target repo + the whole card). Approve / adjust / cancel; adjusting loops back
   to a new preview. An idea split into several issues is one preview and one approval.
2. **No invention** — never guess org, repo, Project, field names or select options. Everything
   comes from config, `gh` output, or the user. Select values must be options returned by
   `gh project field-list`. A translation is an invention too: an identifier proposed in the Glossary
   is harvested from the codebase or decided with the user, never improvised (`code-locale`). The
   general form — the research ladder and the report to write when nothing is found — is
   `verify-before-claiming`.
3. **Anti-generic gate** — the draft must cite real files, modules or features found in the
   repository. If context collection found nothing relevant, say so instead of padding.
4. **Non-destructive** — never delete/close issues, never merge, never edit items that existed before this
   run, except the one issue the person names as the one to change, after its preview is approved (*Refine an
   issue the person names*). A partially failed run reports the exact recovery command instead of rolling back.
5. **IDs are runtime-only** — config stores field *names*; resolve project/field/option/item IDs
   fresh each run (they drift and differ per Project).
6. Ask questions **only** when essential information is missing or ambiguous (max ~3, objective).
   Everything derivable from the repo must be derived, not asked.
7. **Spec-rite gate** — in a repo that runs a spec-driven workflow (in workspace mode, each affected
   repo that runs one), the item is not complete until it declares its verdict: the change that will
   register the work, or a waiver written as a line with a reason. The default is that the change
   is required; a repo carrying the workflow with no stated policy is treated as requiring it,
   because an unstated policy is the absence of a decision, not permission to skip. Never decide
   this silently — the verdict is a section of the item and appears in the preview. The workflow's
   own lifecycle is not restated here: it is `openspec`, or the project's fork
   (`openspec-drivezone` is one).

## Language of the item

Title, headings and body are written in one language, and the first source that answers decides it:

1. the user's rules, loaded in context, when they say which language issues are written in;
2. what the repository declares: its own rules file, or `.code-locale` at its root;
3. the language of its README.

None answers → ask in step 5. **The language of the conversation is never a source**: an idea given
in Portuguese says nothing about the language of the tracker. In workspace mode the repository is the
one that will hold the issue. This is the item's prose only; names the code will carry are
`code-locale`.

**Check before the preview, and again after any adjustment** — each body in a `.md` file, through the
prose detector of the `code-locale` skill (`skills/code-locale/references/check-prose-locale.py`):

```bash
python3 <code-locale-skill>/references/check-prose-locale.py --prose en --report <body>.md
```

- Read the `[advisory]` lines, never the exit code or `findings: 0`: in Markdown every fragment in
  the wrong language is advisory, so a body written entirely in the wrong language still exits 0.
- Read `measured fragments` too. Zero there means the file was skipped, not that it is clean: the
  `skipped files` line says why. Fix the cause, such as a `build` or `out` folder in the path, or say
  in the preview that the language was not measured.
- Rewrite each reported fragment and run it again until none is left. A deliberate quotation goes in
  quotes or backticks, which the detector skips; never put a `locale-ok` marker in an issue.
- Read the title, the headings and the tables yourself: it skips tables and short headings.
- It knows Portuguese and English. For another language, or with `code-locale` not installed, say in
  the preview that the language was not measured, and go on.

## Workflow

1. **Parse** — the argument is the idea. Empty → ask for it and stop until answered. A request to refine the
   text of an issue it names → *Refine an issue the person names*, not a new item.
2. **Preflight** — `gh auth status` must list the `project` scope; missing → print
   `gh auth refresh -s project,read:project` and stop (zero side effects). Detect mode and load
   config (see `references/backlog-config.md`):
   - cwd inside a git repo → **repo mode**, config `.github/backlog.yml` (walk up to repo root;
     also check for a workspace `backlog.yml` one level above the repo — repo config wins).
   - cwd not a repo but visible subdirectories (name not starting with `.`) are git repos →
     **workspace mode**, config `backlog.yml` in cwd.
   - No config → **setup wizard** (below), then continue.
   - With the config loaded, run `python3 <this-skill>/references/check-board.py` from the repository or
     workspace root and read only its first two lines. The first is the board. Exit 0: nothing to say. Exit 1:
     one line in the preview (step 9). Exit 3: one line in the preview saying the board was not checked, and why;
     except when the output says the check is turned off in the configuration, then nothing. The second, with
     exit 0 or 1, is the cards: `0 stalled, 0 closed outside Done` is nothing to say; any other count, or
     `not checked`, is one line in the preview. Whatever the answer, `python3` missing included (that is "not
     checked"), it never stops the run.
3. **Context collection** — read the target repo(s) for related modules/files, existing similar
   features, naming and test conventions, docs (README/CLAUDE.md), and the **identifier vocabulary
   already in use** for the concepts the idea names. Read it yourself when a handful of searches
   covers it; hand it to an Explore subagent only when it passes the three tests of
   `agent-delegation`, which in workspace mode usually means one per candidate repo, in parallel.
   State model and effort in the call: its `light` tier, unless the reading needs judgement. Conclude
   which repos the idea affects and each repo's role.
4. **Duplicate check** — `gh issue list -R <repo> --search "<key terms>" --state open`. Strong
   candidate → show it and ask whether to continue, enrich the existing issue instead, or cancel. Choosing
   to enrich, with the number when there is more than one candidate, names that issue: go to *Refine an issue
   the person names*.
5. **Gap questions** — only for essentials the repo cannot answer (e.g. which provider, which of
   two plausible scopes). Batch them in one round.
6. **Split decision** — before any draft, in every run. List the results the idea asks for, each in one
   sentence a person could check, and decide how many items it becomes. One item is one result that fits
   in one pull request (one per affected repository) and can be merged and checked without waiting for a
   later part.
   - **Split** when two results are useful separately, when one part must be ready or decided before
     another can start, or when the whole would be L or XL.
   - **Keep whole** the tests, docs, spec change and the two ends of the same result: never split by
     layer or by kind of work. A part nobody could check on its own joins its neighbour.
   - **Order** by real dependency, then by value and risk; only the first becomes a blocker link, the
     second is Priority.

   More than one result, or a whole that looks L or XL → read `references/split-decision.md` before
   deciding. Steps 7 and 8 then run once per item; the preview and the approval stay one.
7. **Spec-rite triage** — for each target repo that runs a spec-driven workflow; skip only when none
   does. Detect the workflow where it lives for that repo, never in the cwd alone: in repo mode the
   nearest `openspec/` from the cwd up to the git root, inclusive; in workspace mode
   `<repo>/openspec` of each affected repo. The CLI takes no path, so it runs from that directory:

   ```bash
   # repo mode: from the cwd up to the git root, inclusive; the nearest openspec/ is the workflow
   dir=""; if root="$(git rev-parse --show-toplevel 2>/dev/null)"; then
     root="$(cd "$root" && pwd -P)"; dir="$(pwd -P)"   # both through this shell: Git Bash C:/ vs /c/
     until [ -d "$dir/openspec" ] || [ "$dir" = "$root" ] || [ "$dir" = / ]
     do dir="$(dirname "$dir")"; done
   else echo 'not inside a repository: workspace mode sets dir="$PWD/<repo>" once per affected repo'
   fi
   # workspace mode: no walk; once per affected repo, dir="$PWD/<repo>" (that repo's root only)
   if [ -z "$dir" ]; then :                            # outside a repository nothing is detected here
   elif [ -d "$dir/openspec" ]; then
     echo "workflow-dir: $dir"                         # where every openspec command runs from
     grep -m1 '^schema:' "$dir/openspec/config.yaml"   # which schema it runs; absent → vanilla
     (cd "$dir" && openspec list)                      # an open change may already cover the work
   else echo "no spec-driven workflow in this repo"; fi
   ```

   Read that repo's `spec_rite.policy` with the precedence in `references/backlog-config.md`; absent
   at every level it reads, with the workflow present ⇒ `required`. Then propose the verdict — in
   workspace mode, one per affected repo that runs the workflow: a verb-led change id (`add-`,
   `update-`, `remove-`, `refactor-`) plus the capabilities its delta will touch, or the waiver line
   and the reason it is legitimate. An existing open change that already covers the idea is named
   instead of a new one. Protocol, which this step does not restate: the file
   `skills/execute-backlog/references/spec-rite.md` in the `execute-backlog` skill.
8. **Draft** — decide the language first (*Language of the item*). Then **read
   `references/issue-template.md` whole, in every run, before writing a line**: the order, the section
   names and the collapsed block come from it, never from memory or from another issue. Fill it,
   headings included; omit sections that do not apply. When the item
   produces code, fill the **Glossary** from the vocabulary harvested in step 3
   before deciding any new name; a term neither the codebase nor the user resolves becomes a gap
   question in step 5, never a translation invented here (`code-locale`). Fill the **Execution
   profile** of such an item too, while the context is fresh: slices, tier and reason. Workspace
   mode adds *Affected repositories* (role per repo) and elects the **primary affected repo** (issue
   home, unless `issues_repo` is configured). Then propose the card, each value with a 1-line
   rationale (*Field guidance* in the template; the commands are in `references/gh-projects.md`): type,
   labels, field values and the links. A value that is not among the options GitHub returned leaves its field
   empty, without a question here, and the preview names it (an empty options array is an organization field:
   read its options first, *Failure rules*):
   - **Type** — read from the owner of the repository that will hold the issue, which may not be the
     owner of the board: `gh api orgs/REPO_OWNER/issue-types`. A 404 is an owner without types.
   - **Blocker** — only an open issue that prevents this work from starting. A related issue, or one
     already closed or merged, is not a blocker.
   - **Links of a split** — an issue that already exists and is split is the parent of its parts, even of
     two, and its text is not edited. A new idea gets a parent issue when it becomes three or more
     (*Parent item* in the template); when it becomes two, there is no parent. The parts are sub-issues of
     the parent. With or without one, a part that waits for another takes the blocker link.
9. **Preview + approval** — a body that does not open with *Summary* did not come from the template:
   back to step 8. With the preview ready and before showing it, have it questioned and correct it: one call for the whole
   preview, none when every item is `XS`, unless a standing rule of the person or the project asks for it. When, what to send and what to do with each question is the file
   `skills/execute-backlog/references/devils-advocate.md` in the `execute-backlog` skill, read before the call; not installed → go on, and the
   preview says `Not questioned (draft): agent not available, update the plugin and run /reload-plugins`. The preview carries the line of that file, and the questions still open. Show the complete issue markdown, target repo, assignees (empty, with the reason, unless
   the config's `assignees` or the person names someone: `execute-backlog` assigns whoever runs it), the spec verdict
   and the whole card: type, parent, blockers, labels and field values, with the empty ones shown as
   empty; one left empty because its option does not exist shows the value proposed and the options there are. An owner without issue types, or a `gh` older than 2.94.0, is a warning here naming what is
   left out; the creation goes on with the labels. Say **how many items and why**, always: one line for a
   single item, plus the reason when it is L or XL and stays whole. A split opens with the sequence, in
   the conversation's language, before any body: order, title, what it delivers, what it waits for, size
   and what can run in parallel (*Show it* in `references/split-decision.md`). Then every issue in
   creation order; a part without a number yet is named by its title. The person may merge, split,
   reorder or drop parts. Name the language of the item and the source that decided it. When the conversation is in another language, open with a summary in the
   conversation's language carrying everything the approval covers: title, goal, scope, what stays
   out, acceptance criteria, the card and the spec verdict; the full body comes beside it, in
   the item's language. "See the criteria in the body" is not a summary: whoever approves may not
   read that language. When the check of step 2 found deviations, add one line, in the conversation's
   language, with how many are broken and how many are different, and the command that shows the report:
   "Board my-org/1 is out of the standard: 6 broken, 6 different. Full list:
   `python3 <this-skill>/references/check-board.py`". When its second line counted cards, add one line with
   the two counts and the same command, also on a board in the standard: "Board my-org/1: 5 cards stalled for more
   than 7 days, 0 closed outside Done. Full list: …". Cards not checked: one line with the reason. It is only a
   warning: never move, close or comment on those cards. The check changes nothing on the board; correcting
   it is a separate offer, made after the item is created (*Bring the board to the standard*). Only
   proceed on explicit approval.
10. **Create** — in order, capturing outputs (exact commands in `references/gh-projects.md`):
   `gh issue create` with type, parent, blockers and, only when named, assignees → `gh project item-add` → `gh project item-edit`
   per configured field. A split goes parent first, then the parts in dependency order, so every link
   points at an issue that exists. A parent that already existed is not created again: only the parts are.
   Never repeat a failed create before looking for the issue. Repeat the add (and the Status
   default) for every board in `extra_projects`, when configured — an issue can live on several Projects
   at once (see `references/backlog-config.md`).
11. **Read back and report** — read each card from GitHub and compare it with the approved one. Report
   the issue URL, what GitHub confirmed, the spec verdict recorded, any warnings, and every value left
   empty with the command that fills it. A parent without Size and Estimate, or an item that has no
   parent or blocker, is complete. With the board out of the standard, end with the offer to correct it
   (*Bring the board to the standard*).

## Refine an issue the person names

The one case that edits an issue that existed before this run. The person names it as **the one to change**, by
number or URL, by choosing it in step 4, or by answering "refine first" to `execute-backlog` about the issue it is
running. An issue only
mentioned ("like #12"), a candidate nobody chose, or a related one is never edited. Not sure which one → ask. A
request to split an issue is not this: its text stays as it is (step 8).

1. Steps 2 and 3 as for a new item. Read the issue with its comments and card, and save its title and body to files.
2. Ask only what neither the issue nor the repository answers (step 5). Work that became several results →
   step 6: from there it is a split, the text of this issue is not edited, and the preview says so.
3. Change what is missing or wrong, and nothing else. The issue keeps its own language, its wording where it is
   right, and every checked box with its text: a new requirement is a new, unticked line. A new section takes its name from *Section names* in
   `references/issue-template.md`, and the spec verdict is step 7.
4. Have the change questioned as in step 9, sending the old text and the diff; a question about a part the request does not touch is
   shown as open, not corrected. Preview, explained in the language of the conversation: the URL and title of the issue, who holds it and any
   open pull request, the diff of the text with what each change is for, the sections that stay as they are, and
   the empty card values it would fill. The Status is never one of them: the column belongs to
   `execute-backlog`. An issue that is not on the board stays off it: give the `item-add` command. Wait for an
   explicit approval.
5. Read the issue again. Title or body different from the saved ones → write nothing, and make a new preview
   from the current text. The same → write, and read it back (*Refine an existing issue* in
   `references/gh-projects.md`).
6. Report the URL and what changed. An execution that waits for it starts again with `/execute-backlog <n>`.

## Setup wizard (first run, per repo/workspace)

1. Discover candidate owner(s) from git remotes (`git remote get-url origin`; workspace mode:
   remotes of child repos — they normally share one org).
2. `gh project list --owner <owner>` → user picks the Project (auto-pick if exactly one, confirm).
3. `gh project field-list <n> --owner <owner> --format json` → map standard fields by name
   (Status, Priority, Size, Estimate — case-insensitive; report unmapped names).
4. Pick the default Status for new items (suggest "Backlog" if present).
5. Write the config file, show it, suggest committing it so the whole team inherits the setup.
6. Run the board check of step 2 now, once for this run, and show its first line: the state of the board, in the
   standard, out of it, or not checked and why. No offer here: the item comes first, and the offer closes the report (step 11).

## Bring the board to the standard

Offer it when the check reports deviations and the person is not in the middle of creating an item, or
when they ask for it. One board per run, and the person approves, never you:

1. Run `python3 <this-skill>/references/check-board.py --apply`. It writes nothing: it shows the changes,
   what is left for the screen, the views that stay, and a code.
2. Show the whole list in the conversation's language, the proposed description and README included, and
   wait. The code is not an approval: pass it only after the person said yes to that list.
3. Run it again with `--approve <code>`. A code the script refuses means the board changed: show the new list
   and ask again.
4. Report what was done, what GitHub refused, the path of the saved copy, the result of the comparison of
   the cards, and the clicks that are left, each with its place.

Exit 4 is a partial result: say what is missing. Running step 1 again is safe, because the list is made
from the board as it is. The script deletes nothing; a view the person does not want is theirs to delete.

A new board starts as a copy of the template and needs this one run, because GitHub does not copy the description or the
README. The steps, and how to set the options of a view through its address and confirm that they were saved, are in
`references/gh-projects.md` (*Create a board from the template*, *Set the options of a view through the address*).

## Failure rules

| Failure | Behavior |
|---|---|
| Missing `project` scope | Stop before any write; print the exact `gh auth refresh` command. |
| Config invalid / Project not found | Report the exact `gh` error; create nothing. |
| Owner has no issue types, or `gh` older than 2.94.0 | Warn in the preview, leave out what is not available, go on with the labels. |
| `gh issue create` exits non-zero | The issue may exist, with no type, parent or link. Look for it and repair it; create again only if it is not there. In a split, finish it before the parts that depend on it. |
| Board out of the standard, or not checked | One line in the preview with the counts, or saying it was not checked and why. Never stops the run; the issue is still created after the approval. |
| Stalled cards, closed issues outside Done, or cards not checked | One line of its own in the preview. Never stops the run and never touches a card. |
| Configured field absent in Project | Warn + skip that field; still create the issue. |
| `item-add`/`item-edit` fails after issue creation | Keep the issue; report it + the exact manual recovery command. |
| `extra_projects` board unreachable / field missing there | Warn + skip that board; the primary Project and the issue stand. A mirror is never a reason to fail the run. |
| Select option or issue type not found for a proposed value | Never guess another: leave the field empty and go on. The preview names the value and the available options, and the person may pick one there. |
| Select field with an empty options array | Likely an org **issue field** mirrored into the board — resolve options via `GET /orgs/<owner>/issue-fields` and set through the issue-field-values endpoint (see `references/gh-projects.md`), not `item-edit`. |

