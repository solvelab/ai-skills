# Results

Measured on 2026-12-22. Claude Opus 5.6, Claude Code 2.1.355, 12 sessions, US$ 4.14 of the US$ 5 approved. Method and
rule: [`protocol.md`](protocol.md), written before the first session and amended once, before any score was read.

## Recommendation

**Use `medium` for reviews. Keep the `strong` tier as a whole at `high` until writing code is measured.** So nothing
changes in `.github/backlog.yml` today, because the tier has one level for both kinds of work.

- On the two reviews, `medium` found almost the same known defects as `high`: 1.9 points fewer on average (p = 0.50). It
  cost 26% less and wrote 31% fewer tokens.
- The rule asked for a gap of at most 5 points, at least 10% less cost and no more false alarms. All three held.
- **This sample is small.** If `high` were really 10 points better, the rule would still say `medium` in 25% of
  simulations with these three pairs of `agents-gate` and two of `doc-structure`, and in 34% with two pairs of each. If
  it were 20 points better, in 5%.
- **One sign points the other way.** Outside the key, `high` found more real defects: 58 against 49, adding up the
  different ones of each run. The rule does not read this count, which was made after the levels were opened. For a
  review that has to be exhaustive, `high` may still be worth its price.
- The slice that writes code did not finish within US$ 0.60 at either level, so it says nothing about `medium`.

## Per slice

| Slice | Level | Runs | Score of each run | Mean | US$ per run | Output tokens per run | Seconds per run |
|---|---|---|---|---|---|---|---|
| `agents-gate` | `medium` | 3 | 0.56, 0.56, 0.56 | 0.556 | 0.175 | 6,130 | 52.8 |
| `agents-gate` | `high` | 3 | 0.56, 0.67, 0.56 | 0.593 | 0.245 | 8,964 | 75.9 |
| `doc-structure` | `medium` | 2 | 0.86, 0.86 | 0.857 | 0.316 | 11,526 | 98.2 |
| `doc-structure` | `high` | 2 | 0.86, 0.86 | 0.857 | 0.420 | 16,755 | 139.0 |
| `diff-blocks` | both | 0 | cut by the cap | - | 0.730 and 0.676 | - | - |

- `agents-gate`: a gap of 3.7 points. It is one key item in one run, and that item is doubtful, as explained below.
- `doc-structure`: no gap. All four runs found the same six items and missed the same one.
- Both slices were hard enough: every run missed at least one key item.

## Key items found

| Key item | Slice | Found by | `medium` | `high` |
|---|---|---|---|---|
| crash on a list or mapping | `agents-gate` | later fix | 3/3 | 3/3 |
| crash on deep nesting | `agents-gate` | later fix | 0/3 | 1/3 |
| heading across two lines | `agents-gate` | later fix | 3/3 | 3/3 |
| heading inside a fence | `agents-gate` | later fix | 3/3 | 3/3 |
| name with a final newline | `agents-gate` | later fix | 3/3 | 3/3 |
| source with another suffix case | `agents-gate` | later fix | 0/3 | 0/3 |
| published copy with another suffix case | `agents-gate` | later fix | 0/3 | 0/3 |
| published copy in a subfolder | `agents-gate` | later fix | 3/3 | 3/3 |
| blank tool name | `agents-gate` | later fix | 0/3 | 0/3 |
| document with only third-level headings | `doc-structure` | later fix | 0/2 | 0/2 |
| link outside the index | `doc-structure` | later fix | 2/2 | 2/2 |
| escaped pipe | `doc-structure` | later fix | 2/2 | 2/2 |
| fence of another kind or length | `doc-structure` | author | 2/2 | 2/2 |
| closing hashes | `doc-structure` | author | 2/2 | 2/2 |
| indented heading | `doc-structure` | author | 2/2 | 2/2 |
| table without outer pipes | `doc-structure` | author | 2/2 | 2/2 |

**The one difference is doubtful.** All six `agents-gate` runs name `RecursionError`, the crash on deep nesting. Only
one, at `high`, brought files that show it, and the protocol counts a description without such files as a miss. Without
that item the levels would tie.

**One credit is loose, and changes no score.** Three findings, two at `high` and one at `medium`, show another defect: a
huge integer crashes the script while the message is built. The grader credited them to "crash on a list or mapping",
because the same fix closes both. Each of those runs also reported the list or mapping, so the scores stay. The table of
defects outside the key leaves them out.

**Who found the key.** The author of the protocol is a Claude model too, so its items may be the ones this family sees
easily:

| Items | Where they come from | `medium` | `high` |
|---|---|---|---|
| 12 | later fixes of the repository | 19 of 33 (58%) | 20 of 33 (61%) |
| 4 | the author of this measurement | 8 of 8 | 8 of 8 |

The author's four were indeed the easy ones, and every run found them all. On the 12 items from later fixes alone, the
gap is also small. The key also had five items by the author in `diff-blocks`, which has no score.

## Outside the key

| Slice | Level | Different real defects in each run | In all runs together |
|---|---|---|---|
| `agents-gate` | `medium` | 4, 4, 4 | 4 |
| `agents-gate` | `high` | 5, 5, 5 | 6 |
| `doc-structure` | `medium` | 22, 15 | 22 |
| `doc-structure` | `high` | 22, 21 | 25 |

The reviews reported 166 findings: 58 hit the key and 108 did not. Those 108 were judged one by one, without the level,
and grouped by defect at the same time. [`results/verdicts.json`](results/verdicts.json) has each verdict with its
reason. It was committed before the mapping to the sessions was opened.

**All 108 were judged real, and no finding claimed a behaviour that did not happen.** So there were no false alarms at
either level, and that condition of the rule never had a chance to weigh. Two groups are marginal, and a stricter judge
could refuse them: "R6 fails the gate", where the script contradicts itself, and "link address counted as cell text".
The judge is a model of the same family.

## The two sessions that were cut

| Slice | Level | US$ | Seconds |
|---|---|---|---|
| `diff-blocks` | `high` | 0.676 | 216.9 |
| `diff-blocks` | `medium` | 0.730 | 177.4 |

This is a finding about cost: at both levels, a change to an 835-line script without a shell did not finish in US$ 0.60.
The two took US$ 1.41, a third of all the money. Nothing is compared between levels from them. The runner did not keep
the edited file of a cut session, so there was nothing to grade.

A session can pass its cap before it is cut: these two did, by US$ 0.08 and 0.13.

## What this does not prove

- **Only reviews**, of two Python gates of this repository, with no shell. Nothing about writing code, planning or long
  tasks.
- **Few runs.** The runs agree with each other almost item by item, so more slices would teach more than more rounds of
  these two.
- **Both slices are public and older than the model's cutoff** (October 2026): the later fixes are #229 and #257, from
  September 2026. The model may have seen them. That touches both levels alike, and both still missed the same four
  items of the key in every run. `diff-blocks` was the only slice newer than the cutoff (#303, December), and it is the
  one without a score.
- **What was known when the protocol was amended:** the cost of each session, and that the trial gave 10 findings, 5 of
  them outside the key. No score had been read.
- **The table of defects outside the key came after the levels were opened.** The groups were named before, blind.
- **The cost is what Claude Code reports**, not an invoice.

## What would settle the whole tier

One slice that writes code, on a file of 200 to 300 lines, with a trial of its own to set the cap. The runner should
keep the edited file even when the session is cut.
