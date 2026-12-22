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

`claude -p` on `claude-opus-5-6` at `medium`, with `--setting-sources project --strict-mcp-config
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

## Amendments, all on 2026-12-22 and before the first reply

The probe failed three times, because `terse` did not quote the skill text, and passed on the fourth.

1. `--restricted` was dropped while looking for the cause. It was not the cause.
2. The sessions start without the `CLAUDE*` variables of the session that calls `run.py`, so that they do not act as
   part of it.
3. The cause: Claude Code 2.1.346 does not load a `CLAUDE.md` from a session's scratchpad ("not loading ... is in a
   session's scratchpad", in its debug log). The folders moved to a new temporary folder, and the probe passed.

## Amendments after the first replies, 2026-12-22

The requests, the reader and the decision rule did not change.

4. The alias cells showed `opus` resolving to Opus 5.5 on 2.1.346, and the documentation asks for 2.1.354 or later with
   Opus 5.6. Every deciding cell names the full model ID, so the 12 pairs did run on Opus 5.6, on a client older than
   the supported one. Six more pairs, one per request, ran on 2.1.354 as a check. They are reported apart, and the rule,
   written for 12 pairs, is not applied to them.
5. The most a session may spend went from US$ 0.30 to US$ 0.15, since no session had passed US$ 0.09. The ceiling stayed.
6. The effort task ran once per level instead of twice, on 2.1.354, because the ceiling left no room for more.
