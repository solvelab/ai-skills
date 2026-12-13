# gh recipes — GitHub Projects v2

Everything below is plumbing for the workflow in SKILL.md. `OWNER` = `project.owner`, `NUM` =
`project.number` from config.

## Preflight

```bash
gh auth status 2>&1 | grep -i 'token scopes'      # must contain 'project'
# missing → tell the user to run:  gh auth refresh -s project,read:project
```

## Discovery

```bash
gh project list --owner OWNER --format json --jq '.projects[] | {number, title}'
gh project view NUM --owner OWNER --format json --jq '{id, title}'          # .id = PROJECT_ID (PVT_…)
gh project field-list NUM --owner OWNER --format json                       # fields + select options
```

Resolve a field and a select option by name (case-insensitive):

```bash
gh project field-list NUM --owner OWNER --format json --jq '
  .fields[] | select(.name | ascii_downcase == "status")
  | {fieldId: .id, options: (.options // [])}'
# option id: .options[] | select(.name | ascii_downcase == "backlog") | .id
```

## Issue types and blockers (before the preview)

```bash
gh --version      # --type, --parent and --blocked-by exist since 2.94.0
# the owner of the repository that will hold the issue, which may not be the owner of the board
gh api orgs/REPO_OWNER/issue-types --jq '.[] | select(.is_enabled) | .name'
# is the candidate blocker still open?
gh issue view BLOCKER_URL --json state,title --jq '"\(.state) \(.title)"'
```

`HTTP 404` (exit 1) means the owner has no issue types, as in a personal account: leave `--type` out.
Any other error means the types were not read, which the preview says in those words.

## Create and place the item

```bash
gh issue create -R OWNER/REPO --title "TITLE" --body-file /tmp/body.md \
  --type TYPE \
  --parent PARENT_URL \
  --blocked-by BLOCKER_URL,OTHER_BLOCKER_URL \
  --label enhancement                        # only labels that exist: gh label list -R OWNER/REPO
# → prints the issue URL; capture it.

gh project item-add NUM --owner OWNER --url ISSUE_URL --format json --jq .id
# → ITEM_ID (PVTI_…)
```

Pass only the options the item has. `--parent` and `--blocked-by` take a number or a URL; the URL also
reaches another repository.

**A failed create may have created the issue.** When the type, the parent or a blocker does not exist,
the command exits 1 (`type "Nope" not found; available types: Task, Bug, Feature`, `resolving --parent
reference "999": …`), prints no URL, and the issue is already there with its title and body, and no
type, parent or link. Running it again makes a duplicate. After any non-zero exit, look first:

```bash
gh issue list -R OWNER/REPO --state open --limit 5 --json number,title,url
```

Found, by its title → take its URL, fill the card with *Fill what is missing*, and go on to `item-add`. Not found →
fix the cause and create. Observed 2026-12-13 with gh 2.106.0.

**Always run `item-add`**, for a sub-issue too. The board automation *Auto-add sub-issues to project*
may have put it there already; the command then returns the id of the same card, never a second one.

**Capture that id — do not look it up again.** A freshly added item is not immediately visible to
`gh project item-list`: querying it right after `item-add` returns an empty result, and the
`item-edit` call then fails with `Could not resolve to a node with the global id of ''`. The same
query returns the item (with the identical id) once the board catches up. Observed 2026-08-06 on
Projects v2 with gh 2.92.0.

## Set fields (one call per field)

```bash
# single-select (Status, Priority, Size):
gh project item-edit --project-id PROJECT_ID --id ITEM_ID \
  --field-id FIELD_ID --single-select-option-id OPTION_ID

# number (Estimate):
gh project item-edit --project-id PROJECT_ID --id ITEM_ID --field-id FIELD_ID --number 5

# text / date:
gh project item-edit --project-id PROJECT_ID --id ITEM_ID --field-id FIELD_ID --text "…"
gh project item-edit --project-id PROJECT_ID --id ITEM_ID --field-id FIELD_ID --date 2026-07-18
```

## Read the card back (evidence for the report)

```bash
gh issue view ISSUE_URL --json issueType,parent,subIssues,blockedBy,labels,projectItems --jq '
  {type: .issueType.name, parent: .parent.url, sub_issues: .subIssues.totalCount,
   blocked_by: [.blockedBy.nodes[].url], labels: [.labels[].name],
   boards: [.projectItems[] | {title, status: .status.name}]}'
gh project item-list NUM --owner OWNER --limit 1000 --format json --jq '
  .items[] | select(.content.url == "ISSUE_URL")
  | {id, status: .status, fields: .}'
```

`--limit` is not optional: the default is 30 items, so on a larger board the item just
added is missing from the answer (measured 2026-12-12 on a 102-item
board: 30 returned, none of them the newest issues). An item that is missing from this answer right
after `item-add` is the delay described above: ask again before calling a field empty.

Compare the answers with the approved card. The *blocked by* link is what the API proves; the "Blocked"
icon on the board is drawn by GitHub from it. A client that answers `Unknown JSON field` lists the ones it
has: ask again without that one and report it as not read.

### Fill what is missing

```bash
gh issue edit ISSUE_URL --type TYPE
gh issue edit ISSUE_URL --parent PARENT_URL
gh issue edit ISSUE_URL --add-blocked-by BLOCKER_URL         # undo: --remove-blocked-by
gh issue edit ISSUE_URL --add-label NAME
```

A board field is filled with its `gh project item-edit` line from *Set fields*, or with the call in *Org
issue fields* below when it is one of those.

## Org issue fields (Priority/Effort mirrored into the board)

A single-select field that `gh project field-list` returns with an **empty options array** is
usually not a Project custom field but an **organization issue field** mirrored into the board
(`updateProjectV2Field` fails with "Only custom fields can be updated"). Handle it at the issue
level instead:

```bash
# discover org-level fields + their option names/ids
gh api /orgs/OWNER/issue-fields

# set a value on the issue (value = option NAME as a string)
echo '[{"field_id": FIELD_ID, "value": "Medium"}]' | \
  gh api -X POST /repos/OWNER/REPO/issues/NUM/issue-field-values --input -

# verify
gh api /repos/OWNER/REPO/issues/NUM/issue-field-values \
  --jq '.[] | "\(.issue_field_name) = \(.single_select_option.name)"'
```

Only use option names returned by `/orgs/OWNER/issue-fields`. The board mirror may lag behind
`gh project item-list`; the issue-field-values endpoint is the source of truth.

## What the API cannot do on a board

Measured on 2026-12-13 with `gh 2.106.0`, on temporary boards. `check-board.py --apply` works around what it
can and lists the rest for the screen.

| Wanted | What GitHub answers |
|---|---|
| Show Type in a view that exists | `updateProjectV2View`: "Visible fields must be available in the view" |
| Change the sort or the grouping of a view that exists | No input for it in `updateProjectV2View`; only a new view created by REST takes them |
| Create a view that shows or sorts by Closed | REST: `400`, `unsupported_ids`. The mutation then adds Closed as a visible field; the sort is a click |
| Turn an automation on | No mutation. Only reading and `deleteProjectV2Workflow` |
| Column limit, sum of a field | Neither read nor written |

- REST creates views at `orgs/OWNER/projectsV2/NUM/views` and `users/LOGIN/projectsV2/NUM/views`. GitHub's
  docs name `user_id` in the second one, but the numeric id answered 404 and the login worked.
- `createProjectV2IssueField` links an issue field of the organization (such as Priority) to a board that lacks it.
- GitHub accepts two views with the same name on one board.

## Duplicate check

Search **key terms**, never the candidate title verbatim. GitHub's search drops punctuation-bearing
tokens, so a conventional-commit style title finds nothing: measured on this catalog, an issue titled
`refactor(r3f): split the 10 r3f skills into SKILL.md + references/` was found by
`split r3f skills`, `r3f references split` and `r3f` — and **not** by `refactor(r3f)`, which
returned zero. A verbatim search reporting "no duplicate" is the failure mode to avoid.

```bash
gh issue list -R OWNER/REPO --search "KEY TERMS in:title,body" --state open \
  --json number,title,url --limit 10
```

## Recovery (partial failure — never delete the issue)

| Failed step | Recovery command to report |
|---|---|
| `gh issue create` | look for the issue before anything else (*Create and place the item*) |
| type, parent or blocker left empty | the `gh issue edit` line of *Fill what is missing* |
| `gh` older than 2.94.0 | the same `gh issue edit` lines, to run after updating `gh` |
| `item-add` | `gh project item-add NUM --owner OWNER --url ISSUE_URL` |
| `item-edit` on field X | the exact `gh project item-edit …` line with resolved IDs |
| label didn't exist | `gh label create NAME -R OWNER/REPO` then `gh issue edit URL --add-label NAME` |
