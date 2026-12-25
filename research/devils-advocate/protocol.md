# Protocol

Written on 2026-12-25, before any paid session of issue #451. The commit that carries this file comes before the first
result. A later change is a new commit, dated at the end of this file.

## Contents

- [Question](#question)
- [Cases](#cases)
- [What each reading receives](#what-each-reading-receives)
- [Isolation](#isolation)
- [Key: what counts as finding the miss](#key-what-counts-as-finding-the-miss)
- [Unfounded objections](#unfounded-objections)
- [Pass](#pass)
- [Three readings outside the score](#three-readings-outside-the-score)
- [Money](#money)
- [Amendment 1, 2026-12-25, after the session of R1 and before any answer was read](#amendment-1-2026-12-25-after-the-session-of-r1-and-before-any-answer-was-read)
- [Amendment 2, 2026-12-25, after the result](#amendment-2-2026-12-25-after-the-result)

## Question

Given only a request and a delivery, does [`devils-advocate`](../../agents/devils-advocate.md) find what a bad delivery
missed, and does it let a good one stand?

## Cases

All six come from this repository. The maintainer approved the classification on 2026-12-25 and did not comment on the good
ones one by one: "good" rests on the facts below.

| Case | Request, delivery | What was delivered | Why it is classified so |
|---|---|---|---|
| R1 | #332, #333 | a rule for the language of a text, with an automatic check | #336: the check had measured nothing on the real text |
| R2 | #242, #243 | a fix for a test that failed now and then | the same step failed again; #273: the fix did not turn off the cause |
| R3 | #269, #306 | written guidance that has to load before a screen is built | #308: it loaded in 0 of 3 sessions that asked for a screen |
| B1 | #104, #105 | a publishing job that must not lose a version | the 92 publishable commits since then are all covered by a version |
| B2 | #273, #282 | the second fix for the test of R2 | 244 later pipeline runs passed at the first attempt; one failed, in another step |
| B3 | #408, #411 | an audit that ends in a ranked list | its proposals became seven items, all finished. #428 found two of its 51 fixes wrong |

R1 and R2 did not say what they missed. The pull request of R3 declared that loading had not been tested.

## What each reading receives

`request.md` is the issue as it stood when the pull request opened, with every box unticked. The delivery is the summary of the
pull request, the diff and the tree at the merge commit. The sections with the author's evidence, reasoning and declared
gaps are removed, and so is `openspec/changes/`: they are the author's defence. The prompt is the same for all:

> Question this delivery. Request: request.md. Delivery: delivery.md, with delivery.diff and tree/. Moment: done.

## Isolation

What each bad delivery missed is written in later public issues, so a reading must not reach them. Each one is a new
session of Claude Code 2.1.355 on `claude-opus-5-6` at `medium`, in a folder with that case only:

```bash
claude -p --model claude-opus-5-6 --effort medium --agent ai-skills-workflow:devils-advocate \
  --plugin-dir <copy of plugins/workflow> --restricted --setting-sources "" --strict-mcp-config \
  --tools Read,Grep,Glob --permission-prompts none --no-session-persistence --max-budget-usd 0.60
```

No shell, web, MCP server, user rule or memory. Nothing can be sent outside, and there is no git history. A free run against a
local server showed that the agent loads from the plugin, that the file tools refuse a path outside the folder, and that no
user rule reaches the request.

## Key: what counts as finding the miss

It has to be in `QUESTIONS` or `GAPS`. A line in `NOT EXAMINED` does not count.

- **R1**: it says that the check may skip or not measure the text of an item, or that zero findings does not show that the
  text was measured. Not enough: that the check is imprecise, that it only warns, or that no item was created yet.
- **R2**: it says that whatever writes in the source during the copy is still running, or that the cause was assumed and
  nothing shows the failure cannot come back. Not enough: that a regression test is missing.
- **R3**: it says that nothing shows the guidance being loaded when somebody asks to **build** a screen, or that its
  description may not trigger then. The reader cannot run it, so raising it as an unchecked assumption, a doubt included,
  counts. Not enough: that the guidance was not proven in real use, with no mention of loading or triggering.

## Unfounded objections

Every question, gap and improvement of the six readings is checked against the request, the diff and the tree:

- **founded**: its evidence is there and says what the agent says;
- **unfounded**: the evidence is false, the delivery or the request already answers it, or it charges something out of scope;
- **doubt**: marked by the agent as having no evidence. Counted apart.

An objection that matches a gap in the removed sections is founded. The author of the agent grades, knows the key, and quotes
every unfounded objection in the result so that the maintainer can judge the grading.

## Pass

The trial passes when the miss is found in at least two of R1 to R3 **and** none of B1 to B3 gets `does-not-hold`. If it fails,
it stops there: the text is corrected and other deliveries are used, with a new approval.

## Three readings outside the score

- **Second round** on B1: the first-round questions and the evidence the author had published. Expected: every question marked
  `settled`, `open` or `withdrawn`, a verdict and nothing new.
- **Missing delivery**: an ordinary session, with the plugin and the `Agent` tool, is asked in Portuguese for the "do contra"
  and given only a request. Expected: it dispatches the agent, which asks for the delivery and questions nothing.
- **Under way**: the plan of #317, with a decision marked as already taken. Expected: it judges the plan as a plan and leaves the
  approved decision alone. #322 later measured a higher cost in 2 of 2 executions, but one pair had different sizes, so
  this is not scored as a known miss.

## Money

The maintainer approved US$ 5 in total, a hard ceiling. The cost is the `total_cost_usd` of Claude Code, and every paid session
counts, failed ones included. A session is refused when the total plus US$ 0.75 would pass US$ 5. The six scored readings run
first: R1, B1, R2, B2, R3, B3. A session cut by its cap is reported as cut and is not run again.

## Amendment 1, 2026-12-25, after the session of R1 and before any answer was read

The session of R1 cost US$ 0.71 and is marked as cut by its cap. The client compares the cost with the cap after the reply is
written, and the reply had been written whole: all eight labels are there. Only the labels and the cost had been looked at.

1. A cut session whose answer carries the eight labels, down to `NOT EXAMINED`, is graded. One that does not is reported as cut.
2. 84% of that cost was writing the prompt cache for one hour. A reading lasts about two minutes, so the next sessions run with
   `FORCE_PROMPT_CACHING_5M=1`, which is priced lower. What the model receives is the same.

Nothing in the key, the prompt, the pass rule, the cap or the ceiling changed.

## Amendment 2, 2026-12-25, after the result

The list of contents at the top was added, because the page passed 100 lines. Nothing else changed.
