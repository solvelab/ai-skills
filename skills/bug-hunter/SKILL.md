---
name: bug-hunter
description: >-
  Adversarial testing rite — after implementing a change, actively try to break it instead of only
  confirming the happy path. Use when writing or reviewing tests for a just-implemented change, when a
  tasks.md has a "Testes & Bug-Hunter" group, or when the user says bug hunt, adversarial test, break
  it, anti-forge, or asks to test edge cases/atomicity/races of a specific change. Stack-agnostic
  methodology with opt-in stack tracks in references/ (Python/pytest, FiveM/Lua, .NET plugin loaded
  by a host runtime). Do NOT use for designing a full API test suite from scratch — that is
  api-resilience-testing, nor for deciding whether the test is written before the code (that is
  tdd, which runs before the change while this rite runs after it).
metadata:
  author: solvelab
  version: 2.8.3
  category: testing
license: MIT
compatibility: Works in any environment with filesystem access.
---

# Bug-Hunter — adversarial testing

> **Not version-bound**: this skill does not depend on a tool version — it is a methodology (defect
> classes, the anti-forge lens, the closure checklist). The stack tracks under `references/` name
> `pytest`, `busted` and Mono.Cecil as the runners a track uses and prescribe no version-specific
> flag; the versions belong to the stack skills that own the code (`python-rest-api`, `fivem-lua`,
> `assettoserver-plugin`). Declared on 2026-09-05. The one exception is
> `references/track-python-pytest.md`, which names `cosmic-ray 8.7.0` and `hypothesis 6.167.1`
> because the numbers this skill publishes were measured with those two; both probed on 2026-09-07.
> `references/track-fivem-lua.md` names `luarocks 3.13.0` and `busted 2.3.0-1` for the same reason —
> the absence it reports was established with that client, on 2026-09-07, and
> `scripts/probe-lua-track.sh` re-establishes it on demand: it re-runs those claims and executes the
> worked example straight out of that track, so the date above is a starting point rather than the
> only evidence.

A repeatable rite: after implementing a change, actively **try to break it** — don't just confirm the
happy path. Hunt for the bug before it ships.

## Mindset

- Assume the input lies, the dependency fails, and two things happen at once.
- For each invariant the code relies on, write a test that **violates** it and assert it's rejected.
- A green happy-path test proves nothing about forged input, partial failure, or concurrency.

## Depth by check level

How deep the hunt goes follows what the change can reach. The levels, and what is always `full`, are
defined in `execute-backlog` (`skills/execute-backlog/references/validation-matrix.md`, *Check level*);
this table only says which items each one uses. No level given: decide it by that rule, and in doubt take
the higher one. Asked for the whole hunt, do the whole hunt.

| Level | Checklist items | How |
|---|---|---|
| `local` | *Regression* and *Boundaries*; *Shape, not just size* and *Fragmented input* when the change reads input | in the conversation, no review agent |
| `area` | the items the diff can trigger: it takes an id or an owner, *Forged input*; it writes, *Idempotency / replay*, *Distinctness* and *Partial failure*; it calls something outside, *Dependency down* and *Observable degradation*; plus the `local` ones | one review, limited to the diff and to those items |
| `full` | all of them; one that cannot apply is named, with the reason | complete review |

Name the items applied and the items left out by their title: the bold lead of the item in the checklist below, written whole
(*Idempotency / replay*, never *Idempotency*). *Enumerate*, *generate* and *score* are layers, not items. A hunt that meets something always `full` stops being
`local` or `area`: raise the level and say so.

## Universal checklist (any stack)

- **Boundaries**: zero, negative, max, just-over-max, empty, null/None, wrong type. Pin the
  *value*, not only the rejection — a suite asserting that a limit fires, without asserting where
  it sits, survives the limit being moved (measured in *Score*, below).
- **Shape, not just size**: a *small* input with a hostile *structure* — 1000 levels of nesting, a
  deeply recursive object, a self-referencing graph. Size limits do not catch these.
- **Fragmented input**: the input arrives in pieces — a line still being written, a chunked body, a
  message split across packets. Does a reader that lands mid-write consume half of it and advance?
- **Forged input**: ids/owners that belong to someone else; values the client shouldn't be able to set.
- **Idempotency / replay**: run the same operation twice — does it apply/charge exactly once?
- **Distinctness** (the inverse, and the one that gets forgotten): two *genuinely different*
  occurrences that happen to look identical — same payload, same second, same key material. Do they
  stay two? A dedup key built from content instead of position collapses them and silently drops one.
- **Partial failure**: make a mid-operation step fail — does everything roll back (no partial effect)?
- **Dependency down**: external service times out / 5xx / returns garbage — does it degrade safely?
  (Expected behavior is defined by `backend-resilience`: safe default, negative cache, no silent stale.)
- **Observable degradation**: when it *does* degrade safely — can anyone tell? Assert the log line and
  the counter, not just the fallback value. A helper that returns the default for a timeout and for a
  `TypeError` in your own code, with no signal, is indistinguishable from working.
- **Concurrency at burst, not in pairs**: two requests at once is the *cheapest* case, not the
  representative one. Fire N (100+) and count how many reached the dependency. Guards like
  single-flight are invisible at two callers and decisive at two hundred.
- **Regression**: the related existing suite still passes with the new guard on.

### Why these five were added

Each came from a defect found by other means, that this checklist as written would have missed:

| Added item | The bug it would have caught |
|---|---|
| Shape, not just size | a 2 KB body of nested brackets returning **500** from a stock API — every value-boundary case passed |
| Fragmented input | a log line arriving across two write flushes: the tailer consumed the half-line and advanced past it, producing two bogus events and zero correct ones |
| Distinctness | two real reconnects with a byte-identical log line collapsing to one dedup key — the second event silently dropped |
| Observable degradation | a fallback helper folding four distinct failure causes into one silent return, with zero log lines |
| Burst, not pairs | 200 concurrent callers against a down dependency: **38** still paid the full timeout; at two callers the missing guard is invisible |

When you add a scenario because something escaped, add the row too. A checklist that never grows is a
checklist that stopped finding things.

## Enumerate, generate, score

The checklist above is **enumeration**: the scenarios a person can list. It is the default and it
always applies, at the depth of the level. Two other activities exist beside it, each conditional, each with a ceiling — reach
for them when their condition holds, not because they sound rigorous.

### Generate — inputs from an invariant instead of a list

Use a property-based generator when you can state, in one sentence, something that must hold for
**every** input: a parser that must not lose a character, a clamp whose output must stay in range, a
dedup key that must map two different occurrences to two keys. Not for glue, I/O or a single branch —
there is no invariant to state there, and the generator only re-runs the example you already wrote.
For a REST surface the generator is schema-driven and lives in `api-resilience-testing`; this layer
is for the function under the endpoint.

The yield on mature code is not the one the literature advertises. Measured on this catalog's own
tokenizer (`skills/code-locale/references/check-identifier-locale.py`, 2026-09-07): four invariants
at 3000 generated cases each — 12000 inputs — found **zero** defects. A fifth invariant, "the code
layer is positional", failed on the three-character input `"'"`, and the failure turned out to be a
**wrong assumption about the contract**, not a bug: the function collapses a string literal to a
single space instead of blanking it in place, and no caller reads columns. That is the real return
here — being forced to state the invariant precisely enough to run it, and discovering where you were
wrong about your own function. Expect that, and treat any defect as a bonus.

A case the generator fails on becomes an ordinary example test in the suite. The seed is not the
record; the frozen case is.

`lean: enumeration only -> add a property when a function has an invariant statable in one sentence
and an input space too large to enumerate.`

### Score — break the code and ask whether the suite noticed

A green suite proves the cases its author chose. Mutation testing changes the code underneath it and
counts how many changes the suite fails to notice; every survivor marks something that is covered on
paper and untested in fact.

Measured here on 2026-09-07: 205 mutants over `scripts/validate-agents.py` in this repository, with
its own `scripts/selftest-validate-agents.py` (33 cases, green) as the runner, `cosmic-ray 8.7.0`,
default operator set. **151 killed, 54 survived — a score of 73.7%**, on a validator an adversarial
agent had already hardened once. Of the 54 survivors, 13 are `|` inside type annotations and have no
runtime effect; **20 sit on the limit constants and the boundary comparisons** — `DESCRIPTION_MAX`,
`BODY_MAX`, the frontmatter offsets, the `<=` chains. Editing `DESCRIPTION_MAX` from 5000 to 5001
leaves the suite reporting `33/33 cases passed`.

The class those survivors point at is **Boundaries** — the first item of the checklist above. The
suite tested *that* the limit fires and never *where* it sits. Enumeration named the class correctly;
only scoring revealed it had been named and not actually tested. That is the gap this layer exists to
close, and it is why the Boundaries item now says to pin the value.

Scope the run to the module the change touched, never the whole repository: the rite's unit is one
implemented change, and a repository-wide run spends hours re-deriving the same answer about code
nobody edited.

`lean: skip it -> run it when the change is a gate, a parser, or anything whose constants and
comparisons carry the behaviour, and a suite already exists for it to score.`

## Stack tracks (read the one that matches what you changed)

- **Backend REST (Python/pytest example stack)** → `references/track-python-pytest.md`
- **FiveM/Lua** → `references/track-fivem-lua.md`
- **.NET plugin loaded by a host runtime** (AssettoServer-style) → `references/track-dotnet-plugin.md`
- Other stacks: apply the universal checklist with the same rigor; the tracks show the expected depth.

## Output

List each hunted scenario as a test (automatable stacks) or as a checklist item + documented smoke test
(where no headless runtime exists), and the checklist items left out by the level. A change isn't done
until its Bug-Hunter group is green/checked, at that depth.
This pairs with the OpenSpec `tasks.md` "Testes & Bug-Hunter" gate used by `openspec-drivezone` —
that spelling is the literal heading the DriveZone schema scaffolds (its English alias in that skill
is *Tests & Bug-Hunter*), so match the literal when grepping a change.

## See also

- `code-quality` — the quality of the code that stays (reuse, its users, size, the project's way), with a score. It does not look
  for attacks, and this rite does not judge quality.
- `execute-backlog` — the check level that sets the depth of the hunt.
- `api-resilience-testing` — full REST negative/fuzz/contract/security methodology and checklist; use
  it when the target is an API surface, not a single change.
- `verify-before-claiming` — runs before the change: verify the contract you are about to test
  against. A test written from a guessed contract passes for the wrong reason.
- `backend-resilience` — the fallback behavior these tests assert.
- `fivem-lua` — the trust-boundary rule (`source`, not client args) that the Lua track exercises.
- `lean-code` — the one-check floor lives there (non-trivial logic leaves one runnable check behind); this
  rite is everything beyond that floor, and a shorter diff never trades it away.
- `agent-delegation` — deciding to hand this analysis to a subagent, and what such a subagent may
  hold: it governs the dispatch, this skill governs the method. Delegating the analysis is never
  performing it.
- `tdd` — the other side of the same change in time: it governs the test written **before** the
  code, this rite what is done to the code **after** it. Neither restates the other.
