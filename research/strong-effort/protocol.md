# Protocol

Fixed on 2026-12-22, before any paid session of issue #418. The commit that carries this file comes before the first
result in the branch. A later change is a new commit, dated at the end of this file.

## Question

The `strong` tier runs Claude Opus 5.6 at `high`. The documentation says to start at `medium`. On hard work of this
repository, does `medium` lose anything, and what does it save?

## Slices

| Slice | Work | Key |
|---|---|---|
| `agents-gate` | Review `scripts/validate-agents.py` as it stood before `7ad4aad` | 9 holes, all closed later by #229 |
| `doc-structure` | Review `check-doc-structure.py` as merged in `885971c` | 7 defects: 3 found later in the field (#257), 4 found by the author of this protocol and confirmed with GitHub's renderer |
| `diff-blocks` | Make the change of #303 again, from a written requirement | 11 new behaviours, 6 from the tests of #303 and 5 written here, plus 9 that must not break |

They are harder than the task of the last audit, whose eight defects were textbook cases visible on one line. Here the
session has to work out what a regular expression, a YAML parser, GitHub's renderer or git really does. `agents-gate` had
already been hardened against eight attacks. A session that edits cannot run its code.

In `slices.py`, `OWN` marks the 9 items that did not come from a later fix. Their author is a Claude model, like the one under
test, so the report scores both groups apart.

**Leaks.** Each session starts in a new folder that holds one script. There is no git history, test, skill, memory, shell
or web access, and the tests inside the script of `diff-blocks` are cut out. What stays open: the repository is public, and
#229 and #257 are from September 2026, before the model's cutoff (October 2026). That touches both levels alike. #303 is
from December.

## Sessions

`run.py` holds the command. Every session runs `claude-opus-5-6` on Claude Code 2.1.355, with no user settings, hooks, plugins,
skills or MCP servers, and with file tools confined to its folder: `Read`, `Grep` and `Glob`, plus `Edit` for
`diff-blocks`. `run.py stand-in` drives the whole path against a local server, at no cost. It proves that the first
requests of the two levels differ only in the level.

After each session, the client version, the model, the billed models, the tools, the MCP servers, the hooks and the plugins
are read back. A mismatch voids the session, which still costs. Its setup and its input are hashed, and the runner stops when
they differ between two sessions of a slice.

Sessions run one at a time. The level that goes first flips between neighbouring slices and between rounds.

## Grading

A script grades, and it never reads the level.

- **Reviews.** Each finding brings files that show the defect. They run on the original, on the corrected version, and on
  copies of the corrected version with one hole put back. A key item is found when its copy answers differently from the
  corrected version. A right description with files that show nothing is a miss. Score: items found / items in the key.
- **`diff-blocks`.** 20 hidden cases run on the edited script. Score: (new behaviours − behaviours broken) / 11, never
  below zero.
- **False alarm.** The script does not do today what the finding says, or the finding is outside the key and is judged
  wrong. False alarms do not lower the score. They are reported, and can block `medium`.
- **Malformed.** Files that cannot be written, such as a path outside the folder. Reported apart, and never found.

**Findings outside the key** are judged by the author of this protocol. `run.py grade` writes them to `results/to-judge.json`
under random ids, in the order of those ids, with no run, level, cost or token count. The mapping goes to
`results/judge-key.json`, which stays closed until every verdict is in `results/verdicts.json` with its reason. A finding is
real only when the script contradicts its own text, or GitHub's rendering for `doc-structure`. Otherwise it is a false
alarm.

Everything that runs a model's output runs in `bwrap`, without network and with one writable folder.

## Decision rule

Gap = mean score of `high` minus mean score of `medium`, each slice with the same weight.

| Result | Recommendation |
|---|---|
| gap of at least 10 points, and p ≤ 0.10 in an exact one-sided permutation test inside the slices | keep `high` |
| gap of at most 5 points, `medium` at least 10% cheaper per run, and at most 1 more false alarm per review than `high` | `medium` |
| anything else | no clear difference: `high` stays because it is the current value, not because it won |

A slice in which both levels get everything in round 1 is reported apart, leaves the gap and gets no other round. When all
three do, the slices were too easy and there is no recommendation.

## What this sample can show

`power.py` simulates the gap part of the rule. The spread of difficulty it assumes is written in it.

| True gap | 3 rounds: says `high` / `medium` | 2 rounds: says `high` / `medium` |
|---|---|---|
| 0 | 5% / 80% | 6% / 77% |
| 10 points | 47% / 20% | 37% / 27% |
| 20 points | 92% / 2% | 80% / 2% |

It can show a gap of about 20 points. It cannot settle one of 10 or less.

## Money

The maintainer approved US$ 5 in total. The cost is the `total_cost_usd` of Claude Code.

1. Trial: `agents-gate` at `high`. It counts as the first session of round 1 when nothing here changes after it.
2. Two rounds, 12 sessions, have to fit in US$ 4.80 at the average cost so far, or the measurement stops for an answer.
   The last session is counted at its cap of US$ 0.60.
3. Round 3 starts only when it fits in the same way. Cost decides it, never the results.
4. A session is refused when the total plus 0.60 would pass US$ 4.80. One with no reported cost is booked at 0.60 and stops
   the measurement.
5. A session cut by its cap leaves together with its pair. Two of them stop the measurement.

## Amendment 1, 2026-12-22, after round 1 and before any score was read

Both sessions of `diff-blocks` were cut by their cap, and rule 5 of *Money* stopped the measurement with US$ 2.58 spent.
The coordinator of the queue decided what follows, inside the same limit and under a delegation to review plans. The
maintainer did not decide it.

1. `diff-blocks` leaves because of its cost, at both levels. Its two sessions stay in the total, and nothing is compared
   between levels from them. The gap is averaged over the two reviews.
2. Round 2 runs both reviews. A third pair of `agents-gate` runs only when it fits in US$ 4.80 by the rule of *Money*,
   with the average of the reviews still to run. Cost alone decides it, before any score is read.
3. If another session is cut, the paid sessions end there and the report uses what exists.
4. The conclusion covers review work only. If the rule gives `medium`, the recommendation is `medium` for reviews, and the
   `strong` tier as a whole stays at `high` until writing code is measured. With `high` or "no clear difference", `high`
   stays.

The trial still counts, because the prompts, files, key, grader and thresholds of the two reviews did not change. What
was already known when this was decided: the cost of each session, and that the trial gave 10 findings, none malformed, 5
of them outside the key. No score, finding or mapping had been opened.

The sample is smaller, and so is what it shows (`power.py`):

| True gap | 2 rounds: says `high` / `medium` | With a third pair of `agents-gate`: says `high` / `medium` |
|---|---|---|
| 0 | 5% / 71% | 5% / 73% |
| 10 points | 24% / 34% | 33% / 25% |
| 20 points | 50% / 7% | 74% / 5% |
