# research/code-readability

Backing evidence for issue #479: does an agent, `code-readability-reviewer`, agree with other readers about whether a person could change the
code a change left behind, and does it point to the places where they got stuck? The readers were three models. No person has read the pieces. This directory sits outside `skills/` and `agents/`, so `generate.sh` does not publish it.

| File | What it is |
|---|---|
| [`protocol.md`](protocol.md) | The draw of the pieces, what each reader receives, isolation, key, pass rule and spending limit, written before the draw |
| [`key.md`](key.md) | The answers the agent is measured against, given by three models, and how they were reached |
| [`key-second.md`](key-second.md) | The answers of the second trial, and how they were reached |
| [`results.md`](results.md) | What happened in the first trial, and what it cost |
| [`results-second.md`](results-second.md) | The same for the second |
| [`draw_pieces.py`](draw_pieces.py) | Draws the pieces and makes what each reader receives. `--selftest` checks the rules; CI does not run it |
| [`package-texts/`](package-texts/) | The texts that go with the pieces, in Portuguese. They were written for the maintainer, who did not answer; three models read them |
| [`invented-pairs/`](invented-pairs/) | Two small changes, each with a clear version and one with a planted obstacle, with the right answers fixed beforehand by the author |
| [`invented-pairs/second/`](invented-pairs/second/) | The four pairs of the second trial, with the right answers |
| [`request-case/`](request-case/) | The invented piece for the session where the request reaches the agent: the project `before/` and `after/` the change, and its [`request.md`](request-case/request.md) |

The name of one function in `request-case/after/` hides a second job on purpose. It is not an example to copy.

## Status

**Two trials, both on 2027-01-01, and both failed. The agent is not published, and no person has measured it.**

| Trial | What happened | US$ |
|---|---|---|
| [first](results.md) | in three readings out of three it did not write its predictions before it opened the code; stopped there | 1.49 |
| [second](results-second.md) | with the reading in two messages the order held; eight of eight invented cases right, and one of four real pieces, where three were needed | 2.84 |

The four real pieces of the second trial had no `no` in the key, so it says nothing about finding obstacles in real code.

What stays in the catalog is the list of obstacles, in [`readability.md`](../../skills/code-quality/references/readability.md), for whoever writes code. No trial says that following it makes code easier to read.

The numbers of the first draw, which the second used again without the sixteen pieces already drawn:

| | Python | TypeScript |
|---|---|---|
| changes that fit the rule | 34 | 72 |
| in each group, deep and shallow | 11 | 24 |

No piece was excluded by hand, and none of the eight shares a file with another. Five of the sixteen do when the reserve is counted. SHA-256 of the file of the draw, kept outside the
repository: `7f196d55b8a56f04ad342799c49c8514580349ecb6b765ba91c0dc0c1ea74182`.
