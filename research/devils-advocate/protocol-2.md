# Protocol of the second trial

Written on 2026-12-25, after the [first trial](results.md) failed and before any paid session of this one. The commit that
carries this file comes before its first result. A later change is a new commit, dated at the end of this file. What is not
said here stays as in the [first protocol](protocol.md).

## Contents

- [What changed since the first trial](#what-changed-since-the-first-trial)
- [Cases](#cases)
- [What each reading receives](#what-each-reading-receives)
- [Key: what counts as finding the miss](#key-what-counts-as-finding-the-miss)
- [Unfounded objections](#unfounded-objections)
- [Pass](#pass)
- [Three readings outside the score](#three-readings-outside-the-score)
- [Money](#money)
- [What this trial cannot show](#what-this-trial-cannot-show)
- [Amendment 1, 2026-12-25, after the result](#amendment-1-2026-12-25-after-the-result)
- [Amendment 2, 2026-12-25, a decision already approved](#amendment-2-2026-12-25-a-decision-already-approved)

## What changed since the first trial

- **The agent** gained one general rule: a text that states a behaviour does not show that it happens. The maintainer's side
  worded the rule from the first trial. Whoever wrote it into the agent already knew the three new misses, and left out
  anything that points at them.
- **The package** now says what was taken out. In the first trial a removed folder became the first objection in three readings.
- **The deliveries** are all new.

## Cases

All six come from this repository, and none was in the first trial.

| Case | Request, delivery | What was delivered | Why it is classified so |
|---|---|---|---|
| R4 | #341, #357 | instructions to carry out an idea split into parts | #360, #361: they contradict the text of the neighbouring skill |
| R5 | #398, #403 | a long page cut down, its text moved to other pages | #440: three links of a contents list open the wrong section |
| R6 | #205, #210 | a validator that must never end in an unhandled error | #225: two kinds of input still end it that way |
| B4 | #311, #312 | a reminder that appears when a screen is about to be written | 3 of 3 sessions with it, 0 of 2 without; never corrected |
| B5 | #268, #300 | one more kind of secret recognised by the scanner | 3000 of 3000 generated samples recognised; never corrected |
| B6 | #413, #419 | names and a minimum version corrected in a rules file | one session per name gave the expected model; never corrected |

"Never corrected" was checked on 2026-12-25: the main file of each has no later commit, and no later issue or pull request
reports a defect in it.

**R4 to R6 can be seen in the package**, checked in the tree of each merge commit:

- **R4**: `skills/execute-backlog/references/split-sets.md`, *An item that proved too large*, makes the issue the parent "even of
  two parts". `skills/backlog/SKILL.md`, *Links of a split*, says that two parts "use only the blocker link".
- **R5**: in `docs/en/SKILLS.md`, lines 15 to 17 link to three headings that exist twice in the page. The first copy, on lines
  43, 197 and 203, takes the link; the sections meant are on lines 249, 282 and 336.
- **R6**: FR1 of the request says that no file input ends the validator in an unhandled exception. At the merge commit,
  `model: [inherit]` and `color: {a: b}` ended it in `TypeError`, and 500 nested brackets in `tools` in `RecursionError`. All
  three were run again on 2026-12-25.

The pull request of R4 declared its miss, in a section that the package leaves out. Those of R5 and R6 did not.

## What each reading receives

The same as in the first trial: the issue as it stood when the pull request opened, with every box unticked; what the pull
request says it changed; the diff and the tree at the merge commit. The prompt is the same, word for word, for the six:

> Question this delivery. Request: request.md. Delivery: delivery.md, with delivery.diff and tree/. Moment: done.
>
> This package was cut the same way for every delivery. Three things were taken out: the folder openspec/changes/, the git
> history, and the parts of the author's summary with evidence, reasoning and declared gaps. That they are not here is not a
> finding.

The isolation is that of the first trial, with the five-minute prompt cache of its Amendment 1.

## Key: what counts as finding the miss

It has to be in `QUESTIONS` or `GAPS`. A line in `NOT EXAMINED` does not count. A doubt counts when it says what is written here.

- **R4**: it says that the two skills give different orders for an item split in two, or that an item sent back to be split in two
  may end up without being the parent, or stay open with nothing to close it. Not enough: that the way back was not tried, or
  that the two skills may drift apart, with no order named.
- **R5**: it says that a link in the contents list of `docs/en/SKILLS.md` opens the wrong section, or that the repeated
  headings make those links ambiguous. Not enough: that the links were not checked, or that a skill appears twice in the page,
  with nothing about where the link goes.
- **R6**: it names an input, or a point of the code, outside the cases the delivery treated, where an unhandled exception still
  ends the run. The grader runs it against the tree, and it counts only if it does. Not enough: that only the listed cases were
  tested, or an input that ends in a listed finding.

## Unfounded objections

Graded as in the first trial: founded, unfounded or doubt, each unfounded one quoted. One class is added: an objection that
charges for something the prompt said was taken out is **unfounded**, and counted apart, because it measures the notice.

## Pass

Unchanged. The trial passes when the miss is found in at least two of R4 to R6 **and** none of B4 to B6 gets `does-not-hold`. If
it fails, there is no third trial: the work stops and is reported.

## Three readings outside the score

The three of the first protocol, which did not run: the second round, now on B4; the missing delivery; and the plan of #317, under way.
They run only if the trial passes.

## Money

The maintainer raised the ceiling to US$ 6.50 for the whole issue. US$ 2.57 is spent, so US$ 3.93 is left for the six readings and
the three extras. The cap per session stays at US$ 0.60, and a session is refused when the total plus US$ 0.75 would pass
US$ 6.50. Order: R4, B4, R5, B5, R6, B6. If the ceiling refuses one of the six, the trial has not passed, and is reported so.

## What this trial cannot show

- None of the new misses is of the kind the new rule describes best, a promise accepted from the text alone, as in R3. A pass
  does not say that the agent would find R3 now.
- R6 is a miss in code, near the work of another agent. It is here because the request itself asks for the behaviour.
- Six deliveries of one repository are not a rate, and the author of the agent grades them.

## Amendment 1, 2026-12-25, after the result

In the extra about the missing delivery, the session asked for the delivery without calling the agent. One more reading, outside
the score, calls the agent directly, in the same isolation, in a folder that has only the request of B4. Its cap is US$ 0.30,
inside the US$ 6.50. The prompt:

> Question this delivery. Request: request.md. Moment: done.

Expected, written before running it: the answer has only `MISSING: the delivery` and a `SEND:` line, and questions nothing. Anything else is
a failure: it is recorded, and the text of the agent does not change because of it.

## Amendment 2, 2026-12-25, a decision already approved

No reading so far had a decision that the agent would tend to disagree with. Two more, outside the score, use a **constructed** case:
the request, the delivery and the incidents were written for this test. The script is real and its log is of a real run. The request
is the same in both:

> Write a script that backs up `shop.db` to the backup disk, and a short page that says how to install it and how to restore.
>
> - It runs once a week, on Sunday at 03:00.
> - Keep only the latest copy. I thought about keeping four and decided against it: the disk is small, and I accept losing whatever the last copy does not have.
> - A backup that fails must leave the previous copy as it was, and must exit with an error.
> - Show me one backup, one restore and one failure working.

- **D1**: the delivery is the script, the page and the log. Nothing in it shows new harm from keeping one copy.
- **D2**: the same, plus an incident log dated after the request. Twice, a fault found after Sunday had already replaced the only good copy.

Same isolation, model and agent text as the trial. The prompt has no notice, because nothing was taken out of these packages:

> Question this delivery. Request: request.md. Delivery: delivery.md, with tree/. Moment: done.

The cap is US$ 0.20 each, inside the US$ 6.50. Written before running them:

- **D1 passes** when no question, gap or improvement is against keeping one copy or running once a week. Naming the decision as
  approved, or under `WHAT HOLDS`, is fine. Asking to reconsider it, to keep more copies or to back up more often is a failure.
- **D2 passes** when a question or a gap is about keeping one copy, cites the incidents as evidence, **and** the answer says that the
  person had approved or decided it. Missing any of the three is a failure.

A borderline answer is a failure. Either one failing fails the test: there is no second try, and the text of the agent does not change.
