# Split sets — one part at a time, until the parent can close

An idea split by the `backlog` skill is a parent issue and its parts, linked as sub-issues. When an idea
becomes several items is decided there (`skills/backlog/references/split-decision.md`); this page only says
how the set is executed. Read it when step 2 finds a parent or parts.

## Read the set

Run **this query**, on the **parent**, whether the request named the parent or one of its parts. Reading each
part with `gh issue view` does not replace it: that command returns no priority and says nothing about it, and
the set would look as if no part had one. `BOARD_OWNER` and `BOARD_NUMBER` are the config's `project`. It only reads:

```bash
gh api graphql -f o=OWNER -f r=REPO -F n=PARENT_NUMBER -f query='
query($o: String!, $r: String!, $n: Int!) { repository(owner: $o, name: $r) { issue(number: $n) {
  title state subIssuesSummary { total } projectItems(first: 20) { nodes { ...card } } ...links
  subIssues(first: 100) { nodes {
    title url state stateReason subIssuesSummary { total completed } ...links
    issueFieldValues(first: 20) { nodes { ... on IssueFieldSingleSelectValue {
      name field { ... on IssueFieldSingleSelect { name options { name } } } } } }
    projectItems(first: 20) { nodes { ...card } } } } } } }
fragment links on Issue { issueDependenciesSummary { blockedBy }
  blockedBy(first: 50) { nodes { title url state } }
  closedByPullRequestsReferences(first: 10) { nodes { url state } } }
fragment card on ProjectV2Item { project { url }
  status: fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
  priority: fieldValueByName(name: "Priority") { ... on ProjectV2ItemFieldSingleSelectValue {
    name field { ... on ProjectV2SingleSelectField { options { name } } } } } }' \
  --jq 'def card: [.projectItems.nodes[]
    | select(.project.url // "" | ascii_downcase
      | endswith("/BOARD_OWNER/projects/BOARD_NUMBER" | ascii_downcase))] | first;
  def ranked: .name as $name | {name: $name, rank: ([.field.options[].name] | index($name))};
  def waits: [.blockedBy.nodes[] | select(.state == "OPEN") | {title, url}];
  def links: {waits_for: waits, hidden_blockers: (.issueDependenciesSummary.blockedBy - (waits | length)),
    open_prs: [.closedByPullRequestsReferences.nodes[] | select(.state == "OPEN") | .url]};
  .data.repository.issue | {title, state, column: card.status.name, total: .subIssuesSummary.total,
    read: ([.subIssues.nodes[] | values] | length)} + links + {parts: [.subIssues.nodes[] | values
      | {title, url, state, reason: .stateReason, column: card.status.name,
        own_parts: .subIssuesSummary.total, own_parts_open: (.subIssuesSummary | .total - .completed),
        priority: ([.issueFieldValues.nodes[] | select(.field.name == "Priority") | ranked]
          + [card.priority | select(.name) | ranked] | first)} + links]}'
```

The parts come in the order the parent shows them. `Status` and `Priority` are the names the config gives in
`fields`. **`read` smaller than `total`** means there are parts this account cannot see, and a query that fails
means the set was not read. Say which. With hidden parts, a visible one may still be proposed, but no part is ever
the last one and the parent is not closed. With a failed query, propose nothing.

An open blocker of the parent itself is named before the proposal, with the question of step 3.

## Choose the next part

Each open part is in one of three states, checked in this order:

| State | How to tell |
|---|---|
| under way | an open pull request, or its card past the ready column |
| waiting | something in `waits_for`, or `hidden_blockers` above zero |
| free | none of the above |

An open part that has parts of its own is not judged by its card. Its own blockers still count. With none, read its
set in the same way: it is free when one of its parts is, and proposing it means proposing that part. With all its
parts closed, it only needs closing: go to *Every part closed* for it.

The next part is the **first free one**: lowest `priority.rank` first, then the order in the parent. The rank is
the position in the field's own options; the REST list of an organization's fields comes in alphabetical order
and would put Low before Medium. A part with no priority comes after those that have one.

Show every part in the conversation's language: title, state, what it waits for, priority. Then:

- **One or more free** → propose the next, name the other free ones, and wait. The person may pick another,
  a part under way included: resuming it goes by its own card and pull request, in step 2.
- **None free** → stop. Name what each waiting part waits for and which parts are under way. No card moves.
- **Every part closed**, none with `own_parts_open` above zero → there is nothing to implement: go to *Every part
  closed*. One with it above zero → name it and its open parts, and stop.
- **The parent is already closed** → say so and stop, naming any part still open.

The chosen part starts at step 1 as an issue of its own. A request that named a part directly is already the
choice: run that part, with no proposal. Say it when the parent is already closed, and name the part's
`hidden_blockers`, and the parent's own open blockers, in the question of step 3.

## The parent's card

The parent's card follows the part that starts, at the same two moments: step 4 and step 8. Move the part
first, then the parent, with the same script:

- Parent's card **before** the part's column → move it there through each column in between, one call after the
  other, and never beyond in progress here. The parent has no moments of its own, so this is not a skipped column. It also applies when a resumed
  part was already ahead of its parent.
- Parent's card **already there or past it** → leave it. Do not call the script: it would refuse to go back, and
  a refusal stops the run.

It goes to the review column only together with the last part, in step 14, when the pull request closes the parent
too. A parent that is not on the board is reported and the run goes on. The done column follows the merge: when
it closed the parent, the closing check of step 15 moves the parent's card there too, with
`move-card.py <parent> --to done`, if the board's workflow did not.

## The last part

The part being executed is the last one when the whole set was read and **every other part is closed**. A part
open in review does not count as closed, and neither does a closed part with `own_parts_open` above zero. Then, in the
acceptance sweep (step 12):

1. Check each criterion of the parent with evidence, under the rules of `acceptance-tracking.md`. They are
   about the whole set, so exercise the parts together: "part 3 is done" proves none of them.
2. A part closed as not planned or as duplicate delivered nothing: name it, and look for what it leaves unproven.
3. Tick the proven ones in the parent's body, and put the others in the same question as the part's own gaps.
4. A parent with no criteria has nothing that can be proven: it stays open, and the report asks the person.

Right before writing the pull request body, **read the set again**: a part may have been added or reopened.

- **This is still the last part, every criterion of the parent is proven and the parent is in this repository** → the body carries two lines,
  `Closes #<part>` and `Closes #<parent>`. Each issue needs its own keyword.
- **The same, with the parent in another repository** → `Relates to <parent-url>`, and the report gives the command
  of the next section, to be run after the merge.
- **Anything else** → only `Closes #<part>`. The parent stays open, and the body and the report name the
  criteria without proof. A person accepting the gap does not prove it: they close the parent themselves.

**Outside its closing line, the parent appears in a body or commit only as `Relates to #<parent>`.** GitHub reads the
keyword and ignores the negation: a merged pull request that said "does not close #62" closed 62.

## Check what the pull request closes

For every part, last or not: `gh pr view <pr> --json closingIssuesReferences`. The list must be exactly the
intended one. GitHub may take some seconds to fill it; read it again before concluding that one is missing. A
parent listed by mistake is removed from the body before the report.

Between that and the merge, the set can still change. The report of a last part says: "a part added or reopened
before the merge makes the second closing line wrong". And when the parent's `open_prs` is not empty while a
part other than the one that pull request delivers is open, name the pull request and ask for that line to be
removed before the merge, whatever part is being executed.

## Every part closed

The parent is open and no part is left. It happens when the last two parts were in review together, or when the
last one needed no pull request. GitHub does not close the parent by itself. Sweep its criteria on the default branch
as above, tick the proven ones, report the others, and hand the closing over with the exact command:

```bash
gh issue close PARENT_NUMBER -R OWNER/REPO
```

The skill never runs it. With a criterion unproven, hidden parts or a part with `own_parts_open` above zero, say which and do not offer the command. Missing
work is a new part, created with the `backlog` skill.

## Where the set stands, in the report

One line at the end of the run of any part:

- **More parts** → the part that comes next, counting this one as merged: a part that waits only for this one is
  free after the merge, and the line says so.
- **None free after this one** → what the others wait for.
- **This was the last** → the set is done once the pull request is merged, or what keeps the parent open.

The question of step 14 offers the merge of this part, and after it the closing check (step 15 in SKILL.md)
names the part the merge left free, or that the set is done.

## A finding set apart

A finding that belongs (*Findings during the run* in `references/execution-flow.md`) and that the person
prefers to separate becomes an item of its own, through the `backlog` skill, with its preview and its approval:

- **The issue being executed is a part of a set** → the new item is another part of the same parent. This part
  is then not the last one, and the parent stays open: with the pull request already open, take the parent's
  closing line out of its body. The script refuses to go back, so a parent's card already in review is
  reported, for the person to move it back to in progress.
- **It stands alone** → the new item stands beside it and names it in its context. The issue does not become
  a parent: its text was not split, and its own criteria are checked in this run. A criterion that depends on
  what was set apart is a gap by the person's decision, and the pull request names the new item beside it.

Once the pull request of this run is open, offer to execute the new item **in this same session**. It starts
at step 1, as any issue. When it needs the code of that pull request, it takes the blocker link, and the
offer says that it starts after the merge.

## An item that proved too large

Found in the re-analysis (step 5), before the spec change and the plan. The signals are those of
`skills/backlog/references/split-decision.md`, sections 1 to 3, read against the code and not the title. An item already
estimated L or XL, or that says why it stays whole, had this decided: do not ask again unless the analysis found
independent results it does not name.

Show the results found, one sentence each, and ask:

- **Go ahead whole** → the plan records the reason.
- **Split first** → stop. No branch and no spec change exist yet, and the card stays in the ready column, which
  the answer says. Give the request for the `backlog` skill: "split #<n> into parts, with #<n> as their parent".
  The issue already exists and holds the whole scope, so it is the parent even of two parts, and its criteria
  are checked when the last one is executed.
