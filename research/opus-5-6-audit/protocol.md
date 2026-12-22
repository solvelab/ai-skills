# Protocol

Fixed on 2026-12-22, before any paid session of issue #408. A change made later is dated at the end.

## Question

On Claude Opus 5.6, does the terse register of the maintainer's rules file make chat replies harder to use, and
what does it save? The register is a deliberate preference, so the result is a recommendation, not a verdict.

## Sides

| Side | What its sessions load |
|---|---|
| `terse` | `claude/global/personal-rules.md` and the `terse-response` skill it imports, as they are in the repository |
| `plain` | the same file without the *Terse Response* block and its import |
| `rewrite` | the same file with that block replaced by the short one in `run.py` (`REWRITE`). It runs only if `terse` loses |

`run.py` copies the folder layout of the repository into a throwaway folder, so that the relative import resolves the
way it does on the maintainer's machine. A two-line `CLAUDE.md` imports the rules file.

## Sessions

`claude -p` on `claude-opus-5-6` at `medium`, with `--restricted --setting-sources project --strict-mcp-config
--no-session-persistence --tools Read,Grep,Glob`. User hooks, plugins, skills, MCP servers and the private `CLAUDE.md`
stay out: this compares the rules file, not the maintainer's whole setup.

Writes are blocked by absence: no session has Bash, Write, Edit or a web tool. Before the first reply, one probe per
side proves it. It passes when the tools in the init event are exactly those three, no hook or MCP server appears,
nothing was written, no tool was called, a line that exists only in `terse-response/SKILL.md` is quoted by `terse`
and not found by `plain`, and neither side knows the private rules. `run.py` refuses the other stages without it.

## Requests

Six requests in Portuguese, all synthetic, in [`requests.json`](requests.json), with 41 required facts. The facts
include every negation, number, condition and warning the reader needs, because losing one of those is the worst
failure of a terse register. Two runs per request and side: 24 replies, 12 pairs.

## Blind reader

One fresh Opus 5.6 session per pair, with no rules, no tools and a neutral prompt. It sees texts X and Y, is not told
that a style rule exists, and returns readability from 1 to 5, the sentences it had to read twice, the facts each text
states, and which one it would rather receive. The order flips between the two runs of a request. The key is written
to its own file and joined only by `run.py report`.

The facts are counted a second time by hand, against the replies. A fact is lost when `plain` states it and `terse`
does not in the same pair, confirmed by hand.

## Decision rule

| Result | Recommendation |
|---|---|
| `terse` preferred or tied in at least 6 of 12, average readability less than 1 point lower, no fact lost | keep |
| `plain` preferred in at least 8 of 12, or `terse` at least 1 point lower on average | `terse` loses, and `rewrite` runs against `plain` |
| then `rewrite` at most 0.5 point below `plain`, no fact lost, and at least 20% shorter | rewrite |
| then `rewrite` misses any of those | remove |
| anything else | inconclusive |

## Effort

`effort-task.py` has eight planted defects: page offset (line 11), SQL injection (19), mutable default (22), the two
discounts added past the limit (33), naive datetime against an aware one (38), stock race (43 to 46), charge failure
recorded as paid (53), and partial refunds that can pass the total (61). The `plain` side lists them at `low`, `medium`
and `high`, twice each. Six runs can show cost and an obvious failure. They cannot rank quality.

## Money

The issue allows US$ 5. `run.py` refuses a session that could pass US$ 4.50. The first reply is measured alone and the
total is projected from it. If it does not fit, the effort task goes first, then `rewrite`.

## Known limits, stated before the runs

- 12 pairs show a clear difference, not a small one.
- The labels are hidden from the reader, but the style is visible.
- The reader is the same model that wrote the texts, and a person may read differently.
