# research/code-readability

Backing evidence for issue #479: does the agent [`code-readability-reviewer`](../../agents/code-readability-reviewer.md) agree with the maintainer about whether a person could change the
code a change left behind, and does it point to the places where he got stuck? This directory sits outside `skills/` and `agents/`, so `generate.sh` does not publish it.

| File | What it is |
|---|---|
| [`protocol.md`](protocol.md) | The draw of the pieces, what each reader receives, isolation, key, pass rule and spending limit, written before the draw |
| [`draw_pieces.py`](draw_pieces.py) | Draws the pieces and makes what each reader receives. `--selftest` checks the rules; CI does not run it |
| [`package-texts/`](package-texts/) | The texts the maintainer receives with the pieces, in his language |
| [`request-case/`](request-case/) | The invented piece for the session where the request reaches the agent: the project `before/` and `after/` the change, and its [`request.md`](request-case/request.md) |

The name of one function in `request-case/after/` hides a second job on purpose. It is not an example to copy.

## Status

**Written on 2027-01-01. The trial did not run yet**: no piece was drawn, nobody read one, and there is no result.
