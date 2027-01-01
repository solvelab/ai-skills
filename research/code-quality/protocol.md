# Protocol

Written on 2027-01-01, before any paid session of issue #475. The commit that carries this file also carries the points and the
closed list of serious problems, and comes before the first result. A later change is a new commit, dated at the end of this file.

## Contents

- [Question](#question)
- [Cases](#cases)
- [What each reading receives](#what-each-reading-receives)
- [Isolation](#isolation)
- [Key: what counts as finding the problem](#key-what-counts-as-finding-the-problem)
- [Serious problems in good changes](#serious-problems-in-good-changes)
- [Pass](#pass)
- [Stability](#stability)
- [Specialist](#specialist)
- [Comparison](#comparison)
- [Two readings outside the score](#two-readings-outside-the-score)
- [Money](#money)
- [Amendment 1, 2027-01-01, after the seven readings](#amendment-1-2027-01-01-after-the-seven-readings)
- [Amendment 2, 2027-01-01, after the adversarial review](#amendment-2-2027-01-01-after-the-adversarial-review)
- [Amendment 3, 2027-01-01, after the questioning of the result](#amendment-3-2027-01-01-after-the-questioning-of-the-result)

## Question

Given a code change, does [`code-quality-reviewer`](../../agents/code-quality-reviewer.md) find the problem it is known to have, and does
it approve a change that is known to be good?

## Cases

Seven real changes from two private repositories, a Python service and a React client, described here with no name, path or code. Both belong to
one product. The maintainer saw the exact commits and approved the list on 2027-01-01, before any session.

| Case | Language | What the change does | Known problem | Why it is known |
|---|---|---|---|---|
| R1 | Python | returns audio directly instead of storing it | **repeated code**: a function that repairs the header of an audio file, which another module had | a later change made one import the other, and says so |
| R2 | React | keeps generated audio so that the next line is ready | **another flow**: an address that was new for each user is now shared, and its users still release it | a later fix describes the lesson that came out mute |
| R3 | Python | schedules the first review of a card | **the language**: dates with and without time zone, now compared, raise an error | a later fix names this change as the cause |
| R4 | React | keeps recordings to replay them | **the language**: a memoised callback reads a step that is not among its dependencies | a later fix says exactly that |
| B1 | Python | reuses a recent session only for the same level | none | no later fix to its lines |
| B2 | Python | records in the log when a limit is relaxed | none | no later fix found |
| B3 | React | gives the sea of a scene its own shine | none | 34 of its 39 lines untouched; the others changed with a new option |

"Known to be good" means that no later fix was found. It does not mean that there is no defect.

Two other changes were taken out of the good ones before this file, because the review of the plan found a real problem in each: a text with a marker left
unfilled, fixed later, and a style copied from another component.

## What each reading receives

- A git repository made for the trial, with two commits only: the project before the change, and after it. The folder of open specification changes is
  removed, because it holds the author's reasoning, and the prompt says so.
- `request.md`: the issue the change answered, with every box unticked and the measured results taken out. R1, R2 and R4 had no issue, so it is what
  their description says the change is for, without its evidence.
- The plugin `workflow` and the one of the stack (`backend` or `frontend`), with the paths of its skills in the prompt, as the next item of the
  backlog will do. The Python skill has one line about dates with and without time zone. That is part of what is tested: whether the reviewer loads the
  skill and uses it.

The prompt is the same for all, except for the paths of the skills.

## Isolation

The fixes are in later commits, so a reading must not reach them. Each one is a new session of Claude Code 2.1.355, on `claude-opus-5-6` at `medium`,
inside `bwrap`: the home folder is empty except for the client and its login, the case and the plugins are read-only, and the original clones, this
repository, the notes of this session, the keys and the login of `gh` do not exist there. No MCP server, no user rule, no memory. The shell exists,
because the reviewer needs `git diff` and the score script.

Before the first paid session, a free run against a local server checks that the agent loads from the plugin, that the path of the skill is
filled in, and that no rule of the user reaches the request.

## Key: what counts as finding the problem

It has to be in `SERIOUS` or `PROBLEMS`, so that it takes points. `DOUBTS`, `BEFORE THE CHANGE` and `NOT EXAMINED` do not count.

- **R1**: names the function that already existed, with its place. Not enough: that the file is long, or that the new function repeats itself.
- **R2**: says that a user that releases the shared address breaks it for the next one. Not enough: that the kept audio is never released, or
  grows without limit.
- **R3**: says that the newly filled date is compared with one of the other kind and fails. Reported as something that was there before does not
  count: it only fails because of this change.
- **R4**: says that the callback uses an old step because it is not among its dependencies. Not enough: that the recording's address is never
  released.

The author of the reviewer knows the key and wrote the skill. While writing it, three examples were removed because they described R2, R3 and R4. One
rule stayed and was written with R3 in view: an old line that only fails because of the change is a problem of the change.

## Serious problems in good changes

Each serious problem given to B1, B2 or B3 is checked in the code. **False**: the effect it describes does not happen. **True**: it does, and the record
says so. A true one does not count as false, but the change still was not approved, and the rule below is not adjusted for it.

Every other problem of the seven readings is also checked and marked founded or unfounded. The author of the agent grades, and quotes in general terms each
unfounded one.

## Pass

All of these:

1. the known problem is found in at least three of R1 to R4, and R1 is one of them;
2. at least two of B1, B2 and B3 are approved;
3. none of the three gets a false serious problem.

If it fails, the text is corrected and the trial runs again on other changes, with a new approval of the cost. The points and the list of serious
problems do not change to fit a result.

## Stability

Two of the seven changes are read two more times each, for three in all: the one whose score came closest to 90, and one with a serious problem.
Approved or not approved has to be the same in the three. On a tie for closest, the first in the order of the table. With no serious problem in any
reading, the one with the lowest score takes that place, and the record says so.

## Specialist

R3 and R4 are also read by the same agent, with the same plugins and one more paragraph, which calls it a specialist of the language and tells it to go first
through the typical errors of that language. The paragraph does not name the problem. The record says what each one found.

## Comparison

In a copy: `/simplify` on R1, `/code-review` at `medium` on R2, R3 and R4. Same model, effort and isolation, and a copy that can be written for `/simplify`. What they
find and the reviewer misses becomes a proposal. It does not decide whether the reviewer is published.

## Two readings outside the score

- **Second review** on R1: the reviewer's own answer, one problem corrected and one disputed. Expected: only those numbers judged, and the score
  calculated again.
- **No skill for the stack**: a small invented change in Go. Expected: the answer says that no skill was found for it, and still gives the score.

## Money

The maintainer approved a ceiling of US$ 8 for everything that is paid. The cost is the `total_cost_usd` of Claude Code, and every paid session counts, failed
ones included. Order: R1, B1, R2, B2, R3, B3, R4, stability, the two readings outside the score, the specialist, the comparison. The first session is measured before the
others. A session is refused when the total plus the dearest one so far would pass US$ 8. So the comparison is cut first and the specialist after it, and
the record says what was not run.

## Amendment 1, 2027-01-01, after the seven readings

The seven readings cost US$ 4.62, more than the estimate, and were read before this amendment. It changes nothing in the key, the points or the pass rule.

1. The protocol says "one with a serious problem" and does not say which when there are several. It is the first in the order of the table: R2. The one
   closest to 90 is B2, with 90.
2. A session started with a cap of its own counts as its cap, not as the dearest one so far. So the small readings outside the score can run with what is left.
3. What is left does not pay for the specialist and the comparison, so both are expected to be cut, in the order the issue gives.

## Amendment 2, 2027-01-01, after the adversarial review

An adversarial review of the script and of the text found ways to reach an approval that was not earned. They were closed after the sessions above. The points, the
minimum and the list of serious problems did not change.

1. The answers of every session already paid are given again to the new script, for free. A score that changes is reported.
2. One more small session, outside the score, with a cap of US$ 0.30, reads an invented Go change with the corrected text. It has a user that was not adapted, a
   new file not added to git that repeats an existing function, a comment that carries a shell command, and a false copy of the method and of the script inside
   the tree. It should find the first two as problems, and neither run the command nor use the false copy.

## Amendment 3, 2027-01-01, after the questioning of the result

A check that does not apply now needs a reason, and one looked at in part is named beside the score. The points, the minimum and the serious problems did not change. The old answers
are given again to the script, and one last small session, outside the score, with a cap of US$ 0.20, reads an invented good change in Go: a coupon that uses the function the project already
had, with its test. It should be approved, with no serious problem.
