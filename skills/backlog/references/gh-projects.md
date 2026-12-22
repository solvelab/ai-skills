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
  --assignee LOGIN \
  --label enhancement                        # only labels that exist: gh label list -R OWNER/REPO
# → prints the issue URL; capture it.

gh project item-add NUM --owner OWNER --url ISSUE_URL --format json --jq .id
# → ITEM_ID (PVTI_…)
```

Pass only the options the item has; `--assignee` only when the config's `assignees` or the person names a login. `--parent` and `--blocked-by` take a number or a URL; the URL also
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

## Refine an existing issue

Only the one issue the person names as the one to change, after its preview is approved (*Refine an issue the
person names* in `../SKILL.md`). **Before the preview**, save what is there and start the new text from it.
Keep these files in one temporary folder outside the work tree, the same for both blocks:

```bash
gh issue view <n> -R OWNER/REPO --json title,body --jq '.title, .body' > old-<n>.txt    # line 1: the title
tail -n +2 old-<n>.txt > new-<n>.md                         # edit this file in place: same line endings
tail -n +2 old-<n>.txt | diff -u - new-<n>.md               # after the edit: the diff of the preview
```

**After the approval**, in a call of its own. Never save `old-<n>.txt` again here: it would hide a change made
while the person was reading.

```bash
if ! gh issue view <n> -R OWNER/REPO --json title,body --jq '.title, .body' > now-<n>.txt
then echo "not read: nothing written"
elif ! cmp -s old-<n>.txt now-<n>.txt; then echo "changed after the preview: nothing written"
else gh issue edit <n> -R OWNER/REPO --body-file new-<n>.md
  gh issue view <n> -R OWNER/REPO --json title,body --jq '.title, .body' > after-<n>.txt; head -1 after-<n>.txt
  if [ "$(tail -n +2 after-<n>.txt)" = "$(cat new-<n>.md)" ]
  then echo "read back: the approved body; the title is the line above"; else echo "read back: NOT the approved body"; fi
fi
```

A new title was approved too → add `--title 'TITLE'` to the `gh issue edit` line, and compare the title printed.
Changed after the preview → start again from the first block, with a new preview. Approved card values are filled
with *Fill what is missing* and *Set fields*, Status never.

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
| Read Type in a view, the column limit, the sum of a field | Not in the answer; neither written |
| Read the sort and the grouping of a saved view | Answered: `sortByFields` and `groupByFields` of the view. On 2026-12-13 Delivered answered `Closed DESC` and no grouping on 11 of 11 boards; `check-board.py` compares them. After a save on the screen the answer showed the new value on the first read, about 4 s later, in 3 of 3 saves (2026-12-14, polled every ~1.5 s) |

- A view's sort by Closed is the one order the script never writes: it is `by_hand` in `board-standard.json`, so `--apply`
  neither tries it nor fails to converge because of it, and the check reports it as *different* until it is set on the screen.
- REST creates views at `orgs/OWNER/projectsV2/NUM/views` and `users/LOGIN/projectsV2/NUM/views`. GitHub's
  docs name `user_id` in the second one, but the numeric id answered 404 and the login worked.
- `createProjectV2IssueField` links an issue field of the organization (such as Priority) to a board that lacks it.
- GitHub accepts two views with the same name on one board.

## Create a board from the template

The template is the board with `template` true (the standard is taken from it):

```bash
gh api graphql -f query='query{organization(login:"OWNER"){projectsV2(first:50){nodes{number title template}}}}' \
  --jq '.data.organization.projectsV2.nodes[] | select(.template) | "\(.number) \(.title)"'
gh project copy TEMPLATE_NUM --source-owner OWNER --target-owner OWNER --title "TITLE" --format json --jq '.number,.url'
gh project edit NEW_NUM --owner OWNER --visibility PRIVATE      # a copy is not public unless you say so
```

The copy brings the columns, fields, automations, views (with Type, order, limit and sum) and no cards, but **not the
description and the README**: GitHub does not copy them. Complete it with one run of the standard (the first call writes
nothing and prints a code):

```bash
python3 skills/backlog/references/check-board.py --board OWNER/NEW_NUM                 # expect: 0 broken, 2 different
python3 skills/backlog/references/check-board.py --board OWNER/NEW_NUM --apply         # the list and a code
python3 skills/backlog/references/check-board.py --board OWNER/NEW_NUM --apply --approve CODE
python3 skills/backlog/references/check-board.py --board OWNER/NEW_NUM                 # expect: in the standard
```

A view the run cannot finish is listed with where to click. Point the `project` of the backlog config at the new board when it
is the board of a repository.

## Set the options of a view through the address, and confirm them

What the API cannot write (Type in a view, the order by Closed, the grouping) is set on the page of the view. Opening the page
with the options in the address puts them in the view as *unsaved*; the **View** button then offers **Save view**, which opens the dialog *Save display options for VIEW?*: nothing is written until its second **Save** is clicked, and the page keeps looking right without it. Observed on
2026-12-13 (#346), not described in GitHub's documentation, so the names may change:

```
https://github.com/orgs/OWNER/projects/NUM/views/VIEW_NUMBER
  ?sortedBy[direction]=desc&sortedBy[columnId]=Closed&groupedBy[columnId]=
  &visibleFields=["Title","Status","Linked pull requests","Parent issue","Sub-issues progress","Closed",FIELD_ID,"Type"]
```

(brackets and quotes percent-encoded in the real address.) `sortedBy` is the order, an empty `groupedBy[columnId]` is no
grouping, and `visibleFields` lists the built-in fields by name and the fields of the board by number (`databaseId` from
`gh project field-list`, or `fields.nodes[].databaseId` of the query in `check-board.py`). The view number is the one in the
address of the view, shown by `check-board.py` in each *where*.

**Confirm; a save is not proved by the page looking right.** In #346 two views looked saved and were not. After **Save view** and the **Save** of the dialog (the unclicked second **Save** may be what left two views unsaved in #346; not proved),
open the view again in a new load and read what the page itself carries: the JSON in `#memex-views` (each view's `visibleFields`,
`sortBy`, `groupBy`) with `#memex-columns-data` to turn field numbers into names (in `sortBy` and `groupBy` the numbers are `databaseId`). Then run
`check-board.py --board OWNER/NUM`: the order and the grouping are read by the API, but a save made seconds ago may not show yet (3 saves showed within 5 seconds on 2026-12-14),
so ask again after a few seconds before calling it unsaved. Type, the limit and the sum are confirmed only on the page.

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
