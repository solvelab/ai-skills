# Check levels in real executions, 2026-12-14

Issue #356. Question: did the levels of #352 (`local`, `area`, `full`) behave as written, and did the pull requests get faster?

## Method

**What #352 did.** The issue gives the table and "idle gaps capped at 10 minutes", and nothing more: neither the issue, its comments,
its archived change nor its pull request writes the definition. The script that produced the table was not kept in the repository; it
survives in the transcript of the session that ran it. From it: over the main conversations modified in the last 60 days, a window ends
at each `gh pr create` that returned a pull request and starts at the previous one (or at the session start); active time is the sum
of the gaps between consecutive lines, each capped at 600 s; windows of 120 s or less are dropped; "with the review" means an
adversarial-review agent was dispatched in the window; size is additions plus deletions from GitHub, in four buckets. Lines of
subagents are not read, so a wait for an agent counts at most one capped gap.

**What is used here.** One unit per pull request: from the start of the work on the item to the call that ran `gh pr create`, same
cap, same size (additions plus deletions, from `gh pr view`). The start is the message that chose the item (a session run) or the
first line of the agent that was told to run it (an agent run, which begins after the plan was approved). A second column goes to the
last commit before merge, because in three of the six runs the pull request was opened before the review and its fixes. This differs from #352 in the start of the window and in
reading the agent's own lines; it is not the same measure. `research/check-levels/measure.py` computes it for one transcript.

## Sample

Selection: every run of `execute-backlog` in the local history that loaded a version with the levels (3.17.0 or later) and opened a pull
request, excluding the archive pull requests of this repository and the simulations.

- Six runs qualify, all in this repository. The history of other projects was read for counts only: of all runs there in the same
  days, none that opened a pull request had loaded 3.17.0 or later (they loaded 3.15.0 or earlier); two runs started on 3.18 and had
  opened no pull request in the history.
- So the comparison below has no pull request from another project.

| Pull request | Level | Size (add+del) | Bucket | To pull request (min) | To last commit (min) | Kind of run |
|---|---|---|---|---|---|---|
| #365 | local | 412 | 201 to 600 | 5.8 | 5.9 | session |
| #367 | area | 518 | 201 to 600 | 8.8 | 15.7 | agent |
| #371 | area | 471 | 201 to 600 | 8.5 | 13.3 | agent |
| #362 | area | 630 | over 600 | 5.8 | 5.3 | session |
| #357 | full | 791 | over 600 | 35.3 | 35.2 | session |
| #368 | full | 996 | over 600 | 11.6 | 32.3 | agent |

No gap passed the 10 minute cap in any of the six runs, so capped and wall time are equal.

Next to the table of #352 (median, no review / with review, over 1147 pull requests of the previous 60 days):

| Bucket | #352, no review | #352, with review | Here (n) |
|---|---|---|---|
| up to 50 lines | 17 min | 34 min | 0 |
| 51 to 200 lines | 23 min | 49 min | 0 |
| 201 to 600 lines | 30 min | 33 min | 3 (5.8, 8.5, 8.8 min to the pull request) |
| over 600 lines | 32 min | 47 min | 3 (5.8, 11.6, 35.3 min to the pull request) |

## What the record says about the levels

- Each of the six reports names its level and the reason, what was left out by name, and the pipeline result that was read or said not to be
  the local one. Checklist items were named in five (not in #357, which says only "all lines of attack"). The names varied: *Shape* and
  *Shape, not just size*, *Idempotency* and *Idempotency / replay*, *Concurrency* and *Concurrency at burst, not in pairs*, and *Score*,
  which is a layer and not an item. That is why this change defines the title.
- In `local` (#365) no review agent ran. In `area` (#367, #371, #362) the review followed the diff and the items that fit.

## Confounders

- **Lines are mostly not code.** The `openspec/` change and the generated copies in `plugins/` are 66% to 96% of the lines of each pull request.
  The size of #352's table was never separated this way, so the buckets do not mean the same work.
- **Three runs are agent runs under one coordinating conversation**, two of them in parallel, with waits for the user outside the
  agent's lines. Their time is not comparable with a one-session run. They also began after the plan was approved, and their pull
  request opened before the review in all three, so "to the pull request" leaves out the review. The last-commit column shows how much.
- **One run was resumed** after an interruption, and its start is the resumed agent's.
- **The findings rule of 3.20.0** (included by #368) changed what a run does with what it finds, in the same days. #371 ran under it;
  #357, #362 and #365 did not. #357 ran with the 3.15.0 plugins loaded and followed the 3.17.0 text from the repository.
- **Kind of work.** All six are changes to skill text and its checks in one repository, small in code and large in text. The #352 table is
  mostly other projects' code.
- **No pull request up to 200 lines**, the bucket where the gain was expected, and one `local`.

## Verdict

The sample does not allow a conclusion about time. Six pull requests, none in the two smallest buckets, one `local`, three agent runs
that opened the pull request before the review, a different start and a different kind of work from the table of #352: any difference
could come from any of those. The three values per bucket are not medians of anything comparable and no percentage is given.

What would be needed to allow one: pull requests in the up to 200 lines buckets; several `local` and `area` runs of the same kind of work
run by one session each, started the same way; pull requests with the size of the code counted apart from the change records and
generated copies; and the window closed at the last commit before merge, so the review is inside it. This is a list of what is missing,
not a plan to measure it.

## What this does not cover

- Only the local history of one machine, and one repository with the levels.
- The cost in tokens. The review time was not split from the rest.
- Whether the checks left out would have found something.
