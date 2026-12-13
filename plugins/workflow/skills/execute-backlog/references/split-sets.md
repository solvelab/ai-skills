# Split sets — one part at a time, until the parent can close

An idea split by the `backlog` skill is a parent issue and its parts, linked as sub-issues. When an idea
becomes several items is decided there (`skills/backlog/references/split-decision.md`); this page only says
how the set is executed. Read it when step 2 finds a parent or parts.

## Read the set

Run **this query**, on the **parent**, whether the request named the parent or one of its parts. Reading each
part with `gh issue view` does not replace it: that command returns no priority and says nothing about it, and
the set would look as if no part had one. The query only reads:

```bash
gh api graphql -f o=OWNER -f r=REPO -F n=PARENT_NUMBER -f query='
query($o: String!, $r: String!, $n: Int!) { repository(owner: $o, name: $r) { issue(number: $n) {
  title state projectItems(first: 20) { nodes { ...card } }
  subIssues(first: 100) { totalCount nodes {
    title url state stateReason subIssuesSummary { total }
    blockedBy(first: 50) { totalCount nodes { title url state } }
    closedByPullRequestsReferences(first: 10) { nodes { url state } }
    issueFieldValues(first: 20) { nodes { ... on IssueFieldSingleSelectValue {
      name field { ... on IssueFieldSingleSelect { name options { name } } } } } }
    projectItems(first: 20) { nodes { ...card } } } } } } }
fragment card on ProjectV2Item { project { number url }
  status: fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
  priority: fieldValueByName(name: "Priority") { ... on ProjectV2ItemFieldSingleSelectValue {
    name field { ... on ProjectV2SingleSelectField { options { name } } } } } }' \
  --jq 'def cards: [.projectItems.nodes[] | {board: .project.url, column: .status.name}];
  def ranked: .name as $name | {name: $name, rank: ([.field.options[].name] | index($name))};
  .data.repository.issue | {title, state, cards: cards, total: .subIssues.totalCount,
    read: (.subIssues.nodes | length), parts: [.subIssues.nodes[] | {title, url, state, reason: .stateReason,
      cards: cards, parts: .subIssuesSummary.total,
      priority: ([.issueFieldValues.nodes[] | select(.field.name == "Priority") | ranked]
        + [.projectItems.nodes[].priority | select(.name) | ranked] | first),
      waits_for: [.blockedBy.nodes[] | select(.state == "OPEN") | {title, url}],
      blockers_not_read: (.blockedBy.totalCount - (.blockedBy.nodes | length)),
      open_prs: [.closedByPullRequestsReferences.nodes[] | select(.state == "OPEN") | .url]}]}'
```

The parts come in the order the parent shows them. `Status` and `Priority` are the names the config gives in
`fields`; only the card on the configured board counts. `read` smaller than `total`, or a query that fails,
means the set was not read: say so, and neither propose a part nor treat any part as the last one.

## Choose the next part

Each open part is in one of three states, checked in this order:

| State | How to tell |
|---|---|
| under way | an open pull request, or its card past the ready column |
| waiting | an open blocker, or blockers that were not all read |
| free | none of the above |

The next part is the **first free one**: lowest `priority.rank` first, then the order in the parent. The rank is
the position in the field's own options; the REST list of an organization's fields comes in alphabetical order
and would put Low before Medium. A part with no priority comes after those that have one.

Show every part in the conversation's language: title, state, what it waits for, priority. Then:

- **One or more free** → propose the next, name the other free ones, and wait. The person may pick another,
  a part under way included: resuming it goes by its own card and pull request, in step 2.
- **None free** → stop. Name what each waiting part waits for and which parts are under way. No card moves.
- **Every part closed** → there is nothing to implement: go to *Every part closed*.
- **The parent is already closed** → say so and stop, naming any part still open.

The chosen part starts at step 1 as an issue of its own. A part that has parts is a parent: read its set in the
same way. A request that named a part directly is already the choice: run that part, with no proposal.

## The parent's card

The parent's card follows the part that starts, at the same two moments: step 4 and step 8. Move the part
first, then the parent, with the same script and one column at a time:

- Parent's card **before** that column → move it there, passing through each column in between.
- Parent's card **already there or past it** → leave it. Do not call the script: it would refuse to go back, and
  a refusal stops the run.

It goes to the review column only together with the last part, when the pull request closes the parent too. The
done column is the board's work, never this skill's. A parent that is not on the board is reported and the run
goes on.

## The last part

The part being executed is the last one when **every other part is closed**. A part that is open in review does
not count as closed. Then, in the acceptance sweep (step 12):

1. Check each criterion of the parent with evidence, under the rules of `acceptance-tracking.md`. They are
   about the whole set, so exercise the parts together: "part 3 is done" proves none of them.
2. A part closed as not planned delivered nothing: name it, and look for what it leaves unproven.
3. Tick the proven ones in the parent's body, and put the others in the same question as the part's own gaps.
4. A parent with no criteria has nothing that can be proven: it stays open, and the report asks the person.

Right before writing the pull request body, **read the set again**: a part may have been added or reopened.

- **Every other part still closed and every criterion of the parent proven** → the body carries two lines,
  `Closes #<part>` and `Closes #<parent>`. Each issue needs its own keyword.
- **Anything else** → only `Closes #<part>`. The parent stays open, and the body and the report name the
  criteria without proof. A person accepting the gap does not prove it: they close the parent themselves.
- **The parent lives in another repository** → `Relates to <parent-url>`, and the report hands over the
  command below.

After opening it, confirm with `gh pr view <pr> --json closingIssuesReferences`. GitHub may take some seconds
to list both; read it again before concluding that one is missing.

## Every part closed

The parent is open and no part is left. It happens when the last two parts were in review together, or when the
last one needed no pull request. GitHub does not close the parent by itself. Sweep its criteria on the default branch
as above, tick the proven ones, report the others, and hand the closing over with the exact command:

```bash
gh issue close PARENT_NUMBER -R OWNER/REPO
```

The skill never runs it. With a criterion unproven, say which one and do not offer the command: the missing work
is a new part, created with the `backlog` skill.

## Where the set stands, in the report

One line at the end of the run of any part:

- **More parts** → the part that comes next, counting this one as merged: a part that waits only for this one is
  free after the merge, and the line says so.
- **None free after this one** → what the others wait for.
- **This was the last** → the set is done once the pull request is merged, or what keeps the parent open.

## An item that proved too large

Found in the re-analysis (step 5), before the spec change and the plan. The signals are those of
`skills/backlog/references/split-decision.md`, sections 1 to 3, read against the code and not the title. An item already
estimated L or XL, or that says why it stays whole, had this decided: do not ask again unless the analysis found
independent results it does not name.

Show the results found, one sentence each, and ask:

- **Go ahead whole** → the plan records the reason.
- **Split first** → stop. No branch and no spec change exist yet, and the card stays in the ready column, which
  the answer says. Give the request for the `backlog` skill: "split #<n> into parts, with #<n> as their parent".
  Its criteria are then checked when the last part is executed.
